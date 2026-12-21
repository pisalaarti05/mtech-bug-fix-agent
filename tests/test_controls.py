"""Check the classifier against saved worker reports without executing benchmark code."""
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parents[1] / "research/v2"
sys.path.insert(0, str(HERE))
from public_controls import classify


class Controls(unittest.TestCase):
    def test_reclassify_controls(self):
        lines = (HERE / "controls.log.txt").read_text().splitlines()
        self.assertEqual(len(lines), 12)
        for line in lines:
            fp, label, expected, body = line.split(" ", 3)
            e = json.loads(body)
            name, path, digest = e["loads"][0]
            args = name, path.removeprefix("/case/"), e["collected"], digest
            with self.subTest(fp=fp, label=label):
                self.assertEqual(classify(e, *args), expected)
                for changed in [dict(collected=[]), dict(calls=0), dict(loads=[]),
                                dict(origin="/stale.py"), dict(errors=1),
                                dict(reports=[]), dict(disk="other")]:
                    self.assertNotEqual(classify(e | changed, *args), "pass")
