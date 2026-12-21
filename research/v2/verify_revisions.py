"""Run locally on the private operator host. Print aggregate rows only."""
from revision_cpu import ROOT, cfg, fp, validate, Path, json, load, digest, check

def verify():
    job=ROOT.parent/'private-phase3/jobs'/fp
    ev=job.parent/'cpu-evidence'/fp
    pre=load(ev/'preflight.json')
    check(pre['eligible'] and [r['verdict'] for r in pre['reports']]==['assertion','pass']*2)
    rows=[]
    for name in cfg['models']:
        path=Path.home()/'Downloads'/f'revision-{name}-complete.json'
        validate(job,name,path)
        full=json.loads(path.read_bytes())
        check(all(load(job/k)==e['data'] for k,e in full.items()))
        for i in range(1,6):
            partial=json.loads((path.parent/f'revision-{name}-{i}.json').read_bytes())
            check(all(full[k]==e for k,e in partial.items()) and sum(k.endswith(('feedback.json','neutral.json')) for k in partial)==i)
        for arm in 'ABC':
            for b in ['first','feedback','neutral']:
                a=load(job/name/arm/(b+'.json'))
                v=load(job/name/arm/(b+'.result.json'))
                evidence=load(ev/name/arm/(b+'.json'))
                check(v['attempt']==digest(a)==evidence['attempt'] and v['verdict']==evidence['verdict'])
                for r in evidence['reports']:
                    check(r['evidence']['disk']==evidence['applied_sha256'])
                if v['verdict']=='pass':
                    check([r['verdict'] for r in evidence['reports']]==['pass','pass'])
                if v['verdict']=='syntax':
                    check([r['verdict'] for r in evidence['reports']]==['syntax'])
                u=a['usage']
                rows.append(dict(model=name,arm=arm,stage=b,verdict=v['verdict'],reports=[r['verdict'] for r in evidence['reports']],**{k:u[k] for k in ('gpu','peak_bytes','generation_seconds','load_seconds','output_tokens','stop_reason','cap_hit')}))
    return rows

if __name__=='__main__':
    check(verify()==json.loads(Path(__file__).with_name('revision_metrics.json').read_bytes()))
    print('Verified all 18 attempts and 10 intermediate checkpoints')
