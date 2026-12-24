# Q07 v5: the rules for commands, seen from outside, in the proposed deployment. Usage: python3 checks.py <empty work dir> <prefix>   (CASE=<part of a name> runs only that case)
import json, os, subprocess as sp, sys, threading, time, urllib.request, uuid
W, P = os.path.abspath(sys.argv[1]), sys.argv[2]; HERE = os.path.dirname(os.path.abspath(__file__)); APP = f'{HERE}/app'; RUN = 'q07-run=' + uuid.uuid4().hex; res = {}; END = 26; good = False; net = False
RIGHTS = ['--cap-drop', 'ALL', '--cap-add', 'SETUID', '--cap-add', 'SETGID', '--security-opt', 'no-new-privileges']
HELPER = '''setsid env -i sh -c '(trap "" TERM; exec 9>/tmp/lock; flock 9 && echo locked >> /ledger/locked; while :; do date +%s%3N >> /ledger/helper; sleep .1; done) & exit' & while ! grep -q locked /ledger/locked; do sleep .05; done'''      # stays behind in a new session, without environment, deaf to TERM, and really holds a lock
CHECK = 'flock -n /tmp/lock true || echo "OVERLAP $n" >> /ledger/overlap; '
E_ = lambda s, c=0: f'sleep {s}; echo "E $(date +%s%3N) {c}" >> /ledger/$ID; exit {c}'
once = lambda first: {'s0': CHECK + f'if [ $n = 1 ]; then {HELPER}; {first}; fi; {E_(.3)}'}
SIGN = 'while :; do date +%s%3N >> /ledger/last; sleep .05; done'
F, S, T, I = ('failed', 'exit 1'), ('success', 'exit 0'), ('failed', 'time limit'), ('interrupted', None); BIG = 'true #BIG'
# commands, number of schedules, settings of the service, expected attempts of due time 0
C = {'helper stays behind, then a retry': (once(E_(0, 1)), 2, {}, [F, S]),
     'hangs, deaf to TERM': (once('trap "" TERM; ' + SIGN), 2, {'LIMIT': 3000}, [T, S]),
     'fork bomb until the time limit': (once('f(){ f|f& }; f; while :; do :; done'), 2, {'LIMIT': 7000}, [T, S]),
     'two of four hang, two places': ({'s0': SIGN, 's1': SIGN}, 4, {'SLOTS': 2, 'LIMIT': 3000}, None),
     'one place, a retry waits': ({'s0': f'if [ $n = 1 ]; then {E_(.3, 1)}; fi; {E_(.3)}'}, 2, {'SLOTS': 1, 'WAIT': 7000}, [F, S]),
     'cannot be launched, one place': ({'s0': BIG}, 2, {'SLOTS': 1}, [('not started', 'E2BIG')]),
     'cannot be launched, not saved for 8 s': ({'s0': BIG}, 2, {'SLOTS': 1}, [('not started', 'E2BIG')]),
     'process table kept full until the limit': ({'s0': f'if [ $n = 1 ]; then exec bash -c "while :; do sleep 600 & done"; fi; {E_(.3)}'}, 2, {'LIMIT': 5000}, [T, S]),
     'reply lost after a failure, deleted': ({'s0': E_(.3, 1)}, 2, {}, [F]),
     'process list not readable for 8 s': (once(E_(.3)), 2, {'SLOTS': 2}, [S]),
     'clean-up blocked for 8 s, one place': (once(E_(.3)), 2, {'SLOTS': 1}, [S]),
     'clean-up blocked for 8 s, two places': (once(E_(.3)), 2, {'SLOTS': 2}, [S]),
     'blocked, killed after the result is visible': (once(E_(.3)), 2, {}, [S]),
     'blocked after a failure, deleted': (once(E_(.3, 1)), 2, {}, [F]),
     'blocked after a failure, paused': (once(E_(.3, 1)), 2, {}, [F, S]),
     'deleted while it runs, then killed': (once(E_(20)), 2, {}, [I]),
     'signals forbidden from outside, then recreated': (once(E_(.3)), 1, {}, [S]),
     'database gone when the command ends': (once(E_(1.5)), 2, {}, [S]),
     'service process killed, under init': (once(E_(20)), 2, {}, [I, S]),
     'service killed, it is process 1': (once(E_(20)), 2, {}, [I, S]),
     'shell loop restarts the service': (once(E_(20)), 2, {}, [])}
