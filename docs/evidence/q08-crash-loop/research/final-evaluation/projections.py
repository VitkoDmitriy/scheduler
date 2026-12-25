import json, pathlib as P,shutil
for key in ['J02','J05']:
 src=P.Path('blind')/key;dst=P.Path('projection')/key
 shutil.copytree(src,dst)
 r=json.loads((src/'record.json').read_text())
 b=r['anchor_s']*1000
 for i,p in enumerate(r['http_polls']):
  if key=='J02' and p['sched']=='fast':
   for a in p.get('saved_attempts',[]):
    if a[1]==b+56000:
     print(key,i,'http_polls.saved_attempts.ended',a[4],b+56287);a[4]=b+56287
  if key=='J05' and p['sched'].startswith('long') and p['occ_dues_open']:
   v=list(range(b+3000,int(p['t_recv_ms'])+1,3000))
   if v!=p['awaiting']:
    print(key,i,'http_polls.awaiting',p['awaiting'],v);p['awaiting']=v
 (dst/'record.json').write_text(json.dumps(r))
