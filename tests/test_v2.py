import json
from pathlib import Path
import tempfile
import unittest

from bugfix_agent.benchmark import run_v2_wave
from bugfix_agent.model import generation_stats
from bugfix_agent.retrieval import eligible_chunks
from bugfix_agent.v2 import (prepare, digest, save, load, output_budget, order, model_order,
                             diagnostic, extract, generate)

CFG = json.loads((Path(__file__).resolve().parents[1]/"configs/v2.yaml").read_text())


class Tokenizer:
    all_special_tokens = ["<special>"]
    chat_template = "test-template"

    def apply_chat_template(self, messages, tokenize, add_generation_prompt):
        return messages[0]["content"] + ("<assistant>" if add_generation_prompt else "")

    def encode(self, text, **kwargs):
        return list(text.encode())


class Model:
    spec = CFG["models"]["qwen"]
    tokenizer = Tokenizer()

    def __init__(self):
        self.calls = []

    def generate_ids(self, ids, cap):
        self.calls.append((ids, cap))
        return f"def add(a,b): return {len(self.calls)}", generation_stats([1,2], [2], cap)


def task():
    return dict(spec="add the numbers", source_before="def add(a,b): return a-b",
                granularity="function", fingerprint="abc", chunks=[
        dict(path=f"{i}.py", start_line=1, end_line=1,
             text="def add(): pass" if i<3 else "def foo(): pass") for i in range(7)])


class Experiment(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.model = Model()
        self.toks = {m:Tokenizer() for m in CFG["models"]}
        self.plan = prepare(task(), self.toks, CFG, 0)
        save(self.folder / "plan.json", self.plan)

    def test_arms_and_budget(self):
        self.assertEqual(output_budget(1,4096),1024)
        self.assertEqual(output_budget(1001,4096),1630)
        self.assertEqual(output_budget(10000,4096),4096)
        self.assertEqual(prepare(task(), self.toks, CFG, 0), self.plan)
        ctx = self.plan["contexts"]
        self.assertFalse(ctx["A"])
        self.assertEqual(len(ctx["B"]),len(ctx["C"]))
        self.assertEqual(len(ctx["B"]),3)
        self.assertFalse({x["path"] for x in ctx["B"]} & {x["path"] for x in ctx["C"]})
        self.assertTrue(all(abs(d) <= .05 for d in self.plan["match"]["deviation"].values()))

    def test_exclusions(self):
        for bad in [dict(source_before="X"*8000), dict(spec="<special>"), dict(chunks=[]),
                    dict(chunks=task()["chunks"][:4])]:
            with self.assertRaises(ValueError):
                prepare(task() | bad, self.toks, CFG, 0)
        for name in ["target.py","tests.py","conftest.py","reference.py","helper.py"]:
            (self.folder/name).write_text("pass")
        self.assertEqual([c.path for c in eligible_chunks(self.folder,"target.py","else.py")],["helper.py"])

    def test_restart_and_branches(self):
        wave = lambda stage: run_v2_wave(self.folder,self.model,"qwen",CFG,stage)
        first = wave("first")
        self.assertEqual(first,wave("first"))
        self.assertEqual(len(self.model.calls),3)
        for attempt, verdict in zip(first, ["syntax","pass","assertion"]):
            save(self.folder/"qwen"/attempt["arm"]/"first.result.json",
                 dict(attempt=digest(attempt), verdict=verdict, line=7, secret="DO_NOT_DISCLOSE"))
        revisions = wave("revision")
        self.assertEqual(len(revisions),4)
        self.assertEqual(revisions,wave("revision"))
        self.assertEqual(len(self.model.calls),7)
        for child in revisions:
            parent = next(a for a in first if a["arm"] == child["arm"])
            self.assertNotEqual(child["arm"], "B")
            self.assertEqual(child["parent"],digest(parent))
            self.assertIn(parent["code"],child["prompt"])
            self.assertIn(task()["source_before"],child["prompt"])
            self.assertEqual(child["cap"],parent["cap"])
            self.assertNotIn("DO_NOT_DISCLOSE",child["prompt"])
            self.assertEqual("Diagnostic:" in child["prompt"],child["branch"]=="feedback")
        (self.folder/"qwen/A/first.json").write_text('{"checksum":"bad","data":{}}')
        with self.assertRaises(ValueError):
            wave("first")

    def test_stops_completeness_and_feedback(self):
        self.assertEqual(generation_stats([1,2],[2],2)["stop_reason"],"eos")
        self.assertTrue(generation_stats([1,2],[2],2)["cap_hit"])
        self.assertEqual(generation_stats([1],[2],1)["stop_reason"],"length")
        self.assertEqual(generation_stats([1],[2],5)["stop_reason"],"other")
        self.assertEqual(extract("pass","class T: pass")[2],"missing_definition")
        self.assertEqual(extract("```python\npass\n```","pass")[0],"pass")
        self.assertEqual(extract("\n","pass")[1],"extraction")
        self.assertNotIn("secret",diagnostic(dict(verdict="syntax",line="secret"),Tokenizer(),256))
        with self.assertRaises(ValueError):
            diagnostic(dict(verdict="assertion"),Tokenizer(),1)

    def test_overflow_and_order(self):
        self.assertEqual(len({order(i) for i in range(6)}),6)
        self.assertEqual(model_order(0),model_order(1)[::-1])
        bad = self.plan | {"limits":{"qwen":1}}
        with self.assertRaises(ValueError):
            generate(bad,self.model,"qwen","A",CFG,self.folder)
        self.assertEqual(self.model.calls,[])

class CandidateGate(unittest.TestCase):
    def test_failure_attribution(self):
        import sys
        from copy import deepcopy
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'research/v2'))
        import batch23 as b
        ids=['a','b']
        def verdict(e):
            out=dict(verdict='unresolved',applied_sha256='hash',reports=[dict(evidence=e)])
            return b.classify_candidate(out,ids,'m','m.py')['verdict']
        evidence=dict(exit=1,errors=0,calls=1,collected=ids,origin='/case/m.py',
            disk='hash',loads=[['m','/case/m.py','hash']],assertion=[],exception=['TypeError'],
            reports=[[n,p,'failed' if (n,p)==('a','call') else 'passed']
                     for n in ids for p in ('setup','call','teardown')])
        self.assertEqual(verdict(evidence),'runtime')
        self.assertEqual(verdict(dict(evidence,assertion=['a'],exception=['AssertionError'])),'assertion')
        for patch in [dict(exit=2),dict(errors=1),dict(calls=0),dict(loads=[]),
                      dict(collected=['a']),dict(exception=[]),dict(reports=evidence['reports'][:-1])]:
            self.assertEqual(verdict(dict(evidence,**patch)),'unresolved')
        bad=deepcopy(evidence)
        bad['reports'][0][-1]='failed'
        self.assertEqual(verdict(bad),'unresolved')
