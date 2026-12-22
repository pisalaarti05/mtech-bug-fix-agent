"""Fixed Qwen pair. Raw outputs are data and are never executed."""

import hashlib
import json
import re
import subprocess
import time
from pathlib import Path
from src.repowise.context import canonical

ROOT = Path(__file__).resolve().parent
BATCH = "f19a3f0487aba000e947677ce7f8e3ef0c821176bce67815125435488cb98d13"
LOCAL = "cc324af070c2ecbfd324a30884d2f951a7ff756aba85cb811a6ec436933bb046"
CLI = "9b41b6350aa4d8f5e8060ecbce0ae07b1252e27b5187537deeed7897ef78cfb2"
REMOTE = "c03e6d358207e414f1eca0bb1891e29f1db0e242"
MODEL = "Qwen/Qwen2.5-Coder-7B-Instruct"


def sha(x):
    return hashlib.sha256(canonical(x).encode()).hexdigest()


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def tasks():
    rows = [
        json.loads(x)
        for x in (ROOT / "inputs.jsonl").read_text(encoding="utf8").splitlines()
    ]
    check(len(rows) == 70 and sha(rows) == BATCH, "changed batch")
    return [dict(t, request_sha256=sha(t)) for t in rows]


def render(t):
    return f"<|im_start|>system\n{t['system']}<|im_end|>\n<|im_start|>user\n{t['prompt']}<|im_end|>\n<|im_start|>assistant\n"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read(path, model, revision, partial=False):
    check(path.stat().st_size < 2000000, "oversize")
    rows = [json.loads(x) for x in path.read_bytes().splitlines()]
    requests = tasks()
    check(len(rows) <= 70 and (partial or len(rows) == 70), "count")
    for r, t in zip(rows, requests):
        check(
            r["row_sha256"] == sha({k: v for k, v in r.items() if k != "row_sha256"}),
            "row digest",
        )
        check(
            all(r[k] == t[k] for k in ("case_id", "request_sha256", "input_sha256"))
            and r["batch"] == BATCH
            and r["model"] == model
            and r["revision"] == revision
            and r["result_id"] == sha([model, revision, t["request_sha256"]]),
            "identity",
        )
        check(
            isinstance(r["raw"], str)
            and len(r["raw"]) <= 16384
            and r["stop"] in ("limit", "eos")
            and 0 < r["prompt_tokens"] <= 1792
            and 0 <= r["seconds"] < 3600,
            "invalid metrics",
        )
    return rows


DEEP_LOCAL = "04cebb6fafa40ae628cf6bfeb76032ec792852f54020c559ad0a56b9f2839118"
DEEP_MODEL = "deepseek-ai/deepseek-coder-6.7b-instruct"
DEEP_REV = "e5d64addd26a6a1db0f9b863abf6ee3141936807"


def deep_render(t):
    return t["system"] + "\n### Instruction:\n" + t["prompt"] + "\n### Response:"


def local(exe, weights, out, *, deep=False, structured=False):
    from src.repowise.providers import SCHEMA

    revision = DEEP_LOCAL if deep else LOCAL
    template = deep_render if deep else render
    identity = weights.name + ("#schema-v1" if structured else "")
    grammar = ["-j", canonical(SCHEMA)] if structured else []

    check(
        digest(exe) == CLI and digest(weights) == revision, "runtime or model mismatch"
    )
    rows = tasks()
    out.mkdir(parents=True, exist_ok=True)
    path = out / "local.jsonl"
    saved = read(path, identity, revision, True) if path.exists() else []
    counts = []
    for t in rows:
        p = subprocess.run(
            [
                exe.with_name("llama-tokenize.exe"),
                "--offline",
                "-m",
                weights,
                "--no-escape",
                "--ids",
                "-p",
                template(t),
            ],
            capture_output=True,
            check=True,
            timeout=30,
        )
        counts.append(len(json.loads(p.stdout)))
    check(0 < min(counts) and max(counts) <= 1792, "token budget")
    print("Token range", min(counts), max(counts), flush=True)
    for t, n in list(zip(rows, counts))[len(saved) :]:
        start = time.perf_counter()
        p = subprocess.run(
            [
                exe,
                "--offline",
                "-m",
                weights,
                "-c",
                "2048",
                "-n",
                "256",
                "-t",
                "4",
                "-ngl",
                "0",
                "--temp",
                "0",
                "-s",
                "42",
                "--no-warmup",
                "-no-cnv",
                "--no-display-prompt",
                "--perf",
                *grammar,
                "--no-escape",
                "--no-context-shift",
                "-p",
                template(t),
            ],
            capture_output=True,
            timeout=180,
            check=True,
        )
        seconds = round(time.perf_counter() - start, 4)
        log = p.stderr.decode(errors="replace")
        raw = p.stdout.decode().strip()
        m = re.search(r"prompt eval time.*?/\s*(\d+) tokens", log)
        check(
            m
            and int(m[1]) == n
            and not re.search("context shift|truncating", log, re.I),
            "prompt mismatch " + str((n, m and m[1])),
        )
        row = {k: t[k] for k in ("case_id", "input_sha256", "request_sha256")}
        row.update(
            batch=BATCH,
            model=identity,
            revision=revision,
            result_id=sha([identity, revision, t["request_sha256"]]),
            seconds=seconds,
            prompt_tokens=n,
            stop="eos" if raw.endswith("[end of text]") else "limit",
            raw=raw.removesuffix("[end of text]"),
        )
        row["row_sha256"] = sha(row)
        with path.open("ab") as stream:
            stream.write((canonical(row) + "\n").encode())
        print(t["case_id"], row["stop"], seconds, flush=True)
    read(path, identity, revision)
    (out / "local-manifest.json").write_text(
        canonical(
            dict(
                batch=BATCH,
                revision=revision,
                cli=CLI,
                results_sha256=digest(path),
                prompt_tokens=counts,
                seconds_scope="process including load",
                max_new_tokens=256,
                format="schema-v1" if structured else "unconstrained",
                temperature=0,
                seed=42,
            )
        )
    )


if __name__ == "__main__":
    import sys

    local(*map(Path, sys.argv[1:]))
