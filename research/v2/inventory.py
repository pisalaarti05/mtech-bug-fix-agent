"""Run from repo root with Python 3.12+ and the private v1 zip as argument."""
import csv
import hashlib
import json
from pathlib import Path
import sys
import zipfile


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as stream:
        return {r["fingerprint"]: r for r in csv.DictReader(stream)}


def audit(path):
    digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    if digest != "311c794483f466a5558b1fc736a05dbf480143e2f20a0b8fcb5c62e9079e3cf7":
        raise ValueError("Unexpected v1 archive")
    sample = rows("research/protocol/goldset-evaluation-sample.csv")
    scores = rows("research/results/goldset-final-measurements.csv")
    expected = {(fp, arm) for fp, row in scores.items() if row["preflight_status"] == "verified"
                for arm in ("no_retrieval", "retrieval")}
    if len(expected) != 56 or len(sample) != 30 or sample.keys() != scores.keys():
        raise ValueError("Sample mismatch")
    output = []
    with zipfile.ZipFile(path) as archive:
        for name in archive.namelist():
            if name in {"oracle_verification.json", "resource_report.json", "summary.json"}:
                continue
            d = json.loads(archive.read(name))
            fp, arm = d["benchmark_fingerprint"], d["condition"]
            expected.remove((fp, arm))
            task, score = sample[fp], scores[fp]
            code = d["model_response"]
            if (not code.strip() or task["repo"] != d["repository"]
                    or task["parent"] != d["requested_commit"]
                    or task["commit"] != d["reference_fix_commit"]
                    or score[arm+"_status"] != d["test_status"]
                    or task["granularity"] != d["granularity"]):
                raise ValueError(name)
            check = "needs_module"
            if task["granularity"] == "file":
                try:
                    compile(code, "<archived replacement>", "exec")
                    check = "compiles"
                except SyntaxError as err:
                    check = f"{type(err).__name__} line {err.lineno}"
            output.append([fp, arm, task["repo"], task["granularity"], d["test_status"],
                           score[arm+"_failure_stage"], hashlib.sha256(code.encode()).hexdigest(),
                           check, "unresolved", "isolated replay pending"])
    if expected:
        raise ValueError(expected)
    with Path(__file__).with_name("inventory.csv").open("w", newline="", encoding="utf8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow("fingerprint,arm,repository,target,v1_status,v1_stage,extracted_sha256,static_check,v2_status,reason".split(","))
        writer.writerows(sorted(output))


if __name__ == "__main__":
    audit(sys.argv[1])

