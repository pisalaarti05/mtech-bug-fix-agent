"""Reproduce the paired development run with two local Qwen weights."""

import argparse
import json
from pathlib import Path
from src.repowise.providers import review, render, SYSTEM
from src.repowise.context import digest, canonical

BASE = Path(__file__).parent
CASES = ("shop", "shop-observed", "shop-issue")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("exe", type=Path)
    parser.add_argument("weights", type=Path, nargs=2)
    args = parser.parse_args()
    rows = []
    for i, key in enumerate(CASES):
        data = json.loads((BASE / "evidence" / (key + ".json")).read_text())
        p = data["evidence"]
        prev = data["review"]
        if (digest(canonical(p).encode()), render(p), SYSTEM) != (
            prev["input_sha256"],
            prev["prompt"],
            prev["system"],
        ):
            raise ValueError("changed development request")
        pair = []
        for model in args.weights[:: (-1 if i % 2 else 1)]:
            result = review(p, model, args.exe)
            if result.get("model_digest") in pair or not result.get("model_digest"):
                raise ValueError("need two different readable GGUF files")
            pair.append(result["model_digest"])
            rows.append(dict(case_id=key, **result))
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
