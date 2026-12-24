# Q03 evidence: which due times run after downtime or a long command, per rule, seen from outside. Usage: python3 run.py <empty work dir> <name prefix>
import datetime, json, os, shutil, subprocess as sp, sys, threading, time, urllib.request
SRC = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(sys.argv[1]); P = sys.argv[2]; owned = []; res = {}; EVERY = 3
U = 'earlier occurrence unfinished'; N = 'not reached in time'
# situation: commands, kill at, start at, stop watching at, and by hand from the rule "one at a time, then the latest": [(due number, earliest start, latest start)], {skipped due number: (reason, blocker)}, waiting (since, blocker). Seconds after due time 0.
SIT = {'down across 3 due times': ({'a': .3}, 1.5, 9.3, 14, [(0, 0, 1.5), (3, 9.3, 12), (4, 12, 13.5)], {1: (N, None), 2: (N, None)}, None),
       'short restart across 1': ({'a': .3}, 2.5, 4, 10.5, [(0, 0, 1.5), (1, 4, 6), (2, 6, 7.5), (3, 9, 10.4)], {}, None),
       'long command, healthy neighbour': ({'a': 4, 'b': .3}, None, None, 15.5, [(0, 0, 1.5), (1, 4, 5.5), (2, 8, 9.5), (4, 12, 14)], {3: (U, 2)}, (5, 4)),
       'interrupted, then down': ({'a': 'first-hangs'}, 1.5, 7, 13.5, [(0, 0, 1.5), (0, 7, 9), (2, 7.3, 9), (3, 9, 10.5), (4, 12, 13.4)], {1: (U, 0)}, None),
       'chosen, crash before the start': ({'a': .3}, 'choice', 7, 13.5, [(0, 7, 9), (2, 7.3, 9), (3, 9, 10.5), (4, 12, 13.4)], {1: (U, 0)}, None),
       'result saved, crash before choice': ({'a': 4}, 'result', 7, 14, [(0, 0, 1.5), (2, 7, 9), (3, 11, 13.5)], {1: (U, 0)}, None),
       'overdue, interrupted, down': ({'a': 'first-hangs'}, 4.5, 10, 16.5, [(0, 0, 1.5), (0, 10, 12), (3, 10.3, 12), (4, 12, 13.5), (5, 15, 16.4)], {1: (U, 0), 2: (U, 0)}, None)}
D3, SELF, LONG, OVER = 'down across 3 due times', 'chosen, crash before the start', 'long command, healthy neighbour', 'overdue, interrupted, down'
RUNS = [(r, s) for r in ('latest', 'skip-busy', 'all', 'none') for s in SIT] + [('x-oldest', D3), ('x-cadence', D3), ('x-unexplained', D3), ('x-restart-key', D3), ('x-parallel', LONG), ('x-busy-drop', LONG), ('x-global-lock', LONG), ('x-no-waiting', LONG), ('x-drop-owed', OVER), ('x-drop-owed', SELF), ('x-wrong-reason', OVER), ('x-wrong-blocker', OVER)]
def sh(*a, t=60):
    r = sp.run(a, capture_output=True, text=True, timeout=t)
    if r.returncode: raise RuntimeError(f'{a}: {r.stderr}')
    return r.stdout.strip()
