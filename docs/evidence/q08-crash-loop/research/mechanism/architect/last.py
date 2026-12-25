# architect, calculation only. Candidate "the last one started waits": after a crash, of all interrupted commands only the one that was started last waits before its next attempt.
# Simulator, workloads and checks are those of architect-audit (compare_all.py). Only the policy is new.
import sys,math,random,inspect
sys.path.insert(0,sys.argv[1])
import compare_all as C
src=inspect.getsource(C.run_r_sim).replace('def run_r_sim(','def run_last(').replace("mode='R3c'","first=3.0, dec='reset', coin=None, crng=None")
def cut(a,b,new):
    global src; i=src.index(a); j=src.index(b,i); src=src[:i]+new+src[j:]
cut("        if mode == 'S1':\n            # Pure S1","        for sc in admissible:","        elig.sort(key=lambda sc: (sc['wait_since'], sc['cfg']['uid']))\n        admissible = elig\n\n")
src=src.replace("            sc['run_start'] = now\n","            seq[0]+=1; sc['seq']=seq[0]\n            sc['run_start'] = now\n").replace("    t = 0.0\n    crashes","    seq=[0]\n    t = 0.0\n    crashes",1)
src=src.replace("sc['wait_since'] = sc['run_start']","sc['wait_since'] = sc['run_start'] + sc['seq'] * 1e-9")
cut("        for sc in cohort:\n            if sc['trouble_start'] is None","        return t_up","""        last = max(cohort, key=lambda sc: sc['seq'], default=None)
        for sc in cohort:
            if sc['trouble_start'] is None: sc['trouble_start'] = now
            sc['last_int'] = now
            sc['ints'] = sc.get('ints', 0) + 1
            tr_up = uptime(sc['trouble_start'], now)
            hold = sc is last
            if coin and sc['ints'] >= coin: hold = crng.random() < 0.5
            if hold:
                sc['strikes'] += 1
                w = min(first * 2 ** min(40, sc['strikes'] - 1), cap, max(25.0, tr_up) - 0.5)
                sc['held_until'] = t_up + w
            else: sc['held_until'] = t_up
            sc['int_events'].append((now, tr_up, None))
""")
cut("            if sc['attempts_for_due'] == 1:\n                sc['probation'] = False","            sc['open_due'] = None","""            if sc['attempts_for_due'] == 1:
                sc['strikes'] = 0 if dec == 'reset' else max(0, sc['strikes'] - 1)
                sc['ints'] = 0
                if sc['trouble_start'] is not None and uptime(sc['last_int'], t) >= T + 15.0: sc['trouble_start'] = None
""")
src=src.replace("wts = (sc['held_until'],) if mode == 'S1' else (sc['held_until'], sc['deadline'])","wts = (sc['held_until'],)")
src=src.replace("""                        if sc['held_until'] > now + 1e-9:
                            sc['held_until'] = min(sc['held_until'], could_t + dl_wait - 5.0)
""","")
exec(src,C.__dict__); run=C.run_last
def variant(**k):
    rng=random.Random(5)
    return lambda *a,**kw: run(*a,crng=rng,**k,**kw)
if __name__=='__main__':
    V={f'first={f} {d} coin={c}':variant(first=f,dec=d,coin=c) for f in (3.0,5.0) for d in ('reset','dec') for c in (None,4)}
    for n,fn in V.items():
        C.eval_workloads(n,fn,'0.3s',None); C.eval_workloads(n,fn,'0.5..1.2s',(0.5,1.2))
