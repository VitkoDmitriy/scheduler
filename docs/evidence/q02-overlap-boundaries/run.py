# Q02 evidence: which processes survive when the service is killed? Usage: python3 run.py <empty work dir> <name prefix>
# The "service" only starts a command. The command starts a detached helper (own session) that writes a line every 0.1 s.
import json, os, subprocess as sp, sys, threading, time
W = os.path.abspath(sys.argv[1]); P = sys.argv[2]; IMG = 'node:24-bookworm-slim'; owned = []; out = {}
SVC = '''const {spawn}=require('child_process'),fs=require('fs');fs.writeFileSync('/l/pid',''+process.pid);
const own=process.pid===1||(process.ppid===1&&['docker-init','tini'].includes(fs.readFileSync('/proc/1/comm','utf8').trim()));const others=fs.readdirSync('/proc').filter(p=>/^[0-9]+$/.test(p)&&+p!==1&&+p!==process.pid).length;fs.writeFileSync('/l/check',(own?'runs':'refuses')+'/'+(own&&!others?'runs':'refuses'));
spawn('sh',['-c',process.env.CMD],{stdio:'ignore',env:{...process.env,MARK:'m1'}}).on('exit',()=>{if(!process.env.CLEAN)return;const t=Date.now();let k=0;
for(const p of fs.readdirSync('/proc'))if(/^[0-9]+$/.test(p)&&+p!==process.pid)try{if(fs.readFileSync('/proc/'+p+'/environ','latin1').split('\\0').includes('MARK=m1')){process.kill(+p,'SIGKILL');k++}}catch{}
const orphans=()=>fs.readdirSync('/proc').filter(p=>{try{return /^[0-9]+$/.test(p)&&+p!==process.pid&&/\\) [^Z] 1 /.test(fs.readFileSync('/proc/'+p+'/stat','utf8'))}catch{return false}}).length;setTimeout(()=>fs.writeFileSync('/l/cleaned',String(orphans())),200)});setInterval(()=>{},1000)'''
TICK = '''id=$(cat /proc/sys/kernel/random/uuid); export id; setsid sh -c 'while :; do echo "$id $(date +%s%3N)" >> /l/ticks; sleep 0.1; done' & sleep 60'''
ORPH = '''for i in 1 2 3 4 5; do sh -c 'sleep 0.3 & exit 0'; done; sleep 60'''
def sh(*a, ok=True):
    r = sp.run(a, capture_output=True, text=True, timeout=60)
    if ok and r.returncode: raise RuntimeError(f'{a}: {r.stderr}')
    return r.stdout.strip()
def ticks(d):
    try: return [(l.split()[0], int(l.split()[1])) for l in open(d + '/ticks') if l.endswith('\n')]
    except FileNotFoundError: return []
def start(n, *opt, cmd=TICK, entry=None):
    d = f'{W}/{n}'; os.makedirs(d); open(d + '/s.js', 'w').write(SVC); c = f'{P}-{n}'
    sh('docker', 'run', '-d', '--name', c, *opt, '-e', 'CMD=' + cmd, '-v', d + ':/l', IMG, *(entry or ['node', '/l/s.js'])); owned.append(c); return c, d
def survivors(d, wait=1.5):
    n = len(ticks(d)); time.sleep(wait); return len(ticks(d)) - n
def alive(d):
    end = time.time() + 15
    while len(ticks(d)) < 3 and time.time() < end: time.sleep(.05)
    assert len(ticks(d)) >= 3
def case(f):
    try: out[f.__name__] = f()
    except Exception as e: out[f.__name__] = 'ERROR ' + str(e)[:300]
def main_process():
    c, d = start('main'); alive(d); sh('docker', 'kill', '-s', 'KILL', c)
    while sh('docker', 'inspect', '-f', '{{.State.Running}}', c) == 'true': pass
    return f'service is process 1, SIGKILL from outside: {survivors(d)} lines after the container stopped'
def kill_from_inside():
    c, d = start('inside'); alive(d); sh('docker', 'exec', c, 'sh', '-c', 'kill -9 1', ok=False); time.sleep(.5)
    return f"service is process 1, 'kill -9 1' from inside: container running={sh('docker', 'inspect', '-f', '{{.State.Running}}', c)}"
def docker_init():
    c, d = start('init', '--init'); alive(d); sh('docker', 'exec', c, 'sh', '-c', 'kill -9 $(cat /l/pid)'); time.sleep(.5)
    return f"docker-init is process 1, service killed: container running={sh('docker', 'inspect', '-f', '{{.State.Running}}', c)}, {survivors(d)} lines afterwards"
def supervisor():
    c, d = start('sup', entry=['sh', '-c', 'while :; do node /l/s.js; sleep 1; done']); alive(d)
    first = ticks(d)[0][0]; sh('docker', 'exec', c, 'sh', '-c', 'kill -9 $(cat /l/pid)'); time.sleep(3)
    t = ticks(d); new = [x[1] for x in t if x[0] != first]
    return f'a shell loop is process 1, service killed: {sum(1 for x in t if x[0] == first and new and x[1] > new[0])} lines from the OLD command after the new one started'
