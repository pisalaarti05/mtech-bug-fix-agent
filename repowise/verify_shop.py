"""Replay a previously recorded preview and an intentionally wrong control."""

import argparse
import copy
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from src.repowise.validation import trial, scan

BASE = Path(__file__).parent


def accepted(results):
    expected = json.loads((BASE / "evidence/phase4.json").read_text())
    if results.keys() != expected.keys():
        return False
    images = set()
    for key, control in expected.items():
        actual = results[key]
        run = actual["python_tests"]
        image = run.get("image", "")
        if not re.fullmatch(r"sha256:[0-9a-f]{64}", image):
            return False
        images.add(image)
        required = dict(
            image=image,
            before=control["baseline"]["values"],
            after=control["candidate_checks"]["values"],
            status="passed" if key == "recorded_hinted_preview" else "failed",
        )
        if actual != control | {"python_tests": required}:
            return False
    return len(images) == 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--approve-copy", required=True, action="store_true")
    parser.add_argument("--docker", type=Path, help="Trusted local Docker executable")
    parser.add_argument("--save-controls", action="store_true")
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
    if not args.save_controls:
        print(json.dumps(results, indent=2))
        return
    folder = BASE.resolve().parents[1] / "private-phase4"
    folder.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = folder / f"shop-controls-{stamp}.json"
    with path.open("x", encoding="utf8") as stream:
        json.dump(results, stream, indent=2)
    print("Saved", path)
    for key, record in results.items():
        print(key, record["python_tests"]["status"])
    if not accepted(results):
        raise SystemExit("HOLD - isolated controls did not match.")
    print("PASS - both isolated controls and restoration matched.")


if __name__ == "__main__":
    main()
