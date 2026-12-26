from capacity import *
import hashlib
def power(key):
 p=run('pmset','-g','batt')
 s.log('power',where=key,power=re.sub(r'\(id=\d+\)','',p))
def ownership():
 assert pr=='scheduler-qa-scale-e1f55e4c'
 for c in (db,s.app):
  assert run('docker','inspect','-f','{{index .Config.Labels "com.docker.compose.project"}}',c)==pr
def stopped():
 ownership()
 assert run('docker','inspect','-f','{{.State.Running}}',s.app)=='false'
def pg(sql):
 return run(*psquery(),input=sql)
def facts():
 return pg("select count(*), count(*) filter(where timezone='UTC'),count(*) filter(where next_due_at<now()),count(*) filter(where state='active'), (select count(*) from attempts where result is null), (select count(*) from occurrences where outcome is null) from schedules;")
def dump(name):
 stopped()
 file=root/(name+'.dump')
 with file.open('xb') as f:
  sp.run(['docker','exec',db,'sh','-c','exec pg_dump -Fc -U "$POSTGRES_USER" -d "$POSTGRES_DB"'],cwd=tree,env=env,stdout=f,check=True)
 s.log('dump',name=name,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),facts=facts())
def restore(name):
 stopped()
 file=root/(name+'.dump')
 with file.open('rb') as f:
  sp.run(['docker','exec','-i',db,'sh','-c','exec pg_restore -e --clean --if-exists -U "$POSTGRES_USER" -d "$POSTGRES_DB"'],cwd=tree,env=env,stdin=f,check=True)
 s.log('restored',name=name,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),facts=facts())
