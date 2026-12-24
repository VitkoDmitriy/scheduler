# Q06 stage 2. Usage: python3 full.py <empty work dir> <prefix> [candidate ...]. With TEMPORAL_PG=1 Temporal runs on PostgreSQL instead of its development server. With CUT_DB=1 the cut then also separates that server from its database.
import datetime, json, os, subprocess as sp, sys, threading, time, urllib.error, urllib.request
W, P = os.path.abspath(sys.argv[1]), sys.argv[2]; APP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app'); END = int(os.environ.get('END', 40)); PERIOD, WAIT = 3, 2; owned = []; res = {}; good = False
# commands (n-th start), kill 0.7 s after the n-th start, requests, seconds in which the store does not answer, expected attempts and end of occurrence 0
I, S, F = 'interrupted', 'success', 'failed'
C = {'killed while running': ('hang', 1, [], None, [I, S], S), 'crashes the service six times': ('crash ' * 6, 0, [], None, [I] * 6 + [S], S), 'runs for 10 s': ('0:10', 0, [], None, [S], S),
     'fails, retry is killed': ('1:0.3 hang', 2, [], None, [F, I, S], S), 'killed, then fails': ('hang 1:0.3', 1, [], None, [I, F, S], S), 'fails twice': ('1:0.3 1:0.3', 0, [], None, [F, F], F), 'paused, then killed': ('hang', 1, [(1, 'pause'), (13, 'resume')], None, [I, S], S),
     'paused while a retry waits': ('1:0.3', 0, [(1, 'pause'), (7.5, 'resume')], None, [F, S], S), 'ends during the pause': ('0:2', 0, [(1, 'pause'), (7.5, 'resume')], None, [S], S),
     'deleted, then killed': ('hang', 1, [(1, 'delete'), (12, 'resume')], None, [I], 'unknown'), 'store silent for 6 s': ('0:5', 0, [], (2, 8), [S], S), 'connection cut for 5 s': ('0:9', 0, [], (2, 7), [S], S)}
RUNS = [(e, c) for e in (sys.argv[3:] or ['own', 'pgboss', 'dbos', 'temporal']) for c in C if os.environ.get('CASE', '') in c]
# broken on purpose, made from our own engine: file, text, replacement, case that has to catch it
X = {'x-gives-up': ('own', "return last.state === 'failed' &&", "if (last.state === 'running') return void await close(run, sched, open.due, null)\n  return last.state === 'failed' &&", 'killed while running'),
     'x-stops': ('own', 'if (!open) {', "if (!open) { if ((await run(`select 1 from attempt where state = 'interrupted'`)).length) return null;", 'killed while running'),
     'x-counts-crash': ('own', "due = $2 and state = 'failed'", "due = $2 and state <> 'success'", 'killed, then fails'),
     'x-pause-recovers': ('own', "if (sched.state === 'paused') return null", '', 'paused, then killed'),
     'x-key': ('common', '`${id}/${new Date(due).toISOString()}`', '`${id}/${new Date().toISOString()}`', 'killed while running'), 'x-skips-free': ('store', 'const due = lastDue(sched.now)', 'const due = lastDue(sched.now)\n  if (sched.state === \'active\' && due > sched.cursor && due > ANCHOR + 12000 && (due - ANCHOR) / PERIOD % 3 === 0) { await skip(run, sched, due, \'newer\'); return null }', 'runs for 10 s'),
     'x-deleted-reason': ('store', "'newer')", "'deleted')", 'runs for 10 s'), 'x-reason': ('store', "sched.state === 'paused' ? 'paused' : (open ? 'busy, ' : '') + to", "'newer'", 'paused, then killed'),
     'x-key-b': ('common', '`${id}/${new Date(due).toISOString()}`', '`${id}/${new Date(id === \'b\' ? due - 1000 : due).toISOString()}`', 'runs for 10 s'), 'x-skips-free-b': ('store', 'const due = lastDue(sched.now)', "const due = lastDue(sched.now)\n  if (sched.id === 'b' && due > sched.cursor && due === ANCHOR + 15000) { await skip(run, sched, due, 'newer'); return null }", 'runs for 10 s'),
     'x-wrong-end': ('store', "end === 'interrupted' ? 'unknown' : end, reason]", "due - ANCHOR === 9000 ? 'failed' : end === 'interrupted' ? 'unknown' : end, reason]", 'fails twice'),
     'x-invents-end': ('own', 'return due && start(due)', "if (due - process.env.ANCHOR === 9000) { await run(`update occ set state = 'success' where sched = $1 and due = $2`, [id, due]); return null }\n    return due && start(due)", 'fails twice'), 'x-garbage': ('store', "'newer')", "'garbage')", 'runs for 10 s'),
     'x-invents': ('own', 'return due && start(due)', "if (due - process.env.ANCHOR === 9000) { await run(`insert into attempt(id, sched, due, state) values($1, $2, $3, 'success')`, [randomUUID(), id, due]); return void await close(run, sched, due, null) }\n    return due && start(due)", 'fails twice'),
     'x-catches-up': ('store', 'const due = lastDue(sched.now)', 'const due = Math.min(lastDue(sched.now), sched.cursor + PERIOD)', 'runs for 10 s')} if 'own' in (sys.argv[3:] or ['own']) and not os.environ.get('CASE') else {}
