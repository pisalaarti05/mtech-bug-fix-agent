"""Check saved Docker outcomes and inventory the frozen static evidence."""

import hashlib
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

from study.isolate import BASE, bundle, accepted
from study.prepare import CASES, require, sha
from src.repowise.scan import RULES

TYPES = {"undefined_name": "F821", "mutable_default": "B006", "duplicate_key": "F601"}


def verify():
    saved = json.loads((BASE / "isolated.json").read_text())
    pair = json.loads((BASE.parent / "evidence/shop-isolated.json").read_text())
    require(accepted(pair), "bad shop controls")
    script, expected = bundle()
    require(
        saved
        == dict(
            image=pair["recorded_hinted_preview"]["python_tests"]["image"],
            script_sha256=hashlib.sha256(script).hexdigest(),
            outcomes=expected,
        ),
        "Docker evidence mismatch",
    )
    meta = json.loads((BASE / "summary.json").read_text())
    requests = [
        json.loads(x)
        for x in (BASE / "inputs.jsonl").read_text(encoding="utf8").splitlines()
    ]
    require(sha(requests) == meta["batch_sha256"], "batch mismatch")
    ruff = Path(sys.executable).with_name(
        "ruff.exe" if sys.platform == "win32" else "ruff"
    )
    require(
        subprocess.check_output([ruff, "--version"], text=True).strip()
        == "ruff " + meta["ruff"]
        and RULES == meta["rules"],
        "Ruff mismatch",
    )
    cases = {sha(c): c for c in CASES}
    audit = [json.loads(x) for x in (BASE / "audit.jsonl").read_text().splitlines()]
    rows = []
    for item, request in zip(audit, requests, strict=True):
        key = item["case_id"]
        require(
            key == request["case_id"] and sha(request) == item["request_sha256"], key
        )
        c = cases[item["case_sha256"]]
        args = [
            ruff,
            "check",
            "--isolated",
            "--no-cache",
            "--ignore-noqa",
            "--target-version",
            "py312",
            "--select",
            RULES,
        ]
        source = c["source"].encode()

        def run(*flags):
            p = subprocess.run(
                [*args, *flags, "-"], input=source, capture_output=True, timeout=10
            )
            require(p.returncode in (0, 1), key + " Ruff failed")
            return p.stdout

        warnings = [
            [x["code"], x["location"]["row"]]
            for x in json.loads(run("--output-format", "json"))
        ]
        changed = run("--fix", "--no-unsafe-fixes") != source
        clean = c["reference"] is None
        match = not clean and [TYPES.get(c["family"]), c["line"]] in warnings
        rows.append(
            dict(
                case_id=key,
                family=c["family"],
                clean=clean,
                warnings=warnings,
                matched=match,
                safe_edit=changed,
            )
        )
    return rows


if __name__ == "__main__":
    results = verify()
    output = BASE / "ruff.json"
    if sys.argv[1:] == ["--write"]:
        output.write_text(json.dumps(results, indent=2) + "\n")
    else:
        require(json.loads(output.read_text()) == results, "static evidence changed")
    print(
        Counter(
            (r["family"], r["clean"], r["matched"], bool(r["warnings"]), r["safe_edit"])
            for r in results
        )
    )
