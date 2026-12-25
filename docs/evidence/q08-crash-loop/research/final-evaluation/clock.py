"""Intervals, deliberately independent of the checker's vm_step_bounds. Keep acquisition order."""
from pathlib import Path
import json,sys,statistics as stat,itertools
def run(f):
 x=json.load(open(f/'record.json'));A=x['anchor_s']*1e3
 dur=x['window_end_s']*1e3
 ticks=x.get('vm_clock_samples',[])
 p=x.get('clock_probes',[])
 vals=[(w-A,w-hi,w+1-lo,hi-lo,hi)for w,lo,hi in ticks if 0<=w-A<=dur]
 if len(vals)<2:return [str(f),'missing']
 lo=max(i[1] for i in vals);hi=min(i[2]for i in vals)
 def mx(seq):return round(max(seq),4)
 delta=[(q[0],q[1]-r[2],q[2]-r[1]) for r,q in zip(vals,vals[1:])]
 return [str(f),len(vals),mx(u[3]for u in vals),mx(v[4]-u[4]for u,v in zip(vals,vals[1:])),mx(max(0,b)for a,b,c in delta),mx(max(0,-c)for a,b,c in delta),round(max(lo-hi,0),4),mx(h['half_rtt_ms']for h in p),round(min(h['offset_mid_ms']-h['half_rtt_ms']for h in p),4),mx(h['offset_mid_ms']+h['half_rtt_ms']for h in p)]
if __name__=='__main__':
 print('case ticks bracket_ms gap_ms forward_at_least_ms back_at_least_ms total_span_at_least_ms max_half_rtt_ms host_min host_max'.replace(' ','\t'))
 for x in sys.argv[1:]:print(*run(Path(x)),sep='\t')
