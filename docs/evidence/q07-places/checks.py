# Q07: the rules for commands, seen from outside, in the proposed deployment. Usage: python3 checks.py <empty work dir> <prefix>   (CASE=<part of a name> runs only that case)
import json, os, subprocess as sp, sys, threading, time, urllib.error, urllib.request, uuid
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
     'killed while two wait for a place': ({'all': E_(4)}, 3, {'SLOTS': 1}, None),
     'paused and deleted while waiting': ({'all': E_(4)}, 3, {'SLOTS': 1}, None),
     'the hourly example of the lead engineer': (once(E_(.3)), 2, {'SLOTS': 2}, None),
     'killed while it waits for the clean-up': (once(E_(.3)), 2, {'SLOTS': 2}, None),
     'paused while it waits for the clean-up': (once(E_(.3)), 2, {'SLOTS': 2}, None),
     'deleted while it waits for the clean-up': (once(E_(.3)), 2, {'SLOTS': 2}, None),
     'a retry and then a recovery find no resources': (once(E_(.3, 1)), 2, {'SLOTS': 2}, None),
     'user numbers used up': ({}, 3, {}, None),
     'five ways to end': ({'s0': 'kill -9 $$', 's1': 'kill -15 $$', 's2': E_(.2, 137), 's3': SIGN, 's4': E_(.2, 1)}, 5, {'LIMIT': 2000, 'RETRIES': 0}, None),
     'ends just before the limit, service busy': ({'s0': 'sleep 1.7; kill -9 $$'}, 2, {'LIMIT': 2000, 'RETRIES': 0}, None),
     'all places blocked, then recreated': ({'all': f'if [ $n = 1 ]; then {E_(.3, 1)}; fi; {E_(.3)}'}, 4, {'SLOTS': 2}, None),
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
STATE = "('/ledger/no-signals')"; KILL = "await ended(await shell(uid, KILL, {}, 'ignore', false)) === 0"; DONE = 'killed && over() && rest === 0'
DELETES = lambda what: ('r.statusCode = await change(id, to,', "r.statusCode = to === 'deleted' && WHAT.has(id) ? await pool.query(`update sched set state = 'deleted' where id = $1`, [id]).then(() => 200) : await change(id, to,".replace('WHAT', what))
X = {'x-never-kills': ('helper stays behind, then a retry', [(DONE, 'over()'), (KILL, 'true')], 'overlap'),
     'x-group-only': ('helper stays behind, then a retry', [(KILL, "(() => { try { process.kill(-pid.get(uid), 'SIGKILL') } catch {} return true })()"), ('&& rest === 0', ''), ('const busy =', 'const pid = new Map(), busy ='), ('running.set(id, next.id); unlaunched', 'running.set(id, next.id); pid.set(next.uid, child.pid); unlaunched')], 'overlap'),
     'x-waits-for-close': ('helper stays behind, then a retry', [("child.on('exit', (code, signal) => r(signal ?? code)))", "child.on('close', (code, signal) => r(signal ?? code)))")], 'attempts of 0'),
     'x-lonely-is-blocked': ('service killed, it is process 1', [(" || { sleep 1 & kill -9 -1 && { wait; exit 0; }; exit 1; }", '')], 'did not go on'),
     'x-no-limit': ('hangs, deaf to TERM', [('alive))) }, LIMIT)', 'alive))) }, 1e8)')], 'attempts of 0'),
     'x-only-says-limit': ('hangs, deaf to TERM', [('clean(id, uid, () => over, killed => answer(killed && alive))) }, LIMIT)', '{ answer(true); setTimeout(() => clean(id, uid, () => over), 1500) }) }, LIMIT)'), ('const end = await ended(child)', "const end = await Promise.race([ended(child), sleep(LIMIT + 20).then(() => 'SIGKILL')])")], 'really ended'),
     'x-waiting-retry-takes-place': ('one place, a retry waits', [('now >= since(s) &&', '(s.attempted || now >= since(s)) &&'), ("  const next = await decide(id, 'launch')\n", "  let next = await decide(id, 'launch'); while (!next) { await sleep(50); next = await decide(id, 'launch') }\n")], 'neighbour could not run'),
     'x-retries-launch-forever': ('cannot be launched, one place', [('if (PERMANENT.includes(e.code)) return', 'if (false) return'), ('later.set(id, Date.now() + 1000); ', '')], 'attempts of 0'),
     'x-unsaved-keeps-place': ('cannot be launched, not saved for 8 s', [('  taken--\n  await until(() => turn(', '  await until(() => turn('), ('  waiting.delete(id); busy.delete(id)', '  taken--; waiting.delete(id); busy.delete(id)')], 'neighbour could not run'),
     'x-no-process-limit': ('process table kept full until the limit', [("    if (/^Max processes +unlimited/m.test(out)) return 'the number of processes of a command is not limited'\n", ''), ('limit = true) =>', 'limit = false) =>')], 'neighbour completed'),
     'x-attempt-at-once': ('killed while two wait for a place', [("if (!open || how === 'accept') return null", "if (!open) return null"), ("(sched.state === 'paused' || how !== 'launch' ||", "(sched.state === 'paused' || how === 'record' ||"), ("unlaunched.set(id, attempt)", "if (how === 'launch') unlaunched.set(id, attempt)")], 'interrupted, but never started'),
     'x-waiting-ignores-pause': ('paused and deleted while waiting', [("idle.filter(s => s.state === 'active' &&", "idle.filter(s => s.state !== 'deleted' &&"), ("if (sched.state === 'paused' || how", "if (how")], 'started although paused'),
     'x-wrong-due-time': ('killed while it waits for the clean-up', [("SCHEDULER_DUE_TIME: new Date(due).toISOString()", "SCHEDULER_DUE_TIME: new Date(lastDue(Date.now())).toISOString()")], 'wrong due time'),
     'x-new-due-time-for-recovery': ('service process killed, under init', [("SCHEDULER_DUE_TIME: new Date(due).toISOString()", "SCHEDULER_DUE_TIME: new Date(lastDue(Date.now())).toISOString()")], 'wrong due time'),
     'x-new-due-time-for-retry': ('blocked after a failure, paused', [("SCHEDULER_DUE_TIME: new Date(due).toISOString()", "SCHEDULER_DUE_TIME: new Date(lastDue(Date.now())).toISOString()")], 'wrong due time'),
     'x-forgets-cause': ('a retry and then a recovery find no resources', [('before = starting ? tries.at(-2) : last', 'before = starting ? undefined : last')], 'waiting shown as'),
     'x-interruption-unnoticed': ('killed while two wait for a place', [("(last === 'running' && !unlaunched.has(id))", "(state === 'paused' && last === 'running' && !unlaunched.has(id))")], 'still shown as running'),
     'x-deletes-after-cleaning': ('deleted while it waits for the clean-up', [DELETES('busy')], 'still open'),
     'x-starts-before-clean': ('the hourly example of the lead engineer', [("idle = free.filter(s => !busy.has(s.id))", "idle = free.filter(s => !busy.has(s.id) || blocked.has(s.id))")], 'started before the clean-up'),
     'x-takes-newest': ('the hourly example of the lead engineer', [("(cleaning.has(s.id) || !busy.has(s.id))", "!busy.has(s.id)")], 'not accepted while blocked'),
     'x-guesses-limit': ('five ways to end', [("end === 'SIGKILL' && limit && await limit ?", "end === 'SIGKILL' ?")], 'wrong reason'),
     'x-believes-its-kill': ('ends just before the limit, service busy', [('answer(killed && alive)', 'answer(killed)')], 'wrong reason'),
     'x-accepts-after-cleaning': ('clean-up blocked for 8 s, two places', [('(cleaning.has(s.id) || !busy.has(s.id))', '!busy.has(s.id)')], 'not accepted while blocked'),
     'x-forgets-owed-places': ('all places blocked, then recreated', [("blocked: [...blocked].map(([id, b]) => ({id, ...b}))", "blocked: []")], 'not visible'),
     'x-one-key': ('helper stays behind, then a retry', [("{SCHEDULER_IDEMPOTENCY_KEY: `${id}/${new Date(due).toISOString()}`,", "{SCHEDULER_IDEMPOTENCY_KEY: `${id}/1`,")], 'wrong key'),
     'x-trusts-memory': ('reply lost after a failure, deleted', [DELETES('running')], 'still open'),
     'x-unreadable-is-empty': ('process list not readable for 8 s', [('catch { return null }', 'catch { return 0 }')], 'not visible'),
     'x-ignores-block': ('clean-up blocked for 8 s, two places', [('> 1000) blocked.set', '> 1000) break\n    if (false) blocked.set')], 'overlap'),
     'x-hides-block': ('clean-up blocked for 8 s, two places', [('blocked: blocked.get(id) ?? null,', 'blocked: null,')], 'not visible'),
     'x-gives-place-away': ('clean-up blocked for 8 s, one place', [('cleaning.add(id)\n', 'cleaning.add(id); taken--\n'), ('cleaning.delete(id); taken--; busy', 'cleaning.delete(id); busy')], 'at the same time'),
     'x-saves-late': ('blocked, killed after the result is visible', [('  const code = typeof end', '  while (busy.has(id)) await sleep(20)\n  const code = typeof end')], 'result not visible'),
     'x-delete-waits': ('blocked after a failure, deleted', [DELETES('busy')], 'still open'),
     'x-forgets-deleted': ('deleted while it runs, then killed', [(" or o.due is not null`", '`')], 'still open'),
     'x-ignores-failed-kill': ('signals forbidden from outside, then recreated', [(DONE, 'over()')], 'overlap'),
     'x-cleans-after-saving': ('database gone when the command ends', [('  if (!limit) clean(id, uid, () => over)', '  const cleanLater = () => clean(id, uid, () => over)'), ('end === 0, at, why, code, ran))\n}', 'end === 0, at, why, code, ran))\n  cleanLater()\n}')], 'helper lived on'),
     'x-forgets-unsaved': ('database gone when the command ends', [('await until(() => save(id, attempt, due, end === 0, at, why, code, ran))', 'await save(id, attempt, due, end === 0, at, why, code, ran).catch(() => {}); running.delete(id)')], 'attempts of 0'),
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
    cmds = {i: f'ID={i}; ' + (cmds.get(i) or cmds.get('all') or E_(.3)) for i in ids}; denied = case.startswith(('signals', 'all places')); blocks = 'blocked' in case and not denied; loop = case.startswith('shell loop')
    if 'service busy' in case: open(f'{d}/slow', 'w').close()
    if 'not saved' in case: open(f'{d}/no-save', 'w').close()
    if blocks: open(f'{d}/no-signals', 'w').close()
    late = 'waits for the clean-up' in case or 'hourly' in case
    if late: open(f'{d}/no-signals', 'w').close()
    if case.startswith('process list'): open(f'{d}/no-list', 'w').close()
    entry = ['sh', '-c', f'while :; do node /app/{e}.mjs; sleep .5; done'] if loop else ['node', f'/app/{e}.mjs']
    def up(*more): url[0] = None; sh('docker', 'run', '-d', *([] if 'process 1' in case else ['--init']), '--label', RUN, *RIGHTS, '-e', 'PROCESSES=100', '--pids-limit', '1000', '--memory', '300m', '--cpus', '2', '--name', c, '--network', P, '-p', '127.0.0.1::3000', '-v', f'{APP}:/app:ro', '-v', f'{d}:/ledger', '-e', f'FIRST_USER={59997 if "numbers" in case else 30000 + k * 20}', '-e', f'ANCHOR={A * 1000}', '-e', f'DB=postgres://postgres:x@{P}-db/d{k}', '-e', f'COMMANDS={json.dumps(cmds)}', *sum((['-e', f'{x}={y}'] for x, y in extra.items()), []), *more, 'node:24-bookworm-slim', *entry)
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
    for i in ids[:3] if case.startswith('all places') else ids[:2] if 'numbers' in case else ids:
        while not http(f'{i}/create', True) and at() < 0: time.sleep(.1)
    if at() > 0: bad.append('not ready in time')
    if 'numbers' in case:
        try: urllib.request.urlopen(urllib.request.Request(url[0] + 's2/create', method='POST'), timeout=5); refused = 200
        except urllib.error.HTTPError as x: refused = x.code; bad += [] if 'maximum' in (why := x.read().decode()) else [f'no explanation: {why}']
    if case.startswith('process list'):
        until(5); b = (http('s0') or {}).get('blocked'); bad += [] if b and 'could not be checked' in b['reason'] else [f'block not visible: {b}']; until(8); os.remove(f'{d}/no-list'); bad += ['started while nobody could check'] if any(1 < int(l.split()[2]) / 1000 - A < 8 for l in open(f'{d}/s0') if l[0] == 'S') else []
    if blocks or case.startswith('signals'):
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
        until(7.9); o = [r(x['due']) for x in http('s0')['occurrences'] if x['state'] == 'open']; bad += [] if o == [3] else [f'not accepted while blocked: {o}']
        if 'one place' in case and any(1 < int(l.split()[2]) / 1000 - A < 8 for l in open(f'{d}/s1') if l[0] == 'S'): bad.append('two at the same time, one place')
        os.remove(f'{d}/no-signals')
    if 'visible' in case: until(5.2); process(); os.remove(f'{d}/no-signals'); time.sleep(.7); url[0] = None; sh('docker', 'start', c)
    waiting = None; must = lambda H, due, nxt, why: [] if (H or {}).get('waiting') and (r(H['waiting']['due']), H['waiting']['next'], H['waiting']['because']) == (due, nxt, why) else [f'waiting shown as {(H or {}).get("waiting")}, not {nxt}, {why}']
    if case.startswith('one place, a retry'): until(2.6); H = http('s0'); bad += must(H, 0, 'retry', 'planned time not reached') or ([] if H['waiting']['planned'] == H['attempts'][0]['ended'] + extra['WAIT'] else ['wrong planned time'])
    if late:
        for t in (4, 5.8, 9.3):      # 3 is accepted and waits, 6 and 9 pass
            if t > 6 and 'hourly' not in case: break
            until(t); H = http('s0'); o = [(r(x['due']), x['state']) for x in H['occurrences']]; bad += must(H, 3, 'first attempt', 'last run not cleaned up')
            if o != [(0, 'success'), (3, 'open')] or len(H['attempts']) != 1 or H['gaps'] or not 3 <= H['occurrences'][1]['accepted'] / 1000 - A < 3.6: bad.append(f'not accepted while blocked: {o}, attempts {len(H["attempts"])}')
        if 'hourly' in case: until(9.5); os.remove(f'{d}/no-signals')
        if 'killed' in case: until(6.2); process(); os.remove(f'{d}/no-signals'); time.sleep(.7); url[0] = None; sh('docker', 'start', c)
        if 'paused' in case: until(6.2); bad += [] if http('s0/pause', True) else ['request refused']; bad += must(http('s0'), 3, 'first attempt', 'paused'); until(8); os.remove(f'{d}/no-signals'); until(13); resumed = at(); http('s0/resume', True)
        if 'deleted' in case:
            until(6.2); bad += [] if http('s0/delete', True) else ['request refused']; H = http('s0'); o = [(r(x['due']), x['state'], x['reason']) for x in H['occurrences']]
            if o != [(0, 'success', None), (3, 'not started', 'deleted')]: bad.append(f'after the deletion: {"still open" if "open" in str(o) else o}')
            until(8); os.remove(f'{d}/no-signals'); until(10.5); process(); time.sleep(.7); url[0] = None; sh('docker', 'start', c)      # and never again, also after a restart
    if 'find no resources' in case:
        until(1.5); open(f'{d}/no-room', 'w').close(); until(4.5); H = http('s0'); bad += must(H, 0, 'retry', 'cannot be started: EAGAIN') or ([] if H['waiting']['planned'] == H['attempts'][0]['ended'] + 2000 else ['wrong planned time'])
        until(5); process(); time.sleep(.7); url[0] = None; sh('docker', 'start', c); until(9); bad += must(http('s0'), 0, 'recovery', 'cannot be started: EAGAIN'); os.remove(f'{d}/no-room')
    planned = {}; back = None
    if case.startswith('all places'):
        until(4.2); http('s3/create', True); until(6); O = http(''); H = {i: http(i) for i in ids}; stuck = {b['id'] for b in O['blocked']}; note = f'while blocked: {O["taken"]} of {O["places"]} places taken by {sorted(stuck)}, '
        planned = {i: H[i]['attempts'][0]['ended'] for i in stuck}; bad += [] if all(.2 < b['since'] / 1000 - A < 1.5 for b in O['blocked']) else ['blocked since when?']
        if len(stuck) != 2 or O['taken'] != 2 or not all('could not be ended' in b['reason'] for b in O['blocked']): bad.append(f'blocked places not visible: {O}')
        for i in ids:
            if i not in stuck and (H[i]['attempts'] or [o['state'] for o in H[i]['occurrences']] != ['open']) and len(stuck) == 2: bad.append(f'{i} should be accepted and waiting')
        until(6.5)
    if 'two wait' in case:
        until(2.5); process(); time.sleep(.7); url[0] = None; sh('docker', 'start', c); until(5.5); seen = [h['waiting'] for h in map(http, ids) if h]; note = 'after the restart: ' + ', '.join(sorted(f"{w['next']}, {w['because']}" if w else 'running' for w in seen)) + '; '
        for i in ids:      # who had started before the kill is known from what the commands wrote
            h = http(i); began = any(l[0] == 'S' and int(l.split()[2]) / 1000 - A < 2.7 for l in open(f'{d}/{i}')); w = h['waiting']
            if w and (w['next'], w['because']) != ('recovery' if began else 'first attempt', 'no place'): bad.append(f'waiting not told apart: {i} {w}')
            if w and began and h['attempts'][-1]['state'] != 'interrupted': bad.append(f'{i} is still shown as running')
        if sum(w is None for w in seen) != 1: bad.append(f'not exactly one running: {seen}')
    if 'while waiting' in case:
        until(1.5); waiting = [i for i in ids if not http(i)['attempts']]; bad += [] if len(waiting) == 2 else [f'not the planned sequence: {waiting}']; ok = http(f'{waiting[0]}/pause', True) and http(f'{waiting[1]}/delete', True); bad += [] if ok else ['request refused']
        until(13); bad += ['started although paused or deleted'] if any(os.path.getsize(f'{d}/{i}') for i in waiting) else []; resumed = at(); http(f'{waiting[0]}/resume', True)
    if denied:
        until(max(5.2, at())); sh('docker', 'rm', '-f', c); up()
        while not http('s0'): time.sleep(.05)
        back = at()
    if case.startswith('blocked after'):
        until(5.2); t1 = at(); ok = http(f's0/{"delete" if "deleted" in case else "pause"}', True); H = http('s0')
        if not ok: bad.append('request refused')
        if 'deleted' in case and occ(H) != 'failed': bad.append(f'after the deletion: {"still open" if occ(H) == "open" else occ(H)}')
        until(8); os.remove(f'{d}/no-signals'); until(13); note = 'request confirmed, '
        if any(int(l.split()[2]) / 1000 - A > t1 for l in open(f'{d}/s0') if l[0] == 'S'): bad.append('start after the confirmation')
        if 'paused' in case: http('s0/resume', True)
    if case.startswith('deleted while it runs'): until(1.5); bad += [] if http('s0/delete', True) else ['request refused']; until(2.5); process(); time.sleep(.7); url[0] = None; sh('docker', 'start', c)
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
        if any((int(l[1]) - A * 1000) % 3000 for l in L[i] if l[0] == 'S'): bad.append('due time not on the schedule')
        bad += [f'wrong due time of {i}: {l[4]}, key {l[3]}' for l in L[i] if l[0] == 'S' and l[4] != time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime(int(l[1]) / 1000))][:1]
        bad += [f'wrong key of {i}: {l[3]}' for l in L[i] if l[0] == 'S' and l[3] != f'{i}/' + time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime(int(l[1]) / 1000))][:1]
        saved = sum(a['state'] == 'success' for a in (H[i] or {'attempts': []})['attempts'])
        if not loop and not ends[i] - 1 <= saved <= ends[i]: bad.append(f'{i}: {ends[i]} successful runs, {saved} saved')
    if loop: res[k] = (bad, 'the service runs under a shell loop'); return
    if 'two wait' in case:
        cut = {i: [a for a in H[i]['attempts'] if a['state'] == 'interrupted'] for i in ids}; started = {i: sum(l[0] == 'S' and int(l[2]) / 1000 - A < 2.7 for l in L[i]) for i in ids}
        for i in ids:
            if len(cut[i]) != started[i]: bad.append(f'{i}: {len(cut[i])} attempts interrupted, but never started' if not started[i] else f'{i}: interruption missing')
            if occ(H[i]) != 'success' or len({due for due, _ in st[i]}) != len([1 for o in H[i]['occurrences'] if o['state'] != 'open' or any(a['due'] == o['due'] for a in H[i]['attempts'])]): bad.append(f'{i}: accepted, but not run')
        res[k] = (bad, note + f'interrupted: {[len(cut[i]) for i in ids]}, starts: {[[x for x, _ in st[i]] for i in ids]}'); return
    if 'while waiting' in case:
        a, b = waiting; bad += [] if st[a] and st[a][0][0] == 0 and st[a][0][1] > resumed else [f'held work did not come first after the resume: {st[a][:1]}']
        if st[b] or H[b]['attempts'] or [H[b]['occurrences'][0][x] for x in ('state', 'reason')] != ['not started', 'deleted']: bad.append(f'deleted: {H[b]["occurrences"]}')
        res[k] = (bad, f'paused one: {st[a][:2]}, deleted one: {[(o["state"], o["reason"]) for o in H[b]["occurrences"]]}'); return
    if late:
        a3 = [a['state'] for a in H0['attempts'] if r(a['due']) == 3]; g = [(r(x['first']), r(x['last']), x['why']) for x in H0['gaps']]; s3 = [round(t, 1) for due, t in st['s0'] if due == 3]; note = f'3 started at {s3}, all starts {[x for x, _ in st["s0"]]}, first skips {g[:2]}, neighbour {ends["s1"]}'
        opened = 9.5 if 'hourly' in case else 6.2 if 'killed' in case else 13 if 'paused' in case else 99
        if any(t < opened for t in s3): bad.append('started before the clean-up')
        if 'deleted' in case: bad += [] if not s3 and not a3 and [(o['state'], o['reason']) for o in H0['occurrences'] if r(o['due']) == 3] == [('not started', 'deleted')] and [x for x, _ in st['s0']] == [0] else [f'after the deletion: {a3}, starts {st["s0"]}']
        elif a3 != ['success'] or len(s3) != 1 or s3[0] > opened + 2: bad.append(f'attempts of 3: {a3}')
        if 'hourly' in case and ([x for x, _ in st['s0']][:4] != [0, 3, 9, 12] or g[:1] != [(6, 6, 'newer, the one before waited to start')]): bad.append('not the rule of Q03 afterwards')
        if 'paused' in case and g[:2] != [(6, 6, 'busy, paused'), (9, 12, 'paused')]: bad.append(f'wrong skips: {g[:2]}')
        if ends['s1'] < (7 if 'killed' in case or 'deleted' in case else 8): bad.append(f'neighbour completed {ends["s1"]} times')
        res[k] = (bad, note); return
    if 'find no resources' in case:
        if states(H0) != [F, I, S]: bad.append(f'attempts of 0: {states(H0)}')
        if len(n0) != 2 or not 9 < n0[1] < 11 or [x for x, _ in st['s0']][:3] != [0, 0, 9]: bad.append(f'starts: {st["s0"][:4]}')
        if ends['s1'] < 7: bad.append(f'neighbour completed {ends["s1"]} times')
        res[k] = (bad, f'attempts of 0: {states(H0)}, 0 started at {n0}, all starts {[x for x, _ in st["s0"]]}'); return
    if 'numbers' in case:
        got = [H[i].get('uid') for i in ids]; bad += [] if got == [59997, 59998, None] and refused == 503 and min(ends['s0'], ends['s1']) >= 8 and not st['s2'] else ['not refused properly']
        res[k] = (bad, f'numbers {got}, third refused with {refused}, the others run {ends["s0"]} and {ends["s1"]} times'); return
    if 'service busy' in case:
        a = H0['attempts'][0]; bad += [] if (a['why'], a['code']) == ('SIGKILL', 'SIGKILL') else [f'wrong reason: {a["why"]}']; bad += [] if a['ran'] > 2300 else ['not the planned sequence: noticed at once']; res[k] = (bad, f'reason {a["why"]}, noticed after {a["ran"]} ms, limit {a["lim"]}'); return
    if 'five ways' in case:
        got = [(lambda a: (a['why'], a['code'], a['lim'], a['ran']))(H[i]['attempts'][0]) for i in ids]; note = f'reason, end, limit, duration: {got}'
        for g, w in zip(got, [('SIGKILL', 'SIGKILL'), ('SIGTERM', 'SIGTERM'), ('exit 137', 'exit 137'), ('time limit', 'SIGKILL'), ('exit 1', 'exit 1')]):
            if g[:2] != w or g[2] != 2000: bad.append(f'wrong reason: {g}, not {w}')
        if not 2000 <= got[3][3] <= 2600 or max(g[3] for i, g in enumerate(got) if i != 3) > 1500: bad.append('wrong duration')
        res[k] = (bad, note); return
    if case.startswith('all places'):
        for i in ids:
            if [(a['state'], a['why']) for a in H[i]['attempts'][:2]] != [F, S] or [due for due, _ in st[i]].count(r(H[i]['attempts'][0]['due'])) != 2 or H[i]['attempts'][0]['ended'] != planned.get(i, H[i]['attempts'][0]['ended']) or st[i][1][1] < H[i]['attempts'][0]['ended'] / 1000 - A + 2 or (i in planned and st[i][1][1] > back + 1.5): bad.append(f'{i} after the recreation: {states(H[i])}, starts {[due for due, _ in st[i]]}')
        res[k] = (bad, note + f'after the recreation: {[states(H[i]) for i in ids][0]} for each'); return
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
    if 'bomb' in case or 'kept full' in case:
        peak = int(sh('docker', 'exec', c, 'cat', '/sys/fs/cgroup/pids.peak')); note += f'at most {peak} processes at once, '; bad += [] if peak >= 100 else ['not the planned sequence: never full']
    note += f'0 started at {n0}, all starts {[x for x, _ in st["s0"]]}, neighbour {ends.get("s1")}'
    if 'deleted' in case:
        if len(st['s0']) != 1: bad.append('start after the deletion')
        if occ(H0) != ('unknown' if 'killed' in case else 'failed'): bad.append(f'at the end: {"still open" if occ(H0) == "open" else occ(H0)}')
        note += f', ends as {occ(H0)}'
    elif 'launched' not in case and (not st['s0'] or st['s0'][-1][0] < END - 5): bad.append('did not go on')
    need = 6 if 'one place' in case and blocks else 6 if 'database' in case else 7 if 'illed' in case or 'process 1' in case or 'bomb' in case else 8
    if count > 1 and ends['s1'] < need: bad.append(f'neighbour completed {ends["s1"]} times')
    if case.startswith('one place') and not any(due == 3 and t < 4.5 for due, t in st['s1']): bad.append('neighbour could not run while the retry waited')
    res[k] = (bad, note); l = sp.run(['docker', 'logs', c], capture_output=True, text=True); open(f'{d}.log', 'w').write(l.stdout + l.stderr + '\n' + json.dumps(H))
try:
    src = open(f'{APP}/engine.mjs').read()
    for x, (_, edits, _) in X.items():
        s = src
        for a, b in edits: assert s.count(a) == 1, (x, a, s.count(a)); s = s.replace(a, b)
        open(f'{APP}/{x}.mjs', 'w').write(s); sh('node', '--check', f'{APP}/{x}.mjs')      # a version that cannot even start would prove nothing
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
