import json
import unittest
from unittest.mock import patch
from study.repairs import ROOT, collect, run, payload


class Repairs(unittest.TestCase):
    def test_recorded_pair(self):
        records, jobs = collect()
        self.assertEqual(records, json.loads((ROOT / "comparison.json").read_text()))
        self.assertEqual(len(records), 140)
        self.assertEqual(len(jobs), 47)
        self.assertEqual(sum(x["verdict"] == "detected" for x in records), 45)
        self.assertEqual(
            sum(x["model"] == "gpu" and x["verdict"] == "false_alarm" for x in records),
            8,
        )
        for job in jobs:
            compile(payload(job), "<wrapper>", "exec")

    @patch("study.repairs.subprocess.run")
    def test_protocol(self, proc):
        job = collect()[1][0]
        proc.return_value.stdout = b'"PFE"'
        self.assertEqual(run("docker", job, "image"), "PFE")
        cmd = proc.call_args.args[0]
        for flag in (
            "--network=none",
            "--pull=never",
            "--read-only",
            "--cap-drop=ALL",
            "--user=65534:65534",
        ):
            self.assertIn(flag, cmd)
        self.assertNotIn("--mount", cmd)
        proc.return_value.stdout = b'"P"'
        with self.assertRaises(ValueError):
            run("docker", job, "image")
