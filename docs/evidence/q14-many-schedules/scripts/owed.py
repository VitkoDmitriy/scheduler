from capacity import *
from zoneinfo import ZoneInfo
import math
from concurrent.futures import ThreadPoolExecutor
base=28991;active=8;miss=1000
assert base+active+miss==29999
def iso(t):return datetime.fromtimestamp(t,timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')
def defn(i,t):
 d=datetime.fromtimestamp(t,ZoneInfo('Europe/Berlin'))
 marker='f=/data/q$'+'{SCHEDULER_IDEMPOTENCY_KEY%/*}; '
 if i<active:
  marker+='if test -f "$f"; then echo "$SCHEDULER_IDEMPOTENCY_KEY" >> "$f"; else echo "$SCHEDULER_IDEMPOTENCY_KEY" >> "$f"; sleep 240; fi'
 else:marker+='echo "$SCHEDULER_IDEMPOTENCY_KEY" >> "$f"'
 return dict(name='debt'+str(i),timezone='Europe/Berlin',command=marker,cron=f'{d.minute} {d.hour} {d.day} {d.month} *')
def files(label):
 data=dc('exec','-T','scheduler','sh','-c','for f in /data/q*; do if test -f "$f"; then cat "$f"; fi; done')
 (s.ev/(label+'.txt')).write_text(data+'\n')
 return data.splitlines()
def resume(v):
 i,key,due=v
 code,data=s.req('/schedules/'+key+'/resume','POST')
 if code!=200 or json.loads(data)['nextDueAt']!=due:return i,code,data[:200]
def api(v):
 i,key,due=v
 code,data=s.req('/schedules/'+key+'/history')
 if code!=200:return [key,code,False]
 e=json.loads(data)['entries']
 r=next((a for a in e if a['type']=='occurrence'),{})
 pairs=[[a['kind'],a['state']] for a in r.get('attempts',[])]
 wanted=[['first','interrupted'],['recovery','succeeded']] if i<active else [['first','succeeded']]
 return [key,code,r.get('state')=='succeeded' and r.get('dueAt')==due and len(e)==1 and pairs==wanted,e]
def verify(stage,keys,defs,original):
 code,data=s.req('/schedules')
 with gzip.open(s.ev/(stage+'.json.gz'),'wb',compresslevel=1) as f:f.write(data)
 assert code==200
 rows=json.loads(data)['schedules']
 assert len(rows)==len(original)+len(keys)
 found={a['id']:a for a in rows}
 assert len(found)==len(rows) and set(found)==set(original+keys)
 bad=0
 for pos,uid in enumerate(original+keys):
  a=found[uid];spec=s.spec(pos) if pos<base else defs[pos-base]
  if not all(a[k]==v for k,v in spec.items()) or a['state']!='active':bad+=1
 s.log('all_ids',label=stage,n=len(rows),bad=bad)
 assert bad==0
def test():
 s.guard();s.load(base,1000)
 original=s.ids()
 target=math.ceil((time.time()+24)/60)*60
 dates=[target]*active+[target+60]*miss
 defs=[defn(i,t) for i,t in enumerate(dates)]
 body=json.dumps(dict(version=1,schedules=defs),separators=(',',':')).encode()
 assert len(body)<1048576
 (s.ev/'input.json').write_bytes(body)
 code,out=s.req('/import','POST',body,pr+'-owed')
 (s.ev/'import.json').write_bytes(out)
 assert code==201
 keys=json.loads(out)['ids']
 jobs=[(i,k,iso(dates[i])) for i,k in enumerate(keys)]
 with ThreadPoolExecutor(max_workers=10) as pool:
  errors=[v for v in pool.map(resume,jobs) if v]
  assert not errors,errors[:2]
 (s.ev/'jobs.json').write_text(json.dumps(jobs))
 s.log('active',first_due=iso(target),missed_due=iso(target+60))
 verify('before',keys,defs,original)
 # User number limit, a harmless no-op must be refused.
 code,body=s.req('/schedules','POST',b'{"command":":","intervalSeconds":86400}',pr+'-extra')
 s.log('extra',code=code,body=body.decode()[:160])
 time.sleep(max(0,target-time.time()))
 for n in range(40):
  seen=files('prekill'+str(n))
  if len(seen)>=8:break
  time.sleep(.25)
 assert sorted(seen)==sorted(k+'/'+d for i,k,d in jobs[:8])
 s.log('first_markers',n=len(seen))
 dc('kill','scheduler')
 if getattr(s.slot,'conn',None):s.slot.conn.close();s.slot.conn=None
 assert run('docker','inspect','-f','{{.State.Running}}',s.app)=='false'
 s.log('killed',wait=target+61-time.time())
 assert time.time()<target+60
 time.sleep(max(0,target+61-time.time()))
 measure('debt',.25,0,182,'kill',29999,stopped=True,verify=False)
 for n in range(100):
  code,b=s.req('/metrics')
  data=b.decode();(s.ev/f'metrics{n}').write_text(data)
  match=re.search('scheduler_attempts_total[{]outcome="succeeded"[}] ([0-9]+)',data)
  if match and int(match.group(1))>=len(jobs):break
  if n%10==0:s.log('draining',n=n,succeeded=match and match.group(1))
  time.sleep(1)
 verify('after',keys,defs,original)
 final=files('done')
 expected=[k+'/'+d for i,k,d in jobs]+seen
 s.log('ledger',recorded=len(final),expected=len(expected),match=sorted(final)==sorted(expected))
 with ThreadPoolExecutor(max_workers=8) as pool:
  answers=list(pool.map(api,jobs))
 with gzip.open(s.ev/'history.json.gz','wt') as f:json.dump(answers,f)
 failures=[a for a in answers if not a[2]]
 s.log('histories',checked=len(answers),failed=len(failures),example=failures[:1])
 assert not failures and sorted(final)==sorted(expected)
if __name__=='__main__':test()
