from pathlib import Path
import json
from collections import Counter
for f in sorted(Path('runs').glob('*/*/record.json')):
 r=json.loads(f.read_text()); start=r['anchor_s']*1000
 ch=[json.loads(l) for l in (f.parent/'change.jsonl').read_text().splitlines()]
 ps=r['clock_probes']
 print(str(f),r['db_settings']['version'][:17],len(r['kills']),r.get('kill_errors'),len(r['container_events']))
 print('VM host',min(p['t_vm_ms']-p['t_host_recv_ms']for p in ps),max(p['t_vm_ms']-p['t_host_send_ms'] for p in ps))
 print('S',sum(row[0]=='S' for a in r['ledger'].values()for row in a),'attempts',sum(x['tbl']=='attempt' and x['op']=='INSERT'for x in ch))
 if r['kind']=='C':
    counts=Counter(x['new']['sched'] for x in ch if x['tbl']=='attempt' and x['op']=='UPDATE' and x['new']['state']=='success' and x['commit_ms']<start+40000)
    print('short saved before 40',[counts['short'+str(i)] for i in range(1,7)])
