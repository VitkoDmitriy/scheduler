from paper68 import calc
from itertools import product
def examples():
 for m in [1,2,3,4,5]:
  for k in [1,2,3]:
   more='abcde'[:m];bad='XYZ'[:k]
   if 1+m+k>8:continue
   for f in [5,6,10,30]:
    for length in [2400,3000,1900,1800,3595,3300,2405]:
     for p in [60,1,1800,3600,3615]:
      yield more+bad+'H',dict(faults=[f*1000]+[30000]*(k-1),others={c:(p*1000,length*1000+30)for c in more},D=3595000)
if __name__=='__main__':
 seen=set()
 for o,q in examples():
    if o in seen:continue
    a=calc('Z',o,**q,limit=90)
    if a.saves['H']:continue
    a=calc('Z',o,**q,limit=300)
    if a.saves['H']:continue
    seen.add(o)
    print(o,q,'others', {k:len(j.history)for k,j in a.jobs.items()},'last',a.states[-1],flush=True)
