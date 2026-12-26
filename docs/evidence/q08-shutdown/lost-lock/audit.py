from pathlib import Path
from datetime import datetime,timezone
import json,sys
for test in sys.argv[1:]:
 ev=[json.loads(s) for s in (Path(test)/'events.jsonl').read_text().splitlines()]
 def each(tag):return [r for r in ev if r['tag']==tag]
 samples=each('staged')
 for i,r in enumerate(each('file')):
  if r['stage']!='after':continue
  name=r['name']
  t=[v for v in each('interval') if v['name']==name][-1]
  rows=r['rows']
  earliest=min(v['us'] for v in rows)
  keys=[v['key'] for v in rows]
  names={v.split('/')[0] for v in keys}
  detail=[]
  for sample in samples:
   if sample['id'] in names:
    due=datetime.strptime(sample['due'].split('+')[0] + ('' if '.' in sample['due'] else '.0'),'%Y-%m-%d %H:%M:%S.%f').replace(tzinfo=timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')
    k=sample['id']+'/'+due
    detail.append(['firstkey',keys[0]==k,keys.count(k)])
  print(name,len(names),'starts',len(keys),'held-ms',round((t['hi']-t['lo'])/1000,1),'first-relative-to-release-ms',(earliest-t['hi'])/1000,'hits',len(t['inside']),'unique',len(keys)==len(set(keys)),detail)
