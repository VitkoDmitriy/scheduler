"""Run only against a private, disposable PostgreSQL 17 container."""
from pathlib import Path
import subprocess, sys, secrets, re, time, json, datetime, os
root = Path(__file__).resolve().parent
os.chdir(root)
lock = Path('/private/tmp/claude-501/s/846267384818/scratchpad/arch/measuring.lock')
def log(*xs):
    print(*xs,flush=True)
def docker(*args,stdin='',limit=10):
    proc=subprocess.run(['docker',*args],text=True,input=stdin,capture_output=True,timeout=limit)
    if proc.stderr.strip():log(proc.stderr.strip())
    if proc.returncode:
        log(proc.stdout)
        proc.check_returncode()
    return proc.stdout.strip()
def run(*args,stdin=''):
    return docker('exec','-i',cid,*args,stdin=stdin,limit=25)
def sql(db,*seq):
    src='\n'.join((root/(f+'.sql')).read_text() if (f and f[0].islower()) else f for f in seq)
    data=run('psql','-XqAt','-U','postgres','-v','ON_ERROR_STOP=1','-v','s=4e049ad1-3d66-4093-ae01-bbfbd83ff992','-v','t=2026-01-01 00:00:00+00',db,stdin=src)
    log(data)
    return data
def trial():
    for _ in range(35):
        if run('sh','-c','test "$(cat /proc/1/comm)" = postgres && pg_isready -U postgres -q && echo ok || echo wait')=='ok':break
        time.sleep(.12)
    else: raise RuntimeError('Postgres not ready')
    run('createdb','-U','postgres','history')
    settings=sql('history',"SELECT version(),current_setting('block_size'),current_setting('fsync'),current_setting('synchronous_commit'),current_setting('shared_buffers');")
    assert 'PostgreSQL 17.' in settings
    sql('history','schema')
    lo=0
    for n in (1000,100000):
        log('ROWS',n)
        sql('history',f"\\set lo {lo}\n\\set n {n}\n\\set phase clean{n}",'fill','sizes')
        sql('history',f'\\set n {n}','probes')
        lo=n
    sql('history','\\set n 100000\n\\set phase tails','tails','sizes')
    check=sql('history','check')
    assert '100000|1|99999|199998|100000|100|1638400|' in check
    t=time.monotonic()
    run('pg_dump','-U','postgres','-Fc','-Z0','-f','/tmp/history.dump','history')
    log('DUMP',round(time.monotonic()-t,3),run('stat','-c','%s','/tmp/history.dump'))
    run('createdb','-U','postgres','restored')
    t=time.monotonic()
    run('pg_restore','--exit-on-error','-U','postgres','-d','restored','/tmp/history.dump')
    log('RESTORE',round(time.monotonic()-t,3))
    assert sql('restored','check')==check
    run('createdb','-U','postgres','churn')
    sql('churn','schema','churn','\\set phase open','sizes')
    sql('churn','updates','\\set phase updated','sizes')
    sql('churn','VACUUM (VERBOSE,ANALYZE) occ,attempt,gap;','\\set phase vacuum','sizes')
    sql('churn','VACUUM (FULL,ANALYZE) occ,attempt,gap;','\\set phase packed','sizes')
try:lock.mkdir()
except FileExistsError:sys.exit('busy, no measurement')
try:
    started=time.monotonic()
    name='architect-review-q10-storage-'+secrets.token_hex(5)
    image=docker('image','inspect','postgres:17-alpine','--format','{{.Id}}')
    log('START',datetime.datetime.now(datetime.timezone.utc).isoformat(),image,name)
    cid=docker('create','--name',name,'--network','none','--memory','512m','--memory-swap','512m','--pids-limit','128','--cpus','2','-e','POSTGRES_HOST_AUTH_METHOD=trust',image,'postgres','-c','listen_addresses=','-c','autovacuum=off','-c','statement_timeout=16000')
    assert re.fullmatch('[0-9a-f]{64}',cid)
    try:
        log('STARTED',docker('start',cid))
        try:trial()
        except Exception:
            log(docker('logs','--tail','10',cid)); raise
    finally:log('REMOVED',docker('rm','-fv',cid))
finally:
    lock.rmdir()
    log('SECONDS',round(time.monotonic()-started,3))
