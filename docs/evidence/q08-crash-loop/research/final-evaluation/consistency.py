from pathlib import Path
from collections import Counter
import json
for n in ('X16','X19','X25','X26'):
 p=Path('raw/ux')/n;r=json.load(open(p/'record.json'));b=r['anchor_s']*1000;rel=lambda x:round((x-b)/1000,6)
 print(n,'window end',r['window_end_s'])
 ev=[(x['action'],rel(x['time_vm_ms']))for x in r['container_events']];print('events',ev)
 print('outages',[(round(x['die_vm_s'],5),round(x['up_host_s'],5))for x in r['outages']])
 print('kills',[(round(x['t_s'],5),x['running'].get('culprit'))for x in r['kills']])
 print('clock',min(rel(s[0])for s in r['vm_clock_samples']),max(rel(s[0])for s in r['vm_clock_samples']))
 ch=list(map(json.loads,open(p/'change.jsonl')));sn=list(map(json.loads,open(p/'snapshots.jsonl')))
 first=0;pre=[]
 for t in ch:
  if t['tbl']=='attempt'and t['new']['sched']=='culprit':
   row=t['new'];print('due, state, begun, commit',rel(row['due']),row['state'],rel(row['begun']),rel(t['commit_ms']))
  def sees(s):
   _,hi,xids=s['snap'].split(':')
   return int(hi)>int(t['tx']) and t['tx']not in xids.split(',')
  if any(y['at_vm_ms']<t['commit_ms'] and sees(y)for y in sn):
   pre.append(t['seq'])
 print('rows visible before commit',len(pre),pre[:5])
 print('last commit + last sample',max(rel(t['commit_ms'])for t in ch),max(rel(t['at_vm_ms'])for t in sn))
 lines=[(x[0],rel(int(x[1])),rel(int(x[2]))) for x in r['ledger']['culprit']]
 print('ledger',lines)
 for s,ls in r['ledger'].items():
  for line in ls:
   x=rel(int(line[2]));last=next((y for y in sorted(ev,key=lambda a:-a[1])if y[1]<=x),None)
   if last and last[0]=='die':print('ledger in dead period',s,x,last)
 for i,k in enumerate(r['kills']):
  prev,t=r['outages'][i-1]['die_vm_s'] if i else 0,r['outages'][i]['die_vm_s']
  source=[z[2]for z in lines if z[0]=='S' and prev<=z[2]<=t]
  if source: print('trigger start to death',i+1,round(t-max(source),6))
 print('poll counts',Counter(q['sched']for q in r['http_polls']))
 print()
