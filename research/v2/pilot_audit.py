"""Offline Phase 3 checks. Never execute generated Python."""
import ast, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
from bugfix_agent.v2 import digest, extract, prompt, save, MESSAGES
from bugfix_agent.model import generation_stats

cfg = json.loads((ROOT/'configs/v2.yaml').read_text())
fp = 'cbafae4011f8117b'
def check(ok):
    if not ok:
        raise ValueError('Pilot integrity mismatch')

def audit(downloads, folder):
    rows = []
    plans = None
    for name in ('qwen','deepseek'):
        path = downloads/f'pilot-{name}-complete.json'
        data = json.loads(path.read_bytes())
        first = json.loads((downloads/f'pilot-{name}-first.json').read_bytes())
        check(data['revision']==first['revision']=='993afc8626a35668a4535a954cfa49f7692bdaa5')
        check(data['model']==first['model']==name)
        check(data['plans']==first['plans'] and plans in (None,data['plans']))
        plans = data['plans']
        check(digest(plans['etils'])=='7d2b5ff89ed8c6f21cb96b61f0b33ae1c26201f7c767952fcac82d9e7f7826fc')
        expected = {f'etils/{name}/{arm}/first.json' for arm in 'ABC'}
        check(set(first['files'])==expected and all(data['files'][k]==v for k,v in first['files'].items()))
        check(set(data['files'])==expected|{k.replace('etils','fixture') for k in expected}|{f'fixture/{name}/A/{b}.json' for b in ('neutral','feedback')})
        for key,e in data['files'].items():
            case,_,arm,file = key.split('/')
            plan = plans[case]
            a = e['data']
            u = a['usage']
            branch = file[:-5]
            check(digest(a)==e['checksum'] and a['plan']==digest(plan) and plan['config']==digest(cfg))
            check((a['model'],a['arm'],a['branch'])==(name,arm,branch))
            parent = None if branch=='first' else dict(branch='first',arm='A',model=name,plan=digest(plan),code='def add(',key=digest(['forced',name,plan]))
            feedback = MESSAGES['syntax']+' Module line 1.' if branch=='feedback' else None
            check(a['parent']==(digest(parent) if parent else None) and a['feedback']==feedback)
            check(a['prompt']==prompt(plan['task'],plan['contexts'][arm],parent and parent['code'],feedback))
            check(a['key']==digest([plan,name,arm,branch,digest(parent),feedback,a['input_ids']]))
            check(len(a['input_ids'])==a['input_tokens']<=plan['limits'][name] and a['cap']==plan['budgets'][name])
            check(u['packages']==cfg['packages'] and cfg['models'][name]['eos_id'] in u['stop_ids'])
            check(all(u[k]==v for k,v in generation_stats(u['output_ids'],u['stop_ids'],a['cap']).items()))
            src = plan['task']['source_before']
            check(extract(a['raw'],src)==(a['code'],a['extraction'],a['completeness']))
            try:
                node = ast.parse(a['code'])
                status = 'parsed'
                if case=='fixture':
                    status = 'exact' if ast.dump(node)==ast.dump(ast.parse(src.replace('return a - b','return a + b'))) else 'different'
            except SyntaxError:
                status = 'invalid'
            rows.append(dict(id=key,extraction=a['extraction'],syntax=status,**{k:u[k] for k in ('gpu','load_seconds','generation_seconds','output_tokens','peak_bytes','stop_reason','cap_hit')}))
            if case=='etils':
                dest = folder/name/arm/file
                if dest.exists():
                    check(json.loads(dest.read_bytes())==e)
                save(dest,a)
    dest = folder/'plan.json'
    check(not dest.exists() or json.loads(dest.read_bytes())['data']==plans['etils'])
    save(dest,plans['etils'])
    return rows

if __name__=='__main__':
    print(json.dumps(audit(Path.home()/'Downloads',ROOT.parent/'private-phase3'/'jobs'/fp),indent=2))
