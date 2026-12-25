"""Recompute disjoint seed blocks using the unmodified calculation."""
import runpy,collections,time,sys,signal
signal.alarm(240)
run=runpy.run_path('c-floor.py')['run']
def report(hi,n,c):
    print(hi,n,dict(sorted(c.items())),{k:round(v*100/n,4) for k,v in sorted(c.items())},round(time.monotonic()-start,2),flush=True)
start=time.monotonic()
for hi in (2.,.25,.5,1.):
    c=collections.Counter()
    for i in range(35000 if hi==2. else 20000):
        c[min(run(i,.15,hi))]+=1
        if i+1 in (15000,20000,35000): report(hi,i+1,c)