WHY = {'x-gives-up': 'occurrence 0 started 1 times', 'x-stops': 'stopped running', 'x-counts-crash': 'occurrence 0 started 2 times', 'x-pause-recovers': 'started during the pause', 'x-key': 's: wrong key', 'x-key-b': 'b: wrong key', 'x-skips-free': 'although the schedule was free', 'x-deleted-reason': 'reason deleted', 'x-reason': 'reason newer', 'x-garbage': 'reason garbage', 'x-skips-free-b': 'b: 15 passed over although the schedule was free', 'x-wrong-end': 's 9: ended as failed', 'x-invents-end': 's 9: ended as success', 'x-invents': 'but the ledger', 'x-catches-up': 'was not the latest'}
for x, (f, a, b, c) in X.items():
    s = {n: open(f'{APP}/{n}.mjs').read() for n in ('own', 'store', 'common')}; assert s[f].count(a) == 1, x; s[f] = s[f].replace(a, b)
    for n in s: open(f'{APP}/{x}{"" if n == "own" else "-" + n}.mjs', 'w').write(s[n].replace('./store.mjs', f'./{x}-store.mjs').replace('./common.mjs', f'./{x}-common.mjs'))
    RUNS.append((x, c))
def sh(*a, t=60):
    r = sp.run(a, capture_output=True, text=True, timeout=t)
    if r.returncode: raise RuntimeError(f'{a}: {r.stderr}')
    return r.stdout.strip()
