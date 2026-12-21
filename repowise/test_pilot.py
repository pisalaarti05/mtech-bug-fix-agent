"""Local contract probes. No cloud client, paid requests or model code execution."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
from pilot import CASES, classify, controls, digest, prompt, replay


def remote_probe(approved, key, build, send):
    if not approved:
        return "denied"
    if not key:
        return "missing key"
    return send(build())


def merge(rows, expected, record):
    k = record["case"]
    if k in rows or expected.get(k) != record["input"] or k not in expected:
        raise ValueError("duplicate or stale")
    rows[k] = record


def resume(path, expected, generate):
    rows = {}
    if path.exists():
        for line in path.read_text().splitlines():
            merge(rows, expected, json.loads(line))
    with path.open("a") as stream:
        for k in expected:
            if k not in rows:
                result = generate(k)
                merge(rows, expected, result)
                stream.write(json.dumps(result) + "\n")
                stream.flush()
    return rows


class Pilot(unittest.TestCase):
    def test_denials(self):
        build, send = Mock(), Mock()
        self.assertEqual(remote_probe(False, "fake", build, send), "denied")
        self.assertEqual(remote_probe(True, None, build, send), "missing key")
        build.assert_not_called()
        send.assert_not_called()
        with tempfile.TemporaryDirectory() as d:
            self.assertTrue(controls(Path(d) / "repo")["cycle"]["unchanged"])

    def test_interruption_and_alignment(self):
        packets = {k: digest(prompt(k, [])) for k in ("d", "f")}

        def record(k):
            return dict(case=k, input=packets[k], answer="mock")

        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "batch.jsonl"
            with self.assertRaises(InterruptedError):
                resume(
                    path, packets, Mock(side_effect=[record("d"), InterruptedError()])
                )
            second = Mock(side_effect=record)
            rows = resume(path, packets, second)
            second.assert_called_once_with("f")
            other = resume(Path(d) / "other.jsonl", packets, record)
            self.assertEqual(
                [r["input"] for r in rows.values()],
                [r["input"] for r in other.values()],
            )
            with self.assertRaises(ValueError):
                merge(rows, packets, record("d"))
            with self.assertRaises(ValueError):
                merge({}, packets, dict(record("d"), input="wrong"))

    def test_untrusted(self):
        src = CASES["a"][1]
        with self.assertRaises(ValueError):
            replay("a", "def double(n): return n+n")
        proposal = dict(
            issue="undefined name",
            line=2,
            reason="undeclared",
            replacement=CASES["a"][2],
        )
        for change in (
            dict(line=3),
            dict(line=True),
            dict(issue="none"),
            dict(replacement=src),
            dict(replacement="def other(): pass"),
            dict(replacement="def double(:"),
        ):
            self.assertIn(classify(proposal | change, src), ("invalid", "rejected"))

    def test_archived_packets(self):
        folder = Path(__file__).parent / "evidence"
        hits = json.loads((folder / "reason-first.json").read_text())["scans"][0][1]
        for filename in ("initial", "reason-first", "split"):
            report = json.loads((folder / (filename + ".json")).read_text())
            batch = report.get("inference", report)
            self.assertEqual(set(batch["rows"]), set(CASES))
            for k, row in batch["rows"].items():
                self.assertEqual(
                    row["input_sha256"], digest(prompt(k, hits, filename == "initial"))
                )
                if row["stop"] == "eos" and "answer" in row:
                    self.assertEqual(
                        classify(row["answer"], CASES[k][1]), row["status"]
                    )
            self.assertEqual(
                batch["usable"],
                sum(
                    r["status"] in ("preview", "abstain")
                    for r in batch["rows"].values()
                ),
            )
