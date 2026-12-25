"""Offline checks of the public inspect_run.py CLI. No Docker runs."""
from copy import deepcopy
from pathlib import Path
import json, subprocess, sys, tempfile

root=Path(__file__).resolve().parent
rows=[json.loads(line) for line in (root/'run1.jsonl').read_text().splitlines()]
original=next(x['observations'] for x in rows if x['kind']=='events')
def check(label,expected,events=original,later_kill=False):
    sample=deepcopy(rows)
    next(x for x in sample if x['kind']=='events')['observations']=events
    if later_kill:
        next(x for x in sample if x['kind']=='after_input_change')['events'].append('kill 2000000000000000000')
    with tempfile.NamedTemporaryFile(mode='w',prefix='architect-review-q08-',suffix='.jsonl') as f:
        for row in sample: print(json.dumps(row),file=f)
        f.flush()
        result=subprocess.run([sys.executable,str(root/'inspect_run.py'),f.name],capture_output=True,text=True,timeout=5)
    observed=result.returncode==0
    if observed!=expected or (not observed and 'ValueError:' not in result.stderr):
        raise RuntimeError((label,result.returncode,result.stderr))
    print(label, 'accepted' if observed else 'rejected')

check('archive',True)
def fixture(counts):
    tokens=[a for count in counts for a in ['start',*(['oom']*count),'die']]
    return [f'{a} {i*10}' for i,a in enumerate(tokens,1)]
for counts in [(2,1,1),(1,2,1),(1,1,2),(3,2,2),(0,2,1),(2,0,1),(1,2,0)]:
    check(str(counts),min(counts)>0,fixture(counts))
for action in ['kill','stop']:
    for index in (2,5,8):
        f=fixture([1,1,1])
        f.insert(index,f'{action} {index*10+5}')
        check(f'{action} before end {index//3+1}',False,f)
check('stray OOM',False,fixture([1,1,1])+['oom 100'])
check('partial',False,fixture([1,1,1])[:-1])
check('out of order timestamps',False,['start 10','oom 35']+fixture([1,1,1])[2:])
check('later kill',False,later_kill=True)
