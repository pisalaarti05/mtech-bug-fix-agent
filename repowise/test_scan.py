import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from src.repowise.scan import scan, LIMIT
from examples.controls import CASES
from pilot import snapshot


class Scanner(unittest.TestCase):
    def test_repeat(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for k, (_, src, _, _) in CASES.items():
                (root / (k + ".py")).write_text(src)
            before = snapshot(root)
            with patch("socket.socket", side_effect=AssertionError):
                first = scan(root)
                self.assertEqual(first, scan(root))
            self.assertEqual(snapshot(root), before)
            self.assertEqual(
                first["summary"],
                dict(scanned=8, functions=8, findings=3, skipped=0, errors=0),
            )
            self.assertEqual(
                [i["rule"] for f in first["files"] for i in f["findings"]],
                ["F821", "B006", "F601"],
            )

    def test_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for path in [
                "build/x.py",
                ".venv/x.py",
                "secrets.py",
                "generated.py",
                "other.txt",
                "pyproject.toml",
            ]:
                p = root / path
                p.parent.mkdir(exist_ok=True)
                p.write_text("invalid !!!")
            (root / "big.py").write_bytes(b" " * (LIMIT + 1))
            (root / "broken.py").write_text("def bad(:")
            (root / "pkg").mkdir()
            (root / "pkg/mod.py").write_text(
                "raise RuntimeError()\nclass A:\n async def f(self):\n  return unknown + unknown # noqa\n"
            )
            report = scan(root)
            self.assertEqual(
                report["summary"],
                dict(scanned=1, functions=1, findings=2, skipped=7, errors=1),
            )
            self.assertEqual(report["errors"][0]["kind"], "syntax")
            a, b = report["files"][0]["findings"]
            self.assertEqual(a["function"], "A.f")
            self.assertNotEqual(a["id"], b["id"])

    def test_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "link.py").write_text("bad")
            with patch(
                "src.repowise.scan.linked", side_effect=lambda p: p.name == "link.py"
            ):
                self.assertEqual(scan(root)["skipped"][0]["reason"], "link")
