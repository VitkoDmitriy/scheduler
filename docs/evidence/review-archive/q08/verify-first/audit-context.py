from pathlib import Path
import json,collections
examples=collections.defaultdict(list)
for f in sorted(Path("copies/live").glob("*/record.json")):
 r=json.load(open(f));cid=f.parent.name
 for o in r['http_polls']:
  w=o.get('waiting')or{};why=w.get('because')
  if not why:continue
  text=' | '.join([o['sched'],o['state'],w['next'],why])
  if text not in json.load(open('frozen/review_benign.json')):continue
  if why=='no place' and r['places']>len(r['history']):
   examples[cid].append((o['sched'],w['next'],round(o['t_send_ms']/1000-r['anchor_s'],3)))
  if why=='repeated crashes' and sum(x['action']=='die' and x['time_vm_ms']<o['t_send_ms']for x in r['container_events'])<2:print('early repeated crashes',cid)
print('no place despite more slots than schedules:',len(examples),sum(map(len,examples.values())))
for n,z in examples.items():print(n,len(z),z[:3])
