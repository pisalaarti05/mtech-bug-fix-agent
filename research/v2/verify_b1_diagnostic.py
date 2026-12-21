"""Verify private diagnostic evidence without rerunning generated code."""
from hashlib import sha256
from b1_diagnostic import b, inspect, DEST

def main():
    candidates=inspect()
    seen=set()
    for i,t in enumerate(b.s.tasks[:5]):
        path,=DEST.glob(f'{i+1}-*.json')
        data=b.load(path)
        b.require(path.stem==f'{i+1}-'+b.digest(data))
        controls=data['controls']
        b.require([r['verdict'] for r in controls]==['assertion','pass']*2)
        module,source,_=controls[1]['evidence']['loads'][0]
        def verify(report,disk):
            evidence=report['evidence']
            actual=b.cpu.worker.classify(evidence,module,source.removeprefix('/case/'),t['fail_to_pass'],disk)
            b.require(actual==report['verdict'] and evidence['python']=='3.13.18')
        for j,r in enumerate(controls):
            verify(r,controls[j%2]['evidence']['disk'])
        for key,item in data['scores'].items():
            c=candidates[key]
            score=item['score']
            b.require(key not in seen and c['index']==i and item['ids']==c['ids'])
            b.require(score['attempt']==b.digest(c) and score['raw_sha256']==sha256(c['raw'].encode()).hexdigest())
            report,=score['reports']
            verify(report,score['applied_sha256'])
            b.require(score['verdict']==report['verdict']=='assertion')
            seen.add(key)
            print(i+1,t['repo'],key[:10],score['verdict'],report['evidence']['exception'][0])
    b.require(len(seen)==3 and seen==set(candidates))
    print('Verified 20 controls and three distinct diagnostic failures')

if __name__=='__main__':
    main()
