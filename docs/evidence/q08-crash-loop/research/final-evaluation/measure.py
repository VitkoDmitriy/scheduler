import time,os,sys,subprocess as sp,datetime as dt,uuid,pathlib,shlex
from pathlib import Path
lock=Path(os.environ['lock']);base=Path.cwd()
A=Path(os.environ['ar'])/'q08/architect-review-q08-cases/app'
root=base/'fresh'
batch=[('record',x.split()) for x in ['PA PB PF','PD PE1 E04','PC C02 XC','A05 B04 F06','K04 H05 G03','M09 O02 T02','R07 D02 R02']]+[('no-record',[i]) for i in ['PA','PB','PC','PD','PE1','PF']]+[('probe',[])]
def note(*x):
 s=dt.datetime.now(dt.timezone.utc).isoformat()+' '+' '.join(map(str,x))
 print(s,flush=True)
 with (root/'log').open('a') as g: print(s,file=g)
def acquire():
 while True:
  try:lock.mkdir();return
  except FileExistsError:time.sleep(2)
def cli(cmd,path):
 with path.open('x') as log:
  r=sp.run(cmd,stdout=log,stderr=sp.STDOUT)
 return r.returncode
assert (A/'node_modules/pg').exists()
assert not (root/'log').exists()
acquire()
try:
 rc=cli(['docker','version'],root/'environment.log')
 note('docker version',rc)
finally:lock.rmdir()
if rc: sys.exit(rc)
for i,(mode,ids)in enumerate(batch):
 prefix='architect-review-q08-63-'+uuid.uuid4().hex[:9]
 cmd=([sys.executable,'-B','fresh/probe.py',str(base/'frozen'),str(A)] if mode=='probe' else
      [sys.executable,'-B','-u','frozen/harness.py',str(root/mode),prefix,'--cases',*ids,'--'+mode])
 acquire()
 try:
  start=time.monotonic()
  note('START',i,shlex.join(cmd))
  rc=cli(cmd,root/f'b{i:02}.log')
 finally:
  lock.rmdir()
 note('END',i,'rc',rc,'elapsed',round(time.monotonic()-start,2))
 for k in ids:
  p=root/mode/k
  if not(p/'record.json').exists():
   note('MISSING',k)
  else:
   rc=cli([sys.executable,'-B','frozen/check.py',str(p)],p/'evaluated.out')
   note(mode,k,rc,(p/'evaluated.out').read_text().splitlines()[-1])
 time.sleep(1)
