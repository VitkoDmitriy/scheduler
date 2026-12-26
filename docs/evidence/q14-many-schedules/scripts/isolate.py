from phase import *
down()
shift()
high=int(run('docker','info','--format','{{.NCPU}}'))
try:
 timing(True)
 setcpu(db,.1);setcpu(s.app,.25)
 wall=time.time()
 dc('start','scheduler')
 st=run('docker','inspect','-f','{{.State.StartedAt}}',s.app)
 s.log('start',wall=wall,started=st,pg=cpus(db),cpu=cpus(s.app),target=29999,method='stop')
 for stage,sc,pg,limit in [('both',.25,.1,29),('service-only',high,.1,42),('full',high,high,20)]:
  if stage=='service-only':setcpu(s.app,high)
  if stage=='full':setcpu(db,high)
  t=time.monotonic()
  s.log('stage',label=stage,wall=time.time(),pg=cpus(db),cpu=cpus(s.app))
  samples=[]
  while time.monotonic()-t<limit:
   code,body=s.health();samples.append([time.monotonic()-t,code,body])
   if code==200:break
   time.sleep(.35)
  (s.ev/(stage+'-health.json')).write_text(json.dumps(samples))
  s.log('result',stage=stage,status=code,took=time.monotonic()-t)
  if code==200:break
 assert run('docker','inspect','-f','{{.State.StartedAt}}',s.app)==st
 getlogs(db,wall);getlogs(s.app,wall)
finally:
 setcpu(db,high);setcpu(s.app,high);timing(False)
assert code==200
s.snap('after',29999)
