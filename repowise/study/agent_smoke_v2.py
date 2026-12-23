"""Prospective development smoke for prompt v2. No case from v1 is repeated."""

import sys
from pathlib import Path
from study import agent_smoke as smoke
from src.repowise.context import canonical, digest

CASES = [
    dict(
        id="AS05",
        name="discounted_price",
        faulty=True,
        source="def discounted_price(price, discount):\n    return price + discount\n",
        requirement="Return the original price minus the discount.",
        checks=[([100, 20], 80), ([40, 0], 40), ([10, 10], 0)],
    ),
    dict(
        id="AS06",
        name="invoice_summary",
        faulty=True,
        source="""def invoice_summary(lines):
    accepted = 0
    rejected = 0
    subtotal = 0
    for line in lines:
        quantity = line.get('quantity', 0)
        unit_price = line.get('unit_price', 0)
        if quantity <= 0 or unit_price < 0:
            rejected += 1
            continue
        accepted += 1
        subtotal += quantity
    tax = subtotal * 0.1
    return {'accepted': accepted, 'rejected': rejected,
            'subtotal': subtotal, 'tax': tax, 'total': subtotal + tax}
""",
        requirement="For valid items with positive quantity and nonnegative unit price, subtotal is the sum of quantity multiplied by unit price. Add 10 percent tax. Count valid and rejected items. Empty list has zero totals.",
        checks=[
            (
                [[{"quantity": 2, "unit_price": 10}, {"quantity": 3, "unit_price": 5}]],
                {
                    "accepted": 2,
                    "rejected": 0,
                    "subtotal": 35,
                    "tax": 3.5,
                    "total": 38.5,
                },
            ),
            (
                [[]],
                {"accepted": 0, "rejected": 0, "subtotal": 0, "tax": 0.0, "total": 0.0},
            ),
            (
                [[{"quantity": -1, "unit_price": 5}, {"quantity": 2, "unit_price": 5}]],
                {
                    "accepted": 1,
                    "rejected": 1,
                    "subtotal": 10,
                    "tax": 1.0,
                    "total": 11.0,
                },
            ),
        ],
    ),
    dict(
        id="AS07",
        name="is_eligible",
        faulty=False,
        source="def is_eligible(age, active):\n    return age >= 18 and active\n",
        requirement="Return true only when the person is at least 18 and active, assuming active is a Boolean.",
        checks=[([18, True], True), ([17, True], False), ([30, False], False)],
    ),
]

if __name__ == "__main__":
    smoke.CASES = CASES
    smoke.EXPECTED_SYSTEM = "RepoWise team v2: diagnosis, repair, independent review; local structural gate."
    smoke.PINS = digest(canonical(CASES).encode())
    mode = sys.argv[1]
    out = Path(sys.argv[2]).resolve()
    if mode == "generate":
        smoke.generate(out, Path(sys.argv[3]).resolve(), Path(sys.argv[4]).resolve())
    elif mode == "verify":
        smoke.verify(out)
    else:
        raise SystemExit("Unknown mode")
