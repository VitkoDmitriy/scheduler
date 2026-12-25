from pathlib import Path
import json,collections as c,math,statistics as st
h=Path.cwd()
q=h.parent/'architect-review-q08-verify45'
b=h.parents[2]
T=json.load(open(q/'sample.json'))
g=h/'moments.txt'
target=[tuple(map(int,l.split()))for l in g.read_text().splitlines() if l.lstrip('-')[:1].isdigit() and len(l.split())==3]
P=c.Counter((x,y) for x,y,z in target)
before=c.Counter(tuple(t['pair']) for t in T)
print("count",len(target),"missing",before-P,"new",P-before)
print("38:",c.Counter(z for x,y,z in target),"upper",100*(1-.05**(1/38)))
print('pairs >=2 if independent runs',1-(1-112/12000)**38-38*(112/12000)*(1-112/12000)**37)
print('first model zero singles', (1-8481/200000)**38)
def obs(d):
 if not d.exists():return
 L={k.name:[l.split()for l in k.read_text().splitlines()]for k in d.iterdir()if k.name.startswith(('short','long'))}
 if len(L)!=8:return
 A=min(int(row[1])for r in L.values()for row in r)
 pair=[max(int(v[2])-A for n,ll in L.items() if n.startswith('long')for v in ll if v[0]=='S'and t-2000<int(v[2])-A<t+2500)-t for t in (12000,27000)]
 counts=[sum(k[0]=='E'and int(k[2])-A<40000 for k in L[n]) for n in sorted(L) if n.startswith('short')]
 rr=json.load(open(d/'record.json'));rec=rr.get('record',rr)
 print(str(d.relative_to(b)),pair,counts,'maxE',max(int(k[2])-A for n in L if n.startswith('short')for k in L[n]if k[0]=='E' and int(k[2])-A<40000),'kills',len(rec['kills']),'outages',[(round((o[1]-o[0])*1000))for o in rec.get('outages',[])])
for d in (b/'q8log2/run-log',h.parent/'architect-review-q08-verify47/copy/run-log',b/'architect-audit/q08-harness/runs/C-rec',b/'architect-audit/q08-harness/runs/C-norec',h/'runs/C-rec'):
 if (d/'0-unprotected-C/record.json').exists():obs(d/'0-unprotected-C')
for t in T:
 counts=[sum(k['e']is not None and k['e']<=40000 for k in L)for n,L in t['obs'].items()if n[0]=='s']
 assert int(''.join(map(str,sorted(counts,reverse=True)))) in [z for x,y,z in target if [x,y]==t['pair']]
 if min(counts)<7:
  print('pair loss',t['id'],t['pair'],counts)
  for i in (12000,27000):
   print('critical',i,sorted((k['b']-i,n,k['s']-i,k['e']-i if k['e']else None,k['x']-i if k['x'] else None,k['n']-i if k['n']else None) for n,L in t['obs'].items()for k in L if i-2000<k['s']<i+2200))
