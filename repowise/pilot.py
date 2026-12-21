"""Windows pilot. Only original controls can run. Model answers are data."""

import argparse
import ast
import ctypes
import hashlib
import json
import platform
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path
from time import perf_counter
from examples.controls import CASES

MODEL = "cc324af070c2ecbfd324a30884d2f951a7ff756aba85cb811a6ec436933bb046"
RUFF = Path(sys.executable).with_name("ruff.exe")
FIELDS = {
    "issue": "string",
    "line": "integer",
    "reason": "string",
    "replacement": "string",
}
SCHEMA = {
    "type": "object",
    "properties": {k: {"type": v} for k, v in FIELDS.items()},
    "required": list(FIELDS),
    "additionalProperties": False,
}
OPTIONS = [
    "--offline",
    "-t",
    "4",
    "-ngl",
    "0",
    "-c",
    "2048",
    "-n",
    "256",
    "--temp",
    "0",
    "-s",
    "42",
    "--no-warmup",
    "-no-cnv",
    "--no-display-prompt",
    "--perf",
]


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def scan(root):
    start = perf_counter()
    paths = sorted(p for p in root.glob("*.py") if p.is_file() and not p.is_symlink())
    proc = subprocess.run(
        [
            RUFF,
            "check",
            "--isolated",
            "--no-cache",
            "--select",
            "F821,B006,F601",
            "--output-format",
            "json",
            *paths,
        ],
        capture_output=True,
        timeout=15,
    )
    if proc.returncode not in (0, 1) or proc.stderr:
        raise RuntimeError(proc.stderr)
    hits = sorted(
        (Path(r["filename"]).name, r["code"], r["location"]["row"])
        for r in json.loads(proc.stdout)
    )
    return [p.name for p in paths], hits, round(1000 * (perf_counter() - start), 2)


def prompt(k, hits, initial=False):
    task, source, *_ = CASES[k]
    evidence = [f"{rule} line {line}" for path, rule, line in hits if path == k + ".py"]
    if not initial:
        return (
            "<|im_start|>system\nYou are a Python debugger. Check every operator and variable against the specification. "
            "Explain the behavior first. For a bug name the issue, locate its line (1-based), and supply only the complete fixed function in replacement. "
            'For correct code explain why and use {"issue":"none","line":0,"replacement":""}.<|im_end|>\n'
            f"<|im_start|>user\nSpecification: {task}\n{k}.py\n{source}\nWarnings: {evidence}\n"
            "Return JSON with reason, issue, line and replacement.<|im_end|>\n<|im_start|>assistant\n"
        )
    return (
        "<|im_start|>system\nReview a Python function against its requirement. Respond in JSON only. "
        "Give issue (short bug type), line (1-based faulty line), reason (brief explanation), replacement (complete corrected Python function). "
        "If correct, set issue to 'none', line to 0 and replacement to an empty string.<|im_end|>\n"
        f"<|im_start|>user\nRequirement: {task}\nFile: {k}.py\n{source}\nRuff: {evidence}<|im_end|>\n<|im_start|>assistant\n"
    )


def classify(answer, src):
    if (
        not isinstance(answer, dict)
        or answer.keys() != FIELDS.keys()
        or type(answer["line"]) is not int
    ):
        return "invalid"
    issue, line, why, code = (answer[k] for k in FIELDS)
    if (
        not all(isinstance(s, str) for s in (issue, why, code))
        or not why.strip()
        or not issue.strip()
    ):
        return "invalid"
    if issue.lower() == "none":
        return "abstain" if line == 0 and code == "" else "invalid"
    if not 1 <= line <= len(src.splitlines()) or code.strip() == src.strip():
        return "rejected"
    try:
        body = ast.parse(code).body
        compile(code, "preview", "exec")
    except (SyntaxError, ValueError, RecursionError):
        return "rejected"
    if (
        len(body) != 1
        or not isinstance(body[0], ast.FunctionDef)
        or body[0].name != ast.parse(src).body[0].name
    ):
        return "rejected"
    return "preview"


