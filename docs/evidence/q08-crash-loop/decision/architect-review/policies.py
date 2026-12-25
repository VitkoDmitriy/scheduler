# architect, calculation only. R3c, but the order among suspects changes once the trouble of one of them has lasted `late` seconds:
# from then on the longest waiting is next (the rule of Q07) instead of the shortest last runtime.
# align=0: without alignment of waits; hold=0: without the extra wait after a successful recovery.
import sys,random,inspect
sys.path.insert(0,sys.argv[1])
import compare_all as C
src=inspect.getsource(C.run_r_sim).replace('def run_r_sim(','def run_late(').replace("mode='R3c'","mode='R3c', late=60.0, align=True, hold=True, charge='all', clear='dec', spare=False, scale=False, lim=10**9, tier=False, again=False, need=1")
def one(a,b):
    global src; assert src.count(a)==1,(a,src.count(a)); src=src.replace(a,b)
one("                prob_elig.sort(key=","                if any(sc['trouble_start'] is not None and uptime(sc['trouble_start'], now) >= late for sc in prob_elig):\n                    prob_elig.sort(key=lambda sc: (sc['wait_since'], sc['cfg']['uid']))\n                else: prob_elig.sort(key=")
one("if mode != 'S1' and w >= 10.0:\n            other_holds","if align and w >= 10.0:\n            other_holds")
one("elif mode != 'S1' and sc['trouble_start'] is not None:","elif hold and sc['trouble_start'] is not None:")
one("        for sc in cohort:\n            if sc['trouble_start'] is None:","        suspects_running = any(sc['probation'] for sc in cohort)\n        sus = sorted((sc for sc in cohort if sc['probation']), key=lambda sc: sc['run_start'])\n        spared = sus[0] if spare and len(sus) > 1 and sus[0]['run_start'] < sus[1]['run_start'] - 1e-9 else None\n        for sc in cohort:\n            if charge == 'suspect' and suspects_running and (not sc['probation'] or sc is spared):\n                # ran next to a suspect: goes on at once, without a strike\n                if sc['trouble_start'] is None: sc['trouble_start'] = now\n                sc['last_int'] = now; tr_up = uptime(sc['trouble_start'], now)\n                sc['held_until'] = t_up; sc['deadline'] = t_up + min(cap + 5.0, max(25.0, tr_up)) - 0.5\n                sc['int_events'].append((now, tr_up, None)); continue\n            if sc['trouble_start'] is None:")
one("sc['strikes'] = max(0, sc['strikes'] - 1)","sc['strikes'] = 0 if clear == 'reset' else max(0, sc['strikes'] - 1)")
one("                        tr_up = uptime(sc['trouble_start'], now)\n                        dl_wait","                        tr_up = uptime(sc['trouble_start'], sc['last_int'])\n                        dl_wait")
one("tr_up = uptime(sc['trouble_start'], sc['last_int'])\n                        dl_wait = min(cap + 5.0","tr_up = uptime(sc['trouble_start'], sc['last_int'])\n                        dl_wait = min(capn() + 5.0")
one("    def is_gated(sc):","    def capn():\n        n = sum(1 for x in st.values() if x.get('alone') and x['strikes'] >= 2) if scale else 1\n        return max(25.0, max(1, n) * (T + 10.0))\n\n    def is_gated(sc):")
one("        for sc in cohort:\n            if charge ==","        nsus = [sc for sc in cohort if sc['probation']]\n        if len(nsus) == 1: nsus[0]['alone'] = True\n        elif len(cohort) == 1: cohort[0]['alone'] = True\n        for sc in cohort:\n            if charge ==")
one("(not sc['probation'] or sc is spared):","(not sc['probation'] or sc is spared) and sc.get('sp', 0) < lim:\n                sc['sp'] = sc.get('sp', 0) + 1")
one("sc['strikes'] = 0 if clear","sc['sp'] = 0; sc['alone'] = False; sc['strikes'] = 0 if clear")
src=src.replace("make_wait(sc['strikes'], tr_up, cap)","make_wait(sc['strikes'], tr_up, capn())").replace("dl_wait = min(cap + 5.0","dl_wait = min(capn() + 5.0")
one("        nsus = [sc for sc in cohort if sc['probation']]","        nsus = [sc for sc in cohort if sc['probation']]\n        proven = [sc for sc in cohort if sc.get('alone') and sc['probation']] if tier else []\n        guilty = proven or nsus\n        if tier:\n            sus = sorted(guilty, key=lambda sc: sc['run_start'])\n            spared = sus[0] if spare and len(sus) > 1 and sus[0]['run_start'] < sus[1]['run_start'] - 1e-9 else None")
one("and (not sc['probation'] or sc is spared) and","and ((sc not in guilty) or sc is spared) and")
one("(T + 10.0))\n","(T + 10.0))\n")
one("continue\n            if sc['trouble_start'] is None:","continue\n            if again: sc['sp'] = 0\n            if sc['trouble_start'] is None:")
src=src.replace("nsus[0]['alone'] = True","nsus[0]['al'] = nsus[0].get('al', 0) + 1; nsus[0]['alone'] = nsus[0]['al'] >= need").replace("cohort[0]['alone'] = True","cohort[0]['al'] = cohort[0].get('al', 0) + 1; cohort[0]['alone'] = cohort[0]['al'] >= need")
one("sc['alone'] = False","sc['alone'] = False; sc['al'] = 0")
exec(src,C.__dict__); run=C.run_late
b=dict(late=1e18,charge='suspect',clear='reset',spare=True)
V={'R3d':dict(b,align=True,hold=True),'R3d-nohold':dict(b,align=True,hold=False),'R3d-dec':dict(b,align=True,hold=True,clear='dec'),'sp':dict(late=1e18,align=False,hold=False)}
B=dict(b,align=True,hold=True,scale=True)
V['t']=dict(B,tier=True); V['t-l3']=dict(B,tier=True,lim=3); V['t-l3a']=dict(B,tier=True,lim=3,again=True); V['t-l8a']=dict(B,tier=True,lim=8,again=True)
for q in (2,3,5): V[f'n{q}']=dict(B,tier=True,lim=3,again=True,need=q)
V['n1']=V['t-l3a']; V['noscale']=dict(V['t-l3a'],scale=False)
V['e-n']=dict(b,align=True,hold=True,scale=True); V['e-l3']=dict(b,align=True,hold=True,lim=3); V['e-n-l3']=dict(b,align=True,hold=True,scale=True,lim=3); V['e-n-l8']=dict(b,align=True,hold=True,scale=True,lim=8); V['e-n-noalign']=dict(b,align=False,hold=True,scale=True,lim=8)
name=sys.argv[3]; fn=lambda *a,**k: run(*a,**V[name],**k)
if sys.argv[2]=='rnd':
    import time,json
    seed0=int(sys.argv[4]); t0=time.time(); T=3600.; H=5*86400.; tot=0; worst=[]
    while tot<int(sys.argv[5]):
        seed=seed0+tot*100; rng=random.Random(seed); tot+=1; k=rng.choice([1,2,3]); kind=rng.choice(['perm','rec','mix'])
        cs=[]
        for i in range(k):
            f=rng.choice([1.,5.,6.,30.,60.,100.,300.,600.,1800.,3000.]); fo=kind=='rec' or (kind=='mix' and rng.random()<.5)
            cs.append(dict(id=f'c{i}',uid=rng.choice([30000,30300])+i,p=rng.choice([60.,600.,1800.,3000.,3600.,3660.,3700.,4100.,5000.,7200.]),dur=f+2,role='c',fault=f,first_only=fo,offset=rng.choice([0.,rng.uniform(0,2*T)])))
        hs=[dict(id=f'h{i}',uid=30100+i,p=rng.choice([600.,3600.,4000.,7200.]),dur=rng.choice([600.,1800.,2600.,3300.,3595.,3595.]),role='h',offset=rng.choice([0.,rng.uniform(0,T)])) for i in range(rng.choice([1,2,3]))]
        m=[dict(id='m',uid=30050,p=60.,dur=50.,role='h')] if rng.random()<.6 else []
        fk=sorted(rng.uniform(0,2*T) for _ in range(rng.choice([0,0,6,10]))) ; places=8
        r=rng.choice([None,(0.2,1.2)]); a=dict(fixed_kills=fk,end_limit=H,stop_when_settled=False)
        if r: rr=random.Random(seed+1); a['restart_fn']=lambda: rr.uniform(*r)
        st,crs,_,dl=fn(cs+hs+m,places,H,T,**a)
        g=max(max(b-a for a,b in zip(v,v[1:])) for v in ([h.get('offset',0.)]+sorted(st[h['id']]['saved'].values())+[H] for h in hs))
        worst.append((g/3600,[(x if isinstance(x,(str,int,float)) else [y if isinstance(y,str) else round(y) for y in x]) for x in dl][:3],k,kind,places,seed,sum(c>H-86400 for c,_ in crs)))
    worst.sort(reverse=True); print(json.dumps(dict(v=name,n=tot,over24=sum(x[0]>24 for x in worst),over48=sum(x[0]>48 for x in worst),breach=sum(bool(x[1]) for x in worst),w=worst[:4],b=[x for x in worst if x[1]][:4])))
