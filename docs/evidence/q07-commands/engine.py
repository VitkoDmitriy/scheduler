# Q07: time limit, places, clean-up, seen from outside. Usage: python3 engine.py <empty work dir> <prefix>   (CASE=<part of a name> runs only that case)
import json, os, subprocess as sp, sys, threading, time, urllib.request, uuid
W, P = os.path.abspath(sys.argv[1]), sys.argv[2]; HERE = os.path.dirname(os.path.abspath(__file__)); APP = f'{HERE}/app'; RUN = 'q07-run=' + uuid.uuid4().hex; res = {}; END = 26; good = False; net = False
HELPER = '''setsid env -i sh -c '(trap "" TERM; exec 9>/tmp/lock; flock 9 && echo locked >> /ledger/locked; sleep 600) & exit' & while ! grep -q locked /ledger/locked; do sleep .05; done'''      # stays behind in a new session, without environment, deaf to TERM, and really holds a lock
CHECK = 'flock -n /tmp/lock true || echo "OVERLAP $n" >> /ledger/overlap; '
E_ = lambda s, c=0: f'sleep {s}; echo "E $(date +%s%3N) {c}" >> /ledger/$ID; exit {c}'
once = lambda first: {'s0': CHECK + f'if [ $n = 1 ]; then {HELPER}; {first}; fi; {E_(.3)}'}
BOMB = 'f(){ f|f& }; f'
F, S = ('failed', 'exit 1'), ('success', 'exit 0'); T = ('failed', 'time limit'); BIG = 'true #BIG'
DELETES = lambda what: ('change: (id, to) => change(id,', "change: (id, to) => to === 'deleted' && WHAT.has(id) ? pool.query(`update sched set state = 'deleted' where id = $1`, [id]).then(() => 200) : change(id,".replace('WHAT', what))
# commands, number of schedules, settings of the service, expected attempts of due time 0
C = {'helper stays behind, then a retry': (once(E_(0, 1)), 2, {}, [F, S]),
     'hangs, deaf to TERM': (once('trap "" TERM; while :; do date +%s%3N >> /ledger/last; sleep .05; done'), 2, {'LIMIT': 3000}, [T, S]),
     'fork bomb until the time limit': (once(f'{BOMB}; while :; do :; done'), 2, {'LIMIT': 7000}, [T, S]),
     'six schedules, two places': ({'all': E_(2)}, 6, {'SLOTS': 2}, [S]),
     'six schedules, two places, killed': ({'all': E_(2)}, 6, {'SLOTS': 2}, None),
     'one place, a retry waits': ({'s0': f'if [ $n = 1 ]; then {E_(.3, 1)}; fi; {E_(.3)}'}, 2, {'SLOTS': 1, 'WAIT': 7000}, [F, S]),
     'cannot be launched, one place': ({'s0': BIG}, 2, {'SLOTS': 1}, [('not started', 'E2BIG')]),
     'reply lost after a failure, deleted': ({'s0': E_(.3, 1)}, 2, {}, [F]),
     'cannot be ended at the limit, one place': (once('while :; do date +%s%3N >> /ledger/last; sleep .05; done'), 2, {'SLOTS': 1, 'LIMIT': 3000}, [T, S]),
     'process list not readable for 8 s': (once(E_(.3)), 2, {'SLOTS': 1}, [S]),
     'clean-up blocked for 8 s': (once(E_(.3)), 2, {'SLOTS': 1}, [S]),
     'blocked, killed after the result is visible': (once(E_(.3)), 2, {}, [S]),
     'blocked after a failure, deleted': (once(E_(.3, 1)), 2, {}, [F]),
     'blocked after a failure, paused': (once(E_(.3, 1)), 2, {}, [F, S]),
     'deleted while it runs, then killed': (once(E_(20)), 2, {}, [('interrupted', None)]),
     'signals forbidden from outside, then recreated': (once(E_(.3)), 1, {}, [S])}
