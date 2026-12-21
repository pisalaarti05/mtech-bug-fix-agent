"""Private feasibility transport. No generated code runs on the host or GPU."""
import json, os, subprocess, sys, tempfile, time
from pathlib import Path
import study23 as s
from bugfix_agent.v2 import save, load, digest, branches
from bugfix_agent.model import pinned_tokenizer, generation_stats, chat_ids
from bugfix_agent.benchmark import run_v2_wave

cpu=s.dev.cpu
cfg=s.config
clock=time.perf_counter
# Amendment 1.1 applies only to study candidates, never to eligibility controls.
RUN_ERROR='A designated regression test raised an exception. Recheck behavior against the specification.'
s.v2.MESSAGES['runtime']=RUN_ERROR
original_score=cpu.score

def classify_candidate(out,ids,module,rel):
    if out['verdict']!='unresolved' or len(out['reports'])!=1:
        return out
    e=out['reports'][0]['evidence']
    path='/case/'+rel
    if (e.get('exit')!=1 or e.get('errors')!=0 or not e.get('calls') or
        sorted(e['collected'])!=sorted(ids) or e.get('origin')!=path or
        e.get('disk')!=out['applied_sha256'] or e.get('loads')!=[[module,path,out['applied_sha256']]]):
        return out
    expected={(node,phase) for node in ids for phase in ('setup','call','teardown')}
    if len(e['reports'])!=len(expected) or {(n,p) for n,p,_ in e['reports']}!=expected:
        return out
    if any(v!='passed' and (p!='call' or v!='failed') for _,p,v in e['reports']):
        return out
    failed={n for n,p,v in e['reports'] if v=='failed'}
    if failed and set(e['assertion'])<=failed and e.get('exception'):
        out['verdict']='assertion' if set(e['assertion'])==failed else 'runtime'
    return out

def study_score(record,tree,rel,attempt,root):
    out=original_score(record,tree,rel,attempt,root)
    return classify_candidate(out,record['fail_to_pass'],record['module'].removesuffix('.__init__'),rel)


def require(ok):
    if not ok:
        raise ValueError('Study evidence mismatch. Stop and inspect the batch.')

def indices(batch):
    require(batch in range(1,6))
    return list(range((batch-1)*5,min(batch*5,23)))

def records(batch):
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'goldset'
        cpu.worker.checkout({'repo':'andysalvo/goldset'},cfg['goldset'],path)
        with (path/'oracles.jsonl').open(encoding='utf8') as f:
            rows=[json.loads(line) for line in f if line.strip()]
    result={}
    for i in indices(batch):
        t=s.tasks[i]
        r,=[x for x in rows if x['fingerprint']==t['fingerprint']]
        require(all(r[k]==v for k,v in t.items() if k not in ('screen_index','screen_identity')))
        r['goldset_revision']=cfg['goldset']
        cpu.validate(r)
        result[i]=r
    return result

def prepare(batch):
    s.verify()
    s.install()
    toks={k:pinned_tokenizer(v) for k,v in cfg['models'].items()}
    plans={}
    for i,r in records(batch).items():
        start=clock()
        with tempfile.TemporaryDirectory() as tmp:
            tree=Path(tmp)/'source'
            cpu.worker.checkout(r,r['parent'],tree)
            fetched=clock()
            rel=r['module'].replace('.','/')+'.py'
            if not (tree/rel).is_file():
                rel='src/'+rel
            task={k:r[k] for k in ('fingerprint','spec','source_before','granularity')}
            task['chunks']=[cpu.asdict(c) for c in cpu.eligible_chunks(tree,rel,r['test_file'])]
            plan=s.prepare_locked(i,task,toks)
            plans[str(i)]=dict(plan=plan,checkout=fetched-start,retrieval=clock()-fetched)
            print('LOCK OK',i+1,r['repo'],plan['order'],plan['budgets'],flush=True)
    return plans

def check_plan(i,plan):
    t=s.tasks[i]
    require(plan['task']['fingerprint']==t['fingerprint'] and plan['config']==digest(cfg)
            and plan['order']==list(s.order(i)))
    prior=dict(plan,config=digest(s.screen),order=list(s.order(t['screen_index'])))
    require(digest([prior,t['parent'],t['commit'],t['fail_to_pass']])==t['screen_identity'])

