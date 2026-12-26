import os,subprocess as sp,socket,sys,json,re,time,pathlib
from pathlib import Path
root=Path(__file__).resolve().parent
pr=(root/'project').read_text().strip()
tree=root/pr
assert re.fullmatch('scheduler-qa-o8-[a-f0-9]{8}',pr)
env={k:v for k,v in os.environ.items() if not k.startswith(('COMPOSE_','SCHEDULER_'))}
env['COMPOSE_PROJECT_NAME']=pr
if not (root/'port').exists():
 with socket.socket() as s:
  s.bind(('127.0.0.1',0));(root/'port').write_text(str(s.getsockname()[1]))
env['SCHEDULER_PORT']=(root/'port').read_text()
def run(*c,**kw):return sp.check_output(c,cwd=tree,env=env,text=True,**kw).strip()
def dc(*c):return run('docker','compose',*c)
if __name__=='__main__':
 for kind in ['ps -aq','volume ls -q','network ls -q']:
  assert not run('docker',*kind.split(),'--filter','label=com.docker.compose.project='+pr)
 assert not run('docker','image','ls','-q',pr+'-scheduler')
 cfg=json.loads(dc('config','--format','json'))
 app=cfg['services']['scheduler']
 import urllib.parse
 u=urllib.parse.urlsplit(app['environment']['DATABASE_URL'])
 print('origin',u.hostname,u.port, 'command',app.get('command'), 'port',env['SCHEDULER_PORT'],flush=True)
 print(dc('build','scheduler'))
 print(dc('up','-d','db'))
 print(dc('exec','-T','db','sh','-c','date +%s%N; cat /proc/uptime'))
 print(run('docker','run','--rm','--network','none','--entrypoint','sh',pr+'-scheduler','-c','date +%s%N; cat /proc/uptime; node -v; which bash || true; id; head -c 260 /proc/$$/stat'))
