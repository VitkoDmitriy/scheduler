# Q05 evidence: pause, resume and delete with work in flight. Usage: python3 run.py <empty work dir> <name prefix>
import json, os, shutil, subprocess as sp, sys, threading, time, urllib.error, urllib.request
SRC = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(sys.argv[1]); P = sys.argv[2]; owned = []; res = {}; good = False; END = 13.6
# Due every 3 s from second 0, one retry 2 s after a failure. A command that is not listed works and takes 0.3 s.
# case: commands as exit code:seconds, killed at, started again at, extra settings, requests, and by hand: starts (due time, earliest, latest), end of occurrence 0, due times passed over because of the pause or deletion
S = 'success'; LATER = [(9, 9, 9.7), (12, 12, 12.7)]; GAP = [(3, 6, 2, 'paused')]; TWO = [(3, 3, 1, 'busy, paused'), (6, 6, 1, 'paused')]; LAG = .3      # a command writes its start a moment after its launch, so a smaller delay proves nothing
H = {'a retry waits, killed during the pause': ('1:0.3', 2, 2.6, {}, [(1, 'pause'), (1.5, 'pause'), (7.5, 'resume')], [(0, 0, .7), (0, 7.5, 8.3)] + LATER, S, GAP),
     'a retry waits, short pause': ('1:0.3', 0, 0, {}, [(.8, 'pause'), (1.4, 'resume')], [(0, 0, .7), (0, 2.3, 2.9), (3, 3, 3.7), (6, 6, 6.7)] + LATER, S, []),
     'killed while running and paused': ('hang', 1.5, 2.1, {}, [(1, 'pause'), (7.5, 'resume')], [(0, 0, .7), (0, 7.5, 8.3)] + LATER, S, GAP),
     'the command ends during the pause': ('0:2', 0, 0, {}, [(1, 'pause'), (4, 'resume')], [(0, 0, .7), (6, 6, 6.7)] + LATER, S, [(3, 3, 1, 'paused')]),
     'a due time was waiting before the pause': ('0:4', 0, 0, {}, [(3.5, 'pause'), (7, 'resume')], [(0, 0, .7)] + LATER, S, TWO),
     'deleted while running, then killed': ('hang', 1.5, 2.1, {}, [(1, 'delete'), (5, 'resume')], [(0, 0, .7)], 'unknown', []),
     'deleted while a retry waits': ('1:0.3', 0, 0, {}, [(1, 'delete')], [(0, 0, .7)], 'failed', []),
     'deleted while running, then it fails': ('1:2', 0, 0, {}, [(1, 'delete')], [(0, 0, .7)], 'failed', []),
     'the command always crashes the service': (' '.join(['crash'] * 30), 0, 0, {}, [(3.5, 'pause')], None, 'open', TWO[:1]),
     'paused between saved start and launch': ('0:0.3', 0, 0, {'GAP': 1200}, [(.4, 'pause'), (4, 'resume')], [(0, 1.2, 1.9), (6, 7.2, 7.9), (9, 10.2, 10.9), (12, 13.2, 13.6)], S, [(3, 3, 1, 'paused')]),
     'paused while a transaction is in doubt': ('1:0.3', 0, 0, {'HANG': 3500}, [(1, 'pause'), (7.5, 'resume')], [(0, 0, .7), (0, 7.5, 8.3)] + LATER, S, TWO),
     'killed before the pause is confirmed': ('0:0.3', 0, 2, {'DIE': 1}, [(1, 'pause'), (7.5, 'resume')], [(0, 0, .7)] + LATER, S, GAP),
     'start saved, reply lost, then paused': ('0:0.3', 0, 0, {'LOSE': 1}, [(.4, 'pause'), (4.5, 'resume')], [(0, 4.5, 5.3), (6, 6, 6.7)] + LATER, S, [(3, 3, 1, 'paused')]),
     'start saved, reply lost, then deleted': ('0:0.3', 0, 0, {'LOSE': 1}, [(.4, 'delete')], [], 'not-started', []),
     'failed, deleted during the retry, killed': ('1:0.3 hang', 3.9, 4.5, {}, [(3.3, 'delete')], [(0, 0, .7), (0, 2.3, 2.9)], 'failed', [(3, 3, 1, 'busy, deleted')])}
