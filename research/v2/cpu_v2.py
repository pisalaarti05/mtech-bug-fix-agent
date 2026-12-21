"""CPU-only preflight and replay of private v2 jobs. Run from the repository root."""
from contextlib import redirect_stdout
from dataclasses import asdict
from hashlib import sha256
from io import StringIO
import argparse
import ast
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import time

import public_controls as worker
from private_replay import private_checkout

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from bugfix_agent.retrieval import eligible_chunks
from bugfix_agent.v2 import branches, digest, extract, load, save

CONFIG = json.loads((ROOT / "configs/v2.yaml").read_text())
if os.name == "nt":
    worker.checkout = private_checkout
    os.environ.update(GIT_CONFIG_COUNT="2", GIT_CONFIG_KEY_0="core.autocrlf",
                      GIT_CONFIG_VALUE_0="false", GIT_CONFIG_KEY_1="core.longpaths",
                      GIT_CONFIG_VALUE_1="true")


def validate(record):
    for field, pattern in (("repo", r"[\w.-]+/[\w.-]+"), ("parent", "[0-9a-f]{40}"),
                           ("commit", "[0-9a-f]{40}"), ("fingerprint", "[0-9a-f]{16}"),
                           ("module", r"[\w-]+(?:\.[\w-]+)*"), ("test_file", r"[\w./-]+\.py")):
        if not re.fullmatch(pattern, record[field]):
            raise ValueError("invalid " + field)
    ids = record["fail_to_pass"]
    if (not isinstance(ids, list) or not ids or len(set(ids)) != len(ids)
            or not all(i.startswith(record["test_file"] + "::") for i in ids)
            or record["test_file"].startswith(("/", "-")) or ".." in Path(record["test_file"]).parts
            or record["granularity"] not in ("function", "file")
            or not record["source_before"].strip() or not record["spec"].strip()):
        raise ValueError("invalid task")
    if record.get("goldset_revision") != CONFIG["goldset"]:
        raise ValueError("wrong Goldset snapshot")


def run_probe(tree, record, rel, label):
    out = StringIO()
    started = time.perf_counter()
    with redirect_stdout(out):
        verdict = worker.probe(tree, record, rel, record["fail_to_pass"], label)
    e = json.loads(out.getvalue().split(" ", 4)[4])
    if e["python"] != "3.13.18" or e["disk"] != sha256((tree / rel).read_bytes()).hexdigest():
        raise ValueError("worker mismatch")
    return dict(verdict=verdict, evidence=e, seconds=time.perf_counter()-started)


def preflight(record, root):
    before, after = root / "buggy", root / "fixed"
    worker.checkout(record, record["parent"], before)
    worker.checkout(record, record["commit"], after)
    rel = record["module"].replace(".", "/") + ".py"
    if not (before / rel).is_file():
        rel = "src/" + rel
    source = (before / rel).read_text(encoding="utf8")
    old = record["source_before"]
    if source.count(old) != 1 or rel == record["test_file"]:
        raise ValueError("ambiguous target")
    if record["granularity"] == "file":
        if source != old:
            raise ValueError("partial file")
    elif not any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                 and ast.get_source_segment(source,n) == old.strip() for n in ast.walk(ast.parse(source))):
        raise ValueError("incomplete target boundary")
    # Build model-visible data before overlaying the designated test.
    task = {k:record[k] for k in ("fingerprint", "spec", "source_before", "granularity")}
    task["chunks"] = [asdict(c) for c in eligible_chunks(before, rel, record["test_file"])]
    test = before / record["test_file"]
    test.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(after / record["test_file"], test)
    reports = []
    for i in range(2):
        for label, tree in [("buggy", before), ("developer", after)]:
            reports.append(run_probe(tree, record, rel, label + str(i+1)))
    return task, rel, before, reports


