"""Join sanitized public runner output to private static screening by fingerprint."""
from collections import defaultdict, Counter
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
STRUCTURE = {
    "adafruit/Adafruit_Blinka": "SPI class missing; only write_readinto defined",
    "jfhbrook/pyee": "EventEmitter missing; only remove_all_listeners defined",
    "maldoinc/wireup": "DependencyContainer missing; only __create_instance defined",
    "tkem/cachetools": "_DescriptorBase renamed DescriptorBase",
    "miguelgrinberg/python-engineio": "Socket class missing; only close defined",
}


def main(log):
    results = defaultdict(dict)
    for line in Path(log).read_text(encoding="utf8").splitlines():
        if " CONTROL " not in line:
            continue
        fp, label, verdict, payload = line.split(" CONTROL ", 1)[1].split(" ", 3)
        e = json.loads(payload)
        if label in results[fp]:
            raise ValueError("duplicate control")
        results[fp][label] = verdict, e
    with (HERE / "screen.csv").open() as f:
        rows = list(csv.DictReader(f))
    if len({(r["fingerprint"], r["arm"]) for r in rows}) != 56:
        raise ValueError("missing or duplicate candidate")
    for r in rows:
        fp = r["fingerprint"]
        runs = results[fp]
        labels = ["buggy1", "buggy2", "developer1", "developer2"]
        outcomes = [runs.get(key, ("missing", {}))[0] for key in labels]
        eligible = outcomes == ["assertion", "assertion", "pass", "pass"]
        first = runs.get("buggy1", ("", {}))[1]
        exception = first.get("exception", ["none"])[0]
        r.update(preflight="eligible" if eligible else "excluded_or_unknown",
                 controls="/".join(outcomes), buggy_exception=exception,
                 node_count=len(first.get("collected", [])), evidence="preflight.csv#" + fp)
        check = r["full_check"]
        if check == "unchanged":
            status, reason = "no_op", "Exact substitution leaves buggy module unchanged"
        elif check != "compiles":
            status, reason = "static_rejection", "Python 3.12.10 full module: " + check
        elif fp == "ef8289b71c6cbf6a":
            for i in ("1", "2"):
                verdict, e = runs[r["arm"] + i]
                if verdict != "pass" or e["disk"] != r["applied_sha256"] or e["disk"] != e["loads"][0][2]:
                    raise ValueError("missing pathfinding proof")
            status, reason = "diagnostic_pass", "Two clean passes; buggy AttributeError excludes scoring"
        else:
            status, reason = "unresolved", STRUCTURE.get(r["repository"], "Private isolated replay pending")
        r.update(v2_status=status, reason=reason)
    with (HERE / "replay.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with (HERE / "preflight.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["fingerprint", "run", "verdict", "python", "disk", "loads", "calls",
                    "exception", "exit", "collected", "reports", "errors", "packages"])
        for fp, runs in sorted(results.items()):
            for label, (status, e) in runs.items():
                w.writerow([fp, label, status, e["python"], e["disk"], json.dumps(e["loads"]),
                            e["calls"], json.dumps(e.get("exception")), e["exit"],
                            json.dumps(e["collected"]), json.dumps(e["reports"]), e["errors"],
                            json.dumps(e["packages"])])
    print(len(results), sum(map(len, results.values())))
    print(Counter((r["preflight"], r["arm"], r["v2_status"]) for r in rows))


if __name__ == "__main__":
    main(sys.argv[1])
