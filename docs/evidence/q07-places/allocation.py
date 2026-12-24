# Q07: more work than places. When is a due time accepted, when is an attempt created, and who gets the next place? Same work, same window, everything measured from outside.
# Usage: python3 allocation.py <empty work dir> <prefix>
import json, os, statistics, subprocess as sp, sys, threading, time, urllib.request, uuid
W, P = os.path.abspath(sys.argv[1]), sys.argv[2]; APP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app'); RUN = 'q07-run=' + uuid.uuid4().hex; net = False; res = {}
N, M, END, KILL = 12, 2, 40, 21; WAIT = 2000
WORK = lambda i: f'ID=s{i}; sleep 2; ' + ('if [ $((n % 2)) = 1 ]; then c=1; else c=0; fi; ' if i == 0 else 'c=0; ') + 'echo "E $(date +%s%3N) $c" >> /ledger/$ID; exit $c'      # s0 fails every other time and is retried
LOOP = lambda i: f'ID=s{i}; sleep {9 if i < 2 else .5}; echo "E $(date +%s%3N) 0" >> /ledger/$ID; exit 0'      # two commands that never finish, because the service dies every 5 s
ORDER = '.sort((a, b) => since(a) - since(b))'; FIRST = lambda what: (ORDER, f'.sort((a, b) => !!b.{what} - !!a.{what} || since(a) - since(b))')
AT_ONCE = [("    if (taken >= SLOTS) { if (!queued.has(s.id)) queued.set(s.id, now); continue }\n    taken++ ", '    0 '), ('if (!next) { taken--; busy', 'if (!next) { busy'), ('  try {\n    const child = await start(id, next)', '  line.push(id); while (taken >= SLOTS || line[0] !== id) await sleep(20)\n  line.shift(); taken++\n  try {\n    const child = await start(id, next)'), ('const busy =', 'const line = [], busy =')]
X = {'today': ('place-first', AT_ONCE), 'place-first': ('place-first', []), 'x-place-started': ('place-first', [FIRST('owed')]), 'engine': ('engine', []), 'x-started': ('engine', [FIRST('attempted')]), 'x-fixed': ('engine', [(ORDER, '.sort((a, b) => +a.id.slice(1) - +b.id.slice(1))')])}
NAME = {'today': 'Accept with an attempt, then wait in line (Q03 as written)', 'place-first': 'Q03-R1: accept only with a place. Longest waiting first', 'x-place-started': 'Q03-R1. Interrupted, retries and held work first', 'engine': 'Accept at once, attempt only with a place. Longest waiting first', 'x-started': 'Accept at once, attempt only with a place. Interrupted, retries and held work first', 'x-fixed': 'Accept at once, attempt only with a place. Always the same order (control)'}
RUNS = [(e, m) for m in ('none', 'kill', 'loop') for e in X]
def sh(*a, t=60):
    r = sp.run(a, capture_output=True, text=True, timeout=t)
    if r.returncode: raise RuntimeError(f'{a}: {r.stderr}')
    return r.stdout.strip()
def one(j):
    try: measure(j)
    except Exception as e: res[j] = f'CRASHED {type(e).__name__} {e}'[:300]
