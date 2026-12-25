from pathlib import Path
from collections import Counter
import json, subprocess as sp, sys, re, statistics
prefix=Path('prefix').read_text().strip()
def verify(case,idx=0):
 out=sp.check_output([sys.executable,'-B','copy/order.py',str(case),'copy/log.events',prefix+'-'+str(idx)],text=True,timeout=5)
 print(out.rstrip())
 return int(re.search(r'violations (\d+)',out)[1])
cases=sorted(Path('copy/run-log').iterdir()); assert len(cases)==4
for idx,case in enumerate(cases):
 d=json.load(open(case/'record.json'));r=d['record'];z=r['anchor']*1000
 changes=list(map(json.loads,open(case/'change.jsonl')))
 commits={c['tx']:c['saved'] for c in changes}
 assert all(c['saved'] and c['saved']==commits[c['tx']] for c in changes)
 starts=Counter(); physical=0; raw=0
 for n,lines in r['ledger'].items():
  actual=[l.split() for l in (case/n).read_text().splitlines() if l]
  assert actual[:len(lines)]==lines
  physical+=sum(x[0]=='S' for x in lines);raw+=sum(x[0]=='S' for x in actual)
  for l in lines:
   if l[0]=='S':starts[n,int(l[1])]+=1
 matching=0; early=0; misses=0; prior={}
 for c in changes:
  row=c['row'];n=row.get('sched')
  if c['tbl']=='occ':
   if c['op']=='INSERT':
    if n in prior: early+=1
    prior[n]=row['due']
   elif row['state']!='open' and prior.get(n)==row['due']:del prior[n]
  if c['tbl']=='attempt' and c['op']=='INSERT':
   if starts[n,row['due']]>0: matching+=1;starts[n,row['due']]-=1
   else: misses+=1
 print('raw S',raw,'recorded S',physical,'same-due inserts matched by counts',matching,'unused',misses,'early admissions',early,'legacy',d['verdict']['status'])
 verify(case,idx)
 if idx==0:
    baseline=case
    print('first S',r['ledger']['long1'][0], 'anchor',z)
