# architect, calculation only. "sp" of architect-review: R3c without alignment of waits and without the extra wait after a successful recovery.
# "coin": as soon as a wait would be longer than 60 s, each interrupted schedule decides by chance: at once, or the full wait.
import sys,random,inspect
sys.path.insert(0,sys.argv[1])
import compare_all as C
src=inspect.getsource(C.run_r_sim).replace('def run_r_sim(','def run_sp(').replace("mode='R3c'","mode='R3c', coin=False, crng=None")
def one(a,b):
    global src; assert src.count(a)==1,(a,src.count(a)); src=src.replace(a,b)
one("if mode != 'S1' and w >= 10.0:\n            other_holds","if False:\n            other_holds")
one("elif mode != 'S1' and sc['trouble_start'] is not None:","elif False:")
one("            target = snap_target(t_up, w, cohort_ids)\n","            if coin and w > 60.0 and crng.random() < 0.5: w = 0.0\n            target = snap_target(t_up, w, cohort_ids)\n")
exec(src,C.__dict__); run=C.run_sp
def variant(coin):
    rng=random.Random(5); return lambda *a,**kw: run(*a,coin=coin,crng=rng,**kw)
V={'R3c':lambda *a,**k: C.run_r_sim(*a,mode='R3c',**k),'sp':variant(False),'sp+coin':variant(True),'AR':C.run_ar_sim}
if sys.argv[2]=='short':
    for n in ('sp','sp+coin'):
        C.eval_workloads(n,V[n],'0.3s',None); C.eval_workloads(n,V[n],'0.5..1.2s',(0.5,1.2))
else:
    T=3600.; H=7*86400.; fmt=lambda s:'-' if s is None else f'{s/3600:.1f}h'
    for n in sys.argv[3:]:
        for fo in (False,True):
            for fault in (1.,6.,300.,1500.):
                for k in (1,2,3):
                    rng=random.Random(k); res=[]
                    for trial in range(20):
                        s=[dict(id=f'c{i}',uid=30000+i,p=rng.choice([60.,180.,600.,1800.,5000.]),dur=fault+2,role='c',fault=fault,first_only=fo,offset=rng.uniform(0,T)) for i in range(k)]
                        s+=[dict(id='m',uid=30050,p=60.,dur=50.,role='h'),dict(id='h10',uid=30100,p=3600.,dur=600.,role='h'),dict(id='h60',uid=30101,p=4000.,dur=3595.,role='h')]
                        st,crs,_,dl=V[n](s,8,H,T,end_limit=H,stop_when_settled=False)
                        def gap(h):      # longest time between two saved results
                            v=[0.]+sorted(st[h]['saved'].values())+[H]; return max(b-a for a,b in zip(v,v[1:]))
                        res.append((sum(c<=86400 for c,_ in crs),sum(c>H-86400 for c,_ in crs),*(gap(h) for h in('m','h10','h60')),*(len(st[h]['saved']) for h in('h10','h60')),len(dl)))
                    z=list(zip(*res)); print(f"{n:8s} {'recurring' if fo else 'permanent'} fault={fault:6.0f} k={k} crashes d1 {min(z[0])}-{max(z[0])} d7 {min(z[1])}-{max(z[1])} | longest gap m {fmt(max(z[2]))} 10min {fmt(max(z[3]))} 60min {fmt(max(z[4]))} | fewest results 10min {min(z[5])} 60min {min(z[6])} | runs with deadline breach {sum(d>0 for d in z[7])}",flush=True)