def one(k):
    rule, sit = RUNS[k]; plan, kill, back, end, want, gone, wants = SIT[sit]; d = f'{W}/l{k}'; os.makedirs(d)
    def go(c, booted):
        env = dict(SCHEMA=f's{k}', PLAN=json.dumps(plan), RULE=rule, ANCHOR=int(A * 1000), BOOTED=booted, DIE=kill if isinstance(kill, str) else '', DB=f'postgres://postgres:x@{P}-db/postgres')
        sh('docker', 'run', '-d', '--name', c, '--network', P, '-p', '127.0.0.1::3000', '-v', f'{W}/app:/app:ro', '-v', f'{d}:/ledger', *sum((['-e', f'{y}={z}'] for y, z in env.items()), []), 'node:24-bookworm-slim', 'node', '/app/service.mjs'); owned.append(c)
    until = lambda t: time.sleep(max(0, A + t - time.time())); c = f'{P}-{k}'; go(c, 0)
    if kill: (until(kill), sh('docker', 'kill', '-s', 'KILL', c)) if not isinstance(kill, str) else 0; until(back); c += 'b'; go(c, 1)
    until(end); H = json.load(urllib.request.urlopen('http://' + sh('docker', 'port', c, '3000').split('\n')[0], timeout=5)); L = [l.split() for l in open(d + '/log') if l.endswith('\n')]
    no = lambda due: ((datetime.datetime.fromisoformat(due.replace('Z', '+00:00')).timestamp() if isinstance(due, str) else due / 1000) - A) / EVERY
    show = lambda x: f'{x:.0f}' if abs(x - round(x)) < .01 else f'{x:.1f}?'
    st = [(no(l[2]), int(l[3]) / 1000 - A, l[4]) for l in L if l[0] == 'start' and l[1] == 'a' and int(l[3]) / 1000 - A < end]; fin = {l[4]: int(l[3]) / 1000 - A for l in L if l[0] == 'done'}
    bad = []
    if [show(x[0]) for x in st] != [str(w[0]) for w in want]: bad.append('wrong due times ran')
    elif not all(w[1] - .1 <= x[1] <= w[2] for x, w in zip(st, want)): bad.append('INCONCLUSIVE: right due times, too early or too late')
    if any(b[1] < fin.get(a[2], 1e9) and not (kill and not isinstance(kill, str) and a[1] < kill <= b[1]) for a, b in zip(st, st[1:])): bad.append('two at the same time')
    exact = lambda ms: (ms - A * 1000) // 3000 if (ms - A * 1000) % 3000 == 0 else f'not a due time: {ms}'            # to the millisecond, no rounding
    skip = {exact(s['first'] + i * 3000): (s['reason'], None if s['blocker'] is None else exact(s['blocker'])) for s in H['skipped'] if s['sched'] == 'a' for i in range(s['n'])}; ran = [show(no(o['due'])) for o in H['occ'] if o['sched'] == 'a']
    hist = [o['attempts'] for o in H['occ'] if o['sched'] == 'a' and round(no(o['due'])) == 0]
    if hist != [['interrupted', 'success'] if kill == 'choice' or plan['a'] == 'first-hangs' else ['success']]: bad.append('history of due time 0 is wrong')
    if any(s['last'] - s['first'] != (s['n'] - 1) * 3000 for s in H['skipped']): bad.append('range and count differ')
    wait = [(exact(w['since']), exact(w['blocked_by'])) for w in H['waiting'] if w['sched'] == 'a']; last = max((x[0] for x in st), default=0)
    if sorted(ran + [str(x) for x in skip]) != [str(i) for i in range(round(last) + 1)]: bad.append('a due time is not accounted for once')
    if list(skip) != list(gone): bad.append('wrong due times skipped')
    elif skip != gone: bad.append('wrong reason or blocker')
    if wants and wait != [wants]: bad.append('waiting not shown')
    if 'b' in plan and [show(no(l[2])) for l in L if l[0] == 'done' and l[1] == 'b' and int(l[3]) / 1000 - A - no(l[2]) * EVERY < 1.5][:5] != ['0', '1', '2', '3', '4']: bad.append('healthy neighbour late')
    res[k] = (' '.join(f'{show(x[0])}@{x[1]:.0f}s' for x in st[:8]), ','.join(map(str, skip)) or '-', '; '.join(bad) or 'ok')
def guard(k):
    try: one(k)
    except Exception as e: res[k] = ('', '', 'ERROR ' + repr(e)[:200])
assert not sh('docker', 'ps', '-aq', '--filter', f'name=^{P}-'), 'prefix already in use'
try:
    os.makedirs(W + '/app'); [shutil.copy(f'{SRC}/{f}', W + '/app/') for f in ('service.mjs', 'probe.sh')]
    sh('docker', 'network', 'create', P); owned.append(('net', P))
    sh('docker', 'run', '-d', '--name', f'{P}-db', '--network', P, '-e', 'POSTGRES_PASSWORD=x', 'postgres:17-alpine', '-c', 'max_connections=300'); owned.append(f'{P}-db')
    sh('docker', 'run', '--rm', '-v', f'{W}/app:/app', '-w', '/app', 'node:24-bookworm-slim', 'npm', 'i', '--silent', '--no-audit', '--no-fund', 'pg@8.23.1', t=120)
    for _ in range(150):
        if sp.run(['docker', 'exec', f'{P}-db', 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-c', 'select 1'], capture_output=True).returncode == 0: break
        time.sleep(.2)
    A = int(time.time()) + 10
    T = [threading.Thread(target=guard, args=(k,)) for k in range(len(RUNS))]; [t.start() for t in T]; [t.join() for t in T]
    print(f"{'rule':16}{'situation':35}{'started: due number @ time':44}{'skipped':10}compared with the rule latest")
    for k in range(len(RUNS)): print(f'{RUNS[k][0]:16}{RUNS[k][1]:35}{res[k][0]:44}{res[k][1]:10}{res[k][2]}')
    good = all((res[k][2] == 'ok') == (RUNS[k][0] == 'latest') for k in range(len(RUNS)) if RUNS[k][0] == 'latest' or RUNS[k][0][:2] == 'x-'); print('expected verdicts:', good)
finally:
    for o in reversed(owned): sp.run(['docker', 'network', 'rm', o[1]] if isinstance(o, tuple) else ['docker', 'rm', '-fv', o], capture_output=True)
sys.exit(0 if good else 1)