STATE = "('/ledger/no-signals')"; KILL = "await go(uid) === 0"; DONE = 'killed && over() && rest === 0'
DELETES = lambda what: ('r.statusCode = await change(id, to,', "r.statusCode = to === 'deleted' && WHAT.has(id) ? await pool.query(`update sched set state = 'deleted' where id = $1`, [id]).then(() => 200) : await change(id, to,".replace('WHAT', what))
X = {'x-never-kills': ('helper stays behind, then a retry', [(DONE, 'over()'), (KILL, 'true')], 'overlap'),
     'x-group-only': ('helper stays behind, then a retry', [(KILL, "(() => { try { process.kill(-pid.get(uid), 'SIGKILL') } catch {} return true })()"), ('&& rest === 0', ''), ('const busy =', 'const pid = new Map(), busy ='), ('running.set(id, next.id); unlaunched', 'running.set(id, next.id); pid.set(next.uid, child.pid); unlaunched')], 'overlap'),
     'x-waits-for-close': ('helper stays behind, then a retry', [("child.on('exit', (code, signal) => r(signal ?? code)))", "child.on('close', (code, signal) => r(signal ?? code)))")], 'attempts of 0'),
     'x-lonely-is-blocked': ('service killed, it is process 1', [(" || { sleep 1 & kill -9 -1 && { wait; exit 0; }; exit 1; }", '')], 'did not go on'),
     'x-no-limit': ('hangs, deaf to TERM', [('}, LIMIT)', '}, 1e8)')], 'attempts of 0'),
     'x-only-says-limit': ('hangs, deaf to TERM', [('clean(id, uid, () => over) }, LIMIT)', 'setTimeout(() => clean(id, uid, () => over), 1500) }, LIMIT)'), ('const end = await ended(child)', "const end = await Promise.race([ended(child), sleep(LIMIT + 20).then(() => 'SIGKILL')])")], 'really ended'),
     'x-waiting-retry-takes-place': ('one place, a retry waits', [('now >= since(s) &&', '(s.owed || now >= since(s)) &&'), ('  const next = await decide(id)\n', '  let next = await decide(id); while (!next) { await sleep(50); next = await decide(id) }\n')], 'neighbour could not run'),
     'x-retries-launch-forever': ('cannot be launched, one place', [('if (PERMANENT.includes(e.code)) return', 'if (false) return'), ('later.set(id, Date.now() + 1000); ', '')], 'attempts of 0'),
     'x-unsaved-keeps-place': ('cannot be launched, not saved for 8 s', [('  taken--\n  await until(() => turn(', '  await until(() => turn('), ('  waiting.delete(id); busy.delete(id)', '  taken--; waiting.delete(id); busy.delete(id)')], 'neighbour could not run'),
     'x-nothing-prepared': ('process table kept full until the limit', [('    spares.set(next.uid, await prepare(next.uid))\n', '')], 'ended after 1'),
     'x-one-key': ('helper stays behind, then a retry', [("{SCHEDULER_IDEMPOTENCY_KEY: `${id}/${new Date(due).toISOString()}`}", "{SCHEDULER_IDEMPOTENCY_KEY: `${id}/1`}")], 'wrong key'),
     'x-trusts-memory': ('reply lost after a failure, deleted', [DELETES('running')], 'still open'),
     'x-unreadable-is-empty': ('process list not readable for 8 s', [('catch { return null }', 'catch { return 0 }')], 'not visible'),
     'x-ignores-block': ('clean-up blocked for 8 s, two places', [('> 1000) blocked.set', '> 1000) break\n    if (false) blocked.set')], 'overlap'),
     'x-hides-block': ('clean-up blocked for 8 s, two places', [('blocked: blocked.get(id) ?? null,', 'blocked: null,')], 'not visible'),
     'x-gives-place-away': ('clean-up blocked for 8 s, one place', [('  const since = Date.now()\n  for (;;) {', '  const since = Date.now(); taken--\n  for (;;) {'), ('blocked.delete(id); taken--; busy', 'blocked.delete(id); busy')], 'at the same time'),
     'x-saves-late': ('blocked, killed after the result is visible', [('  const code = typeof end', '  while (busy.has(id)) await sleep(20)\n  const code = typeof end')], 'result not visible'),
     'x-delete-waits': ('blocked after a failure, deleted', [DELETES('busy')], 'still open'),
     'x-forgets-deleted': ('deleted while it runs, then killed', [(" or l.owed`", '`')], 'still open'),
     'x-ignores-failed-kill': ('signals forbidden from outside, then recreated', [(DONE, 'over()')], 'overlap'),
     'x-cleans-after-saving': ('database gone when the command ends', [('  if (!limit) clean(id, uid, () => over)', '  const cleanLater = () => clean(id, uid, () => over)'), ('end === 0, at, why, code))\n}', 'end === 0, at, why, code))\n  cleanLater()\n}')], 'helper lived on'),
     'x-forgets-unsaved': ('database gone when the command ends', [('await until(() => save(id, attempt, due, end === 0, at, why, code))', 'await save(id, attempt, due, end === 0, at, why, code).catch(() => {}); running.delete(id)')], 'attempts of 0'),
     'x-no-check': ('shell loop restarts the service', [("if (problem) {", "if (false) {")], 'overlap')}
