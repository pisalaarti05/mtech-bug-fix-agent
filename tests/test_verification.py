import hashlib
from pathlib import Path
import tempfile
import unittest

from bugfix_agent.verification import substitution, verify_run


class Gates(unittest.TestCase):
    def test_substitution(self):
        old, new = b"def f(): return 0", b"def f(): return 1"
        self.assertEqual(substitution(old, old, new, "file"), new)
        self.assertEqual(substitution(old+b"\nx=1", old, new, "function"), new+b"\nx=1")
        for source, candidate in [(old, old), (old, b"def f("), (new, old),
                                  (old+b"\n"+old, new), (old, b"")]:
            with self.subTest(source=source), self.assertRaises((ValueError, SyntaxError)):
                substitution(source, old, candidate, "function")

    def test_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder)/"module.py"
            stale = Path(folder)/"installed.py"
            target.write_bytes(b"x=1")
            stale.write_bytes(b"x=1")
            reports = [("t::f", p, "passed") for p in ("setup", "call", "teardown")]
            valid = dict(target=target, expected=b"x=1", ids=["t::f"],
                         changed=[target], loaded_path=target, target_executed=True,
                         loaded_digest=hashlib.sha256(b"x=1").hexdigest(), reports=reports, exit_code=0)
            verify_run(**valid)
            for change in [dict(loaded_path=stale), dict(loaded_digest="old"), dict(changed=[stale]),
                           dict(ids=[], reports=[]), dict(reports=[]), dict(target_executed=False),
                           dict(reports=[reports[0], ("t::f", "call", "skipped"), reports[2]]),
                           dict(ids=["t::g"]), dict(exit_code=1), dict(expected=b"x=2")]:
                with self.subTest(change=change), self.assertRaises(ValueError):
                    verify_run(**(valid | change))