def infer(exe, model, k, packet, initial, split):
    schema = SCHEMA.copy()
    if not initial:
        schema["properties"] = {
            key: SCHEMA["properties"][key]
            for key in ("reason", "issue", "line", "replacement")
        }
        schema["required"] = list(schema["properties"])
    if split:
        clean = dict(
            issue={"const": "none"},
            line={"const": 0},
            reason={"type": "string", "minLength": 1},
            replacement={"const": ""},
        )
        bug = dict(
            issue={
                "enum": [
                    "undefined name",
                    "mutable default",
                    "duplicate key",
                    "boundary",
                    "aggregation",
                    "other",
                ]
            },
            line={"enum": list(range(1, len(CASES[k][1].splitlines()) + 1))},
            reason={"type": "string", "minLength": 1},
            replacement={"type": "string", "minLength": 1},
        )
        schema = {
            "oneOf": [
                dict(
                    type="object",
                    properties=obj,
                    required=list(obj),
                    additionalProperties=False,
                )
                for obj in (bug, clean)
            ]
        }
    start = perf_counter()
    with subprocess.Popen(
        [exe, "-m", model, *OPTIONS, "-j", json.dumps(schema), "-p", packet],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        stdin=subprocess.DEVNULL,
    ) as p:
        try:
            out, log = p.communicate(timeout=150)
        except subprocess.TimeoutExpired:
            p.kill()
            p.communicate()
            return dict(status="timeout", seconds=round(perf_counter() - start, 3))
        # PROCESS_MEMORY_COUNTERS on Win64. PeakWorkingSetSize starts at offset 8.
        mem = (ctypes.c_uint64 * 10)()
        ok = ctypes.windll.psapi.GetProcessMemoryInfo(
            ctypes.c_void_p(int(p._handle)), ctypes.byref(mem), 80
        )
    log = log.decode(errors="replace")

    def number(pattern):
        m = re.search(pattern, log)
        return float(m[1]) if m else None

    raw = out.decode(errors="replace").strip()
    eos = raw.endswith("[end of text]")
    cut = "context shift" in log.lower() or "truncating" in log.lower()
    row = dict(
        seconds=round(perf_counter() - start, 3),
        peak_mib=round(mem[1] / 2**20, 2) if ok else None,
        exit=p.returncode,
        prompt_tokens=number(r"prompt eval time.*?/\s*(\d+) tokens"),
        decode_runs=number(r" eval time.*?/\s*(\d+) runs"),
        load_ms=number(r" load time\s*=\s*([\d.]+)"),
        context_cut=cut,
        stop="eos" if eos else "limit_or_error",
    )
    try:
        ans = json.loads(raw.removesuffix("[end of text]"))
        row.update(answer=ans, status=classify(ans, CASES[k][1]))
    except ValueError:
        row.update(status="invalid", raw=raw)
    if p.returncode or cut or not eos:
        row["status"] = "runtime_error" if p.returncode else "incomplete"
    return row


def batch(exe, model, hits, initial=False, split=True):
    with model.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != MODEL:
            raise ValueError("Unexpected model digest")
    version = subprocess.run(
        [exe, "--version"], capture_output=True, text=True, check=True
    )
    rows = {}
    for k in CASES:
        packet = prompt(k, hits, initial)
        rows[k] = dict(
            input_sha256=digest(packet), **infer(exe, model, k, packet, initial, split)
        )
        print(k, rows[k]["status"], rows[k]["seconds"], file=sys.stderr, flush=True)
    return dict(
        model_sha256=MODEL,
        version=(version.stderr + version.stdout).strip(),
        options=OPTIONS,
        rows=rows,
        median_s=statistics.median(r["seconds"] for r in rows.values()),
        usable=sum(r["status"] in ("preview", "abstain") for r in rows.values()),
    )


