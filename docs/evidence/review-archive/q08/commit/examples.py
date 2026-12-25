from verify import *
from copy import deepcopy
def example(name,record,trace):
 case=Path(name);case.mkdir()
 json.dump(record,open(case/'record.json','w'))
 with open(case/'change.jsonl','w') as f:
    for row in trace:print(json.dumps(row),file=f)
 return verify(case)
original=json.load(open(baseline/'record.json')); trace=list(map(json.loads,open(baseline/'change.jsonl')))
r=original['record'];z=r['anchor']*1000
doc=deepcopy(original)
ls=doc['record']['ledger']['long1'];assert ls[0][0]==ls[1][0]=='S'
dup=list(ls[0]);dup[2]=str(int(dup[2])+10);ls.insert(1,dup)
example('duplicate',doc,trace)
options=[]
for i,c in enumerate(trace):
 a=c['row']
 if c['tbl']!='occ' or c['op']!='INSERT':continue
 n=a['sched'];dt=a['due']+3000+100
 if not n.startswith('short') or dt-c['saved']>950:continue
 following=[o['at'] for o in trace[i+1:] if o['tx']!=c['tx'] and (o['row'].get('sched') or o['row'].get('id'))==n]
 if not following or min(following)<=dt+5:continue
 if any(c['at']<x['t']*1000+z<dt+100 for x in r['kills']):continue
 options.append((dt-c['saved'],i,n,dt))
print('eligible delayed insert fixtures',len(options))
if options:
 _,i,n,dt=min(options)
 a=trace[i]['row']
 print('due',a['due']-z,'accepted',a['accepted']-z,'insert',dt-z)
 lag=deepcopy(trace);lag[i].update(at=dt,saved=dt+.15)
 for c in lag:
    if c['tx']==lag[i]['tx']:c['saved']=dt+.15
 lag.sort(key=lambda c:c['at'])
 for k,c in enumerate(lag,1):c['seq']=k
 doc=deepcopy(original);rr=doc['record']
 rr['hold_samples']=[s for s in rr['hold_samples'] if not (s[1]==n and a['accepted']<=z+s[0]*1000<dt+1)]
 example('delayed',doc,lag)
st=int(r['ledger']['long1'][0][2])
first=next(c for c in trace if c['tbl']=='attempt' and c['op']=='INSERT' and c['row']['sched']=='long1')
print('real first decision, trigger, PG timestamp, S', first['row']['begun']-z,first['at']-z,first['saved']-z,st-z)
for label,dt in [('same-ms',0),('same-ms-plus-half',.5),('late-by-three',3)]:
 shifted=deepcopy(trace)
 for c in shifted:
    if c['tx']==first['tx']:c['saved']=st+dt
 example(label,original,shifted)
# Identical records in two possible worlds. No ACK field available for this attempt.
print('ACK hypothetical order in ms, relative to the PG timestamp. S gap',st-first['saved'])
for lag in (0.1,100):
 print('assumed time to ack',lag,'verdict violations',verify(baseline))
