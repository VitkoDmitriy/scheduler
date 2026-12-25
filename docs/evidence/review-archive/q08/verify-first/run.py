from pathlib import Path
import subprocess as sp,os,time,datetime,uuid,sys,json,signal
here=Path.cwd()
lock=Path('/private/tmp/claude-501/s/846267384818/scratchpad/arch/measuring.lock')
def run(tag,names,opt):
 pfx='architect-review-q08-57-'+uuid.uuid4().hex[:9]
 dest=here/'measured'/tag;dest.mkdir()
 args=['python3','-B','frozen/harness.py',str(dest),pfx,'--cases',*names,'--'+opt] if names else ['docker','run','--rm','--init','--name',pfx,'--memory','144m','--memory-swap','144m','--pids-limit','200','--cpus','1','--network','none','--cap-drop','ALL','--cap-add','SETUID','--cap-add','SETGID','--security-opt','no-new-privileges','-v',str(here/'duration')+':/x:ro','node:24-bookworm-slim','node','/x/clock.mjs',tag]
 (dest/'cmd.json').write_text(json.dumps(args))
 while True:
  try:lock.mkdir();break
  except FileExistsError:time.sleep(1)
 t=time.monotonic();status='error'
 try:
  print(datetime.datetime.now(datetime.timezone.utc),tag,'start',flush=True)
  with open(dest/'run.out','wb') as fo,open(dest/'run.err','wb') as fe:
   p=sp.Popen(args,env=dict(os.environ,PYTHONPATH=str(here),PYTHONDONTWRITEBYTECODE='1'),stdout=fo,stderr=fe,start_new_session=True)
   try:status=p.wait(225)
   except sp.TimeoutExpired:os.killpg(p.pid,signal.SIGTERM);p.wait(8);status='timeout'
 finally:
  try:
   for postfix in ('','-0','-1','-2','-db'):
    if sp.run(['docker','ps','-aq','--filter','name=^/'+pfx+postfix+'$'],stdout=sp.PIPE,timeout=4).stdout.strip():sp.run(['docker','rm','-fv',pfx+postfix],timeout=6)
   if sp.run(['docker','network','ls','-q','--filter','name=^'+pfx+'$'],stdout=sp.PIPE,timeout=4).stdout.strip():sp.run(['docker','network','rm',pfx],timeout=5)
  finally:lock.rmdir()
  print(datetime.datetime.now(datetime.timezone.utc),tag,status,round(time.monotonic()-t,1),flush=True)
  (dest/'status').write_text(str(status))
 if status!=0:print((dest/'run.err').read_text()[-400:],flush=True)
 if names and not all((dest/n/'record.json').exists() for n in names):raise RuntimeError('check evidence '+tag)
if __name__=='__main__':
 if 'duration' in sys.argv:
  for tag in ('normal','loaded'):run(tag,[],None)
 if 'pairs' in sys.argv:
  for i,n in enumerate(('PA','PB','PC','PD','PE1','PF')):
   for flag in (['record','no-record'] if i%2==0 else ['no-record','record']):
    run(n+'-'+flag,[n],flag)
 if 'extra' in sys.argv:
  for ids in [['R02','R07','F06'],['T02','E04'],['C05']]:
   run('-'.join(ids),ids,'record')
