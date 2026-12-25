"""Observer for one live history. No database queries from the observer."""
from pathlib import Path
import json,os,subprocess as sp,sys,time,urllib.request
here=Path(__file__).resolve().parent
work,prefix,mode=Path(sys.argv[1]),sys.argv[2],sys.argv[3]
db,app=prefix+'-db',prefix+'-node'
def docker(*args,timeout=10):
    return sp.check_output(['docker',*args],text=True,timeout=timeout).strip()
def wait_until(predicate,timeout,what):
    start=time.monotonic()
    while time.monotonic()-start<timeout:
        if predicate(): return
        time.sleep(.05)
    raise RuntimeError(what)
led=work/'ledger'
led.mkdir(mode=0o755)
for name in 'XY':
    (led/name).touch()
    (led/name).chmod(0o666)
limits=['--cpus','1','--memory','192m','--memory-swap','192m','--pids-limit','256']
common=['-d','--network',prefix,'--label','q08rec='+prefix,*limits]
docker('network','create','--label','q08rec='+prefix,prefix)
docker('run',*common,'--name',db,'-e','POSTGRES_PASSWORD','postgres:17-alpine')
wait_until(lambda:sp.run(['docker','exec',db,'pg_isready','-q','-h','127.0.0.1','-U','postgres'],timeout=4).returncode==0,20,'database unavailable')
epoch=int(time.time()+4)*1000
docker('run',*common,'--name',app,'--cap-drop','ALL','--cap-add','SETGID','--cap-add','SETUID',
       '--security-opt','no-new-privileges','-v',str(here/'app')+':/app:ro','-v',str(led)+':/ledger',
       '-p','127.0.0.1::3000','-e','PGHOST='+db,'-e','PGUSER=postgres','-e','PGPASSWORD',
       '-e','MODE='+mode,'-e','ANCHOR='+str(epoch),'node:24-bookworm-slim','node','/app/service.mjs')
now=lambda: round(time.time()*1000)-epoch
events=(work/'events.jsonl').open('x')
def emit(event,**k):
    print(json.dumps(dict(event=event,at=now(),**k)),file=events,flush=True)
def read():
    with urllib.request.urlopen(url,timeout=.7) as r:
        doc=json.load(r)
    assert doc['mode']==mode and doc['epoch']==epoch
    return doc
def connect(previous):
    global url
    url='http://'+docker('port',app,'3000').splitlines()[0]+'/'
    def probe():
        try: return read()
        except (TimeoutError,OSError,ValueError): return None
    start=time.monotonic()
    while time.monotonic()-start<6:
        snap=probe()
        if snap:
            assert snap['boot']!=previous
            emit('ready',boot=snap['boot'])
            return snap['boot']
        time.sleep(.025)
    raise RuntimeError('no HTTP readiness')
def bounce(old,kind):
    # One synchronous owner, no automatic restarts, no timers left behind.
    assert read()['boot']==old
    emit(kind,boot=old)
    assert docker('kill','-s','KILL',app)==app
    assert docker('wait',app)=='137'
    docker('start',app)
    return connect(old)

boot=connect(None)
assert now()<0
seen=set()
previous=None
while now()<37000:
    sent=now()
    h=read()
    if previous!=h:
        emit('public',sent=sent,history=h)
        previous=h
    for line in (led/'X').read_text().splitlines(keepends=True):
        if not line.endswith('\n') or not line.startswith('S '): continue
        tag,due,ts,key,utc,gen=line.split()
        if due in seen: continue
        seen.add(due)
        assert gen==boot
        delay=int(ts)+350-epoch-now()
        if delay>0: time.sleep(delay/1000)
        emit('target',due=int(due)-epoch,start=int(ts)-epoch,boot=gen)
        boot=bounce(boot,'crash')
    time.sleep(.04)
end=read()
emit('before',history=end)
boot=bounce(boot,'durability')
after=read()
emit('after',history=after)
assert end['items']==after['items']
print(mode,'verified durable history at',now(),'ms, injected kills',len(seen))
