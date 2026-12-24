# Q06: rules that full.py does not reach. Usage: python3 gaps.py <empty work dir> <prefix>
import datetime, json, os, subprocess as sp, sys, threading, time, urllib.error, urllib.request
W, P = os.path.abspath(sys.argv[1]), sys.argv[2]; APP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app'); owned = []; res = {}; good = False; END = 42
ALL = ['own', 'pgboss', 'dbos', 'temporal']; SQL = ALL[:3]
# made from the candidates: name, file, text, replacement
LOSE = ("    await run('commit')\n    return result\n", "    await run('commit')\n    if (id === 's' && result?.id && !globalThis.once) { globalThis.once = true; await new Promise(() => {}) }\n    return result\n")
OLD = [('own', "return sched.state === 'active' ? last : null", "{ if (sched.state === 'active') return last }"), ('store', "case when id = $2 then 'not started' else 'interrupted' end", "case when id = $2 then 'interrupted' else 'interrupted' end")]
GO = '  const {ended} = await launch(id, next.due)\n  running.set(id, next.id)\n  unlaunched.delete(id)\n  finish(id, next, ended)\n'
HOLD = ('dbos', 'await insist(() => save(id, started.key, due, ok, at))', "await insist(() => save(id, started.key, due, ok, at))\n  if (id === 's' && !ok) await sleep(3000)")      # the failure is saved, but DBOS does not know it yet
LATE = ('temporal', 'const beat = setInterval', "if (id === 's' && attempt === 1 && !globalThis.once) { globalThis.once = true; await new Promise(r => setTimeout(r, 5000)) }\n  const beat = setInterval")      # the first delivery arrives 5 s late
FRESH = 'Math.max(1, ended + WAIT - Date.now())'
MADE = {'own-lose': ('own', [('store', *LOSE)]), 'pgboss-lose': ('pgboss', [('store', *LOSE)]), 'dbos-lose': ('dbos', [('store', *LOSE)]), 'x-old-lose': ('own', [('store', *LOSE)] + OLD),
        'x-forgets-result': ('own', [('own', 'while (!(await save(id, attempt, due, ok, at).then(() => true, () => false))) await sleep(200)', 'await save(id, attempt, due, ok, at).catch(() => {})')]),
        'x-no-turn': ('own', [('store', 'change = (id, to, isRunning, unlaunched) => turn(id, () => locked(', 'change = (id, to, isRunning, unlaunched) => (locked(')]),
        'x-no-guard': ('temporal', [('flow', 'await condition(() => !launching)', 'await condition(() => true)')]),
        'dbos-hold': ('dbos', [HOLD]), 'temporal-late': ('temporal', [LATE]),
        # the same three mistakes as in the adapters, planted in our own engine, and a delayed launch without a mistake
        'x-own-refuses-delete': ('own', [('store', "  if (to === 'deleted' && open && !isRunning()) {", "  if (to === 'deleted' && open && !isRunning()) throw new Error('busy')\n  if (to === 'deleted' && open && !isRunning()) {")]),
        'x-own-fresh-wait': ('own', [('own', 'sched.now < last.ended + WAIT', 'sched.now < Math.max(last.ended, Date.now() - process.uptime() * 1000) + WAIT')]), 'x-own-late-wait': ('own', [('own', 'save(id, attempt, due, ok, at)', 'save(id, attempt, due, ok, Date.now())')]),
        'own-late': ('own', [('own', GO, "  if (id === 's' && !globalThis.once) { globalThis.once = true; await sleep(5000) }\n" + GO)]),
        'x-own-late': ('own', [('own', GO, "  const go = async () => {\n" + GO + "  }\n  if (id === 's' && !globalThis.once) { globalThis.once = true; unlaunched.delete(id); sleep(5000).then(go); return sleep(2000) }      // a lease of 2 s, although the launch is still on its way\n  await go()\n")]),
        'x-temporal-lease': ('temporal', [('temporal', 'let latest = live.get(id)', 'if (attempt > 1) live.delete(id)\n    let latest = live.get(id)')]),      # as in our first version: a repeated delivery does not know what this process has run
        # the adapters as they were before the last review
        'x-old-dbos-delete': ('dbos', [('dbos', 'running.has(id), () => unlaunched.get(id))', 'running.has(id))')]), 'x-old-dbos-wait': ('dbos', [HOLD, ('dbos', FRESH, 'WAIT')]),
        'x-old-temporal-wait': ('temporal', [('flow', FRESH, 'WAIT')]), 'x-old-temporal-late': ('temporal', [LATE, ('temporal', "due > latest.due || due === latest.due && n > latest.n", "due !== latest.due || n !== latest.n")])}
