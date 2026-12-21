"""CPU integration with native tokenizers. No model or candidate execution."""
from pathlib import Path
import tempfile
from unittest.mock import patch
import batch23 as b

def main():
    plans=b.prepare(1)
    for n,spec in b.cfg['models'].items():
        class Fake:
            tokenizer=b.pinned_tokenizer(spec)
            calls=0
            def generate_ids(self,ids,cap):
                self.calls+=1
                end=self.spec['eos_id']
                return 'def broken(',dict(b.generation_stats([1,end],[end],cap),packages=b.cfg['packages'],stop_ids=[end],output_ids=[1,end])
        f=Fake()
        f.spec=spec
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            def session(k):
                return patch.object(b,'Path',lambda x:root/k if x=='/content/study23' else Path(x))
            outputs=[]
            with session('first'):
                b.gpu(1,n,'first',plans,f,outputs.append)
            b.require(f.calls==15)
            with session('restore'):
                b.gpu(1,n,'first',plans,f,lambda x:None,resume=Path(outputs[2]))
            b.require(f.calls==21)
            items=b.read_bundle(Path(outputs[-1]),1,n,'first')
            for item in items.values():
                for arm,values in item['arms'].items():
                    values['first.result']=dict(attempt=b.digest(values['first']),verdict='pass' if arm=='A' else 'syntax',line=1)
            review=root/'review.json'
            b.save(review,dict(batch=1,name=n,wave='review',items=items))
            with session('revision'):
                b.gpu(1,n,'revision',plans,f,outputs.append,review)
            b.require(f.calls==41)
            b.read_bundle(Path(outputs[-1]),1,n,'revision')
            print('SIMULATION PASSED',n)

if __name__=='__main__':
    main()