def score(record, tree, rel, attempt, root):
    old = record["source_before"]
    code, extraction, completeness = extract(attempt["raw"], old)
    if (code, extraction, completeness) != (attempt["code"], attempt["extraction"], attempt["completeness"]):
        raise ValueError("extraction mismatch")
    result = dict(attempt=digest(attempt), reports=[], raw_sha256=sha256(attempt["raw"].encode()).hexdigest(),
                  review_cap=attempt["review_cap"])
    if extraction == "extraction" or code == old:
        result["verdict"] = "extraction" if extraction == "extraction" else "unchanged"
        return result
    source = (tree / rel).read_text(encoding="utf8")
    if source.count(old) != 1:
        raise ValueError("wrong checkout")
    expected = source.replace(old, code, 1).encode()
    result["applied_sha256"] = sha256(expected).hexdigest()
    for i in (1,2):
        with tempfile.TemporaryDirectory(dir=root) as tmp:
            case = Path(tmp) / "case"
            shutil.copytree(tree, case)
            (case / rel).write_bytes(expected)
            if (case / rel).read_bytes() != expected:
                raise ValueError("substitution mismatch")
            report = run_probe(case, record, rel, attempt["branch"] + str(i))
        result["reports"].append(report)
        e = report["evidence"]
        verdict = report["verdict"]
        if e["disk"] != result["applied_sha256"]:
            raise ValueError("digest mismatch")
        if verdict != "pass":
            if i == 2:
                verdict = "unresolved"
            elif verdict == "syntax":
                result["line"] = e["syntax"][1]
            elif completeness == "missing_definition":
                verdict = "incomplete"
            elif verdict == "collection" and e["errors"] and e["loads"]:
                verdict = "collection"
            elif verdict != "assertion":
                verdict = "unresolved"
            break
    if verdict == "pass" and completeness == "missing_definition":
        verdict = "incomplete"
    result["verdict"] = verdict
    return result


def evaluate(record, folder, root, names, wave):
    validate(record)
    task, rel, tree, reports = preflight(record, root)
    can_run = [r["verdict"] for r in reports] == ["assertion","pass"]*2
    private = folder.parent / "cpu-evidence" / record["fingerprint"]
    save(private / "preflight.json", dict(record=digest(record), reports=reports, eligible=can_run))
    if not can_run:
        raise ValueError("strict preflight failed")
    if wave == "prepare":
        if (folder / "task.json").exists() and load(folder/"task.json") != task:
            raise ValueError("existing task changed")
        save(folder / "task.json", task)
        return
    plan = load(folder / "plan.json")
    if plan["inputs"] != digest(task) or plan["config"] != digest(CONFIG):
        raise ValueError("wrong task or protocol")
    for name in names:
        for arm in plan["order"]:
            if arm not in ("A","B","C"):
                raise ValueError("invalid arm")
            cell = folder / name / arm
            labels = ["first"]
            if wave == "revision":
                first = load(cell / "first.json")
                outcome = load(cell / "first.result.json")
                if outcome["attempt"] != digest(first):
                    raise ValueError("wrong result")
                labels = branches(outcome, CONFIG, first["key"])
                if labels != load(cell / "schedule.json")["order"]:
                    raise ValueError("revision schedule changed")
            for label in labels:
                attempt = load(cell / (label+".json"))
                if (attempt["plan"],attempt["model"],attempt["arm"],attempt["branch"]) != (digest(plan),name,arm,label):
                    raise ValueError("wrong attempt")
                if wave == "revision" and attempt["parent"] != digest(first):
                    raise ValueError("wrong parent")
                dest = private / name / arm / (label+".json")
                result = load(dest) if dest.exists() else None
                if result and result["attempt"] != digest(attempt):
                    raise ValueError("attempt changed")
                if not result or result["verdict"] == "unresolved":
                    result = score(record, tree, rel, attempt, root)
                    save(dest, result)
                # No tracebacks, test IDs, reference code or free-form logs on GPU.
                save(cell / (label+".result.json"), {k:result[k] for k in ("attempt","verdict","line") if k in result})
                print(name, arm, label, result["verdict"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("wave", choices=["prepare", "first", "revision"])
    parser.add_argument("record", type=Path)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--model", choices=list(CONFIG["models"]))
    args = parser.parse_args()
    record = json.loads(args.record.read_text(encoding="utf8"))
    validate(record)
    with tempfile.TemporaryDirectory() as tmp:
        worker.build(Path(tmp))
    with tempfile.TemporaryDirectory() as tmp:
        evaluate(record, args.folder, Path(tmp), [args.model] if args.model else list(CONFIG["models"]), args.wave)


if __name__ == "__main__":
    main()
