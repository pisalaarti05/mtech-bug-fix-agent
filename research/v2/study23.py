"""Locked feasibility configuration. Use a dedicated single-writer study process."""
from pathlib import Path
from datetime import datetime, timezone, timedelta
from collections import Counter
import csv
import json
from pilot_cpu import corrected, dev
from bugfix_agent import v2
from bugfix_agent.v2 import digest, order, model_order

HERE=Path(__file__).resolve().parent
CUTOFF=datetime(2027,1,21,tzinfo=timezone(timedelta(hours=5,minutes=30)))
manifest=json.loads((HERE/'feasibility23.json').read_bytes())
base=dev.cpu.CONFIG
if digest(manifest)!='c14300de67e1148d0ddf6dae0df8a5095577992740a0c572e15bcd30aa69041c' or digest(base)!='9466cb5b47fd8856c0a813444cdde6d499c39473947e7b18d150a6792defc584':
    raise ValueError('Study inputs changed')
screen=dict(base,input_limit=6144)
config=dict(screen,protocol='feasibility23-v1')
tasks=manifest['tasks']
original_prompt=v2.prompt

def study_prompt(task,snippets,previous=None,feedback=None):
    if previous is not None:
        previous=previous.replace('<\uff5cbegin\u2581of\u2581sentence\uff5c>','[literal BOS]')
    return original_prompt(task,snippets,previous,feedback)

def install():
    """Both GPU and CPU must opt in. Never mix study and historical runs."""
    v2.prompt=study_prompt
    v2.extract=corrected
    dev.cpu.extract=corrected
    dev.cpu.CONFIG=config

def schedule():
    return [dict(index=i,fingerprint=t['fingerprint'],batch=i//5,
                 models=list(model_order(i//5)),arms=list(order(i))) for i,t in enumerate(tasks)]

def prepare_locked(index,task,tokenizers):
    rec=tasks[index]
    prior=v2.prepare(task,tokenizers,screen,rec['screen_index'])
    if digest([prior,rec['parent'],rec['commit'],rec['fail_to_pass']])!=rec['screen_identity']:
        raise ValueError('Screen identity changed')
    return dict(prior,config=digest(config),order=list(order(index)))

def require_open():
    if datetime.now(timezone.utc)>=CUTOFF:
        raise RuntimeError('Study closed to new attempts')

def verify():
    with (HERE/'eligibility_6144.csv').open(encoding='utf-8-sig') as stream:
        selected=[r for r in csv.DictReader(stream) if r['history']=='fresh' and r['status']=='ready']
    if len(selected)!=23 or len(set(t['repo'].lower() for t in tasks))!=23:
        raise ValueError('Cohort size or uniqueness')
    for t,r in zip(tasks,selected,strict=True):
        if (t['fingerprint'],t['repo'],t['screen_identity'],t['screen_index'])!=(r['fingerprint'],r['repo'],r['plan_and_tests_sha256'],int(r['screen_order'])-1):
            raise ValueError('Ledger mismatch')
    counts=Counter(''.join(s['arms']) for s in schedule())
    if sorted(counts.values())!=[3,4,4,4,4,4]:
        raise ValueError('Unbalanced arms')
    print(digest(config),digest(schedule()),counts)

if __name__=='__main__':
    verify()
