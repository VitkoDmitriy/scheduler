from fmt import *
import shutil,copy,csv,datetime,difflib
from copy import deepcopy as clone
D=pathlib.Path('first');D.mkdir(exist_ok=True)
def who(x):return x['new'].get('sched',x['new'].get('id'))
def target(n,d):return next(x for x in c if x['tbl']=='occ' and x['op']=='UPDATE' and who(x)==n and x['new']['due']==a+d*1000)
def timing(x,lo,hi,unseen=False):
 tx=x['tx']
 for y in c:
  if y['tx']==tx:y['commit_ms']=a+lo
 for j in snaps:
  if j['at_vm_ms']>=a+hi:break
  l,m,u=j['snap'].split(':')
  if int(m)>int(tx):
   j['snap']=f"{min(int(l),int(tx))}:{m}:"+','.join(sorted(set([tx]+list(filter(None,u.split(',')))),key=int))
 if unseen:return
 snaps.append(dict(snap=f"{int(tx)+1}:{int(tx)+1}:",written="0/1",disk="0/1",at_vm_ms=a+hi))
def do(id):
 global p,r,a,c,t,snaps
 i=int(id[1:])
 k='PC' if i in (1,2,3,18,25) else 'PA' if i in (4,7,11,19,20) else 'PD' if i in (5,6,8,12,16,24,26) else 'PB' if i in (9,10) else 'B05' if i==23 else {13:'PE4',14:'PE3',15:'PE1'}.get(i,'PF')
 p,r,a,c,t=read(k); snaps=list(map(json.loads,open(p/'snapshots.jsonl')))
 dest=D/id;shutil.copytree(p,dest)
 R=r['record_proof']['end'];L=r['ledger'];H=r['history']
 if i in (1,2,3,18):
  for n in ['short5','short6']:timing(target(n,30),40110,40150)
  if i!=18:
   tx=target('short4',30);timing(tx,40001 if i==3 else 39998,40009)
   if i in (1,2):next(j for j in snaps if j['at_vm_ms']==a+40009)['sent_vm_ms']=a+39995
   if i==2:
    x=next(z for z in c if z['seq']==358);x['seen']=f"{x['tx']}:{x['tx']}:";x['at_ms']=a+39999;x['commit_ms']=a+40005
    for j in c:
     if j['tx']==x['tx']:j['commit_ms']=a+40005;j['at_ms']=a+39999
 elif i==4:
  # Real PA interleaving at seq 5 to 16, fast and medium commit independently. Tie-break explicit.
  pair=[x for x in c if x['seq'] in (5,6)]
  late=max(x['commit_ms'] for x in pair)
  for x in c:
   if x['tx']==pair[0]['tx']:x['commit_ms']=late+.05
 elif i==5:
  res=target('long',30);timing(res,res['commit_ms']-a,999999,True)
  R['async_after_trigger']=res['tx']
 elif i==6:
  R.pop('snapshot');R.pop('snapshot_xmin');R['same_snapshot']=False
 elif i==7:
  x=[x for x in L['culprit'] if x[1]==str(a) and x[0]=='S'][-1];x[4]=datetime.datetime.fromtimestamp(a/1000+3600,datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
 elif i==8:
  x=next(x for x in c if x['seq']==11)
  x['at_ms']=int(x['at_ms']);x['new']['begun']=x['at_ms']
  for y in c:
   if y['old'] and y['old'].get('id')==x['new']['id']:
    for z in (y['old'],y['new']):z['begun']=x['at_ms']
  for z in H['fast']['attempts']+t['attempt']:
   if z.get('attempt',z.get('id'))==x['new']['id']:z['begun']=x['at_ms']
  y=clone(x);y.update(op='UPDATE',old=clone(y['new']));c.insert(c.index(x)+1,y)
  for j,z in enumerate(c):z['seq']=j+1+(3 if j>15 else 0)
 elif i==9:
  # lose one medium result inside the window and have a deciding uncertainty on the fifth
  timing(target('medium',66),75020,75070)
  timing(target('medium',72),74998,75009)
 elif i==10:
  l,m=L['culprit1'][1],L['culprit2'][1];l[3],m[3]=m[3],l[3]
 elif i==11:
  x=next(x for x in r['http_polls'] if x['sched']=='fast' and x['status']==200 and a+4800<x['t_recv_ms']<a+6200)
  x.update(t_send_ms=a+6100,t_recv_ms=a+7120)
 elif i==12:
  for d,delta in [(12,-700),(18,700)]:
   for y in H['medium']['attempts']+t['attempt']+[z['new'] for z in c if z['tbl']=='attempt']:
    if y.get('sched','medium')=='medium' and y['due']==a+1000*d and y['ran']!=None:y['ran']+=delta
 elif i==13:
  x=clone(next(x for x in c if x['tbl']=='gap' and who(x)=='culprit'))
  x['seq']=c[-1]['seq']+1; x['tx']=str(int(R['snapshot_xmin'])-1);x['at_ms']=R['at_vm_ms']-5;x['commit_ms']=x['at_ms']+.1
  c.append(x);t['gap'].append(x['new']);H['culprit']['gaps'].append(x['new'])
 elif i==14:
  j=r['e_stats'];j.update(confirmed_at_s=j['req_start_s']+14.98,confirm_latency_s=14.98)
 elif i==15:
  j=r['e_stats'];v=(int(L['culprit'][1][2])-a-2)/1000
  j.update(confirmed_at_s=v,confirm_latency_s=v-j['req_start_s'])
  for z in r['clock_probes']:z.update(offset_mid_ms=0,half_rtt_ms=6,rtt_ms=12,t_host_send_ms=z['t_vm_ms']-6,t_host_recv_ms=z['t_vm_ms']+6)
 elif i==16:
  H['long']['attempts'][1].update(state='success',why='exit 0',code='exit 0',ended=a+5000,ran=3100)
 elif i==17:
  # Wrong life and wrong attempt tied to the original trigger
  k=r['kills'][0];k['t_s']=(int(L['culprit'][1][2])-a)/1000+.4;k['trigger_start_ms']=int(L['culprit'][0][2])
  r['outages'][0][0]=k['t_s'];r['outages'][0][1]=k['t_s']+.21
  ix=next(i for i,x in enumerate(r['container_events']) if x['action']=='die')
  for v,u in zip(r['container_events'][ix:ix+2],(0,160)):v['time_vm_ms']=a+k['t_s']*1000+u
 elif i in (19,20):
  # The two compensating changes omitted are deliberately absent, leave original export digest.
  R['change_count_db']+=2;R['change_sha256_db']=hashlib.sha256((p/'change.jsonl').read_bytes()+b'undo-pair').hexdigest()
  R['sha256_match']=False
  if i==20:L['fast'][0][3]=L['fast'][0][4]
 elif i in (21,22):
  for z in [x for x in r['http_polls'] if x['sched']=='culprit' and x.get('waiting') and x['waiting'].get('until')][1:3]:
   z['waiting']['because']='A crash interrupted this attempt. This schedule may be involved. Cause unproved.'
  if i==22:z['waiting']['because']='A crash interrupted this attempt. This schedule alone caused it, confirmed.'
 elif i==23:
  r.update(case_id='PB',fixture=None)
  rows=[]
  for x in c:
   rows.append(x)
   if x['tbl']=='attempt' and who(x)=='culprit1' and x['new']['due']==a and x['at_ms']<a+75000:
    y=clone(x)
    for b in (y['old'],y['new']):
     if b:b.update(sched='culprit2',n=b['n']+200,id=b['id'][::-1])
    rows.append(y)
    if y['op']=='INSERT':
     t['attempt'].append(clone(y['new']));t['attempt'][-1]['state']='interrupted'
     H['culprit2']['attempts'].append({**{j:v for j,v in t['attempt'][-1].items() if j not in ('n','sched','id')},'attempt':y['new']['id']})
  c=rows
  for j,x in enumerate(c):x['seq']=j+1
  L['culprit2'][:0]=[y[:3]+[y[3].replace('culprit1','culprit2'),y[4]] for y in L['culprit1'][:4]]
  for x in r['kills']:x['running']['culprit2']=0
  H['culprit2']['attempts'].sort(key=lambda x:x['begun'])
 elif i==24:
  delta=r['kills'][-1]['t_s']*1000+25000
  timing(target('long',0),delta-2,delta+1)
  z=r['clock_probes'][1];z['offset_mid_ms']+=35;z['t_vm_ms']+=35
 elif i==25:
  timing(target('long2',0),59032,59065)
  x=next(z for z in L['long2'] if z[0]=='E');x[2]=str(a+58998)
 elif i==26:
  for z in c:
   if z['tx'] in ('814','815'):z.update(tx='814',commit_ms=a+56)
 def write(n,z): (dest/n).write_text(json.dumps(z)+'\n')
 def lines(n,z): (dest/n).write_text(''.join(json.dumps(y)+'\n' for y in z))
 lines('change.jsonl',c);lines('snapshots.jsonl',sorted(snaps,key=lambda x:x['at_vm_ms']))
 dig=hashlib.sha256((dest/'change.jsonl').read_bytes()).hexdigest()
 R.update(change_sha256_file=dig,change_count_file=len(c),snapshot_polls=len(snaps))
 if i not in (19,20):R.update(change_sha256_db=dig,change_count_db=len(c))
 write('record.json',r);write('final_tables.json',t)
 for n,z in L.items():(dest/n).write_text(''.join(' '.join(y)+'\n' for y in z))
 # Semantic diff, including exact mapping of every changed field
 def diff(x,y,ptr):
  if type(x)==type(y) and x==y:return
  if isinstance(x,dict) and isinstance(y,dict):
   for ky in sorted(set(x)|set(y)):yield from diff(x.get(ky),y.get(ky),ptr+'/'+ky)
  elif isinstance(x,list) and isinstance(y,list) and len(x)==len(y):
   for j,(b,e) in enumerate(zip(x,y)):yield from diff(b,e,ptr+'/'+str(j))
  else:yield [ptr,x,y]
 before=[json.load(open(p/'record.json')),list(map(json.loads,open(p/'change.jsonl'))),list(map(json.loads,open(p/'snapshots.jsonl'))),json.load(open(p/'final_tables.json'))]
 write('mapping.json',{'base':str(p),'record_changes':list(diff(before,[r,c,snaps,t],''))})
for row in csv.DictReader(open('sealed/design.tsv'),delimiter='\t'):do(row['id'])
