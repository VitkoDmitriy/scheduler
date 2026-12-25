# architect, calculation only. R3c, but the order among suspects changes once the trouble of one of them has lasted `late` seconds:
# from then on the longest waiting is next (the rule of Q07) instead of the shortest last runtime.
# align=0: without alignment of waits; hold=0: without the extra wait after a successful recovery.
import sys,random,inspect
sys.path.insert(0,sys.argv[1])
import compare_all as C
src=inspect.getsource(C.run_r_sim).replace('def run_r_sim(','def run_late(').replace("mode='R3c'","mode='R3c', late=60.0, align=True, hold=True, charge='all', clear='dec', spare=False")
def one(a,b):
    global src; assert src.count(a)==1,(a,src.count(a)); src=src.replace(a,b)
one("                prob_elig.sort(key=","                if any(sc['trouble_start'] is not None and uptime(sc['trouble_start'], now) >= late for sc in prob_elig):\n                    prob_elig.sort(key=lambda sc: (sc['wait_since'], sc['cfg']['uid']))\n                else: prob_elig.sort(key=")
one("if mode != 'S1' and w >= 10.0:\n            other_holds","if align and w >= 10.0:\n            other_holds")
one("elif mode != 'S1' and sc['trouble_start'] is not None:","elif hold and sc['trouble_start'] is not None:")
one("        for sc in cohort:\n            if sc['trouble_start'] is None:","        suspects_running = any(sc['probation'] for sc in cohort)\n        sus = sorted((sc for sc in cohort if sc['probation']), key=lambda sc: sc['run_start'])\n        spared = sus[0] if spare and len(sus) > 1 and sus[0]['run_start'] < sus[1]['run_start'] - 1e-9 else None\n        for sc in cohort:\n            if charge == 'suspect' and suspects_running and (not sc['probation'] or sc is spared):\n                # ran next to a suspect: goes on at once, without a strike\n                if sc['trouble_start'] is None: sc['trouble_start'] = now\n                sc['last_int'] = now; tr_up = uptime(sc['trouble_start'], now)\n                sc['held_until'] = t_up; sc['deadline'] = t_up + min(cap + 5.0, max(25.0, tr_up)) - 0.5\n                sc['int_events'].append((now, tr_up, None)); continue\n            if sc['trouble_start'] is None:")
one("sc['strikes'] = max(0, sc['strikes'] - 1)","sc['strikes'] = 0 if clear == 'reset' else max(0, sc['strikes'] - 1)")
exec(src,C.__dict__); run=C.run_late
b=dict(late=1e18,hold=True,charge='suspect',clear='reset',spare=True)
V={'spare':dict(b,align=False),'spare-align':dict(b,align=True),'spare-late':dict(b,align=False,late=60.),'spare-late-align':dict(b,align=True,late=60.)}
name=sys.argv[3]; fn=lambda *a,**k: run(*a,**V[name],**k)
if sys.argv[2]=='short':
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