def measure(j):
    e, mode = RUNS[j]; kill = mode == 'kill'; loop = mode == 'loop'; ids = [f's{i}' for i in range(8 if loop else N)]; d = f'{W}/{j}'; os.makedirs(d); os.chmod(d, 0o777); c = f'{P}-{j}'; at = lambda: time.time() - A; until = lambda t: time.sleep(max(0, t - at())); base = [None]
    for i in ids: open(f'{d}/{i}', 'w').close(); os.chmod(f'{d}/{i}', 0o666)
    cmds = {i: (LOOP if loop else WORK)(k) for k, i in enumerate(ids)}
    sh('docker', 'run', '-d', '--init', '--label', RUN, '--cap-drop', 'ALL', '--cap-add', 'SETUID', '--cap-add', 'SETGID', '--security-opt', 'no-new-privileges', '--name', c, '--network', P, '-p', '127.0.0.1::3000', '-v', f'{APP}:/app:ro', '-v', f'{d}:/ledger', '-e', f'FIRST_USER={30000 + j * 20}', '-e', f'ANCHOR={A * 1000}', '-e', f'SLOTS={M}', '-e', f'DB=postgres://postgres:x@{P}-db/d{j}', '-e', f'COMMANDS={json.dumps(cmds)}', 'node:24-bookworm-slim', 'node', f'/app/{e}.mjs')
    def http(path, post=False):
        try: base[0] = base[0] or 'http://' + sh('docker', 'port', c, '3000').split('\n')[0] + '/'; return json.loads(urllib.request.urlopen(urllib.request.Request(base[0] + path, method='POST' if post else 'GET'), timeout=5).read() or 'true')
        except Exception: return None
    for i in ids:
        while not http(f'{i}/create', True) and at() < 0: time.sleep(.1)
    assert at() < 0, 'not ready in time'
    before = after = 1e9
    if kill: until(KILL); before = at(); sh('docker', 'kill', '-s', 'KILL', c); after = at(); base[0] = None; sh('docker', 'start', c)
    for t in range(5, END, 5) if loop else []: until(t); sh('docker', 'kill', '-s', 'KILL', c); base[0] = None; sh('docker', 'start', c)
    until(END)
    while not all(http(i) for i in ids): time.sleep(.1); assert at() < END + 10, 'no answer'
    H = {i: http(i) for i in ids}; r = lambda x: round(x / 1000 - A)
    L = {i: [l.split() for l in open(f'{d}/{i}') if l.endswith('\n')] for i in ids}
    done = {i: len({a['due'] for a in H[i]['attempts'] if a['state'] == 'success' and a['ended'] / 1000 - A <= END}) for i in ids}; starts = {i: sum(l[0] == 'S' and int(l[2]) / 1000 - A < END for l in L[i]) for i in ids}
    if loop: res[j] = {'saved results of each healthy schedule': ', '.join(str(done[i]) for i in ids[2:]), 'starts of the two commands that never finish': f'{starts["s0"]}, {starts["s1"]}', 'healthy schedules that never ran, waited all the time': sum(not starts[i] for i in ids[2:])}; return
    first, ages, retries, recoveries, never, own = [], [], [], [], 0, {}
    for i in ids:      # what an observer sees until END. free: since when it could run something, that is its first due time not used yet, the end of its last run, the planned time of its retry, or the kill that ended its run
        free, kind, due, seen, own[i], began = 0, first, None, {}, 0, 1e9
        for l in L[i] + [None]:
            t = int(l[2 if l[0] == 'S' else 1]) / 1000 - A if l else END
            if free is None and began < before and t > after: free, kind = after, recoveries      # killed while it ran
            if t >= END: break
            if l[0] == 'S':
                assert not before <= t <= after, 'start during the kill, not clear on which side'
                due = r(int(l[1])); assert (kind is first) == (due not in seen), f'{i}: not the expected kind of start'
                kind.append(t - free); own[i] = max(own[i], t - free); seen.__contains__(due) or ages.append(t - due); seen[due] = seen.get(due, 0) + (t < before); free, began = None, t
            else: free, kind = (t + WAIT / 1000, retries) if l[2] == '1' and seen[due] < 2 and i == 's0' else (max(due + 3, t), first)
        if free is not None and free < END: kind.append(END - free); own[i] = max(own[i], END - free)
        for x in {r(a['due']) for a in H[i]['attempts']}: never += max(0, sum(a['state'] == 'interrupted' and r(a['due']) == x for a in H[i]['attempts']) - seen.get(x, 0))
    gaps = {}
    for i in ids:
        for g in H[i]['gaps']: gaps[g['why']] = gaps.get(g['why'], 0) + g['count']
    plain = sum(g['count'] for i in ids for g in H[i]['gaps'] if g['why'] == 'newer'); wrong = 0      # a due time that passed "while the one before waited to start" must lie before that start in the ledger
    for i in ids:
        begin = {}; [begin.setdefault(r(int(l[1])), int(l[2]) / 1000 - A) for l in L[i] if l[0] == 'S']
        for g in H[i]['gaps']:
            if 'waited to start' in g['why']: wrong += not r(g['last']) <= begin[max(x for x in begin if x < r(g['first']))] + .1
    held = [sum(1 for o in H[i]['occurrences'] if o['state'] == 'open') for i in ids]
    f = lambda x: f'{statistics.median(x):.1f} / {max(x):.1f} s ({len(x)})' if x else 'none'
    res[j] = {'wait of a new due time, with those still waiting': f(first), 'wait of a retry after its planned time': f(retries), 'wait of a recovery after the kill': f(recoveries), 'age of an occurrence at its first start': f(ages), 'starts': sum(starts.values()), 'due times that succeeded within the window, result saved, all and per schedule': f'{sum(done.values())}, {min(done.values())} to {max(done.values())}', 'never ran within the window': sum(not n for n in starts.values()), 'recorded as interrupted, but never started': never, 'skipped, by reason': gaps, 'reasons that contradict the ledger': wrong, 'skipped without circumstances': plain, 'accepted and unfinished at the end': sum(held), 'each schedule: longest wait (saved results)': ', '.join(f'{own[i]:.0f} s ({done[i]})' for i in ids)}
try:
    for x, (base, edits) in X.items():
        s = open(f'{APP}/{base}.mjs').read()
        for a, b in edits: assert s.count(a) == 1, (x, a, s.count(a)); s = s.replace(a, b)
        if x != base: open(f'{APP}/{x}.mjs', 'w').write(s)
    sh('docker', 'network', 'create', '--label', RUN, P); net = True; sh('docker', 'run', '-d', '--label', RUN, '--name', P + '-db', '--network', P, '-e', 'POSTGRES_PASSWORD=x', 'postgres:17-alpine', '-c', 'max_connections=600')
    while sp.run(['docker', 'exec', P + '-db', 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-qc', 'select 1'], capture_output=True).returncode: time.sleep(.25)
    sh('docker', 'exec', P + '-db', 'sh', '-c', ' && '.join(f'createdb -h 127.0.0.1 -U postgres d{j}' for j in range(len(RUNS))))
    A = int(time.time()) + 9; T = [threading.Thread(target=one, args=(j,)) for j in range(len(RUNS))]; [t.start() for t in T]; [t.join() for t in T]
    print('(median / longest, number)')
    for m, title in (('none', f'{N} schedules due every 3 s, {M} places, commands of 2 s, {END} s'), ('kill', f'the same, service killed after {KILL} s'), ('loop', 'two commands of 9 s and six healthy ones of 0.5 s, 2 places, service killed every 5 s')):
        print(f'\n== {title}')
        for j, (e, k) in enumerate(RUNS):
            if k == m: print(NAME[e]); [print(f'   {a}: {b}') for a, b in res[j].items()] if isinstance(res[j], dict) else print('  ', res[j])
finally:
    own = sp.run(['docker', 'ps', '-aq', '--filter', f'label={RUN}'], capture_output=True, text=True).stdout.split()
    if own: sp.run(['docker', 'rm', '-f', '-v', *own], capture_output=True)
    if net: sp.run(['docker', 'network', 'rm', P], capture_output=True)
    [os.remove(f'{APP}/{x}.mjs') for x, (base, _) in X.items() if x != base and os.path.exists(f'{APP}/{x}.mjs')]
