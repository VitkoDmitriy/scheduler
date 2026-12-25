from pathlib import Path
from collections import Counter,defaultdict
import sys,json
sys.path.insert(0,'source')
from judge import judge
for root in sys.argv[1:]:
    cases=defaultdict(str);c=Counter()
    with open(root+'.jsonl','x') as dest:
        for p in sorted(Path('.').glob('*/ledger/*/record.json') if root=='live' else Path(root).glob('*/*/record.json')):
            item=json.load(open(p));r=item['record'];q=judge(r);v=item['verdict']
            if q['status']!=v['status']:print(p,v['status'],'->',q['status'])
            cases[p.parts[0] if root=='live' else p.parts[1]]+=q['status'][0]
            print(json.dumps(dict(path=str(p),v=q)),file=dest)
            for k in ('metrics','settlement_metrics'):
                if k not in q:continue
                for n,s in q[k].items():
                    for k2,z in s.items():
                        if k2 in v[k][n] and z!=v[k][n][k2]:c[k2]+=1
    print(root,sum(map(len,cases.values())),dict(cases),c)
