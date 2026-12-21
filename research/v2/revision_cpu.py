"""Validate both completed private bundles before isolated revision scoring."""
import json
from pilot_cpu import ROOT, fp, audit, dev, exchange, os, subprocess, tempfile, time, Path, load
from pilot_audit import check, cfg
from bugfix_agent.v2 import digest, branches, extract, prompt, MESSAGES
from bugfix_agent.model import generation_stats

def validate(folder,name,path):
    data=json.loads(path.read_bytes())
    plan=load(folder/'plan.json')
    expected={'plan.json'}
    for arm in 'ABC':
        loc=folder/name/arm
        parent=load(loc/'first.json')
        result=load(loc/'first.result.json')
        order=branches(result,cfg,parent['key'])
        check(sorted(order)==['feedback','neutral'] and result['attempt']==digest(parent))
        prefix=f'{name}/{arm}/'
        expected.update(prefix+b+'.json' for b in ['first','first.result','schedule',*order])
        for label in ('first','first.result'):
            check(data[prefix+label+'.json']['data']==load(loc/(label+'.json')))
        check(data[prefix+'schedule.json']['data']==dict(parent=digest(parent),order=order))
        for b in order:
            a=data[prefix+b+'.json']['data']
            u=a['usage']
            msg=MESSAGES[result['verdict']] if b=='feedback' else None
            if msg and result['verdict']=='syntax' and result.get('line'):
                msg+=f" Module line {result['line']}."
            check(a['feedback']==msg and a['parent']==digest(parent) and a['plan']==digest(plan))
            check((a['model'],a['branch'],a['arm'])==(name,b,arm))
            check(a['prompt']==prompt(plan['task'],plan['contexts'][arm],parent['code'].replace('<\uff5cbegin\u2581of\u2581sentence\uff5c>', '[literal BOS]'),msg))
            check(a['key']==digest([plan,name,arm,b,digest(parent),msg,a['input_ids']]))
            check(a['cap']==plan['budgets'][name] and len(a['input_ids'])==a['input_tokens']<=plan['limits'][name])
            check(extract(a['raw'],plan['task']['source_before'])==(a['code'],a['extraction'],a['completeness']))
            check(u['packages']==cfg['packages'] and cfg['models'][name]['eos_id'] in u['stop_ids'])
            check(all(u[k]==v for k,v in generation_stats(u['output_ids'],u['stop_ids'],a['cap']).items()))
            print(name,arm,b,round(u['generation_seconds'],2),u['stop_reason'])
    check(set(data)==expected and data['plan.json']['data']==plan and all(digest(e['data'])==e['checksum'] for e in data.values()))

def main():
    root = ROOT.parent/'private-phase3'
    folder = root/'jobs'/fp
    audit(Path.home()/'Downloads',folder)
    paths={n:Path.home()/'Downloads'/f'revision-{n}-complete.json' for n in cfg['models']}
    for name,path in paths.items():
        validate(folder,name,path)
    for name,path in paths.items():
        exchange(folder,name,path,'import')
    os.environ['PATH']=str(Path.home()/'AppData/Local/Programs/DockerDesktop/resources/bin')+os.pathsep+os.environ['PATH']
    os.environ.pop('DOCKER_HOST',None)
    os.environ['DOCKER_CONTEXT']='desktop-linux'
    def docker(*args):
        return subprocess.check_output(['docker',*args],text=True).strip()
    if docker('context','inspect','desktop-linux','--format','{{.Endpoints.docker.Host}}')!='npipe:////./pipe/dockerDesktopLinuxEngine' or docker('info','--format','{{.OSType}}')!='linux':
        raise RuntimeError('Local Linux engine required')
    start=time.perf_counter()
    r=dev.records()[fp]
    with tempfile.TemporaryDirectory() as tmp:
        dev.cpu.worker.build(Path(tmp))
    print('Setup seconds',round(time.perf_counter()-start,2))

    start=time.perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        dev.cpu.evaluate(r,folder,Path(tmp),list(cfg['models']),'revision')
    print('Revision replay seconds',round(time.perf_counter()-start,2))

if __name__=='__main__':
    main()
