import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from src.repowise.validation import trial, prepare, digest, canonical
from src.repowise.scan import scan
from src.repowise.reports import summary
from pilot import snapshot
from verify_shop import accepted

BASE = Path(__file__).parent


class ControlEvidence(unittest.TestCase):
    def test_real_shop_pair(self):
        self.assertTrue(
            accepted(json.loads((BASE / "evidence/shop-isolated.json").read_text()))
        )

    def test_pair(self):
        rows = json.loads((BASE / "evidence/phase4.json").read_text())
        self.assertFalse(accepted(rows))
        for name, row in rows.items():
            row["python_tests"] = dict(
                status="passed" if name == "recorded_hinted_preview" else "failed",
                image="sha256:" + "1" * 64,
                before=row["baseline"]["values"].copy(),
                after=row["candidate_checks"]["values"].copy(),
            )
        self.assertTrue(accepted(rows))
        for key, value in [
            ("image", "sha256:" + "2" * 64),
            ("after", [0] * 5),
            ("status", "passed"),
            ("before", []),
        ]:
            bad = copy.deepcopy(rows)
            bad["authored_negative_control"]["python_tests"][key] = value
            self.assertFalse(accepted(bad))
        rows["recorded_hinted_preview"]["rollback"] = "failed"
        self.assertFalse(accepted(rows))


class Validation(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "shop"
        shutil.copytree(BASE / "examples/shop", self.root)
        self.s = scan(self.root)
        d = json.loads((BASE / "evidence/shop-issue.json").read_text())
        self.p, self.r = d["evidence"], d["review"]
        self.before = snapshot(self.root)

    def run_trial(self, **kw):
        return trial(self.root, self.s, self.p, self.r, approved=True, **kw)

    def test_copy_and_failure(self):
        for op, expected in [("+", 5), ("*", 0)]:
            self.r["answer"]["replacement"] = (
                f"def order_total(price):\n    return price {op} delivery_fee(price)"
            )
            row = self.run_trial()
            self.assertEqual(row["baseline"]["passed"], 2)
            self.assertEqual(row["candidate_checks"]["passed"], expected)
            self.assertEqual(row["rules_after"], [])
            self.assertEqual(row["rollback"], "byte-identical")
            self.assertEqual(snapshot(self.root), self.before)
            self.r["validation"] = row
            counts = summary(self.s, [(self.p, self.r)])
            self.assertEqual((counts["copies"], counts["passed"]), (1, 0))

    def test_no_consent(self):
        with self.assertRaises(PermissionError):
            trial(self.root, self.s, self.p, self.r)

    def test_stale(self):
        for name in ["rates.py", "orders.py"]:
            file = self.root / name
            content = file.read_bytes()
            file.write_bytes(content + b"\n")
            with self.assertRaises(ValueError):
                self.run_trial()
            file.write_bytes(content)

    def test_wrong_span_or_path(self):
        for change in [
            dict(start=3),
            dict(path="../orders.py"),
            dict(end=8),
            dict(source="def x(): pass"),
        ]:
            p = copy.deepcopy(self.p)
            p["target"].update(change)
            r = self.r | dict(input_sha256=digest(canonical(p).encode()))
            with self.assertRaises(ValueError):
                prepare(self.root, self.s, p, r)

    def test_extra_code(self):
        for code in [
            "def order_total(price): return 1\nprint(1)",
            "@bad\ndef order_total(price): return 1",
            "def different(): return 1",
        ]:
            self.r["answer"]["replacement"] = code
            with self.assertRaises(ValueError):
                self.run_trial()

    def test_restricted(self):
        self.r["answer"]["replacement"] = (
            "def order_total(price): return unchecked(price)"
        )
        with patch("src.repowise.validation.docker_check") as docker:
            row = self.run_trial(docker="fake")
            docker.assert_not_called()
        self.assertCountEqual(row["rules_after"], ["F401", "F821"])
        self.assertNotIn("candidate_checks", row)
        self.assertEqual(snapshot(self.root), self.before)

    def test_runner_protocol(self):
        with (
            patch(
                "src.repowise.validation.subprocess.check_output",
                return_value="sha256:abc",
            ),
            patch("src.repowise.validation.subprocess.run") as run,
            patch(
                "src.repowise.validation.scan",
                return_value={"errors": [], "files": self.s["files"][:1]},
            ),
        ):
            run.return_value.stdout = b"[[-40,60,459,500,501],[40,140,539,500,501]]"
            self.assertEqual(
                self.run_trial(docker="mock")["python_tests"]["status"], "passed"
            )
            args = run.call_args.args[0]
            for flag in [
                "--network=none",
                "--read-only",
                "--pull=never",
                "--user=65534:65534",
                "--memory=128m",
                "--cap-drop=ALL",
            ]:
                self.assertIn(flag, args)
            run.return_value.stdout = b"[[0],[]]"
            self.assertEqual(
                self.run_trial(docker="mock")["python_tests"]["status"],
                "baseline_error",
            )