def put(p,data):
    if p.exists():
        require(load(p)==data)
    else:
        save(p,data)

def validate_attempt(a,plan,name,arm,b,parent=None,result=None):
    u=a['usage']
    feedback=None
    if b=='feedback':
        feedback=s.v2.MESSAGES[result['verdict']]
        if result['verdict']=='syntax' and result.get('line'):
            feedback+=f" Module line {result['line']}."
    require((a['model'],a['arm'],a['branch'],a['plan'])==(name,arm,b,digest(plan)))
    require(a['parent']==(digest(parent) if parent else None) and a['feedback']==feedback)
    require(a['prompt']==s.study_prompt(plan['task'],plan['contexts'][arm],parent and parent['code'],feedback))
    require(a['feedback_type']==(result['verdict'] if feedback else None))
    require(a['key']==digest([plan,name,arm,b,digest(parent),feedback,a['input_ids']]))
    require(a['cap']==plan['budgets'][name] and len(a['input_ids'])==a['input_tokens']<=plan['limits'][name])
    require(s.corrected(a['raw'],plan['task']['source_before'])==(a['code'],a['extraction'],a['completeness']))
    require(u['packages']==cfg['packages'] and cfg['models'][name]['eos_id'] in u['stop_ids'])
    require(0<len(u['output_ids'])<=a['cap'] and a['review_cap']==u['cap_hit'])
    require(all(u[k]==v for k,v in generation_stats(u['output_ids'],u['stop_ids'],a['cap']).items()))

def transfer(folder,item,name,wave,restore=False):
    plan=item['plan']
    put(folder/'plan.json',plan)
    require(set(item['arms'])==set('ABC'))
    for arm in 'ABC':
        cell=folder/name/arm
        entries=item['arms'][arm]
        parent=entries['first']
        validate_attempt(parent,plan,name,arm,'first')
        put(cell/'first.json',parent)
        allowed={'first'}
        if wave!='first':
            result=entries['first.result']
            require(result['attempt']==digest(parent) and result['verdict'] in [*s.v2.MESSAGES,'pass'])
            allowed.add('first.result')
            if not restore:
                require(load(cell/'first.result.json')==result)
            else:
                put(cell/'first.result.json',result)
            if wave=='revision':
                order=branches(result,cfg,parent['key'])
                require(entries['schedule']==dict(parent=digest(parent),order=order))
                allowed.update(['schedule',*order])
                put(cell/'schedule.json',entries['schedule'])
                for b in order:
                    validate_attempt(entries[b],plan,name,arm,b,parent,result)
                    put(cell/(b+'.json'),entries[b])
        require(set(entries)==allowed)

def collect(folder,name,wave):
    arms={}
    for arm in 'ABC':
        cell=folder/name/arm
        labels=['first']
        if wave!='first':
            labels+=['first.result']
        if wave=='revision':
            labels+=['schedule',*load(cell/'schedule.json')['order']]
        arms[arm]={k:load(cell/(k+'.json')) for k in labels}
    return dict(plan=load(folder/'plan.json'),arms=arms)

def filename(batch,name,wave):
    return f'study23-b{batch}-{name}-{wave}.json'

def read_bundle(path,batch,name,wave,partial=False):
    data=load(path)
    require((data['batch'],data['name'],data['wave'])==(batch,name,wave))
    items=data['items']
    wanted=indices(batch)
    require(set(items)=={str(i) for i in (wanted[:len(items)] if partial else wanted)})
    for k,item in items.items():
        check_plan(int(k),item['plan'])
    return items

