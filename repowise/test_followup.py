import unittest, tempfile
from pathlib import Path
from src.repowise.context import packet
from src.repowise.providers import validate
from src.repowise.scan import scan


class SafetyTests(unittest.TestCase):
    def test_signature(self):
        target = dict(source="def f(x, seen=[]): return x", start=1, end=1)
        for signature in ("x", "x, renamed=[]", "x, seen", "x, *, seen=None"):
            answer = dict(
                issue="default",
                reason="shared list",
                line=1,
                replacement=f"def f({signature}): return x+1",
            )
            self.assertEqual(validate(answer, target), "rejected")
            self.assertEqual(validate(answer, target, legacy=True), "preview")
        answer["replacement"] = "def f(x, seen=None): return x+1"
        self.assertEqual(validate(answer, target), "preview")

    def test_missing(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "calc.py").write_text(
                "def total(values):\\n    return sum(values)+unknown(values)\\n".replace(
                    "\\n", "\n"
                )
            )
            report = scan(root)
            now = packet(root, report, "total")
            old = packet(root, report, "total", legacy=True)
            self.assertEqual(now["missing"], ["unknown: unresolved or ambiguous"])
            self.assertIn("sum: unresolved or ambiguous", old["missing"])
