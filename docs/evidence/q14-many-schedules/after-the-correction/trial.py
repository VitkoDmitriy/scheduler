from monitor import *
import gzip,http.client,tarfile
specs={'K1':(.25,0),'K2':(.25,0),'K3':(.25,0),'E':(.25,0),'A':(.25,0),'B':(.1,.1),'C1':(.25,0),'C2':(.25,0),'C3':(.25,0),'D':(0,0)}
sc,dcpu=specs[label];zones=label in ('A','B','E','K1','K2','K3')
def marker_check():
 with (ev/'markers.tar').open('wb') as f:sp.run(['docker','cp',app+':/data/.','-'],env=env,stdout=f,check=True)
 def records(f):
  with tarfile.open(f) as a:return {x.name:(x.uid,x.gid,x.mode,a.extractfile(x).read()) for x in a if x.isfile()}
 mark=records(ev/'markers.tar')
 assert mark==(records(data/'zones/data.tar') if zones else {}),len(mark)
 stamp('markers',count=len(mark))
def gethealth(timeout):
 c=http.client.HTTPConnection('127.0.0.1',port,timeout=timeout)
 try:
  c.request('GET','/healthz')
  r=c.getresponse()
  return r.status,r.read().decode()[:155]
 except Exception as e:return 0,str(e)
 finally:c.close()
def save_query(file,sql):
 with gzip.open(ev/file,'wt',compresslevel=1) as f:f.write(pg(sql)+'\n')
def collect():
 logs=run('docker','logs','--since',f'{start:.6f}',app,stderr=sp.STDOUT)
 (ev/'service.log').write_text(logs)
 raw=run('docker','logs','--since',f'{start:.6f}',db,stderr=sp.STDOUT)
 (ev/'db.log').write_text(raw+'\n')
 stamp('timeouts',server=raw.count('terminating connection due to transaction timeout'),service=logs.count('cannot record interruptions yet'))
 stamp('end',lives=pg('select id,began_at,seen_at from service_lives order by id;'),attempts=pg("select number,coalesce(result,'open'),count(*) from attempts group by 1,2 order by 1,2;"),states=pg("select state,strikes,interruptions,count(*) from schedules group by 1,2,3 order by 1,2,3;"))
def test():
 global start
 prev=nowid()
 stamp('original',lives=pg("select id,extract(epoch from began_at)*1000,extract(epoch from seen_at)*1000,is_stopping from service_lives order by id;"))
 save_query('pre.jsonl.gz','select row_to_json(s) from schedules s order by id;')
 save_query('initial-attempts.jsonl.gz','select row_to_json(a) from attempts a order by schedule_id;')
 if zones:
  pg("alter database scheduler set log_parameter_max_length=0;alter database scheduler set log_min_duration_statement=0;")
 settings=pg('show log_min_duration_statement;show log_statement;show log_duration;')
 stamp('logging',settings=settings)
 assert settings==('0\nnone\noff' if zones else '-1\nnone\noff')
 begin=lsn()
 cpu(app,sc);cpu(db,dcpu)
 stamp('cpu',service=sc,db=dcpu)
 p=watch(prev,92)
 power('start')
 start=time.time();t=time.monotonic();samples=[]
 stamp('launch',wall=start)
 try:
  dc('start','scheduler')
  while (left:=90-(time.monotonic()-t))>0:
   code,body=gethealth(min(1,left))
   delta=time.monotonic()-t
   samples.append([round(delta,5),code,body])
   if code==200 or delta>=90:break
   time.sleep(min(.065 if delta<12 else .16,90-delta))
  observed=time.monotonic()-t
  stamp('observation',seconds=round(observed,5),status=samples[-1][1],last=samples[-1][2],probes=len(samples))
 finally:
  if run('docker','inspect','-f','{{.State.Running}}',app)=='true':dc('kill','scheduler')
  power('end')
  (ev/'health.json').write_text(json.dumps(samples))
 if dcpu:cpu(db,int(run('docker','info','--format','{{.NCPU}}')))
 endwatch(p,"""select 'FENCE', (select count(*) from attempts where number>1), (select count(*) from attempts where result='interrupted'),(select count(*) from occurrences where outcome is not null);
\\echo ROWS
select row_to_json(s) from schedules s order by id;
\\echo ENDROWS""")
 records=(ev/'monitor.log').read_text()
 samples,rowdata=records.split('ROWS\n',1)
 rows=rowdata.split('ENDROWS')[0]
 with gzip.open(ev/'snapshot.jsonl.gz','wt',compresslevel=1) as f:f.write(rows)
 (ev/'samples.txt').write_text(samples)
 stamp('captured',n=rows.count('\n'),status=samples.splitlines()[-3:])
 collect()
 save_query('final.jsonl.gz','select row_to_json(s) from schedules s order by id;')
 save_query('final-attempts.jsonl.gz','select row_to_json(a) from attempts a order by schedule_id,number;')
 wal(begin)
 assert rows.count('\n')==29999
if __name__=='__main__':
 power('setup')
 setup(zones)
 try:
  marker_check()
  if label=='E':
   save_query('correct.jsonl.gz','select row_to_json(s) from schedules s order by id;')
   count=pg("with moved as (update schedules set next_due_at=next_due_at+interval '1 minute' returning id) select count(*) from moved;")
   stamp('shift',count=count)
   assert count=='29999'
   pg('analyze;')
  test()
 finally:
  clean()
