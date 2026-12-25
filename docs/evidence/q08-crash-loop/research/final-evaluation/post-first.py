from pathlib import Path
import sys,json,statistics as st
from clock import run
import collections
r=Path('fresh')
cases=['PA','PB','PC','PD','PE1','PF']
for tag in ('record','no-record'):
 res=[]
 for n in cases:
  if not (r/tag/n/'record.json').exists():continue
  res.append(run(r/tag/n/'record.json'))
 for row in res:print(*row,sep='\t')
print('independent C timings in ms, second long, commit and line offsets from 12 and 27 and nearest acceptance')
for tag in ('record','no-record'):
 p=r/tag/'PC';x=json.load(open(p/'record.json'));b=x['anchor_s']*1000
 if tag=='record':changes=list(map(json.loads,open(p/'change.jsonl')))
 for t in [12000,27000]:
  w=b+t
  for s in ['long1','long2']:
   st=next(int(y[2])for y in x['ledger'][s]if y[0]=='S' and w-2000<int(y[2])<w+2500)
   cm=max(y['commit_ms'] for y in changes if y['tbl']=='attempt' and y['op']=='INSERT' and y['new']['sched']==s and y['commit_ms']<st+1)if tag=='record' else None
   print(tag,t,s,'commit',round(cm-w,3)if cm else None,'S',st-w)
  print('short decisions',[(n,min([int(o['accepted'])-w for o in x['history'][n]['occurrences']if int(o['accepted'])>=w]or[None]))for n in x['history']if n.startswith('short')])
 print('short ends',[sum(l[0]=='E'and int(l[2])-b<40000 for l in x['ledger'][s])for s in sorted(x['history']) if s.startswith('short')])
print('live batches')
for p in sorted((r/'record').glob('*/evaluated.out')):
 rows=p.read_text().splitlines()
 print(p.parent.name,rows[-1],sorted({l.split(' | ')[1]for l in rows if l.startswith(('FAILED','UNCLEAR'))}))
