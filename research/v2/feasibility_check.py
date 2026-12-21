"""Private operator preflight. Rescore saved revisions without changing pilot verdicts."""
from revision_cpu import ROOT, fp, cfg, Path, load, digest, check, generation_stats, dev, tempfile, os, subprocess
from pilot_cpu import corrected
from verify_revisions import verify
import json

def check_downloads():
    restored=None
    for name in ('qwen','deepseek'):
        r=load(Path.home()/'Downloads'/f'feasibility-{name}.json')
        u=r['usage']
        check(r['model']==cfg['models'][name] and r['revision']=='993afc8626a35668a4535a954cfa49f7692bdaa5')
        check(r['config']==digest(dict(cfg,input_limit=6144)) and r['restored']==restored)
        check(r['input_tokens']==6144 and r['output_sha']!=digest('') and u['peak_bytes']>0)
        check(u['packages']==cfg['packages'] and cfg['models'][name]['eos_id'] in u['stop_ids'])
        check(all(u[k]==v for k,v in generation_stats(u['output_ids'],u['stop_ids'],128).items()))
        restored=digest(r)
        print('PREFLIGHT',name,u['gpu'],u['peak_bytes'],u['stop_reason'],r['elapsed'])

def main():
    check_downloads()
    check(verify()==json.loads(Path(__file__).with_name('revision_metrics.json').read_bytes()))
    os.environ['PATH']=str(Path.home()/'AppData/Local/Programs/DockerDesktop/resources/bin')+os.pathsep+os.environ['PATH']
    os.environ.pop('DOCKER_HOST',None)
    os.environ['DOCKER_CONTEXT']='desktop-linux'
    def docker(*args):
        return subprocess.check_output(['docker',*args],text=True).strip()
    check(docker('context','inspect','desktop-linux','--format','{{.Endpoints.docker.Host}}')=='npipe:////./pipe/dockerDesktopLinuxEngine')
    check(docker('info','--format','{{.OSType}}')=='linux')
    cpu=dev.cpu
    job=ROOT.parent/'private-phase3'/'jobs'/fp
    record=dev.records()[fp]
    cpu.validate(record)
    with tempfile.TemporaryDirectory() as tmp:
        cpu.worker.build(Path(tmp))
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        task,rel,tree,reports=cpu.preflight(record,root)
        check([r['verdict'] for r in reports]==['assertion','pass']*2)
        check(digest(task)==load(job/'plan.json')['inputs'])
        cpu.extract=corrected
        results={'controls':reports,'attempts':{}}
        for name in cfg['models']:
            for arm in 'ABC':
                for stage in ('first','feedback','neutral'):
                    a=load(job/name/arm/(stage+'.json'))
                    original=digest(a)
                    a['code'],a['extraction'],a['completeness']=corrected(a['raw'],record['source_before'])
                    result=cpu.score(record,tree,rel,a,root)
                    key='/'.join((name,arm,stage))
                    results['attempts'][key]=dict(original=original,score=result)
                    print(key,result['verdict'],flush=True)
                    cpu.save(ROOT.parent/'private-phase3'/'parser-review'/f'{digest(results["controls"])}.json',results)
    print('DIAGNOSTIC COMPLETE')

if __name__=='__main__':
    main()
