# Q03 evidence: does a healthy schedule make progress if it runs one occurrence at a time while another command crashes the service? Usage: python3 run.py <empty work dir> <name prefix>
# Healthy: quick 0.2 s every 2 s, medium 2 s every 6 s, long 10 s once. Bad: crashes the service 1 s after it starts.
import json, os, shutil, subprocess as sp, sys, threading, time
SRC = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(sys.argv[1]); P = sys.argv[2]; SECS = 40; owned = []; res = {}
OK = {'quick': dict(secs=.2, every=2000), 'medium': dict(secs=2, every=6000), 'long': dict(secs=10, every=0)}
C = dict(secs=1, crash=1, every=0); BAD = {**OK, 'a-bad': C}; BAD3 = {**BAD, 'a-bad2': C, 'a-bad3': C}; BADZ = {**OK, 'z-bad': C}; MANY = {**OK, 'a-bad': dict(C, every=3000)}; JOB = {'long': dict(secs=1, every=0)}
N = dict(NEXT='latest'); ALL = dict(NEXT='all'); B = 25
S = [('no bad command', 'immediate', OK, N), ('no bad command', 'immediate', OK, dict(NEXT='latest', SPARSE='5')), ('one bad', 'immediate', BAD, N), ('one bad', 'immediate', BAD, ALL), ('one bad, restarted by Docker', 'immediate', BAD, dict(NEXT='latest', DOCKER='1')),
     ('one bad', 'limit3', BAD, N), ('one bad', 'backoff', BAD, N), ('one bad', 'queue', BAD, N), ('one bad', 'queue', BAD, ALL), ('one bad', 'isolate', BAD, N), ('one bad', 'isolate', BAD, ALL),
     ('one bad, tried first', 'isolate+', BAD, N), ('one bad, tried last', 'isolate+', BADZ, N), ('one bad, tried last', 'isolate+', BADZ, ALL),
     ('bad schedule, due every 3 s', 'queue', MANY, N), ('bad schedule, due every 3 s', 'isolate', MANY, N), ('three bad', 'queue', BAD3, N), ('three bad', 'isolate', BAD3, N),
     ('one bad, restarted by Docker', 'queue', BAD, dict(NEXT='latest', DOCKER='1')), ('one bad, restarted by Docker', 'isolate', BAD, dict(NEXT='latest', DOCKER='1')),
     ('one bad, overlap as in Q02', 'queue', BAD, dict(NEXT='')), ('one bad, overlap as in Q02', 'isolate', BAD, dict(NEXT='')), ('one bad, overlap as in Q02', 'backoff', BAD, dict(NEXT=''))]
def sh(*a, t=60):
    r = sp.run(a, capture_output=True, text=True, timeout=t)
    if r.returncode: raise RuntimeError(f'{a}: {r.stderr}')
    return r.stdout.strip()
