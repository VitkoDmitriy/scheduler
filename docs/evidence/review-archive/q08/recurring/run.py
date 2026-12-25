"""One locked, time-limited measurement. Never reuses a result directory."""
import sys,os,uuid,subprocess as sp,time,json,signal
from pathlib import Path
here=Path(__file__).resolve().parent
lock,mode,run=Path(sys.argv[1]),sys.argv[2],sys.argv[3]
assert lock.name=='measuring.lock' and mode in ('immediate','wrong','witness')
assert run.isalnum() and here.name.startswith('architect-review-q08-')
prefix='architect-review-q08-'+uuid.uuid4().hex[:12]
out=here/(mode+'-'+run)
out.mkdir()
def objects(*cmd):
    return sp.check_output(['docker',*cmd,'--filter','label=q08rec='+prefix],text=True,timeout=6).split()
assert not objects('ps','-aq') and not objects('network','ls','-q')
while True:
    try:
        lock.mkdir()
        break
    except FileExistsError: time.sleep(2)
begin=time.monotonic()
rc=1
clean=False
try:
    print(mode,prefix,time.strftime('%FT%TZ',time.gmtime()),flush=True)
    transient=uuid.uuid4().hex
    with (out/'stdout.txt').open('x') as stdout,(out/'stderr.txt').open('x') as stderr:
        task=sp.Popen([sys.executable,'-B',str(here/'trial.py'),str(out),prefix,mode],
            env=dict(os.environ,PGPASSWORD=transient,POSTGRES_PASSWORD=transient),
            start_new_session=True,stdout=stdout,stderr=stderr)
        try: rc=task.wait(timeout=85)
        except sp.TimeoutExpired:
            os.killpg(task.pid,signal.SIGKILL)
            task.wait(timeout=4)
            rc=124
finally:
    try:
        ids=objects('ps','-aq')
        if ids: sp.run(['docker','rm','-fv',*ids],check=True,timeout=15,stdout=sp.DEVNULL)
        nets=objects('network','ls','-q')
        if nets: sp.run(['docker','network','rm',*nets],check=True,timeout=8,stdout=sp.DEVNULL)
        clean=not objects('ps','-aq') and not objects('network','ls','-q')
        assert clean
    finally:
        lock.rmdir()
        meta=dict(prefix=prefix,mode=mode,seconds=round(time.monotonic()-begin,2),exit=rc,cleanup=clean)
        (out/'meta.json').write_text(json.dumps(meta)+'\n')
        print(meta,flush=True)
sys.exit(rc)
