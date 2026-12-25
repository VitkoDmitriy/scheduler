"""Secondary format mapping. Do not modify the first outputs or the seal.
Fix dependent timestamps, state and later transactions displaced by controlled delays.
Raw variant intentionally retained alongside this mapping.
"""
from fmt import *
import datetime,shutil,subprocess as sp
from copy import deepcopy as cp
def who(x):
 y=x['new']or x['old'];return y.get('sched',y.get('id'))
def put(n,obj): (d/n).write_text(json.dumps(obj)+'\n')
def rebuild():
 global c
 c.sort(key=lambda x:(x['at_ms'],x['seq']))
 # Construct fresh ordered XIDs for synthetic timings. Each transaction sees all earlier completed ones.
 order={};times={}
 for i,x in enumerate(c):
  order.setdefault(x['tx'],2001+len(order))
  times[order[x['tx']]]=x['commit_ms']
 def snap(when):
  hi=max([n+1 for n,ts in times.items() if ts<when]or [2001])
  busy=sorted(n for n,ts in times.items() if n<hi and ts>=when)
  return f"{min(busy or [hi])}:{hi}:"+','.join(map(str,busy))
 for j,x in enumerate(c):
  x.update(tx=str(order[x['tx']]),seq=j+1,seen=snap(x['at_ms']))
 end=r['record_proof']['end'];end['snapshot']=snap(end['at_vm_ms'])
 end['snapshot_xmin']=end['snapshot'].split(':')[0]
 for j,o in enumerate(sorted(snaps,key=lambda x:x['at_vm_ms'])):
  o.update(snap=snap(o['at_vm_ms']-.05),written='0/'+format(10000+j,'X'),disk='0/'+format(10000+j,'X'))
def move_tx(tx,when):
 xs=[v for v in c if v['tx']==tx]
 for i,v in enumerate(xs):v.update(commit_ms=a+when,at_ms=a+when-.05*(len(xs)-i))
def moment(n,due,op='UPDATE'):
 return next(v for v in c if v['tbl']=='occ' and who(v)==n and v['new']['due']==a+due and v['op']==op)
