#!/usr/bin/env python3
"""
Run live Q08 batches (<= 3 services per batch, C disturbed only with C disturbed),
acquiring and releasing the shared measuring.lock per batch, and logging every run.
Usage: python3 run_batches.py <batch_spec.json>
"""
import json, os, subprocess as sp, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOCK = Path('/private/tmp/claude-501/s/846267384818/scratchpad/arch/measuring.lock')
LOG = HERE / 'live' / 'run_log.jsonl'

def acquire_lock():
    while True:
        try:
            os.mkdir(LOCK)
            return
        except FileExistsError:
            time.sleep(1.0)

def release_lock():
    try:
        os.rmdir(LOCK)
    except OSError:
        pass

def run_batch(name, cases, record=True, out_sub='live'):
    out_dir = HERE / out_sub
    out_dir.mkdir(parents=True, exist_ok=True)
    flag = '--record' if record else '--no-record'
    prefix = f'architect-audit-{name}'
    cmd = ['python3', '-B', str(HERE / 'harness.py'), str(out_dir), prefix, '--cases', *cases, flag]
    acquire_lock()
    t0 = time.time()
    try:
        r = sp.run(cmd, capture_output=True, text=True, timeout=360)
    finally:
        release_lock()
    dt = round(time.time() - t0, 1)
    entry = {
        'batch': name, 'cases': cases, 'record': record, 'out_sub': out_sub,
        'rc': r.returncode, 'elapsed_s': dt,
        'stdout': [ln for ln in r.stdout.splitlines() if ln.strip()],
        'stderr': r.stderr.strip()[-400:],
    }
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, 'a') as lf:
        lf.write(json.dumps(entry) + '\n')
    print(f'BATCH {name} ({cases}, rec={record}) rc={r.returncode} {dt}s', flush=True)
    if r.returncode != 0:
        print('  STDERR:', entry['stderr'], flush=True)
        return False
    if record:
        for cid in cases:
            cdir = out_dir / cid
            if not (cdir / 'record.json').exists():
                print(f'  {cid}: MISSING record.json', flush=True)
                continue
            cr = sp.run(['python3', '-B', str(HERE / 'check.py'), str(cdir)], capture_output=True, text=True, timeout=60)
            lines = cr.stdout.splitlines()
            ver = next((l for l in reversed(lines) if l.startswith('VERDICT ')), 'ERR')
            fails = [l.split(' | ')[1] for l in lines if l.startswith('FAILED ')]
            uncls = [l.split(' | ')[1] for l in lines if l.startswith('UNCLEAR ')]
            revs = [l for l in lines if l.startswith('REVIEW ')]
            uniq_f = list(dict.fromkeys(fails))[:4]
            uniq_u = list(dict.fromkeys(uncls))[:3]
            print(f'  {cid}: {ver} | fails={uniq_f} | unclear={uniq_u} | reviews={len(revs)}', flush=True)
    return True

def main():
    batches = json.loads(Path(sys.argv[1]).read_text())
    for b in batches:
        run_batch(b['name'], b['cases'], b.get('record', True), b.get('out_sub', 'live'))

if __name__ == '__main__':
    main()
