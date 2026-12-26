from live import *
def mark(name):
 return 'read up rest </proc/uptime; read stat </proc/$$/stat; stamp=$(date +%s%N); printf "%s %s %s %s %s\\n" "$stamp" "$up" "$SCHEDULER_IDEMPOTENCY_KEY" "$(hostname)" "$stat" >> /data/'+name
def ledger(name,stage):
 data=run('docker','exec',app,'sh','-c','if test -f /data/'+name+'; then cat /data/'+name+'; else echo ABSENT; fi')
 assert data
 rows=[]
 if data!='ABSENT':
  for r in data.splitlines():
   t,u,k,host,stat=r.split(' ',4)
   birth=int(stat.split()[21])
   rows.append(dict(us=int(t)//1000,up=float(u),key=k,tick=birth,age_ms=round(float(u)*1000-birth*10,1)))
 emit('file',stage=stage,name=name,rows=rows)
 (ev/(name+'-'+stage+'.txt')).write_text(data+'\n')
 return rows
def throttle(slow):
 cap=1 if slow else int(run("docker","info","--format","{{.NCPU}}"))
 for container in [db,app]:
  assert run('docker','inspect','-f','{{index .Config.Labels "com.docker.compose.project"}}',container)==pr
  run('docker','update','--cpus',str(cap),container)
  n=run('docker','inspect','-f','{{.HostConfig.NanoCpus}}',container)
  emit('cpu',container=container,n=n)
  assert int(n)==1000000000*cap
def post(name,interval=1):
 code,a=http('/schedules','POST',dict(name=name,intervalSeconds=interval,command=mark(name)))
 assert code==201,a
 return a
def drop(jobs):
 for j in jobs:
  assert http('/schedules/'+j['id'],'DELETE')[0]==200
  http('/schedules/'+j['id']+'/history')
def check(name,lo,hi,rows):
 hits=[r for r in rows if lo<=r['us']<hi]
 emit('interval',name=name,lo=lo,hi=hi,inside=hits)
 if hits:print('ALERT',name,hits,flush=True)
def reboot_db(c,h,key):
 run('docker','pause',app)
 try:
  print(dc('restart','db'))
  h.close();c.close()
  wait(lambda:sp.run(cmd(),cwd=tree,env=env,input=b'select 1;\n',capture_output=True).returncode==0,12)
  c=DB();h=DB()
  assert advisory(c)==[]
  lo=int(h.ask('select '+now+' from pg_advisory_lock('+key+')'))
  emit('db-reheld',acquired=lo)
  held(c,h)
 finally:run('docker','unpause',app)
 return c,h,lo
def direct(name,mode,lead):
 ready();st=state()
 c=DB();pid,key=own(c);h=queue(c,key)
 jobs=[post(name) for _ in range(5)]
 first=dt.datetime.fromisoformat(jobs[0]['nextDueAt'].replace('Z','+00:00')).timestamp()
 delay=first-int(c.ask('select '+now))/1e6-lead
 if delay>0:time.sleep(delay)
 lo=cut(c,h,pid)
 emit('relative',ms_before_due=round(1000*first-lo/1000,2))
 if mode=='kill':
  run('docker','kill',app);run('docker','start',app)
  assert state()!=st
 elif mode=='db':
  c,h,lo=reboot_db(c,h,key)
 for i in range(5):
  time.sleep(.65)
  http()
 held(c,h)
 r=ledger(name,'held')
 hi=release(c,h,key)
 check(name,lo,hi,r)
 ready()
 emit('owner-after',data=own(c),same=st==state())
 time.sleep(1.55)
 rows=ledger(name,'after')
 check(name,lo,hi,rows)
 drop(jobs);c.close()
 assert set(a['id'] for a in jobs)==set(z['key'].split('/')[0] for z in rows)
if __name__=='__main__':
 throttle(sys.argv[2]=='slow')
 for m in sys.argv[3:]:
  direct(sys.argv[1]+'-'+m,m,.06)
