import os,subprocess as sp,socket,sys,json,re,time,pathlib
from pathlib import Path
root=Path(__file__).resolve().parent
pr=(root/'project').read_text().strip()
tree=root/pr
assert re.fullmatch('scheduler-qa-scale-[a-f0-9]{8}',pr)
env={k:v for k,v in os.environ.items() if not k.startswith(('COMPOSE_','SCHEDULER_'))}
env['COMPOSE_PROJECT_NAME']=pr
if not (root/'port').exists():
 with socket.socket() as s:
  s.bind(('127.0.0.1',0));(root/'port').write_text(str(s.getsockname()[1]))
env['SCHEDULER_PORT']=(root/'port').read_text()
def run(*c,**kw):return sp.check_output(c,cwd=tree,env=env,text=True,**kw).strip()
def dc(*c):return run('docker','compose',*c)
