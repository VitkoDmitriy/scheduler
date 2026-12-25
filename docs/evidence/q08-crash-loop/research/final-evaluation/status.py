from pathlib import Path
from collections import defaultdict,Counter
import json,csv,sys
def full(p):
 r=json.load(open(p/'record.json'));t0=r['anchor_s']*1000
 conv=lambda t:round((t-t0)/1000,5) if t else ''
 deaths=[x['time_vm_ms']for x in r['container_events']if x['action']=='die']
 probes=r['clock_probes']
 low=min(v['t_vm_ms']-v['t_host_recv_ms']for v in probes)
 high=max(v['t_vm_ms']-v['t_host_send_ms']for v in probes)
 cmd=[]
 for s,led in r['ledger'].items():
  for j,l in enumerate(led):
   if l[0]!='S':continue
   st=int(l[2]);end=min([k for k in deaths if k>st]+[int(x[2]) for x in led[j+1:]if x[0]=='E'and x[1]==l[1]]+[t0+999000])
   cmd.append((s,int(l[1]),st,end))
 polls=r['http_polls']+[{'sched':s, 'status':200,'state':h['state'],'t_send_ms':r['history_read'][s][0],'t_recv_ms':r['history_read'][s][1],'waiting':h['waiting']}for s,h in r['history'].items()]
 for i,z in enumerate(polls):
  w=z.get('waiting')
  if not w:continue
  s=z['sched'];a=z['t_send_ms']+low; b=z['t_recv_ms']+high
  ov=[x[0]for x in cmd if x[2]<=b and x[3]>=a]
  future=[x[2]for x in cmd if x[2]>=a and x[0]==s and x[1]==w['due']]
  yield [str(p),s,i,'wait',conv(a),conv(b),z['state'],w['next'],w['because'],conv(w['due']),conv(w.get('until')),conv(min(future))if future else '',r['places'],len(r['history']),','.join(ov)]
 for s,z in r['history'].items():
  for i,g in enumerate(z['gaps']):yield [str(p),s,i,'gap',conv(g['first']),conv(g['last']),z['state'],'gap',g['why'],g['count']]
  for i,o in enumerate(z['occurrences']):
   if o['reason']:yield [str(p),s,i,'occ',conv(o['accepted']),'',z['state'],o['state'],o['reason'],conv(o['due'])]
print('path schedule index source from_s to_s state next text due_or_count until next_S places schedules visible_running'.replace(' ','\t'))
for item in sys.argv[1:]:
 for fields in full(Path(item)):print(*fields,sep='\t')