X = {'x-unreadable-is-empty': ('process list not readable for 8 s', [("catch { return null }", "catch { return 0 }")], 'not visible'),
     'x-only-says-limit': ('hangs, deaf to TERM', [("clean(id, () => over) }, LIMIT)", "setTimeout(() => clean(id, () => over), 1500) }, LIMIT)"), ("const end = await ended(child)", "const end = await Promise.race([ended(child), sleep(LIMIT + 20).then(() => 'SIGKILL')])")], 'really ended'),
     'x-retries-launch-forever': ('cannot be launched, one place', [("if (PERMANENT.includes(e.code)) {", "if (false) {"), ("later.set(id, Date.now() + 1000); ", "")], 'attempts of 0'),
     'x-place-back-too-early': ('cannot be ended at the limit, one place', [("&& blocked.has(id) && over()", "&& blocked.has(id)")], 'at the same time'),
     'x-never-kills': ('helper stays behind, then a retry', [("killed && over() && rest === 0", "over()"), ("await ended(await as(id, ['-c', 'kill -9 -1'])) === 0", "true")], 'overlap'),
     'x-group-only': ('helper stays behind, then a retry', [("await ended(await as(id, ['-c', 'kill -9 -1'])) === 0", "(() => { try { process.kill(-pid.get(id), 'SIGKILL') } catch {} return true })()"), ("&& rest === 0", ""), ("const busy =", "const pid = new Map(), busy ="), ("running.set(id, next.id); served", "running.set(id, next.id); pid.set(id, child.pid); served")], 'overlap'),
     'x-no-limit': ('hangs, deaf to TERM', [("}, LIMIT)", "}, 1e8)")], 'attempts of 0'), 'x-early-limit': ('hangs, deaf to TERM', [("}, LIMIT)", "}, LIMIT / 6)")], 'ended after'),
     'x-no-places': ('six schedules, two places', [("if (taken >= SLOTS) break", "")], 'at once'), 'x-unfair': ('six schedules, two places', [("(served.get(a.id) ?? 0) - (served.get(b.id) ?? 0)", "(a.id < b.id ? -1 : 1)")], 'starved'),
     'x-accepts-first': ('six schedules, two places, killed', [("    if (taken >= SLOTS) break\n    taken++ ", "    0 "), ("      const child = await start", "      line.push(id); while (taken >= SLOTS || line[0] !== id) await sleep(20)\n      line.shift()\n      taken++\n      const child = await start"), ("if (!next) { taken--;", "if (!next) {"), ("const busy =", "const line = [], busy =")], 'never ran'),
     'x-waiting-retry-takes-place': ('one place, a retry waits', [("s.last !== 'failed' || Date.now() >= s.ended + WAIT", "true"), ("if (!next) { taken--; busy.delete(id); return }", "while (!next) { await sleep(50); next = await decide(id) }"), ("const next = await decide(id)", "let next = await decide(id)")], 'neighbour could not run'),
     'x-ignores-block': ('clean-up blocked for 8 s', [("&& Date.now() - since > 1000) {", "&& Date.now() - since > 1000) { busy.delete(id); taken--; return")], 'overlap'),
     'x-hides-block': ('clean-up blocked for 8 s', [("blocked: blocked.get(id) ?? null,", "blocked: null,")], 'not visible'),
     'x-keeps-place': ('clean-up blocked for 8 s', [("place = false; taken-- }", "place = true }"), ("  if (place) taken--", "  taken--")], 'neighbour'),
     'x-saves-late': ('blocked, killed after the result is visible', [("  const code = typeof end", "  while (busy.has(id)) await sleep(20)\n  const code = typeof end")], 'result not visible'),
     'x-delete-waits': ('blocked after a failure, deleted', [DELETES('busy')], 'still open'),
     'x-forgets-deleted': ('deleted while it runs, then killed', [(" or (s.state = 'deleted' and l.state is not null)", "")], 'still open'),
     'x-trusts-memory': ('reply lost after a failure, deleted', [DELETES('running')], 'still open'),
     'x-ignores-failed-kill': ('signals forbidden from outside, then recreated', [("killed && over() && rest === 0", "over()")], 'overlap')}
