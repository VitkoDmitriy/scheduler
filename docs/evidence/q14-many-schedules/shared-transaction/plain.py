from common import *
from parse import transactions
def dbtiming(on):
 for param in ('log_parameter_max_length','log_min_duration_statement'):
  arg='set '+param+' to 0' if on else 'reset '+param
  pg("select format('alter database %I "+arg+"',current_database()) \\gexec\n")
 assert pg("show log_parameter_max_length;show log_min_duration_statement;")==('0\n0' if on else '-1\n-1')
def quota(c,n):
 if cpus(c)==n:return
 if not n:
  run('docker','update','--cpus','0',c)
  if cpus(c)!=0:
   s.log('quota',note='zero did not reset, assigning maximum visible CPUs',c=c)
   n=int(run('docker','info','--format','{{.NCPU}}'))
 setcpu(c,n)
def run_trial(name,sc,pgcpu,limit):
 assert (root/'exact10000.dump').is_file() and 'readonly override gone' in (root/'subset.log').read_text()
 assert 'PLACES=8' in run('docker','inspect','-f','{{range .Config.Env}}{{println .}}{{end}}',s.app).splitlines()
 power('before')
 stopped()
 quota(db,0)
 restore(name)
 checks=facts()
 assert checks.startswith('29999|') and 0<int(checks.split('|')[4])<=int(checks.split('|')[5]),checks
 if name in ('utc','zones'):assert checks==('29999|'+('29999' if name=='utc' else '0')+'|1000|29999|8|8'),checks
 pg('analyze;')
 try:
  dbtiming(False)
  quota(s.app,sc);quota(db,pgcpu)
  s.log('configuration',cpu=cpus(s.app),database=cpus(db),facts=checks)
  power('start')
  start=time.time();t=time.monotonic()
  dc('start','scheduler')
  replies=[]
  while True:
   status,b=s.health()
   delta=time.monotonic()-t
   replies.append([round(delta,4),status,b[:130]])
   if status==200 or delta>=limit:break
   time.sleep(.075 if delta<8 else .3)
  s.log('observed',start=start,seconds=round(delta,4),status=status)
  (s.ev/'http.json').write_text(json.dumps(replies))
  power('end')
  dc('kill','scheduler')
  stopped()
  quota(db,0)
  getlogs(db,start);getlogs(s.app,start)
  txs=transactions((s.ev/'db.log').read_text())
  s.log('txs',records=txs,commits=[a['commit'] for a in txs if 'commit' in a],timeouts=(s.ev/'db.log').read_text().count('terminating connection due to transaction timeout'))
  s.log('after',facts=facts(),interrupted=pg("select count(*) from attempts where result='interrupted'"))
  assert not txs
 finally:
  quota(db,0);dbtiming(False)
if __name__=='__main__':
 run_trial(sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]))
