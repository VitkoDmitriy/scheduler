# Q02 evidence. Kills a throwaway scheduler at different moments and judges it from outside:
# a ledger written only by the command, due times computed here, and the history read over HTTP.
# Usage: python3 run.py <empty work dir> <name prefix>      Exit 0 if every verdict is the expected one.
import json, os, shutil, subprocess as sp, sys, threading, time, urllib.request
SRC = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(sys.argv[1]); P = sys.argv[2]
I = 18000  # interval: longer than two kills, two recoveries and three command runs
i, s_, f = 'interrupted', 'success', 'failure'
# name, rule, kills during the first due time, defect, expected history of that due time, options, expected verdict
S = [('alo','alo',[],'',[s_],'','ok'), ('alo-claimed','alo',['claimed'],'',[i,s_],'','ok'), ('alo-mid','alo',['start'],'',[i,s_],'','ok'),
 ('alo-twice','alo',['start','start'],'',[i,i,s_],'','ok'), ('alo-worked','alo',['done'],'',[i,s_],'hold','ok'),
 ('alo-retry','alo',['start#2'],'',[f,i,s_],'fail','ok'), ('alo-two','alo',['start'],'',[i,s_],'two','ok'),
 ('init-service','alo',['start'],'',[i,s_],'init','ok'), ('init-container','alo',['start'],'',[i,s_],'init-all','ok'), ('wrapper-check','alo',[],'',[],'supervised-check','refused'),
 ('amo','amo',[],'',[s_],'','ok'), ('amo-claimed','amo',['claimed'],'',[i],'','ok'), ('amo-mid','amo',['start'],'',[i],'','ok'), ('amo-worked','amo',['done'],'',[i],'hold','ok'),
 ('x-overlap','alo',['start'],'',[i,s_],'supervised','broken'),
 ('x-overlap-cmd','alo',['start'],'half-clean',[i,s_],'supervised','broken'),
 ('x-fake-mid','alo',['start'],'fake-success',[i,s_],'','broken'), ('x-fake-worked','alo',['done'],'fake-success',[i,s_],'hold','broken'),
 ('x-silent','alo',['start'],'silent-rerun',[i,s_],'','broken'), ('x-mislabel','alo',['start'],'mislabel',[i,s_],'','broken'),
 ('x-swap','alo',['start'],'swap',[i,s_],'','broken'), ('x-replay','alo',['start'],'replay-done',[i,s_],'','broken'),
 ('x-stuck','alo',['start'],'stuck',[i,s_],'','broken'), ('x-truncate','alo',['start'],'truncate-next',[i,s_],'','broken'),
 ('x-double-next','alo',['start'],'double-next',[i,s_],'','broken'),
 ('x-key-attempt','alo',['start'],'key-per-attempt',[i,s_],'','broken'), ('x-key-due','alo',['start'],'key-due-only',[i,s_],'two','broken')]
owned, res = [], {}
def sh(*a, t=60):
    r = sp.run(a, capture_output=True, text=True, timeout=t)
    if r.returncode: raise RuntimeError(f'{a}: {r.stderr}')
    return r.stdout.strip()
def until(fn, end):
    while time.time() < end:
        v = fn()
        if v: return v
        time.sleep(.05)
