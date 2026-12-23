# Q02 evidence: what a crashing command costs everyone else, per recovery rule. Usage: python3 run.py <empty work dir> <name prefix>
# Healthy: quick 0.2 s every 2 s, medium 2 s every 6 s, long 10 s once. Bad: crashes the service 1 s after it starts.
import json, os, shutil, subprocess as sp, sys, threading, time
SRC = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(sys.argv[1]); P = sys.argv[2]; SECS = 40; owned = []; res = {}
OK = {'quick': dict(secs=.2, every=2000), 'medium': dict(secs=2, every=6000), 'long': dict(secs=10, every=0)}
B = dict(secs=1, crash=1, every=0); BAD = {**OK, 'a-bad': B}; BAD3 = {**BAD, 'a-bad2': B, 'a-bad3': B}; MANY = {**OK, 'a-bad': dict(B, every=3000)}; JOB = {'long': dict(secs=1, every=0)}
S = [('no bad command', 'immediate', OK, {}), ('one bad', 'immediate', BAD, {}), ('one bad, restarted by Docker', 'immediate', BAD, dict(DOCKER='1')), ('one bad', 'limit3', BAD, {}), ('one bad', 'backoff', BAD, {}),
     ('one bad', 'queue', BAD, {}), ('one bad', 'isolate', BAD, {}), ('three bad', 'queue', BAD3, {}), ('three bad', 'isolate', BAD3, {}),
     ('bad schedule, due every 3 s', 'queue', MANY, {}), ('same, later due times wait', 'queue', MANY, dict(HOLD='1')), ('same, later due times wait', 'isolate', MANY, dict(HOLD='1')),
     ('3 crashes before the start', 'immediate', JOB, dict(PRESTART='3')), ('3 crashes before the start', 'limit3', JOB, dict(PRESTART='3')), ('3 crashes before the start', 'queue', JOB, dict(PRESTART='3')), ('3 crashes before the start', 'isolate', JOB, dict(PRESTART='3')),
     ('no bad, 3 unrelated kills', 'immediate', OK, dict(KILLS='3')), ('no bad, 3 unrelated kills', 'queue', OK, dict(KILLS='3')), ('same, resumed after 28 s', 'isolate', OK, dict(KILLS='3', RESUME='28'))]
def sh(*a, t=60):
    r = sp.run(a, capture_output=True, text=True, timeout=t)
    if r.returncode: raise RuntimeError(f'{a}: {r.stderr}')
    return r.stdout.strip()
def sql(q): return sh('docker', 'exec', f'{P}-db', 'psql', '-U', 'postgres', '-Atc', q)
def one(k):
    label, strat, plan, x = S[k]; c = f'{P}-{k}'; d = f'{W}/l{k}'; os.makedirs(d); crashes = 0; kills = int(x.get('KILLS', 0)); note = ''; resume = float(x.get('RESUME', 0))
    env = dict(SCHEMA=f's{k}', ANCHOR=A, PLAN=json.dumps(plan), STRATEGY=strat, DB=f'postgres://postgres:x@{P}-db/postgres', **{y: z for y, z in x.items() if y in ('HOLD', 'PRESTART')})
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
    L = led(); out = []
    for s, p in plan.items():
        if p.get('crash'): continue
        dues = [A + p['every'] * i for i in range(SECS * 1000 // p['every'])] if p['every'] else [A]
        dues = [u for u in dues if u + p['secs'] * 1000 + 3000 < A + SECS * 1000]          # due early enough to be finished on time
        st = [sum(l[0] == 'start' and l[1] == s and int(l[2]) == u for l in L) for u in dues]
        fin = [min((int(l[3]) for l in L if l[0] == 'done' and l[1] == s and int(l[2]) == u), default=None) for u in dues]
        late = [(f - u) / 1000 - p['secs'] for f, u in zip(fin, dues) if f]
        out.append(f"{s} {len(late)}/{len(dues)} done, {sum(max(0, n - 1) for n in st)} extra attempts (max {max(max(st) - 1, 0)}), late by max {max(late):.0f} s" if late else f"{s} 0/{len(dues)} done, {sum(st)} starts")
    states = sql(f"select string_agg(distinct sched || '=' || state, ',') from s{k}.occ where state in ('suspended','gave-up')")
    res[k] = f"{crashes:3} crashes | " + ' | '.join(out) + (f' | {states}' if states else '') + note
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
    for k in range(len(S)): print(f'{S[k][0]:30}{S[k][1]:10}{res[k]}')
finally:
    for o in reversed(owned): sp.run(['docker', 'network', 'rm', o[1]] if isinstance(o, tuple) else ['docker', 'rm', '-fv', o], capture_output=True)
