from pathlib import Path
import sys,gzip,hashlib,json,traceback,collections
sys.path.insert(0,'source')
from judge import judge
def run(group):
    index={r[0]:r[1:] for r in (l.strip().split('\t') for l in open('forecast'+group+'.tsv'))}
    stat=collections.Counter()
    with open('new'+group+'.jsonl','x') as out:
        for x in map(json.loads,gzip.open('paired'+group+'.jsonl.gz','rt')):
            s=x['key'];r=x['record'];want=x['want']
            assert [want,x['reason'],hashlib.sha256(json.dumps(r,sort_keys=True,separators=(',',':')).encode()).hexdigest()]==index.pop(s)
            try:y=judge(r)
            except Exception:y=dict(status='ERROR',details=traceback.format_exc())
            stat[want,y['status']]+=1
            print(json.dumps(dict(id=s,expected=want,result=y)),file=out)
        assert not index
    print(group,stat)
if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else '')
