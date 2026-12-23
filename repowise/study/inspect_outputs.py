"""Describe model output formatting without executing or grading generated code."""

import json
import re
import sys
from collections import Counter
from pathlib import Path
from statistics import median

from src.repowise.providers import validate
from study.cases import CASES
from study.import_gpu import verify
from study.paired import BATCH, CLI, LOCAL, ROOT, check, digest, read, sha


def unique(items):
    check(len(dict(items)) == len(items), "duplicate JSON field")
    return dict(items)


def inspect_row(row, source):
    if row["stop"] != "eos":
        return "incomplete", "limit"
    text = row["raw"].strip()
    block = re.fullmatch(r"```json\r?\n(.*?)\r?\n```", text, re.S)
    try:
        obj = json.loads(block[1] if block else text, object_pairs_hook=unique)
    except (ValueError, RecursionError):
        return "invalid", "invalid_json"
    target = dict(start=1, end=len(source.splitlines()), source=source)
    try:
        status = validate(obj, target, legacy=True)
    except (ValueError, TypeError, SyntaxError, RecursionError, OverflowError):
        status = "invalid"
    return status, "fenced_json" if block else "plain_json"


def diagnostic(row, source):
    """Post-run sensitivity check. No scoring, rewriting code or executing outputs."""
    raw = row["raw"]
    if raw.count('"""') != 2:
        return "not_applicable"
    head, body, tail = raw.split('"""')
    if not re.search(r'"replacement"\s*:\s*$', head):
        return "not_applicable"
    return inspect_row(dict(row, raw=head + json.dumps(body) + tail), source)[0]


def summarize(rows):
    cases = {sha(c): c for c in CASES}
    audit = [
        json.loads(line) for line in (ROOT / "audit.jsonl").read_text().splitlines()
    ]
    statuses = Counter()
    formats = Counter()
    details = []
    for r, a in zip(rows, audit, strict=True):
        check(r["case_id"] == a["case_id"], "case mismatch")
        source = cases[a["case_sha256"]]["source"]
        status, fmt = inspect_row(r, source)
        statuses[status] += 1
        formats[fmt] += 1
        details.append(
            dict(
                case_id=r["case_id"],
                status=status,
                format=fmt,
                diagnostic_only=diagnostic(r, source)
                if fmt == "invalid_json"
                else "not_applicable",
            )
        )
    return dict(
        batch=BATCH,
        model=rows[0]["model"],
        cases=len(rows),
        diagnostic_only=dict(Counter(d["diagnostic_only"] for d in details)),
        median_seconds=round(median(r["seconds"] for r in rows), 4),
        stops=dict(Counter(r["stop"] for r in rows)),
        formats=dict(formats),
        statuses=dict(statuses),
        details=details,
    )


def local_rows(folder):
    path = folder / "local.jsonl"
    meta = json.loads((folder / "local-manifest.json").read_bytes())
    check(
        meta["results_sha256"] == digest(path)
        and meta["revision"] == LOCAL
        and meta["cli"] == CLI
        and meta["batch"] == BATCH,
        "local manifest",
    )
    rows = read(path, "qwen2.5-coder-1.5b-instruct-q4_k_m.gguf", LOCAL)
    check(meta["prompt_tokens"] == [r["prompt_tokens"] for r in rows], "prompt lengths")
    return rows


if __name__ == "__main__":
    paths = list(map(Path, sys.argv[1:]))
    data = local_rows(paths[0]) if len(paths) == 1 else verify(*paths)
    print(json.dumps(summarize(data), indent=2))
