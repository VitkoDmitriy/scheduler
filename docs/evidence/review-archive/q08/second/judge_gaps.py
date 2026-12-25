import sys,json
from pathlib import Path
sys.path.insert(0,'source')
from judge import judge
with open('gap-results.jsonl','x') as f:
 for p in sorted(Path('gap-cases').glob('*.json')):
    c=json.loads(p.read_text());v=judge(c['record'])
    print(p.stem,c['expected'],v['status'],v['healthy_failures'],v['inconclusive'])
    print(json.dumps(dict(id=p.stem,expected=c['expected'],result=v)),file=f)
