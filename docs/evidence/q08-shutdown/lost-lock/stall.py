from gap import *
def stall(g,name,mode,hold):
 ready();starttime=state();c=DB();pid,key=own(c)
 h=queue(c,key);j=post(name)
 try:
  a=staged(c,g,j,name)
  # App is suspended, inside its own VM container only. Queue the reply to a committed decision.
  run('docker','pause',app)
  try:
   if mode=='ackfirst':
    g.do('open');time.sleep(.045)
   lo=cut(c,h,pid)
   if mode=='cutfirst':
    time.sleep(.045);g.do('open')
   time.sleep(hold)
   held(c,h)
  finally:
   emit('thaw-request',db_us=c.ask('select '+now))
   run('docker','unpause',app)
  emit('thawed',db_us=c.ask('select '+now))
  for i in range(5):
   time.sleep(.2 if i==0 else .52)
   http()
   if i in (0,4):
    r=ledger(name,'seen'+str(i));held(c,h)
    if r:
     emit('ALERT',name=name,since=lo,rows=r);break
  hi=release(c,h,key);h=None
  check(name,lo,hi,r)
  monitor(c,key);ready();emit('owner-after',data=own(c),same=state()==starttime)
  time.sleep(.95);rows=ledger(name,'after')
  check(name,lo,hi,rows)
  assert rows
 finally:
  g.do('reset')
  if h is not None:
   try:h.close()
   except Exception:pass
  c.close();ready();drop([j])
 return not r
if __name__=='__main__':
 throttle(sys.argv[2]=='slow')
 g=G()
 try:
  for i,t in enumerate(sys.argv[3:]):
   m,delta=t.split(':')
   if not stall(g,sys.argv[1]+'-'+m+str(i),m,float(delta)):break
 finally:g.close()
