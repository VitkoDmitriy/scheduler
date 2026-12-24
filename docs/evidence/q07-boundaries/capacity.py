# Q07 v5: more work than places. The rules for accepting and for the order, with the same work and the same window. Everything is measured from outside.
# Usage: python3 capacity.py <empty work dir> <prefix>
import json, os, statistics, subprocess as sp, sys, threading, time, urllib.request, uuid
W, P = os.path.abspath(sys.argv[1]), sys.argv[2]; APP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app'); RUN = 'q07-run=' + uuid.uuid4().hex; net = False; res = {}
N, M, END, KILL = 12, 2, 40, 21; ids = [f's{i}' for i in range(N)]
CMD = {'all': 'echo "$n" > /dev/null; sleep 2; echo "E $(date +%s%3N) 0" >> /ledger/$ID; exit 0'}
ORDER = '.sort((a, b) => since(a) - since(b))'
X = {'engine': [], 'x-accepts-at-once': [("    if (taken >= SLOTS) { if (!queued.has(s.id)) queued.set(s.id, now); continue }\n    taken++ ", '    0 '), ('if (!next) { taken--; busy', 'if (!next) { busy'), ('  try {\n    spares.set(', '  line.push(id); while (taken >= SLOTS || line[0] !== id) await sleep(20)\n  line.shift(); taken++\n  try {\n    spares.set('), ('const busy =', 'const line = [], busy =')],
     'x-fixed-order': [(ORDER, '.sort((a, b) => +a.id.slice(1) - +b.id.slice(1))')]}
NAME = {'engine': 'A place first, longest waiting first (proposed)', 'x-accepts-at-once': 'Accept at once, then wait in line (Q03 today)', 'x-fixed-order': 'A place first, always in the same order'}
RUNS = [(e, k) for e in X for k in (False, True)]
def sh(*a, t=60):
    r = sp.run(a, capture_output=True, text=True, timeout=t)
    if r.returncode: raise RuntimeError(f'{a}: {r.stderr}')
    return r.stdout.strip()
def one(j):
    try: measure(j)
    except Exception as e: res[j] = f'CRASHED {type(e).__name__} {e}'[:300]
