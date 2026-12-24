# Q05 evidence: requests at the same moment, lost answers, and starts that wait for resources. Usage: python3 races.py <empty work dir> <name prefix>
import json, os, shutil, subprocess as sp, sys, threading, time, urllib.error, urllib.request
SRC = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(sys.argv[1]); P = sys.argv[2]; owned = []; res = {}; good = False; END = 11.6; LAG = .3
# Due every 3 s from second 0, one retry 2 s after a failure, as in run.py. By hand: starts (due time, earliest, latest), end of occurrence 0, its attempts, due times passed over, final state.
S = 'success'; ONE = [('first', S)]; N9 = [(9, 9, 9.7)]; N6 = [(6, 6, 6.7)] + N9; FIRST = [(0, 0, .7)]
H = {'waits for resources, paused': ('', {'free': 2}, [(1, 'pause'), (4.5, 'resume')], [(0, 4.5, 5.4)] + N6, S, ONE, [(3, 3, 1, 'paused')], 'active'),
     'waits for resources, paused, killed': ('', {'free': 2, 'KILL': 2500, 'back': 3}, [(1, 'pause'), (4.5, 'resume')], [(0, 4.5, 5.4)] + N6, S, ONE, [(3, 3, 1, 'paused')], 'active'),
     'waits for resources, deleted': ('', {'free': 2}, [(1, 'delete')], [], 'not-started', [('first', 'not-started')], [], 'deleted'),
     'the command fails during the pause': ('1:2', {}, [(1, 'pause'), (3.2, 'resume')], FIRST + [(0, 4, 4.8)] + N6, S, [('first', 'failure'), ('retry', S)], [(3, 3, 1, 'paused')], 'active'),
     'COMMIT of the pause takes 2.5 s': ('', {'HANGTO': 'paused'}, [(1, 'pause'), (7.5, 'resume')], FIRST + N9, S, ONE, [(3, 6, 2, 'paused')], 'active'),
     'COMMIT of the pause takes 2.5 s, killed': ('', {'HANGTO': 'paused', 'KILL': 2000, 'back': 2.3}, [(1, 'pause'), (7.5, 'resume')], FIRST + N9, S, ONE, [(3, 6, 2, 'paused')], 'active'),
     'COMMIT of the resume takes 2.5 s, killed': ('', {'HANGTO': 'active', 'KILL': 5000, 'back': 5.3}, [(1, 'pause'), (4, 'resume')], FIRST + [(6, 6.4, 7.6)] + N9, S, ONE, [(3, 3, 1, 'paused')], 'active'),
     'deleted while a resume is in doubt': ('', {'HANGTO': 'active'}, [(1, 'pause'), (2, 'resume'), (2.2, 'delete')], FIRST, S, ONE, None, 'deleted'),
     'paused twice': ('', {}, [(1, 'pause'), (4.5, 'pause'), (7.5, 'resume')], FIRST + N9, S, ONE, [(3, 6, 2, 'paused')], 'active'),
     'resumed twice, a due time is waiting': ('0:0.3 0:4', {}, [(.8, 'pause'), (1.2, 'resume'), (6.5, 'resume')], FIRST + [(3, 3, 3.7), (6, 7, 7.8)] + N9, S, ONE, [], 'active'),
     'resumed exactly at a due time': ('', {'SNAP': 1}, [(1, 'pause'), (6.2, 'resume')], FIRST + N9, S, ONE, [(3, 6, 2, 'paused')], 'active')}
WAITP, WAITK, WAITD, FAILS, PLATE, PLATEK, RLATEK, DOUBT, TWICE, AGAIN, EXACT = H
for ms in (-30, 0, 30, 60): H[f'deleted {ms:+} ms around a success'] = ('0:1', {}, [(1.06 + ms / 1000, 'delete')], FIRST, S, ONE, [], 'deleted'); H[f'deleted {ms:+} ms around a failure'] = ('1:1', {}, [(1.06 + ms / 1000, 'delete')], FIRST, 'failed', [('first', 'failure')], [], 'deleted')
RUNS = [('hold', c) for c in H] + [('hold', f'pause and resume at once, {i}') for i in (1, 2, 3)] + [('hold', f'delete and resumes at once, {i}') for i in (1, 2, 3)]
RUNS += [('x-wait-ignores', WAITP), ('x-wait-ignores', WAITD), ('x-boundary', EXACT), ('x-no-noop', TWICE), ('x-no-noop', AGAIN), ('x-read-first', 'pause and resume at once, 1'), ('x-read-first', 'delete and resumes at once, 1')]
def sh(*a, t=60):
    r = sp.run(a, capture_output=True, text=True, timeout=t)
    if r.returncode: raise RuntimeError(f'{a}: {r.stderr}')
    return r.stdout.strip()
