import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from src.repowise.agents import run_team
from src.repowise.ui import App


class AgentDesktop(unittest.TestCase):
    def test_agent_mode_and_trace(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            app = App(path / "history.sqlite")
            try:
                app.withdraw()
                app.model = path / "model.gguf"
                app.exe = path / "llama-completion.exe"
                app.model.touch()
                app.exe.touch()
                app.mode.set("Scan + agent team")

                def team(packet, model, exe, **kwargs):
                    line = packet["target"]["end"]
                    a = dict(issue="Incorrect operator", line=line, reason="Add fee.")
                    responses = [
                        a,
                        dict(
                            a,
                            replacement="def order_total(price):\n    return price + delivery_fee(price)",
                        ),
                        dict(decision="approve", reason="Matches requirement."),
                    ]
                    generator = Mock(
                        side_effect=[
                            dict(status="ok", answer=x, seconds=0.1) for x in responses
                        ]
                    )
                    return run_team(packet, generator, model=model.name, **kwargs)

                with patch("src.repowise.ui.review_team", side_effect=team) as invoked:
                    app.analyze()
                    deadline = time.monotonic() + 10
                    while app.busy and time.monotonic() < deadline:
                        app.update()
                        time.sleep(0.01)
                    self.assertFalse(app.busy)
                    invoked.assert_called_once()
                self.assertEqual(app.reviews[-1][1]["status"], "preview")
                self.assertFalse(app.reviews[-1][1]["verified"])
                text = app.agent_trace.get("1.0", "end")
                self.assertIn("Bug analyst", text)
                self.assertIn("Patch engineer", text)
                self.assertIn("Independent reviewer", text)
                self.assertIn("No generated code executed", text)
                self.assertIn("Local team", app.compare_text.get("1.0", "end"))
                self.assertEqual(app.approve["state"], "normal")
            finally:
                app.close()
