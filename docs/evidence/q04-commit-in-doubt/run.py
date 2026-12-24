# Q04 evidence: the service dies or loses its connection while the database works on its last transaction. Usage: python3 run.py <empty work dir> <name prefix>
import json, os, shutil, subprocess as sp, sys, threading, time, urllib.request
SRC = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(sys.argv[1]); P = sys.argv[2]; owned = []; res = {}; late = {}; good = False; END = 15
F, I = 'first failure', 'first interrupted'; TWO = [F, 'retry failure']; THREE = [I, 'recovery failure', 'retry failure']
# case: how long the first COMMIT of a failure takes, where the service dies by itself, SIGKILL at (None: it stays alive), session stopped on the server, which reply is lost, delay before the first lock,
# is the doubt shown before 5.5 s, due times of a in ms, and by hand: starts of a (due time, earliest, latest), attempts. The command ends after 1.5 s, the retry is planned 3 s later. A killed service is started again at 2.9 s.
H = {'committed, the service never learned of it': (0, 'after commit', 2.3, '', '', '', False, '0', [(0, 0, 1), (0, 4.5, 5.8)], TWO),
     'died before COMMIT': (0, 'before commit', 2.3, '', '', '', False, '0', [(0, 0, 1), (0, 2.9, 5), (0, 7.4, 9.8)], THREE),
     'COMMIT still running, then succeeds': (4.6, '', 2.3, '', '', '', True, '0', [(0, 0, 1), (0, 6.1, 7.8)], TWO),
     'COMMIT hangs, the server ends it': (60, '', 2.3, '', '', '', True, '0', [(0, 0, 1), (0, 6.5, 8), (0, 11, 13)], THREE),
     'save arrives after the next decision': (0, '', 2.3, 'save', '', '', False, '0', [(0, 0, 1), (0, 2.9, 5), (0, 7.4, 9.8)], THREE),
     'acceptance arrives after the next decision': (0, '', 1, 'accept', '', '', False, '0,2500', [(2500, 2.9, 5), (2500, 7.4, 9.8)], TWO),
     'reply to a saved start is lost': (0, 'before commit', 2.3, '', 'decision', '', False, '0', [(0, 0, 1), (0, 4.4, 6.6), (0, 8.9, 11.6)], THREE),
     'service alive, COMMIT succeeds late': (4.6, '', None, '', '', '', True, '0', [(0, 0, 1), (0, 6.1, 7.8)], TWO),
     'service alive, the server ends the COMMIT': (60, '', None, '', '', '', True, '0', [(0, 0, 1), (0, 6.5, 8)], TWO),
     'service alive, reply to a read is lost': (0, '', None, '', 'save', '', False, '0', [(0, 0, 1), (0, 4.5, 5.8)], TWO),
     'a due time passes before the lock': (0, '', None, '', '', '800', False, '0,500', [(500, .8, 1.8), (500, 5.3, 6.8)], TWO),
     'the command runs for 7 s': (0, '', None, '', '', '', False, '0', [(0, 0, 1), (0, 9.9, 11.5)], TWO)}
DONE, NOT, RUN, HUNG, LATE, LATEACC, LOST, ALIVE, ALIVE2, READ, PASS, LONG = H
RUNS = [('lock first', c) for c in H] + [('x-assume-rollback', DONE), ('x-read', RUN), ('x-timeout-go', RUN), ('x-block-all', RUN), ('x-no-limit', HUNG), ('x-overwrite', LATE), ('x-no-fence', LATEACC), ('x-no-bound', LOST), ('x-no-bound', READ), ('x-forget', LOST), ('x-rerun', ALIVE2), ('x-early-choice', PASS), ('x-save-again', ALIVE), ('x-hold', LONG)]
def sh(*a, t=60):
    r = sp.run(a, capture_output=True, text=True, timeout=t)
    if r.returncode: raise RuntimeError(f'{a}: {r.stderr}')
    return r.stdout.strip()
