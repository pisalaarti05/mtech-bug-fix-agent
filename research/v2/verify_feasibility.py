"""Read private operator reports and emit aggregate measurements only."""
from hashlib import sha256
from feasibility_check import ROOT, fp, Path, check, check_downloads, load, digest, corrected, verify, json
from pilot_cpu import dev

def verify_all():
    check_downloads()
    check(verify()==json.loads(Path(__file__).with_name('revision_metrics.json').read_bytes()))
    base=ROOT.parent/'private-phase3'
    job=base/'jobs'/fp
    task=load(job/'plan.json')['task']
    report=load(base/'parser-review'/'5f0443d27f1cc46543cf93bea981acb7174e5afd1b5a603beb06afa13301b544.json')
    controls=report['controls']
    check(digest(controls)=='5f0443d27f1cc46543cf93bea981acb7174e5afd1b5a603beb06afa13301b544')
    check([r['verdict'] for r in controls]==['assertion','pass']*2)
    gold=controls[1]['evidence']
    ids=gold['collected']
    module,rel,_=gold['loads'][0]
    rel=rel.removeprefix('/case/')
    check(len(set(ids))==len(ids)==1)
    def recheck(r,disk):
        e=r['evidence']
        check(e['python']=='3.13.18' and e['disk']==disk)
        check(dev.cpu.worker.classify(e,module,rel,ids,disk)==r['verdict'])
    for i,r in enumerate(controls):
        recheck(r,controls[i%2]['evidence']['disk'])
    rows=[]
    for name in ('qwen','deepseek'):
        for arm in 'ABC':
            for stage in ('first','feedback','neutral'):
                key=f'{name}/{arm}/{stage}'
                a=load(job/(key+'.json'))
                entry=report['attempts'][key]
                check(entry['original']==digest(a))
                a['code'],a['extraction'],a['completeness']=corrected(a['raw'],task['source_before'])
                s=entry['score']
                check(s['attempt']==digest(a) and s['raw_sha256']==sha256(a['raw'].encode()).hexdigest())
                verdict=s['verdict']
                expected={'pass':['pass','pass'],'collection':['collection'],'syntax':['syntax'],'extraction':[]}
                check([r['verdict'] for r in s['reports']]==expected[verdict])
                check((verdict=='extraction')==(a['extraction']=='extraction'))
                for r in s['reports']:
                    recheck(r,s['applied_sha256'])
                rows.append(dict(id=key,verdict=verdict,calls=[r['evidence'].get('calls',0) for r in s['reports']]))
                if verdict=='pass':
                    print(key,s['applied_sha256'][:12])
    check(len(report['attempts'])==len(rows)==18)
    gpu={}
    for name in ('qwen','deepseek'):
        r=load(Path.home()/'Downloads'/f'feasibility-{name}.json')
        gpu[name]=dict(input_tokens=r['input_tokens'],elapsed=r['elapsed'],**{k:r['usage'][k] for k in ('gpu','output_tokens','stop_reason','generation_seconds','peak_bytes','load_seconds')})
    return dict(gpu=gpu,diagnostic_only=rows)

if __name__=='__main__':
    data=verify_all()
    p=Path(__file__).with_name('feasibility_metrics.json')
    if p.exists():
        check(json.loads(p.read_bytes())==data)
    else:
        p.write_text(json.dumps(data,indent=2)+'\n')
    print('Verified both sessions and all 18 diagnostic records')
