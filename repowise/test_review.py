import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from src.repowise.scan import scan
from src.repowise.context import packet, rank, canonical, digest
from src.repowise import providers as ai


class Review(unittest.TestCase):
    def test_shop(self):
        folder = Path(__file__).parent
        root = folder / "examples/shop"
        report = scan(root)
        for case in ("shop", "shop-observed", "shop-issue"):
            data = json.loads((folder / "evidence" / (case + ".json")).read_text())
            p = packet(root, report, data["evidence"]["issue"])
            self.assertEqual(p, data["evidence"])
            self.assertEqual(p["target"]["name"], "order_total")
            self.assertEqual(p["definitions"][0]["name"], "delivery_fee")
            r = data["review"]
            self.assertEqual(
                digest(canonical(data["evidence"]).encode()), r["input_sha256"]
            )
            self.assertEqual(ai.validate(r["answer"], p["target"]), r["status"])
            with (
                patch.object(ai, "installed", return_value="fake"),
                patch.object(
                    ai,
                    "local",
                    return_value={"done_reason": "stop", "response": r["raw"]},
                ),
            ):
                result = ai.review(p, "fake")
                self.assertEqual(result["prompt"], r["prompt"])
                self.assertEqual(result["status"], r["status"])

    def test_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "app.py"
            f.write_text("def cost(x):\n    return missing(x)")
            report = scan(tmp)
            finding = report["files"][0]["findings"][0]["id"]
            p = packet(tmp, report, finding=finding)
            self.assertTrue(p["missing"])
            with patch.object(ai, "local", side_effect=ConnectionRefusedError):
                self.assertEqual(ai.review(p, "local")["status"], "unavailable")
            self.assertEqual(p["target"]["warnings"][0]["rule"], "F821")
            with self.assertRaises(ValueError):
                packet(tmp, report, "x" * 2000, finding)
            f.write_text("pass")
            with self.assertRaises(ValueError):
                packet(tmp, report, finding=finding)

    def test_discovery(self):
        models = [dict(name=n, digest="abc", size=1) for n in ("local", "x:cloud")]
        with patch.object(ai, "local", return_value=dict(models=models)) as call:
            self.assertEqual(ai.discover(), {"local": "abc"})
            with self.assertRaises(ValueError):
                ai.installed("x:cloud")
            self.assertEqual(call.call_count, 2)

    def test_fusion(self):
        docs = [dict(name=n, source="") for n in ("first", "second")]
        with (
            patch.object(ai, "installed"),
            patch.object(
                ai, "local", return_value={"embeddings": [[1, 0], [0, 1], [2, 0]]}
            ),
        ):
            self.assertEqual(
                rank(docs, "query", lambda texts: ai.embeddings("local", texts))[0][
                    "name"
                ],
                "second",
            )

    def test_invalid(self):
        t = dict(source="def f(): return 1", start=1, end=1)
        a = dict(reason="bad", issue="value", line=1, replacement="def f(): return 2")
        for change in [
            dict(line=2),
            dict(issue="none"),
            dict(replacement=t["source"]),
            dict(replacement="def g(): pass"),
            dict(line=True),
        ]:
            self.assertNotEqual(ai.validate(a | change, t), "preview")
        for stop, status in [("length", "incomplete"), ("stop", "invalid")]:
            with (
                patch.object(ai, "installed", return_value="mock"),
                patch.object(
                    ai,
                    "local",
                    return_value={"done_reason": stop, "response": "broken"},
                ),
            ):
                p = dict(
                    target=t | dict(path="a.py", warnings=[]),
                    definitions=[],
                    missing=[],
                    issue="",
                )
                self.assertEqual(ai.review(p, "fake")["status"], status)
