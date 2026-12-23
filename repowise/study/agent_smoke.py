"""Small prospective local integration smoke; never execute model code on host."""

import ast
import json
import sys
import tempfile
from pathlib import Path
from src.repowise.agents import run_team, local_generator, TEAM_SYSTEM
from src.repowise.context import packet, canonical, digest
from src.repowise.scan import scan
from src.repowise.providers import validate

ROOT = Path(__file__).resolve().parent
EXPECTED_SYSTEM = (
    "RepoWise team v1: diagnosis, repair, independent review; local structural gate."
)
CASES = [
    dict(
        id="AS01",
        name="subtotal",
        faulty=True,
        source="def subtotal(values):\n    return sum(values) - 1\n",
        requirement="Return the sum of all values, including zero for an empty list.",
        checks=[([(2, 3)], 5), ([[]], 0), ([[-2, 7]], 5)],
    ),
    dict(
        id="AS02",
        name="summarize_orders",
        faulty=True,
        source="""def summarize_orders(orders):
    total = 0
    count = 0
    skipped = 0
    smallest = None
    largest = None
    for order in orders:
        if order.get('cancelled', False):
            skipped += 1
            continue
        amount = order.get('amount', 0)
        if amount <= 0:
            skipped += 1
            continue
        count += 1
        total -= amount
        if smallest is None or amount < smallest:
            smallest = amount
        if largest is None or amount > largest:
            largest = amount
    average = total / count if count else 0
    return {'total': total, 'count': count, 'skipped': skipped,
            'smallest': smallest, 'largest': largest, 'average': average}
""",
        requirement="Summarize non-cancelled orders with positive amounts. Total is the sum of valid amounts; count, skipped, smallest, largest and average must reflect valid orders. Empty valid set returns total/count/average zero and extrema None.",
        checks=[
            (
                [[{"amount": 10}, {"amount": 20}, {"amount": 1, "cancelled": True}]],
                {
                    "total": 30,
                    "count": 2,
                    "skipped": 1,
                    "smallest": 10,
                    "largest": 20,
                    "average": 15.0,
                },
            ),
            (
                [[]],
                {
                    "total": 0,
                    "count": 0,
                    "skipped": 0,
                    "smallest": None,
                    "largest": None,
                    "average": 0,
                },
            ),
            (
                [[{"amount": -1}, {"amount": 4}]],
                {
                    "total": 4,
                    "count": 1,
                    "skipped": 1,
                    "smallest": 4,
                    "largest": 4,
                    "average": 4.0,
                },
            ),
        ],
    ),
    dict(
        id="AS03",
        name="clamp",
        faulty=False,
        source="def clamp(value, low, high):\n    return max(low, min(value, high))\n",
        requirement="Clamp value to inclusive low and high bounds, assuming low <= high.",
        checks=[([4, 0, 10], 4), ([-2, 0, 10], 0), ([12, 0, 10], 10)],
    ),
    dict(
        id="AS04",
        name="summarize_stock",
        faulty=False,
        source="""def summarize_stock(items):
    available = 0
    rejected = 0
    inventory_value = 0
    categories = {}
    for item in items:
        quantity = item.get('quantity', 0)
        price = item.get('price', 0)
        if quantity <= 0 or price < 0:
            rejected += 1
            continue
        category = item.get('category', 'other')
        available += quantity
        inventory_value += quantity * price
        if category not in categories:
            categories[category] = 0
        categories[category] += quantity
    return {'available': available, 'rejected': rejected,
            'inventory_value': inventory_value, 'categories': categories}
""",
        requirement="Reject items with nonpositive quantity or negative price. Sum valid quantities and quantity-times-price; count rejected items and aggregate valid quantities by category (default other).",
        checks=[
            (
                [
                    [
                        {"quantity": 2, "price": 5, "category": "a"},
                        {"quantity": 3, "price": 2, "category": "a"},
                        {"quantity": 0, "price": 5},
                    ]
                ],
                {
                    "available": 5,
                    "rejected": 1,
                    "inventory_value": 16,
                    "categories": {"a": 5},
                },
            ),
            (
                [[]],
                {"available": 0, "rejected": 0, "inventory_value": 0, "categories": {}},
            ),
            (
                [[{"quantity": 2, "price": 0}, {"quantity": 1, "price": -1}]],
                {
                    "available": 2,
                    "rejected": 1,
                    "inventory_value": 0,
                    "categories": {"other": 2},
                },
            ),
        ],
    ),
]
# First check AS01 passes a list of values as one positional argument.
CASES[0]["checks"][0] = ([[2, 3]], 5)
PINS = digest(canonical(CASES).encode())


