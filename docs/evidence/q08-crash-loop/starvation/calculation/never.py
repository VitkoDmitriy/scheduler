# architect, calculation only: do the starved healthy commands under R3d never complete, or only not within the 5 days that were calculated?
# Same 300 patterns as before (seeds 1 and 2, 150 each). Every pattern with a gap of more than 24 h is continued to 60 days.
import sys,random,bisect,json,collections,time
W='./'
sys.argv=['x','../../research/mechanism/architect-audit','rnd','R3d']
text=open('policies.py').read(); text=text[:text.index("name=sys.argv[3]")]
old="exec(src,C.__dict__)"; assert text.count(old)==1
fast='''    U_D=[];U_U=[];U_C=[0.0]
    def uptime(a, b):
        if b <= a: return 0.0
        for d,u in outages[len(U_D):]: U_D.append(d);U_U.append(u);U_C.append(U_C[-1]+u-d)
        i=bisect.bisect_left(U_D,a-1e-9); j=bisect.bisect_right(U_U,b+1e-9)
        return max(0.0,(b-a)-max(0.0,U_C[j]-U_C[i]))
'''
patch='''_o="""    def uptime(a, b):
        if b <= a: return 0.0
        ov = sum(max(0.0, min(b, u) - max(a, d)) for d, u in outages)
        return max(0.0, (b - a) - ov)
"""
assert src.count(_o)==1; src=src.replace(_o,FAST)
_o="        return t_up\\n"; assert src.count(_o)==1
src=src.replace(_o,"        LOG.append((now, tuple(sorted((sc['cfg']['id'], round(now-sc['run_start'],3)) for sc in cohort)), tuple((sc['cfg']['id'], min(sc['strikes'],99) if sc['strikes']<99 else 99, sc['probation'], round(sc['last_int_dur'],2), round(max(0,sc['held_until']-now),3), round(max(0,sc['deadline']-now),3) if sc['deadline']<1e17 else None, sc['open_due'], round(sc['wait_since']-now,3) if id(sc) in cohort_ids else None) for sc in st.values())))\\n"+_o)
'''
patch+='''_o="make_wait(sc['strikes'],"; assert src.count(_o)>=2; src=src.replace(_o,"make_wait(min(sc['strikes'],60),")   # far beyond the longest wait
'''
text=text.replace(old,patch+"C.__dict__['LOG']=LOG; C.__dict__['bisect']=bisect\n"+old)
LOG=[]; ns=dict(sys=sys,FAST=fast,LOG=LOG,bisect=bisect,random=random); exec(text,ns)
run,V=ns['run'],ns['V']; DAY=86400.; T=3600.
def pattern(seed):   # exactly as in r3e-final.py
    rng=random.Random(seed); k=rng.choice([1,2,3]); kind=rng.choice(['perm','rec','mix']); cs=[]
    for i in range(k):
        f=rng.choice([1.,5.,6.,30.,60.,100.,300.,600.,1800.,3000.]); fo=kind=='rec' or (kind=='mix' and rng.random()<.5)
        cs.append(dict(id=f'c{i}',uid=rng.choice([30000,30300])+i,p=rng.choice([60.,600.,1800.,3000.,3600.,3660.,3700.,4100.,5000.,7200.]),dur=f+2,role='c',fault=f,first_only=fo,offset=rng.choice([0.,rng.uniform(0,2*T)])))
    hs=[dict(id=f'h{i}',uid=30100+i,p=rng.choice([600.,3600.,4000.,7200.]),dur=rng.choice([600.,1800.,2600.,3300.,3595.,3595.]),role='h',offset=rng.choice([0.,rng.uniform(0,T)])) for i in range(rng.choice([1,2,3]))]
    m=[dict(id='m',uid=30050,p=60.,dur=50.,role='h')] if rng.random()<.6 else []
    fk=sorted(rng.uniform(0,2*T) for _ in range(rng.choice([0,0,6,10])))
    return k,kind,cs,hs,m,fk,rng.choice([None,(0.2,1.2)])
def simulate(s,H,fk=(),r=None,seed=0,v='R3d'):
    LOG.clear(); a=dict(fixed_kills=fk,end_limit=H,stop_when_settled=False)
    if r: rr=random.Random(seed+1); a['restart_fn']=lambda: rr.uniform(*r)
    return run(s,8,H,T,**a,**V[v])
def gaps(st,h,H):
    v=[h.get('offset',0.)]+sorted(st[h['id']]['saved'].values())+[H]; return max((b-a,a,b) for a,b in zip(v,v[1:]))
