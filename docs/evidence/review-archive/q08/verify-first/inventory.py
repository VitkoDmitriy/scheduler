from pathlib import Path
from collections import Counter
import json
for arm in ('live','live-norec','ux'):
 allr=[json.load(open(p))for p in Path('copies',arm).glob('*/record.json')]
 print(arm,len(allr),Counter(t.get('record_proof',{}).get('start',{}).get('svc_conns')for t in allr))
for tag in ('PD','PB','PE1'):
 v=json.load(open('copies/live/'+tag+'/record.json'));print(tag,v['outages'],v.get('kill_errors'),v['record_proof']['start']['svc_conns'])
 print('deaths',[(k['time_vm_ms']/1000-v['anchor_s']) for k in v['container_events'] if k['action']=='die'])
for d in ('S13','S16'):
 r=json.load(open('adapted/'+d+'/record.json'));s='culprit' if d=='S13' else 'long';print(d,r['history'][s]['gaps'] if d=='S13' else r['history'][s]['attempts'][:4])