elif sys.argv[2]=='wit':
    H=6*86400.;T=3600.
    def w(lbl,fo,cs,D,fk=(),ho=0.):
        s=[dict(id=f'c{i}',uid=30000+i,p=p,dur=f+2,role='c',fault=f,first_only=fo,offset=o) for i,(f,o,p) in enumerate(cs)]+[dict(id='h',uid=30101,p=4000.,dur=D,role='h',offset=ho)]
        st,crs,_,dl=fn(s,8,H,T,fixed_kills=fk,end_limit=H,stop_when_settled=False)
        v=[ho]+sorted(st['h']['saved'].values())+[H];print(f"{name:12s} {lbl:22s} results {len(v)-2:3d} longest gap {max(b-a for a,b in zip(v,v[1:]))/3600:6.1f}h crashes {len(crs)} breaches {len(dl)}",flush=True)
    P=60.
    w('600+5',False,[(600,0,P),(5,1807.5,P)],3300);w('3x30',False,[(30,0,P)]*3,3595);w('60/600/600',False,[(60,0,P),(600,1205,P),(600,2410,P)],2600)
    w('escape1',True,[(100,140,3660.)],3595,(1,5,9,20,40,90))
    w('escape2-like',True,[(600,0,4100.)],3595,(4710,4730,4760,4800,4860,4960,5100,5300,5700,6400,7800),4709)
    w('rec 2x6 P3700',True,[(6,0,3700.),(6,1800,3700.)],3595)
