"""Independent reconciliation of the physical ledger and published API. Times in milliseconds."""
from pathlib import Path
from statistics import median
from collections import defaultdict
import json,math,csv,itertools,datetime as dt,sys
def lsn(s):
 h,l=s.split('/')
 return (int(h,16)<<32)+int(l,16)
def bounds(p,c):
 if not (p/'snapshots.jsonl').exists():return {}
 ss=[]
 for d in map(json.loads,open(p/'snapshots.jsonl')):
  lo,hi,ids=d['snap'].split(':')
  ss.append((int(hi),ids.split(','),lsn(d['written']),lsn(d['disk']),d['at_vm_ms']))
 cap={}
 for y in c:
  if y['tbl']!='attempt' or not y['new'] or y['new']['state']!='success':continue
  a=y['new'];t=y['tx'];u=math.inf;pos=None
  for hi,blocked,written,disk,ts in ss:
   if pos is None and int(t)<hi and t not in blocked:pos=written
   if pos is not None and disk>=pos:u=ts;break
  cap[a['sched'],a['due']]=(y['commit_ms'],u)
 return cap
def stats(xs):
 return [round(x,4) for x in (min(xs),median(xs),max(xs))] if xs else None
def analyse(p):
 r=json.load(open(p/'record.json'));rec=r['record_enabled'];a=r['anchor_s']*1000
 window={'A':60,'B':75,'C':62,'D':60,'E':40,'F':60}[r['kind'][0]]*1000
 tmax=a+window;meas={};notes=[];times={}
 low=min(v['t_vm_ms']-v['t_host_recv_ms'] for v in r['clock_probes'])
 high=max(v['t_vm_ms']-v['t_host_send_ms'] for v in r['clock_probes'])
 mids=[v['offset_mid_ms']for v in r['clock_probes']]
 dies=[d['time_vm_ms']for d in r['container_events'] if d['action']=='die']
 rr=[o['up_host_s']*1000-(d-a)for o,d in zip(r['outages'],dies)]
 if not all(abs(v['die_vm_s']*1000-(d-a))<.01 for d,v in zip(dies,r['outages'])):notes.append('die mismatch')
 times.update(restart_intervals=[[round(v+low,3),round(v+high,3)]for v in rr],restarts=[round(v+(low+high)/2,2) for v in rr],midpoint=stats(mids),calibration=[low,high],half_rtt_max=max(v['half_rtt_ms'] for v in r['clock_probes']))
 ticks=r['vm_clock_samples']
 steps=[(w-prev)-(l+r0-lp-rp)/2 for (prev,lp,rp),(w,l,r0)in zip(ticks,ticks[1:])]
 times.update(wall_minus_mono_increment=stats(steps),clock_samples=len(ticks),max_sampling_gap=max(l-lp for (_,lp,_),(_,l,_) in zip(ticks,ticks[1:])))
 tables=json.load(open(p/'final_tables.json'))
 changes=list(map(json.loads,open(p/'change.jsonl'))) if rec else []
 sv=bounds(p,changes); opening=defaultdict(list);commit_s=[];s_to_end=[];timer_excess=[];save_diff=[];start_by_s={}
 for y in changes:
  if y['tbl']=='attempt' and y['op']=='INSERT':
   x=y['new'];opening[x['sched'],x['due']].append((y['commit_ms'],x['id']))
 source=p/'evaluated.out' if p.parent.name in ['record','no-record'] else Path('rejudge')/(p.parent.name+'-'+p.name+'.out')
 figs=[json.loads(l) for l in source.read_text().splitlines() if l.startswith('{')]
 verdicts=[l[8:]for l in source.read_text().splitlines()if l.startswith('VERDICT')]
 facts={f['schedule']:f for f in figs if 'schedule'in f}
 for s,h in r['history'].items():
  lines=[z.split()for z in (p/s).read_text().splitlines(keepends=True)if z.endswith('\n')]
  if lines!=r['ledger'][s]:notes.append('ledger mismatch '+s)
  launched=defaultdict(list);finished={};starts=[];recover=[];last_by_d={};prev=None
  for z in lines:
   d,t=int(z[1]),int(z[2])
   if z[0]=='S':
    iso=dt.datetime.fromtimestamp(d/1000,dt.timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')
    if z[3:]!=[s+'/'+iso,iso]:notes.append([s,'wrong key',d])
    if launched[d]:
     after=[v for v in dies if launched[d][-1]<=v<t]
     if not after:notes.append([s,'no crash',d])
     else:recover.append([d-a,round(after[0]-a,4),t-a,round(t-after[0],4)])
    if rec:
     commits=opening[s,d]
     if len(commits)>len(launched[d]):
      when,id_=commits[len(launched[d])]
      commit_s.append(t-when)
     else:notes.append([s,'no committed start',t-a])
    launched[d].append(t);starts.append((d,t));prev=t
   elif z[0]=='E':
    finished[d]=t
    if prev is not None:last_by_d[d]=t-prev
  start_by_s[s]=starts
  ok={v['due'] for v in h['attempts'] if v['state']=='success'}
  for v in h['attempts']:
   d=v['due']
   if v['state']=='success' and d in finished:
    s_to_end.append(v['ended']-finished[d]);timer_excess.append(v['ran']-last_by_d.get(d,0))
    if rec and (s,d)in sv:save_diff.append(sv[s,d][1]-sv[s,d][0])
  if ok-set(finished):notes.append([s,'API result without end'])
  seen=defaultdict(lambda:math.inf)
  for v in r['http_polls']:
   if v['sched']==s and v['status']==200:
    for due in v['saved_dues']:seen[due]=min(seen[due],v['t_recv_ms']+high)
  if set(seen)-ok:notes.append([s,'API result lost'])
  gaps=[d-a for g in h['gaps']for d in range(int(g['first']),int(g['last'])+1,int(h['period']))]
  if len(gaps)!=len(set(gaps))or set(gaps)&{d-a for d in launched}:notes.append([s,'overlap'])
  dat_gaps=[d-a for g in tables['gap']if g['sched']==s for d in range(int(g['first']),int(g['last'])+1,int(h['period']))]
  arm_gaps=sorted(set(dat_gaps)-set(gaps))
  def cutoff(stop):
   if rec:
    return [sum(v[ix]<=stop for (k,_),v in sv.items()if k==s)for ix in [1,0]]
   return [sum(seen[d]<=stop for d in ok),sum(finished.get(d,math.inf)+1<=stop for d in ok)]
  first=[t[0]-d for d,t in launched.items()];all_=[t-d for d,t in starts];again=[v[-1]for v in recover]
  add=len(starts)-len(launched)
  x=facts[s];wd=cutoff(tmax)
  for k,exp in (('saved_in_window',wd),('additional_attempts',add),('skipped',len(dat_gaps)),('saved_total',len(ok))):
   if x[k]!=exp:notes.append([s,k,x[k],exp])
  for k,zs in (('due_to_first_start',first),('due_to_all_starts',all_),('crash_to_next_start',again)):
   if not zs:
    if x[k]:notes.append([s,k,'empty'])
   elif not x[k] or any(abs(x[k][k0]*1000-v)>.501 for k0,v in [('median',median(zs)),('max',max(zs))]):notes.append([s,k,x[k],stats(zs)])
  meas[s]=dict(launches=len(starts),extra=add,extra_window=sum(t<tmax for ds in launched.values()for t in ds[1:]),
    first_delay=stats(first),all_delay=stats(all_),recovery=stats(again),recoveries=recover,
    window_saves=wd,by_40=cutoff(a+40000),API_seen_in_window=sum(seen[d]<=tmax for d in ok),api_total=len(ok),db_skips=len(dat_gaps),api_skips=len(gaps),after_read_skips=arm_gaps,skips=sorted(gaps),success=sorted(d-a for d in ok))
 times.update(commit_to_line=stats(commit_s),commit_to_line_n=len(commit_s),end_to_parent=stats(s_to_end),timer_minus_ledger=stats(timer_excess),n_ended=len(s_to_end),durability_interval=stats(save_diff))
 if r['kind']=='C':
  times['critical']={}
  for target in (12000,27000):
   longs=[t-a-target for k in ('long1','long2') for d,t in start_by_s[k]if target-2000<t-a<target+2500]
   times['critical'][target]=dict(both=longs,later=max(longs)if longs else None)
 if r['kind']=='B':
  facts=[]
  for d0,k in zip(dies,r['kills']):
   hits=[(t+(1000 if s=='culprit1'else 1500),s)for s in ['culprit1','culprit2']for d,t in start_by_s[s]if max([b for b in dies if b<d0]+[a-1])<t<=d0]
   facts.append([round(d0-a,3),k['trigger'],sorted((t0-a,s)for t0,s in hits)])
   if not hits or min(hits)[1]!=k['trigger']:notes.append(['trigger',k])
  times['triggers']=facts
 return dict(paths=str(p),mode=r['mode'],verdict=verdicts,issues=notes,timing=times,per_schedule=meas)
if __name__=='__main__':
 for path in sys.argv[1:]:
  p=Path(path); m=analyse(p);print(json.dumps(m))
