"""Materialise design.tsv before opening the submitted sources. All inputs are synthetic variants of the identified seed."""
import records as m
from records import Path,copy,json,utc,wr,wl
import csv,uuid,hashlib,shutil,math,sys,random,bisect
clone=copy.deepcopy
def who(z):return z['new'].get('sched',z['new'].get('id'))
def at(n,d,state='success'):
 return next(x for x in c if x['tbl']=='attempt' and who(x)==n and x['new']['due']==b+d*1000 and x['new']['state']==state)
def retime(x,t):
 for z in c:
  if z['tx']==x['tx']: z.update(at_ms=b+t-.2,commit_ms=b+t)
def setstamp(n,x,t):
 old=x['id']
 for z in c:
  if z['tbl']=='attempt':
   for row in [z['new'],z['old']]:
    if row and row['id']==old:row['begun']=b+t
 for row in f['attempt']+h[n]['attempts']:
  if row.get('id',row.get('attempt'))==old:row['begun']=b+t
def shiftbegin(n,idx,t):
 row=[x for x in c if x['tbl']=='attempt' and x['op']=='INSERT' and who(x)==n][idx]
 diff=t-row['new']['begun']+b;tx=row['tx']
 retime(row,t+1)
 setstamp(n,row['new'],t)
 rec=[q for q in L[n] if q[0]=='S'][idx]; rec[2]=str(b+t+4)
 for z in c:
  if z['tx']==tx and z['tbl']=='occ':
   due=z['new']['due']
   for y in c:
    if y['tbl']=='occ' and who(y)==n and y['new']['due']==due:
     for a in (y['new'],y['old']):
      if a:a['accepted']=b+t
   for a in f['occ']+h[n]['occurrences']:
    if a.get('sched',n)==n and a['due']==due:a['accepted']=b+t
def snap(k):return f'{k}:{k}:'
def normalize():
 # Reconstruct fresh, transaction-consistent snapshot and WAL coordinates for a synthetic chronology.
 global c
 c.sort(key=lambda x:(x['commit_ms'],int(x['tx']),x['seq']))
 tx={};ts=[]
 for i,z in enumerate(c):
  if z['tx'] not in tx:
   tx[z['tx']]=900+len(tx);ts.append(z['commit_ms'])
  x=tx[z['tx']];z.update(tx=str(x),seq=i+1,seen=snap(x))
 for k,t in enumerate(j):
  i=bisect.bisect_right(ts,t['at_vm_ms'])
  t.update(snap=snap(900+i),written=f'0/{0x2400000+4096*i:X}',disk=f'0/{0x2400000+4096*i:X}')
 R.update(snapshot=snap(900+len(tx)),snapshot_xmin=str(900+len(tx)))
