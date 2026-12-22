import ast
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from src.repowise import exchange as ex
from src.repowise.ui import App, DEMO


def recorded(key):
    return json.loads((ex.BASE / "evidence" / (key + ".json")).read_text())


def simulated(task):
    revision = "a" * 40
    return dict(
        case_id=task["case_id"],
        input_sha256=task["input_sha256"],
        request_sha256=task["request_sha256"],
        revision=revision,
        model=ex.MODEL,
        batch=ex.BATCH,
        result_id=ex.checksum([ex.MODEL, revision, task["request_sha256"]]),
        raw="{}",
        seconds=1,
        stop="eos",
    )


class Exchange(unittest.TestCase):
    def test_recorded_colab(self):
        root = ex.BASE / "evidence" / "colab"
        rows = ex.load_results(
            root / "repowise-results.jsonl", root / "repowise-manifest.json"
        )
        self.assertEqual([r["status"] for r in rows], ["preview"] * 3)
        self.assertTrue(all(r["raw"].startswith("```json") for r in rows))

    def test_denied(self):
        send = Mock()
        p = recorded("shop")["evidence"]
        self.assertEqual(ex.mock_remote(p, send=send), "denied")
        self.assertEqual(ex.mock_remote(p, consent=True, send=send), "missing_key")
        opts = dict(consent=True, credential_present=True, send=send)
        for args in [dict(requests=2), dict(requests=1, output_tokens=257), {}]:
            self.assertEqual(ex.mock_remote(p, **opts, **args), "budget_blocked")
        with self.assertRaises(ValueError):
            ex.mock_remote(p | dict(issue="private"), requests=1, **opts)
        send.assert_not_called()
        ex.mock_remote(p, requests=1, **opts)
        send.assert_called_once()

    def test_batch(self):
        rows = list(map(simulated, ex.approved().values()))
        with tempfile.TemporaryDirectory() as folder:
            f = Path(folder) / "results.jsonl"

            def load(data):
                f.write_text(
                    "\n".join(
                        json.dumps(r | {"row_sha256": ex.checksum(r)}) for r in data
                    )
                )
                return ex.load_results(f)

            self.assertEqual([r["status"] for r in load(rows)], ["invalid"] * 3)
            raw = ex.load_results(ex.BASE / "evidence/colab/repowise-results.jsonl")[0][
                "raw"
            ]
            for bad in (raw + " extra", raw + "\n" + raw, raw[:-3]):
                self.assertEqual(
                    load([rows[0] | dict(raw=bad), *rows[1:]])[0]["status"], "invalid"
                )
            load(rows)
            manifest = f.with_suffix(".json")
            meta = dict(
                results_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
                batch=ex.BATCH,
                model=ex.MODEL,
                revision=rows[0]["revision"],
                quantization="NF4",
                max_new_tokens=256,
                do_sample=False,
                format="unconstrained",
            )
            manifest.write_text(json.dumps(meta))
            self.assertEqual(len(ex.load_results(f, manifest)), 3)
            for key in meta:
                manifest.write_text(json.dumps(meta | {key: None}))
                with self.assertRaisesRegex(ValueError, "manifest mismatch"):
                    ex.load_results(f, manifest)
            f.write_text(f.read_text().replace("{}", "changed"))
            with self.assertRaises(ValueError):
                ex.load_results(f)
            for bad in [rows[:2], rows + [rows[0]]] + [
                [rows[0] | {key: "wrong"}, *rows[1:]]
                for key in (
                    "case_id",
                    "result_id",
                    "input_sha256",
                    "request_sha256",
                    "batch",
                    "revision",
                    "model",
                )
            ]:
                with self.assertRaises(ValueError):
                    load(bad)
            out = Path(folder) / "approved.json"
            ex.export(out)
            self.assertEqual(ex.checksum(json.loads(out.read_text())), ex.BATCH)

    def test_notebook_syntax_and_data(self):
        notebook = json.loads(
            (ex.BASE / "RepoWise_Colab.ipynb").read_text(encoding="utf8")
        )
        cells = [c for c in notebook["cells"] if c["cell_type"] == "code"]
        self.assertEqual(len(cells), 6)
        for cell in cells:
            self.assertFalse(cell["outputs"])
            ast.parse("".join(cell["source"]))
        code = ast.parse("".join(cells[1]["source"]))
        tasks = next(
            ast.literal_eval(n.value)
            for n in code.body
            if isinstance(n, ast.Assign) and n.targets[0].id == "tasks"
        )
        self.assertEqual(ex.checksum(tasks), ex.BATCH)

    def test_pairs(self):
        rows = json.loads((ex.BASE / "evidence/paired.json").read_text())
        self.assertEqual(len(rows), 6)
        for k, t in ex.approved().items():
            p = recorded(k)["evidence"]
            pair = ex.comparison(p, [(p, r) for r in rows], [])
            self.assertEqual(len(pair), 2)
            self.assertEqual(len({r["model_digest"] for r in pair}), 2)
            self.assertTrue(all(r["prompt"] == t["prompt"] for r in pair))

    def test_retry(self):
        import time
        from src.repowise.scan import scan

        d = recorded("shop-issue")
        with tempfile.TemporaryDirectory() as folder:
            a = App(Path(folder) / "counts.sqlite")
            try:
                a.withdraw()
                a.report = scan(DEMO)
                a.display(d["evidence"], d["review"])
                a.model = a.exe = Path(__file__)
                with (
                    patch("src.repowise.ui.scan") as scanner,
                    patch(
                        "src.repowise.ui.review",
                        return_value=d["review"] | dict(model="second"),
                    ) as generate,
                ):
                    a.issue.set("changed input should be ignored")
                    a.retry()
                    start = time.monotonic()
                    while a.busy and time.monotonic() - start < 5:
                        a.update()
                    scanner.assert_not_called()
                    generate.assert_called_once_with(d["evidence"], a.model, a.exe)
                    self.assertIn("second", a.compare_text.get("1.0", "end"))
            finally:
                a.close()
