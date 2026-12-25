"""Lowest and highest count in C under the approved order, by restart time (kill to first start).
Calculated, not measured. Same event model as c-slack2.py; delays vary a little within each run."""
import random,collections
P=3.0
def run(seed,restart,until=40.0):
    r=random.Random(seed); names=['L1','L2']+[f's{i}' for i in range(1,7)]; D=lambda x:9.0 if x[0]=='L' else .5
    st={x:dict(c=-P,o=None,a=False,b=None,e=0.0,s=[]) for x in names}; R={}; t=r.uniform(.005,.03)
    ks=[5.0*(i+1)+r.uniform(.19,.30) for i in range(7)]
    while t<until+.1:
        if ks and t>=ks[0]: t=ks.pop(0)+restart+r.uniform(-.015,.015); R.clear(); continue
        for x,e in list(R.items()):
            if t>=e: q=st[x]; q['s'].append(t+.005); q.update(o=None,a=False,e=e); del R[x]
        since=lambda q:q['b'] if q['a'] else max(q['o'] if q['o'] is not None else q['c']+P,q['e'])
        idle=[x for x in names if x not in R]
        if len(R)<2:
            for x in sorted([x for x in idle if st[x]['o'] is not None and t>=since(st[x])],key=lambda x:since(st[x]))[:2-len(R)]:
                b=t+r.uniform(.003,.012); st[x].update(a=True,b=b); R[x]=b+D(x)+r.uniform(.001,.006)
        for x in idle:
            q=st[x]
            if x not in R and q['o'] is None and t>=q['c']+P: q['o']=q['c']=P*((t+.004)//P)
        t+=r.uniform(.050,.053)
    return [sum(e<=until for e in st[x]['s']) for x in st if x[0]=='s']
if __name__=='__main__':
    print('restart (s)   share of calculated runs by lowest count of the six short schedules')
    bins=[(.15,.25),(.25,.5),(.5,.75),(.75,1),(1,1.5),(1.5,2),(2,2.5),(2.5,3),(3,3.5),(3.5,4)]
    for i,(a,b) in enumerate(bins):
        N=300; c=collections.Counter(min(run(1000*i+k,a+(b-a)*k/N)) for k in range(N))
        print(f'{a:4.2f}-{b:4.2f}    ',' '.join(f'{n}: {100*c[n]/N:5.1f}%' for n in sorted(c)),flush=True)
