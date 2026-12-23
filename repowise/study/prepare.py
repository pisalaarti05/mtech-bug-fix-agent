"""Development-only preflight. Execute bundled authored cases only, never model output."""

import ast
import copy
import hashlib
import json
import platform
import random
import sys
import tempfile
from collections import Counter
from pathlib import Path


from study.cases import CASES
from examples.controls import CASES as PILOT
from src.repowise.scan import scan
from src.repowise.context import canonical, packet as _packet
from functools import partial
packet = partial(_packet, legacy=True)
from src.repowise.providers import render, SYSTEM

BASE = Path(__file__).resolve().parent
SEED = 22122026
FAMILIES = (
    "undefined_name",
    "mutable_default",
    "duplicate_key",
    "boundary",
    "aggregation",
)
MISSING = (
    "lastname",
    "weight",
    "event",
    "name",
    "deficit",
    "cleaned",
    "settings",
    "remainder",
    "threshold",
    "multiplier",
)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(obj):
    return hashlib.sha256(canonical(obj).encode()).hexdigest()


def structure(src):
    return ast.dump(ast.parse(src))


def replay(c, field, missing):
    src = c[field]
    node = ast.parse(src)
    require(
        len(node.body) == 1 and isinstance(node.body[0], ast.FunctionDef),
        "single function required",
    )
    func = node.body[0]
    scope = {}
    exec(compile(node, "<authored>", "exec"), scope)
    outcomes = []
    for args, want in c["checks"]:
        try:
            got = scope[func.name](*copy.deepcopy(args))
        except NameError as e:
            require(
                field == "source" and missing and e.name == missing,
                "unexpected NameError",
            )
            outcomes.append("N")
        else:
            outcomes.append("P" if type(got) is type(want) and got == want else "F")
    return "".join(outcomes)


def validate():
    require(
        platform.python_version() == "3.12.10" and sys.flags.optimize == 0,
        "use Python 3.12.10 without -O",
    )
    require(len(CASES) == 70, "wrong size")
    seen = {structure(s) for _, a, b, _ in PILOT.values() for s in (a, b) if s}
    for path in (BASE.parent / "examples/shop").glob("*.py"):
        for fn in ast.parse(path.read_text()).body:
            if isinstance(fn, ast.FunctionDef):
                seen.add(structure(ast.unparse(fn)))
    families = Counter()
    rows = []
    names = set()
    for c in CASES:
        family = c["family"]
        bad = c["reference"] is not None
        name = ast.parse(c["source"]).body[0].name
        require(
            name not in names
            and len(c["checks"]) >= 3
            and len({sha(x) for x in c["checks"]}) >= 2,
            name,
        )
        names.add(name)
        for s in (c["source"], c["reference"]):
            if s is not None:
                key = structure(s)
                require(
                    key not in seen and "[[" not in s, name + " duplicate or unexpanded"
                )
                seen.add(key)
        missing = (
            MISSING[families[family, True]]
            if family == "undefined_name" and bad
            else None
        )
        families[family, bad] += 1
        before = replay(c, "source", missing)
        after = replay(c, "reference", None) if bad else None
        require(before == replay(c, "source", missing), name + " nondeterministic")
        if bad:
            require(
                ("N" if missing else "F") in before and set(after) == {"P"},
                name + " failed oracle " + before + " " + after,
            )
            require(
                c["source"].splitlines()[c["line"] - 1]
                != c["reference"].splitlines()[c["line"] - 1],
                name + " wrong location",
            )
            if family == "mutable_default":
                require(before.startswith("PF"), name + " no carryover")
        else:
            require(
                set(before) == {"P"} and c["line"] is None, name + " faulty control"
            )
        rows.append(dict(case=c, before=before, after=after, missing=missing))
    require(
        families
        == Counter({(f, b): 10 if b else 4 for f in FAMILIES for b in [True, False]}),
        "family quota",
    )
    random.Random(SEED).shuffle(rows)
    for n, row in enumerate(rows, 1):
        row["id"] = f"RW{n:03d}"
    return rows


def build():
    rows = validate()
    artifacts = []
    manifest = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for row in rows:
            (root / (row["id"] + ".py")).write_bytes(row["case"]["source"].encode())
        report = scan(root)
        require(
            not report["errors"] and report["summary"]["scanned"] == 70,
            "incomplete scan",
        )
        for row, f in zip(rows, report["files"], strict=True):
            c = row["case"]
            key = row["id"]
            require(f["path"] == key + ".py", key)
            # Only one file is visible to retrieval. Do not mix unrelated cases.
            p = packet(
                root,
                dict(files=[f], errors=[], skipped=[]),
                f["functions"][0]["name"] + ": " + c["task"],
            )
            require(
                p["target"]["source"] == c["source"].rstrip() and not p["definitions"],
                key + " target",
            )
            prompt = render(p)
            require(
                len(prompt.encode()) <= 1450 and "<|" not in prompt, key + " budget"
            )
            request = dict(
                case_id=key, system=SYSTEM, prompt=prompt, input_sha256=sha(p)
            )
            artifacts.append(request)
            manifest.append(
                dict(
                    case_id=key,
                    name=f["functions"][0]["name"],
                    family=c["family"],
                    line=c["line"],
                    missing_name=row["missing"],
                    before=row["before"],
                    reference=row["after"],
                    case_sha256=sha(c),
                    request_sha256=sha(request),
                )
            )
    return artifacts, dict(
        seed=SEED,
        python=platform.python_version(),
        ruff=report["ruff"],
        rules=report["rules"],
        cases=manifest,
        batch_sha256=sha(artifacts),
        case_count=len(rows),
        checks=sum(len(i["before"]) for i in manifest),
        reference_checks=sum(len(i["reference"] or "") for i in manifest),
    )


def main():
    requests, manifest = build()
    if sys.argv[1:] == ["--write"]:
        for name, obj in [
            ("inputs.jsonl", requests),
            ("audit.jsonl", manifest["cases"]),
        ]:
            (BASE / name).write_bytes(
                "".join(canonical(x) + "\n" for x in obj).encode()
            )
        (BASE / "summary.json").write_bytes(
            (
                json.dumps(
                    {k: v for k, v in manifest.items() if k != "cases"}, indent=2
                )
                + "\n"
            ).encode()
        )
    else:
        for name, expected in [
            ("inputs.jsonl", requests),
            ("audit.jsonl", manifest["cases"]),
        ]:
            require(
                [
                    json.loads(line)
                    for line in (BASE / name).read_text(encoding="utf8").splitlines()
                ]
                == expected,
                name + " changed",
            )
        require(
            json.loads((BASE / "summary.json").read_text())
            == {k: v for k, v in manifest.items() if k != "cases"},
            "summary changed",
        )
    print({k: v for k, v in manifest.items() if k != "cases"})
    for family in FAMILIES:
        group = [x for x in manifest["cases"] if x["family"] == family]
        print(
            family,
            Counter(x["before"] for x in group if x["reference"]),
            sum(x["reference"] is None for x in group),
        )


if __name__ == "__main__":
    main()
