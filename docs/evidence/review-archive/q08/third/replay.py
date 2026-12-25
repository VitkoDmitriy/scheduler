import sys, json, traceback
from pathlib import Path
sys.path.insert(0,'source')
from judge import judge
def check(folder,out):
  with open(out,'x') as f:
    for p in sorted(folder.glob('*/*/record.json') if folder.name=='archived' else folder.glob('*/ledger/*/record.json')):
        doc=json.load(open(p))
        try:v=judge(doc['record'])
        except Exception:v={'status':'ERROR','err':traceback.format_exc()}
        print(p,doc['verdict']['status'],v['status'],[k for k in set(doc['verdict'])|set(v) if doc['verdict'].get(k)!=v.get(k)])
        print(json.dumps(dict(path=str(p),v=v)),file=f)
if __name__=='__main__':check(Path('archived'),'replayed.jsonl')
