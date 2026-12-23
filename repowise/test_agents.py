import unittest
from unittest.mock import Mock
from src.repowise.agents import run_team
from src.repowise.context import packet
from src.repowise.scan import scan
from src.repowise.ui import DEMO, ISSUE


class AgentTeam(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packet = packet(DEMO, scan(DEMO), ISSUE, extended=True)
        cls.line = cls.packet["target"]["end"]

    def data(self):
        return dict(
            issue="wrong arithmetic operator",
            reason="Fee should be added.",
            line=self.line,
        )

    def response(self, answer):
        return dict(status="ok", answer=answer, seconds=0.1, model_digest="fake")

    def test_agreement_preview_not_verified(self):
        diagnosis = self.data()
        patch = dict(
            diagnosis,
            replacement="def order_total(price):\n    return price + delivery_fee(price)",
        )
        generate = Mock(
            side_effect=[
                self.response(diagnosis),
                self.response(patch),
                self.response(dict(decision="approve", reason="Correct arithmetic.")),
            ]
        )
        progress = []
        out = run_team(self.packet, generate, progress=progress.append)
        self.assertEqual(out["status"], "preview")
        self.assertFalse(out["verified"])
        self.assertEqual(generate.call_count, 3)
        self.assertEqual(
            progress,
            [
                "Bug analyst",
                "Patch engineer",
                "Independent reviewer",
                "Structural gate",
            ],
        )
        self.assertEqual(out["answer"], patch)
        self.assertEqual(len(out["agents"]), 3)
        self.assertNotIn(
            "wrong arithmetic operator",
            generate.call_args_list[2].args[1].split("Candidate (untrusted): ")[-1],
        )

    def test_critic_veto(self):
        a = self.data()
        patch = dict(
            a,
            replacement="def order_total(price):\n    return price * delivery_fee(price)",
        )
        generate = Mock(
            side_effect=[
                self.response(a),
                self.response(patch),
                self.response(dict(decision="reject", reason="Wrong operation.")),
            ]
        )
        out = run_team(self.packet, generate)
        self.assertEqual(out["status"], "needs_review")
        self.assertNotIn("answer", out)
        self.assertEqual(generate.call_count, 3)

    def test_invalid_patch_stops_before_reviewer(self):
        a = self.data()
        patch = dict(
            a, replacement="def order_total(price, extra):\n    return price + extra"
        )
        generate = Mock(side_effect=[self.response(a), self.response(patch)])
        out = run_team(self.packet, generate)
        self.assertEqual(out["status"], "needs_review")
        self.assertEqual(generate.call_count, 2)

    def test_clean_consensus_two_calls(self):
        generate = Mock(
            side_effect=[
                self.response(
                    dict(issue="none", line=0, reason="No defect supported.")
                ),
                self.response(dict(decision="approve", reason="No defect supported.")),
            ]
        )
        out = run_team(self.packet, generate)
        self.assertEqual(out["status"], "abstain")
        self.assertEqual(generate.call_count, 2)
        self.assertEqual(out["answer"]["replacement"], "")

    def test_clean_disagreement_needs_review(self):
        generate = Mock(
            side_effect=[
                self.response(
                    dict(issue="none", line=0, reason="No defect supported.")
                ),
                self.response(dict(decision="reject", reason="Actually a defect.")),
            ]
        )
        out = run_team(self.packet, generate)
        self.assertEqual(out["status"], "needs_review")
        self.assertEqual(generate.call_count, 2)

    def test_bad_output_or_cancel_no_retry(self):
        generate = Mock(return_value=dict(status="timeout"))
        out = run_team(self.packet, generate)
        self.assertEqual(out["status"], "needs_review")
        self.assertEqual(generate.call_count, 1)
        generate.reset_mock()
        self.assertEqual(
            run_team(self.packet, generate, cancelled=lambda: True)["status"],
            "cancelled",
        )
        generate.assert_not_called()

    def test_long_packet_opt_in(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path

        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "long.py").write_text(
                "def long_calc(x):\n"
                + "".join(f"    x = x + {i}  # step {i}\n" for i in range(100))
                + "    return x\n"
            )
            report = scan(root)
            with self.assertRaises(ValueError):
                packet(root, report, "long_calc")
            p = packet(root, report, "long_calc", extended=True)
            self.assertEqual(len(p["target"]["source"].splitlines()), 102)


if __name__ == "__main__":
    unittest.main()
