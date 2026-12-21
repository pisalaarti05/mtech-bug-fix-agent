"""Prepare only the five development cases. Never include them in final scores."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import time

import cpu_v2 as cpu
from bugfix_agent.v2 import prepare, save, load, digest
from bugfix_agent.model import pinned_tokenizer

PILOT = ("4e210790188a0356", "cbafae4011f8117b", "1f881a956841fe4f",
         "d2509b7ca26e23a0", "ce753d7eea707e6a")


def candidate_screen(records, toks):
    """Upper bound only. No candidate code runs or enters the model."""
    import csv
    from hashlib import sha256
    from bugfix_agent.v2 import prompt, output_budget
    from bugfix_agent.model import chat_ids
    def rank(value):
        return sha256(('mtech-goldset-eval-v1:'+value).encode()).digest()
    pilots = {r['repo'] for r in records if r['fingerprint'] in PILOT}
    chosen = {}
    for r in sorted(records, key=lambda x:rank(x['fingerprint'])):
        if r['fingerprint'] not in PILOT and str(r['committed_at'])[:10] > '2024-09-19':
            chosen.setdefault(r['repo'],r)
    ordered = sorted(chosen,key=rank)
    with (cpu.ROOT/'research/protocol/goldset-evaluation-sample.csv').open(encoding='utf-8-sig') as f:
        prior = [r['fingerprint'] for r in csv.DictReader(f)]
    if [chosen[k]['fingerprint'] for k in ordered[:30]] != prior:
        raise ValueError('v1 order mismatch')
    for repo in ordered[30:]+ordered[:30]:
        r = chosen[repo]
        reason = 'pilot' if repo in pilots else 'pending'
        if reason=='pending':
            try:
                cpu.validate(dict(r,goldset_revision=cpu.CONFIG['goldset']))
                for tok in toks.values():
                    cap=output_budget(len(tok.encode(r['source_before'],add_special_tokens=False)),cpu.CONFIG['output_cap'])
                    if len(chat_ids(tok,prompt(r,[],'','')))+cap+cpu.CONFIG['feedback_limit']+16>cpu.CONFIG['input_limit']:
                        reason='budget'
            except ValueError:
                reason='validation'
        print('POOL',r['fingerprint'],repo,r['granularity'],reason,'prior' if r['fingerprint'] in prior else 'fresh',flush=True)


def records(toks=None):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / "goldset"
        cpu.worker.checkout({"repo":"andysalvo/goldset"}, cpu.CONFIG["goldset"], folder)
        with (folder / "oracles.jsonl").open(encoding="utf8") as f:
            cases = {}
            pool = []
            for line in f:
                if not line.strip():
                    continue
                record = json.loads(line)
                pool.append(record)
                fp = record["fingerprint"]
                if fp in PILOT:
                    if fp in cases:
                        raise ValueError("duplicate development task")
                    record["goldset_revision"] = cpu.CONFIG["goldset"]
                    cases[fp] = record
        if set(cases) != set(PILOT):
            raise ValueError("missing pinned development tasks")
        if toks:
            candidate_screen(pool,toks)
        return cases


def main(root):
    toks = {k:pinned_tokenizer(v) for k,v in cpu.CONFIG["models"].items()}
    with tempfile.TemporaryDirectory() as tmp:
        cpu.worker.build(Path(tmp))
    cases = records(toks)
    summary = {}
    for i, fp in enumerate(PILOT):
        started = time.perf_counter()
        record = cases[fp]
        folder = root / "jobs" / fp
        private = root / "records" / (fp+".json")
        private.parent.mkdir(parents=True, exist_ok=True)
        private.write_text(json.dumps(record), encoding="utf8")
        try:
            with tempfile.TemporaryDirectory() as tmp:
                cpu.evaluate(record, folder, Path(tmp), [], "prepare")
            plan = prepare(load(folder/"task.json"), toks, cpu.CONFIG, i)
            if (folder/"plan.json").exists() and load(folder/"plan.json") != plan:
                raise ValueError("plan changed; start a new protocol folder")
            save(folder/"plan.json",plan)
            summary[fp] = dict(status="ready", match=plan["match"], budgets=plan["budgets"],
                               identity=digest(plan))
        except (ValueError, OSError, subprocess.SubprocessError) as exc:
            summary[fp] = dict(status="excluded", reason=str(exc) if type(exc) is ValueError
                               else type(exc).__name__)
        preflight = root / "jobs" / "cpu-evidence" / fp / "preflight.json"
        if preflight.exists() and load(preflight)["record"] == digest(record):
            summary[fp]["controls"] = [
                [r["verdict"], r["evidence"].get("exception", [None])[0],
                 len(r["evidence"]["collected"]), r["evidence"]["calls"]]
                for r in load(preflight)["reports"]]
        summary[fp]["seconds"] = round(time.perf_counter()-started,3)
        print("DEVELOPMENT", fp, json.dumps(summary[fp]), flush=True)
        save(root/"eligibility.json", summary)
    if not any(r["status"]=="ready" for r in summary.values()):
        raise SystemExit("No eligible development tasks")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("private_root",type=Path)
    main(parser.parse_args().private_root)
