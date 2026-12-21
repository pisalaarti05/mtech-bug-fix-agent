"""Validate one complete local replay. Retain the raw log outside the repo."""
from collections import Counter
import csv
import json
from pathlib import Path
import sys
import zipfile
from hashlib import sha256

from public_controls import classify

HERE = Path(__file__).resolve().parent
ARMS = ("no_retrieval", "retrieval")
BASE = ("buggy1", "buggy2", "developer1", "developer2")


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def require(ok, key):
    if not ok:
        raise ValueError(str(key))


def parse(path):
    runs, unchanged = {}, set()
    for line in path.read_text(encoding="utf8").splitlines():
        parts = line.split()
        if not parts:
            continue
        if parts[0] == "CONTROL":
            _, fp, label, verdict, payload = line.split(" ", 4)
            key = fp, label
            require(key not in runs, key)
            runs[key] = verdict, json.loads(payload)
        elif len(parts) == 3 and parts[2] == "unchanged":
            key = tuple(parts[:2])
            require(key not in unchanged, key)
            unchanged.add(key)
        elif len(parts) > 1 and parts[1] == "unresolved":
            raise ValueError(f"worker incomplete: {parts[0]}")
    return runs, unchanged


def decide(row, runs, unchanged, eligible):
    fp, arm = row["fingerprint"], row["arm"]
    key = fp, arm + "1"
    if (fp, arm) in unchanged:
        require(row["full_check"] == "unchanged" and key not in runs, key)
        require(runs[fp, "buggy1"][1]["disk"] == row["applied_sha256"], key)
        return "no_op", "Unchanged buggy module"
    verdict, e = runs[key]
    require(e["disk"] == row["applied_sha256"], key)
    require(e["disk"] != runs[fp, "buggy1"][1]["disk"], key)
    if verdict == "syntax":
        return "syntax", "{} line {}".format(*e["syntax"])
    if verdict == "pass":
        repeat, other = runs[fp, arm + "2"]
        require(other["disk"] == e["disk"], key)
        if repeat != "pass":
            return "unresolved", "Conflicting repeat"
        if eligible:
            return "verified_pass", "Two verified exact-ID passes"
        return "diagnostic_pass", "Two passes outside strict preflight"
    if verdict == "assertion":
        return "assertion_failure", "Designated assertion failed"
    if verdict == "collection" and e["errors"] and e["loads"] and eligible:
        return "candidate_collection", "Collection failed after loading the changed module"
    if verdict == "collection":
        return "unresolved", "Collection or selection error without conclusive attribution"
    if verdict == "unverified_import":
        if e.get("attribute") == ["module", "Socket"] and e["loads"] and not e["calls"]:
            return "unresolved", "Socket missing at test call; loaded source matched but zero module calls"
        return "unresolved", "Missing module or execution proof"
    if e.get("exception"):
        return "unresolved", "Test raised " + e["exception"][0]
    return "unresolved", "Incomplete test evidence"


def verify(path):
    runs, unchanged = parse(path)
    rows = read_csv(HERE / "replay.csv")
    tasks = {t["fingerprint"]: t for t in read_csv(HERE.parent / "protocol/goldset-evaluation-sample.csv")}
    public = {(e["fingerprint"], e["run"]): e for e in read_csv(HERE / "preflight.csv")}
    fps = {r["fingerprint"] for r in rows}
    require(len(rows) == 56 and len(fps) == 28 and
            {(r["fingerprint"], r["arm"]) for r in rows} == {(fp, a) for fp in fps for a in ARMS},
            "candidate keys")
    expected = {(fp, name) for fp in fps for name in BASE}
    for row in rows:
        fp, arm = row["fingerprint"], row["arm"]
        if (fp, arm) not in unchanged:
            expected.add((fp, arm + "1"))
            if runs[fp, arm + "1"][0] == "pass":
                expected.add((fp, arm + "2"))
    require(set(runs) == expected, expected.symmetric_difference(runs))
    require(unchanged == {(r["fingerprint"], r["arm"]) for r in rows if r["full_check"] == "unchanged"},
            "unchanged keys")
    paths = {r["fingerprint"]: r["path"] for r in rows}
    evidence = []
    for key, (verdict, e) in sorted(runs.items()):
        fp, label = key
        t = tasks[fp]
        require(e["python"] == "3.13.18" and e["packages"]["pytest"] == "8.4.2", key)
        if key in public:
            require(public[key]["disk"] == e["disk"] and public[key]["verdict"] == verdict, key)
        ids = t["fail_to_pass"].split("|")
        require(classify(e, t["module"].removesuffix(".__init__"), paths[fp], ids, e["disk"]) == verdict, key)
        if verdict in ("assertion", "pass"):
            require(len(ids) == len(set(ids)) and ids and e["loads"][0][2] == e["disk"], key)
        evidence.append(dict(fingerprint=fp, run=label, verdict=verdict, disk=e["disk"],
                             loads=len(e["loads"]), origin_match=e.get("origin") == "/case/" + paths[fp],
                             digest_match=bool(e["loads"]) and
                             all(item[2] == e["disk"] for item in e["loads"]),
                             module_calls=e["calls"], exact_ids=sorted(e["collected"]) == sorted(ids),
                             phases=len(e["reports"]), errors=e["errors"], exit=e.get("exit", ""),
                             exception=e.get("exception", [""])[0], syntax_line=e.get("syntax", ["", ""])[1]))
    for r in rows:
        fp = r["fingerprint"]
        outcomes = [runs[fp, k][0] for k in BASE]
        eligible = outcomes == ["assertion", "assertion", "pass", "pass"]
        require(eligible == (r["preflight"] == "eligible"), fp)
        status, reason = decide(r, runs, unchanged, eligible)
        r.update(v2_status=status, reason=reason, evidence="private_evidence.csv#" + fp)
    return rows, evidence


def archive_checks(rows, archive):
    require(sha256(archive.read_bytes()).hexdigest() ==
            "311c794483f466a5558b1fc736a05dbf480143e2f20a0b8fcb5c62e9079e3cf7", "wrong archive")
    with zipfile.ZipFile(archive) as z:
        for row in rows:
            fp, arm = row["fingerprint"], row["arm"]
            name, = [n for n in z.namelist() if n.endswith(f"_{fp}_{arm}.json")]
            d = json.loads(z.read(name))
            target = d["prompt"].split("\nBUGGY CODE TO REPLACE:\n", 1)[1].split(
                "\n\nReturn only the complete corrected replacement", 1)[0]
            code = d["model_response"]
            require(sha256(code.encode()).hexdigest() == row["extracted_sha256"], name)
            require((target == code) == (row["v2_status"] == "no_op"), name)
            row.update(fence_markers=code.count(chr(96) * 3),
                       target_chars=len(target), replacement_chars=len(code))


def main(path, archive):
    rows, evidence = verify(path)
    archive_checks(rows, archive)
    for name, data in [("private_evidence.csv", evidence), ("replay.csv", rows)]:
        with (HERE / name).open("w", encoding="utf8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=data[0], lineterminator="\n")
            w.writeheader()
            w.writerows(data)
    print("Worker reports:", len(evidence))
    print(Counter((r["preflight"], r["arm"], r["v2_status"]) for r in rows))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
