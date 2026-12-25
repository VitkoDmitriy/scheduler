from rejudge import *
import hashlib,shutil
fn=runpy.run_path('frozen/check.py')['check_run']
for tag in ('misclassified','still-running','failed-read','verify-order'):
 p=Path('diagnostics')/tag;shutil.copytree('raw/live/PD',p)
 r=json.load(open(p/'record.json'));b=r['anchor_s']*1000
 a=r['history']['medium']['attempts'][0];aid=a['attempt']
 if tag=='misclassified':
  c=list(map(json.loads,open(p/'change.jsonl')));t=json.load(open(p/'final_tables.json'))
  z=next(x for x in c if x['tbl']=='attempt' and x['new']['id']==aid and x['op']=='UPDATE')
  for row in [a,z['new'],next(x for x in t['attempt']if x['id']==aid)]:
   row.update(state='not started',why='EAGAIN',ended=int(z['at_ms'])-1)
  (p/'final_tables.json').write_text(json.dumps(t))
  by=''.join(json.dumps(z)+'\n'for z in c).encode();sig=hashlib.sha256(by).hexdigest()
  (p/'change.jsonl').write_bytes(by)
  r['record_proof']['end'].update(change_sha256_db=sig,change_sha256_file=sig)
 if tag=='still-running': a.update(state='running')
 if tag=='failed-read':
  # A route leaks 503s after restart. Old in-window HTTP polls may be intact.
  r['history_read'].pop('medium')
 if tag=='verify-order':
  # Outside clock has detected a backward step over a millisecond resolution launch. Illustration only.
  s=next(x for x in r['ledger']['fast']if x[0]=='S' and int(x[1])==b+12000)
  c=next(x for x in map(json.loads,open(p/'change.jsonl')) if x['tbl']=='attempt' and x['op']=='INSERT' and x['new']['sched']=='fast' and x['new']['due']==b+12000)
  orig=int(s[2]);s[2]=str(orig-8)
  for samp in r['vm_clock_samples']:
   if c['commit_ms'] < samp[0] < orig+400:samp[0]-=8
  (p/'fast').write_text(''.join(' '.join(x)+'\n'for x in r['ledger']['fast']))
  print(tag,'commit',c['commit_ms']-b,'S before',orig-b,'S with step',int(s[2])-b,'sampled',[(w-b,round(w-a,1))for w,a,_ in r['vm_clock_samples']if abs(w-orig)<600])
 (p/'record.json').write_text(json.dumps(r))
 t,v,rules=test(p,fn);(p/'out').write_text(t)
 print(tag,aid,v,rules)