def one(k):
    rule, case = RUNS[k]; fast = case.startswith('pause and'); storm = fast or case.startswith('delete and'); cmds, more, asks, want, end, tries, gaps, final = H.get(case, ('0:0.1 ' * 40 if fast else '', {}, [], None, None, None, None, None))
    d = f'{W}/l{k}'; os.makedirs(d); open(d + '/log', 'w').close(); bad = []; note = ''; c = f'{P}-{k}'; at = lambda: time.time() - A; until = lambda t: time.sleep(max(0, t - at())); per = .5 if fast else 3
    env = dict(SCHEMA=f's{k}', RULE=rule, CMDS=cmds, ANCHOR=A * 1000, PERIOD=int(per * 1000), DB=f'postgres://postgres:x@{P}-db/postgres', **{y: z for y, z in more.items() if y.isupper()})
    sh('docker', 'run', '-d', '--init', '--name', c, '--network', P, '-p', '127.0.0.1::3000', '-v', f'{W}/app:/app:ro', '-v', f'{d}:/ledger', *sum((['-e', f'{y}={z}'] for y, z in env.items()), []), 'node:24-bookworm-slim', 'node', '/app/service.mjs'); owned.append(c)
    url = [None]
    def http(path='', method='GET', t=4):
        try:
            if not url[0]: url[0] = 'http://' + sh('docker', 'port', c, '3000').split('\n')[0] + '/'
            r = urllib.request.urlopen(urllib.request.Request(url[0] + path, method=method), timeout=t); return r.status, r.read()
        except urllib.error.HTTPError as e: return e.code, b''
        except (OSError, RuntimeError): return 0, b''
    def state():
        while (r := http())[0] != 200: time.sleep(.05)
        return json.loads(r[1])
    state()
    if 'free' in more: sh('docker', 'update', '--pids-limit', '1', c)                               # no new process can be created
    if at() > 0: raise RuntimeError(f'ready only at {at():.1f} s')
    side = []
    def later(t, f): side.append(threading.Thread(target=lambda: (until(t), f()))); side[-1].start()
    if 'free' in more: later(.8, lambda: state()['attempts'] and state()['attempts'][0]['state'] in ('waiting', 'running') or bad.append('ERROR not waiting')); later(more['free'], lambda: sh('docker', 'update', '--pids-limit', '500', c))
    def restart(): url[0] = None; sh('docker', 'start', c)
    if 'back' in more: later(more['back'], restart)
    log = []
    def ask(t, what):                                                                               # repeated until it is confirmed or refused
        until(t); sent = at(); codes = []
        while True:
            codes.append(http(what, 'POST')[0])
            if codes[-1] in (200, 409): break
            if at() > END - 1: bad.append(f'ERROR {what} never answered'); break
            time.sleep(.1)
        log.append((what, sent, at(), codes))
    def together(*w): T = [threading.Thread(target=ask, args=(0, x)) for x in w]; [t.start() for t in T]; [t.join() for t in T]
    calm = []                                                                                       # (from, to): nothing may start
    if fast:
        won = []
        for i in range(8):
            until(.6 + 1.2 * i); together(*(('pause', 'resume') if (i + k) % 2 else ('resume', 'pause'))); ok = at(); st = state()['sched']['state']; won.append(st)
            if st == 'paused': calm.append((ok, .6 + 1.2 * (i + 1)))
            else: later(0, lambda a=ok, b=.6 + 1.2 * (i + 1): (until(b), [1 for l in open(d + '/log') if a - .1 < int(l.split()[1]) / 1000 - A < b] or bad.append('active, but nothing started')))
        ask(10.2, 'resume'); note = f"paused won {won.count('paused')} of 8"
    elif storm:
        ask(1, 'pause'); until(4); T = [threading.Thread(target=ask, args=(4 + i * .04, 'resume')) for i in range(25)] + [threading.Thread(target=ask, args=(4.1 + k % 3 * .013, 'delete'))]; [t.start() for t in T]; [t.join() for t in T]
        done = next(o for w, s, o, _ in log if w == 'delete'); calm.append((done, END)); won = [q[-1] for w, s, o, q in log if w == 'resume']; note = f'{won.count(200)} resumes confirmed, {won.count(409)} refused'
        if any(q[-1] == 200 and s > done for w, s, o, q in log if w == 'resume'): bad.append('resumed after the confirmed deletion')
    else:
        T = [threading.Thread(target=ask, args=a) for a in asks]; [t.start() for t in T]
        if case == PLATE: until(2.8); note = f"read at 2.8 s: {state()['sched']['state']}; "
        [t.join() for t in T]; log.sort(key=lambda l: l[1]); note += ', '.join(f'{w} {q[-1]} at {o:.1f}' for w, s, o, q in log)
        for what, sent, ok, q in log:
            if what != 'resume' and q[-1] == 200: calm.append((ok, min([s for w, s, *_ in log if w == 'resume' and s > sent] + [END]) if what == 'pause' else END))
    until(END); [t.join() for t in side]; G = state(); a = [(round((int(l.split()[0]) / 1000 - A) / per) * per, int(l.split()[1]) / 1000 - A) for l in open(d + '/log')]
    if any(x + LAG < s < y for x, y in calm for _, s in a): bad.append('started after the confirmation')
    if case == DOUBT and len(a) == 2: want = want + [(3, 4.3, 4.9)]                                   # between the saved resume and the deletion the schedule is active, so due time 3 may start
    if want is not None and (len(a) != len(want) or any(w[0] != u or not w[1] - .1 <= s <= w[2] for (u, s), w in zip(a, want))): bad.append('wrong starts')
    r = lambda v: round((v / 1000 - A) / per); occ = {r(o['due']): o['state'] for o in G['occ']}; skips = [(r(g['first']), r(g['last']), g['n'], g['why']) for g in G['skip']]
    every = sorted(list(occ) + [u for f, l, *_ in skips for u in range(f, l + 1)])                      # every due time exactly once: accepted or passed over
    if every != list(range(len(every))) or any(l - f + 1 != n for f, l, n, _ in skips): bad.append(f'due times counted wrongly: {sorted(occ)} and {skips}')
    if G['sched']['state'] != 'deleted' and len(every) < int((END - 1) / per): bad.append('due times missing')
    if len({u for u, _ in a}) != len(a) and storm: bad.append('a due time ran twice')
    if end and occ.get(0) != end: bad.append(f'occurrence 0: {occ.get(0)}')
    if tries and [(t['cause'], t['state']) for t in G['attempts'] if r(t['due']) == 0] != tries: bad.append('wrong attempts')
    if gaps is not None and [(f * 3, l * 3, n, w) for f, l, n, w in skips] != gaps: bad.append(f'passed over: {skips}')
    if G['sched']['state'] != (final or ('active' if fast else 'deleted')): bad.append(f"final state: {G['sched']['state']}")
    if case in (PLATE, PLATEK) and not (log[0][2] > 3.3 and .9 < G['sched'].get('since', 0) / 1000 - A): bad.append('confirmed too early')
    if case == DOUBT and next(o for w, s, o, q in log if w == 'delete') < 4.3: bad.append('confirmed too early')
    res[k] = (' '.join(f'{u:g}@{s:.1f}' for u, s in a) if len(a) < 6 else f'{len(a)} starts', note, '; '.join(dict.fromkeys(bad)) or 'ok')
