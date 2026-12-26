from pathlib import Path
import datetime as dt,json,re,sys,collections,csv
from decimal import Decimal as D
epoch=dt.datetime(1970,1,1)
def stamp(s):
 date,_,digits=s.partition('.')
 t=dt.datetime.fromisoformat(date+'.'+digits.ljust(6,'0'))-epoch
 return D(t.days*86400+t.seconds)+D(t.microseconds)/1000000
def to(s):return round(float(s),3)
def activity(p):
 a={}
 if not (p/'samples.txt').exists():return []
 for line in (p/'samples.txt').read_text().splitlines():
  if not line.startswith('['):continue
  ts,rows=json.loads(line,parse_float=D)
  for pid,start,xid,state,changed,query in rows:
   if start==None:continue
   tx=a.setdefault((pid,start),dict(pid=pid,start=start,xid=None,phase=set()))
   if xid:tx['xid']=int(xid)
   tx['phase'].add(query.split('\n')[0])
 return list(a.values())
def logs(p):
 wal={}
 for l in (p/('wal-capture.log' if p.name=='K2' else 'wal.log')).read_text().splitlines():
  m=re.search(r'tx:\s*(\d+),.*?desc: (ABORT|COMMIT) ([0-9:. -]+) UTC',l)
  if m:wal[int(m[1])]=(m[2],stamp(m[3]))
 fatal={};sql=[];openq={}
 for l in (p/'db.log').read_text().splitlines():
  m=re.match(r'^([0-9:. -]+) UTC \[(\d+)\] (.*)',l)
  if not m:continue
  at=stamp(m[1]);pid=int(m[2]);msg=m[3]
  if 'terminating connection due to transaction timeout' in msg:
   fatal[pid]=at
   if pid in openq:openq[pid].update(end=at,outcome='timeout')
  q=re.search(r'duration: ([0-9.]+) ms  (statement|execute [^:]*): (.*)',msg)
  if not q:continue
  text=q[3].strip().lower()
  if text.startswith('begin'):
   obj=dict(pid=pid,start=at-D(q[1])/1000,phase=set())
   openq[pid]=obj;sql.append(obj)
  if pid not in openq:continue
  tx=openq[pid]
  if text in ('commit','rollback'):
   tx.update(end=at,outcome=text)
   del openq[pid]
  else:tx['phase'].add(text[:75])
 return wal,fatal,sql
def relevant(tx):
 return any(q.startswith(('select from schedules order by id for update','update attempts set result','update schedules set strikes','select id, cron, timezone','insert into service_lives')) for q in tx['phase'])
def summarize(p):
 trace={r['tag']:r for r in (json.loads(l) for l in (p/'trace.jsonl').read_text().splitlines())}
 start=D(str(trace['launch']['wall']))
 stop=start+D('90')
 act=activity(p)
 wal,fatal,sql=logs(p)
 txs=[];details=[]
 for t in act:
  if t['xid'] in wal:
   result,end=wal[t['xid']]
   t.update(end=end,outcome='timeout' if t['pid'] in fatal else result.lower())
  elif t['pid'] in fatal:t.update(end=fatal[t['pid']],outcome='timeout')
  if not t['phase']:continue
  if relevant(t) and t['xid'] is not None:txs.append(t)
 if p.name in ['A','B','E','K1','K2','K3']:
  txs=[t for t in sql if any(q.startswith(('select from schedules order by id for update','insert into service_lives','select id, cron, timezone')) for q in t['phase'])]
  for t in txs:
   pair=next((x for x in act if x['pid']==t['pid'] and abs(x['start']-t['start'])<D('.002')),None)
   if pair and pair['xid'] in wal:
    t.update(start=pair['start'],end=pair['end'],xid=pair['xid'])
 if p.name=='K1':
  endings=list(wal.items())
  assert len(endings)==len(txs)+1
  assert endings[-1][1][0]=='ABORT'
  txs[-1].update(end=endings[-1][1][1],outcome='killed')
 if p.name in ('C2','C3','D') and p.parent.name.startswith('after') and len(txs)==1:
  pre,page,interrupted=list(wal.items())[:3]
  assert pre[1][0]==page[1][0]==interrupted[1][0]=='COMMIT' and interrupted[0]==txs[0]['xid']
  txs.insert(0,dict(pid=None,start=pre[1][1],end=page[1][1],xid=page[0],phase={'select id, cron, timezone'},outcome='commit',bound=True))
 for k,t in enumerate(txs):
  status=t.get('outcome','censored')
  elapsed=1000*(t.get('end',stop)-t['start'])
  details.append(dict(trial=p.name,transaction=k+1,kind=('page' if p.parent.name.startswith('after') and any(i.startswith('select id, cron, timezone') for i in t['phase']) else 'recovery'),pid=t['pid'],xid=t.get('xid'),start=str(t['start']),end=str(t.get('end','')),outcome=status,ms=to(elapsed),margin_ms=to(5000-elapsed) if status!='censored' else None,clock='WAL upper bound' if t.get('bound') else 'statement start / WAL abort' if status=='killed' else 'activity / WAL' if t.get('xid') in wal else 'statement timestamps'))
 (p/'durations.json').write_text(json.dumps(details,indent=2))
 (p/'observed-phases.json').write_text(json.dumps([{**t,'phase':sorted(t['phase'])} for t in (sql or act)],default=str,indent=1))
 print(p,trace['observation']['status'],trace['observation']['seconds'],trace['timeouts'],trace['end']['attempts'],[(r['outcome'],r['ms'],r['margin_ms']) for r in details][:4],flush=True)
 if sum(r['outcome']=='timeout' for r in details)!=trace['timeouts']['server']:print('INVESTIGATE unmatched timeout')
 return details
if __name__=='__main__':
 for label in sys.argv[1:]:summarize(Path(label))
