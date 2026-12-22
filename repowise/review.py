"""Read-only review of one target. No automatic remote fallback."""

import argparse
import json
import sys
from functools import partial
from src.repowise.scan import scan
from src.repowise.context import packet
from src.repowise.providers import discover, embeddings, review


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?")
    parser.add_argument("--issue", default="")
    parser.add_argument("--finding")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--embed")
    parser.add_argument("--model")
    parser.add_argument("--exe")
    args = parser.parse_args()
    if args.list:
        print(json.dumps(discover(), indent=2))
        return
    if not args.root:
        parser.error("select repository")
    report = scan(args.root)
    evidence = packet(
        args.root,
        report,
        args.issue,
        args.finding,
        partial(embeddings, args.embed) if args.embed else None,
    )
    result = dict(evidence=evidence, summary=report["summary"])
    if args.model:
        result["review"] = review(evidence, args.model, args.exe)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError) as e:
        sys.exit("Review unavailable: " + str(e))
