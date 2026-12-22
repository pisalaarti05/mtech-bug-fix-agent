"""Secondary trials only. Bind each reviewed batch to the exact ordered Docker inputs."""

import hashlib
import json
import sys
from study.extension import local_report
from study.repairs import ROOT, accepted, check, execute_jobs, sha, payload, CASES

REVIEWED = "d38559e07f1f9c25a553d49718d789ba168250822a3dfbc9ccb30aedac87730a"


def prepare():
    fixtures = {sha(c): c for c in CASES}
    audit = list(map(json.loads, (ROOT / "audit.jsonl").read_bytes().splitlines()))
    jobs = []
    for mode in ("deep-schema", "qwen-schema"):
        folder = ROOT / mode
        summary = local_report(folder)
        rows = list(map(json.loads, (folder / "local.jsonl").read_bytes().splitlines()))
        for d, r, a in zip(summary["details"], rows, audit, strict=True):
            if a["reference"] is not None and d["status"] == "preview":
                source = json.loads(r["raw"])["replacement"]
                jobs.append(
                    (
                        mode,
                        a["case_id"],
                        source,
                        fixtures[a["case_sha256"]]["checks"],
                        a["name"],
                    )
                )
    return jobs


def fingerprint(jobs):
    return sha([hashlib.sha256(payload(j)).hexdigest() for j in jobs])


def main(docker):
    controls = json.loads((ROOT.parent / "evidence/shop-isolated.json").read_bytes())
    check(accepted(controls), "shop controls")
    jobs = prepare()
    check(fingerprint(jobs) == REVIEWED, "unreviewed payloads")
    execute_jobs(
        docker,
        jobs,
        controls["recorded_hinted_preview"]["python_tests"]["image"],
        "schema-repairs.jsonl",
    )


if __name__ == "__main__":
    main(sys.argv[1])
