"""Unprotected Q07. One fixed resource envelope. Never run a protection candidate."""
import json, sys, time, os, signal, uuid, shutil, subprocess as sp
from pathlib import Path
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
WORK, LOCK = [Path(x).resolve() for x in sys.argv[1:]]
assert LOCK.name == 'measuring.lock' and WORK.name.startswith('architect-review-q08-')
assert (WORK/'app/node_modules/pg').is_dir() and (WORK/'app/engine.mjs').is_file()
PREFIX = 'architect-review-q08-' + uuid.uuid4().hex[:10]
LABEL = 'architect-review-q08.run=' + PREFIX
NODE, PG = 'node:24-bookworm-slim', 'postgres:17-alpine'
LEDGER = WORK/PREFIX
LEDGER.mkdir()
LEDGER.chmod(0o777)
clock = time.monotonic
def emit(kind, **fields):
    print(json.dumps(dict(kind=kind, **fields), separators=(',', ':')), flush=True)
def docker(*args, timeout=8):
    result = sp.run(['docker', *args], capture_output=True, text=True, timeout=timeout)
    if result.returncode: raise RuntimeError(result.stderr.strip()[:800])
    return result.stdout.strip()
def state(container):
    return json.loads(docker('inspect', '-f', '{{json .State}}',container))
def http(path, post=False):
    with urlopen(Request(base+path, method='POST' if post else 'GET'),timeout=.55) as r:
        assert r.status==200
        return json.loads(r.read() or b'{}')
def await_http(sec):
    end=clock()+sec
    while clock()<end:
        try: return http('/')
        except OSError: time.sleep(.08)
    raise RuntimeError('service not reachable')
def records():
    return {k:(LEDGER/k).read_text().splitlines() for k in ['report','report-env','quick','medium']}
def port():
    return 'http://' + docker('port',app,'3000/tcp').splitlines()[0]
def allocate(name, pids, cpu, *args):
    return docker('create','--pull=never','--label',LABEL,'--network',PREFIX,'--name',PREFIX+name,
                  '--memory','192m','--memory-swap','192m','--pids-limit',str(pids),'--cpus',str(cpu),*args)
def stop(*_):
    raise TimeoutError('laboratory time limit')
def cleanup():
    ids=docker('ps','-aq','--no-trunc','--filter','label='+LABEL,timeout=4).split()
    if ids: docker('rm','-fv',*ids,timeout=10)
    networks=docker('network','ls','-q','--filter','label='+LABEL,timeout=4).split()
    if networks: docker('network','rm',*networks,timeout=6)
    assert not docker('ps','-aq','--filter','label='+LABEL,timeout=4)
    assert not docker('network','ls','-q','--filter','label='+LABEL,timeout=4)
    emit('cleaned', prefix=PREFIX)
def worker(name, delay):
    return 'sleep '+str(delay)+'; echo "E $(date +%s%3N) 0" >> /ledger/'+name
def start_events(c):
    lines=docker('events','--since',str(started),'--until',str(int(time.time())+1),
                 '--filter','container='+c,'--filter','type=container',
                 '--format','{{.Action}} {{.TimeNano}}',timeout=5).splitlines()
    return [line for line in lines if line.split()[0] in ('oom','die','kill','start','stop')]
def start_keys(log):
    return [line.split()[3:] for line in log if line.startswith('S ')]
# Data generated before acquiring the measurement lock. One deterministic data file per kind.
users=''.join('user-%06d\n'%i for i in range(160000))
(LEDGER/'users').write_text(users)
(LEDGER/'events').write_text(users*4)
for k in ('users','events'): (LEDGER/k).chmod(0o644)
for name in ['report','report-env','medium','quick']:
    (LEDGER/name).touch()
    (LEDGER/name).chmod(0o666)
commands={'report':(HERE/'report.sh').read_text(), 'medium':worker('medium',2), 'quick':worker('quick',0.2)}
try: LOCK.mkdir()
except FileExistsError:
    print('Another measurement is in progress', file=sys.stderr)
    sys.exit(75)