RUNS = [('engine', c) for c in C] + [(x, X[x][0]) for x in X]
if os.environ.get('CASE'): RUNS = [r for r in RUNS if os.environ['CASE'] in r[1]]
if os.environ.get('NOT'): RUNS = [r for r in RUNS if os.environ['NOT'] not in r[1]]
if os.environ.get('ONLY'): RUNS = [r for r in RUNS if os.environ['ONLY'] == r[0]] * 3
def sh(*a, t=60):
    r = sp.run(a, capture_output=True, text=True, timeout=t)
    if r.returncode: raise RuntimeError(f'{a}: {r.stderr}')
    return r.stdout.strip()
def one(k):
    try: check(k)
    except Exception as e: res[k] = ([f'CRASHED {type(e).__name__} {e}'[:200]], '')
def check(k):
    e, case = RUNS[k]; cmds, count, extra, want = C[case]; d = f'{W}/{k}'; os.makedirs(d); os.chmod(d, 0o777); c = f'{P}-{k}'; at = lambda: time.time() - A; until = lambda t: time.sleep(max(0, t - at())); bad = []; note = ''; url = [None]
    ids = [f's{i}' for i in range(count)]; [open(f'{d}/{i}', 'w').close() or os.chmod(f'{d}/{i}', 0o666) for i in ids + ['locked']]
    cmds = {i: f'ID={i}; ' + (cmds.get(i) or cmds.get('all') or E_(.3)) for i in ids}; denied = case.startswith('signals')
    if 'blocked' in case or case.startswith('cannot be ended'): open(f'{d}/no-signals', 'w').close()
    if case.startswith('process list'): open(f'{d}/no-list', 'w').close()
    def up(*more): url[0] = None; sh('docker', 'run', '-d', '--init', '--label', RUN, '--security-opt', 'no-new-privileges', '--pids-limit', '250', '--memory', '300m', '--cpus', '2', '--name', c, '--network', P, '-p', '127.0.0.1::3000', '-v', f'{APP}:/app:ro', '-v', f'{d}:/ledger', '-e', f'ANCHOR={A * 1000}', '-e', f'DB=postgres://postgres:x@{P}-db/d{k}', '-e', f'COMMANDS={json.dumps(cmds)}', *sum((['-e', f'{x}={y}'] for x, y in extra.items()), []), *more, 'node:24-bookworm-slim', 'node', f'/app/{e}.mjs')
    def http(path, post=False):
        try: url[0] = url[0] or 'http://' + sh('docker', 'port', c, '3000').split('\n')[0] + '/'; return json.loads(urllib.request.urlopen(urllib.request.Request(url[0] + path, method='POST' if post else 'GET'), timeout=5).read() or 'true')
        except Exception: return None
    states = lambda H: [(a['state'], a['why']) for a in (H or {'attempts': []})['attempts'] if r(a['due']) == 0]; r = lambda x: round(x / 1000 - A); occ = lambda H: next((o['state'] for o in H['occurrences'] if r(o['due']) == 0), None)
    until(-9); up(*(['--security-opt', f'seccomp={HERE}/no-signals.json'] if denied else []))
    for i in ids:
        while not http(f'{i}/create', True) and at() < 0: time.sleep(.1)
    if at() > 0: bad.append('not ready in time')
    if case.startswith('process list'):
        until(5); H = http('s0'); b = (H or {}).get('blocked')
        if not b or 'could not be checked' not in b['reason']: bad.append(f'block not visible: {b}')
        until(8); os.remove(f'{d}/no-list')
    if 'blocked' in case or denied:
        until(5); H = http('s0'); b = (H or {}).get('blocked')
        if not b or 'could not be ended' not in b['reason']: bad.append(f'block not visible: {b}')
        if states(H) != want[:1]: bad.append(f'result not visible while blocked: {states(H)}')
    if case.startswith('reply'):
        open(f'{d}/lose-reply', 'w').close(); until(1.5); bad += [] if http('s0/delete', True) else ['request refused']; H = http('s0')
        if states(H) != [F]: bad.append(f'not the planned sequence: {states(H)}')
        if occ(H) != 'failed': bad.append(f'after the deletion: {"still open" if occ(H) == "open" else occ(H)}')
    if case.startswith('cannot be ended'):
        until(7); H = http('s0'); b = H.get('blocked'); bad += [] if b and states(H) == [('running', None)] else [f'block not visible: {b}']
        if any(7 > int(l.split()[2]) / 1000 - A > 3.2 for l in open(f'{d}/s1') if l[0] == 'S'): bad.append('two commands at the same time, one place')
        until(8); os.remove(f'{d}/no-signals')
    if case.startswith('clean-up'): until(8); os.remove(f'{d}/no-signals')
    if 'visible' in case: until(5.2); sh('docker', 'kill', '-s', 'KILL', c); os.remove(f'{d}/no-signals'); time.sleep(.5); url[0] = None; sh('docker', 'start', c)
    if denied: until(5.2); sh('docker', 'rm', '-f', c); up()
    if case.startswith('blocked after'):
        until(5.2); t1 = at(); ok = http(f's0/{"delete" if "deleted" in case else "pause"}', True); H = http('s0')
        if not ok: bad.append('request refused')
        if 'deleted' in case and occ(H) != 'failed': bad.append(f'after the deletion: {"still open" if occ(H) == "open" else occ(H)}')
        until(8); os.remove(f'{d}/no-signals'); until(13); note = 'request confirmed, '
        starts = [int(l.split()[2]) / 1000 - A for l in open(f'{d}/s0') if l[0] == 'S']
        if any(t > t1 for t in starts): bad.append('start after the confirmation')
        if 'paused' in case: http('s0/resume', True)
    if case.startswith('deleted'): until(1.5); bad += [] if http('s0/delete', True) else ['request refused']; until(2.5); sh('docker', 'kill', '-s', 'KILL', c); url[0] = None; sh('docker', 'start', c)
    if case.endswith('places, killed'): until(7.6); sh('docker', 'kill', '-s', 'KILL', c); kill_at = at(); url[0] = None; sh('docker', 'start', c)
    until(END); H = {i: http(i) for i in ids}; L = {i: [l.split() for l in open(f'{d}/{i}') if l.endswith('\n')] for i in ids}; st = {i: [(r(int(l[1])), int(l[2]) / 1000 - A) for l in L[i] if l[0] == 'S'] for i in ids}; ends = {i: sum(l[0] == 'E' and l[2] == '0' for l in L[i]) for i in ids}
    H0 = H['s0']; n0 = [round(t, 1) for due, t in st['s0'] if due == 0]
    if os.path.exists(f'{d}/overlap'): bad.append('overlap with the last run')
    if HELPER in cmds['s0'] and not os.path.getsize(f'{d}/locked'): bad.append('not the planned sequence: no lock')
    if want is not None:
        if states(H0) != want: bad.append(f'attempts of 0: {states(H0)}')
        if len(n0) != sum(w[0] != 'not started' for w in want): bad.append(f'0 started {len(n0)} times: {n0}')
    if want and want[0] == T and states(H0)[:1] == [T]:
        if (real := next(a['code'] for a in H0['attempts'])) != 'SIGKILL': bad.append(f'real end recorded as {real}')
        ran = next(a['ended'] for a in H0['attempts']) / 1000 - A - n0[0]; note += f'ended after {ran:.1f} s, '
        if not case.startswith('cannot') and not extra['LIMIT'] / 1000 - .1 <= ran <= extra['LIMIT'] / 1000 + 1: bad.append(f'ended after {ran:.1f} s')
        if case.startswith('hangs'):
            real = int([l for l in open(f'{d}/last') if l.endswith('\n')][-1]) / 1000 - A - n0[0]; note += f'last sign of life after {real:.1f} s, '
            if not 2.7 <= real <= 3.4: bad.append(f'really ended after {real:.1f} s')
    if case.startswith('six'):
        done = [(i, r(a['due']), a['state']) for i in ids for a in H[i]['attempts'] if a['state'] != 'running']      # what still waits at the end does not count
        cut = kill_at if 'killed' in case else 1e9; of = lambda i, due, end: sum(d == due and t < end for d, t in st[i])
        never = sum(max(0, sum((i, due) == x[:2] and x[2] == 'interrupted' for x in done) - of(i, due, cut)) for i, due in {x[:2] for x in done})      # interrupted attempts, against starts before the kill only
        if 'killed' in case and (slow := [i for i in ids if sum(l[0] == 'E' and int(l[1]) / 1000 - A > cut + 1 for l in L[i]) < 2]): bad.append(f'no progress after the restart: {slow}')
        ev = []; numbers = [len(st[i]) for i in ids]
        for i in ids:
            start = None
            for l in L[i] + [None]:      # a start without an end was cut off by the kill
                if start and (l is None or l[0] == 'S'): ev += [(start, 1), (cut if start < cut < 1e9 else 1e9, -1)]; start = None
                if l and l[0] == 'S': start = int(l[2]) / 1000 - A
                elif l: ev += [(start, 1), (int(l[1]) / 1000 - A, -1)]; start = None
        now = top = 0
        for _, x in sorted(ev): now += x; top = max(top, now)
        first = {}; [first.setdefault((i, due), t - due) for i in ids for due, t in st[i]]; late = max(first.values())      # a recovery is owed and may be older
        if top > 2: bad.append(f'{top} at once')
        if max(numbers) - min(numbers) > 1 + ('killed' in case): bad.append(f'starved: {numbers}')
        if late > 3.4: bad.append(f'outdated: {late:.1f} s')
        if never: bad.append(f'{never} recorded attempts never ran')
        note += f'starts per schedule {numbers}, oldest due time at its start {late:.1f} s, attempts that never ran {never}'
    else:
        full = int(sh('docker', 'exec', c, 'cat', '/sys/fs/cgroup/pids.events').split()[-1]) if 'bomb' in case else 0
        if 'bomb' in case and full < 100: bad.append(f'not the planned sequence: container full {full} times')
        note += (f'container full {full} times, neighbour completed {ends["s1"]}, ' if 'bomb' in case else '') + f'0 started at {n0}, all starts {[x for x, _ in st["s0"]]}'
        if 'deleted' in case:
            if len(st['s0']) != 1: bad.append('start after the deletion')
            if occ(H0) != ('unknown' if 'killed' in case else 'failed'): bad.append(f'at the end: {"still open" if occ(H0) == "open" else occ(H0)}')
            note += f', ends as {occ(H0)}'
        elif not case.startswith('cannot be launched') and not st['s0'] or st['s0'] and st['s0'][-1][0] < END - 5: bad.append('did not go on')
        need = 6 if case.startswith('cannot be ended') else 7 if 'readable' in case or 'illed' in case or 'blocked' in case or 'bomb' in case else 8
        if count > 1 and ends['s1'] < need: bad.append(f'neighbour completed {ends["s1"]} times')
        if case.startswith('one place') and not any(due == 3 and t < 4.5 for due, t in st['s1']): bad.append('neighbour could not run while the retry waited')
        if case.startswith('clean-up') and (not st['s1'] or st['s1'][0][1] > 5): bad.append('neighbour had to wait')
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
    A = int(time.time()) + 13; T_ = [threading.Thread(target=one, args=(k,)) for k in range(len(RUNS))]; [t.start() for t in T_]; [t.join() for t in T_]; good = True
    for k, (e, case) in enumerate(RUNS):
        bad, note = res[k]; good &= any(X[e][2] in b for b in bad) if e in X else not bad; print(f'{case:47} {e:28} {note}  ->  {"; ".join(bad) or "ok"}')
    print('expected verdicts:', good)
finally:      # removes only what carries the label of this run
    ids = sp.run(['docker', 'ps', '-aq', '--filter', f'label={RUN}'], capture_output=True, text=True).stdout.split()
    if ids: sp.run(['docker', 'rm', '-f', '-v', *ids], capture_output=True)
    if net: sp.run(['docker', 'network', 'rm', P], capture_output=True)
    [os.remove(f'{APP}/{x}.mjs') for x in X if os.path.exists(f'{APP}/{x}.mjs')]
sys.exit(0 if good else 1)
