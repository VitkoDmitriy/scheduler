from paper68 import calc
from random import Random
from itertools import product
import sys
def grid():
 for k in [1,2,3]:
  o='XYZ'[:k]
  for f0 in [5,30,600,1800,2999,3500]:
   for f1 in sorted(set([f0,5,600,1900,3500] if k>1 else [f0])):
    for off in ([0,1205,1807.5] if k>1 else [0]):
     for rec in sorted(set(['',o,'X'])):
      for p in ([60,3660,4100] if rec else [60]):
       yield o+'H',dict(faults=[f0*1000]+[f1*1000]*(k-1),offset={s:int(i*off*1000) for i,s in enumerate(o)},rec=rec,period=p*1000,D=3599000)
def rand(n):
 r=Random(680468)
 fs=[1,5,6,30,60,100,300,600,1200,1800,3000,3500,3590]
 ps=[60,180,600,3600,3650,3660,3700,4000,4100,5000,7200,10800]
 for i in range(n):
  k=r.choice([1,2,2,3,3,3]); o='XYZ'[:k]; add=r.choice(['','','','a','ab','abc'])
  due=o+'H'+add
  yield ''.join(r.sample(due,len(due))),dict(faults=[r.choice(fs)*1000 for _ in o],offset={s:r.choice([0,0,r.randrange(1,6000)*1000])for s in due},rec=r.choice(['',o,'X',o[1:]]),period={s:r.choice(ps)*1000 for s in o},D=r.choice([1800,2600,3300,3595,3599,3599])*1000,others={s:(r.choice(ps)*1000,r.choice([100,600,1800,3300,3595])*1000+30)for s in add})
def report(stream,variant='g',limit=170):
 worst=(0,);late=(0,);many=timed=fails=over=0
 for order,q in stream:
  many+=1
  a=calc('Z',order,**q,limit=limit,variant=variant)
  h=a.jobs['H']
  if not h.history:
   fails+=1
   if fails<=12: print('no save',many,order,q,'last',a.deaths[-1],a.states[-1],flush=True)
  else:
   t=min(h.history.values())-h.off
   if t>86400000:timed+=1
   if t>worst[0]:worst=(t,many,order,q)
  if a.fail:
   over+=1
   w=max((v-u,v,u,when,name,n,x)for v,u,when,name,n,x in a.waits)
   if w[0]>late[0]:late=(w[0],many,order,q,w)
 print('end',variant,many,'unfinished',fails,'day exceeded',timed,'max saved delay',worst,'delays over ceiling',over,'max excess',late,flush=True)
if __name__=='__main__':
 for v in (sys.argv[2:] or ['g']):
  report(grid(),v)
  report(rand(int(sys.argv[1])),v)
