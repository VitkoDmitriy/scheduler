# Q04 evidence: retries after a failed command, seen from outside. Usage: python3 run.py <empty work dir> <name prefix>
import datetime, json, os, shutil, subprocess as sp, sys, threading, time, urllib.request
SRC = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(sys.argv[1]); P = sys.argv[2]; owned = []; res = {}; good = False
# situation: outcomes of the first due time, period, first wait, retries, kill at, start again at, ask for the plan at, stop at,
# and by hand for a waiting retry that keeps the schedule busy: [(due number, earliest, latest start)], attempts of due time 0, its state, skipped due numbers. Seconds after due time 0. The second wait is twice the first.
H = {'fails twice, then works': ('127 kill 0', 20, 2, 2, None, None, 1.5, 10, [(0, 0, 1.2), (0, 2.3, 3.8), (0, 6.6, 8.6)], ['first failure 127', 'retry failure SIGKILL', 'retry success 0'], 'success', []),
     'always fails, killed in the second wait': ('1 1 1 1 1', 12, 2, 2, 4.2, 4.8, None, 14.5, [(0, 0, 1.2), (0, 2.3, 3.8), (0, 6.6, 8.6), (1, 12, 13.5)], ['first failure 1', 'retry failure 1', 'retry failure 1'], 'failed', []),
     'retries off': ('1 1 1', 8, 2, 0, None, None, None, 10, [(0, 0, 1.2), (1, 8, 9.5)], ['first failure 1'], 'failed', []),
     'killed while waiting, back early': ('1 0', 20, 6, 2, 1.7, 2.3, 4.5, 9.5, [(0, 0, 1.2), (0, 6.3, 7.7)], ['first failure 1', 'retry success 0'], 'success', []),
     'killed while waiting, back late': ('1 0', 3, 2, 2, 1.7, 7, None, 11, [(0, 0, 1.2), (0, 7, 8.6), (2, 7.3, 8.9), (3, 9, 10.5)], ['first failure 1', 'retry success 0'], 'success', [1]),
     'killed during a retry': ('1 hang 1 0', 20, 2, 2, 4.2, 4.8, None, 12.5, [(0, 0, 1.2), (0, 2.3, 3.8), (0, 4.8, 6.6), (0, 9.1, 11.5)], ['first failure 1', 'retry interrupted', 'recovery failure 1', 'retry success 0'], 'success', []),
     'wait longer than the period': ('all-1', 3, 4, 2, None, None, 2, 14.8, [(0, 0, 1.2), (0, 4.3, 5.8), (0, 12.6, 14), (4, 12.9, 14.4)], ['first failure 1', 'retry failure 1', 'retry failure 1'], 'failed', [1, 2, 3]),
     'fails just before the next due time': ('slow-1 0', 3, 2, 2, None, None, None, 8, [(0, 0, .9), (0, 4.5, 5.6), (1, 4.8, 5.95), (2, 6, 7.5)], ['first failure 1', 'retry success 0'], 'success', []),
     'the retry cannot be launched': ('1 0 0', 8, 2, 2, None, None, None, 10, [(0, 0, 1.2), (1, 8, 9.5)], ['first failure 1', 'retry not-started'], 'failed', []),
     'interrupted, recovery cannot be launched': ('hang', 8, 2, 2, 1.5, 2.1, None, 10, [(0, 0, 1.2), (1, 8, 9.5)], ['first interrupted', 'recovery not-started'], 'unknown', []),
     'one retry, killed during it, real wait': ('1 hang 1 1 1', 17, 10, 1, 11.6, 12.2, None, 18.8, [(0, 0, 1.2), (0, 10.3, 11.5), (0, 12.2, 14.2), (1, 17, 18.5)], ['first failure 1', 'retry interrupted', 'recovery failure 1'], 'failed', [])}
# the same by hand for the rule cancel, where it differs: due numbers in order, how often retries are dropped
CANCEL = {'killed while waiting, back late': ([0, 2, 3], 1), 'wait longer than the period': ([0, 1, 2, 3, 4], 4), 'fails just before the next due time': ([0, 1, 2], 1)}
F, E_, OFF, EARLY, LATE, MID, LONG, NEAR, NS, UN, ONE = H
RUNS = [(r, s) for r in ('hold', 'cancel') for s in H] + [('x-new-key', F), ('x-constant', F), ('x-127-final', F), ('x-hidden-wait', F), ('x-budget-reset', E_), ('x-default-on', OFF), ('x-timer-restart', EARLY), ('x-lost-timer', EARLY), ('x-no-wait-after-boot', EARLY), ('x-count-interrupted', MID), ('x-beside', LONG), ('x-retry-not-started', NS), ('x-hide-failure', NS), ('x-hide-unknown', UN), ('x-budget-reset', ONE)]
def sh(*a, t=60):
    r = sp.run(a, capture_output=True, text=True, timeout=t)
    if r.returncode: raise RuntimeError(f'{a}: {r.stderr}')
    return r.stdout.strip()
