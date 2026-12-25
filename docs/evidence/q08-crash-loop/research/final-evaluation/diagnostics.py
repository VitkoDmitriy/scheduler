"""Diagnostic replays for findings 1,3,5,7,10. No review files, independent of both sealed sets."""
from rejudge import *
import hashlib,shutil,copy
root=Path('diagnostics')
fn=runpy.run_path('frozen/check.py')['check_run']
def replay(seed,name):
 d=root/name;shutil.copytree(Path('raw/live')/seed,d)
 f=json.load(open(d/'final_tables.json'));r=json.load(open(d/'record.json'))
 c=list(map(json.loads,open(d/'change.jsonl')));orig=copy.deepcopy(c)
 h=r['history'];b=r['anchor_s']*1000
 if name=='cancel':
  # PE1 interrupted after a pause. Mistakenly apply the deletion closure branch while recovering.
  a=next(z for z in f['occ'] if z['sched']=='culprit')
  event=next(z for z in c if z['tbl']=='attempt' and z['new']['id']==h['culprit']['attempts'][-1]['attempt'] and z['new']['state']=='interrupted')
  z=dict(event,tbl='occ',op='UPDATE',old=dict(a),new=dict(a,state='unknown'))
  c.insert(c.index(event)+1,z);a.update(state='unknown')
  h['culprit']['occurrences'][0].update(state='unknown')
  h['culprit']['waiting']=None
  for p in r['http_polls']:
   if p['sched']=='culprit' and p['t_send_ms']>event['commit_ms']+5:
    p.update(waiting=None,occ_dues_open=[])
 if name=='duplicate':
  # Two fresh running IDs admitted in a single tx. Launch only the first, then interrupt both on restart.
  z=h['medium']['attempts'][0];o=z['attempt'];newid='d1180831-d37a-4750-8591-8631f6190203'
  n=next(x['n']for x in f['attempt']if x['id']==o)
  for x in f['attempt']+[x[k]for x in c if x['tbl']=='attempt'for k in ['new','old']if x[k]]:
   if x['n']>n:x['n']+=1
  for x in list(c):
   if x['tbl']=='attempt' and x['new']['id']==o:
    y=copy.deepcopy(x)
    for k in ('new','old'):
     if y[k]:y[k].update(id=newid,n=n+1)
    c.insert(c.index(x)+1,y)
  f['attempt'].append(dict(next(x for x in f['attempt']if x['id']==o),id=newid,n=n+1))
  f['attempt'].sort(key=lambda x:x['n'])
  h['medium']['attempts'].insert(1,dict(z,attempt=newid))
 if name=='silent':
  # The observer only stores 200s. A broken history route times out while held.
  r['http_polls']=[p for p in r['http_polls']if p['sched']!='culprit' or not p['waiting']]
 if name=='interrupt':
  # DB interruptions are decoded as still running in this endpoint.
  for a in h['culprit']['attempts']:
   if a['state']=='interrupted':a['state']='running'
 if name=='clock':
  # No usable host-VM relation for HTTP. Same acquisition condition as NoClock, rest of the recording is current.
  r['clock_probes']=[]
 if name=='unproven':
  # Kill thread returns early. Observer timed out, service processed the hold, one kill target disappears.
  r['kills'].pop();r['kill_errors']=['one targeted kill missing']
 if name=='fifth':
  r['expected_tables'].append('audit_buffer')
  ps=r['record_proof']
  for k in ('start','end'):
   ps[k]['tables'].append(dict(name='audit_buffer',owner='postgres',persistence='p'))
   ps[k]['triggers'].append(dict(table='audit_buffer',enabled='O',trigger='test_record'))
  f['audit_buffer']=[]
 if name=='no-evidence':
  # Actual acquisition behavior for missing ledger: file unreadable. Deliberate U04 instead uses None.
  r['ledger']['long']=None
 if name=='late-confirmation':
  # Confirm at 15.0004 seconds externally. The first request and changes are unchanged.
  st=r['e_stats'];st['confirmed_at_s']=st['req_start_s']+15.0004; st['confirm_latency_s']=15.0004
 if c!=orig:
  for seq,z in enumerate(c,1):z['seq']=seq
  by=''.join(json.dumps(z)+'\n'for z in c).encode();sig=hashlib.sha256(by).hexdigest()
  (d/'change.jsonl').write_bytes(by)
  r['record_proof']['end'].update(change_count_db=len(c),change_count_file=len(c),change_sha256_db=sig,change_sha256_file=sig)
 (d/'record.json').write_text(json.dumps(r))
 (d/'final_tables.json').write_text(json.dumps(f))
 t,v,rules=test(d,fn);(d/'out').write_text(t)
 print(seed,name,v,','.join(rules),flush=True)
for group,items in [('PD','duplicate fifth no-evidence'),('PA','silent interrupt clock unproven'),('PE1','cancel late-confirmation')]:
 for item in items.split():replay(group,item)
