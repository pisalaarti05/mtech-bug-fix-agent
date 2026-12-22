import json
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch
from src.repowise.ui import App, DEMO
from src.repowise.reports import summary, remember, export
from pilot import snapshot


class Desktop(unittest.TestCase):
    def settle(self, app):
        end = time.monotonic() + 20
        while app.busy and time.monotonic() < end:
            app.update()
            time.sleep(0.01)
        self.assertFalse(app.busy)

    def test_controls(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "sample"
            root.mkdir()
            (root / "bad.py").write_text("def bad(): return missing\n")
            (root / "broken.py").write_text("def x(:")
            (root / "ok.py").write_text("def ok(): return 1")
            before = snapshot(root)
            app = App(Path(d) / "history.sqlite")
            try:
                app.withdraw()
                with patch(
                    "src.repowise.ui.filedialog.askdirectory", return_value=str(root)
                ):
                    app.choose()
                app.analyze()
                app.pause()
                app.cancel()
                self.settle(app)
                self.assertIsNone(app.report)
                app.analyze()
                app.pause()
                app.pause()
                self.settle(app)
                self.assertEqual([int(c["text"]) for c in app.cards], [2, 2, 1, 1, 2])
                self.assertEqual(len(app.paths), 2)
                self.assertEqual(len(app.tables[0].get_children()), 1)
                self.assertEqual(snapshot(root), before)
                with patch(
                    "src.repowise.ui.filedialog.asksaveasfilename",
                    return_value=str(root / "oops.pdf"),
                ):
                    app.save()
                self.assertEqual(snapshot(root), before)
                app.select(DEMO)
                app.analyze()
                self.settle(app)
                data = json.loads(
                    (DEMO.parent.parent / "evidence/shop-issue.json").read_text()
                )
                for _ in range(2):
                    app.display(data["evidence"], data["review"])
                s = summary(app.report, app.reviews)
                self.assertEqual((s["untouched"], s["previews"]), (1, 2))
                self.assertTrue(app.right.tag_ranges("change"))
                app.approve.invoke()
                self.settle(app)
                self.assertIn("5/5", app.outcome["text"])
                self.assertIn("Copy restored", app.outcome["text"])
                self.assertFalse(app.reviews[-1][1]["verified"])
                self.assertEqual(len(remember(app.db, s)), 3)
                self.assertNotIn(b"orders.py", app.db.read_bytes())
            finally:
                app.close()

    def test_export(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "report.pdf"
            s = dict(
                scanned=2,
                functions=3,
                findings=1,
                errors=0,
                untouched=1,
                attempted=1,
                previews=1,
                bugs=1,
                skipped=0,
                rules={"F821": 1},
                ruff="0.11.12",
            )
            export(p, s)
            self.assertTrue(p.read_bytes().startswith(b"%PDF"))
            with self.assertRaises(FileExistsError):
                export(p, s)