def one(k):
    rule, sit = RUNS[k]; out, every, base, n, kill, back, ask, end, want, hist, state, gone = H[sit]; d = f'{W}/l{k}'; os.makedirs(d)
    def go(c):
        env = dict(SCHEMA=f's{k}', RULE=rule, OUT=out, EVERY=every * 1000, BASE=base * 1000, RETRIES=n, NOSTART=2 if sit in (NS, UN) else 0, ANCHOR=A * 1000, DB=f'postgres://postgres:x@{P}-db/postgres')
        sh('docker', 'run', '-d', '--init', '--name', c, '--network', P, '-p', '127.0.0.1::3000', '-v', f'{W}/app:/app:ro', '-v', f'{d}:/ledger', *sum((['-e', f'{y}={z}'] for y, z in env.items()), []), 'node:24-bookworm-slim', 'node', '/app/service.mjs'); owned.append(c)
    until = lambda t: time.sleep(max(0, A + t - time.time())); get = lambda: json.load(urllib.request.urlopen('http://' + sh('docker', 'port', c, '3000').split('\n')[0], timeout=5))
    c = f'{P}-{k}'; go(c); bad = []; plan = None
    if kill: until(kill); sh('docker', 'kill', '-s', 'KILL', c); until(back); c += 'b'; go(c)
    if ask: until(ask); plan = get()['planned']
    until(end); G = get(); L = [l.split() for l in open(d + '/log') if l.endswith('\n')]; T = lambda ms: int(ms) / 1000 - A
    keys = {datetime.datetime.fromtimestamp(A + i * every, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z'): i for i in range(20)}; no = lambda key: keys.get(key, 'other key')      # exact text of the key
    st = [(no(l[1]), T(l[2]), l[3]) for l in L if l[0] == 'start' and T(l[2]) < end]; fin = {l[3]: T(l[2]) for l in L if l[0] == 'done'}
    show = str
    if [show(s[0]) for s in st] != [str(w[0]) for w in want]: bad.append('wrong starts')
    elif not all(w[1] - .1 <= s[1] <= w[2] for s, w in zip(st, want)): bad.append('start too early or too late')
    if any(b[1] < fin.get(a[2], kill or 1e9) for a, b in zip(st, st[1:])): bad.append('two at the same time')
    o = {round((r['due'] / 1000 - A) / every): r for r in G['occ']}
    if o[0]['attempts'] != hist or o[0]['state'] != state: bad.append(f"history: {o[0]['state']}, {o[0]['attempts']}")
    if [round((r['due'] / 1000 - A) / every) for r in G['skipped']] != gone: bad.append('wrong due times skipped')
    if any(r['blocker'] != A * 1000 for r in G['skipped'] if rule == 'hold'): bad.append('wrong blocker')
    if ask and not (plan and plan['due'] == A * 1000 and plan['retry'] == 1 and abs(plan['at'] / 1000 - A - fin[st[0][2]] - base) < .5): bad.append('plan missing or wrong')      # expected: end of the command, seen from outside, plus the wait
    lost = sum(r['state'] == 'retries dropped' for r in G['occ'])
    res[k] = (' '.join(f'{show(s[0])}@{s[1]:.1f}' for s in st), ('ok, ' if ([s[0] for s in st], lost) == CANCEL.get(sit, ([w[0] for w in want], 0)) else 'UNEXPECTED, ') + f"{lost} times retries dropped" if rule == 'cancel' else '; '.join(bad) or 'ok')
def guard(k):
    try: one(k)
    except Exception as e: res[k] = ('', 'ERROR ' + repr(e)[:300])
assert not sh('docker', 'ps', '-aq', '--filter', f'name=^{P}-'), 'prefix already in use'
try:
    os.makedirs(W + '/app'); [shutil.copy(f'{SRC}/{f}', W + '/app/') for f in ('service.mjs', 'probe.sh')]
    sh('docker', 'network', 'create', P); owned.append(('net', P))
    sh('docker', 'run', '-d', '--name', f'{P}-db', '--network', P, '-e', 'POSTGRES_PASSWORD=x', 'postgres:17-alpine', '-c', 'max_connections=300'); owned.append(f'{P}-db')
    sh('docker', 'run', '--rm', '-v', f'{W}/app:/app', '-w', '/app', 'node:24-bookworm-slim', 'npm', 'i', '--silent', '--no-audit', '--no-fund', 'pg@8.23.1', t=120)
    for _ in range(150):
        if sp.run(['docker', 'exec', f'{P}-db', 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-c', 'select 1'], capture_output=True).returncode == 0: break
        time.sleep(.2)
    A = int(time.time()) + 9
    T_ = [threading.Thread(target=guard, args=(k,)) for k in range(len(RUNS))]; [t.start() for t in T_]; [t.join() for t in T_]
    print(f"{'rule':22}{'situation':42}{'started: due number @ second':60}compared with the rule hold")
    for k in range(len(RUNS)): print(f'{RUNS[k][0]:22}{RUNS[k][1]:42}{res[k][0]:60}{res[k][1]}')
    good = all(res[k][1] == 'ok' if RUNS[k][0] == 'hold' else res[k][1][:3] == 'ok,' if RUNS[k][0] == 'cancel' else res[k][1] != 'ok' and 'ERROR' not in res[k][1] for k in range(len(RUNS))); print('expected verdicts:', good)
finally:
    for o in reversed(owned): sp.run(['docker', 'network', 'rm', o[1]] if isinstance(o, tuple) else ['docker', 'rm', '-fv', o], capture_output=True)
sys.exit(0 if good else 1)
