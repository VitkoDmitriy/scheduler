import json,pathlib,hashlib,collections,datetime,sys
from pathlib import Path
l=[json.loads(z) for z in open('raw/live/run_log.jsonl')]
def sig(p): return hashlib.sha256(p.read_bytes()).hexdigest()
expected=[(v['out_sub'],k) for v in l for k in v['cases']]
files=[p for d in ['live','live-norec']for p in Path('raw',d).glob('*/record.json')]
print('runs,batches,unique,failed,listing matches',len(expected),len(l),len(set(expected)),sum(z['rc']!=0 for z in l), sorted(expected)==sorted((p.parent.parent.name,p.parent.name)for p in files))
def start_barrier(files):
 cnt=collections.Counter()
 for x in files:
  p=x.parent;r=json.loads(x.read_text());s=r['record_proof']['start'];b=r['record_proof']['end']
  cnt[(s.get('svc_conns'),s.get('connect_revoked'),s['sched_rows_before'])]+=1
  if r['record_enabled']:
   if sig(p/'change.jsonl')!=b['change_sha256_db'] or b['open_transactions'] or b['prepared_xacts']:print('issue',x)
 print('svc count, revoked, preexisting',cnt)
start_barrier(files)
print('Old handover',collections.Counter(json.load(open(p))['record_proof']['start'].get('svc_conns') for p in Path('size/live').glob('*/record.json')))
for folder in ('size/live','raw/live','fresh/record'):
 d=Path(folder)/'H05';r=json.load(open(d/'record.json'))
 b=r['anchor_s']*1000;attempts=r['history']['medium']['attempts']
 t=next(x for x in attempts if x['due']==b+12000 and x['state']=='success')
 end=int(next(x[2] for x in r['ledger']['medium']if x[0]=='E'and int(x[1])==b+12000))
 samples=r.get('vm_clock_samples',[])
 print('H05',folder,'samples',len(samples), 'end E, reported, error',end-b,t['ended']-b,t['ended']-end)
 if samples:
  i=max(i for i,v in enumerate(samples)if v[0]<=t['ended'])
  j=min(i for i,v in enumerate(samples)if v[0]>=end)
  print('maximum backward allowance by second sample brackets',max(w+1-m for w,m,_ in samples[i:j+1])-min(w-m for w,_,m in samples[i:j+1]))
for folder in ('raw/live','raw/ux'):
 hashes=collections.Counter()
 for p in sorted(Path(folder).glob('*/record.json')):
  r=json.load(open(p));pr=r['record_proof']['end'];ca=p.parent/'change.jsonl'
  key=pr.get('change_sha256_db')==sig(ca) if ca.exists() else 'none'
  hashes[key]+=1
  if key!=True:print('incomplete change export',p.parent.name)
 print(folder,hashes)
print('Detail of X controls')
for n in ('X16','X19','X25','X26'):
 p=Path('raw/ux')/n;r=json.load(open(p/'record.json'));cs=list(map(json.loads,open(p/'change.jsonl')));snap=list(map(json.loads,open(p/'snapshots.jsonl')))
 b=r['anchor_s']*1000
 for z in cs:
  if z['tbl']!='attempt' or z['new']['sched']!='culprit':continue
  v=z['new']
  i=next((q for q in snap if z['tx']not in q['snap'].split(':')[2].split(',') and int(z['tx'])<int(q['snap'].split(':')[1])),None)
  if i and i['at_vm_ms']<z['commit_ms']:print(n,'seq',z['seq'],v['state'],'commit',round(z['commit_ms']-b,3),'first visible',round(i['at_vm_ms']-b,3))
 if n=='X16':print(n,'first two recovery uptimes at line, s',*[int(x[2])/1e3-r['anchor_s']-r['outages'][i]['up_host_s']for i,x in enumerate([y for y in r['ledger']['culprit']if y[0]=='S'][1:4:2])])
 if n=='X25':print('X25 next S vs commit vs E',*[int(x[2])-b for x in r['ledger']['culprit']if x[0]=='S' and int(x[1])-b==44000][:1],*[x['commit_ms']-b for x in cs if x['tbl']=='attempt'and x['new']['sched']=='culprit'and x['new']['state']=='success'and x['new']['due']==b+4000],*[int(x[2])-b for x in r['ledger']['culprit']if x[0]=='E'and int(x[1])-b==4000])
print('Historical names: pre-change and new H05 distinguished by source.')
