"""Positive control only. Keep developer code separate from generation."""
import ast
import tempfile
from pathlib import Path
import batch23 as b

def main():
    b.s.install()
    for batch in range(1,6):
        for i,r in b.records(batch).items():
            src=r['source_before']
            duplicate=' '.join(r['spec'].split()) in ' '.join(src.split())
            print('SPEC_CHECK',i+1,duplicate,r.get('spec_source'),flush=True)
            import textwrap
            kind='file' if r['granularity']=='file' else type(ast.parse(textwrap.dedent(src)).body[0]).__name__
            print('TARGET_KIND',i+1,kind,flush=True)
            with tempfile.TemporaryDirectory() as tmp:
                base=Path(tmp)
                try:
                    task,rel,before,reports=b.cpu.preflight(r,base)
                except (ValueError,OSError,b.cpu.subprocess.SubprocessError):
                    print('REFERENCE_CHECK',i+1,'unresolved',flush=True)
                    continue
                if [x['verdict'] for x in reports]!=['assertion','pass']*2:
                    print('REFERENCE_CHECK',i+1,'controls_unresolved',flush=True)
                    continue
                ref=r.get('source_after')
                if not ref:
                    after=(base/'fixed'/rel).read_text(encoding='utf8')
                    if r['granularity']=='file':
                        ref=after
                    else:
                        name=ast.parse(textwrap.dedent(src)).body[0].name
                        nodes=[node for node in ast.walk(ast.parse(after)) if getattr(node,'name',None)==name and isinstance(node,(ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef))]
                        if len(nodes)!=1:
                            print('REFERENCE_CHECK',i+1,'ambiguous',flush=True)
                            continue
                        ref=ast.get_source_segment(after,nodes[0])
                code,kind,complete=b.s.corrected(ref,src)
                a=dict(raw=ref,code=code,extraction=kind,completeness=complete,review_cap=False,branch='reference')
                score=b.cpu.score(r,before,rel,a,base)
                print('REFERENCE_CHECK',i+1,score['verdict'],[x['verdict'] for x in score['reports']],flush=True)

if __name__=='__main__':
    main()
