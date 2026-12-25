from cycle import check
from paper68 import calc
from detail import get
from pathlib import Path
from itertools import permutations
ls={'a':2300,'b':2500,'c':2400}
a=calc('Z','abcXH',D=3595000,others={k:(1800000,v*1000+30)for k,v in ls.items()},faults=[5000],limit=84)
assert all(a.trace[i][3]['X'][0]==a.trace[i][3]['H'][0]==5000 for i in range(84))
for i in range(24,84):
 t,f,c,d=a.trace[i]
 assert 'X' in c and 'H' in c
 assert a.deaths[i]-a.deaths[i-1]==3619800
 assert not any(j[-2] for j in a.states[i])
 ahead=[(k,d[k][0]) for k in ls if a.states[i-1]['abc'.index(k)][6] and (d[k][0]or 0)>9500]
 assert ahead,(i,t,d)
 if i<44: print('crash',i+1,'suspect running before forced launch, ms at crash',ahead)
print('exactly 3 rounds checked after 24, prior dues excluded from timing, X/H equal in all 84 charges')
print('smaller victim and warmup speed',check(ls=ls,h=300,ofs={'X':0,'H':0},p=60))
o,q=get(2299);a=calc('Z',o,**q,limit=125)
w=max((v-u,v,u,when,name,n,x)for v,u,when,name,n,x in a.waits)
print('cold ceiling',o,q,w)
for i,(t,f,c,d) in enumerate(a.trace):
 if t>=w[3]:break
 print('death',t,'cohort',f,'proven',[o[j]for j,row in enumerate(a.states[i])if row[0]>=2 and row[-2]>=2],'X runtime,charges,waits',d['X'])
print('drop alignment loses')
print(check(o='abcdXYH',ls=dict(a=1764,b=1937,c=3089,d=1745),p=1200,f=6,v='gs',full=True))
