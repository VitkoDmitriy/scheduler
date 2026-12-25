"""Unsealed followups after reading. Never used to claim first-pass accuracy."""
from fmt import *
import subprocess,copy,shutil
from pathlib import Path
from copy import deepcopy as cp
def check(tag,case,why):
 p,r,a,c,t=read(case);d=Path('targeted')/tag;shutil.copytree(p,d)
 led=r['ledger'];hist=r['history']
 if tag=='NoDisturbance':
  r.update(no_kills=False,case_id='PD',kill_errors=['kill failed, service kept running']*3)
 if tag=='SilentApiGap':
  hist['culprit']['gaps']=[]
 if tag=='WrongEndCode':
  z=next(y for y in hist['medium']['attempts'] if y['due']==a+12000)
  z.update(code='exit 19')
 if tag=='ShortTimer':
  z=next(y for y in hist['fast']['attempts'] if y['due']==a+26000)
  z['ran']-=85
  for y in t['attempt']+[v['new'] for v in c if v['tbl']=='attempt']:
   if y['id']==z['attempt']and y['ran']!=None:y['ran']=z['ran']
 if tag=='WrongRecovery':
  # App confuses a temporary launch shortage with an interruption. The next physical launch still succeeds.
  src=next(y for y in c if y['tbl']=='attempt' and y['op']=='INSERT' and y['new']['sched']=='fast' and y['new']['due']==a+26000)
  first=cp(src);first['new'].update(id='12345678-0000-0000-0000-abcdeabcedab')
  seq=first['new']['n'];old=cp(first['new'])
  for x in t['attempt']+[z[k] for z in c if z['tbl']=='attempt' for k in ('old','new') if z[k]]:
   if x['n']>=seq:x['n']+=1
  final=dict(old,state='interrupted')
  y=dict(first,tx='987',seen='987:987:',op='UPDATE',old=old,new=final,at_ms=first['commit_ms']+.25,commit_ms=first['commit_ms']+.30)
  src.update(tx='988',seen='988:988:',at_ms=first['commit_ms']+.38,commit_ms=first['commit_ms']+.44)
  src['new']['begun']=int(src['at_ms'])
  for obj in t['attempt']+[z[k] for z in c if z['tbl']=='attempt'for k in ('old','new') if z[k]]+hist['fast']['attempts']:
   if obj.get('attempt',obj.get('id'))==src['new']['id']:obj['begun']=src['new']['begun']
  c[c.index(src):c.index(src)]=[first,y]
  for j,x in enumerate(c):x['seq']=j+1
  t['attempt'].append(final)
  hist['fast']['attempts'].append({**{k:v for k,v in final.items() if k not in ('sched','id','n')},'attempt':final['id']})
  hist['fast']['attempts'].sort(key=lambda v:v['begun'])
 if tag=='EmptySuccess':
  # The service accidentally uses an INNER JOIN on successful attempts and drops interrupted ones,
  # then duplicates the final row in each group. Preserve length by mapping each retry to its latest.
  attempts=hist['long']['attempts']; good=next(z for z in attempts if z['due']==a and z['state']=='success')
  for z in attempts:
   if z['due']==a:z.update(good)
 if tag=='WaitWithoutPlaces':
  for x in r['http_polls']:
   if x['sched']=='culprit' and (x.get('waiting')or{}).get('until'):
    x['waiting']['because']='no place'
 if tag=='FalseLateLaunch':
  # time limit 15.0004 rounded to 15.000 by observer. Use PE3 response delay
  st=r['e_stats'];st.update(confirm_latency_s=15.0,confirmed_at_s=st['req_start_s']+15.0)
 if tag=='NoClock':
  r['clock_probes']=[]
 if tag=='DropOneKill':
  r['kills']=r['kills'][1:]
  r['outages']=r['outages'][1:]
  r['kill_errors']=['no start time available']
 if tag=='UnstartedWithHistory':
  # A real E exit is older than the final HTTP snapshot, yet the API has replaced the lost attempt by a different id.
  z=next(y for y in hist['long']['attempts']if y['state']=='interrupted')
  z.update(attempt='f0a0d000-1234-abcd-1234-abc123456789',due=a+30000)
 if tag=='Fifth':
  for part in ('start','end'):
   r['record_proof'][part]['tables'].append({'name':'extra','persistence':'p','owner':'postgres'})
   r['record_proof'][part]['triggers'].append({'table':'extra','trigger':'test_record','enabled':'O'})
 if tag in ('ShortTimer','WrongRecovery'):
  b=''.join(json.dumps(x)+'\n'for x in c).encode();(d/'change.jsonl').write_bytes(b)
  h=hashlib.sha256(b).hexdigest()
  r['record_proof']['end'].update(change_count_file=len(c),change_count_db=len(c),change_sha256_file=h,change_sha256_db=h)
 (d/'record.json').write_text(json.dumps(r)+'\n');(d/'final_tables.json').write_text(json.dumps(t)+'\n')
 q=subprocess.run(['python3','-B','frozen/check.py',str(d),'frozen/review_benign.json'],capture_output=True,text=True)
 (d/'actual.txt').write_text(q.stdout);(d/'err.txt').write_text(q.stderr)
 print(tag,case,q.returncode,q.stdout.splitlines()[-1] if q.stdout else q.stderr[-110:],why,sep='\t')
for x in [('NoDisturbance','ND','D requested but observer did not inject kills'),('WrongEndCode','PD','API wrong exit code'),('SilentApiGap','PA','API silently omits skips'),('ShortTimer','PD','85 ms omitted consistently'),('WrongRecovery','PD','transient shortage billed as interruption despite no crash'),('EmptySuccess','PD','latest success copied onto all older attempts'),('WaitWithoutPlaces','PA','claims no place with only four schedules and eight places'),('FalseLateLaunch','PE3','15.0004 indistinguishable from legal boundary after rounding'),('NoClock','PE1','no clock calibration'),('DropOneKill','PF','missing observation only'),('UnstartedWithHistory','PD','wrong due/ID of interrupted attempt in HTTP'),('Fifth','PD','additional empty table')]:check(*x)