def guard(k):
    try: one(k)
    except Exception as e: res[k] = ('', '', 'ERROR ' + repr(e)[:300])
assert not sh('docker', 'ps', '-aq', '--filter', f'name=^{P}-'), 'prefix already in use'
try:
    os.makedirs(W + '/app'); shutil.copy(SRC + '/service.mjs', W + '/app/')
    sh('docker', 'network', 'create', P); owned.append(('net', P))
    sh('docker', 'run', '-d', '--name', f'{P}-db', '--network', P, '-e', 'POSTGRES_PASSWORD=x', 'postgres:17-alpine', '-c', 'max_connections=600'); owned.append(f'{P}-db')
    sh('docker', 'run', '--rm', '-v', f'{W}/app:/app', '-w', '/app', 'node:24-bookworm-slim', 'npm', 'i', '--silent', '--no-audit', '--no-fund', 'pg@8.23.1', t=120)
    for _ in range(150):
        if sp.run(['docker', 'exec', f'{P}-db', 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-c', 'select 1'], capture_output=True).returncode == 0: break
        time.sleep(.2)
    A = int(time.time()) + 8
    T = [threading.Thread(target=guard, args=(k,)) for k in range(len(RUNS))]; [t.start() for t in T]; [t.join() for t in T]
    print(f"{'rule':16}{'case':42}{'starts: due time @ second':26}{'answers':54}compared with the rule hold")
    for k in range(len(RUNS)): print(f'{RUNS[k][0]:16}{RUNS[k][1]:42}{res[k][0]:26}{res[k][1]:54}{res[k][2]}')
    good = all(res[k][2] == 'ok' if RUNS[k][0] == 'hold' else res[k][2] != 'ok' and 'ERROR' not in res[k][2] for k in range(len(RUNS))); print('expected verdicts:', good)
finally:
    for o in reversed(owned): sp.run(['docker', 'network', 'rm', o[1]] if isinstance(o, tuple) else ['docker', 'rm', '-fv', o], capture_output=True)
sys.exit(0 if good else 1)