LOST = ('pause', 'pause, then a failure', 'delete')
RUNS = [(e, c) for c in LOST for e in ('own-lose', 'pgboss-lose', 'dbos-lose', 'x-old-lose')] + [(e, c) for c in ('start in doubt', 'result in doubt') for e in SQL] + [('dbos', 'engine record in doubt')] + [(e, 'result rolled back') for e in SQL + ['x-forgets-result']]
RUNS += [(e, 'delete while a retry waits') for e in ALL + ['x-old-dbos-delete', 'x-own-refuses-delete']] + [(e, 'killed before a retry') for e in ('own', 'pgboss', 'dbos-hold', 'temporal', 'x-old-dbos-wait', 'x-own-fresh-wait')] + [(e, 'down past a retry') for e in ('own', 'pgboss', 'dbos-hold', 'temporal', 'x-old-dbos-wait', 'x-own-fresh-wait')] + [(e, 'late delivery') for e in ('temporal-late', 'x-old-temporal-late', 'own-late', 'x-own-late')]
RUNS += [(e, 'silent before a retry') for e in ALL + ['x-old-temporal-wait', 'x-own-late-wait']] + [(e, 'ends while silent') for e in ('own', 'temporal', 'x-temporal-lease')] + [('temporal', 'copy in doubt'), ('temporal-pg', 'engine record in doubt on PostgreSQL')] + [(e, 'store frozen') for e in ALL + ['x-forgets-result']] + [(e, 'slow launch') for e in ALL + ['x-no-turn', 'x-no-guard']] + [(e, 'crash loop') for e in ALL]
FROZEN = ('store frozen', 'silent before a retry', 'ends while silent')
# what a broken version has to be caught for; another complaint is not enough
WHY = {('x-old-lose', 'pause'): "history of 0 is ['interrupted', 'success'], success", ('x-old-lose', 'pause, then a failure'): "history of 0 is ['interrupted', 'failed', 'success'], success", ('x-old-lose', 'delete'): "history of 0 is ['interrupted'], unknown",
       ('x-forgets-result', 'result rolled back'): "history of 0 is ['interrupted', 'success']", ('x-forgets-result', 'store frozen'): 'started more than once', 'x-old-dbos-delete': "history of 0 is ['failed', 'success']", 'x-old-dbos-wait': 'planned', 'x-old-temporal-wait': 's after the failure, planned',
       'x-old-temporal-late': 'two commands at the same time', 'x-own-late': 'two commands at the same time', 'x-own-refuses-delete': "history of 0 is ['failed', 'success']", 'x-own-fresh-wait': 'planned', 'x-own-late-wait': 's after the failure, planned', 'x-temporal-lease': "history of 0 is ['interrupted', 'success']", 'x-no-turn': 'started after the confirmation', 'x-no-guard': 'started after the confirmation'}
if len(sys.argv) > 3: RUNS = [r for r in RUNS if r[1] in sys.argv[3].split(';')]
def sh(*a, t=60):
    r = sp.run(a, capture_output=True, text=True, timeout=t)
    if r.returncode: raise RuntimeError(f'{a}: {r.stderr}')
    return r.stdout.strip()
