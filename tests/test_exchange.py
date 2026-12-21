import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"research/v2"))
from exchange import exchange, digest, load, save


class Transport(unittest.TestCase):
    def test_round_trip_and_filter(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            a, b = root/"one", root/"two"
            for folder in a,b:
                save(folder/"plan.json", {"task": "same"})
            save(a/"qwen/A/first.json", {"answer": "one"})
            save(a/"deepseek/A/first.json", {"answer": "other"})
            save(a/"task.json", {"chunks": "unsampled"})
            file = root/"bundle.json"
            exchange(a,"qwen",file,"export")
            data = json.loads(file.read_text())
            self.assertEqual(set(data), {"plan.json","qwen/A/first.json"})
            exchange(b,"qwen",file,"import")
            self.assertEqual(load(b/"qwen/A/first.json"), {"answer": "one"})
            for path in ["../other.json","qwen/A/first.result.json","qwen/A/first.json"]:
                content = {"verdict":"pass"}
                data2 = data | {path:dict(checksum=digest(content), data=content)}
                file.write_text(json.dumps(data2))
                with self.assertRaises(ValueError):
                    exchange(b,"qwen",file,"import")
            self.assertFalse((root/"other.json").exists())

