"""Bound to the two reviewed batches. Never run candidate code on the host."""

import hashlib
import json
import re
import subprocess
import sys
import uuid
from collections import Counter
from study.inspect_outputs import (
    ROOT,
    CASES,
    summarize,
    verify,
    local_rows,
    check,
    sha,
    digest,
)
from study.isolate import accepted

PINS = {
    "gpu": "642e9a26761b743d769726587cfb225c97a827c403d182ee772b1076f58a0925",
    "cpu": "6e4eda931af34bf438076d491ebaae5f76242af6bed1fe306cf7f80b4407115b",
}
# Manual review of the issue and reason against the frozen line and family.
# All remaining exact-line GPU diagnoses identify the intended defect type.
EXCEPTIONS = {"RW011": "Reverses the actual equality behaviour."}


def collect():
    audit = [json.loads(x) for x in (ROOT / "audit.jsonl").read_text().splitlines()]
    cases = {sha(c): c for c in CASES}
    gpu = ROOT / "gpu"
    jobs = []
    records = []
    for tag in PINS:
        path = (
            gpu / "repowise70-results.jsonl"
            if tag == "gpu"
            else ROOT / "cpu/local.jsonl"
        )
        check(digest(path) == PINS[tag], "unreviewed batch")
        rows = (
            verify(path, gpu / "repowise70-manifest.json")
            if tag == "gpu"
            else local_rows(path.parent)
        )
        report = summarize(rows)
        for row, item, details in zip(rows, audit, report["details"], strict=True):
            key = row["case_id"]
            c = cases[item["case_sha256"]]
            faulty = c["reference"] is not None
            status = details["status"]
            answer = {}
            if details["format"] == "fenced_json":
                answer = json.loads(row["raw"].strip()[7:-3])
            elif details["format"] == "plain_json":
                answer = json.loads(row["raw"])
            line = answer.get("line")
            alarm = bool(answer) and answer["issue"].lower() != "none"
            if not faulty:
                verdict = (
                    "false_alarm"
                    if alarm
                    else ("abstain" if status == "abstain" else "unusable")
                )
            elif not alarm:
                verdict = "abstain" if status == "abstain" else "unusable"
            elif line != item["line"]:
                verdict = "wrong_line"
            elif tag == "gpu" and key in EXCEPTIONS:
                verdict = "wrong_reason"
            else:
                check(tag == "gpu", "needs review")
                verdict = "detected"
            records.append(
                dict(
                    model=tag,
                    case_id=key,
                    family=c["family"],
                    faulty=faulty,
                    reported=line,
                    expected=item["line"],
                    verdict=verdict,
                    status=status,
                )
            )
            if faulty and status == "preview":
                jobs.append(
                    (tag, key, answer["replacement"], c["checks"], item["name"])
                )
    check(
        sha([hashlib.sha256(payload(job)).hexdigest() for job in jobs])
        == "ac47ae67306d30aa03bc5390dca803a29ccfa3a471ad8496e916d98005dc786e",
        "changed payload",
    )
    return records, jobs


def payload(job):
    tag, key, source, checks, name = job
    # Only strings and fixture literals are serialized here.
    return (
        f"source,checks,name = {repr((source, checks, name))}\n"
        + """
import copy,json,sys
assert sys.version_info[:3]==(3,12,10)
env={}
exec(compile(source,"<candidate>","exec"),env)
out=[]
for args,want in checks:
    try:
        got=env[name](*copy.deepcopy(args))
        out.append("P" if type(got) is type(want) and got==want else "F")
    except Exception:
        out.append("E")
print(json.dumps("".join(out)))
"""
    ).encode()


