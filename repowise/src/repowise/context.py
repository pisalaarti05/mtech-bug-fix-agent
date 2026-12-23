"""Local issue ranking and bounded evidence. No imports from the selected repo."""

import ast
import builtins
import hashlib
import io
import json
import math
import re
import tokenize
import textwrap
from collections import Counter
from functools import lru_cache
from pathlib import Path
from .scan import linked, LIMIT


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def words(text):
    return re.findall(r"[a-z0-9]+", re.sub(r"([a-z])([A-Z])", r"\1 \2", text).lower())


@lru_cache(512)
def vector(text):
    # Sparse 1024-dimensional subword embedding, no fitted weights.
    v = Counter()
    for token in words(text):
        token = "^" + token + "$"
        for i in range(len(token) - 2):
            v[int(digest(token[i : i + 3].encode())[:4], 16) % 1024] += 1
    length = math.sqrt(sum(x * x for x in v.values()))
    return {k: x / length for k, x in v.items()}


def rank(items, query, embed=None):
    docs = [i["name"] + " " + i["source"][:500] for i in items]
    tokens = set(words(query))
    lex = [len(tokens.intersection(words(d))) for d in docs]
    if embed:
        q, *vs = embed([query, *docs])
        if len(vs) != len(docs):
            raise ValueError("embedding count")
        sim = [sum(a * b for a, b in zip(q, v, strict=True)) for v in vs]
    else:
        q = vector(query)
        sim = [sum(x * q.get(k, 0) for k, x in vector(d).items()) for d in docs]
    ranks = [{} for _ in items]
    for label, scores in [("lexical", lex), ("vector", sim)]:
        ordered = sorted(set(scores), reverse=True)
        for n, s in enumerate(scores):
            if s > 0:
                ranks[n][label] = ordered.index(s) + 1
    return sorted(
        [
            dict(i, ranks=r, score=sum(1 / (60 + x) for x in r.values()))
            for i, r in zip(items, ranks)
            if r
        ],
        key=lambda i: -i["score"],
    )


def inventory(root, report):
    items = []
    for f in report["files"]:
        rel = Path(f["path"])
        if (
            any(
                x.lower() in {"tests", "test", "references", "solutions"}
                for x in rel.parts
            )
            or rel.name.startswith("test_")
            or rel.name.endswith("_test.py")
        ):
            continue
        p = Path(root) / rel
        if (
            rel.is_absolute()
            or ".." in rel.parts
            or any(linked(x) for x in (p, *p.parents))
        ):
            raise ValueError("unsafe path")
        with p.open("rb") as stream:
            data = stream.read(LIMIT + 1)
        if digest(data) != f["sha256"]:
            raise ValueError("source changed, rescan")
        lines = data.decode(
            tokenize.detect_encoding(io.BytesIO(data).readline)[0]
        ).splitlines()
        for fn in f["functions"]:
            items.append(
                dict(
                    **fn,
                    path=f["path"],
                    sha256=f["sha256"],
                    source="\n".join(lines[fn["start"] - 1 : fn["end"]]),
                    warnings=[
                        w
                        for w in f["findings"]
                        if fn["start"] <= w["line"] <= fn["end"]
                    ],
                )
            )
    return items


def packet(root, report, issue="", finding=None, embed=None, *, legacy=False, extended=False):
    budget = 6500 if extended else 1450
    helper_budget = 6400 if extended else 1350
    items = inventory(root, report)
    if finding:
        choices = [i for i in items if any(w["id"] == finding for w in i["warnings"])]
        if not choices:
            raise ValueError("no eligible enclosing function")
        target = min(choices, key=lambda i: i["end"] - i["start"])
    else:
        if not issue.strip():
            raise ValueError("issue or finding required")
        ranked = rank(items, issue, embed)
        if not ranked:
            raise ValueError("no matching function")
        target = ranked[0]
    result = dict(
        issue=issue,
        target=target,
        definitions=[],
        missing=[],
        scan_errors=len(report["errors"]),
        skipped=len(report["skipped"]),
        ranking="external" if embed else "trigram",
    )
    tree = ast.parse(textwrap.dedent(target["source"]))
    calls = sorted(
        {
            n.func.id
            for n in ast.walk(tree)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
        }
    )
    for name in calls:
        matches = [
            i
            for i in items
            if i["name"] == name
            and (i["path"], i["start"]) != (target["path"], target["start"])
        ]
        if not legacy and not matches and name in vars(builtins):
            continue
        if len(matches) != 1:
            result["missing"].append(name + ": unresolved or ambiguous")
        elif (
            len(result["definitions"]) >= 2
            or len(
                canonical(
                    result | {"definitions": result["definitions"] + matches}
                ).encode()
            )
            > helper_budget
        ):
            result["missing"].append(name + ": budget")
        else:
            result["definitions"].extend(matches)
    if len(canonical(result).encode()) > budget:
        raise ValueError("context exceeds selected review budget")
    return result