def gpu(batch,name,wave,plans,adapter,download,review=None,resume=None):
    s.install()
    require(wave in ('first','revision'))
    ids=indices(batch)
    prior=read_bundle(review,batch,name,'review') if wave=='revision' else {}
    items=read_bundle(resume,batch,name,wave,True) if resume else {}
    base=Path('/content/study23')/str(batch)/name
    class Guard:
        tokenizer=adapter.tokenizer
        spec=adapter.spec
        def generate_ids(self,x,cap):
            s.require_open()
            raw,u=adapter.generate_ids(x,cap)
            body=u['output_ids'][:-1] if u['stop_reason']=='eos' else u['output_ids']
            require(raw==self.tokenizer.decode(body,skip_special_tokens=False,clean_up_tokenization_spaces=False))
            u['session']=getattr(adapter,'session',{})
            return raw,u
    for pos,i in enumerate(ids,1):
        k=str(i)
        folder=base/k
        plan=plans[k]['plan']
        check_plan(i,plan)
        put(folder/'plan.json',plan)
        if prior:
            transfer(folder,prior[k],name,'review',True)
        if k in items:
            transfer(folder,items[k],name,wave,True)
        start=clock()
        attempts=run_v2_wave(folder,Guard(),name,cfg,wave)
        for a in attempts:
            require(a['input_ids']==chat_ids(adapter.tokenizer,a['prompt']))
        if k not in items:
            items[k]=dict(collect(folder,name,wave),checkout=plans[k]['checkout'],
                          retrieval=plans[k]['retrieval'],elapsed=clock()-start)
        transfer(folder,items[k],name,wave,True)
        last=pos==len(ids)
        out=base/(filename(batch,name,wave) if last else filename(batch,name,wave+'-'+str(pos)))
        save(out,dict(batch=batch,name=name,wave=wave,items=items))
        print('SAVED',out.name,len(attempts),'cap hits',sum(a['review_cap'] for a in attempts),flush=True)
        if not resume or last or pos>len(load(resume)['items']):
            download(str(out))
    print('COMPLETE',batch,name,wave)

def replay(batch,wave):
    s.verify()
    s.install()
    require(wave in ('first','revision'))
    cpu.score=study_score
    root=cpu.ROOT.parent/'private-phase4'/f'b{batch}'
    names=s.model_order(batch-1)
    for name in names:
        items=read_bundle(Path.home()/'Downloads'/filename(batch,name,wave),batch,name,wave)
        for k,item in items.items():
            transfer(root/s.tasks[int(k)]['fingerprint'],item,name,wave)
        put(root/filename(batch,name,wave),items)
    os.environ['PATH']=str(Path.home()/'AppData/Local/Programs/DockerDesktop/resources/bin')+os.pathsep+os.environ['PATH']
    os.environ.pop('DOCKER_HOST',None)
    os.environ['DOCKER_CONTEXT']='desktop-linux'
    def docker(*args):
        return subprocess.check_output(['docker',*args],text=True).strip()
    require(docker('context','inspect','desktop-linux','--format','{{.Endpoints.docker.Host}}')=='npipe:////./pipe/dockerDesktopLinuxEngine')
    require(docker('info','--format','{{.OSType}}')=='linux')
    with tempfile.TemporaryDirectory() as tmp:
        cpu.worker.build(Path(tmp))
    # Match Linux's case-sensitive component ordering on Windows.
    if os.name=='nt':
        original=cpu.eligible_chunks
        def linux_chunks(*args):
            return sorted((c for c in original(*args) if c.path.endswith('.py')),
                          key=lambda c:(tuple(c.path.split('/')),c.start_line))
        cpu.eligible_chunks=linux_chunks
    review={n:{} for n in names}
    for i,r in records(batch).items():
        folder=root/r['fingerprint']
        print('TASK',i+1,r['repo'],flush=True)
        start=clock()
        with tempfile.TemporaryDirectory() as tmp:
            cpu.evaluate(r,folder,Path(tmp),names,wave)
        timing=folder/(wave+'.time.json')
        if not timing.exists():
            save(timing,clock()-start)
        for name in names:
            for arm in 'ABC':
                cell=folder/name/arm
                for b in (['first'] if wave=='first' else load(cell/'schedule.json')['order']):
                    require(load(cell/(b+'.result.json'))['verdict']!='unresolved')
            review[name][str(i)]=collect(folder,name,'review')
    if wave=='first':
        for n in names:
            put(root/filename(batch,n,'review'),dict(batch=batch,name=n,wave='review',items=review[n]))
    print('CPU COMPLETE',batch,wave)

if __name__=='__main__':
    replay(int(sys.argv[1]),sys.argv[2])
