from common import *
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
import math
n=29999
base=29999-n
def snaplive(label):
 file=root/(label+'.dump')
 with file.open('xb') as f:
  sp.run(['docker','exec',db,'sh','-c','exec pg_dump -Fc -U "$POSTGRES_USER" -d "$POSTGRES_DB"'],cwd=tree,env=env,stdout=f,check=True)
 s.log('live-dump',label=label,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),after=facts())
def runload():
 ownership();power('prep');s.guard()
 mount=dc('exec','-T','scheduler','sh','-ec','test "$TMPDIR" = /qa-output; grep /qa-output /proc/mounts')
 assert ' ro,' in mount,mount
 s.load(base,1000)
 target=math.ceil((time.time()+55)/60)*60
 d=datetime.fromtimestamp(target,timezone.utc)
 due=d.isoformat(timespec='milliseconds').replace('+00:00','Z')
 s.log('batch',due=due,n=n)
 ids=[]
 for a in range(0,n,1000):
  rows=[dict(name=f'many{i}',command='echo "$SCHEDULER_IDEMPOTENCY_KEY" >> /data/m$'+'{SCHEDULER_IDEMPOTENCY_KEY%/*}',timezone='UTC',cron=f'{d.minute} {d.hour} {d.day} {d.month} *') for i in range(a,min(a+1000,n))]
  payload=json.dumps(dict(version=1,schedules=rows),separators=(',',':')).encode()
  (s.ev/f'{a}.in').write_bytes(payload)
  code,out=s.req('/import','POST',payload,pr+'-many-'+str(a))
  assert code==201,out[:100]
  ids+=json.loads(out)['ids']
 (s.ev/'batch.json').write_text(json.dumps(ids))
 def resume(i):
  code,data=s.req('/schedules/'+i+'/resume','POST')
  if code!=200 or json.loads(data)['nextDueAt']!=due:return [code,data[:120]]
 with ThreadPoolExecutor(max_workers=10) as p:
  errors=[i for i in p.map(resume,ids) if i]
  assert not errors,errors[:1]
 s.log('before',facts=facts(),remaining=target-time.time())
 time.sleep(max(0,target-time.time()))
 levels=[10000]
 last=0;progress=time.time();prev=0
 while time.time()-target<310:
  count=int(pg("select count(*) from attempts where result is null;"))
  if time.time()-last>=4:
   s.log('count',pending=count,elapsed=time.time()-target);last=time.time()
  if count>prev:progress=time.time();prev=count
  if count==n or time.time()-progress>40:break
  if levels and count>=levels[0]:
   k=levels.pop(0);s.log('crossed',level=k,pending=count);snaplive('open'+str(k))
  time.sleep(.6)
 s.log('during',facts=facts())
 marks=dc('exec','-T','scheduler','sh','-ec','find /data -name "m*" -type f | wc -l')
 s.log('markers',number=marks)
 dc('kill','scheduler')
 stopped()
 dump('openfinal')
 getlogs(s.app,target-1)
 power('killed')
 assert marks=='0'
if __name__=='__main__':runload()
