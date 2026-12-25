from fmt import *
import statistics as st,collections,math
def descr(data):
 l=sorted(data)
 return [len(l)]+[round(l[round(p*(len(l)-1))],4) for p in (0,.5,.95,.99,1)]
for mode in ('normal','loaded'):
 lines=list(map(json.loads,open('measured/'+mode+'/run.out')))
 first,log,*rows2=lines
 samples=lines[-1]['samples'];rows=lines[1:-1]
 print(mode,'rows',len(rows),'samples',len(samples),lines[-1]['cpu'].replace('\n',' '))
 print('ms n/min/median/p95/p99/max')
 print('offset swing midpoint',descr([(x['lo']+x['hi'])/2-first['begin']['lo'] for x in samples]), 'largest proven shift',max(0,max(x['lo']for x in samples)-min(x['hi']for x in samples)))
 print('sample gaps',descr([x['l']-y['l'] for x,y in zip(samples[1:],samples)]))
 print('duration shortfall',descr([x['E']-x['S']-x['ran'] for x in rows]))
 print('wall-mono, parent endpoints',descr([x['at']-x['start']['w']-x['ran'] for x in rows]))
 print('late stopwatch vs S',descr([x['start']['w']-x['S'] for x in rows]))
 print('callback after E',descr([x['at']-x['E'] for x in rows]))
 print('E-S beyond sleep',descr([x['E']-x['S']-x['sec']*1000 for x in rows]))
 for sec in (.2,2,9):print('sec',sec,'shortfall',descr([x['E']-x['S']-x['ran']for x in rows if x['sec']==sec]))
 print('worst',max(rows,key=lambda x:x['E']-x['S']-x['ran']))
 print('large deviations', [(x['i'],x['S'],x['E']-x['S']-x['ran'],x['start']['w']-x['S'],x['at']-x['E'])for x in rows if x['E']-x['S']-x['ran']>2][:15])
rows=[]
for p in sorted(pathlib.Path('copies/live').glob('P*/record.json')):
 r=json.load(open(p))
 for s,lines in r['ledger'].items():
  for k in range(1,len(lines)):
   if lines[k][0]!='E':continue
   d=int(lines[k][1]);S=int(lines[k-1][2]);E=int(lines[k][2])
   for att in r['history'][s]['attempts']:
    if att['state']=='success' and att['due']==d:
     rows.append((E-S-att['ran'],p.parent.name,s,S,E,att['ran'],att['ended']-E,S-att['begun']))
print('old positives',descr([x[0]for x in rows])); print(*sorted(rows,reverse=True)[:12],sep='\n')