def measure(j):
    e, kill = RUNS[j]; d = f'{W}/{j}'; os.makedirs(d); os.chmod(d, 0o777); c = f'{P}-{j}'; at = lambda: time.time() - A; until = lambda t: time.sleep(max(0, t - at())); base = [None]
    for i in ids: open(f'{d}/{i}', 'w').close(); os.chmod(f'{d}/{i}', 0o666)
    cmds = {i: f'ID={i}; ' + CMD['all'] for i in ids}
    sh('docker', 'run', '-d', '--init', '--label', RUN, '--cap-drop', 'ALL', '--cap-add', 'SETUID', '--cap-add', 'SETGID', '--security-opt', 'no-new-privileges', '--name', c, '--network', P, '-p', '127.0.0.1::3000', '-v', f'{APP}:/app:ro', '-v', f'{d}:/ledger', '-e', f'ANCHOR={A * 1000}', '-e', f'SLOTS={M}', '-e', f'DB=postgres://postgres:x@{P}-db/d{j}', '-e', f'COMMANDS={json.dumps(cmds)}', 'node:24-bookworm-slim', 'node', f'/app/{e}.mjs')
    def http(path, post=False):
        try: base[0] = base[0] or 'http://' + sh('docker', 'port', c, '3000').split('\n')[0] + '/'; return json.loads(urllib.request.urlopen(urllib.request.Request(base[0] + path, method='POST' if post else 'GET'), timeout=5).read() or 'true')
        except Exception: return None
    for i in ids:
        while not http(f'{i}/create', True) and at() < 0: time.sleep(.1)
    assert at() < 0, 'not ready in time'
    before = after = 1e9
    if kill: until(KILL); before = at(); sh('docker', 'kill', '-s', 'KILL', c); after = at(); base[0] = None; sh('docker', 'start', c)
    until(END); H = {i: http(i) for i in ids}; r = lambda x: round(x / 1000 - A)
    L = {i: [l.split() for l in open(f'{d}/{i}') if l.endswith('\n')] for i in ids}
    waits, delays, again, still, never, spans, own = [], [], [], {}, 0, [], {}
    for i in ids:      # what an observer sees until END. free: since when it could run something, that is its first due time not used yet, the end of its last run, or the kill that ended its run
        free, due, seen, own[i], began = 0, None, {}, 0, 1e9
        for l in L[i] + [None]:
            t = int(l[2 if l[0] == 'S' else 1]) / 1000 - A if l else END
            if free is None and began < before and t > after: free = after; spans[-1][1] = before      # killed while it ran, a recovery is owed
            if t >= END: break
            if l[0] == 'S':
                assert not before <= t <= after, 'start during the kill, not clear on which side'
                due = r(int(l[1])); (again if due in seen else waits).append(t - free); delays.append(t - due) if due not in seen else None; seen[due] = seen.get(due, 0) + (t < before); own[i] = max(own[i], t - free); free, began = None, t; spans.append([t, END])
            else: free = max(due + 3, t); spans[-1][1] = t
        if free is not None and free < END: still[i] = END - free; own[i] = max(own[i], END - free)
        for x in {r(a['due']) for a in H[i]['attempts']}: never += max(0, sum(a['state'] == 'interrupted' and r(a['due']) == x for a in H[i]['attempts']) - seen.get(x, 0))
    # the recorded reason is checked against the ledger: were the places really taken from the first to the last of these due times?
    full = [sum(max(0, min(b, r(g['last'])) - max(a, r(g['first']))) for a, b in spans) / (M * (r(g['last']) - r(g['first']))) for i in ids for g in H[i]['gaps'] if 'no place' in g['why'] and g['last'] > g['first'] and not (r(g['first']) <= after and r(g['last']) >= before)]
    done = {i: len({a['due'] for a in H[i]['attempts'] if a['state'] == 'success'}) for i in ids}; gaps = {}
    for i in ids:
        for g in H[i]['gaps']: gaps[g['why']] = gaps.get(g['why'], 0) + g['count']
    everything = waits + again + list(still.values()); f = lambda x: f'{statistics.median(x):.1f} / {max(x):.1f} s' if x else 'none'
    res[j] = {'wait, launched only (median / longest)': f(waits), 'wait, with recoveries and those still waiting': f(everything), 'delay after the accepted due time': f(delays), 'skipped, by reason': gaps, 'due times with a saved result': sum(done.values()), 'fewest and most per schedule': f'{min(done.values())} to {max(done.values())}', 'schedules that never ran': sum(not any(l[0] == 'S' for l in L[i]) for i in ids), 'recorded as interrupted, but never started': never, 'wait for a recovery': f(again), 'places used while "no place was free" was recorded, lowest': f'{min(full):.0%}' if full else 'none', 'each schedule: longest wait (saved results)': ', '.join(f'{own[i]:.0f} s ({done[i]})' for i in ids)}
try:
    src = open(f'{APP}/engine.mjs').read()
    for x, edits in X.items():
        s = src
        for a, b in edits: assert s.count(a) == 1, (x, a, s.count(a)); s = s.replace(a, b)
        if x != 'engine': open(f'{APP}/{x}.mjs', 'w').write(s)
    sh('docker', 'network', 'create', '--label', RUN, P); net = True; sh('docker', 'run', '-d', '--label', RUN, '--name', P + '-db', '--network', P, '-e', 'POSTGRES_PASSWORD=x', 'postgres:17-alpine', '-c', 'max_connections=600')
    while sp.run(['docker', 'exec', P + '-db', 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-qc', 'select 1'], capture_output=True).returncode: time.sleep(.25)
    sh('docker', 'exec', P + '-db', 'sh', '-c', ' && '.join(f'createdb -h 127.0.0.1 -U postgres d{j}' for j in range(len(RUNS))))
    A = int(time.time()) + 9; T = [threading.Thread(target=one, args=(j,)) for j in range(len(RUNS))]; [t.start() for t in T]; [t.join() for t in T]
    print(f'{N} schedules due every 3 s, {M} places, commands of 2 s, {END} s. Expected longest wait: about {((N - 1) // M + 1) * 2} s')
    for kill in (False, True):
        print(f'\n== {"service killed after " + str(KILL) + " s" if kill else "no kill"}')
        for j, (e, k) in enumerate(RUNS):
            if k == kill: print(NAME[e]); [print(f'   {a}: {b}') for a, b in res[j].items()] if isinstance(res[j], dict) else print('  ', res[j])
finally:
    own = sp.run(['docker', 'ps', '-aq', '--filter', f'label={RUN}'], capture_output=True, text=True).stdout.split()
    if own: sp.run(['docker', 'rm', '-f', '-v', *own], capture_output=True)
    if net: sp.run(['docker', 'network', 'rm', P], capture_output=True)
    [os.remove(f'{APP}/{x}.mjs') for x in X if x != 'engine' and os.path.exists(f'{APP}/{x}.mjs')]