def put(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf8")
    tmp.replace(path)


def fixture(c):
    # Only authored code: validate before model calls. Never call this for a candidate.
    node = ast.parse(c["source"])
    env = {}
    exec(compile(node, "<authored smoke>", "exec"), env)
    outcomes = []
    for args, expected in c["checks"]:
        got = env[c["name"]](*args)
        outcomes.append("P" if got == expected and type(got) is type(expected) else "F")
    result = "".join(outcomes)
    if ("F" in result) != c["faulty"]:
        raise ValueError("bad fixture")
    return result


def generate(out, model, exe):
    if TEAM_SYSTEM != EXPECTED_SYSTEM:
        raise ValueError("Prompt version mismatch; do not mix existing checkpoints")
    out.mkdir(parents=True, exist_ok=True)
    generator = local_generator(model, exe)
    for c in CASES:
        before = fixture(c)
        target = out / (c["id"] + ".json")
        if target.exists():
            old = json.loads(target.read_text(encoding="utf8"))
            if old["pin"] != PINS or old["result"]["system"] != EXPECTED_SYSTEM:
                raise ValueError("Frozen fixture mismatch")
            print("REUSE", c["id"], flush=True)
            continue
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "fixture.py").write_text(c["source"], encoding="utf8")
            evidence = packet(
                root, scan(root), c["name"] + ": " + c["requirement"], extended=True
            )
            answer = run_team(
                evidence,
                generator,
                model=model.name,
                progress=lambda role: print(c["id"], role, flush=True),
            )
            record = dict(
                pin=PINS,
                id=c["id"],
                faulty=c["faulty"],
                lines=len(c["source"].splitlines()),
                baseline=before,
                evidence=evidence,
                result=answer,
            )
            put(target, record)
            print(
                c["id"],
                answer["status"],
                len(answer["agents"]),
                answer["seconds"],
                flush=True,
            )


def verify(out):
    from study.repairs import run

    image = json.loads((ROOT / "isolated.json").read_text(encoding="utf8"))["image"]
    import subprocess

    subprocess.run(
        ["docker", "image", "inspect", image], stdout=subprocess.DEVNULL, check=True
    )
    rows = []
    for c in CASES:
        row = json.loads((out / (c["id"] + ".json")).read_text(encoding="utf8"))
        if row["pin"] != PINS or row["result"]["system"] != EXPECTED_SYSTEM:
            raise ValueError("Frozen fixture mismatch")
        ans = row["result"]
        p = row["evidence"]
        candidate = ans.get("answer")
        if candidate is None:
            candidate = next(
                (
                    x.get("answer")
                    for x in ans["agents"]
                    if x["agent"] == "Patch engineer" and x.get("status") == "ok"
                ),
                None,
            )
        outcome = None
        if candidate:
            try:
                eligible = validate(candidate, p["target"]) == "preview"
            except (ValueError, SyntaxError, TypeError, IndexError):
                eligible = False
            if eligible:
                outcome = run(
                    "docker",
                    ("team", c["id"], candidate["replacement"], c["checks"], c["name"]),
                    image,
                )
        if ans["status"] == "preview" and outcome is None:
            raise ValueError("Missing verification for preview")
        summary = dict(
            id=c["id"],
            faulty=c["faulty"],
            lines=row["lines"],
            baseline=row["baseline"],
            decision=ans["status"],
            calls=len(ans["agents"]),
            seconds=ans["seconds"],
            candidate_tests=outcome,
            verified_preview=ans["status"] == "preview"
            and outcome is not None
            and set(outcome) == {"P"},
        )
        rows.append(summary)
        print(summary, flush=True)
    # Release gate: bounded, all previews test-passing; at least one real repaired defect; no final clean preview.
    passed = (
        all(
            x["calls"] <= 3
            and x["decision"] not in ("cancelled", "invalid")
            and (x["decision"] != "preview" or x["verified_preview"])
            for x in rows
        )
        and any(x["faulty"] and x["verified_preview"] for x in rows)
        and all(x["faulty"] or x["decision"] != "preview" for x in rows)
    )
    put(out / "summary.json", dict(pin=PINS, gate_passed=passed, rows=rows))
    print("RELEASE GATE", passed, flush=True)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit("generate OUT MODEL EXE | verify OUT")
    mode = sys.argv[1]
    out = Path(sys.argv[2]).resolve()
    if mode == "generate":
        generate(out, Path(sys.argv[3]).resolve(), Path(sys.argv[4]).resolve())
    elif mode == "verify":
        verify(out)
    else:
        raise SystemExit("Unknown mode")