def one(s):
    n, rule, kills, defect, expect, opt, _ = s; c = f'{P}-{n}'; d = f'{W}/ledgers/{n}'; os.makedirs(d); E = A + I
    def led(tok='a'):   # rows: event, name in the command, random ID of this start, key, time
        try: return [x for x in (l.split() for l in open(d + '/ledger') if l.endswith('\n')) if x[1] == tok]
        except FileNotFoundError: return []
    def hist():
        try:
            port = sh('docker', 'port', c, '8080').split('\n')[0].rsplit(':', 1)[1]
            return [h for h in json.load(urllib.request.urlopen(f'http://127.0.0.1:{port}/', timeout=2)) if h['sched'] == 'a']
        except Exception: return []
    sup = opt.startswith('supervised'); init = opt.startswith('init'); dead = lambda: sh('docker', 'inspect', '-f', '{{.State.Running}}', c) == 'false'
    def kill():
        if sup or opt == 'init': sh('docker', 'exec', c, 'sh', '-c', 'kill -9 $(cat /ledger/pid)')      # only the service process
        else: sh('docker', 'kill', '-s', 'KILL', c)                                                      # the container's process 1
        assert sup or until(dead, time.time() + 5), 'not dead'
        return len(led())
    def restart():
        if not sup: sh('docker', 'start', c)      # the supervised container restarts the service itself
    env = dict(MODE=rule, DEFECT=defect, CRASH_AT='1' if kills == ['claimed'] else '', ANCHOR=A, INTERVAL=I, SCHEMA=n.replace('-', '_'), SCHEDS='a,b' if opt == 'two' else 'a',
               HOLD='1' if opt == 'hold' else '', FAIL_FIRST='1' if opt == 'fail' else '', RETRY='1' if opt == 'fail' else '', CHECK='1' if not sup or opt == 'supervised-check' else '', DB=f'postgres://postgres:x@{P}-db/postgres')
    entry = ['sh', '-c', 'while :; do node /app/service.mjs; sleep 1; done'] if sup else ['node', '/app/service.mjs']
    sh('docker', 'run', '-d', '--name', c, *(['--init'] if init else []), '--network', P, '-p', '127.0.0.1::8080', '-v', f'{W}/app:/app:ro', '-v', f'{d}:/ledger', '-v', '/lock',   # the lock needs a Docker volume: on a shared macOS folder it silently does nothing
       *sum((['-e', f'{k}={v}'] for k, v in env.items()), []), 'node:24-bookworm-slim', *entry); owned.append(c)
    mark, bad, cut = 0, [], (A + 10000) / 1000
    for k in kills:                                      # kill during the first due time
        if k == 'claimed': assert until(dead, cut), 'crash point not reached'; mark = len(led())
        else:
            ev, _, nth = k.partition('#'); need = int(nth or 1)
            seen = lambda e: sum(l[0] == e for l in led()[mark:]) >= need
            assert until(lambda: seen(ev) and seen('helper'), cut), f'no {k}'; time.sleep(.3); mark = kill()   # the helper holds the lock by now
        restart()
    want = (lambda: any(h['due'] == A and h['outcome'] == s_ for h in hist()) and len(led()) > mark) if rule == 'alo' else (lambda: any(h['due'] == A and h['outcome'] != 'running' for h in hist()))
    settled = until(want, (E - 4000) / 1000)
    if settled: time.sleep(3.3 if defect in ('mislabel', 'swap') else .3); mark2 = kill(); restart()   # second restart, after the outcome is visible
    until(lambda: False, (E + 4500) / 1000)
    if os.path.exists(d + '/refused') and not led(): res[n] = ('refused', ['service refused to run commands, nothing was started'], '(0,0)', ''); return
    L, H = led(), hist(); st = [l for l in L if l[0] == 'start']; done = {l[2] for l in L if l[0] == 'done'}
    first = [l for l in st if int(l[4]) < E]; nxt = [l for l in st if int(l[4]) >= E]; h1 = [h['outcome'] for h in H if h['due'] == A]; h2 = [h['outcome'] for h in H if h['due'] == E]
    fresh = [l for l in L[mark:] if l[0] == 'start' and l in first and l[2] in done]; late = any(int(l[4]) > E - 500 for l in L if l[2] in {x[2] for x in first})
    if not sup and (late or not settled and rule == 'alo' and fresh and s_ in h1): res[n] = ('INCONCLUSIVE', ['recovered, but slower than this setup allows'], '', ''); return
    if rule == 'alo' and not fresh: bad.append('no completed start after the last kill')
    if rule == 'amo' and len(first) > 1: bad.append('started twice')
    if h1 != expect: bad.append('history is not ' + '+'.join(expect))
    if len(first) > len(h1) or len(nxt) != len(h2): bad.append('starts and recorded attempts differ')
    if any(l[0] == 'contended' for l in L): bad.append('OVERLAP: something of an earlier attempt was alive when a new one started')
    if settled and any(l[0] == 'start' and l in first for l in L[mark2:]): bad.append('started again after a final outcome')
    if not settled: bad.append('no final outcome')
    if not any(l[2] in done for l in nxt) or h2 != [s_]: bad.append('next due time did not complete')
    # keys: grouped by (name in the command, due time computed here), never by anything the service says
    keys = {}
    for tok in ('a', 'b'):
        for l in led(tok):
            if l[0] == 'start': keys.setdefault((tok, int(l[4]) >= E), set()).add(l[3])
    if opt == 'two' and settled:
        b = led('b'); bdone = {l[2] for l in b if l[0] == 'done'}
        if not all(any(l[0] == 'start' and (int(l[4]) >= E) == later and l[2] in bdone for l in b) for later in (False, True)): bad.append('the other schedule did not complete at both due times')
    if rule == 'alo' and settled and len(keys) != (4 if opt == 'two' else 2): bad.append('a schedule did not run at a due time')
    if any(len(v) > 1 or '-' in v for v in keys.values()): bad.append('KEY: attempts of one due time have different keys')
    if sum(len(v) for v in keys.values()) > len(set().union(*keys.values())): bad.append('KEY: two due times share a key')
    res[n] = ('broken' if bad else 'ok', bad, f"({len(first)},{sum(l[2] in done for l in first)})", '+'.join(h1))
def guard(s):
    try: one(s)
    except Exception as e: res[s[0]] = ('ERROR', [str(e)[:200]], '', '')
assert not sh('docker', 'ps', '-aq', '--filter', f'name=^{P}-'), 'prefix already in use'
try:
    os.makedirs(W + '/app'); [shutil.copy(f'{SRC}/{x}', W + '/app/') for x in ('service.mjs', 'probe.sh')]
    sh('docker', 'network', 'create', P); owned.append(('net', P))
    sh('docker', 'run', '-d', '--name', f'{P}-db', '--network', P, '-e', 'POSTGRES_PASSWORD=x', 'postgres:17-alpine', '-c', 'max_connections=200'); owned.append(f'{P}-db')
    sh('docker', 'run', '--rm', '-v', f'{W}/app:/app', '-w', '/app', 'node:24-bookworm-slim', 'npm', 'i', '--silent', '--no-audit', '--no-fund', 'pg@8.23.1', t=120)
    assert until(lambda: sp.run(['docker', 'exec', f'{P}-db', 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-c', 'select 1'], capture_output=True).returncode == 0, time.time() + 30)
    A = int(time.time() * 1000) + 8000
    T = [threading.Thread(target=guard, args=(s,)) for s in S]; [t.start() for t in T]; [t.join() for t in T]
    print(f"{'scenario':15}{'(starts,done)':15}{'history of the hit due time':36}{'verdict':13} findings")
    for s in S: v, bad, c, h = res[s[0]]; print(f"{s[0]:15}{c:15}{h:36}{v:13} {'' if v == s[6] else 'UNEXPECTED '}{'; '.join(bad)}")
finally:
    for o in reversed(owned): sp.run(['docker', 'network', 'rm', o[1]] if isinstance(o, tuple) else ['docker', 'rm', '-fv', o], capture_output=True)
sys.exit(any(res[s[0]][0] != s[6] for s in S))
