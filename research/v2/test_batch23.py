"""CPU integration with native tokenizers. No model or candidate execution."""
from pathlib import Path
import tempfile
from unittest.mock import patch
import batch23 as b

def exercise(batch):
    plans=b.prepare(batch)
    count=len(plans)
    for k,x in plans.items():
        p=x['plan']
        left,right=p['contexts']['B'],p['contexts']['C']
        norm=lambda t:' '.join(t.split())
        overlap=len({norm(c['text']) for c in left}&{norm(c['text']) for c in right})
        target=norm(p['task']['source_before'])
        copied=any(target in norm(c['text']) for c in left+right)
        print('PAIR_CHECK',k,len(left),overlap,copied,max(abs(v) for v in p['match']['deviation'].values()))
        b.require(len(left)==len(right)>0 and not {c['path'] for c in left}&{c['path'] for c in right})

    for n,spec in b.cfg['models'].items():
        class Fake:
            tokenizer=b.pinned_tokenizer(spec)
            calls=0
            def generate_ids(self,ids,cap):
                self.calls+=1
                end=self.spec['eos_id']
                body=self.tokenizer.encode('def broken(',add_special_tokens=False)
                return 'def broken(',dict(b.generation_stats(body+[end],[end],cap),packages=b.cfg['packages'],stop_ids=[end],output_ids=body+[end])
        f=Fake()
        f.spec=spec
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            def session(k):
                return patch.object(b,'Path',lambda x:root/k if x=='/content/study23' else Path(x))
            outputs=[]
            with session('first'):
                b.gpu(batch,n,'first',plans,f,outputs.append)
            b.require(f.calls==3*count)
            with session('restore'):
                b.gpu(batch,n,'first',plans,f,lambda x:None,resume=Path(outputs[2]))
            b.require(f.calls==6*count-9)
            items=b.read_bundle(Path(outputs[-1]),batch,n,'first')
            for item in items.values():
                for arm,values in item['arms'].items():
                    values['first.result']=dict(attempt=b.digest(values['first']),verdict={'A':'pass','B':'syntax','C':'runtime'}[arm],line=1)
            review=root/'review.json'
            b.save(review,dict(batch=batch,name=n,wave='review',items=items))
            with session('revision'):
                b.gpu(batch,n,'revision',plans,f,outputs.append,review)
            b.require(f.calls==10*count-9)
            b.read_bundle(Path(outputs[-1]),batch,n,'revision')
            print('SIMULATION PASSED',n)

if __name__=='__main__':
    for batch in range(1,6):
        exercise(batch)
