# Q02 evidence: can a command take the service down, and can that become an ordinary command failure?
# Usage: python3 run.py <empty work dir> <name prefix>      Each case runs 5 times in a container limited to 200 MB.
import json, os, subprocess as sp, sys, time
from concurrent.futures import ThreadPoolExecutor
W = os.path.abspath(sys.argv[1]); P = sys.argv[2]; N = 5; owned = []
# The service: starts a small healthy command and the bad one, reports how each ended, and says it is alive.
SVC = '''const {spawn}=require('child_process'),fs=require('fs');const {CMD,PRE='',UIDN}=process.env;process.on('SIGTERM',()=>process.exit(0));
const o={stdio:'ignore',...(UIDN?{uid:+UIDN,gid:+UIDN}:{})};const go=(n,c)=>spawn('/bin/sh',['-c',PRE+c],o).on('exit',(x,s)=>fs.appendFileSync('/l/out',n+'='+(s||x)+'\\n'));
go('healthy','sleep 4');setTimeout(()=>go('bad',CMD),300);setTimeout(()=>{fs.appendFileSync('/l/out','service=alive\\n');process.exit(0)},7000)'''
BIG = 'head -c 600M /dev/zero | tail > /dev/null'                    # one process that wants 600 MB
SMALL = '''for i in $(seq 60); do sh -c 'x=$(head -c 6000000 /dev/zero | tr "\\\\0" a); sleep 5; echo ${#x}' & done; wait'''   # 60 shells holding 6 MB each
KILL = 'kill SIG $(grep -l "[s]\\.js" /proc/[0-9]*/cmdline | cut -d/ -f3)'          # like "pkill -f" in a careless test script
ADJ = 'echo 1000 > /proc/self/oom_score_adj; '                        # needs no privilege; children inherit it
C = [('one 600 MB process', BIG, {}, []), ('one 600 MB process, OOM score raised', BIG, dict(PRE=ADJ), []), ('one 600 MB process, ulimit -v 150 MB', BIG, dict(PRE='ulimit -v 150000; '), []),
     ('60 small processes, 6 MB each', SMALL, {}, []), ('60 small processes, OOM score raised', SMALL, dict(PRE=ADJ), []), ('60 small processes, ulimit -v 150 MB', SMALL, dict(PRE='ulimit -v 150000; '), []),
     ('kill the service process: SIGTERM, service is process 1', KILL.replace('SIG', '-TERM'), {}, []),
     ('kill the service process: SIGKILL, service is process 1', KILL.replace('SIG', '-KILL'), {}, []),
     ('kill the service process: SIGKILL, under docker-init', KILL.replace('SIG', '-KILL'), {}, ['--init']),
     ('the same, commands run as another user', KILL.replace('SIG', '-KILL'), dict(UIDN='1000'), ['--init']),
     ('SIGTERM, service is process 1, commands run as another user', KILL.replace('SIG', '-TERM'), dict(UIDN='1000'), [])]
def sh(*a):
    r = sp.run(a, capture_output=True, text=True, timeout=60)
    if r.returncode: raise RuntimeError(f'{a}: {r.stderr}')
    return r.stdout.strip()
def one(a):
    k, r = a; name, cmd, env, opt = C[k]; c = f'{P}-{k}-{r}'; d = f'{W}/{k}-{r}'; os.makedirs(d); open(d + '/s.js', 'w').write(SVC); os.chmod(d, 0o777)
    sh('docker', 'run', '-d', '--name', c, '--memory', '200m', '--memory-swap', '200m', '--pids-limit', '400', *opt, *sum((['-e', f'{x}={y}'] for x, y in dict(env, CMD=cmd).items()), []), '-v', d + ':/l', 'node:24-bookworm-slim', 'node', '/l/s.js'); owned.append(c)
    end = time.time() + 20
    while sh('docker', 'inspect', '-f', '{{.State.Running}}', c) == 'true' and time.time() < end: time.sleep(.2)
    o = dict(l.strip().split('=') for l in open(d + '/out')) if os.path.exists(d + '/out') else {}
    code = sh('docker', 'inspect', '-f', '{{.State.ExitCode}}', c); sh('docker', 'rm', '-fv', c); owned.remove(c)
    return k, ('service survived' if 'service' in o else f'SERVICE DOWN (exit {code})', 'bad=' + o.get('bad', '?'), 'healthy=' + o.get('healthy', '?'))
assert not sh('docker', 'ps', '-aq', '--filter', f'name=^{P}-'), 'prefix already in use'
try:
    with ThreadPoolExecutor(10) as ex: R = list(ex.map(one, [(k, r) for r in range(N) for k in range(len(C))]))
    for k in range(len(C)):
        t = {}
        for x, v in R:
            if x == k: t[v] = t.get(v, 0) + 1
        print(f'{C[k][0]:66}' + '; '.join(f'{n}x {", ".join(v)}' for v, n in t.items()))
finally:
    for c in list(owned): sp.run(['docker', 'rm', '-fv', c], capture_output=True)