RETRY, SHORT, CUT, ENDS, QUEUED, DELRUN, DELRETRY, DELFAIL, CRASH, GAPPED, DOUBT, LOST, HELD, NEVER, DELCUT = H
RUNS = [('hold', c) for c in H] + [('cancel', RETRY), ('drain', RETRY), ('drain', CRASH), ('catch-up', QUEUED)] + [('x-memory', RETRY), ('x-since', RETRY), ('x-no-record', RETRY), ('x-timer', SHORT), ('x-rhythm', ENDS), ('x-recover', CUT), ('x-delete-recovers', DELRUN), ('x-label', DELRUN), ('x-delete-retries', DELRETRY), ('x-late-launch', GAPPED), ('x-last-check', GAPPED), ('x-early-ok', DOUBT), ('x-memory', LOST), ('x-launch-anyway', HELD), ('x-launch-anyway', NEVER)]
def sh(*a, t=60):
    r = sp.run(a, capture_output=True, text=True, timeout=t)
    if r.returncode: raise RuntimeError(f'{a}: {r.stderr}')
    return r.stdout.strip()
def one(k):
    rule, case = RUNS[k]; cmds, kill, back, more, asks, want, end, gaps = H[case]; d = f'{W}/l{k}'; os.makedirs(d); open(d + '/log', 'w').close(); bad = []; c = f'{P}-{k}'; at = lambda: time.time() - A; until = lambda t: time.sleep(max(0, t - at()))
    env = dict(SCHEMA=f's{k}', RULE=rule, CMDS=cmds, KILL=int(kill * 1000), ANCHOR=A * 1000, PERIOD=3000, DB=f'postgres://postgres:x@{P}-db/postgres', **more)
    prog = ['sh', '-c', 'while :; do node /app/service.mjs; done'] if case == CRASH else ['node', '/app/service.mjs']
    sh('docker', 'run', '-d', '--init', '--name', c, '--network', P, '-p', '127.0.0.1::3000', '-v', f'{W}/app:/app:ro', '-v', f'{d}:/ledger', *sum((['-e', f'{y}={z}'] for y, z in env.items()), []), 'node:24-bookworm-slim', *prog); owned.append(c)
    url = [None]
    def http(path='', method='GET', t=4):
        try:
            if not url[0]: url[0] = 'http://' + sh('docker', 'port', c, '3000').split('\n')[0] + '/'
            r = urllib.request.urlopen(urllib.request.Request(url[0] + path, method=method), timeout=t); return r.status, r.read()
        except urllib.error.HTTPError as e: return e.code, b''
        except (OSError, RuntimeError): return 0, b''
    while http()[0] != 200: time.sleep(.05)
    if at() > 0: raise RuntimeError(f'ready only at {at():.1f} s')
    def restart(): until(back); assert sh('docker', 'inspect', '-f', '{{.State.Running}}', c) == 'false', 'not killed'; url[0] = None; sh('docker', 'start', c)
    boot = threading.Thread(target=restart) if back else None; boot and boot.start()
    log = []; seen = None; closed = None                                                            # (request, sent, confirmed, code)
    for t, what in asks:
        until(t); sent = at(); code = 0
        while True:
            code, _ = http(what, 'POST')
            if code in (200, 409): break
            if at() > END - 1: raise RuntimeError(f'{what} was never confirmed')
            if not code:                                                                            # no answer: read the state first, so that repeating cannot hide a lost change
                while (r := http())[0] != 200: time.sleep(.05)
                seen = seen or json.loads(r[1])['sched']['state']
            time.sleep(.1)
        log.append((what, sent, at(), code))
        if what == 'delete': closed = json.loads(http()[1])['occ'][0]['state']
    until(END); G = json.loads(http()[1] or b'null') or {}; L = [l.split() for l in open(d + '/log') if l.endswith('\n')]; a = [(round(int(l[0]) / 1000 - A), int(l[1]) / 1000 - A) for l in L]
    stop = None                                                                                     # after a confirmed pause or deletion, nothing starts until a resume is sent
    for what, sent, ok, code in log:
        if what == 'resume' and code == 200: stop and bad.extend(['started after the confirmation'] if any(stop + LAG < s < sent for _, s in a) else []); stop = None
        elif what != 'resume' and stop is None: stop = ok
    if stop and any(s > stop + LAG for _, s in a): bad.append('started after the confirmation')
    if want is not None and (len(a) != len(want) or any(w[0] != u or not w[1] - .1 <= s <= w[2] for (u, s), w in zip(a, want))): bad.append('wrong starts')
    if want is None and sum(s < log[0][1] for _, s in a) < 2: bad.append('ERROR no crash loop')
    occ = {round(o['due'] / 1000 - A): o['state'] for o in G['occ']}; skips = [(round(g['first'] / 1000 - A), round(g['last'] / 1000 - A), g['n'], g['why']) for g in G['skip']]
    if occ.get(0) != end or any(v != S for u, v in occ.items() if 0 < u < 12): bad.append(f'history: {occ}')
    if skips != gaps: bad.append(f'passed over: {skips}')
    if log[0][0] == 'pause' and len(log) == 1 and abs(G['sched']['since'] / 1000 - A - log[0][2]) > 1: bad.append('wrong time of the pause')
    if case == RETRY and mid.get(k) and mid[k] > 1.4: bad.append('wrong time of the pause')
    if case == DELRUN and log[1][3] != 409: bad.append('a deleted schedule was resumed')
    if case in (DELRETRY, NEVER) and closed != end: bad.append(f'right after the deletion: {closed}')
    if case == LOST and seen != 'paused': bad.append(f'after the restart: {seen}')
    if case == DELCUT and [(r['cause'], r['state']) for r in G['attempts']] != [('first', 'failure'), ('retry', 'interrupted')]: bad.append('wrong attempts')
    if case == DOUBT and log[0][2] < 3.7: bad.append('confirmed too early')
    res[k] = (' '.join(f'{u}@{s:.1f}' for u, s in a) if len(a) < 9 else f'{len(a)} starts, the last at {a[-1][1]:.1f}', f"{log[0][0]} confirmed at {log[0][2]:.1f}", '; '.join(dict.fromkeys(bad)) or 'ok')
