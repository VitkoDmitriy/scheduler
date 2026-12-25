import json,sys,collections,hashlib,traceback,signal
signal.alarm(30)
sys.path.insert(0,'source')
from judge import judge
def batch(outfile,adapt=lambda x:x['record']):
    cnt=collections.Counter()
    with open(outfile,'x') as out:
        for x in map(json.loads,open('sealed/sealed.jsonl')):
            assert hashlib.sha256(json.dumps(x['record'],ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()==x['sha']
            r=adapt(x)
            try:q=judge(r)
            except Exception:q=dict(status='ERROR',info=traceback.format_exc())
            print(json.dumps(dict(key=x['key'],expected=x['want'],result=q)),file=out)
            cnt[x['want'],q['status']]+=1
    print(cnt)
if __name__=='__main__':batch('blind.jsonl')