elif sys.argv[2]=='short':
    C.eval_workloads(name,fn,'0.3s',None); C.eval_workloads(name,fn,'0.5..1.2s',(0.5,1.2))
else:
    fault=float(sys.argv[4]); T=3600.; H=4*86400.; f=lambda s:f'{s/3600:.1f}h'
    for fo in (False,True):
        for k in (1,2,3):
            rng=random.Random(k); r=[]
            for _ in range(10):
                s=[dict(id=f'c{i}',uid=30000+i,p=rng.choice([60.,180.,600.,1800.,5000.]),dur=fault+2,role='c',fault=fault,first_only=fo,offset=rng.uniform(0,T)) for i in range(k)]
                s+=[dict(id='m',uid=30050,p=60.,dur=50.,role='h'),dict(id='h10',uid=30100,p=3600.,dur=600.,role='h'),dict(id='h60',uid=30101,p=4000.,dur=3595.,role='h')]
                st,crs,_,dl=fn(s,8,H,T,end_limit=H,stop_when_settled=False)
                def gap(h):
                    v=[0.]+sorted(st[h]['saved'].values())+[H]; return max(b-a for a,b in zip(v,v[1:]))
                r.append((sum(c<=86400 for c,_ in crs),sum(c>H-86400 for c,_ in crs),*(gap(h) for h in('m','h10','h60')),len(st['h60']['saved']),len(dl)))
            z=list(zip(*r)); print(f"{name:12s} {'recurring' if fo else 'permanent'} fault={fault:5.0f} k={k} crashes d1<={max(z[0])} d4<={max(z[1])} | longest gap m {f(max(z[2]))} 10min {f(max(z[3]))} 60min {f(max(z[4]))} | fewest 60min results {min(z[5])} | deadline breaches {sum(z[6])}",flush=True)
