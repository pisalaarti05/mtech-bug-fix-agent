"""Public synthetic smoke test. Real tokenizers, real Docker, deterministic fake outputs."""
from pathlib import Path
import tempfile

import cpu_v2 as cpu
from bugfix_agent.v2 import prepare, save, load
from bugfix_agent.model import pinned_tokenizer, generation_stats
from bugfix_agent.benchmark import run_v2_wave

config = cpu.CONFIG
bad = "def add(a, b):\n    return a - b"
good = bad.replace(" - ", " + ")
record = dict(repo="fixture/arithmetic", parent="a"*40, commit="b"*40, fingerprint="0"*16,
              spec="Return the sum of the two numbers.", granularity="function",
              test_file="test_calc.py", module="calc", fail_to_pass=["test_calc.py::test_add"],
              source_before=bad, goldset_revision=config["goldset"])


def fixture(task, rev, folder):
    folder.mkdir()
    (folder / "calc.py").write_text((bad if rev == task["parent"] else good)+"\n")
    (folder / "test_calc.py").write_text("from calc import add\ndef test_add(): assert add(2,3)==5\n")
    for i in range(8):
        (folder / f"util{i}.py").write_text("def helper(x):\n    return x + 1\n"*20)


class Fake:
    def __init__(self, key, tokenizer):
        self.spec, self.tokenizer = config["models"][key], tokenizer
        self.calls = 0

    def generate_ids(self, ids, cap):
        code = ["def add(", bad, good][self.calls] if self.calls < 3 else good
        self.calls += 1
        return code, generation_stats([1,2],[2],cap)


def main():
    toks = {k:pinned_tokenizer(v) for k,v in config["models"].items()}
    with tempfile.TemporaryDirectory() as tmp:
        cpu.worker.build(Path(tmp))
    cpu.worker.checkout = fixture
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / "job"
        def evaluate(wave):
            with tempfile.TemporaryDirectory() as scratch:
                cpu.evaluate(record, folder, Path(scratch), list(toks), wave)
        evaluate("prepare")
        plan = prepare(load(folder / "task.json"), toks, config, 0)
        save(folder/"plan.json", plan)
        models = {k: Fake(k,tok) for k,tok in toks.items()}
        for wave in ("first","revision"):
            for name, model in models.items():
                attempts = run_v2_wave(folder, model, name, config, wave)
                assert attempts == run_v2_wave(folder, model, name, config, wave)
            evaluate(wave)
        for name, model in models.items():
            assert model.calls == 7
            for arm, expected in zip("ABC", ("syntax","unchanged","pass")):
                cell = folder / name / arm
                assert load(cell / "first.result.json")["verdict"] == expected
                labels = load(cell / "schedule.json")["order"]
                assert set(labels) == (set() if arm == "C" else {"neutral","feedback"})
                for label in labels:
                    assert load(cell / f"{label}.result.json")["verdict"] == "pass"
        print("V2 SMOKE PASS", plan["match"], "synthetic outputs only")


if __name__ == "__main__":
    main()
