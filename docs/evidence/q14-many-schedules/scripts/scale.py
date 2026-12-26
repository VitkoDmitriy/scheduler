from env21 import *
import http.client,threading,concurrent.futures as cf,datetime as dt,gzip,hashlib,collections
from zoneinfo import ZoneInfo
slot=threading.local()
ev=root/sys.argv[1];ev.mkdir()
port=int(env['SCHEDULER_PORT']);app=pr+'-scheduler-1'
def log(tag,**kw):
 row=dict(at=time.time(),tag=tag,**kw)
 print(tag,str(kw)[:400],flush=True)
 with (ev/'trace.jsonl').open('a') as f:print(json.dumps(row),file=f)
def req(path='/',method='GET',body=None,key=None,timeout=65):
 if not getattr(slot,'conn',None):slot.conn=http.client.HTTPConnection('127.0.0.1',port,timeout=timeout)
 conn=slot.conn
 headers={'Idempotency-Key':key} if key else {}
 if body is not None:headers['Content-Type']='application/json'
 try:
  conn.request(method,path,body=body,headers=headers)
  r=conn.getresponse();data=r.read()
  return r.status,data
 except Exception:
  conn.close();slot.conn=None;raise
def health():
 conn=http.client.HTTPConnection('127.0.0.1',port,timeout=1)
 try:
  conn.request('GET','/healthz')
  r=conn.getresponse()
  return r.status,r.read().decode()[:260]
 except Exception as e:return 0,str(e)
 finally:conn.close()
def guard():
 assert dc('port','scheduler','3000')=='127.0.0.1:'+str(port)
 assert run('docker','inspect','-f','{{index .Config.Labels "com.docker.compose.project"}}',app)==pr
 assert health()[0]==200
def spec(i):
 zone=['Europe/Berlin','America/New_York','Asia/Tokyo','Australia/Sydney','Asia/Kathmandu','Pacific/Auckland','America/Chicago','Europe/Paris'][i%8]
 cron=f'{i%60} {i//60%24} {1+i//1440%23} 2 *'
 return dict(command=':',name=f'qa{i:06d}',cron=cron,timezone=zone)
