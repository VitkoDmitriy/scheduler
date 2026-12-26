from pathlib import Path
import os,subprocess as sp,hashlib,datetime as dt,sys,time,re,json,socket
here=Path(__file__).resolve().parent
data=here.parent/'round15'
prefix=(here/'project').read_text().strip()
assert prefix=='scheduler-qa-recovery-484a47a6'
version=sys.argv[1]
assert re.fullmatch('before|after[a-z0-9]*',version)
tag=prefix+':'+version
tree=here/prefix
label=sys.argv[2] if len(sys.argv)>2 else 'build'
assert label in ['build','preflight','A','B','C1','C2','C3','D','E','K1','K2','K3']
pr=prefix+'-'+version+'-'+('kills' if label.startswith('K') else label.lower())
ev=here/version/label
ev.mkdir(parents=True)
env={k:v for k,v in os.environ.items() if not k.startswith(('COMPOSE_','SCHEDULER_'))}
env['COMPOSE_PROJECT_NAME']=pr
with socket.socket() as sock:
 sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
env['SCHEDULER_PORT']=str(port)
app=pr+'-scheduler-1';db=pr+'-db-1'
def run(*args,**kw):return sp.check_output(args,cwd=tree,env=env,text=True,**kw).strip()
def stamp(tag,**d):
 line={'at':time.time(),'tag':tag,**d}
 print(tag,str(d)[:390],flush=True)
 with (ev/'trace.jsonl').open('a') as f:print(json.dumps(line),file=f)
def power(label):
 stamp('power',when=label,status=re.sub(r'\(id=\d+\)','',run('pmset','-g','batt')))
def dc(*args):return run('docker','compose','-f','compose.yaml','-f',str(ev/'image.yaml'),*args)
def check(c):
 assert c in [app,db] and run('docker','inspect','-f','{{index .Config.Labels "com.docker.compose.project"}}',c)==pr
def psqlcmd():
 return ['docker','exec','-i',db,'sh','-c','exec psql -XqAt -U "$POSTGRES_USER" -d "$POSTGRES_DB" -v ON_ERROR_STOP=1']
def pg(query):return run(*psqlcmd(),input=query)
def cpu(c,v):
 check(c)
 if v:run('docker','update','--cpus',str(v),c)
 result=int(run('docker','inspect','-f','{{.HostConfig.NanoCpus}}',c))/1e9
 assert result==v,(c,v,result)
def hashcheck(p):
 file=data/p
 expected=dict((k,v) for v,k in (x.split() for x in (data/'dumps.sha256').read_text().splitlines()))
 digest=hashlib.sha256(file.read_bytes()).hexdigest()
 assert digest==expected[p]
 stamp('file',path=p,sha256=digest)
 return file
def clean():
 for k in ['data','database']:
  assert run('docker','volume','inspect','-f','{{index .Labels "com.docker.compose.project"}}',pr+'_'+k)==pr
 check(app);check(db)
 assert run('docker','inspect','-f','{{.State.Running}}',app)=='false'
 print(dc('down','--volumes'))
 for kind in ['ps -aq','volume ls -q','network ls -q']:
  assert not run('docker',*kind.split(),'--filter','label=com.docker.compose.project='+pr)
 stamp('removed',project=pr)
def setup(zones):
 for kind in ['ps -aq','volume ls -q','network ls -q']:
  assert not run('docker',*kind.split(),'--filter','label=com.docker.compose.project='+pr)
 for key in ['data','database']:
  assert not run('docker','volume','ls','-q','--filter','name=^'+pr+'_'+key+'$')
 image=(here/version/'build'/'id').read_text()
 assert run('docker','image','inspect','-f','{{.Id}}',tag)==image
 (ev/'image.yaml').write_text('services:\n  scheduler:\n    image: '+tag+'\n')
 stamp('setup',project=pr,port=port,image=image)
 print(dc('up','-d','--no-build','db'));print(dc('create','--no-build','scheduler'))
 check(db);check(app)
 assert run('docker','inspect','-f','{{.Image}}',app)==image
 assert run('docker','inspect','-f','{{.State.Status}}',app)=='created'
 for i in range(100):
  if sp.call(['docker','exec',db,'sh','-c','pg_isready -h 127.0.0.1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"'],stdout=sp.DEVNULL,stderr=sp.DEVNULL)==0:break
  time.sleep(.15)
 else:raise RuntimeError('database did not start')
 file=hashcheck('zones/zones.dump' if zones else 'maximum/openfinal.dump')
 with file.open('rb') as f:
  sp.run(['docker','exec','-i',db,'sh','-c','exec pg_restore -e -U "$POSTGRES_USER" -d "$POSTGRES_DB"'],cwd=tree,env=env,stdin=f,check=True)
 if zones:
  with hashcheck('zones/data.tar').open('rb') as f:
   sp.run(['docker','cp','-a','-',app+':/data/'],env=env,stdin=f,check=True)
 pg('analyze;')
 verify=pg("select count(*), count(*) filter(where timezone='UTC'),count(*) filter(where next_due_at<now()),count(*) filter(where state='active'), (select count(*) from attempts where result is null), (select count(*) from occurrences where outcome is null) from schedules;")
 stamp('verified',facts=verify,defaults=pg('show log_statement; show log_min_duration_statement;show log_duration;show server_version;'))
 assert verify==('29999|0|1000|29999|8|8' if zones else '29999|29999|0|29999|29999|29999')
