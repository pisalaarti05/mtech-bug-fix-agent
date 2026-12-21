"""Post-hoc Batch 1 sensitivity only. Do not import into scored runs."""
import ast
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path
import batch23 as b

ROOT=b.cpu.ROOT.parent/'private-phase4'/'b1'
DEST=ROOT.parent/'diagnostics-b1'
def syntax(code):
    return ast.dump(ast.parse(code))

def inspect():
    b.s.install()
    candidates={}
    counts=Counter()
    for n in b.cfg['models']:
        data=b.load(ROOT/b.filename(1,n,'revision'))
        for k,item in data.items():
            i=int(k)
            plan=item['plan']
            b.check_plan(i,plan)
            task=plan['task']
            source=task['source_before']
            for arm,x in item['arms'].items():
                for stage in ('first','neutral','feedback'):
                    a=x[stage]
                    rec=b.load(ROOT/'cpu-evidence'/task['fingerprint']/n/arm/(stage+'.json'))
                    b.require(rec['attempt']==b.digest(a))
                    code=a['code']
                    counts['attempts']+=1
                    if rec['verdict']!='extraction':
                        try:
                            counts['original_same_ast' if syntax(code)==syntax(source) else 'original_changed_ast']+=1
                        except SyntaxError:
                            counts['invalid']+=1
                        continue
                    if a['raw'].count('```')!=2:
                        counts['unpaired_or_multiple']+=1
                        continue
                    match=re.search(r'```(?:python|py)?[ \t]*\r?\n(.*?)\r?\n[ \t]*```',a['raw'],re.S|re.I)
                    if not match:
                        counts['unsupported']+=1
                        continue
                    raw=match.group(1)
                    code,kind,status=b.s.corrected(raw,source)
                    if status!='structure_only':
                        counts['invalid_or_missing_definition']+=1
                        continue
                    if syntax(code)==syntax(source):
                        counts['block_same_ast']+=1
                        continue
                    counts['block_changed_ast']+=1
                    key=b.digest([i,code])
                    entry=candidates.setdefault(key,dict(index=i,raw=raw,code=code,extraction=kind,completeness=status,review_cap=a['review_cap'],branch='diagnostic',ids=[]))
                    entry['ids'].append([n,i+1,arm,stage])
    b.require(counts['attempts']==90)
    print(dict(counts),'distinct alternatives',len(candidates))
    for c in candidates.values():
        print(c['ids'])
    return candidates

def replay(candidates):
    os.environ['PATH']=str(Path.home()/'AppData/Local/Programs/DockerDesktop/resources/bin')+os.pathsep+os.environ['PATH']
    os.environ.pop('DOCKER_HOST',None)
    os.environ['DOCKER_CONTEXT']='desktop-linux'
    def docker(*args):
        return subprocess.check_output(['docker',*args],text=True).strip()
    b.require(docker('context','inspect','desktop-linux','--format','{{.Endpoints.docker.Host}}')=='npipe:////./pipe/dockerDesktopLinuxEngine')
    b.require(docker('info','--format','{{.OSType}}')=='linux')
    with tempfile.TemporaryDirectory() as tmp:
        b.cpu.worker.build(Path(tmp))
    for i,r in b.records(1).items():
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            task,rel,tree,reports=b.cpu.preflight(r,root)
            b.require([v['verdict'] for v in reports]==['assertion','pass']*2)
            b.require(task['source_before']==b.load(ROOT/r['fingerprint']/'plan.json')['task']['source_before'])
            scores={}
            for key,c in candidates.items():
                if c['index']!=i:
                    continue
                scores[key]=dict(ids=c['ids'],score=b.study_score(r,tree,rel,c,root))
                print(i+1,key[:10],scores[key]['score']['verdict'],flush=True)
            data=dict(controls=reports,scores=scores)
            b.save(DEST/(str(i+1)+'-'+b.digest(data)+'.json'),data)
    print('DIAGNOSTIC COMPLETE')

if __name__=='__main__':
    candidates=inspect()
    if sys.argv[1:]==['--docker']:
        replay(candidates)