def sql(q): return sh('docker', 'exec', f'{P}-db', 'psql', '-U', 'postgres', '-Atc', q)
# The revised criterion as plain arithmetic. rows: (due, state, saved at, reason, accepted), seconds after the first due time. Only results saved within the window count.
def numbers(s, rows, b):
    p = OK[s]; every = p['every'] / 1000; dues = [i * every for i in range(-(-SECS * 1000 // p['every']))] if every else [0.0]
    done = {r[0]: r[2] for r in rows if r[1] == 'done' and r[2] <= SECS}; at = sorted(done.values()); first = at[0] if at else None
    gap = max(y - x for x, y in zip([0] + at, at + [SECS])); delay = max([v - u - p['secs'] for u, v in done.items()] + [SECS - r[0] - p['secs'] for r in rows if r[4] and r[0] not in done and r[1] != 'skipped'] + [0])
    return at, dues, first, gap, delay, sum(u >= b and u + p['secs'] <= SECS - 1 and u not in done for u in dues)
def judge(data, b):
    bad = []
    for s, rows in data.items():
        at, dues, first, gap, delay, tail = numbers(s, rows, b); have = {r[0]: r for r in rows}
        if first is None or first > b: bad.append(f'{s}: first result ' + (f'{first:.0f} s' if first else 'missing'))
        if delay > b: bad.append(f'{s}: delay {delay:.0f} s')
        if len(dues) > 1 and gap > b: bad.append(f'{s}: gap {gap:.0f} s')
        if 2 * len(at) < len(dues): bad.append(f'{s}: only {len(at)} of {len(dues)} saved')
        if tail > 1: bad.append(f'{s}: {tail} missed after {b} s')
        if any(u not in have or (have[u][1] == 'skipped' and not have[u][3]) for u in dues): bad.append(f'{s}: due time without explanation')
        if any(r[1] in ('suspended', 'gave-up') for r in rows): bad.append(f'{s}: suspended or given up')
    return bad
def synthetic():
    fine = {s: [(i * p['every'] / 1000, 'done', i * p['every'] / 1000 + p['secs'] + .1, '', True) for i in range(-(-SECS * 1000 // p['every']) if p['every'] else 1)] for s, p in OK.items()}
    def only(s, saved, **late): p = OK[s]; return {**fine, s: [(r[0], 'done', saved[r[0]], '', True) if r[0] in saved else (r[0], 'skipped', 0, 'x', False) for r in fine[s]]}
    on = lambda s, dues: {u: u + OK[s]['secs'] + .1 for u in dues}
    yield 'everything on time', 'pass', fine
    yield 'fast job held for 24 s, then 4 s per run (architect-review)', 'FAIL', only('quick', {0.0: 24.5, 24.0: 28.4, 28.0: 32.3, 32.0: 36.2})
    yield 'one due time missed, 19 of 20 (architect-review)', 'pass', only('quick', {**on('quick', [u * 2.0 for u in range(20) if u != 14]), 26.0: 26.2, 30.0: 30.21})
    yield '2 s job runs at 24 s and 32 s only (architect-audit)', 'FAIL', only('medium', {24.0: 26.1, 30.0: 34.1})
    yield 'fast job skips every second due time', 'FAIL', only('quick', on('quick', [u * 2.0 for u in range(0, 20, 2)]))
    yield '2 s job skips every second due time', 'pass', only('medium', on('medium', [0.0, 12.0, 24.0, 36.0]))
def one(k):
    label, strat, plan, x = S[k]; c = f'{P}-{k}'; d = f'{W}/l{k}'; os.makedirs(d); crashes = 0; kills = int(x.get('KILLS', 0)); note = ''; resume = float(x.get('RESUME', 0))
    env = dict(SCHEMA=f's{k}', ANCHOR=A, PLAN=json.dumps(plan), STRATEGY=strat, DB=f'postgres://postgres:x@{P}-db/postgres', **{y: z for y, z in x.items() if y in ('NEXT', 'PRESTART', 'SPARSE')})
    sh('docker', 'run', '-d', '--name', c, *(['--restart', 'always'] if 'DOCKER' in x else []), '--network', P, '-v', f'{W}/app:/app:ro', '-v', f'{d}:/l', *sum((['-e', f'{y}={z}'] for y, z in env.items()), []), 'node:24-bookworm-slim', 'node', '/app/service.mjs'); owned.append(c)
    def led():
        try: return [l.split() for l in open(d + '/ledger') if l.endswith('\n')]
        except FileNotFoundError: return []
    seen = 0
    while time.time() * 1000 < A + SECS * 1000:
        n = sum(l[0] == 'start' and l[1] == 'long' for l in led())
        if kills and n > seen: seen = n; kills -= 1; time.sleep(1); sh('docker', 'kill', '-s', 'KILL', c)      # an unrelated kill while long runs
        if 'DOCKER' not in x and sh('docker', 'inspect', '-f', '{{.State.Running}}', c) == 'false': crashes += 1; sh('docker', 'start', c)
        if resume and time.time() * 1000 > A + resume * 1000:
            resume = 0; note = ' | before resuming: long ' + sql(f"select state from s{k}.occ where sched='long'"); sql(f"update s{k}.occ set state='pending', cuts=0, alone=false where state='suspended'")
        time.sleep(.1)
    if 'DOCKER' in x: crashes = int(sh('docker', 'inspect', '-f', '{{.RestartCount}}', c))
    L = led(); out = []; t = lambda ms: (int(ms) - A) / 1000; ledger = {(l[1], int(l[2])) for l in L if l[0] == 'done'}
    rows = [r.split('|') for r in sql(f"select sched, due, state, coalesce(ended,0), coalesce(reason,''), cuts, coalesce(exit,-1) from s{k}.occ").split('\n')]
    data = {s: [(round(t(r[1]), 3), r[2], t(r[3]), r[4], int(r[5]) > 0 or r[2] == 'running') for r in rows if r[0] == s] for s in OK}
    for s, p in OK.items():
        saved, dues, first, gap, delay, tail = numbers(s, data[s], B); skip = sum(r[1] == 'skipped' for r in data[s]); extra = sum(l[0] == 'start' and l[1] == s for l in L) - len({l[2] for l in L if l[0] == 'start' and l[1] == s})
        ended = {round(t(l[2]), 3): t(l[3]) for l in reversed(L) if l[0] == 'done' and l[1] == s}; q02 = [u for u in dues if u + p['secs'] + 3 < SECS]      # what the command itself wrote; and the due times that Q02 counted
        out.append(f"{s} {len(saved)}/{len(dues)} saved, {sum(v <= SECS for v in ended.values())}/{len(dues)} finished, counted as in Q02 {sum(u in ended for u in q02)}/{len(q02)}, {skip} skipped, {extra} extra, first {'-' if first is None else f'{first:.0f}'}" + (f", gap {gap:.0f}, late misses {tail}" if p['every'] else '') + f", delay {delay:.0f}")
    odd = [r for r in rows if r[2] == 'done' and t(r[3]) <= SECS and (r[6] != '0' and r[0] in OK or (r[0], int(r[1])) not in ledger and r[0] in OK)]          # a saved success that the command never wrote
    mute = [r for r in rows if r[2] in ('suspended', 'gave-up') and not r[4]]
    old = sum(r[1] == 'done' and r[0] <= 30 and r[2] <= SECS for r in data['medium']) == 6 and any(r[1] == 'done' and r[2] <= SECS for r in data['long'])
    bad = {b: judge(data, b) + (['saved result without a run'] if odd else []) + (['stopped without a reason'] if mute else []) for b in (20, B, 30)}; states = sorted({f'{r[0]} {r[2]}' for r in rows if r[2] in ('suspended', 'gave-up')})
    res[k] = f"{crashes:3} | " + ' | '.join(out) + f" | old: {'pass' if old else 'FAIL'} | new: {'FAIL ' + '; '.join(bad[B]) if bad[B] else 'pass'} | with 20 s: {'FAIL' if bad[20] else 'pass'}, 30 s: {'FAIL' if bad[30] else 'pass'}" + (f" | {', '.join(states)}" if states else '')
def guard(k):
    try: one(k)
    except Exception as e: res[k] = 'ERROR ' + str(e)[:200]
assert not sh('docker', 'ps', '-aq', '--filter', f'name=^{P}-'), 'prefix already in use'
try:
    os.makedirs(W + '/app'); shutil.copy(SRC + '/service.mjs', W + '/app/')
    sh('docker', 'network', 'create', P); owned.append(('net', P))
    sh('docker', 'run', '-d', '--name', f'{P}-db', '--network', P, '-e', 'POSTGRES_PASSWORD=x', 'postgres:17-alpine'); owned.append(f'{P}-db')
    sh('docker', 'run', '--rm', '-v', f'{W}/app:/app', '-w', '/app', 'node:24-bookworm-slim', 'npm', 'i', '--silent', '--no-audit', '--no-fund', 'pg@8.23.1', t=120)
    for _ in range(150):
        if sp.run(['docker', 'exec', f'{P}-db', 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-c', 'select 1'], capture_output=True).returncode == 0: break
        time.sleep(.2)
    A = int(time.time() * 1000) + 6000
    T = [threading.Thread(target=guard, args=(k,)) for k in range(len(S))]; [t.start() for t in T]; [t.join() for t in T]
    for name, want, d in synthetic(): v = judge(d, B); print(f"calculated: {name:62} {'FAIL ' + '; '.join(v) if v else 'pass'}" + ('' if bool(v) == (want == 'FAIL') else '   UNEXPECTED'))
    for k in range(len(S)): print(f"{S[k][0]:30}{S[k][1]:10}{(S[k][3]['NEXT'] or 'overlap') + S[k][3].get('SPARSE', ''):8}{res[k]}")
finally:
    for o in reversed(owned): sp.run(['docker', 'network', 'rm', o[1]] if isinstance(o, tuple) else ['docker', 'rm', '-fv', o], capture_output=True)
