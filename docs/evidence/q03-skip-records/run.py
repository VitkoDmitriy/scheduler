# Usage: python3 run.py <empty work dir> <name prefix>. Starts PostgreSQL and one Node.js container, prints the measurements and removes both.
import os, shutil, subprocess as sp, sys, time
SRC = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(sys.argv[1]); P = sys.argv[2]; owned = []
def sh(*a, t=120):
    r = sp.run(a, capture_output=True, text=True, timeout=t)
    if r.returncode: raise RuntimeError(f'{a}: {r.stderr[-2000:]}')
    return r.stdout.strip()
assert not sh('docker', 'ps', '-aq', '--filter', f'name=^{P}-'), 'prefix already in use'
try:
    shutil.copy(SRC + '/measure.mjs', W); sh('docker', 'network', 'create', P); owned.append(('network', 'rm', P))
    sh('docker', 'run', '-d', '--name', f'{P}-db', '--network', P, '-e', 'POSTGRES_PASSWORD=x', 'postgres:17-alpine'); owned.append(('rm', '-fv', f'{P}-db'))
    sh('docker', 'run', '--rm', '-v', f'{W}:/app', '-w', '/app', 'node:24-bookworm-slim', 'npm', 'i', '--silent', '--no-audit', '--no-fund', 'pg@8.23.1', 'cron-parser@5', 'croner@9')
    for _ in range(150):
        if sp.run(['docker', 'exec', f'{P}-db', 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-c', 'select 1'], capture_output=True).returncode == 0: break
        time.sleep(.2)
    print(sh('docker', 'run', '--rm', '--name', f'{P}-app', '--network', P, '-e', f'DB=postgres://postgres:x@{P}-db/postgres', '-v', f'{W}:/app', '-w', '/app', 'node:24-bookworm-slim', 'sh', '-c', 'npm ls --depth=0 | tail -n +2; node measure.mjs', t=300))
finally:
    for o in reversed(owned): sp.run(['docker', *o], capture_output=True)