try:
    start=clock()
    signal.signal(signal.SIGALRM,stop)
    signal.signal(signal.SIGTERM,stop)
    signal.alarm(180)
    emit('setup',prefix=PREFIX, docker=docker('version','--format','{{.Server.Version}}'),
         platform=docker('info','--format','{{.KernelVersion}} {{.CgroupVersion}} {{.OperatingSystem}}'),
         images=docker('image','inspect',NODE,PG,'--format','{{json .RepoDigests}}'))
    docker('network','create','--label',LABEL,PREFIX)
    db=allocate('-db',128,1,'-e','POSTGRES_HOST_AUTH_METHOD=trust',PG,'-c','shared_buffers=32MB')
    docker('start',db)
    for i in range(30):
        try:
            docker('exec',db,'pg_isready','-h','127.0.0.1','-U','postgres',timeout=3)
            break
        except RuntimeError: time.sleep(.2)
    else: raise RuntimeError('Postgres unavailable')
    anchor=int(time.time()*1000)+3500
    app=allocate('-app',4196,1.5,'--init','--cap-drop','ALL','--cap-add','SETUID','--cap-add','SETGID',
                 '--security-opt','no-new-privileges','-v',str(WORK/'app')+':/app:ro','-v',str(LEDGER)+':/ledger',
                 '-p','127.0.0.1::3000','-e','COMMANDS='+json.dumps(commands),'-e','SLOTS=8','-e','PROCESSES=512',
                 '-e','LIMIT=3600000','-e','PERIOD=3000','-e','RETRIES=0','-e','ANCHOR='+str(anchor),
                 '-e','DB=postgres://postgres@'+PREFIX+'-db/postgres',NODE,'node','/app/engine.mjs')
    emit('anchor',due=anchor,pg=docker('exec',db,'postgres','--version'))
    started=int(time.time())-1
    faults=0
    # No injected faults. Keep the same input for at most three spontaneous exits.
    for attempt in range(1,4):
        docker('start',app)
        base=port()
        ready=await_http(5)
        if attempt==1:
            emit('versions', node=docker('exec',app,'node','-v'),init=docker('exec',app,'cat','/proc/1/comm'),
                 pgLib=json.loads((WORK/'app/node_modules/pg/package.json').read_text())['version'])
            for k in commands: http('/'+k+'/create',True)
            assert time.time()*1000 < anchor, 'first due time passed during setup'
        until=clock()+15
        seen,unavailable={},0
        while clock()<until:
            try:
                seen={k:[(a['state'],a['due']-anchor) for a in http('/'+k)['attempts']] for k in commands}
            except (OSError,ValueError):
                unavailable+=1
                if not state(app)['Running']: break
            time.sleep(.1)
        s=state(app)
        emit('generation',number=attempt, last_public=seen,unavailable=unavailable,
             status={k:s[k] for k in ['Running','OOMKilled','ExitCode','StartedAt','FinishedAt']},
             ledger=records(), process=docker('logs','--tail','5',app)[:500])
        if s['Running'] or not s['OOMKilled'] or s['ExitCode']!=137: break
        faults+=1
    emit('events', observations=start_events(app))
    if faults!=3:
        raise RuntimeError('hypothesis not established for three restarts')
    # Only change the input. Same engine, command, event data, limits and database.
    (LEDGER/'users').write_text(''.join(users.splitlines(True)[:1000]))
    repaired=clock()
    docker('start',app)
    base=port()
    await_http(6)
    until=clock()+18
    while clock()<until:
        h={k:http('/'+k) for k in commands}
        if all(any(a['state']=='success' and a['due']==anchor for a in v['attempts']) for v in h.values()): break
        time.sleep(.1)
    t=round(clock()-repaired,3)
    ledger=records()
    emit('after_input_change',seconds_to_observation=t,history=h,ledger=ledger,events=start_events(app))
    original=[a for a in h['report']['attempts'] if a['due']==anchor]
    assert [a['state'] for a in original]==['interrupted']*3+['success']
    keys=start_keys(ledger['report'])
    assert len(keys)>=4 and len(set(tuple(p) for p in keys[:4]))==1
    assert keys[0][0]=='report/'+keys[0][1]
    assert all(int((LEDGER/('count-4-%d'%j)).read_text())==4000 for j in range(1,25))
    assert all(any(a['state']=='success' and a['due']==anchor for a in v['attempts']) for v in h.values())
    emit('result',spontaneous_exits=faults, report_states=[a['state'] for a in original],
         original_key=keys[0],records_per_shard=4000,elapsed=round(clock()-start,2))
finally:
    signal.alarm(0)
    try: cleanup()
    finally: LOCK.rmdir()
