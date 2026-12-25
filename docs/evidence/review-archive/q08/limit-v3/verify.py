"""Read simulated acceptance and persistence times. No changes to the calculation."""
from pathlib import Path
import sys,runpy
sys.path.insert(0,str(Path('../architect-review-q08-capacity').resolve()))
from analyse_c import read_cases
restarts=[end-start for _,r in read_cases() for start,end,_ in r['outages']]
print('old-fail, old-pass and 01..10',len(restarts),min(restarts),max(restarts))
run=runpy.run_path(str(Path(__file__).with_name('c-floor3.py')))['run']
hits=[]
def trace(f,kind,arg):
    if f.f_code!=run.__code__:return None
    if kind=='line' and f.f_lineno==22:
        v=f.f_locals
        t,x,q=v['t'],v['x'],v['q']
        if x not in v['R'] and q['o'] is None and t>=q['c']+3 and q['s']:
            save=q['s'][-1]
            if (t+.004)//3<save//3:
                hits.append((v['seed'],x,t,t+.004,save,3*((t+.004)//3),3*(save//3)))
    return trace
sys.settrace(trace)
for i in range(100):
    result=run(i,.15,.5)
    if hits:break
sys.settrace(None)
print('seed schedule step decision save chosen earliest-valid-due',hits[:1])
