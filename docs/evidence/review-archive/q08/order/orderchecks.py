from pathlib import Path
import json,sys,statistics,copy,subprocess
source=Path(sys.argv[1]);script=Path(sys.argv[2])
def check(d):
 p=subprocess.run([sys.executable,'-B',str(script),str(d)],capture_output=True,text=True,timeout=5,check=True)
 print(p.stdout,end='')
for p in sorted(source.glob('*/record.json')):
 check(p.parent)
 r=json.load(open(p))['record'];z=r['anchor']*1000
 log=list(map(json.loads,open(p.parent/'change.jsonl')))
 at={(e['row']['sched'],e['row']['due']):e['at'] for e in log if e['tbl']=='attempt' and e['row']['state']=='success'}
 closed={(e['row']['sched'],e['row']['due']):e['at'] for e in log if e['tbl']=='occ' and e['row']['state']=='success'}
 lengths=[closed[k]-at[k] for k in at]
 print('successes',len(at),'attempt trigger to occurrence trigger ms median/max', statistics.median(lengths),max(lengths),'not commit')
 if not p.parent.name.startswith('0-'): continue
 def run(label,doc,trace):
    d=Path(label);d.mkdir()
    json.dump(doc,open(d/'record.json','w'))
    with open(d/'change.jsonl','w')as f:
        for e in trace:print(json.dumps(e),file=f)
    check(d)
 doc=json.load(open(p))
 dup=copy.deepcopy(doc);ll=dup['record']['ledger']['long1']
 assert ll[0][0]=='S' and ll[1][0]=='S'
 dupstart=list(ll[0]);dupstart[2]=str(int(dupstart[2])+10);ll.insert(1,dupstart)
 run('duplicate-launch',dup,log)
 # A statement stalls after the locked decision and before inserting the occurrence.
 delayed=copy.deepcopy(log)
 e=next(e for e in delayed if e['seq']==430)
 assert e['tbl']=='occ' and e['row']['accepted']==z+47850 and e['row']['due']==z+45000
 print('wait samples possibly affected:', [x for x in r['hold_samples'] if x[1]=='short6' and 47.85<=x[0]<48.1])
 e['at']=z+48100
 delayed.sort(key=lambda e:e['at'])
 for j,e in enumerate(delayed):e['seq']=j+1
 delayed_doc=copy.deepcopy(doc); rr=delayed_doc['record']
 rr['hold_samples']=[w for w in rr['hold_samples'] if not(w[1]=='short6' and 47.85<=w[0]<48.1)]
 run('delayed-statement',delayed_doc,delayed)
