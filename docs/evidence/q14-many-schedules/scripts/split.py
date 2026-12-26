from pathlib import Path
import json,re,datetime as dt,statistics,sys
def read(p):
 t=[json.loads(l) for l in (p/'trace.jsonl').read_text().splitlines()]
 restored=next(r for r in t if r['tag']=='restored')['wall']*1000
 lines=(p/'db.log').read_text().splitlines()
 svc=[]
 for line in (p/'service.log').read_text().splitlines():
  try:r=json.loads(line)
  except ValueError:continue
  if r['msg']=='cannot record interruptions yet':svc.append((r['time'],r.get('err',{}).get('message','')))
 txns=[];cur={}
 for line in lines:
  m=re.match(r'^([0-9:. -]+) UTC \[(\d+)\].*?(?:duration: ([0-9.]+) ms  (?:statement|parse [^:]+|bind [^:]+|execute [^:]+): (.*)|(terminating connection due to transaction timeout))',line)
  if not m:continue
  stamp,pid,duration,sql,timeout=m.groups()
  v=round(dt.datetime.strptime(stamp,'%Y-%m-%d %H:%M:%S.%f').replace(tzinfo=dt.timezone.utc).timestamp()*1000)
  d=float(duration or '0')
  q=cur.get(pid,{})
  if sql and sql.startswith('begin isolation level read committed read write'):
   q=dict(pid=int(pid),begin=v);cur[pid]=q
  if not q: continue
  if timeout:
   q['timeout']=v-q['begin']
   if 'scanAt' in q:
    q['idle_min']=v-q['scanAt']
    nearest=next(((ts,msg) for ts,msg in svc if ts>=v and ts-v<5000),None)
    if nearest:
     q['est']=nearest[0]-q['scanAt']
     q['at_quota']=nearest[0]<restored
   continue
  if sql.startswith('select from schedules order by id for update'):
   q['lock']=d;txns.append(q)
  if sql.startswith('select id, cron, timezone'):q['scan']=d;q['scanAt']=v
  if 'scanAt' in q and ('began_at)' in sql or sql.startswith('update schedules set next_due_at')) and 'calc' not in q:
   q['calc']=round(v-d-q['scanAt'],2)
  if sql.startswith('update schedules set next_due_at'):
   q['write_all']=round(q.get('write_all',0)+d,2)
   if 'execute ' in line:q['execute']=d
  if sql=='commit':q['commit']=v-q['begin']
 print(p.name,len(txns))
 for row in txns:print({k:v for k,v in row.items() if k not in ['begin','scanAt']})
 for key in ['lock','scan','idle_min','est']:
  nums=[row[key] for row in txns if key in row and row.get('at_quota')]
  if nums:print(key,'n',len(nums),'p50',round(statistics.median(nums),2),'range',min(nums),max(nums))
for p in sorted(Path('.').glob('phase*-*')):
 if (p/'db.log').exists():read(p)
