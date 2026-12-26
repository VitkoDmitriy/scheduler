from pathlib import Path
import json,csv,sys
r=[]
for f in Path('.').rglob('trace.jsonl'):
 records=[json.loads(row) for row in f.read_text().splitlines()]
 data={t['tag']:t for t in records}
 if 'tested' in data:
  s=data['start']
  r.append((s['wall'],f.parent,s['target'],s['cpu'],s['pg'],s['method'],round(data['tested']['seconds'],3),data['tested']['ready'],data.get('database',{}).get('timeouts'),round(data.get('recovered',{}).get('seconds',0),3),data.get('snapshot',{}).get('bad','')))
 for t in records:
  if t['tag']=='startup':r.append((t['fromwall'],f.parent,t['total'],'default','default',t['method'],round(t['seconds'],3),t['ready'],None,None,data['snapshot']['bad']))
w=csv.writer(sys.stdout);w.writerow(['timestamp','trial','schedules','service CPU','DB CPU','method','elapsed s','200','DB timeouts','s after restore','schedule mismatches'])
for row in sorted(r):w.writerow(row)
