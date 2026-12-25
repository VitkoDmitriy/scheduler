"""Independent replay. Supply public recordings unchanged. Do not use verdicts for predictions."""
from pathlib import Path
import sys,subprocess,time,json,collections,traceback
sys.path.insert(0,'source')
from judge import judge
from generate import apply,normalize
def run(title,seq):
    stat=collections.Counter();t=time.monotonic()
    with Path(title+'.jsonl').open('x') as f:
        for id,r,want,scope,trigger in seq:
            try:v=judge(r)
            except Exception:v=dict(status='ERROR',error=traceback.format_exc())
            ok=v['status']==want and (trigger is None or v.get('b_triggers',{}).get('triggers')==trigger)
            stat[(scope,want,v['status'],ok)]+=1
            print(json.dumps(dict(id=id,expected=want,scope=scope,match=ok,result=v)),file=f)
    print(title,len(list(filter(None,open(title+'.jsonl')))),dict(stat),round(time.monotonic()-t,3),flush=True)
bases=json.loads(Path('predictions/bases.json').read_text())
run('baseline',((b,r,'PASS','baseline',None) for b,r in sorted(bases.items())))
# Reread frozen inputs even if an evaluator were to change an object.
bases=json.loads(Path('predictions/bases.json').read_text())
run('mutations',((c['id'],apply(bases[c['base']],c),c['expected'],c['scope'],None) for c in map(json.loads,open('predictions/cases.jsonl'))))
def originals():
    from generate import adapt
    for sub in ['original40','original7']:
        for p in sorted(Path(sub).glob('*.json')):
            doc=json.loads(p.read_text())
            r=doc['record']
            trig=None
            if sub=='original40':
                r=normalize(r,p.stem=='B-settled')
                if r['kind']=='B':trig=adapt(doc['expected_triggers'])
            yield p.stem,r,doc['expected'],sub,trig
run('originals',originals())
for label,cmd in [('permanent',['check_review_histories.py','judge']),('unit',['test_judge.py'])]:
    with open(label+'.txt','x') as f:
        p=subprocess.run([sys.executable,'-B']+cmd,cwd='source',stdout=f,stderr=subprocess.STDOUT,timeout=8)
    print(label,p.returncode,Path(label+'.txt').read_text().splitlines()[-1])
