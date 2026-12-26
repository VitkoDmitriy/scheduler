from relay import *
def attempt(c,j):
 return c.ask("select coalesce((select due_at::text from attempts where schedule_id='"+j['id']+"' limit 1),'none')")
def staged(c,g,j,name):
 g.do('arm')
 end=time.monotonic()+4
 while time.monotonic()<end:
  if g.do('status')['waiting']:
   time.sleep(.008)
   a=attempt(c,j)
   if a!='none':
    emit('staged',due=a,id=j['id'],db_us=c.ask('select '+now))
    assert not ledger(name,'staged')
    return a
   g.do('flush')
  time.sleep(.01)
 raise TimeoutError('No staged attempt')
def scenario(g,name,mode,lag):
 ready();st=state();c=DB();pid,key=own(c)
 h=queue(c,key);j=post(name)
 port=c.ask('select client_port from pg_stat_activity where pid='+pid)
 try:
  a=staged(c,g,j,name)
  if mode.startswith('silent'):
   assert int(port) in g.do('delay '+port)['delay']
  lo=cut(c,h,pid)
  if mode=='kill':
   run('docker','kill',app);run('docker','start',app)
   assert st!=state()
  elif mode=='db':
   c,h,lo=reboot_db(c,h,key)
  if lag>0:
   time.sleep(min(.25,lag));http()
   time.sleep(max(0,lag-.25))
  g.do('open')
  for i in range(4):
   time.sleep(.17 if i==0 else .65)
   http()
   if i in [0,3]:
    r=ledger(name,'seen'+str(i))
    held(c,h)
    if r:
     emit('ALERT',name=name,since=lo,rows=r);break
  g.do('reset')
  hi=release(c,h,key);h=None
  check(name,lo,hi,r)
  monitor(c,key);ready()
  emit('owner-after',data=own(c),same=st==state())
  time.sleep(.85)
  rows=ledger(name,'after')
  check(name,lo,hi,rows)
  assert rows
 finally:
  g.do('reset')
  if h is not None:
   try:h.close()
   except Exception:pass
  c.close()
  ready();drop([j])
 return not r
if __name__=='__main__':
 throttle(sys.argv[2]=='slow')
 g=G()
 try:
  for i,t in enumerate(sys.argv[3:]):
   m,delta=t.split(':')
   if not scenario(g,sys.argv[1]+'-'+m+str(i),m,float(delta)):break
 finally:g.close()
