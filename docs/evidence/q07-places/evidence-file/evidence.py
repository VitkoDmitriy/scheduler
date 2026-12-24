# Q07: can the restricted commands write the evidence of the kill test, does it survive, and does a missing file fail? No folder of the host is used.
# Usage: python3 evidence.py <prefix>   (about 40 s; removes only its own project)
import json, os, subprocess as sp, sys, time, urllib.request, uuid
P = f'{sys.argv[1]}-{uuid.uuid4().hex[:12]}'; HERE = os.path.dirname(os.path.abspath(__file__)); A = int(time.time()) + 1; bad = []
CMD = 'umask 002; echo "S $SCHEDULER_IDEMPOTENCY_KEY $(id -u):$(id -g) $SCHEDULER_DUE_TIME" >> /evidence/$F || exit 1; sleep 2; echo "E $SCHEDULER_IDEMPOTENCY_KEY" >> /evidence/$F'
ENV = {**os.environ, 'ANCHOR': str(A * 1000), 'COMMANDS': json.dumps({i: f'F={f}; ' + CMD for i, f in (('s0', 'common'), ('s1', 'common'), ('s2', 'own'))})}
def dc(*a, ok=True):
    r = sp.run(['docker', 'compose', '-p', P, '-f', f'{HERE}/compose.yaml', *a], capture_output=True, text=True, env=ENV, timeout=90)
    if ok and r.returncode: raise RuntimeError(f'{a}: {r.stderr[-400:]}')
    return r
own = [[]]; WHO = ['30000:20000', '30001:20000', '30002:20000']
class NoEvidence(Exception): pass
def read(name, user='0'):      # the test reads the volume itself, not through the service. Everything but a readable file with content is an error, never "nothing was started"
    r = sp.run(['docker', 'run', '--rm', '--network', 'none', '--user', user, '-v', f'{P}_evidence:/evidence:ro', 'postgres:17-alpine', 'cat', f'/evidence/{name}'], capture_output=True, text=True, timeout=30)
    if r.returncode or not r.stdout: raise NoEvidence(f'{name}: {r.stderr.strip() or "empty"}')
    return r.stdout.splitlines()
def http(path, post=False):
    port = dc('port', 'service', '3000').stdout.strip(); return json.loads(urllib.request.urlopen(urllib.request.Request(f'http://{port}/{path}', method='POST' if post else 'GET'), timeout=5).read() or 'true')
def ready():
    for _ in range(100):
        try: return http('')
        except Exception: time.sleep(.2)
    raise RuntimeError('no answer')
def grown(old, what):
    for _ in range(60):
        new = read('common')
        if len(new) > len(old) + 2 and len(read('own')) > len(own[0]): break
        time.sleep(.3)
    if new[:len(old)] != old: bad.append(f'{what}: earlier lines are lost')
    if len(new) <= len(old) + 2: bad.append(f'{what}: no new lines')
    if read('own')[:len(own[0])] != own[0]: bad.append(f'{what}: earlier lines of the own file are lost')
    who = sorted({l.split()[2] for l in new[len(old):] + read('own')[len(own[0]):] if l[0] == 'S'}); own[0] = read('own'); bad.extend([] if who == WHO else [f'{what}: written by {who}'])
    print(f'{what}: {len(old)} lines kept, {len(new) - len(old)} new'); return new
try:
    dc('up', '-d', '--build'); ready()
    try: read('common'); bad.append('a missing file was accepted')
    except NoEvidence as e: print('before the first command, reading fails:', e)
    for i in ('s0', 's1', 's2'): http(f'{i}/create', True)
    for _ in range(60):
        try: old = read('common'); read('own'); break
        except NoEvidence: time.sleep(.3)
    users = sorted({l.split()[2] for l in read('common') + read('own') if l[0] == 'S'}); time.sleep(4); old = read('common'); users = sorted({l.split()[2] for l in read('common') + read('own') if l[0] == 'S'}); print('written by the users', users); bad += [] if users == WHO else ['not the expected users']; own[0] = read('own')
    dc('kill', '-s', 'KILL', 'service'); dead = read('common'); bad += [] if dead[:len(old)] == old else ['lines lost with the kill']; old = dead; print('readable while the service is dead'); dc('start', 'service'); ready(); old = grown(old, 'after a kill of the service')
    dc('restart'); ready(); old = grown(old, 'after a restart of everything')
    dc('down'); old2 = read('common'); bad += [] if old2[:len(old)] == old else ['lost with down']; dc('up', '-d'); ready(); old = grown(old2, 'after down and up, new containers')
    wrong = [l for l in old + read('own') if l[0] == 'S' and l.split()[3] != l.split()[1].split('/')[1]]; bad += [f'due time does not match the key: {wrong[:1]}'] if wrong else []
    keys = {}; [keys.setdefault(l.split()[1], []).append(l[0]) for l in old]; twice = [k for k, v in keys.items() if v.count('S') > 1]; print(f'{len(keys)} due times, {len(twice)} of them started again after an interruption')
    r = sp.run(['docker', 'run', '--rm', '-v', f'{P}_nothing:/evidence:ro', 'postgres:17-alpine', 'cat', '/evidence/common'], capture_output=True); bad += [] if r.returncode else ['an empty volume was accepted']
    sp.run(['docker', 'run', '--rm', '-v', f'{P}_evidence:/evidence', 'postgres:17-alpine', 'sh', '-c', 'echo S > /evidence/closed; chmod 000 /evidence/closed'], check=True, capture_output=True)
    try: read('closed', '65534'); bad.append('an unreadable file was accepted')
    except NoEvidence as e: print('a file without the right to read it:', e)
    sp.run(['docker', 'volume', 'rm', f'{P}_nothing'], capture_output=True)
    print('\n'.join(['failed: ' + b for b in bad]) or 'all as expected')
finally: dc('down', '-v', '--rmi', 'local', ok=False)
sys.exit(1 if bad else 0)
