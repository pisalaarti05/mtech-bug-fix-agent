import ast
import json
import tempfile
import unittest
from pathlib import Path
from study.notebook import build
from study.paired import ROOT, MODEL, REMOTE, BATCH, tasks, digest, sha
from study.import_gpu import verify


class Paired(unittest.TestCase):
    def test_deep_notebook(self):
        from study.extension import notebook
        from study.paired import DEEP_MODEL, DEEP_REV, deep_render

        text = notebook()
        self.assertEqual((ROOT / "DeepSeek70.ipynb").read_text(), text)
        cells = json.loads(text)["cells"]
        self.assertEqual(cells[3]["source"], json.loads(build())["cells"][3]["source"])
        self.assertEqual(len(cells), 12)
        for word in (
            DEEP_MODEL,
            DEEP_REV,
            "deepseek70-results.jsonl",
            "deepseek70-manifest.json",
            "deepseek-checkpoint-",
        ):
            self.assertIn(word, text)
        for word in (
            REMOTE,
            MODEL,
            "repowise70-",
            "study-checkpoint-",
            "apply_chat_template",
        ):
            self.assertNotIn(word, text)
        for task in tasks():
            self.assertIn(task["prompt"], deep_render(task))
            self.assertIn(task["system"], deep_render(task))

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
        self.check_import(MODEL, REMOTE)

    def test_deep_import(self):
        from study.paired import DEEP_MODEL, DEEP_REV

        self.check_import(DEEP_MODEL, DEEP_REV)

    def check_import(self, model, revision):
        versions = dict(
            transformers="5.27.1", bitsandbytes="0.51.0", accelerate="1.16.0"
        )
        rows = []
        for t in tasks():
            row = dict(
                batch=BATCH,
                model=model,
                revision=revision,
                case_id=t["case_id"],
                request_sha256=t["request_sha256"],
                input_sha256=t["input_sha256"],
                result_id=sha([model, revision, t["request_sha256"]]),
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
                            model=model,
                            revision=revision,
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
            self.assertEqual(
                len(verify(path, manifest, model=model, revision=revision)), 70
            )
            path.write_text("changed")
            with self.assertRaises(ValueError):
                verify(path, manifest, model=model, revision=revision)
            for data in [
                rows[:-1],
                rows[::-1],
                rows[:69] + [rows[0]],
                rows[:69] + [rows[-1] | dict(raw="changed")],
            ]:
                save(data)
                with self.assertRaises(ValueError):
                    verify(path, manifest, model=model, revision=revision)


class OutputChecks(unittest.TestCase):
    def test_formats(self):
        from study.inspect_outputs import inspect_row

        source = "def f(x):\n    return x-1"
        reply = json.dumps(
            dict(
                reason="off by one",
                issue="boundary",
                line=2,
                replacement="def f(x):\n    return x+1",
            )
        )

        def inspect(raw, stop="eos"):
            return inspect_row(dict(raw=raw, stop=stop), source)

        self.assertEqual(inspect(reply), ("preview", "plain_json"))
        fenced = "```json\r\n" + reply + "\r\n```"
        self.assertEqual(inspect(fenced), ("preview", "fenced_json"))
        self.assertEqual(inspect(reply, "limit"), ("incomplete", "limit"))
        for bad in (reply + reply, fenced + " prose", '{"line":1,"line":2}', '"""'):
            self.assertEqual(inspect(bad), ("invalid", "invalid_json"))
        self.assertEqual(
            inspect(
                json.dumps(dict(reason="correct", issue="none", line=0, replacement=""))
            )[0],
            "abstain",
        )

    def test_recorded_cpu(self):
        from study.inspect_outputs import local_rows, summarize

        root = ROOT / "cpu"
        report = summarize(local_rows(root))
        self.assertEqual(json.loads((root / "formats.json").read_text()), report)
        self.assertEqual(report["statuses"]["preview"], 1)
        self.assertEqual(report["diagnostic_only"]["preview"], 39)

    def test_deep_cpu(self):
        from study.extension import local_report

        root = ROOT / "deep"
        self.assertEqual(
            local_report(root), json.loads((root / "formats.json").read_text())
        )

    def test_secondary(self):
        from study.schema_trials import prepare, fingerprint, REVIEWED
        from study.extension import local_report

        jobs = prepare()
        self.assertEqual(fingerprint(jobs), REVIEWED)
        self.assertEqual(len(jobs), 10)
        self.assertEqual({j[0] for j in jobs}, {"deep-schema"})
        for mode in ("deep-schema", "qwen-schema"):
            root = ROOT / mode
            self.assertEqual(
                local_report(root), json.loads((root / "formats.json").read_text())
            )
