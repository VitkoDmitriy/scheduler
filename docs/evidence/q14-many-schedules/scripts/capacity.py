import scale as s
from env21 import *
from datetime import datetime, timezone
import collections, gzip
db=pr+'-db-1'
def setcpu(container,n):
 assert run('docker','inspect','-f','{{index .Config.Labels "com.docker.compose.project"}}',container)==pr
 run('docker','update','--cpus',str(n),container)
 assert cpus(container)==float(n)
def cpus(container):return int(run('docker','inspect','-f','{{.HostConfig.NanoCpus}}',container))/1e9
def psquery():
 return ['docker','exec','-i',db,'sh','-c','exec psql -X -qAt -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"']
# Read-only. No credentials, full SQL texts or schedule contents captured.
sql="""SELECT jsonb_build_object('t',extract(epoch from clock_timestamp()),'backends',
 (select jsonb_agg(jsonb_build_array(pid,extract(epoch from xact_start),extract(epoch from query_start),state,wait_event,
 case when query ilike '%next_due_at%undecidedFrom%' then 'renew'
 when query ilike 'select from schedules order by id for update%' then 'lock'
 when query ilike 'update attempts set result%' then 'interrupt'
 when query ilike '%from schedules%' then 'schedules' else left(trim(query),7) end))
 from pg_stat_activity where datname=current_database() and client_addr is not null and xact_start is not null),
 'stats',(select jsonb_build_array(xact_rollback,blks_read,blks_hit) from pg_stat_database where datname=current_database()),
 'scans',(select jsonb_build_array(seq_scan,seq_tup_read,idx_scan,idx_tup_fetch) from pg_stat_user_tables where relname='schedules'),
 'cache',(select jsonb_build_array(heap_blks_read,heap_blks_hit,idx_blks_read,idx_blks_hit) from pg_statio_user_tables where relname='schedules')) as qa14watch
\\watch 0.10
"""
def dbobserve():
 path=s.ev/'pg.jsonl'
 with path.open('xb') as f:
  p=sp.Popen(psquery()[:3]+['-e','PGAPPNAME=qa14watch']+psquery()[3:],stdin=sp.PIPE,cwd=tree,env=env,stdout=f,stderr=(s.ev/'pg.err').open('w'))
 p.stdin.write(sql.encode());p.stdin.flush()
 time.sleep(.28)
 if p.poll()!=None or not path.stat().st_size:raise RuntimeError('stats failed')
 return p
def dbclose(p):
 # End only the local monitor via its own psql session ID.
 if p.poll() is None:
  code=sp.run(psquery(),input="select pg_terminate_backend(pid) from pg_stat_activity where application_name='qa14watch' and client_addr is null and pid<>pg_backend_pid() and query like 'SELECT jsonb_build_object(''t'',extract(epoch from clock_timestamp())%';",text=True,capture_output=True,env=env)
  s.log('monitor_end',terminated=code.stdout.strip(),err=code.stderr[:100])
  p.stdin.close();p.wait(5)
def getlogs(label,wall):
 text=run('docker','logs','--since',f'{wall:.6f}',label,stderr=sp.STDOUT)
 (s.ev/('service.log' if label==s.app else 'db.log')).write_text(text+'\n')
 messages=collections.Counter();errs=[]
 if label==s.app:
  for raw in text.splitlines():
   try:m=json.loads(raw)
   except:continue
   if m.get('msg') not in ['request completed','incoming request']:
    messages[m.get('msg')]+=1
    if m.get('level',0)>=40:errs.append([m.get('time'),m.get('msg'),(m.get('err') or {}).get('message')])
  s.log('messages',counts=messages.most_common(8),first=errs[:1])
 else:
  s.log('database',timeouts=text.count('due to transaction timeout'),lines=len(text.splitlines()))
def info():
 q="select version(); show transaction_timeout; show lock_timeout; select seqmin,seqmax,seqcycle from pg_sequence where seqrelid='schedule_user_numbers'::regclass;"
 s.log('dbadmin',reply=run(*psquery(),input=q))
def measure(label,service,postgres,limit,kind='stop',n=29999,stopped=False,verify=True):
 high=int(run('docker','info','--format','{{.NCPU}}'))
 if not stopped:
  s.guard()
  if getattr(s.slot,'conn',None):s.slot.conn.close();s.slot.conn=None
  dc(kind,'scheduler')
 assert run('docker','inspect','-f','{{.State.Running}}',s.app)=='false'
 setcpu(s.app,service or high)
 if postgres:setcpu(db,postgres)
 info()
 monitor=dbobserve()
 try:
  wall=time.time();t=time.monotonic()
  dc('start','scheduler')
  st=run('docker','inspect','-f','{{.State.StartedAt}}',s.app)
  t0=datetime.fromisoformat(st[:26]+'+00:00').timestamp()
  s.log('start',wall=wall,container=t0,method=kind,target=n,cpu=cpus(s.app),pg=cpus(db))
  result=False;calls=[];last=-10
  while True:
   code,body=s.health()
   elapsed=time.monotonic()-t
   calls.append([elapsed,code,body])
   if code==200 or elapsed-last>=10:
    s.log('poll',seconds=round(elapsed,3),status=code,detail=body[:134]);last=elapsed
   if code==200:result=True;break
   if elapsed>=limit:break
   time.sleep(.10 if elapsed<10 else .40)
  (s.ev/'health.json').write_text(json.dumps(calls))
  s.log('tested',ready=result,seconds=elapsed,from_docker=elapsed+wall-t0,status=dict(collections.Counter(v[1] for v in calls)))
 finally:
  if postgres:setcpu(db,high)
  setcpu(s.app,high)
  restored=time.monotonic();s.log('restored',wall=time.time(),cpu=high)
 try:
  if not result:
   while True:
    code,body=s.health()
    if code==200 or time.monotonic()-restored>=50:break
    time.sleep(.15)
   s.log('recovered',seconds=time.monotonic()-restored,status=code)
  assert run('docker','inspect','-f','{{.State.StartedAt}}',s.app)==st
  time.sleep(.35)
  getlogs(s.app,wall);getlogs(db,wall)
 finally:dbclose(monitor)
 assert code==200
 if verify:s.snap('after',n)
if __name__=='__main__':
 n=int(sys.argv[2])
 for spec in sys.argv[3:]:
  cpu,pg,limit,method=spec.split(',')
  label=sys.argv[1]+'-'+cpu+'-'+pg
  s.ev=root/label;s.ev.mkdir()
  measure(label,float(cpu),float(pg),int(limit),method,n)
