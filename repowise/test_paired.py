import ast
import json
import tempfile
import unittest
from pathlib import Path
from study.notebook import build
from study.paired import ROOT, MODEL, REMOTE, BATCH, tasks, digest, sha
from study.import_gpu import verify


class Paired(unittest.TestCase):
    def test_notebook(self):
        text = build()
        self.assertEqual((ROOT / "RepoWise70.ipynb").read_text(), text)
        cells = json.loads(text)["cells"]
        assignment = next(
            n
            for n in ast.parse("".join(cells[3]["source"])).body
            if isinstance(n, ast.Assign) and n.targets[0].id == "tasks"
        )
        self.assertEqual(ast.literal_eval(assignment.value), tasks())
        self.assertEqual(
            set(tasks()[0]),
            {"case_id", "system", "prompt", "input_sha256", "request_sha256"},
        )
        self.assertIn(REMOTE, "".join(cells[5]["source"]))

    def test_import(self):
        versions = dict(
            transformers="5.27.1", bitsandbytes="0.51.0", accelerate="1.16.0"
        )
        rows = []
        for t in tasks():
            row = dict(
                batch=BATCH,
                model=MODEL,
                revision=REMOTE,
                case_id=t["case_id"],
                request_sha256=t["request_sha256"],
                input_sha256=t["input_sha256"],
                result_id=sha([MODEL, REMOTE, t["request_sha256"]]),
                raw="invalid",
                stop="eos",
                prompt_tokens=100,
                output_tokens=3,
                seconds=1,
                gpu="mock",
                versions=versions,
                peak_bytes=1,
            )
            rows.append(dict(row, row_sha256=sha(row)))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "r"
            manifest = Path(tmp) / "m"

            def save(data):
                path.write_text("\n".join(map(json.dumps, data)))
                manifest.write_text(
                    json.dumps(
                        dict(
                            batch=BATCH,
                            model=MODEL,
                            revision=REMOTE,
                            versions=versions,
                            results_sha256=digest(path),
                            do_sample=False,
                            max_new_tokens=256,
                            quantization="NF4",
                            format="unconstrained",
                        )
                    )
                )

            save(rows)
            self.assertEqual(len(verify(path, manifest)), 70)
            path.write_text("changed")
            with self.assertRaises(ValueError):
                verify(path, manifest)
            for data in [
                rows[:-1],
                rows[::-1],
                rows[:69] + [rows[0]],
                rows[:69] + [rows[-1] | dict(raw="changed")],
            ]:
                save(data)
                with self.assertRaises(ValueError):
                    verify(path, manifest)
