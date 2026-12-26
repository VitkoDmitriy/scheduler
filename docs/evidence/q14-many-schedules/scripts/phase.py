from capacity import *
from statistics import median
def psql(sql):
 return run(*psquery(),input=sql,stderr=sp.STDOUT)
def down():
 if getattr(s.slot,"conn",None):s.slot.conn.close();s.slot.conn=None
 if run('docker','inspect','-f','{{.State.Running}}',s.app)=='true':dc('stop','scheduler')
 assert run('docker','inspect','-f','{{.State.Running}}',s.app)=='false'
 assert run('docker','inspect','-f','{{index .Config.Labels "com.docker.compose.project"}}',db)==pr
 assert psql("select count(*) from schedules where state='active' and cron is not null and timezone<>'UTC';")=='29999'
def lock(pg):
 high=int(run('docker','info','--format','{{.NCPU}}'))
 setcpu(db,pg or high)
 try:
  timings=[]
  for i in range(4):
   st=time.time()
   out=psql("""begin;
\\timing on
\\o /dev/null
select from schedules order by id for update;
\\o
\\timing off
rollback;
""")
   s.log('sample-lock',pg=pg,reply=out,wall=st)
   timings.append(float(re.search(r'Time:\s+([0-9.]+) ms',out).group(1)))
  s.log('lock-only',pg=pg,first=timings[0],median=median(timings),values=timings)
 finally:setcpu(db,high)
def timing(on):
 for param in ['log_parameter_max_length','log_min_duration_statement']:
  value='set '+param+' to 0' if on else 'reset '+param
  psql("select format('alter database %I "+value+"',current_database()) \\gexec\n")
 s.log('database-logging',on=on,settings=psql("show log_parameter_max_length;show log_min_duration_statement;"))
def shift():
 down()
 rows=psql("with shifted as (update schedules set next_due_at=next_due_at+interval '1 minute' returning id) select count(*) from shifted;")
 assert rows=='29999';s.log('shifted',rows=rows)
def phase():
 s.guard();s.snap("previous-shift-check",29999)
 down()
 try:
  timing(True)
  for pg in [.25,.10]:
   for changed in [False,True]:

    label=sys.argv[1]+('-shift' if changed else '-base')+str(pg)
    s.ev=root/label;s.ev.mkdir()
    down()
    if changed:shift()
    measure(label,.25,pg,32,n=29999,stopped=True)
 finally:
  timing(False)
if __name__=='__main__':phase()