def proof(open_ids):
    """The complete state after a crash comes back, apart from strikes beyond the longest wait. Nobody completed in between, so due times don't matter."""
    L=LOG[-1200:]
    def key(e): return (e[1],tuple((i,min(s,20),p,l,h,d,o,w) for i,s,p,l,h,d,o,w in e[2]))
    last=key(L[-1])
    for n in range(1,len(L)//3):
        if key(L[-1-n])==last and all(key(L[-1-j])==key(L[-1-j-n]) for j in range(n)): return n,L[-1][0]-L[-1-n][0]
def main():
    t0=time.time(); over=0; res=[]
    for s0 in (1,2):
        for i in range(150):
            seed=s0+i*100; k,kind,cs,hs,m,fk,r=pattern(seed); st,*_=simulate(cs+hs+m,5*DAY,fk,r,seed)
            victims=[h['id'] for h in hs if gaps(st,h,5*DAY)[0]>DAY]
            if not victims: continue
            over+=1; st,crs,_,_=simulate(cs+hs+m,60*DAY,fk,r,seed); pr=proof(victims)
            for h in hs:
                if h['id'] not in victims: continue
                g,a,b=gaps(st,h,60*DAY)
                res.append(dict(seed=seed,k=k,kind=kind,restart='fixed' if not r else 'random',job=h['dur'],faults=[c['fault'] for c in cs],gap_days=round(g/DAY,2),until_end=b>=60*DAY,results=len(st[h['id']]['saved']),cycle=pr,crashes=len(crs)))
    print('patterns with a gap over 24 h in 5 days:',over,'calculated in',round(time.time()-t0),'s')
    bypat=collections.defaultdict(list); [bypat[x['seed']].append(x) for x in res]
    cnt=collections.Counter()
    for s,xs in bypat.items():
        cnt['still without a result at day 60' if any(x['until_end'] and x['gap_days']>1 for x in xs) else 'completed later']+=1
        if any(x['until_end'] and x['gap_days']>1 for x in xs):
            cnt['  of these: exact repetition proven' if xs[0]['cycle'] else '  of these: no proof, '+xs[0]['restart']+' restarts']+=1
            cnt[f"  of these: {xs[0]['k']} culprits"]+=1
    for a,b in sorted(cnt.items()): print(a,b)
    print('duration of the starved commands:',sorted(collections.Counter(x['job'] for x in res if x['until_end'] and x['gap_days']>1).items()))
    json.dump(res,open('never.json','w'),indent=0)
    late=[x for x in res if not(x['until_end'] and x['gap_days']>1)]; print('completed later:',[(x['seed'],x['job'],x['gap_days'],x['results']) for x in late][:20])
def wit():
    P=60.
    def show(lbl,s,victim,H=60*DAY,**k):
        st,crs,_,_=simulate(s,H,**k); h=[x for x in s if x['id']==victim][0]; g,a,b=gaps(st,h,H); longest=max((r for e in LOG for i,r in e[1] if i==victim),default=0)
        print(f"{lbl:52s} results {len(st[victim]['saved']):4d}, longest gap {g/3600:8.1f} h, longest interrupted attempt {longest:7.1f} s, cycle {proof([victim])}",flush=True)
    src=lambda cs:[dict(id=f'c{i}',uid=30000+i,p=p,dur=f+2,role='c',fault=f,offset=o) for i,(f,o,p) in enumerate(cs)]
    H=lambda d:dict(id='h',uid=30101,p=4000.,dur=d,role='h',offset=0.)
    for d in (2700.,3000.,3010.,3030.,3300.,3595.): show(f'R3d, 2 culprits (600 s, 5 s), command {d:.0f} s',src([(600,0,P),(5,1807.5,P)])+[H(d)],'h')
    for d in (3300.,3595.): 
        for sd in (1,2,3): show(f'  the same, command {d:.0f} s, restarts 0.2 to 1.2 s, #{sd}',src([(600,0,P),(5,1807.5,P)])+[H(d)],'h',r=(.2,1.2),seed=sd)
    for d in (3000.,3300.,3595.): show(f'R3d, 1 culprit (5 s), command {d:.0f} s',src([(5,0,P)])+[H(d)],'h')
    for d in (3300.,3595.): show(f'R3d, 1 culprit (600 s), command {d:.0f} s',src([(600,0,P)])+[H(d)],'h')
    x=[dict(id=i,uid=30000+n,p=p,dur=d,role='h',offset=0.) for n,(i,p,d) in enumerate((('a',1800.,2300.),('b',1800.,2500.),('c',1800.,2400.)))]+[dict(id='X',uid=30010,p=180.,dur=7.,role='c',fault=5.,offset=0.),dict(id='h',uid=30020,p=3660.,dur=3595.,role='h',offset=0.)]
    show('R3d, the case that broke R3e (1 culprit, 3 long jobs)',x,'h')
    V['R3e']=V['n2']; st,*_=simulate(x,60*DAY,v='R3e'); print('R3e, the same: results',len(st['h']['saved']),'cycle',proof(['h']))
wit(); main()