def one(k):
    rule, case = RUNS[k]; hang, die, kill, freeze, lose, slow, shown, dues, want, hist = H[case]; d = f'{W}/l{k}'; os.makedirs(d); bad = []
    def make(c, gen):
        env = dict(SCHEMA=f's{k}', RULE=rule, GEN=gen, DIE=die if gen == 1 else '', HANG=hang, FREEZE=freeze, KILL=kill if gen == 1 and kill and not die else '', LOSE=lose, SLOW=slow, DUES=dues, LONG=7 if case == LONG else 1.5, ANCHOR=A * 1000, DB=f'postgres://postgres:x@{P}-db/postgres')
        sh('docker', 'create', '--init', '--name', c, '--network', P, '-p', '127.0.0.1::3000', '-v', f'{W}/app:/app:ro', '-v', f'{d}:/ledger', *sum((['-e', f'{y}={z}'] for y, z in env.items()), []), 'node:24-bookworm-slim', 'node', '/app/service.mjs'); owned.append(c)
    until = lambda t: time.sleep(max(0, A + t - time.time())); sig = lambda s, pid: sh('docker', 'exec', f'{P}-db', 'kill', s, pid); at = lambda: time.time() - A
    def view():
        try: return json.load(urllib.request.urlopen(url(), timeout=2))
        except OSError: return None
    c = f'{P}-{k}'; make(c, 1); sh('docker', 'start', c)
    if kill: make(c + 'b', 2)
    if freeze: until(-1.5); pid = sh('docker', 'exec', f'{P}-db', 'psql', '-U', 'postgres', '-Atc', f"select pid from pg_stat_activity where application_name='held-s{k}'"); sig('-STOP', pid)
    if at() > 0: raise RuntimeError(f'setup took until {at():.1f} s')
    if kill: until(2.9); assert sh('docker', 'inspect', '-f', '{{.State.Running}} {{.State.ExitCode}}', c) == 'false 137', 'not killed'; c += 'b'; sh('docker', 'start', c)
    base = 'http://' + sh('docker', 'port', c, '3000').split('\n')[0]; url = lambda: base
    while not view() and at() < 5: time.sleep(.05)
    ready = at() if kill else 0; late[k] = ready
    if ready > 4.6: raise RuntimeError(f'the restarted service was ready only at {ready:.1f} s')
    doubt = False
    if case == LONG:      # another short transaction must get the lock while the command runs
        until(3); r = sp.run(['docker', 'exec', f'{P}-db', 'psql', '-U', 'postgres', '-c', f"select 1 from s{k}.sched where name='a' for update nowait"], capture_output=True, text=True)
        if r.returncode: bad.append('schedule locked while the command runs' if 'could not obtain lock' in r.stderr else 'ERROR ' + r.stderr)
    while at() < 5.5: doubt = doubt or 'a' in ((view() or {}).get('doubt') or {}); time.sleep(.1)
    if freeze: sig('-CONT', pid)
    until(END); G = view(); L = [l.split() for l in open(d + '/log') if l.endswith('\n')]
    a = [int(l[2]) / 1000 - A for l in L if l[0] == 'a']; dues = [int(l[1]) - A * 1000 for l in L if l[0] == 'a']; b = [(int(l[1]) - A * 1000, int(l[2]) / 1000 - A) for l in L if l[0] == 'b']; h = [f"{r['cause']} {r['state']}" for r in G['attempts']]
    if len(a) != len(want): bad.append(f'{len(a)} starts instead of {len(want)}')
    elif not all(w[1] - .1 <= s <= w[2] for s, w in zip(a, want)): bad.append('start too early or too late')
    if dues != [w[0] for w in want][:len(dues)]: bad.append(f'wrong due times {dues}')
    if h != hist or G['states'] != ['failed']: bad.append(f"history: {G['states']}, {h}")
    if shown and not doubt: bad.append('doubt not shown')
    if any(len(m := [t for v, t in b if v == u * 1000]) != 1 or m[0] - u > .8 for u in range(int(ready) + 1, END - 1)): bad.append('healthy neighbour late')      # every due time of b exactly once and on time
    res[k] = (' '.join(f'{s:.1f}' for s in a), '; '.join(bad) or 'ok')
def guard(k):
    try: one(k)
    except Exception as e: res[k] = ('', 'ERROR ' + repr(e)[:300])
assert not sh('docker', 'ps', '-aq', '--filter', f'name=^{P}-'), 'prefix already in use'
try:
    os.makedirs(W + '/app'); shutil.copy(SRC + '/service.mjs', W + '/app/')
    sh('docker', 'network', 'create', P); owned.append(('net', P))
    sh('docker', 'run', '-d', '--name', f'{P}-db', '--network', P, '-e', 'POSTGRES_PASSWORD=x', 'postgres:17-alpine', '-c', 'max_connections=300'); owned.append(f'{P}-db')
    sh('docker', 'run', '--rm', '-v', f'{W}/app:/app', '-w', '/app', 'node:24-bookworm-slim', 'npm', 'i', '--silent', '--no-audit', '--no-fund', 'pg@8.23.1', t=120)
    for _ in range(150):
        if sp.run(['docker', 'exec', f'{P}-db', 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-c', 'select 1'], capture_output=True).returncode == 0: break
        time.sleep(.2)
    A = int(time.time()) + 7
    T = [threading.Thread(target=guard, args=(k,)) for k in range(len(RUNS))]; [t.start() for t in T]; [t.join() for t in T]
    print(f"{'rule':20}{'case':46}{'starts of a, seconds':24}compared with the expected result")
    for k in range(len(RUNS)): print(f'{RUNS[k][0]:20}{RUNS[k][1]:46}{res[k][0]:24}{res[k][1]}')
    good = all(res[k][1] == 'ok' if RUNS[k][0] == 'lock first' else res[k][1] != 'ok' and 'ERROR' not in res[k][1] for k in range(len(RUNS))); print('expected verdicts:', good, '| restarted services ready at', f'{min(v for v in late.values() if v):.1f} to {max(late.values()):.1f} s')
finally:
    for o in reversed(owned): sp.run(['docker', 'network', 'rm', o[1]] if isinstance(o, tuple) else ['docker', 'rm', '-fv', o], capture_output=True)
sys.exit(0 if good else 1)
