#!/usr/bin/env python3
"""Run judge_before.py and judge.py side by side on the 19 frozen review_histories/*.json."""
import importlib, json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
HDIR = HERE / 'review_histories'
mod_name = sys.argv[1] if len(sys.argv) > 1 else 'judge'
mod = importlib.import_module(mod_name)

mismatch = 0
for p in sorted(HDIR.glob('*.json')):
    d = json.loads(p.read_text())
    res = mod.judge(d['record'])
    got = res['status']
    exp = d['expected']
    ok = (got == exp)
    if not ok:
        mismatch += 1
    mark = 'OK' if ok else 'MISMATCH'
    print(f'{p.stem:32s} expected={exp:12s} got={got:12s} [{mark}]')
print(f'{mod_name}: {len(list(HDIR.glob("*.json")))} histories, {mismatch} discrepancies')
sys.exit(int(bool(mismatch)))