def syntheticC(i):
 global c
 # Work from the recorded admission row, restart chronology and two real slots. Reconstruct the dependent rows for the sealed quota.
 c[:]=[z for z in c if z['tbl']=='sched' and z['op']=='INSERT']
 prev={z['new']['id']:clone(z['new']) for z in c}
 rows={k:[] for k in f};ids=0;counter=2000; timeline={}
 def tx(t):
  nonlocal counter
  counter+=1;tid=counter
  def add(tbl,new,old=None):
   c.append(dict(seq=len(c)+1,tx=str(tid),seen='',tbl=tbl,op='UPDATE' if old else 'INSERT',old=clone(old),new=clone(new),at_ms=b+t-0.2,commit_ms=b+t))
  return add
 for name in h:
  L[name]=[];h[name].update(gaps=[],occurrences=[],attempts=[],waiting=None,awaiting=[])
  timeline[name]=[]
 def launch(n,d,t,inter=None,save=None):
  nonlocal ids
  h1=h[n];p=prev[n];due=b+d
  if p['cursor']<due:
   start=tx(t-4)
   if due-p['cursor']>3000:
    gap=dict(first=p['cursor']+3000,last=due-3000,count=(due-p['cursor'])//3000-1,sched=n,why='newer, the one before waited to start')
    start('gap',gap);h1['gaps'].append(gap);rows['gap'].append(gap)
   q=clone(p);q['cursor']=due;start('sched',q,p);prev[n]=q
   occ=dict(sched=n,due=due,state='open',reason=None,accepted=b+t-5)
   start('occ',occ);rows['occ'].append(occ);h1['occurrences'].append({k:v for k,v in occ.items() if k!='sched'})
  else:occ=next(x for x in rows['occ'] if x['sched']==n and x['due']==due)
  ids+=1;a=dict(n=ids,id=str(uuid.uuid5(uuid.NAMESPACE_DNS,f'{i}/{n}/{t}')),due=due,lim=3600000,ran=None,why=None,code=None,begun=b+t-3,ended=None,sched=n,state='running')
  tx(t-2)('attempt',a);L[n].append(['S',str(due),str(b+t),n+'/'+utc(due),utc(due)])
  if inter:
   y=dict(a,state='interrupted');tx(inter)('attempt',y,a)
  else:
   dur=9000 if n.startswith('long') else 500;end=b+t+dur
   L[n].append(['E',str(due),str(end),'0'])
   y=dict(a,state='success',ran=dur+1,ended=end+1,code='exit 0',why='exit 0')
   done=tx(save if save else t+dur+5);done('attempt',y,a);done('occ',dict(occ,state='success'),occ)
   occ['state']='success';h1['occurrences'][-1]['state']='success'
  rows['attempt'].append(y);h1['attempts'].append(dict(attempt=y['id'],**{k:v for k,v in y.items()if k not in ('id','n','sched')}))
  timeline[n].append((d,t,inter,save))
 outs=r['outages'];starts=[50]+[math.ceil(o['up_host_s']*1000)+50 for o in outs[:7]]
 counts=[7,7,7,7,6,6] if i==5 else ([8,7,7,7,5,8] if i==6 else [7,7,6,6,7,7])
 for w,t in enumerate(starts):
  sn=[idx for idx,q in enumerate(counts)if (q==8 if w==0 else w<=q)]
  for rank,k in enumerate(sn):
   n='short'+str(k+1);tt=t+(rank//2)*530
   special=(39990 if k==4 else 40010)if i==7 and w==7 and k>=4 else None
   launch(n,(tt-10)//3000*3000,tt,save=special)
  offset=((len(sn)+1)//2)*530
  for ln in ['long1','long2']:
   launch(ln,0,t+offset,starts[w+1]-25 if w<7 else None,58999 if i==5 and w==7 else None)
 for k in range(6):launch('short'+str(k+1),45000 if k<4 else 48000,47150+530*(k//2))
 # Hold the two places after the long results so there is no extra completed short in this finite trace.
 for n in h:rows['sched'].append(prev[n]);h[n]['awaiting']=list(range(prev[n]['cursor']+3000,b+62001,3000))
 f.update(rows)
 for z in r['kills']:z['running']={'long1':0,'long2':0}
 for p in r['http_polls']:
  n=p['sched'];t=p['t_send_ms']-b
  status=[x for x in h[n]['attempts']if x['ended'] and next(z['commit_ms'] for z in c if z['tbl']=='attempt' and z['new']['id']==x['attempt'] and z['op']=='UPDATE')<b+t]
  p.update(waiting=None,saved_dues=[x['due'] for x in status],saved_attempts=[[x[a]for a in ('attempt','due','state','why','ended')]for x in status],occ_dues_open=[x['due'] for x in h[n]['occurrences'] if x['accepted']<=b+t and x['due'] not in [a['due']for a in status]])
 if i==5:j.append(dict(j[-1],at_vm_ms=b+59000));j.sort(key=lambda q:q['at_vm_ms'])
 normalize()
def j9():
 # Shift two adjacent C2 launch/death pairs within the gaps in healthy work.
 n='culprit2';outs=r['outages']
 extra=outs[4]['up_host_s']-outs[4]['die_vm_s']
 start=round((17.90+extra+26.5)*1000)
 for idx,ki,t,death in [(2,3,15950,17.70),(3,5,start,start/1000+1.74)]:
  o=outs[ki];old=o['die_vm_s'];newup=death+.2;origup=o['up_host_s']
  shiftbegin(n,idx,t)
  a=[x for x in c if x['tbl']=='attempt' and who(x)==n and x['new']['state']=='interrupted'][idx]
  retime(a,newup*1000-14)
  events=r['container_events'];events[2*ki+1]['time_vm_ms']=b+death*1000;events[2*ki+2]['time_vm_ms']=b+(death+.1)*1000
  o.update(die_vm_s=death,up_host_s=newup,kill_req_host_s=t/1000+1.51,kill_ret_host_s=death+.005)
  r['kills'][ki]['t_s']=death+.005
  for p in r['clock_probes']:
   if abs(p['t_vm_ms']-b-origup*1000)<150:
    for a in ['t_vm_ms','t_host_recv_ms','t_host_send_ms']:p[a]+=(newup-origup)*1000
  r['http_polls'][:]=[p for p in r['http_polls'] if not death-.01<(p['t_send_ms']-b)/1000<newup]
 for p in r['http_polls']:
  if p['sched']!=n:continue
  t=p['t_send_ms']-b
  if 7700<t<start+2000:
   end=15950 if t<15950 else start if 17900<t<start else 76000 if t>=start+1940 else None
   p['waiting']=dict(due=b,until=b+end,next='recovery',because='fixed timetable for B') if end else None
 normalize()
def settle(i):
 # Extend the final lifetime and its observation. Last pre-repair culprit is due at 44 s.
 global c,j
 os=r['outages'];a=os[:4];n='culprit'
 trouble=a[3]['die_vm_s']-a[0]['die_vm_s']-sum(x['up_host_s']-x['die_vm_s'] for x in a[:3])
 start=round(1000*(a[3]['up_host_s']+trouble-2));proof=start+5015;ct=proof-(25 if i==12 else 2)
 prevkill=os[-1]['die_vm_s']
 c[:]=[x for x in c if (x['commit_ms']<b+prevkill*1000 and (who(x)!=n or x['commit_ms']<b+75560))]
 for x in c:
  if who(x)==n and x['commit_ms']>=b+74000:
   if x['commit_ms']<b+75000:retime(x,start-3)
   else:retime(x,ct)
   for z in [x['old'],x['new']]:
    if z and x['tbl']=='attempt':
     z['begun']=b+start-5
     if z['ended']:z['ended']=b+start+1502;z['ran']=1501
  if who(x)==n and x['tbl']=='sched':
   for z in [x['old'],x['new']]:
    if z and z.get('held_until')==b+74000:z['held_until']=b+start-5
 for u in h:
  L[u][:]=[x for x in L[u] if int(x[2])<b+prevkill*1000 and (u!=n or int(x[1])==b+44000 or int(x[2])<b+74000)]
 if n=='culprit':
  L[n][-2][2]=str(b+start);L[n][-1][2]=str(b+start+1500)
 # After the measured healthy window, retain open attempts and their final interruptions.
 last=proof+850
 for x in list(f['attempt']):
  if x['begun']>=b+prevkill*1000 or (x['sched']==n and x['due']>b+44000):
   f['attempt'].remove(x);continue
  if x['sched']==n and x['begun']>=b+74000:x.update(begun=b+start-5,ended=b+start+1502,ran=1501)
  if x['state']=='interrupted' and x['begun']>=b+75000:
   q=clone(x);q['state']='running'
   c.append(dict(tbl='attempt',old=q,new=x,tx='6000',seen='',seq=len(c)+1,op='UPDATE',at_ms=b+last+140,commit_ms=b+last+142))
 f['gap'][:]=[x for x in f['gap'] if x['sched']!=n or x['last']<b+44000]
 f['occ'][:]=[x for x in f['occ'] if (x['sched']!=n or x['due']<=b+44000) and x['accepted']<b+prevkill*1000]
 for u in h:
  h[u]['attempts']=[dict(attempt=x['id'],**{k:v for k,v in x.items() if k not in ('n','id','sched')})for x in f['attempt']if x['sched']==u]
  h[u]['occurrences']=[{k:v for k,v in x.items() if k!='sched'}for x in f['occ']if x['sched']==u]
  h[u]['gaps']=[x for x in f['gap']if x['sched']==u]
  row=next(x for x in f['sched']if x['id']==u);row.update(cursor=h[u]['occurrences'][-1]['due'])
  h[u]['awaiting']=list(range(row['cursor']+row['period'],b+last,row['period']))
  r['history_read'][u]=[b+last+250,b+last+255]
 r['window_end_s']=(proof+500)/1000
 r['extra_kill_ts_s'][-1]=(last+4)/1000
 os[-1].update(kill_req_host_s=(last-200)/1000,die_vm_s=last/1000,kill_ret_host_s=(last+4)/1000,up_host_s=(last+220)/1000)
 for e,t in zip(r['container_events'][-2:],[last,last+115]):e['time_vm_ms']=b+t
 for p in r['clock_probes']:
  if p['t_vm_ms']>b+prevkill*1000:
   for key in ['t_host_send_ms','t_host_recv_ms','t_vm_ms']:p[key]+=last-prevkill*1000
 for p in r['http_polls']:
  if p['sched']==n and p['waiting'] and p['waiting']['until']==b+74000:p['waiting']['until']=b+start-5
 sample=clone([p for p in r['http_polls'] if p['sched']==n and p['waiting']][-1])
 r['http_polls'][:]=[p for p in r['http_polls'] if p['t_send_ms']<b+74000]
 for t in range(74500,proof+200,1000):
  p=clone(sample);p.update(t_send_ms=b+t,t_recv_ms=b+t+2,awaiting=list(range(b+48000,b+t,4000)))
  if t>=start:p['waiting']=None
  r['http_polls'].append(p)
 s=r['vm_clock_samples'];s[:]=[y for y in s if y[0]<b+78000]
 while s[-1][0]<b+last+500:s.append([k+250 for k in s[-1]])
 j[:]=[z for z in j if z['at_vm_ms']<b+78000]
 for t in [*range(78000,ct,50),proof,last+360]:j.append(dict(j[-1],at_vm_ms=b+t))
 R.update(at_vm_ms=b+last+400);normalize()
 print('J',i,'start, proof,commit',start,proof,ct)
def edit(i):
 if i==1:
  a=clone(at('medium',54)['new']);t=int(r['history_read']['medium'][1]+5)
  a.update(id=str(uuid.uuid5(uuid.NAMESPACE_DNS,'late')),n=999,state='running',begun=t,code=None,why=None,ended=None,ran=None)
  c.append(dict(seq=len(c)+1,tx=R['snapshot'].split(':')[1],tbl='attempt',op='INSERT',new=a,old=None,at_ms=t+.1,commit_ms=t+1,seen=R['snapshot']))
  f['attempt'].append(a);normalize()
 if i==2:
  # fast and medium due 54. Commit the former last. Two other schedules have equal commit stamps.
  retime(at('fast',54),56066);retime(at('medium',54),56055)
  shiftbegin('fast',next(x for x,k in enumerate(h['fast']['attempts']) if k['due']==b+56000),56080)
  for k in h['fast']['attempts']+f['attempt']+[z['new'] for z in c if z['tbl']=='attempt']:
   if k.get('sched','fast')=='fast' and k['due']==b+56000 and k['ended']:k['ran']=k['ended']-b-56084
  for l in L['fast']:
   if l[:2]==['E',str(b+56000)]:l[2]=str(b+56286)
  for k in h['fast']['attempts']+f['attempt']+[z['new'] for z in c if z['tbl']=='attempt']:
   if k.get('sched','fast')=='fast' and k['due']==b+56000 and k['ended']:k.update(ended=b+56287,ran=203)
  retime(at('fast',56),56295)
  for n in ['medium','fast']:retime(at(n,0,'running'),46)
  r['http_polls'][:]=[p for p in r['http_polls'] if p['sched']!='fast' or not 54200<p['t_send_ms']-b<56310]
  normalize()
 if i==3:
  due=b+39000;t=round(b+r['outages'][-1]['up_host_s']*1000+40)
  L['culprit'].append(['S',str(due),str(t),'culprit/'+utc(due),utc(due)])
 if i==4:
  # Lost response plus saved 200, followed by a read-only repeat invisible to a row-change trigger.
  rr=r['e_stats'];r['read_only_repeat']={'action':'delete','sent_s':rr['confirmed_at_s']+.08,'received_s':rr['confirmed_at_s']+.09,'status':200,'writes':0}
 if i in (5,6,7):syntheticC(i)
 if i==8:
  order=['short5','short6','short1','short2','short3','short4','long1','long2']
  for table in (h,r['history_read'],L):
   old=table.copy();table.clear();table.update({k:old[k]for k in order})
  r['http_polls'].sort(key=lambda p: (round((p['t_send_ms']-b)/1000),order.index(p['sched'])))
 if i==9:j9()
 if i==10:
  p,q=[next(x for x in r['http_polls']if x['sched']==n and x['waiting'] and x['t_send_ms']>b+9000)for n in ('culprit1','culprit2')]
  p.update(t_send_ms=b+9100,t_recv_ms=b+9150);q.update(t_send_ms=b+9110,t_recv_ms=b+9130)
  r['http_polls'].sort(key=lambda x:x['t_recv_ms'])
 if i in (11,12):settle(i)
 if i==13:
  k=next(l for l in L['culprit'] if l[1]==str(b+4000))
  next(l for l in L['fast'] if l[1]==str(b+4000))[2]=k[2]
 if i==14:
  p=clone(next(x for x in r['http_polls']if x['sched']=='medium' and x['saved_attempts']))
  p['saved_attempts'][0][2:4]=['failure','SIGTERM'];p['t_send_ms']-=12;p['t_recv_ms']-=12
  r['http_polls'].append(p);r['http_polls'].sort(key=lambda x:x['t_recv_ms'])
 if i==15:
  # Make one otherwise counted fast date a skip. The 38 second result is necessary.
  n='fast';d=b+28000
  c[:]=[z for z in c if not (who(z)==n and 28000<z['commit_ms']-b<29000)]
  for z in c:
   if who(z)==n and z['tbl']=='sched' and z['old'] and z['old']['cursor']==d:z['old']['cursor']=d-2000
  z=at(n,30,'running');g=dict(why='newer',sched=n,first=d,last=d,count=1)
  c.append(dict(z,seq=len(c)+1,tbl='gap',op='INSERT',new=g,old=None));f['gap'].append(g);h[n]['gaps'].append(g)
  for rr in [f['attempt'],f['occ'],h[n]['attempts'],h[n]['occurrences']]:rr[:]=[q for q in rr if q.get('sched',n)!=n or q['due']!=d]
  L[n][:]=[k for k in L[n] if int(k[1])!=d]
  for p in r['http_polls']:
   if p['sched']==n:
    p['saved_dues']=[v for v in p['saved_dues'] if v!=d];p['saved_attempts']=[v for v in p['saved_attempts'] if v[1]!=d]
    p['occ_dues_open']=[v for v in p['occ_dues_open'] if v!=d]
  j.append(dict(j[-1],at_vm_ms=b+39900));j.sort(key=lambda x:x['at_vm_ms']);normalize()
  q=next(z for z in j if z['at_vm_ms']>=at(n,38)['commit_ms']);val=int(q['written'][2:],16)
  for z in j:
   t=z['at_vm_ms']-b
   if t<q['at_vm_ms']-b or t>=41000:continue
   z['disk']=f'0/{val-512 if t<39900 else val:X}'
   if z!=q:z['written']=f"0/{int(z['written'][2:],16)+256:X}"
 if i==16:
  # Add a due accepted during the earlier gap with no execution. It is then displaced.
  n='culprit';occ=dict(sched=n,due=b+3000,accepted=b+82036,state='open',reason=None)
  z=dict(c[-1],seq=len(c)+1,tx='5001',tbl='occ',op='INSERT',new=occ,old=None,at_ms=b+82036.1,commit_ms=b+82036.5)
  c.append(z);c.append(dict(z,seq=z['seq']+1,tx='5002',op='DELETE',old=occ,new=None,at_ms=b+82038,commit_ms=b+82039))
  for g in f['gap']+h[n]['gaps']+[z['new'] for z in c if z['tbl']=='gap']:
   if g['sched']==n and g['first']==b+3000:g.update(first=b+6000,count=25)
  normalize()
 if i==17:h['long']['attempts'][0]['begun']=h['medium']['attempts'][0]['begun']
 if i==18:
  p=next(p for p in r['http_polls'] if p['sched']=='fast' and b+43000<p["t_send_ms"]<b+43500)
  p.update(t_send_ms=b+42210,t_recv_ms=b+44090)
  # keep the original middle answer
 if i==19:
  p=next(p for p in r['http_polls'] if p['waiting'] and p['waiting']['until']==b+43000 and p['t_send_ms']>b+24000)
  p['waiting']['until']=b+18000
 if i==20:
  for z in c[35:]:z['seq']+=6
 if i==21:
  stamp=at('fast',58)['commit_ms'];j[:]=[z for z in j if z['at_vm_ms']<stamp]
  assert any(p['sched']=='fast' and b+58000 in p['saved_dues'] for p in r['http_polls'])
 if i==22:
  t=r['e_stats']['confirmed_at_s']*1000
  L['culprit'][1][2]=str(round(b+t+9));r['kills'][1]['t_s']=r['outages'][1]['kill_ret_host_s']
 if i==23:
  o=r['outages'][1]
  o['kill_ret_host_s']=o['die_vm_s']+.075
  r['kills'][1]['t_s']=o['kill_ret_host_s']
  r['kill_notifications']=[dict(original_die=o['die_vm_s'],received=o['die_vm_s']+.01,delayed_return=o['kill_ret_host_s'])]
 if i==24:
  q=next(k for k in L['fast']if int(k[1])==b+12000)
  change=int(q[2])-b-11999;q[2]=str(b+11999)
  for k in r['vm_clock_samples']:
   if b+12000<k[0]<b+12500:k[0]-=change
  r['step_observation']={'clock_correction_ms':-change,'possible_monotonic_offsets_ms':[11998,12000+change]}
if __name__=='__main__':
 root=Path("blind");root.mkdir(exist_ok=True)
 for row in csv.DictReader(open('design.tsv'),delimiter='\t'):
  ident=row["ID"];i=int(ident[1:]);
  if (root/ident).exists():continue
  m.load(row['seed']);r,b,f,c,j=m.r,m.b,m.f,m.c,m.j
  h=r['history'];L=r['ledger'];R=r['record_proof']['end'];edit(i)
  dst=root/ident;dst.mkdir();wl(dst/'change.jsonl',c);wl(dst/'snapshots.jsonl',j);wr(dst/'final_tables.json',f)
  for n,ls in L.items():(dst/n).write_text(''.join(' '.join(z)+'\n'for z in ls))
  sha=hashlib.sha256((dst/'change.jsonl').read_bytes()).hexdigest()
  R.update(change_count_file=len(c),change_count_db=len(c),change_sha256_file=sha,change_sha256_db=sha,snapshot_polls=len(j))
  wr(dst/'record.json',r)
  print(ident,row['verdict'],len(c),len(j))