def due(i):
 s=spec(i)
 return dt.datetime(2027,2,1+i//1440%23,i//60%24,i%60,tzinfo=ZoneInfo(s['timezone'])).astimezone(dt.timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')
def ids():
 return json.loads((root/'ids.json').read_text()) if (root/'ids.json').exists() else []
def snap(label,total,active=True):
 t=time.monotonic()
 status,data=req('/schedules')
 with gzip.open(ev/(label+'.json.gz'),'wb',compresslevel=1) as f:f.write(data)
 if status!=200:raise RuntimeError(status,data[:300])
 rows=json.loads(data)['schedules']
 target=ids()
 assert len(target)==total
 bad=[];seen=set();states=collections.Counter();digest=hashlib.sha256()
 for a in sorted(rows,key=lambda a:a['name']):
  i=int(a['name'][2:]);s=spec(i)
  states[a['state']]+=1
  if a['id']!=target[i] or any(a[k]!=v for k,v in s.items()) or (active and (a['state']!='active' or a['nextDueAt']!=due(i))):bad.append((i,a,due(i)))
  seen.add(a['id'])
  digest.update(json.dumps(a,sort_keys=True).encode())
 log('snapshot',label=label,seconds=round(time.monotonic()-t,4),total=len(rows),unique=len(seen),states=dict(states),bad=len(bad),first_bad=bad[:1],digest=digest.hexdigest(),length=len(data))
 assert len(rows)==len(seen)==total and not bad
 return rows
def resume(pair):
 i,uid=pair
 try:
  status,data=req('/schedules/'+uid+'/resume','POST')
  if status!=200:return [i,status,data[:250].decode()]
  a=json.loads(data)
  if a['state']!='active' or a['id']!=uid or a['nextDueAt']!=due(i):return [i,a,due(i)]
 except Exception as e:return [i,str(e)]
def load(total,chunk):
 guard()
 existing=ids()
 if getattr(slot,"conn",None):slot.conn.close();slot.conn=None
 status,b=req('/export');assert status==200
 fmt=json.loads(b);assert len(fmt['schedules'])==len(existing)
 log('initial',count=len(existing),export_version=fmt['version'])
 t=time.monotonic()
 while len(existing)<total:
  begin=len(existing);end=min(begin+chunk,total)
  body=json.dumps(dict(version=fmt['version'],schedules=[spec(i) for i in range(begin,end)]),separators=(',',':')).encode()
  assert len(body)<1024*1024
  key=pr+'-'+str(begin)+'-'+str(end)
  (ev/(key+'.in')).write_bytes(body)
  now=time.monotonic()
  status,data=req('/import','POST',body,key)
  (ev/(key+'.out')).write_bytes(data)
  log('import',first=begin,to=end,bytes=len(body),seconds=round(time.monotonic()-now,3),status=status,detail=data[:180].decode())
  if status!=201:raise RuntimeError(data[:210])
  added=json.loads(data)['ids'];assert len(added)==end-begin
  existing.extend(added)
  (root/'ids.json').write_text(json.dumps(existing))
 rows=snap('imported',total,False)
 paused=[(int(a['name'][2:]),a['id']) for a in rows if a['state']=='paused']
 del rows
 with cf.ThreadPoolExecutor(max_workers=12) as executor:
  failures=[a for a in executor.map(resume,paused) if a]
  log('resume',n=len(paused),errors=len(failures),examples=failures[:1],elapsed=round(time.monotonic()-t,3))
  if failures:(ev/'resume-failures.json').write_text(json.dumps(failures))
 snap('active',total)
def restart(label,method,total):
 guard()
 if getattr(slot,"conn",None):slot.conn.close();slot.conn=None
 st=run('docker','inspect','-f','{{.State.StartedAt}}',app)
 t=time.monotonic()
 dc(method,'scheduler')
 log('down',method=method,seconds=time.monotonic()-t)
 assert run('docker','inspect','-f','{{.State.Running}}',app)=='false'
 t=time.monotonic();wall=time.time()
 dc('start','scheduler')
 launch=time.monotonic()-t
 calls=[]
 while True:
  status,detail=health()
  diff=time.monotonic()-t
  calls.append([round(diff,5),status,detail])
  if len(calls)==1 or len(calls)%36==0:log('poll',label=label,seconds=round(diff,3),last=calls[-1])
  if status==200 or diff>=180:break
  time.sleep(.075 if diff<12 else .65)
 (ev/(label+'-health.json')).write_text(json.dumps(calls))
 start=run('docker','inspect','-f','{{.State.StartedAt}}',app)
 assert st!=start
 ns=dt.datetime.fromisoformat(start[:26]+'+00:00').timestamp()
 log('startup',label=label,total=total,method=method,fromwall=wall,docker_started=start,cli_elapsed=round(launch,4),ready=status==200,seconds=round(diff,4),docker_seconds=round(diff+wall-ns,4),previous=calls[-2:-1],last=calls[-1])
 svc=run('docker','logs','--since',str(int(wall*1e6)/1e6),app,stderr=sp.STDOUT)
 (ev/(label+'-service.log')).write_text(svc)
 msgs=collections.Counter()
 for l in svc.splitlines():
  try:m=json.loads(l)
  except:continue
  if m.get('msg') not in ['request completed','incoming request']:msgs[m.get('msg')]+=1
 log('log',messages=dict(msgs.most_common(12)))
 if status!=200:return False
 snap(label+'-after',total)
 return True
if __name__=='__main__':
 target=int(sys.argv[2])
 for item in sys.argv[3:]:
  if item.startswith('load'):load(target,int(item[4:]))
  elif item=='verify':guard();snap('verified',target)
  else:
   assert item in ['stop','kill']
   if not restart(item,item,target):sys.exit(2)