def one(k):
    e, case = RUNS[k]; cmds, kill, asks, silent, want, end = C[case]; d = f'{W}/{k}'; os.makedirs(d); [open(f'{d}/{x}', 'w').close() for x in 'sb']; c = f'{P}-{k}'; at = lambda: time.time() - A; until = lambda t: time.sleep(max(0, t - at())); bad = []
    store = f'{P}-{"temporal" if e == "temporal" else "db"}{"-" + e + str(silent[1]) if silent else ""}'
    env = dict(CMDS=cmds, NAME=c, DB=f'postgres://postgres:x@{P}-db{"-" + e + str(silent[1]) if silent and e != "temporal" else ""}/d{k}', TEMPORAL=f'{store}:7233', ANCHOR=A * 1000, DBOS__VMID='local')
    until(-7); prog = ['node', f'/app/{e}.mjs']
    sh('docker', 'run', '-d', '--init', '--name', c, '--network', P, '-p', '127.0.0.1::3000', '-v', f'{APP}:/app:ro', '-v', f'{d}:/ledger', *sum((['-e', f'{y}={z}'] for y, z in env.items()), []), 'node:24-bookworm-slim', *prog); owned.append(c)
    url = [None]
    def http(path='', t=12):
        try:
            url[0] = url[0] or 'http://' + sh('docker', 'port', c, '3000').split('\n')[0] + '/'
            r = urllib.request.urlopen(urllib.request.Request(url[0] + path, method='POST' if '/' in path else 'GET'), timeout=t); return r.status, r.read()
        except urllib.error.HTTPError as x: return x.code, x.read()
        except (OSError, RuntimeError): return 0, b''
    for x in 'sb':
        while http(f'{x}/create')[0] != 200 and at() < 0: time.sleep(.1)
    if at() > 0: bad.append(f'ready only at {at():.1f} s')
    log = []
    def requests():
        for t, w in asks:
            until(t); sent = at(); code = 0
            while (code := http('s/' + w)[0]) not in (200, 409) and at() < END - 1: time.sleep(.1)
            log.append((w, sent, at(), code))
    broke = []
    def silence():
      try:
        cut = 'cut' in case; until(silent[0]); both = cut and os.environ.get('CUT_DB') and e == 'temporal'; both and sh('docker', 'network', 'disconnect', P + '-inner', store); sh('docker', *(['network', 'disconnect', P] if cut else ['pause']), store); until(silent[1]); sh('docker', *(['network', 'connect', P] if cut else ['unpause']), store); both and sh('docker', 'network', 'connect', P + '-inner', store)
      except Exception as x: broke.append(f'the store was not disturbed as planned: {x}')
    T = [threading.Thread(target=f) for f in ([requests] if asks else []) + ([silence] if silent else [])]; [t.start() for t in T]
    def reviver():                                                          # starts the container again whenever the command has killed the service
        while at() < END - 1:
            if sh('docker', 'inspect', '-f', '{{.State.Running}}', c) == 'false': down.append(at()); url[0] = None; sh('docker', 'start', c)
            time.sleep(.15)
    down = []
    if 'crash' in case: threading.Thread(target=reviver).start()
    lines = lambda x='s': [l.split() for l in open(f'{d}/{x}') if l.endswith('\n')]
    if kill:
        while sum(l[0] == 'S' for l in lines()) < kill and at() < END: time.sleep(.05)
        time.sleep(1.4 if asks else .7); sh('docker', 'kill', '-s', 'KILL', c); down.append(at()); time.sleep(.6); url[0] = None; sh('docker', 'start', c)
    [t.join() for t in T]; until(END); code, body = http('s'); H = json.loads(body) if code == 200 else None; code, body = http('b'); HB = json.loads(body) if code == 200 else None; L = lines()
    ev = [(l[0], round(int(l[1]) / 1000 - A), int(l[2]) / 1000 - A, l[3] if len(l) > 3 else None) for l in L]; keys = {(l[1], l[3]) for l in L if l[0] == 'S'}; st = [(due, t) for w, due, t, _ in ev if w == 'S']; ends = {}
    for w, due, t, x in ev: w == 'E' and ends.setdefault(due, []).append((t, x))
    done = lambda due: next((t for n, (t, x) in enumerate(ends.get(due, [])) if x == '0' or n == 1), None)
    # rules, seen from outside
    iso = lambda ms: datetime.datetime.fromtimestamp(int(ms) / 1000, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
    for x in 'sb':
        if any(l[3] != f'{x}/{iso(l[1])}' for l in lines(x) if l[0] == 'S'): bad.append(f'{x}: wrong key')
    near = [round(int(l[1]) / 1000 - A) for l in lines('b') if l[0] == 'S']
    if len(set(near)) < (4 if 'crash' in case else 8) or max(near) < END - 4: bad.append(f'neighbour {near}')
    if os.environ.get('CASE'): log_near = near; bad and print(e, 'neighbour starts', near)
    if [due for due, _ in st] != sorted(due for due, _ in st): bad.append('occurrences mixed')
    if len([1 for due, _ in st if due == 0]) != len(want): bad.append(f'occurrence 0 started {len([1 for due, _ in st if due == 0])} times, not {len(want)}')
    if (twice := sorted({due for due, _ in st if due and sum(x == due for x, _ in st) > 1})): bad.append(f'started twice: {twice}')
    if any(b[1] < (done(a[0]) or 0) and a[0] == b[0] and not kill and 'crash' not in case for a, b in zip(st, st[1:]) if not [x for x in ends.get(a[0], []) if x[0] < b[1]]): bad.append('second attempt while the first was running')
    for n, (due, t) in enumerate(st):
        if due != (st[n - 1][0] if n else None):
            if t - due > PERIOD + .4: bad.append(f'due time {due} was not the latest at {t:.1f}')
            if n and (done(st[n - 1][0]) or 99) > t: bad.append(f'{due} started before {st[n - 1][0]} was finished')
        elif (f := [x for x in ends.get(due, []) if x[0] < t]) and f[-1][0] > st[n - 1][1] and not any(w == 'pause' for w, *_ in log) and not WAIT - .05 < t - f[-1][0] < WAIT + .8: bad.append(f'retry after {t - f[-1][0]:.1f} s')
    stop = None
    for w, sent, ok, code in log:
        if w == 'resume' and code == 200:
            if any(stop + .3 < t < sent for _, t in st): bad.append('started during the pause')
            stop = None
        elif w == 'resume' and code != 409 or w != 'resume' and code != 200: bad.append(f'{w}: {code}')
        elif w != 'resume': stop = ok
    gone = any(w == 'delete' for w, *_ in log)
    if gone and any(t > stop + .3 for _, t in st): bad.append('started after the deletion')
    if not gone and (not st or st[-1][1] < END - 4): bad.append('stopped running')
    if not H: bad.append('no history')
    else:
        r = lambda x: round(x / 1000 - A); a = [x['state'] for x in H['attempts'] if r(x['due']) == 0]; o = {r(x['due']): x['state'] for x in H['occurrences']}
        if a != want: bad.append(f'attempts {a}')
        if o.get(0) != end: bad.append(f'occurrence 0: {o.get(0)}')
        count = {}; [count.update({x: count.get(x, 0) + 1}) for x in list(o) + [y for g in H['gaps'] for y in range(r(g['first']), r(g['last']) + 1, PERIOD)]]
        if (wrong := [x for x in range(0, 1 if gone else END - 4, PERIOD) if count.get(x) != 1]): bad.append(f'due times counted wrongly: {wrong}')
        if (wrong := [x['state'] for x in H['attempts'] if r(x['due']) != 0 and x['state'] not in ('success', 'running')]): bad.append(f'later attempts {wrong}')
        for x, h in (('s', H), ('b', HB)):                                        # history and ledger, in both directions, for everything that had time to settle
            if not h: bad.append(f'{x}: no history'); continue
            led = {}; [led.setdefault(round(int(l[1]) / 1000 - A), {'S': [], 'E': []})[l[0]].append((int(l[2]) / 1000 - A, l[3])) for l in lines(x)]; seen = {}
            for y in h['attempts']: seen.setdefault(r(y['due']), []).append(y['state'])
            ended = {r(y['due']): y['state'] for y in h['occurrences']}
            for due in sorted(set(led) | set(seen) | set(ended)):
                l = led.get(due, {'S': [], 'E': []}); known = [y for y in seen.get(due, []) if y in ('success', 'failed')]; real = [{'0': 'success'}.get(q, 'failed') for _, q in l['E']]
                if due > END - 5 or l['S'] and l['S'][-1][0] > END - 5: continue
                cut = any(-.8 < t - z < 1 for z, _ in l['E'] for t in down)                  # killed between the end of the command and the saved result
                if known != real and not (cut and len(known) < len(real)) or len(seen.get(due, [])) < len(l['S']): bad.append(f'{x} {due}: history {seen.get(due)}, but the ledger has {len(l["S"])} starts and {real}')
                must = 'success' if 'success' in real else 'failed' if real.count('failed') > 1 else None      # how the occurrence has to end, from the ledger alone
                if must and ended.get(due) != must or not l['S'] and ended.get(due) in ('success', 'failed'): bad.append(f'{x} {due}: ended as {ended.get(due)}, but the ledger has {len(l["S"])} starts and {real}')
        many = {}; [many.update({x: many.get(x, 0) + 1}) for x in [r(y['due']) for y in (HB or H)['occurrences']] + [y for g in (HB or H)['gaps'] for y in range(r(g['first']), r(g['last']) + 1, PERIOD)]]
        if (wrong := [x for x in range(0, END - 4, PERIOD) if many.get(x) != 1]): bad.append(f'b: due times counted wrongly: {wrong}')
        if (wrong := sorted({g['why'] for g in (HB or H)['gaps']} - {'newer'})): bad.append(f'b: reason {wrong}')
        mine = [(round(int(l[1]) / 1000 - A), l[0], int(l[2]) / 1000 - A) for l in lines('b')]
        for x in [y for g in (HB or H)['gaps'] for y in range(r(g['first']), r(g['last']) + 1, PERIOD)]:
            taken = any(w == 'S' and due < x and t <= x + .2 and max([z for q, v, z in mine if v == 'E' and q == due], default=99) + .6 > x for due, w, t in mine)
            if not taken and not any(t - .2 < x < t + 6 for t in down) and not (silent and silent[0] < x < silent[1] + (25 if e == 'temporal' else 2)): bad.append(f'b: {x} passed over although the schedule was free')
        off = [(next((o for w, s, o, q in log if w in ('pause', 'delete')), 99), next((s for w, s, o, q in log if w == 'resume' and q == 200), 99))]
        for g in H['gaps']:                                                      # why a due time was passed over, compared with what the test did and saw
            for x in range(r(g['first']), r(g['last']) + 1, PERIOD):
                paused = off[0][0] < x < off[0][1]; busy = any(t <= x + .2 and x < (done(due) or 99) + .6 for due, t in st if due < x) or any(t - .2 < x < t + 6 for t in down) or bool(silent and silent[0] < x < silent[1] + (25 if e == 'temporal' else 2))
                turned = [w for w, a, o, q in log if a - .3 <= x <= o + .3]            # while a request is being answered, both rules can apply
                right = {'paused'} if paused else {'newer'}
                if turned: right |= {'newer', 'paused'} | {y for w in turned for y in ({'pause': ('paused', 'busy, paused'), 'delete': ('deleted', 'busy, deleted')}.get(w, ()))}
                if g['why'] not in right: bad.append(f'{x} passed over with the reason {g["why"]}, not {" or ".join(sorted(right))}')
                if not paused and not busy: bad.append(f'{x} passed over although the schedule was free')
        if gone and H['state'] != 'deleted': bad.append(f'state {H["state"]}')
    bad += broke
    rec = next((t for due, t in st[1:] if due == 0), None)
    res[k] = (bad, ' '.join(f'{due}@{t:.1f}' for due, t in st)[:int(os.environ.get('SHOW', 88))], [(w, code, round(ok - sent, 1)) for w, sent, ok, code in log]); logs = sp.run(['docker', 'logs', c], capture_output=True, text=True); open(d + '/out', 'w').write(logs.stdout + logs.stderr + '\n' + str(H))
def db(name): sh('docker', 'run', '-d', '--name', name, '--network', P, '-e', 'POSTGRES_PASSWORD=x', 'postgres:17-alpine', '-c', 'max_connections=600'); owned.append(name)
def temporal(name): sh('docker', 'run', '-d', '--name', name, '--network', P, 'temporalio/temporal:1.11.0', 'server', 'start-dev', '--ip', '0.0.0.0', '--headless', '--log-level', 'error'); owned.append(name)
try:
    sh('docker', 'network', 'create', P); E = {e for e, _ in RUNS}
    db(P + '-db'); [db(f'{P}-db-{e}{n}') for e in E - {'temporal'} for n in (7, 8)]
    if 'temporal' in E:
        servers = [P + '-temporal'] + [f'{P}-temporal-temporal{n}' for n in (7, 8)]
        if os.environ.get('TEMPORAL_PG'): import temporalpg; temporalpg.start(P, servers, sh, owned)
        else: [temporal(n) for n in servers]
        sh('docker', 'run', '--rm', '-v', f'{APP}:/app', '-w', '/app', 'node:24-bookworm-slim', 'node', '-e', "import('@temporalio/worker').then(async w=>require('fs').writeFileSync('flow-bundle.js',(await w.bundleWorkflowCode({workflowsPath:'/app/flow.mjs'})).code))")
    time.sleep(3)
    for k, (e, case) in enumerate(RUNS):
        for _ in range(60):
            if sp.run(['docker', 'exec', f'{P}-db{"-" + e + str(C[case][3][1]) if C[case][3] and e != "temporal" else ""}', 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-qc', f'create database d{k}'], capture_output=True).returncode == 0: break
            time.sleep(.25)
    A = int(time.time()) + 10; T = [threading.Thread(target=one, args=(k,)) for k in range(len(RUNS))]; [t.start() for t in T]; [t.join() for t in T]
    good = True
    for k, (e, case) in enumerate(RUNS): b, s, q = res.get(k, (['CRASHED'], '', '')); good &= any(WHY[e] in y for y in b) if e.startswith('x-') else not b; print(f'{e:9} {case:30} {s:88} {q if q else ""} {"ok" if not b else "; ".join(b)}')
    print('expected verdicts:', good)
except Exception: good = False; raise
finally:
    for c in owned: sp.run(['docker', 'unpause', c], capture_output=True); sp.run(['docker', 'rm', '-f', '-v', c], capture_output=True)
    for n in ('', '-inner'): sp.run(['docker', 'network', 'rm', P + n], capture_output=True)
sys.exit(0 if good else 1)
