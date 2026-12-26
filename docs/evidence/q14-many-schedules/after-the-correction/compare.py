from itertools import zip_longest
def strictzip(*iterables):
 missing=object()
 for values in zip_longest(*iterables,fillvalue=missing):
  if any(x is missing for x in values):raise ValueError("different record counts")
  yield values
"""No database access. Compare complete, pre-command committed snapshots with first principles and each other."""
from pathlib import Path
import sys,hashlib,gzip,json,datetime as dt
from decimal import Decimal as D
trouble=('strikes','interruptions','trouble_since','last_interrupted_at','last_run_ms','start_deadline','held_until')
def ms(x):
 if x==None:return None
 assert x.endswith('+00:00'),x
 raw=x[:-6];base,_,digits=raw.partition('.')
 return round(dt.datetime.fromisoformat(base+'+00:00').timestamp())*1000+int(digits.ljust(3,'0'))
def record(source):
 for l in source:
  yield json.loads(l)
def utc_epoch(raw):return int(D(raw)*1000)
def extract(path):
 d={a['tag']:a for a in record((path/'trace.jsonl').read_text().splitlines())}
 rows=(path/'samples.txt').read_text().splitlines()
 prior=d['original']['lives'].splitlines()[-1].split('|')
 snap=next(l.split('|') for l in rows if l.startswith('SNAP|'))
 fence=next(l.split('|') for l in rows if l.startswith('FENCE|'))
 ready=int(snap[2])>int(prior[0])
 if not ready:
  result={'snapshot':'no committed recovery','fence':fence[1:],'attempts':d['end']['attempts']}
  (path/'comparison.json').write_text(json.dumps(result,indent=2))
  return result
 origin=utc_epoch(snap[3]);died=int(D(prior[2]))
 n=0;bad=0;first=[];seen=set();digest=hashlib.sha256()
 assert prior[3]=='f'
 with gzip.open(path/'pre.jsonl.gz','rt') as f, gzip.open(path/'snapshot.jsonl.gz','rt') as g, gzip.open(path/'initial-attempts.jsonl.gz','rt') as h,gzip.open(path/'normalized.jsonl.gz','wt',compresslevel=1) as w:
  for old,new,att in strictzip(record(f),record(g),record(h)):
   uid=old['id']
   assert uid==new['id']==att['schedule_id'] and uid not in seen and att['result']==None
   seen.add(uid)
   assert [old[k] for k in trouble if k!="start_deadline"]==[0,0,None,None,None,None]
   n+=1
   diff=[k for k in set(new)|set(old) if k not in trouble and old.get(k)!=new.get(k)]
   actual=[new['strikes'],new['interruptions'],ms(new['trouble_since'])-died if new['trouble_since'] else None,ms(new['last_interrupted_at'])-died if new['last_interrupted_at'] else None,new['last_run_ms'],ms(new['start_deadline'])-origin if new['start_deadline'] else None,ms(new['held_until'])-origin if new['held_until'] else None]
   expected=[1,1,0,0,max(0,died-ms(att['started_at'])),24500,None]
   if diff or actual!=expected:
    bad+=1
    if len(first)<2:first.append([uid,diff,actual,expected])
   norm=dict(new);norm.update(zip(trouble,actual))
   line=json.dumps(norm,sort_keys=True,separators=(',',':'))+'\n'
   digest.update(line.encode());w.write(line)
 result={'snapshot':'committed','life':origin,'previous_last_seen':died,'fence':fence[1:],'schedules':n,'mismatch_count':bad,'examples':first,'normalized_sha256':digest.hexdigest(),'complete':n==29999 and fence[1:]==['0','29999','0']}
 (path/'comparison.json').write_text(json.dumps(result,indent=2))
 return result
def compare(reference,path):
 diff=0;examples=[]
 with gzip.open(reference/'normalized.jsonl.gz','rt') as a,gzip.open(path/'normalized.jsonl.gz','rt') as b:
  for old,new in strictzip(a,b):
   if old==new:continue
   diff+=1
   if len(examples)<3:
    l,r=json.loads(old),json.loads(new)
    examples.append([l['id'],{k:[l.get(k),r.get(k)] for k in l.keys()|r.keys() if l.get(k)!=r.get(k)}])
 return {'reference':str(reference),'other':str(path),'different_rows':diff,'examples':examples}
if __name__=='__main__':
 selected=None
 for arg in sys.argv[1:]:
  path=Path(arg)
  res=extract(path)
  print(arg,res,flush=True)
  if not res.get('complete'):continue
  if not selected:selected=path
  else:
   c=compare(selected,path)
   (path/'pair.json').write_text(json.dumps(c,indent=2))
   print(c,flush=True)
