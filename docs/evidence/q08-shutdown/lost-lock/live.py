from setup import *
import urllib.request,urllib.error,datetime as dt,select,shlex
ev=root/sys.argv[1];ev.mkdir()
url='http://127.0.0.1:'+env['SCHEDULER_PORT']
app=pr+'-scheduler-1';db=pr+'-db-1'
def emit(tag,**obj):
 r=dict(tag=tag,host=time.time(),**obj)
 with (ev/'events.jsonl').open('a') as f: print(json.dumps(r),file=f)
 print(dt.datetime.now(dt.timezone.utc).strftime('%H:%M:%S.%f')[:-3],tag,str(obj)[:245],flush=True)
def http(path='/healthz',method='GET',data=None,timeout=2):
 req=urllib.request.Request(url+path,data=json.dumps(data).encode() if data else None,headers={'Content-Type':'application/json'} if data else {},method=method)
 try:
  with urllib.request.urlopen(req,timeout=timeout) as r:status,body=r.status,json.load(r)
 except urllib.error.HTTPError as e:status,body=e.code,json.load(e)
 except Exception as e:status,body=0,str(e)
 emit('api',path=path,status=status,body=body)
 return status,body
def wait(f,sec=12,delay=.12):
 t=time.monotonic()+sec
 while time.monotonic()<t:
  r=f()
  if r:return r
  time.sleep(delay)
 raise TimeoutError(str(f))
def ready():
 assert dc('port','scheduler','3000')=='127.0.0.1:'+env['SCHEDULER_PORT']
 wait(lambda:http()[0]==200,25,.35)
def state():
 obj=json.loads(run('docker','inspect','-f','{{json .State}}',app))
 emit('scheduler',started=obj['StartedAt'],pid=obj['Pid'],status=obj['Status'])
 return obj['StartedAt']
def cmd(*args):
 return ['docker','exec','-i','-e','PGAPPNAME=qa-clock',db,'sh','-c','exec psql -X -qAt -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"',*args]
class DB:
 def __init__(self):
  self.p=sp.Popen(cmd(),env=env,cwd=tree,text=True,stdin=sp.PIPE,stdout=sp.PIPE,stderr=(ev/'psql.err').open('a'))
  self.pid=self.ask('select pg_backend_pid()')
 def send(self,q):
  self.p.stdin.write(q+';\n');self.p.stdin.flush()
 def read(self,timeout=6):
  if not select.select([self.p.stdout],[],[],timeout)[0]:raise TimeoutError('psql')
  s=self.p.stdout.readline()
  if not s:raise EOFError('psql')
  return s.strip()
 def ask(self,q):
  self.send(q);return self.read()
 def close(self):
  if self.p.poll()==None:
   self.p.stdin.close();self.p.wait(timeout=4)
def advisory(c):
 return json.loads(c.ask("""select coalesce(jsonb_agg(t),'[]') from (select l.pid,l.classid::bigint a,l.objid::bigint b,l.objsubid k,l.granted g,s.application_name n,s.client_addr ip from pg_locks l join pg_stat_activity s on s.pid=l.pid where l.locktype='advisory' and l.database=(select oid from pg_database where datname=current_database())) t"""))
def signed(v,bits):
 return v-(1<<bits) if v>=1<<(bits-1) else v
def own(c):
 l=advisory(c);emit('locks',locks=l)
 assert len(l)==1 and l[0]['g'] and l[0]['ip']
 a=l[0]
 key=str(signed((a['a']<<32)+a['b'],64)) if a['k']==1 else str(signed(a['a'],32))+','+str(signed(a['b'],32))
 return str(a['pid']),key
now='(extract(epoch from clock_timestamp())*1000000)::bigint'
def queue(c,key):
 h=DB()
 h.send("select "+now+" from pg_advisory_lock("+key+")")
 wait(lambda:any(str(l['pid'])==h.pid and not l['g'] for l in advisory(c)),2,.01)
 return h
def held(c,h):
 l=advisory(c);emit('check-lock',locks=l,stamp=c.ask('select '+now))
 assert any(i['g'] and str(i['pid'])==h.pid for i in l)
def cut(c,h,pid):
 t=c.ask('select '+now)
 assert c.ask("select pg_terminate_backend(l.pid) from pg_locks l where locktype='advisory' and granted and pid="+pid)=='t'
 acq=h.read()
 emit('held',before=t,acquired=acq,holder=h.pid,old=pid)
 held(c,h)
 return int(acq)
def release(c,h,key):
 held(c,h)
 t=int(h.ask('select '+now))
 emit('release',before=t)
 assert h.ask('select pg_advisory_unlock('+key+')')=='t'
 h.close();return t
def start():
 print(dc('up','-d','scheduler'));ready();state()
if __name__=='__main__':
 start()
 c=DB();own(c)
 emit('tables',data=c.ask("select string_agg(table_name,',') from information_schema.tables where table_schema='public'"))
 c.close()
def monitor(c,key):
 prior=int(c.ask('select '+now))
 end=time.monotonic()+6
 while time.monotonic()<end:
  owners=advisory(c)
  t=int(c.ask('select '+now))
  if any(l['g'] and l['ip'] for l in owners):
   emit('owner-verified',last_poll=prior,db_upper=t,locks=owners)
   return t
  prior=t
  time.sleep(.008)
 raise TimeoutError('no owner in 6s')
