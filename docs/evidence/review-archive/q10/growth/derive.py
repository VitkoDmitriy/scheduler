"""Derive estimates and check the original measurement log, no database needed."""
from pathlib import Path
import sys
data = Path(sys.argv[1] if len(sys.argv)>1 else "trial1.txt").read_text().splitlines()
assert data[-1]=='exit 0'
assert data[1].split()[1]==data[-3].split()[1]
restored=[x for x in data if x.startswith('CHECK|')]
assert len(restored)==2 and restored[0]==restored[1]
Mi=2**20
Gi=2**30
size={}
for line in data:
    if not line.startswith('SIZE|'): continue
    _,stage,rel,n,w,table,idx,total,_=line.split('|')
    num,t,i,b=map(int,(n,table,idx,total))
    assert t+i==b
    size.setdefault(stage,{})[rel]=b
    if stage=='clean100000':
        print(rel,'rows',num,'table/index/total B per row',*(round(v/num,4) for v in (t,i,b)))
for stage,v in size.items():
    print(stage,'allocated B',sum(v.values()),'MiB',round(sum(v.values())/Mi,4))
v=size['clean100000']
print('output growth for 100 pairs (B)',size['tails']['attempt']-v['attempt'])
print('churn after update / packed',sum(size['updated'].values())/sum(size['packed'].values()))
o,a,g=v['occ']/100000,v['attempt']/100000,v['gap']/99999
for label,due,occ,attempts,gaps,finished in [('fast',86400,86400,86400,0,86400),('slow',86400,28800,28800,28800,28800),('hourly',24,24,26,0,25)]:
    print(label,'due,accepted,attempts,ranges,completed',due,occ,attempts,gaps,finished)
    day=o*occ+a*attempts+g*gaps
    print('daily B,KiB,MiB',round(day,1),round(day/1024,3),round(day/Mi,5),'annual MiB,GiB',round(365*day/Mi,4),round(365*day/Gi,6))
    print('full output MiB written/day, retained day1, retained day365',*[round(16384*x/Mi,6) for x in [finished,min(100,finished),min(100,365*finished)]])
    print('10000 closed occurrences, hours',round(10000*24/occ,4))
for line in data:
    if line.startswith("DUMP "): print("dump MiB",int(line.split()[2])/Mi)
    if line.startswith("ROWS "): print(line)
    if line.startswith("QUERY "):query=line.split()[1];blocks=None
    if line.startswith("  Buffers:") and blocks==None:blocks=line.strip()
    if line.startswith("Execution Time"):print(query,blocks,line)
