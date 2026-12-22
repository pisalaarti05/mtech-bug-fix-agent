"""Replay a previously recorded preview and an intentionally wrong control."""

import argparse
import copy
import json
from pathlib import Path
from src.repowise.validation import trial, scan

BASE = Path(__file__).parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--approve-copy", required=True, action="store_true")
    parser.add_argument("--docker", type=Path, help="Trusted local Docker executable")
    args = parser.parse_args()
    root = BASE / "examples/shop"
    report = scan(root)
    d = json.loads((BASE / "evidence/shop-issue.json").read_text())
    wrong = copy.deepcopy(d["review"])
    wrong["answer"]["replacement"] = (
        "def order_total(price):\n    return price * delivery_fee(price)"
    )
    results = {}
    for key, r in [
        ("recorded_hinted_preview", d["review"]),
        ("authored_negative_control", wrong),
    ]:
        results[key] = trial(
            root,
            report,
            d["evidence"],
            r,
            approved=args.approve_copy,
            docker=args.docker,
        )
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