RUNS = [('engine', c) for c in C] + [(x, X[x][0]) for x in X]
if os.environ.get('CASE'): RUNS = [r for r in RUNS if os.environ['CASE'] in r[1]]
def sh(*a, t=60):
    r = sp.run(a, capture_output=True, text=True, timeout=t)
    if r.returncode: raise RuntimeError(f'{a}: {r.stderr}')
    return r.stdout.strip()
def one(k):
    try: check(k)
    except Exception as e: res[k] = ([f'CRASHED {type(e).__name__} {e}'[:300]], '')
def check(k):
    e, case = RUNS[k]; cmds, count, extra, want = C[case]; d = f'{W}/{k}'; os.makedirs(d); os.chmod(d, 0o777); c = f'{P}-{k}'; at = lambda: time.time() - A; until = lambda t: time.sleep(max(0, t - at())); bad = []; note = ''; url = [None]
    ids = [f's{i}' for i in range(count)]; [open(f'{d}/{i}', 'w').close() or os.chmod(f'{d}/{i}', 0o666) for i in ids + ['locked']]
    cmds = {i: f'ID={i}; ' + (cmds.get(i) or cmds.get('all') or E_(.3)) for i in ids}; denied = case.startswith('signals'); blocks = 'blocked' in case; loop = case.startswith('shell loop')
    if 'not saved' in case: open(f'{d}/no-save', 'w').close()
    if blocks: open(f'{d}/no-signals', 'w').close()
    if case.startswith('process list'): open(f'{d}/no-list', 'w').close()
    entry = ['sh', '-c', f'while :; do node /app/{e}.mjs; sleep .5; done'] if loop else ['node', f'/app/{e}.mjs']
    def up(*more): url[0] = None; sh('docker', 'run', '-d', *([] if 'process 1' in case else ['--init']), '--label', RUN, *RIGHTS, '--pids-limit', '250', '--memory', '300m', '--cpus', '2', '--name', c, '--network', P, '-p', '127.0.0.1::3000', '-v', f'{APP}:/app:ro', '-v', f'{d}:/ledger', '-e', f'ANCHOR={A * 1000}', '-e', f'DB=postgres://postgres:x@{P}-db/d{k}', '-e', f'COMMANDS={json.dumps(cmds)}', *sum((['-e', f'{x}={y}'] for x, y in extra.items()), []), *more, 'node:24-bookworm-slim', *entry)
    def http(path, post=False):
        try: url[0] = url[0] or 'http://' + sh('docker', 'port', c, '3000').split('\n')[0] + '/'; return json.loads(urllib.request.urlopen(urllib.request.Request(url[0] + path, method='POST' if post else 'GET'), timeout=5).read() or 'true')
        except Exception: return None
    def sql(q, db='postgres'): return sh('docker', 'exec', P + '-db', 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-Atqc', q, db)
    def process(): sp.run(['docker', 'exec', c, 'sh', '-c', 'for p in /proc/[0-9]*; do tr "\\0" " " < $p/cmdline | grep -q "^node /app" && kill -9 ${p#/proc/}; done; true'], capture_output=True)      # the shell dies with the container
    r = lambda x: round(x / 1000 - A); states = lambda H: [(a['state'], a['why']) for a in (H or {'attempts': []})['attempts'] if r(a['due']) == 0]; occ = lambda H: next((o['state'] for o in H['occurrences'] if r(o['due']) == 0), None)
    lines = lambda f: [int(l) for l in open(f'{d}/{f}') if l.endswith('\n')] if os.path.exists(f'{d}/{f}') else []
    until(-9); up(*(['--security-opt', f'seccomp={HERE}/no-signals.json'] if denied else []))
    if loop and e == 'engine':
        time.sleep(4); log = sp.run(['docker', 'logs', c], capture_output=True, text=True).stdout; until(6); ok = 'REFUSED: the service has to be process 1' in log and not os.path.getsize(f'{d}/s0'); res[k] = ([] if ok else ['did not refuse'], 'refuses to run, no command started'); return
    for i in ids:
        while not http(f'{i}/create', True) and at() < 0: time.sleep(.1)
    if at() > 0: bad.append('not ready in time')
    if case.startswith('process list'):
        until(5); b = (http('s0') or {}).get('blocked'); bad += [] if b and 'could not be checked' in b['reason'] else [f'block not visible: {b}']; until(8); os.remove(f'{d}/no-list'); bad += ['started while nobody could check'] if any(1 < int(l.split()[2]) / 1000 - A < 8 for l in open(f'{d}/s0') if l[0] == 'S') else []
    if blocks or denied:
        until(5); H = http('s0'); b = (H or {}).get('blocked')
        if not b or 'could not be ended' not in b['reason']: bad.append(f'block not visible: {b}')
        if states(H) != want[:1]: bad.append(f'result not visible while blocked: {states(H)}')
        if 'one place' in case and os.path.getsize(f'{d}/s1'):
            t = [int(l.split()[2]) / 1000 - A for l in open(f'{d}/s1') if l[0] == 'S']; bad += ['two at the same time, one place'] if any(1 < x < 8 for x in t) else []
    if 'not saved' in case:
        until(5); t0 = time.time(); ok = http('s0/pause', True) and http('s0/resume', True); bad += [] if ok and time.time() - t0 < 4 else ['requests not answered']; until(8); os.remove(f'{d}/no-save')
        if not any(1 < int(l.split()[2]) / 1000 - A < 7.5 for l in open(f'{d}/s1') if l[0] == 'S'): bad.append('neighbour could not run meanwhile')
    if case.startswith('reply'):
        open(f'{d}/lose-reply', 'w').close(); until(1.5); bad += [] if http('s0/delete', True) else ['request refused']; H = http('s0')
        if states(H) != [F]: bad.append(f'not the planned sequence: {states(H)}')
        if occ(H) != 'failed': bad.append(f'after the deletion: {"still open" if occ(H) == "open" else occ(H)}')
    if case.startswith('clean-up'):
        until(7.9)
        if 'one place' in case and any(1 < int(l.split()[2]) / 1000 - A < 8 for l in open(f'{d}/s1') if l[0] == 'S'): bad.append('two at the same time, one place')
        os.remove(f'{d}/no-signals')
    if 'visible' in case: until(5.2); process(); os.remove(f'{d}/no-signals'); time.sleep(.7); url[0] = None; sh('docker', 'start', c)
    if denied: until(5.2); sh('docker', 'rm', '-f', c); up()
    if case.startswith('blocked after'):
        until(5.2); t1 = at(); ok = http(f's0/{"delete" if "deleted" in case else "pause"}', True); H = http('s0')
        if not ok: bad.append('request refused')
        if 'deleted' in case and occ(H) != 'failed': bad.append(f'after the deletion: {"still open" if occ(H) == "open" else occ(H)}')
        until(8); os.remove(f'{d}/no-signals'); until(13); note = 'request confirmed, '
        if any(int(l.split()[2]) / 1000 - A > t1 for l in open(f'{d}/s0') if l[0] == 'S'): bad.append('start after the confirmation')
        if 'paused' in case: http('s0/resume', True)
    if case.startswith('deleted'): until(1.5); bad += [] if http('s0/delete', True) else ['request refused']; until(2.5); process(); time.sleep(.7); url[0] = None; sh('docker', 'start', c)
    if case.startswith('database'):
        until(1); sql(f'alter database d{k} allow_connections false; select pg_terminate_backend(pid) from pg_stat_activity where datname = \'d{k}\''); until(7); bad += [] if any(1.2 < x / 1000 - A < 1.7 for x in lines('helper')) else ['not the planned sequence: no helper']; alive = [x for x in lines('helper') if x / 1000 - A > 2.6]
        if alive: bad.append(f'helper lived on without the database')
        until(8); sql(f'alter database d{k} allow_connections true')
    if case.startswith('service') or loop:
        until(2.5); bad += [] if any(x / 1000 - A > 2 for x in lines('helper')) else ['not the planned sequence: no helper']
        if 'process 1' in case: sh('docker', 'kill', '-s', 'KILL', c)
        else: process()
        dead = time.time() * 1000 + 300; time.sleep(.7); url[0] = None
        if not loop: sh('docker', 'start', c)
        until(12)
        if any(x > dead for x in lines('helper')) and not loop: bad.append('helper survived')
    until(END); H = {i: http(i) for i in ids}; L = {i: [l.split() for l in open(f'{d}/{i}') if l.endswith('\n')] for i in ids}; st = {i: [(r(int(l[1])), int(l[2]) / 1000 - A) for l in L[i] if l[0] == 'S'] for i in ids}; ends = {i: sum(l[0] == 'E' and l[2] == '0' for l in L[i]) for i in ids}
    H0 = H['s0']; n0 = [round(t, 1) for due, t in st['s0'] if due == 0]
    if os.path.exists(f'{d}/overlap'): bad.append('overlap with the last run')
    if HELPER in cmds['s0'] and not os.path.getsize(f'{d}/locked'): bad.append('not the planned sequence: no lock')
    for i in ids:
        bad += [f'wrong key of {i}: {l[3]}' for l in L[i] if l[0] == 'S' and l[3] != f'{i}/' + time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime(int(l[1]) / 1000))][:1]
        saved = sum(a['state'] == 'success' for a in (H[i] or {'attempts': []})['attempts'])
        if not loop and not ends[i] - 1 <= saved <= ends[i]: bad.append(f'{i}: {ends[i]} successful runs, {saved} saved')
    if loop: res[k] = (bad, 'the service runs under a shell loop'); return
    if want is None:      # two hang all the time, two are healthy
        note = f'completed: {[ends[i] for i in ids]}, starts: {[len(st[i]) for i in ids]}'; bad += [f'healthy schedules completed {ends["s2"]} and {ends["s3"]} times'] if min(ends['s2'], ends['s3']) < 7 else []; together = sum(any(abs(t - u) < 1 for _, u in st['s1']) for _, t in st['s0']); note += f', hanging together {together} times'; bad += [] if together >= 3 else ['not the planned sequence: never hanging together']; res[k] = (bad, note); return
    if states(H0) != want: bad.append(f'attempts of 0: {states(H0)}')
    if len(n0) != sum(w[0] != 'not started' for w in want): bad.append(f'0 started {len(n0)} times: {n0}')
    if len({l[3] for l in L['s0'] if l[0] == 'S' and r(int(l[1])) == 0}) > 1: bad.append('two keys for one due time')
    if want[0] == T and states(H0)[:1] == [T]:
        a = H0['attempts'][0]; ran = a['ended'] / 1000 - A - n0[0]; note += f'ended after {ran:.1f} s, '
        if a['code'] != 'SIGKILL': bad.append(f'real end recorded as {a["code"]}')
        if not extra['LIMIT'] / 1000 - .1 <= ran <= extra['LIMIT'] / 1000 + 1: bad.append(f'ended after {ran:.1f} s')
        if lines('last'):
            real = lines('last')[-1] / 1000 - A - n0[0]; note += f'last sign of life after {real:.1f} s, '; bad += [] if 2.7 <= real <= 3.4 else [f'really ended after {real:.1f} s']
    if 'bomb' in case:
        full = int(sh('docker', 'exec', c, 'cat', '/sys/fs/cgroup/pids.events').split()[-1]); note += f'container full {full} times, '; bad += [] if full >= 100 else ['not the planned sequence: never full']
    if 'kept full' in case:
        full = int(sh('docker', 'exec', c, 'cat', '/sys/fs/cgroup/pids.events').split()[-1]); note += f'container full {full} times, '; bad += [] if full else ['not the planned sequence: never full']
    note += f'0 started at {n0}, all starts {[x for x, _ in st["s0"]]}, neighbour {ends.get("s1")}'
    if 'deleted' in case:
        if len(st['s0']) != 1: bad.append('start after the deletion')
        if occ(H0) != ('unknown' if 'killed' in case else 'failed'): bad.append(f'at the end: {"still open" if occ(H0) == "open" else occ(H0)}')
        note += f', ends as {occ(H0)}'
    elif 'launched' not in case and (not st['s0'] or st['s0'][-1][0] < END - 5): bad.append('did not go on')
    need = 6 if 'kept full' in case else 6 if 'one place' in case and blocks else 6 if 'database' in case else 7 if 'illed' in case or 'process 1' in case or 'bomb' in case else 8
    if count > 1 and ends['s1'] < need: bad.append(f'neighbour completed {ends["s1"]} times')
    if case.startswith('one place') and not any(due == 3 and t < 4.5 for due, t in st['s1']): bad.append('neighbour could not run while the retry waited')
    res[k] = (bad, note); l = sp.run(['docker', 'logs', c], capture_output=True, text=True); open(f'{d}.log', 'w').write(l.stdout + l.stderr + '\n' + json.dumps(H))
