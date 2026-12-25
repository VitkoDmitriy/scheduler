from pathlib import Path
from collections import Counter
import sys, json
sys.path.insert(0,'source')
from judge import judge
inv=Counter()
print('source','row','case','expected','observed',sep='\t')
for path in ['probes','extra','direct','single','follow','boundary','scores']:
 for k,x in enumerate(map(json.loads,open(path+'.jsonl')),1):
    r=x['record']
    q=judge(r)
    assert json.loads(json.dumps(q))==x['observed'],(path,k)
    inv[x['want'],q['status']]+=1
    print(path,k,x['name'],x['want'],q['status'],sep='\t')
print(inv,file=sys.stderr)
