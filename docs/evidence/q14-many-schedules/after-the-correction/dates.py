from compare import *
from zoneinfo import ZoneInfo
import datetime as dt
base=Path(sys.argv[1])
jobs={k:(i,ms(d.replace('Z','+00:00'))) for i,k,d in json.load(open('../round15/zones/origin/jobs.json'))}
def stream(p):
 with gzip.open(p,'rt') as f:
  yield from record(f)
def check(p):
 original=base/'A'/'pre.jsonl.gz'
 expected=p/'correct.jsonl.gz' if p.name=='E' else p/'pre.jsonl.gz'
 assert hashlib.sha256(gzip.open(original).read()).digest()==hashlib.sha256(gzip.open(expected).read()).digest()
 count=0;shifted=0;advanced=[0,0];wrong=[];badquiet=0
 for ref,pre,snap,final in strictzip(stream(expected),stream(p/'pre.jsonl.gz'),stream(p/'snapshot.jsonl.gz'),stream(p/'final.jsonl.gz')):
  count+=1;k=ref['id']
  assert k==pre['id']==snap['id']==final['id']
  due=ms(ref['next_due_at'])
  if ms(pre['next_due_at'])-due==60000:shifted+=1
  mi,hr,day,mo,_=ref['cron'].split()
  zone=ZoneInfo(ref['timezone'])
  future=int(dt.datetime(2027,int(mo),int(day),int(hr),int(mi),tzinfo=zone).timestamp()*1000)
  missed=k in jobs and jobs[k][0]>=8
  if due!=(jobs[k][1] if missed else future):badquiet+=1
  for j,v in enumerate((snap,final)):
   if ms(v['next_due_at'])==due:continue
   if missed and ms(v['next_due_at'])==future and ms(v['decided_until'])>=due and ms(v['unfinished_due_at'])==due:
    advanced[j]+=1
   else:wrong.append([k,j,v['next_due_at'],ref['next_due_at'],v['unfinished_due_at'],v['decided_until']])
 details=dict(label=p.name,total=count,independent_due_errors=badquiet,shifted=shifted,accepted_after_recovery=advanced,incorrect=len(wrong),examples=wrong[:3])
 (p/'dates.json').write_text(json.dumps(details,indent=2));print(details,flush=True)
for trial in sys.argv[2:]:check(base/trial)