base = lambda e: MADE[e][0] if e in MADE else e.split('-pg')[0]
def one(k):
    e, case = RUNS[k]; b = base(e); END = {'crash loop': 42, 'slow launch': 42, 'store frozen': 60}.get(case, 26); d = f'{W}/{k}'; os.makedirs(d); [open(f'{d}/{x}', 'w').close() for x in 'sb']; c = f'{P}-{k}'; at = lambda: time.time() - A; until = lambda t: time.sleep(max(0, t - at())); bad = []; note = ''
    real = e == 'temporal-pg'      # Temporal on PostgreSQL
    pgc = P + ('-tpg' if real else '-db' if b == 'temporal' or case not in FROZEN else f'-db-{k}'); base_ = 't0' if real else f'd{k}'
    store = f'{P}-{"temporal" if b == "temporal" else "db"}' + (f'-{k}' if case in FROZEN else '-real' if real else '')
    env = dict(NAME=c, ANCHOR=A * 1000, DBOS__VMID='local', TEMPORAL=f'{store}:7233', DB=f'postgres://postgres:x@{P + "-db" if b == "temporal" else store}/d{k}', CMDS={'pause, then a failure': '1:0.3', 'crash loop': 'crash ' * 60, 'delete while a retry waits': '1:0.3', 'killed before a retry': '1:0.3', 'down past a retry': '1:0.3', 'ends while silent': '0:2', 'engine record in doubt on PostgreSQL': '0:1.2', 'silent before a retry': '1:2', 'late delivery': '0:6'}.get(case, ''))
    if case in ('killed before a retry', 'down past a retry', 'silent before a retry', 'delete while a retry waits'): env['WAIT'] = 8000
    if case == 'slow launch': env['GAP'] = 400
    if case == 'crash loop': env['OTHERS'] = '0:2'
    if b == 'temporal': env['BUNDLE'] = f'/app/{e + "-" if e in MADE else ""}flow-bundle.js'
    until(-12); sh('docker', 'run', '-d', '--init', '--name', c, '--network', P, '-p', '127.0.0.1::3000', '-v', f'{APP}:/app:ro', '-v', f'{d}:/ledger', *sum((['-e', f'{y}={z}'] for y, z in env.items()), []), 'node:24-bookworm-slim', 'node', f'/app/{b if real else e}.mjs'); owned.append(c)
    url = [None]
    def http(path, t=12):
        try:
            url[0] = url[0] or 'http://' + sh('docker', 'port', c, '3000').split('\n')[0] + '/'
            r = urllib.request.urlopen(urllib.request.Request(url[0] + path, method='POST' if '/' in path else 'GET'), timeout=t); return r.status, r.read()
        except urllib.error.HTTPError as x: return x.code, x.read()
        except (OSError, RuntimeError): return 0, b''
    gone = case.startswith('delete'); until_ = END - 6
    def ask(what):
        want = 409 if what == 'resume' and gone else 200
        while (code := http('s/' + what)[0]) not in (200, 409) and at() < until_: time.sleep(.05)
        if code != want: bad.append(f'{what}: {code}, not {want}')
        return at()
    for x in 'sb':
        while http(f'{x}/create')[0] != 200 and at() < 0: time.sleep(.1)
    if at() > 0: bad.append('not ready in time')
    if 'in doubt' in case or case == 'result rolled back':                                                             # PostgreSQL itself holds this one COMMIT back: saved, but neither visible nor answered, and its locks stay
        table, when, about = {'copy in doubt': ('history', 'insert', f"new.sched = 's' and new.key = 'occurrence {A * 1000}'"), 'engine record in doubt on PostgreSQL': ('executions', 'update', f"new.workflow_id = '{c}-s'"), 'start in doubt': ('attempt', 'insert', "new.sched = 's'"), 'result in doubt': ('attempt', 'update', "new.sched = 's' and new.state <> 'running'"), 'result rolled back': ('attempt', 'update', "new.sched = 's' and new.state <> 'running'"), 'engine record in doubt': ('dbos.operation_outputs', 'insert', "new.function_name = 'command' and new.workflow_uuid = 's first'")}[case]
        about += f' and clock_timestamp() between to_timestamp({A + .9}) and to_timestamp({A + 2.5})' if real else ''      # the command ends at 1.3 s, and nothing else is saved for this schedule around then
        act = f'if clock_timestamp() < to_timestamp({A + 3}) then perform pg_sleep(60); end if;' if 'rolled' in case else "perform set_config('synchronous_commit', 'on', true);"      # or: the transaction hangs until its time limit ends it
        about += f' and new.due = {A * 1000}' if table == 'attempt' else ''
        sh('docker', 'exec', pgc, 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-d', base_, '-qc', f"create function hold() returns trigger language plpgsql as $$ begin {act} return null; end $$; create trigger hold after {when} on {table} for each row when ({about}) execute function hold()")
        if at() > 0: bad.append('not ready in time')
    lines = lambda x: [l.split() for l in open(f'{d}/{x}') if l.endswith('\n')]
    starts = lambda x='s': [(round(int(l[1]) / 1000 - A), int(l[2]) / 1000 - A, l[3]) for l in lines(x) if l[0] == 'S']
    def history(x='s'):
        while (r := http(x))[0] != 200 and at() < END + 8: time.sleep(.2); url[0] = None
        return json.loads(r[1])
    r = lambda x: round(x / 1000 - A)
    iso = lambda d: datetime.datetime.fromtimestamp(A + d, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
    def judge(want, last, n):                                                          # the end of occurrence 0, the exact keys of both schedules, and both schedules go on
        H = history(); st = starts(); got = [a['state'] for a in H['attempts'] if r(a['due']) == 0]; end = next((o['state'] for o in H['occurrences'] if r(o['due']) == 0), None)
        if got != want or end != last: bad.append(f'history of 0 is {got}, {end}')
        if (m := len([1 for d, *_ in st if d == 0])) != n: bad.append(f'{m} starts of 0, not {n}')
        if (x := [(d, q) for y in 'sb' for d, _, q in starts(y) if q != f'{y}/{iso(d)}']): bad.append(f'wrong keys: {x}')
        if (x := sorted({d for d, *_ in st if d and [y for y, *_ in st].count(d) > 1})) or n < 2 and m > 1: bad.append(f'started more than once: {x or [0]}')
        if not gone and st[-1][0] < END - 5: bad.append('the schedule did not go on')
        if case not in FROZEN and not real and [d for d, *_ in starts('b')] != [*range(0, END, 3)][:len(starts('b'))] or starts('b')[-1][0] < END - 5 : bad.append(f"neighbour {[d for d, *_ in starts('b')]}")
        return f"starts {[(d, round(t, 1)) for d, t, _ in st][:4]}; history of 0: {got}, {end}"
    on_time = lambda: any(d == 3 and t < 4 for d, t, _ in starts('b')) or bad.append('the neighbour waited too')
    waiting = lambda: int(sh('docker', 'exec', pgc, 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-qtAc', f"select count(*) from pg_stat_activity where wait_event = 'SyncRep' and datname = '{base_}'"))
    def release():
        if not waiting(): bad.append('not the planned sequence: no COMMIT was held back')
        sh('docker', 'exec', pgc, 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-qc', f"select pg_terminate_backend(pid) from pg_stat_activity where wait_event = 'SyncRep' and datname = '{base_}'"); return at()
    if case in LOST:
        until(.7); seen = [a['state'] for a in history()['attempts'] if r(a['due']) == 0]
        if seen != ['running'] or starts(): bad.append(f'not the planned sequence: {seen} {starts()}')       # saved, but nothing launched
        ok = ask(case.split(',')[0])
        if any(t <= ok for _, t, _ in starts()): bad.append('not the planned sequence: launched before the confirmation')
        until(5); sent = at(); ask('resume'); until(END)
        if any(t < (99 if gone else sent) for _, t, _ in starts()): bad.append('started during the pause or after the deletion')       # read again at the end, for the whole interval
        note = f'{case.split(",")[0]} confirmed at {ok:.1f} s; ' + judge(*{'pause': (['success'], 'success', 1), 'pause, then a failure': (['failed', 'success'], 'success', 2), 'delete': (['not started'], 'not started', 0)}[case])
    if case == 'start in doubt':
        until(1.2); early = len(starts()); first = http('s/pause')[0]; until(5); on_time(); free = release(); ok = ask('pause'); until(8); sent = at(); ask('resume'); until(END)
        if early or first == 200: bad.append(f'launched {early} or paused ({first}) while the COMMIT was in doubt')
        if any(t < sent for _, t, _ in starts()) and any(ok < t < sent for _, t, _ in starts()): bad.append('started during the pause')
        x = [t for d, t, _ in starts() if d == 0]
        if x and x[0] < free - .1: bad.append(f'launched at {x[0]:.1f} s, but the COMMIT was in doubt until {free:.1f} s')
        note = f'in doubt until {free:.1f} s, first answer to the pause {first}, paused {ok:.1f} to {sent:.1f} s; ' + judge(['success'], 'success', 1)
    if real:
        until(3); ended_ = [int(l[2]) / 1000 - A for l in lines('s') if l[0] == 'E']; held = waiting(); until(5); free = release(); until(END)
        if len(ended_) != 1 or not held: bad.append(f'not the planned sequence: ends {ended_}, {held} COMMITs held back')
        note = f"command ended at {(ended_ or [0])[0]:.1f} s, in doubt until {free:.1f} s; " + judge(['success'], 'success', 1) + f"; starts of the neighbour {[(d, round(t, 1)) for d, t, _ in starts('b')][:4]}"
    if case == 'ends while silent':
        until(1.5); sh('docker', 'pause', store); until(6); sh('docker', 'unpause', store); until(END); note = judge(['success'], 'success', 1)
        if len(x := [int(l[2]) / 1000 - A for l in lines('s') if l[0] == 'E' and int(l[1]) == A * 1000]) < 1 or not 1.5 < x[0] < 6: bad.append(f'not the planned sequence: ended at {x}')
    if case == 'down past a retry':                                                    # the planned time passes while the service is down, so the retry is late, but must not wait again
        until(2); sh('docker', 'kill', '-s', 'KILL', c); until(12); url[0] = None; sh('docker', 'start', c); until(END)
        fail = [int(l[2]) / 1000 - A for l in lines('s') if l[0] == 'E' and l[3] == '1']; x = [t for d, t, _ in starts() if d == 0]
        if len(fail) != 1 or not fail[0] < 2: bad.append(f'not the planned sequence: failed at {fail}')
        got = [a['state'] for a in history()['attempts'] if r(a['due']) == 0]; note = f'planned at {fail[0] + 8:.1f} s, down until 12 s, retry at {[round(t, 1) for t in x[1:]]} s' if fail else ''
        if got != ['failed', 'success'] or len(x) != 2: bad.append(f'history of 0 is {got}, {len(x)} starts')
        elif not 12 < x[1] < 17: bad.append(f'retry at {x[1]:.1f} s, although it was planned for {fail[0] + 8:.1f} s and the service was back at 12 s')
    if case in ('result in doubt', 'engine record in doubt', 'copy in doubt'):
        until(5); on_time(); free = release(); until(END); note = f'in doubt until {free:.1f} s; ' + judge(['success'], 'success', 1)
    if case == 'result rolled back':
        until(2); seen = [a['state'] for a in history()['attempts'] if r(a['due']) == 0]; until(END); note = f'at 2 s: {seen}; ' + judge(['success'], 'success', 1)
        if seen != ['running'] or len([1 for l in lines('s') if l[0] == 'E' and int(l[1]) == A * 1000 and int(l[2]) / 1000 - A < 2]) != 1: bad.append(f'not the planned sequence: {seen}')      # the command has ended, but the result is not saved
    if case == 'delete while a retry waits':
        until(3); ok = ask('delete'); until(5); ask('resume'); until(END); note = f'deleted at {ok:.1f} s; ' + judge(['failed'], 'failed', 1)
    if case in ('killed before a retry', 'silent before a retry'):
        if 'killed' in case: until(2); sh('docker', 'kill', '-s', 'KILL', c); time.sleep(2); url[0] = None; sh('docker', 'start', c)
        else: until(1.5); sh('docker', 'pause', store); until(6); sh('docker', 'unpause', store)
        until(END); fail = [int(l[2]) / 1000 - A for l in lines('s') if l[0] == 'E' and l[3] == '1']; x = [t for d, t, _ in starts() if d == 0]
        if len(fail) != 1 or not (fail[0] < 2 if 'killed' in case else 1.5 < fail[0] < 6): bad.append(f'not the planned sequence: failed at {fail}')
        H = history(); got = [a['state'] for a in H['attempts'] if r(a['due']) == 0]; note = f'retry {x[1] - fail[0]:.1f} s after the failure' if len(x) > 1 and fail else f'starts of 0 at {x}'
        if got != ['failed', 'success'] or len(x) != 2: bad.append(f'history of 0 is {got}, {len(x)} starts')
        elif not 7.9 < x[1] - fail[0] < 9.2: bad.append(f'retry {x[1] - fail[0]:.1f} s after the failure, planned after 8 s')
    if case == 'late delivery':
        until(END); ev = [(l[0], int(l[2]) / 1000 - A) for l in lines('s')]; busy = 0
        for w, t in ev:
            busy += 1 if w == 'S' else -1
            if busy > 1: bad.append(f'two commands at the same time at {t:.1f} s'); break
        note = judge(['interrupted', 'success'] if b == 'temporal' else ['success'], 'success', 1)
    if case == 'store frozen':
        for i, off in enumerate([-.05, .0, .03, .28, .32, .36]):                       # around the start and around the end of a command that takes 0.3 s
            until(6 * i + 3 + off); sh('docker', 'pause', store); time.sleep(2.2); sh('docker', 'unpause', store)
        until(END); H = history(); st = starts(); n = {d: [x for x, *_ in st].count(d) for d, *_ in st}; at_ = {d: [a['state'] for a in H['attempts'] if r(a['due']) == d] for d in n}
        if len(n) < 19: bad.append(f'only {len(n)} due times ran')
        note = f'{len(st)} starts of {len(n)} due times, 6 freezes, longest time without a start {max((b - a for (_, a, _), (_, b, _) in zip(st, st[1:])), default=0):.1f} s'
        if (x := [d for d in n if n[d] > 1]): bad.append(f'started more than once: {x}')
        if (x := {d: s for d, s in at_.items() if s != ['success'] and d < END - 4}): bad.append(f'history differs from the ledger: {x}')
        cover = [r(o['due']) for o in H['occurrences']] + [y for g in H['gaps'] for y in range(r(g['first']), r(g['last']) + 1, 3)]
        if (x := [d for d in range(0, END - 4, 3) if cover.count(d) != 1]): bad.append(f'not counted once: {x}')
        if len({d for d, *_ in starts('b')}) < 6 or starts('b')[-1][0] < END - 5: bad.append('the second schedule stopped')
    if case == 'slow launch':                                                          # 0.4 s between the decision and the launch
        late = []
        for i in range(12):
            until(3 * i + .08 * i); ok = ask('pause'); until(3 * i + 1.7); late += [round(t - ok, 2) for _, t, _ in starts() if t > ok + .15]; ask('resume')
        until(END); note = f'12 pauses, {len(starts())} starts'
        if late: bad.append(f'started after the confirmation: {len(late)} times, by up to {max(late)} s')
        if len(starts()) < 4: bad.append('too few starts to prove anything')
    if case == 'crash loop':
        while at() < END:
            if sh('docker', 'inspect', '-f', '{{.State.Running}}', c) == 'false': url[0] = None; sh('docker', 'start', c)
            time.sleep(.1)
        done = [l for l in lines('b') if l[0] == 'E']; note = f'{len(starts())} starts of the crashing command, {len(starts("b"))} starts and {len(done)} ends of the healthy one'
    res[k] = (bad, note); logs = sp.run(['docker', 'logs', c], capture_output=True, text=True); open(d + '/out', 'w').write(logs.stdout + logs.stderr)
def db(n): sh('docker', 'run', '-d', '--name', n, '--network', P, '-e', 'POSTGRES_PASSWORD=x', 'postgres:17-alpine', '-c', 'max_connections=600', '-c', 'synchronous_standby_names=nobody', '-c', 'synchronous_commit=local'); owned.append(n)
def temporal(n): sh('docker', 'run', '-d', '--name', n, '--network', P, 'temporalio/temporal:1.11.0', 'server', 'start-dev', '--ip', '0.0.0.0', '--headless', '--log-level', 'error'); owned.append(n)
try:
    for name, (b, edits) in MADE.items():
        files = {f: open(f'{APP}/{f}.mjs').read() for f in [b, 'flow' if b == 'temporal' else 'store']}
        for f, a, t in edits: assert files[f].count(a) == 1, (name, a); files[f] = files[f].replace(a, t)
        for f, t in files.items(): open(f'{APP}/{name}{"" if f == b else "-" + f}.mjs', 'w').write(t.replace('./store.mjs', f'./{name}-store.mjs'))
    sh('docker', 'network', 'create', P); db(P + '-db'); temporal(P + '-temporal')
    if any(e == 'temporal-pg' for e, _ in RUNS): import temporalpg; temporalpg.start(P, [P + '-temporal-real'], sh, owned)
    for k, (e, c) in enumerate(RUNS): c in FROZEN and (temporal if base(e) == 'temporal' else db)(f'{P}-{"temporal" if base(e) == "temporal" else "db"}-{k}')
    flows = ['flow'] + [f'{n}-flow' for n, (b, _) in MADE.items() if b == 'temporal']
    js = "import('@temporalio/worker').then(async w=>{for(const f of " + json.dumps(flows) + ")require('fs').writeFileSync(f+'-bundle.js',(await w.bundleWorkflowCode({workflowsPath:'/app/'+f+'.mjs'})).code)})"
    sh('docker', 'run', '--rm', '-v', f'{APP}:/app', '-w', '/app', 'node:24-bookworm-slim', 'node', '-e', js)
    for k, (e, case) in enumerate(RUNS):
        n = P + '-db' + (f'-{k}' if case in FROZEN and base(e) != 'temporal' else '')
        for _ in range(80):
            if sp.run(['docker', 'exec', n, 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-qc', f'create database d{k}'], capture_output=True).returncode == 0: break
            time.sleep(.25)
    A = int(time.time()) + 14; T = [threading.Thread(target=one, args=(k,)) for k in range(len(RUNS))]; [t.start() for t in T]; [t.join() for t in T]; good = True
    for k, (e, case) in enumerate(RUNS):
        bad, note = res.get(k, (['CRASHED'], '')); why = WHY.get((e, case), WHY.get(e)); good &= (any(why in b for b in bad) if e.startswith('x-') else not bad) and not any('not the planned' in b or 'too few' in b or 'ready' in b for b in bad); print(f'{case:36} {e:20} {note}  ->  {"ok" if not bad else "; ".join(bad)}')
    print('expected verdicts:', good)
finally:
    for c in owned: sp.run(['docker', 'unpause', c], capture_output=True); sp.run(['docker', 'rm', '-f', '-v', c], capture_output=True)
    for n in ('', '-inner'): sp.run(['docker', 'network', 'rm', P + n], capture_output=True)
sys.exit(0 if good else 1)