def run(docker, job, image):
    name = "rw-" + uuid.uuid4().hex
    cmd = [
        docker,
        "run",
        "--rm",
        "--name",
        name,
        "--pull=never",
        "-i",
        "--network=none",
        "--read-only",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--user=65534:65534",
        "--pids-limit=16",
        "--memory=128m",
        "--cpus=0.5",
        "--ulimit",
        "cpu=5:5",
        "--entrypoint",
        "python",
        image,
        "-I",
        "-S",
        "-B",
        "-",
    ]
    try:
        out = subprocess.run(
            cmd, input=payload(job), stdout=subprocess.PIPE, timeout=30, check=True
        )
    except subprocess.TimeoutExpired:
        subprocess.run([docker, "rm", "-f", name], timeout=10)
        raise
    result = json.loads(out.stdout)
    check(
        isinstance(result, str)
        and len(result) == len(job[3])
        and re.fullmatch("[PFE]+", result),
        "runner error",
    )
    return result


def metadata(job, image):
    return dict(
        model=job[0],
        case_id=job[1],
        image=image,
        sha256=hashlib.sha256(payload(job)).hexdigest(),
    )


def verify_records(rows, jobs, image, *, partial=False):
    check(
        len(rows) <= len(jobs) and (partial or len(rows) == len(jobs)), "record count"
    )
    for row, job in zip(rows, jobs):
        outcome = row.get("outcome")
        check(row == dict(metadata(job, image), outcome=outcome), "checkpoint mismatch")
        check(
            isinstance(outcome, str)
            and len(outcome) == len(job[3])
            and re.fullmatch("[PFE]+", outcome),
            "invalid outcome",
        )


def report():
    records, jobs = collect()
    shop = json.loads((ROOT.parent / "evidence/shop-isolated.json").read_text())
    check(accepted(shop), "shop controls")
    image = shop["recorded_hinted_preview"]["python_tests"]["image"]
    check(
        image == json.loads((ROOT / "isolated.json").read_text())["image"],
        "image mismatch",
    )
    rows = [
        json.loads(line) for line in (ROOT / "repairs.jsonl").read_text().splitlines()
    ]
    verify_records(rows, jobs, image)
    for tag in PINS:
        faults = [r for r in records if r["model"] == tag and r["faulty"]]
        results = {r["case_id"]: r["outcome"] for r in rows if r["model"] == tag}
        passed = [r for r in faults if set(results.get(r["case_id"], "")) == {"P"}]
        print(
            tag,
            len(passed),
            "of",
            len(faults),
            "tested",
            len(results),
            Counter("".join(results.values())),
            Counter(r["family"] for r in passed),
            "also diagnosed",
            sum(r["verdict"] == "detected" for r in passed),
        )


def main(docker):
    shop = json.loads((ROOT.parent / "evidence/shop-isolated.json").read_text())
    check(accepted(shop), "shop controls")
    image = shop["recorded_hinted_preview"]["python_tests"]["image"]
    records, jobs = collect()
    check(
        json.loads((ROOT / "comparison.json").read_text()) == records,
        "comparison changed",
    )
    check(Counter(j[0] for j in jobs) == {"gpu": 46, "cpu": 1}, "candidate count")
    execute_jobs(docker, jobs, image, "repairs.jsonl")


def execute_jobs(docker, jobs, image, filename):
    folder = ROOT.parents[2] / "private-phase6"
    folder.mkdir(exist_ok=True)
    path = folder / filename
    previous = (
        [json.loads(line) for line in path.read_text().splitlines()]
        if path.exists()
        else []
    )
    verify_records(previous, jobs, image, partial=True)
    for n, job in enumerate(jobs):
        tag, key = job[:2]
        meta = metadata(job, image)
        if n < len(previous):
            continue
        outcome = run(docker, job, image)
        with path.open("a", encoding="ascii") as f:
            print(json.dumps(dict(meta, outcome=outcome)), file=f)
        print(n + 1, tag, key, outcome, flush=True)
    print(len(jobs), "trials recorded", path)


if __name__ == "__main__":
    if sys.argv[1:] == ["--report"]:
        report()
    else:
        main(sys.argv[1])
