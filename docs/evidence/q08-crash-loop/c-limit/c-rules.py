"""How often would each rule for scenario C reject a correct service without protection? Calculated, not measured.
The model is run() of c-floor.py, unchanged. Usage: python3 -B c-rules.py FROM TO RUNS [FIRST_SEED [VARIANT]]
Rule 1: each short schedule has at least 6 results. Rule 2: rule 1, and at least four of the six have at least 7.
VARIANT changes run() by text replacement, to test assumptions of the model:
  paired  commands handled in the same pass share their random delays (in c-floor.py each draws its own)
  events  the service looks again after 4-6 ms, not 50-56 ms, so it reacts to an end almost at once
  both    both changes
  pairs   as paired, and commands that end in the same pass also share their clean-up"""
import sys,os,collections,math
from multiprocessing import Pool
SRC=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'c-floor.py')).read()
def swap(s,a,b):
    assert s.count(a)==1,(a,s.count(a)); return s.replace(a,b)
def model(variant):
    s=SRC
    if variant in ('paired','both','pairs'):
        s=swap(s,"r=random.Random(seed);","r=random.Random(seed); m={}; J=lambda t,a,b:m.setdefault((t,a,b),r.uniform(a,b));")
        for a,b in (('.003,.06','.003,.06'),('.003,.02','.003,.02'),('.001,.02','.001,.02')): s=swap(s,f'r.uniform({a})',f'J(t,{b})')
    if variant=='pairs': s=swap(s,'C[x]=t+r.choice((0,r.uniform(.01,.06),r.uniform(.05,.25)))',"C[x]=t+m.setdefault((t,'clean'),r.choice((0,r.uniform(.01,.06),r.uniform(.05,.25))))")
    if variant in ('events','both'): s=swap(s,'r.uniform(.050,.056)','r.uniform(.004,.006)')
    g={'__name__':'model'}; exec(compile(s,'c-floor.py','exec'),g); return g['run']
def start(v):
    global RUN; RUN=model(v)
def one(a): return tuple(sorted(RUN(*a),reverse=True))
def upper(k,n):     # exact one-sided 95 % upper bound (Clopper-Pearson), by bisection
    lo,hi=k/n,1.0
    cdf=lambda p:sum(math.exp(math.lgamma(n+1)-math.lgamma(i+1)-math.lgamma(n-i+1)+i*math.log(p)+(n-i)*math.log1p(-p)) for i in range(k+1))
    for _ in range(60):
        m=(lo+hi)/2
        if m<=0 or m>=1: break
        if cdf(m)>.05: lo=m
        else: hi=m
    return hi
if __name__=='__main__':
    a,b,N=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]); s=int(sys.argv[4]) if len(sys.argv)>4 else 0; v=sys.argv[5] if len(sys.argv)>5 else 'as is'
    with Pool(3,start,(v,)) as p: c=collections.Counter(p.imap_unordered(one,((k,a,b) for k in range(s,s+N)),chunksize=50))
    print(f'restart {a:4.2f}-{b:4.2f} s, {N} runs, seeds {s}-{s+N-1}, model {v}')
    for w,n in sorted(c.items(),key=lambda x:-x[1])[:8]: print(f'   {n:6d}  {w}')
    for name,bad in (('at least 6 each',lambda v:min(v)<6),('combined rule  ',lambda v:min(v)<6 or sum(x>=7 for x in v)<4)):
        k=sum(n for v,n in c.items() if bad(v)); p=k/N; u=upper(k,N)
        f=lambda q,m:100*(1-(1-q)**m)
        print(f'   {name}: rejected {k:5d} = {100*p:.3f} % per run (95 % upper bound {100*u:.3f} %), 5 runs {f(p,5):.2f} %, 10 runs {f(p,10):.2f} % (bound {f(u,10):.2f} %)',flush=True)
