"""Describe the historical replay only. No scores for the new experiment."""
from collections import Counter
from pathlib import Path
from verify_private import read_csv, require, ARMS

HERE = Path(__file__).resolve().parent


def summarize(rows):
    require(rows and "fence_markers" in rows[0], "run verify_private.py first")
    pairs = {}
    for row in rows:
        pair = pairs.setdefault(row["fingerprint"], {})
        require(row["arm"] not in pair, "duplicate arm")
        pair[row["arm"]] = row
    require(len(pairs) == 28, "expected 28 pairs")
    eligible = []
    for fp, pair in pairs.items():
        require(set(pair) == set(ARMS), fp)
        a, b = (pair[arm] for arm in ARMS)
        require(a["preflight"] == b["preflight"], fp)
        if a["preflight"] == "eligible":
            eligible.append((a["v2_status"], b["v2_status"]))
    require(eligible, "no eligible pairs")
    print("Eligible pairs", len(eligible))
    for arm in ARMS:
        subset = [r for r in rows if r["arm"] == arm]
        setup = [r for r in subset if r["v1_stage"] == "post_replacement_test_setup"]
        require(len(setup) == 15, arm)
        for name, data in [("all", subset), ("v1 setup", setup),
                           ("eligible", [r for r in subset if r["preflight"] == "eligible"])]:
            print(arm, name, Counter(r["v2_status"] for r in data))
    print("Joint outcomes (target only, BM25)", Counter(eligible))
    limits = []
    for column in zip(*eligible):
        low = column.count("verified_pass")
        high = low + column.count("unresolved")
        limits.append((low, high))
    (a_min, a_max), (b_min, b_max) = limits
    print("Success count ranges", limits)
    print("BM25 minus target-only percentage point bounds",
          (b_min - a_max)*100/len(eligible), (b_max - a_min)*100/len(eligible))


if __name__ == "__main__":
    summarize(read_csv(HERE / "replay.csv"))