def replay(k, source):
    """Only execute exact, bundled originals or references, never provider data."""
    _, original, ref, test = CASES[k]
    if source is None or source not in (original, ref):
        raise ValueError("untrusted")
    start = perf_counter()
    result = subprocess.run(
        [sys.executable, "-I", "-S", "-B", "-c", source + "\nassert " + test],
        capture_output=True,
        text=True,
        timeout=10,
    )
    if result.returncode == 0:
        state = "pass"
    elif result.stderr.strip().endswith("AssertionError"):
        state = "assertion"
    elif k == "a" and "NameError: name 'number' is not defined" in result.stderr:
        state = "undefined number"
    else:
        raise RuntimeError(result.stderr)
    return dict(
        test_id="test_" + k, state=state, ms=round(1000 * (perf_counter() - start), 2)
    )


def snapshot(root):
    return {
        p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in root.rglob("*")
        if p.is_file()
    }


def controls(root):
    root.mkdir()
    for k, (_, src, _, _) in CASES.items():
        (root / (k + ".py")).write_text(src, encoding="utf8")
    for path in [".venv/ignored.py", "build/generated.py", ".env", "pyproject.toml"]:
        f = root / path
        f.parent.mkdir(exist_ok=True)
        f.write_text("ignored = missing\n")
    before = snapshot(root)
    first, second = scan(root), scan(root)
    assert first[:2] == second[:2] and first[0] == [k + ".py" for k in CASES]
    assert first[1] == [("a.py", "F821", 2), ("b.py", "B006", 1), ("c.py", "F601", 2)]
    checks = {}
    for k, (_, src, ref, _) in CASES.items():
        checks[k] = {"original": replay(k, (root / (k + ".py")).read_text())}
        expected = ("undefined number" if k == "a" else "assertion") if ref else "pass"
        assert checks[k]["original"]["state"] == expected
        if ref:
            checks[k]["reference"] = replay(k, ref)
            assert checks[k]["reference"]["state"] == "pass"
    target = root.parent / "copy" / "a.py"
    shutil.copytree(root, target.parent)
    backup = root.parent / "saved"
    start = perf_counter()
    assert snapshot(target.parent) == before
    shutil.copyfile(target, backup)
    try:
        target.write_text(CASES["a"][2])
        edit_ms = round(1000 * (perf_counter() - start), 2)
        fixed = scan(target.parent)[1]
        assert fixed == first[1][1:]
        after = replay("a", target.read_text())
        assert after["state"] == "pass"
    finally:
        shutil.copyfile(backup, target)
    restored = replay("a", target.read_text())
    assert restored["state"] == "undefined number" and snapshot(
        target.parent
    ) == before == snapshot(root)
    return dict(
        scans=[first, second],
        tree=before,
        checks=checks,
        cycle=dict(
            edit_ms=edit_ms,
            rescan=fixed,
            after=after,
            restored=restored,
            unchanged=True,
        ),
    )


if __name__ == "__main__":
    if (
        not __debug__
        or platform.python_version() != "3.12.10"
        or ctypes.sizeof(ctypes.c_void_p) != 8
    ):
        raise SystemExit("Use unoptimized Python 3.12.10 x64")
    parser = argparse.ArgumentParser()
    parser.add_argument("exe", type=Path)
    parser.add_argument("model", type=Path)
    parser.add_argument("--initial", action="store_true")
    parser.add_argument("--reason-first", action="store_true")
    args = parser.parse_args()
    version = subprocess.check_output([RUFF, "--version"], text=True).strip()
    assert version == "ruff 0.11.12"
    with tempfile.TemporaryDirectory() as tmp:
        report = controls(Path(tmp) / "original")
    report.update(python=platform.python_version(), ruff=version)
    report["inference"] = batch(
        args.exe,
        args.model,
        report["scans"][0][1],
        args.initial,
        not (args.initial or args.reason_first),
    )
    print(json.dumps(report, indent=2))