mid = {}
def peek(k):                                                                                        # when does the service say it was paused, read during the pause
    time.sleep(max(0, A + 6.5 - time.time()))
    try: mid[k] = json.load(urllib.request.urlopen('http://' + sh('docker', 'port', f'{P}-{k}', '3000').split('\n')[0], timeout=3))['sched']['since'] / 1000 - A
    except Exception: pass
def guard(k):
    try: one(k)
    except Exception as e: res[k] = ('', '', 'ERROR ' + repr(e)[:300])
assert not sh('docker', 'ps', '-aq', '--filter', f'name=^{P}-'), 'prefix already in use'
try:
    os.makedirs(W + '/app'); shutil.copy(SRC + '/service.mjs', W + '/app/')
    sh('docker', 'network', 'create', P); owned.append(('net', P))
    sh('docker', 'run', '-d', '--name', f'{P}-db', '--network', P, '-e', 'POSTGRES_PASSWORD=x', 'postgres:17-alpine', '-c', 'max_connections=400'); owned.append(f'{P}-db')
    sh('docker', 'run', '--rm', '-v', f'{W}/app:/app', '-w', '/app', 'node:24-bookworm-slim', 'npm', 'i', '--silent', '--no-audit', '--no-fund', 'pg@8.23.1', t=120)
    for _ in range(150):
        if sp.run(['docker', 'exec', f'{P}-db', 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-c', 'select 1'], capture_output=True).returncode == 0: break
        time.sleep(.2)
    A = int(time.time()) + 8
    T = [threading.Thread(target=guard, args=(k,)) for k in range(len(RUNS))] + [threading.Thread(target=peek, args=(k,)) for k in range(len(RUNS)) if RUNS[k][1] == RETRY]; [t.start() for t in T]; [t.join() for t in T]
    print(f"{'rule':18}{'case':42}{'starts: due time @ second':42}{'':30}compared with the rule hold")
    for k in range(len(RUNS)): print(f'{RUNS[k][0]:18}{RUNS[k][1]:42}{res[k][0]:42}{res[k][1]:30}{res[k][2]}')
    good = all(res[k][2] == 'ok' if RUNS[k][0] == 'hold' else res[k][2] != 'ok' and 'ERROR' not in res[k][2] for k in range(len(RUNS))); print('expected verdicts:', good)
finally:
    for o in reversed(owned): sp.run(['docker', 'network', 'rm', o[1]] if isinstance(o, tuple) else ['docker', 'rm', '-fv', o], capture_output=True)
sys.exit(0 if good else 1)
