# Usage: python3 native.py <empty work dir> <prefix> [engine ...]
import calendar, os, re, subprocess as sp, sys, time, json, threading, urllib.request
W, P = os.path.abspath(sys.argv[1]), sys.argv[2]; APP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app'); END = 38; owned = []; out = {}
C = {'kill': ('hang', 1.5, 2.1, []), 'crash x6': ('crash ' * 6, 0, 0, []), 'long run': ('0:10', 0, 0, []), 'retry interrupted': ('1:0.3 hang', -2, 0, []), 'pause, kill': ('hang', 1.5, 2.1, [(1, 'pause'), (20, 'resume')])}
RUNS = [(e, c, {}) for e in (sys.argv[3:] or ['pgboss', 'dbos', 'bullmq', 'temporal']) for c in C]
RUNS += [(e, c, {'LIMIT': 1000}) for e, c, _ in RUNS if e in ('pgboss', 'bullmq') and c in ('crash x6', 'retry interrupted')] + [(e, c, {'POLICY': 'key_strict_fifo'}) for e, c, _ in RUNS if e == 'pgboss' and c in ('kill', 'long run')] + [(e, c, {'FLOW': 1}) for e, c, _ in RUNS if e == 'temporal' and c == 'pause, kill']
def sh(*a, t=60):
    r = sp.run(a, capture_output=True, text=True, timeout=t)
    if r.returncode: raise RuntimeError(f'{a}: {r.stderr}')
    return r.stdout.strip()
def one(k):
    e, case, more = RUNS[k]; cmds, kill, back, asks = C[case]; d = f'{W}/{k}'; os.makedirs(d); open(d + '/log', 'w').close(); c = f'{P}-{k}'; at = lambda: time.time() - A; until = lambda t: time.sleep(max(0, t - at()))
    env = dict(ENGINE=e, CMDS=cmds, NAME=c, DB=f'postgres://postgres:x@{P}-db/d{k}', TEMPORAL=f'{P}-temporal:7233', DBOS__VMID='local', **more)
    until(-4.5); prog = ['sh', '-c', 'while :; do node /app/native.mjs; done'] if 'crash' in case else ['node', '/app/native.mjs']
    sh('docker', 'run', '-d', '--init', '--name', c, '--network', P, '-p', '127.0.0.1::3000', '-v', f'{APP}:/app:ro', '-v', f'{d}:/ledger', *sum((['-e', f'{y}={z}'] for y, z in env.items()), []), 'node:24-bookworm-slim', *prog); owned.append(c)
    def http(path):
        try: return urllib.request.urlopen('http://' + sh('docker', 'port', c, '3000').split('\n')[0] + '/' + path, timeout=10).read().decode()
        except Exception as x: return f'! {x}'
    notes = []
    def requests():
        for t, w in asks: until(t); notes.append((w, http(w), round(at(), 1)))
    r = threading.Thread(target=requests); r.start()
    if kill > 0: until(kill)
    while kill < 0 and open(d + '/log').read().count('S ') < -kill and at() < END: time.sleep(.1)                 # kill 0.7 s after the n-th start
    if kill < 0: time.sleep(.7)
    if kill: sh('docker', 'kill', '-s', 'KILL', c); killed = round(at(), 1); time.sleep(.6); sh('docker', 'start', c); notes.append(('killed', killed))
    until(END); h = http('history'); L = [l.split() for l in open(d + '/log')]; logs = sp.run(['docker', 'logs', c], capture_output=True, text=True); err = [l for l in (logs.stdout + logs.stderr).split('\n') if 'rror' in l]
    out[k] = (e, case, more, [(l[0], l[1], round(int(l[2]) / 1000 - A, 1)) for l in L], notes, h, err[:3])
try:
    sh('docker', 'network', 'create', P)
    sh('docker', 'run', '-d', '--name', P + '-db', '--network', P, '-e', 'POSTGRES_PASSWORD=x', 'postgres:17-alpine', '-c', 'max_connections=600', '-c', 'fsync=off'); owned.append(P + '-db')
    if any(r[0] == 'temporal' for r in RUNS):
        sh('docker', 'run', '-d', '--name', P + '-temporal', '--network', P, 'temporalio/temporal:1.11.0', 'server', 'start-dev', '--ip', '0.0.0.0', '--headless', '--log-level', 'error', '--dynamic-config-value', 'frontend.WorkflowPauseEnabled=true'); owned.append(P + '-temporal')
        sh('docker', 'run', '--rm', '-v', f'{APP}:/app', '-w', '/app', 'node:24-bookworm-slim', 'node', '-e', "import('@temporalio/worker').then(async w=>require('fs').writeFileSync('bundle.js',(await w.bundleWorkflowCode({workflowsPath:'/app/workflows.mjs'})).code))")
    time.sleep(2)
    for k in range(len(RUNS)):
        for _ in range(40):
            if sp.run(['docker', 'exec', P + '-db', 'psql', '-U', 'postgres', '-qc', f'create database d{k}'], capture_output=True).returncode == 0: break
            time.sleep(.25)
    A = (int(time.time() + 8) // 3 + 1) * 3
    T = [threading.Thread(target=one, args=(k,)) for k in range(len(RUNS))]; [t.start() for t in T]; [t.join() for t in T]
    for k in sorted(out):
        e, case, more, l, notes, h, err = out[k]; names = {}; [names.setdefault(x[1], len(names) + 1) for x in l]; due = lambda key: next((str(round(calendar.timegm(time.strptime(m[1], '%Y-%m-%dT%H:%M:%S')) - A)) for m in [re.search(r'(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)', key)] if m), next((str(round(int(m[1]) / 1000 - A)) for m in [re.search(r':(\d{13})', key)] if m), f'#{names[key]}'))
        print(f'\n{e} | {case} {more or ""}\n  ' + ' '.join(f'{due(key)}@{t}' if a == 'S' else f'-{t}' for a, key, t in l[:22])); notes and print('  ', notes); print('   history', (h if h[0] == '!' else str(sorted(json.loads(h), key=str)[:3]))[:330]); err and print('   ', *[x[:200] for x in err], sep='\n    ')
finally:
    for c in owned: sp.run(['docker', 'rm', '-f', '-v', c], capture_output=True)
    sp.run(['docker', 'network', 'rm', P], capture_output=True)