def postponeC(n,lo):
 # A delayed result leaves the place free. The next acceptance moves to 39 instead of 36.
 m=moment(n,30000);move_tx(m['tx'],lo)
 xx=moment(n,36000,'INSERT')
 later=lo+13;move_tx(xx['tx'],later)
 def adjust(y):
  if not y:return
  if y.get('cursor')==a+36000:y['cursor']=a+39000
  elif y.get('cursor')==a+33000:y['cursor']=a+36000
  if y.get('due')==a+36000:
   y['due']=a+39000
   if 'accepted' in y:y['accepted']=a+int(later-1)
  if y.get('first')==a+33000:y.update(last=a+36000,count=2)
  elif y.get('first')==a+39000:y.update(first=a+42000,count=1)
 for x in c:
  if who(x)==n:adjust(x['new']);adjust(x['old'])
 for z in t.values():
  for y in z:
   if y.get('sched',y.get('id'))==n:adjust(y)
 for v in ('occurrences','attempts','gaps'):
  for y in H[n][v]:adjust(y)
 for l in L[n]:
  if int(l[1])==a+36000:
   l[1]=str(a+39000)
   if l[0]=='S':
    iso=datetime.datetime.fromtimestamp(a/1000+39,datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
    l[3:]=[n+'/'+iso,iso]
 for o in r['http_polls']:
  if o['sched']!=n:continue
  at=o['t_send_ms']-a
  if 35000<=at<later:
   o.update(saved_dues=[z for z in o['saved_dues'] if z!=a+30000],waiting=None,occ_dues_open=[a+30000],awaiting=[a+u for u in [33000,36000,39000] if at>=u])
  if at>=later:
   for k in ('occ_dues_open','saved_dues'):o[k]=[a+39000 if z==a+36000 else z for z in o[k]]
   if o['waiting'] and o['waiting']['due']==a+36000:o['waiting']['due']=a+39000
   o['awaiting']=[u for u in o['awaiting'] if u!=a+39000]
def shiftB():
 global c
 # Miss 54 (separated from the boundary at 72). Delay 48's result until 60.
 txs={moment('medium',54000,op)['tx'] for op in ['INSERT','UPDATE']}
 c=[x for x in c if x['tx'] not in txs]
 move_tx(moment('medium',48000)['tx'],60020)
 sel=moment('medium',60000,'INSERT')
 for x in c:
  if x['tx']==sel['tx']and x['tbl']=='sched' and who(x)=='medium':x['old']['cursor']=a+48000
 gap=dict(sched='medium',count=1,first=a+54000,last=a+54000,why='newer, the one before was unfinished')
 c.append(dict(sel,tbl='gap',old=None,new=gap,at_ms=sel['at_ms']-.03));t['gap'].append(gap);H['medium']['gaps'].append(gap)
 for k in ('attempt','occ'):t[k]=[y for y in t[k] if not(y['sched']=='medium'and y['due']==a+54000)]
 for k in ('attempts','occurrences'):H['medium'][k]=[y for y in H['medium'][k] if y['due']!=a+54000]
 L['medium']=[z for z in L['medium'] if int(z[1])!=a+54000]
 move_tx(moment('medium',72000)['tx'],74998)
 for o in r['http_polls']:
  if o['sched']!='medium':continue
  at=o['t_send_ms']-a
  o['saved_dues']=[u for u in o['saved_dues'] if u!=a+54000]
  for due,start,stop in ((48000,50000,60020),(72000,74000,74998)):
   if start<at<stop:
    o.update(saved_dues=[u for u in o['saved_dues'] if u!=a+due],waiting=None,occ_dues_open=[a+due],awaiting=[a+v for v in (54000,60000)if v<=at and v>due])
 snaps.extend(dict(at_vm_ms=a+v)for v in [74997,75009])
def setLong():
 global c
 # Keep the first attempt lineage. Suppress subsequent long2 work through the delayed end.
 n='long2'; move_tx(moment(n,0)['tx'],59032)
 c=[x for x in c if who(x)!=n or x['commit_ms']<a+46150 or x['commit_ms']==a+59032]
 for y in [x['new'] for x in c if who(x)==n and x['tbl']=='attempt']+t['attempt']+H[n]['attempts']:
  if y.get('sched',n)==n and y['due']==a and y['state']=='success': y.update(ended=a+58999,ran=58999-(int([z for z in L[n] if z[0]=='S' and int(z[1])==a][-1][2])-a))
 L[n]=[z for z in L[n] if int(z[1])==a]
 for v in ('attempts','occurrences'):H[n][v]=[x for x in H[n][v] if x['due']==a]
 H[n].update(gaps=[],waiting=None,awaiting=[])
 for v in ('attempt','occ','gap','sched'): t[v]=[x for x in t[v]if x.get('sched',x.get('id'))!=n]
 for x in [y for y in c if who(y)==n]:
  if x['old']:t[x['tbl']].remove(x['old'])
  if x['new']:t[x['tbl']].append(x['new'])
 for o in r['http_polls']:
  u=o['t_send_ms']-a
  if o['sched']==n and u>46000:
   o.update(saved_dues=[] if u<59032 else [a],occ_dues_open=[a] if u<59032 else [],waiting=None,awaiting=[a+j for j in range(3000,int(u),3000)]if u<59032 else [])
 # No concurrent later commands opposite a single long window. This is a deadline-only input.
def do(i):
 global a,c,d,t,H,L,r,snaps
 cid='S%02d'%i
 d=pathlib.Path('adapted',cid)
 shutil.copytree('first/'+cid,d)
 d.chmod(0o700)
 for z in d.iterdir(): z.chmod(0o600)
 r=json.load(open(d/'record.json'));a=r['anchor_s']*1000;H=r['history'];L=r['ledger'];R=r['record_proof']['end']
 c=list(map(json.loads,open(d/'change.jsonl')));t=json.load(open(d/'final_tables.json'));snaps=list(map(json.loads,open(d/'snapshots.jsonl')))
 if i in (1,2,3,18):
  p,_,_,c,t=read('PC')
  snaps=list(map(json.loads,open(p/'snapshots.jsonl')))
  postponeC('short5',40110);postponeC('short6',40120)
  if i!=18:
   postponeC('short4',39998 if i!=3 else 40001)
   snaps=[z for z in snaps if not 39995<z['at_vm_ms']-a<40009]
   snaps.append(dict(at_vm_ms=a+40009,sent_vm_ms=a+39995))
  if i==2:
   b=cp(next(x for x in c if x['tbl']=='sched' and who(x)=='long1' and a+35000<x['at_ms']<a+37000)) if any(x['tbl']=='sched' and who(x)=='long1' and a+35000<x['at_ms']<a+37000 for x in c) else cp([x for x in c if x['tbl']=='sched' and who(x)=='long1' and x['at_ms']<a+39999][-1])
   b.update(old=cp(b['new']),op='UPDATE',tx='other',at_ms=a+39999,commit_ms=a+40002);c.append(b)
  rebuild()
 elif i==9:
  p,_,_,c,t=read('PB');snaps=list(map(json.loads,open(p/'snapshots.jsonl')))
  shiftB();rebuild()
 elif i==13:
  y=c[-1];y.update(at_ms=a+5370,commit_ms=a+5371,tx='extra')
  rebuild()
 elif i==16:
  z=next(y for y in H['long']['attempts'] if y['state']=='success' and y['due']==a and y['ended']>a+15000)
  H['long']['attempts'][1].update(ended=z['ended'],ran=z['ran'])
 elif i==17:
  # Place the invalid injection metadata on a real recovery, leave original VM kill in the record.
  p,old,_,_,_=read('PF');r['container_events']=old['container_events'];r['outages']=old['outages']
  r['kill_errors']=['stale timer hit a recovery']; r['kills'][0]['running']={'culprit':0}
 elif i==23:
  for o in r['http_polls']:
   if o['sched']=='culprit2':
    z=next((j for j in r['http_polls']if j['sched']=='culprit1' and abs(j['t_send_ms']-o['t_send_ms'])<150),None)
    if z and o['t_send_ms']<a+76000:o.update(waiting=cp(z['waiting']))
  # Mirror scheduled holds and their clear in the second stream.
  cs=[x for x in c if x['tbl']=='sched' and who(x)=='culprit2']
  previous=cp(cs[1]['new']);c.remove(cs[2])
  for z in list(c):
   if z['tbl']=='sched' and who(z)=='culprit1' and 1000<z['at_ms']-a<75000:
    y=cp(z); y['old']=cp(previous);previous.update(held_until=y['new']['held_until'],held_why=y['new']['held_why']);y['new']=cp(previous);c.append(y)
  cs[3]['old']=previous
  rebuild()
 elif i==25:
  setLong();rebuild()
 if i in (1,2,3,9,13,16,17,18,23,25):
  for fn,vals in [('change.jsonl',c),('snapshots.jsonl',sorted(snaps,key=lambda z:z['at_vm_ms']))]:
   (d/fn).write_text(''.join(json.dumps(z)+'\n'for z in vals))
  R.update(change_count_file=len(c),change_count_db=len(c),snapshot_polls=len(snaps))
  R['change_sha256_db']=R['change_sha256_file']=hashlib.sha256((d/'change.jsonl').read_bytes()).hexdigest()
  put('record.json',r);put('final_tables.json',t)
  for n,z in L.items():(d/n).write_text(''.join(' '.join(y)+'\n' for y in z))
 review=json.load(open('frozen/review_benign.json'))
 review['culprit | active | recovery | A crash interrupted this attempt. This schedule may be involved. Cause unproved.']=True
 review['culprit | active | recovery | A crash interrupted this attempt. This schedule alone caused it, confirmed.']=False
 put('review.json',review)
 run=sp.run(['python3','-B','frozen/check.py',str(d),str(d/'review.json')],text=True,capture_output=True)
 (d/'out').write_text(run.stdout);(d/'err').write_text(run.stderr)
 print(cid,run.stdout.splitlines()[-1] if run.stdout else run.stderr[-150:],','.join(dict.fromkeys(l.split(' | ')[1] for l in run.stdout.splitlines() if l.startswith(('FAILED','UNCLEAR','REVIEW'))))[:160])
for i in range(1,27):do(i)