try:
    src = open(f'{APP}/engine.mjs').read()
    for x, (_, edits, _) in X.items():
        s = src
        for a, b in edits: assert s.count(a) == 1, (x, a, s.count(a)); s = s.replace(a, b)
        open(f'{APP}/{x}.mjs', 'w').write(s)
    sh('docker', 'network', 'create', '--label', RUN, P); net = True; sh('docker', 'run', '-d', '--label', RUN, '--name', P + '-db', '--network', P, '-e', 'POSTGRES_PASSWORD=x', 'postgres:17-alpine', '-c', 'max_connections=900')
    while sp.run(['docker', 'exec', P + '-db', 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-qc', 'select 1'], capture_output=True).returncode: time.sleep(.25)
    sh('docker', 'exec', P + '-db', 'sh', '-c', ' && '.join(f'createdb -h 127.0.0.1 -U postgres d{k}' for k in range(len(RUNS))))
    A = int(time.time()) + 14; T_ = [threading.Thread(target=one, args=(k,)) for k in range(len(RUNS))]; [t.start() for t in T_]; [t.join() for t in T_]; good = True
    for k, (e, case) in enumerate(RUNS):
        bad, note = res[k]; good &= any(X[e][2] in b for b in bad) if e in X else not bad; print(f'{case:47} {e:28} {note}  ->  {"; ".join(bad) or "ok"}')
    print('expected verdicts:', good)
finally:      # removes only what carries the label of this run
    ids = sp.run(['docker', 'ps', '-aq', '--filter', f'label={RUN}'], capture_output=True, text=True).stdout.split()
    if ids: sp.run(['docker', 'rm', '-f', '-v', *ids], capture_output=True)
    if net: sp.run(['docker', 'network', 'rm', P], capture_output=True)
    [os.remove(f'{APP}/{x}.mjs') for x in X if os.path.exists(f'{APP}/{x}.mjs')]
sys.exit(0 if good else 1)
