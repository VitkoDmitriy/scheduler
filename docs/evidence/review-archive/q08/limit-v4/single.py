from pathlib import Path
import runpy,sys,signal
signal.alarm(5)
run=runpy.run_path('c-floor.py')['run']
def trace(f,event,arg):
    if f.f_code!=run.__code__:return
    if event=='line' and f.f_lineno==32:
        v=f.f_locals
        q=v['q'];x=v['x'];t=v['t']
        if x not in v['R'] and q['o'] is None and t>=q['c']+3:
            assert q['sv'] is None and (not q['s'] or max(q['s'])<=t)
            if x=='s3' and 9<=t<=13:
                print('s3',t,'previous save',q['s'][-1],'accept',3*((t+.004)//3))
    return trace
sys.settrace(trace)
z=run(0,.15,.50)
sys.settrace(None)
print('seed zero',z)
