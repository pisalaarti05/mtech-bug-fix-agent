"""Offline tests for fail-closed handling of the private replay ledger."""
from pathlib import Path
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parents[1] / "research/v2"
sys.path.insert(0, str(HERE))
from verify_private import decide, parse


class PrivateEvidence(unittest.TestCase):
    def setUp(self):
        self.row = dict(fingerprint="test", arm="retrieval", applied_sha256="new")
        self.runs = {("test", "buggy1"): ("assertion", {"disk": "old"}),
                     ("test", "retrieval1"): ("pass", {"disk": "new"}),
                     ("test", "retrieval2"): ("pass", {"disk": "new"})}

    def test_requires_repeat(self):
        self.assertEqual(decide(self.row, self.runs, set(), True)[0], "verified_pass")
        self.assertEqual(decide(self.row, self.runs, set(), False)[0], "diagnostic_pass")
        self.runs["test", "retrieval2"] = "assertion", {"disk": "new"}
        self.assertEqual(decide(self.row, self.runs, set(), True)[0], "unresolved")
        del self.runs["test", "retrieval2"]
        with self.assertRaises(KeyError):
            decide(self.row, self.runs, set(), True)

    def test_rejects_different_bytes(self):
        for run in ("retrieval1", "retrieval2"):
            copy = self.runs.copy()
            copy["test", run] = "pass", {"disk": "stale"}
            with self.assertRaises(ValueError):
                decide(self.row, copy, set(), True)

    def test_incomplete_or_duplicate_worker(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.log"
            for text in ["test unresolved TimeoutExpired", "CONTROL test buggy1 assertion {}\n" * 2,
                         "test retrieval unchanged\n" * 2]:
                path.write_text(text)
                with self.assertRaises(ValueError):
                    parse(path)