def recreate():
    d = f'{W}/compose'; os.makedirs(d); open(d + '/s.js', 'w').write(SVC); f = d + '/compose.json'
    json.dump({'services': {'app': {'image': IMG, 'command': ['node', '/l/s.js'], 'environment': {'CMD': TICK.replace('$', '$$')}, 'volumes': [d + ':/l'], 'stop_grace_period': '1s'}}}, open(f, 'w'))
    dc = ['docker', 'compose', '-p', P + '-dc', '-f', f]
    sh(*dc, 'up', '-d'); owned.append(dc); alive(d); first = ticks(d)[0][0]; sh(*dc, 'up', '-d', '--force-recreate'); time.sleep(2); t = ticks(d); new = [x[1] for x in t if x[0] != first]
    return f'compose up --force-recreate: new command started={bool(new)}, {sum(1 for x in t if x[0] == first and new and x[1] > new[0])} lines from the old one afterwards'
def shared_lock():
    r = []
    for kind in ('folder of the host', 'Docker volume'):
        d = f'{W}/lock-{kind[0]}'; os.makedirs(d); n = f'{P}-lock-{kind[0].lower()}'; m = d
        if kind[0] == 'D': m = sh('docker', 'volume', 'create'); owned.append(('vol', m))
        sh('docker', 'run', '-d', '--name', n, '-v', d + ':/l', '-v', m + ':/k', IMG, 'flock', '/k/k', 'sh', '-c', 'touch /l/held; sleep 60'); owned.append(n)
        end = time.time() + 15
        while not os.path.exists(d + '/held') and time.time() < end: time.sleep(.05)
        t = lambda: sp.run(['docker', 'run', '--rm', '--name', n + '-b', '-v', m + ':/k', IMG, 'flock', '-n', '/k/k', 'true']).returncode
        held = t() == 1; sh('docker', 'kill', '-s', 'KILL', n); r.append(f'{kind}: held={held}, free after the holder was killed={t() == 0}')
    return 'file lock seen from a second container: ' + '; '.join(r)
def zombies():
    r = []
    for n, o in (('znode', []), ('zinit', ['--init'])):
        c, d = start(n, *o, cmd=ORPH); time.sleep(2.5)
        r.append(f"{n[1:]}={sh('docker', 'exec', c, 'sh', '-c', 'grep -l ^State:.Z /proc/[0-9]*/status 2>/dev/null | wc -l', ok=False)}")
    return 'five commands that each leave a background process behind, unreaped processes afterwards: ' + ', '.join(r)
def self_check():
    r = []
    for n, o, e in (('main', [], None), ('init', ['--init'], None), ('loop', [], ['sh', '-c', 'while :; do node /l/s.js; sleep 1; done']), ('init+loop', ['--init'], ['sh', '-c', 'while :; do node /l/s.js; sleep 1; done']), ('pid-host', ['--pid', 'host'], None),
                    ('init+loop, launched through a short-lived process', ['--init'], ['sh', '-c', 'while :; do sh -c "node /l/s.js &"; sleep 30; done'])):
        c, d = start('chk-' + str(abs(hash(n)) % 10**6), *o, cmd='sleep 9', entry=e); end = time.time() + 15
        while not os.path.exists(d + '/check') and time.time() < end: time.sleep(.05)
        time.sleep(.1); r.append(f"{n}={open(d + '/check').read()}")
    return 'startup check, position only / also requires that no other process exists: ' + ', '.join(r)
def leftovers():
    r = []
    for n, pre in (('plain helper', ''), ('helper that cleared its environment', 'env -i PATH=$PATH id=$id ')):
        c, d = start('left' + str(len(pre)), '-e', 'CLEAN=1', cmd=TICK.replace('setsid sh', pre + 'setsid sh').replace('sleep 60', 'sleep 1')); end = time.time() + 15
        while not os.path.exists(d + '/cleaned') and time.time() < end: time.sleep(.05)
        time.sleep(.3); r.append(f"{n}: {survivors(d)} lines after cleanup, unaccounted processes seen by the service={open(d + '/cleaned').read()}")
    return 'service alive, command ended, helper found by a marker in its environment and killed: ' + ', '.join(r)
F = [self_check, leftovers, main_process, kill_from_inside, docker_init, supervisor, recreate, shared_lock, zombies]
assert not sh('docker', 'ps', '-aq', '--filter', f'name=^{P}-'), 'prefix already in use'
try:
    T = [threading.Thread(target=case, args=(f,)) for f in F]; [t.start() for t in T]; [t.join() for t in T]
    for f in F: print('-', out[f.__name__])
finally:
    for o in reversed(owned): sp.run(o + ['down', '-v', '-t', '1'] if isinstance(o, list) else ['docker', 'volume', 'rm', o[1]] if isinstance(o, tuple) else ['docker', 'rm', '-fv', o], capture_output=True)
