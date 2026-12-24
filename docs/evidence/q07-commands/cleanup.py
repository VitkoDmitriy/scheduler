# Q07: which way of cleaning up leaves nothing behind? Usage: python3 run.py <empty work dir> <prefix>
import os, subprocess as sp, sys, threading, time, uuid
W, P, RUN = os.path.abspath(sys.argv[1]), sys.argv[2], 'q07-run=' + uuid.uuid4().hex; APP = os.path.dirname(os.path.abspath(__file__)); IMG = 'node:24-bookworm-slim'
TICK = 'while :; do echo x >> /ledger/left; sleep .1; done'
open(f'{W}/tick.sh', 'w').write(TICK); open(f'{W}/deaf.sh', 'w').write("trap '' TERM HUP INT; " + TICK)
open(f'{W}/hop.sh', 'w').write('echo x >> /ledger/left; setsid sh /cmd/hop.sh & exit\n')      # moves on into a new session all the time, each process lives for a moment
C = {'background process': 'sh /cmd/tick.sh & sleep .3; exit 7', 'new session': 'setsid sh /cmd/tick.sh & sleep .3; exit 7', 'new session, no environment, ignores TERM, parent gone': 'setsid env -i sh -c "sh /cmd/deaf.sh & exit" & sleep .3; exit 7',
     'keeps forking into new sessions': 'setsid env -i sh /cmd/hop.sh & sleep .3; exit 7', 'kills its parent': 'setsid sh /cmd/tick.sh & sleep .3; kill -9 $PPID; sleep .2; exit 7', 'kills everything it can reach': 'setsid sh /cmd/tick.sh & sleep .3; (trap "" TERM; kill -9 -1); sleep .2; exit 7'}
M = ['group', 'marker', 'user', 'helper', 'helper+user']; res = {}
def one(m, c):
    k = f'{M.index(m)}-{list(C).index(c)}'; n = f'{P}-{k}'; d = f'{W}/{k}'; os.makedirs(d); os.chmod(d, 0o777)
    for f in ('left', 'neighbour', 'heartbeat', 'service'): open(f'{d}/{f}', 'w').close(); os.chmod(f'{d}/{f}', 0o666)
    size = lambda f: os.path.getsize(f'{d}/{f}')
    try:
        r = sp.run(['docker', 'run', '-d', '--init', '--label', RUN, '--security-opt', 'no-new-privileges', '--pids-limit', '200', '--memory', '256m', '--cpus', '1', '--name', n, '-v', f'{APP}:/app:ro', '-v', f'{W}:/cmd:ro', '-v', f'{d}:/ledger', '-e', f'METHOD={m}', '-e', f'COMMAND={C[c]}', IMG, 'node', '/app/cleanup.mjs'], capture_output=True, text=True)
        if r.returncode: res[m, c] = r.stderr[:80]; return
        time.sleep(5); a = {f: size(f) for f in ('left', 'neighbour', 'heartbeat')}; time.sleep(1.5); b = {f: size(f) for f in a}
        seen = sp.run(['docker', 'top', n, '-eo', 'pid,args'], capture_output=True, text=True).stdout; silent = any(f'/cmd/{x}.sh' in seen for x in ('tick', 'deaf', 'hop'))      # also finds one that writes nothing
        log = [l.split() for l in open(f'{d}/service')]; clean = next((l for l in log if l[0] in ('clean', 'blocked')), None); up = b['heartbeat'] > a['heartbeat']
        res[m, c] = ', '.join([x for x in ('SERVICE DEAD' if not up else '', 'NEIGHBOUR DEAD' if up and b['neighbour'] == a['neighbour'] else '', 'LEFT BEHIND' if up and (silent or b['left'] > a['left']) else '') if x] + [' '.join(clean) if clean else 'never clean'])
        if not a['left']: res[m, c] += ' (never started)'
    except Exception as e: res[m, c] = f'CRASHED {e}'[:80]
try: T = [threading.Thread(target=one, args=(m, c)) for m in M for c in C]; [t.start() for t in T]; [t.join() for t in T]
finally:      # removes only what carries the label of this run
    ids = sp.run(['docker', 'ps', '-aq', '--filter', f'label={RUN}'], capture_output=True, text=True).stdout.split()
    if ids: sp.run(['docker', 'rm', '-f', '-v', *ids], capture_output=True)
for c in C: print(c); [print(f'   {m:12} {res.get((m, c))}') for m in M]
