"""No poll sees the last D success before stopping. Compare against a control with one late response."""
from pathlib import Path
from copy import deepcopy
import json,sys
sys.path.insert(0,'source')
from judge import judge
out=Path('silence')
out.mkdir()
r=json.load(open('predictions/bases.json'))['D-normal']
a=r['anchor']*1000
h=r['history']['fast']
assert h['attempts'][-1]['due']==a+58000
assert h['occurrences'][-1]['due']==a+60000 and h['occurrences'][-1]['state']=='open'
h['occurrences'][-1]['accepted']=a+60500
h['attempts'][-1].update(begun=a+59740,ended=a+59950)
r['ledger']['fast'][-2][2]=str(a+59750)
r['ledger']['fast'][-1][2]=str(a+59950)
r['extra_kill_ts']=[60.05]
del r['brackets']['fast:58']
r['last_without']['fast:58']=59.94
for label,hi,want in [('lost',None,'INCONCLUSIVE'),('straddled',60.02,'INCONCLUSIVE'),('before',59.99,'PASS')]:
    t=deepcopy(r)
    if hi is not None:t['brackets']['fast:58']=[59.94,hi]
    (out/(label+'.json')).write_text(json.dumps(dict(expected=want,record=t,reason='Every steady date required. End at 59.95. Kill 60.05. Success present after restart. First poll with success '+str(hi)))+'\n')
for p in sorted(out.glob('*.json')):
    x=json.loads(p.read_text());v=judge(x['record'])
    print(p.stem,x['expected'],v['status'],v['healthy_failures'],v['inconclusive'])
    (out/(p.stem+'.out')).write_text(json.dumps(v)+'\n')
