"""Private Windows pilot replay. Keep original attempts and diagnostic rescoring separate."""
import ast, os, subprocess, tempfile, time
from pathlib import Path
import development as dev
from pilot_audit import audit, fp, ROOT
from exchange import exchange
from bugfix_agent.v2 import load, save, extract

def corrected(raw,source):
    code,kind,status = extract(raw,source)
    if kind!='extraction' or not code.strip() or not any(x.strip().startswith('```') for x in code.splitlines()):
        return code,kind,status
    try:
        tree = ast.parse(code)
        old = ast.parse(source)
    except SyntaxError:
        return code,kind,status
    if not tree.body:
        return code,kind,status
    def names(t):
        return {(type(n),n.name) for n in t.body if isinstance(n,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef))}
    return code, 'fenced' if raw.strip().startswith('```') else 'plain', 'missing_definition' if names(old)-names(tree) else 'structure_only'

def main():
    root = ROOT.parent/'private-phase3'
    folder = root/'jobs'/fp
    audit(Path.home()/'Downloads',folder)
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
    for label,fn in [('original',extract),('diagnostic',corrected)]:
        job=folder if label=='original' else root/'diagnostic'/fp
        print(label,flush=True)
        start=time.perf_counter()
        if label=='diagnostic':
            save(job/'plan.json',load(folder/'plan.json'))
            for p in folder.glob('*/*/first.json'):
                a=load(p)
                a['code'],a['extraction'],a['completeness']=fn(a['raw'],r['source_before'])
                save(job/p.relative_to(folder),a)
        dev.cpu.extract=fn
        with tempfile.TemporaryDirectory() as tmp:
            dev.cpu.evaluate(r,job,Path(tmp),list(dev.cpu.CONFIG['models']),'first')
        print('Replay seconds',round(time.perf_counter()-start,2))
        if label=='original':
            for name in dev.cpu.CONFIG['models']:
                path=root/(name+'-review.json')
                if not path.exists():
                    exchange(job,name,path,'export')
    print('PILOT CPU COMPLETE')

if __name__=='__main__':
    main()
