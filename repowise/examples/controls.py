"""Original development cases only. Each row has intent, source, oracle and test."""

CASES = {
    "a": (
        "Return twice the number n.",
        "def double(n):\n    return number * 2",
        "def double(n):\n    return n * 2",
        "double(4) == 8 and double(-2) == -4",
    ),
    "b": (
        "Append x to items. Omitted items must start fresh on every call.",
        "def add(x, items=[]):\n    items.append(x)\n    return items",
        "def add(x, items=None):\n    if items is None:\n        items = []\n    items.append(x)\n    return items",
        "add(1) == [1] and add(2) == [2] and add(3,[4]) == [4,3]",
    ),
    "c": (
        "Map red to 1 and blue to 2.",
        'def colors():\n    return {"red": 1, "red": 2}',
        'def colors():\n    return {"red": 1, "blue": 2}',
        'colors() == {"red": 1, "blue": 2}',
    ),
    "d": (
        "Accept ages 18 and above.",
        "def adult(age):\n    return age > 18",
        "def adult(age):\n    return age >= 18",
        "not adult(17) and adult(18) and adult(19)",
    ),
    "e": (
        "Return the sum of all numeric charges, including credits.",
        "def total(charges):\n    return max(charges)",
        "def total(charges):\n    return sum(charges)",
        "total([5,4,-2]) == 7 and total([]) == 0",
    ),
    "f": (
        "Accept scores strictly above 50.",
        "def qualifies(score):\n    return score > 50",
        None,
        "not qualifies(50) and qualifies(51)",
    ),
    "g": (
        "Return the largest value in a nonempty list of numbers.",
        "def peak(values):\n    return max(values)",
        None,
        "peak([-5,-1]) == -1 and peak([2,4]) == 4",
    ),
    "h": (
        "Return a fresh list containing x.",
        "def wrap(x):\n    return [x]",
        None,
        "wrap(1) == [1] and wrap(2) == [2] and wrap(1) is not wrap(1)",
    ),
}
