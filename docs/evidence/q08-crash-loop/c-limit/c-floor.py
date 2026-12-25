"""Like c-floor2.py, but every restart in a run gets its own duration, and every save and clean-up varies.
Calculated, not measured. Answers how low the approved order can fall in C."""
import random,collections
P=3.0
def run(seed,lo,hi,until=40.0):
    r=random.Random(seed); names=['L1','L2']+[f's{i}' for i in range(1,7)]; D=lambda x:9.0 if x[0]=='L' else .5
    st={x:dict(c=-P,o=None,a=False,b=None,e=0.0,s=[],sv=None) for x in names}; R={}; C={}; t=r.uniform(.005,.03)
    ks=[5.0*(i+1)+r.uniform(.15,.35) for i in range(7)]
    while t<until+.1:
        if ks and t>=ks[0]:
            t0=ks.pop(0); t=t0+r.uniform(lo,hi) 
            for x in names:         # a result that was not saved before the kill is lost, the attempt was interrupted
                q=st[x]
                if q['sv'] is not None:
                    if q['sv']<=t0: q['s'].append(q['sv']); q.update(o=None,a=False)
                    q['sv']=None
            R.clear(); C.clear(); continue
        for x,e in list(R.items()):
            if t>=e: q=st[x]; q['sv']=t+r.uniform(.003,.06); q['e']=t; del R[x]; C[x]=t+r.choice((0,r.uniform(.01,.06),r.uniform(.05,.25)))
        for x in names:            # a schedule is free only when its result is saved (Q03-R2)
            q=st[x]
            if q['sv'] is not None and t>=q['sv']: q['s'].append(q['sv']); q.update(o=None,a=False,sv=None)
        for x,e in list(C.items()):
            if t>=e: del C[x]
        since=lambda q:q['b'] if q['a'] else max(q['o'] if q['o'] is not None else q['c']+P,q['e'])
        idle=[x for x in names if x not in R and x not in C and st[x]['sv'] is None]; free=2-len(R)-len(C)
        if free>0:
            for x in sorted([x for x in idle if st[x]['o'] is not None and t>=since(st[x])],key=lambda x:since(st[x]))[:free]:
                b=t+r.uniform(.003,.02); st[x].update(a=True,b=b); R[x]=b+D(x)+r.uniform(.001,.02)
        for x in names:
            q=st[x]
            if x not in R and q['o'] is None and t>=q['c']+P: q['o']=q['c']=P*((t+.004)//P)
        t+=r.uniform(.050,.056)
    return [sum(e<=until for e in st[x]['s']) for x in st if x[0]=='s']
if __name__=='__main__':
    import sys
    a,b,N=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3])
    c=collections.Counter(min(run(k,a,b)) for k in range(N))
    print(f'{a:4.2f}-{b:4.2f} s, {N} runs, by lowest count:   ',' '.join(f'{n}: {c[n]}' for n in sorted(c)),flush=True)
