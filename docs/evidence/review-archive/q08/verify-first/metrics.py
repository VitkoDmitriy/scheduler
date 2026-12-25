# Independent read of files, API facts and Docker deaths. No checker imports.
from pathlib import Path
import json,sys,statistics as stats,datetime,collections,itertools,math
def spread(xs):
 return [round(stats.median(xs),4),round(max(xs),4)] if xs else [None,None]
def getinput(root):
 return json.load(open(root/'record.json'))
def getmetrics(path):
 r=getinput(path)
 A=r['anchor_s']*1000;window=dict(A=60,B=75,C=62,D=60,E=40,F=60)[r['kind'][0]]
 death=[e['time_vm_ms']-A for e in r['container_events']if e['action']=='die']
 work={};issues=[]
 probes=r['clock_probes'];low=min(p['offset_mid_ms']-p['half_rtt_ms'] for p in probes);high=max(p['offset_mid_ms']+p['half_rtt_ms'] for p in probes)
 for s,h in r['history'].items():
  ledger=[l.split() for l in open(path/s) if l.endswith('\n')]
  if ledger!=r['ledger'][s]:issues.append((s,'ledger mismatch'))
  by=collections.defaultdict(list);completed=set();rex=[];orig=[];alls=[];extra=[];dist=[]
  for entry in ledger:
   kind,due,t=entry[:3];due=int(due)-A;t=int(t)-A
   if kind=='S':
    iso=datetime.datetime.fromtimestamp((A+due)/1e3,datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
    if entry[3:]!=[s+'/'+iso,iso]:issues.append((s,due,'identity'))
    if not by[due]:orig.append(t-due)
    else:
     ds=[v for v in death if by[due][-1]<v<=t]
     if not ds:issues.append((s,due,'no crash between'))
     else:rex.append(t-ds[0]);dist.append((due,ds[0],ds[-1],t))
     extra.append(due)
    by[due].append(t);alls.append(t-due)
   if kind=='E' and entry[3]=='0':
    if not by[due] or due in completed:issues.append((s,due,'wrong end'))
    completed.add(due)
  ok=[att['due']-A for att in h['attempts'] if att['state']=='success']
  if len(set(ok))!=len(ok) or not set(ok)<=completed:issues.append((s,'invalid API success'))
  shown={}
  for p in r['http_polls']:
   if p['status']==200 and p['sched']==s:
    for due in p['saved_dues']:
     due-=A
     if due not in ok:issues.append((s,due,'lost after restart'))
     shown[due]=min(shown.get(due,math.inf),p['t_recv_ms']-A)
  gaps=[d-A for z in h['gaps'] for d in range(int(z['first']),int(z['last'])+1,int(h['period']))]
  if len(set(gaps))!=len(gaps) or set(gaps)&set(by) or len(gaps)!=sum(z['count']for z in h['gaps']):issues.append((s,'skip'))
  observed=lambda w:sorted(d for d in ok if shown.get(d,math.inf)+high<=1000*w)
  cutoff=40 if s.startswith('short') else window
  upper_bound=sum(any(y[0]=='E' and int(y[1])-A==d and int(y[2])-A<cutoff*1000 for y in ledger)for d in ok)
  work[s]=dict(starts=len(alls),starts_window=sum(t<window*1000 for l in by.values() for t in l),additional=len(extra),additional_window=sum(t<window*1000 for l in by.values() for t in l[1:]),started=dict(by),first_delay_ms=spread(orig),all_delay_ms=spread(alls),recover_delay_ms=spread(rex),recovery_detail=dist,skip_ms=gaps,api_saved_ms=ok,api_by_cutoff_ms=observed(cutoff),early_observed_ms=observed(window),early_possible=upper_bound,first_seen_delay_ms=spread([shown[d]-d for d in ok if d in shown]),ended_without_final_api=sorted(completed-set(ok)))
 restarts=[round((up-dn)*1000,2)for dn,up,_ in r['outages']]
 corrected=[[round(1000*up+z-d,2)for z in (low,high)]for (dn,up,_),d in zip(r['outages'],death)]
 return dict(issues=issues,kind=r['kind'],speed_host_ms=restarts,death_to_response=corrected,clock_bounds=[low,high],window=window,observed_until=r['window_end_s'],work=work)
def main():
 tag=sys.argv[1]
 results={}
 for path in sorted(Path('measured').glob('*/*/record.json')):
  if not (path.parent.parent/'status').exists():continue
  results[path.parent.parent.name+'/'+path.parent.name]=getmetrics(path.parent)
 Path(tag+'.json').write_text(json.dumps(results,indent=1)+'\n')
 with open(tag+'.tsv','w')as out:
  print('arm','schedule','starts','extra','median_first','max_first','max_recovery','API skips','API successes','seen by cutoff','possible by E','median seen delay','issues',sep='\t',file=out)
  for name,row in results.items():
   work=row['work']
   for s,z in work.items():
    print(name,s,z['starts'],z['additional'],*z['first_delay_ms'],z['recover_delay_ms'][1],len(z['skip_ms']),len(z['api_saved_ms']),len(z['api_by_cutoff_ms']),z['early_possible'],z['first_seen_delay_ms'][0],row['issues'],sep='\t',file=out)
   print(name,len(row['speed_host_ms']),spread(row['speed_host_ms']),sum(x['additional'] for x in work.values()),sum(len(x['skip_ms'])for x in work.values()),sum(len(x['api_saved_ms'])for x in work.values()),sum(len(x['early_observed_ms'])for x in work.values()),[len(work[k]['api_by_cutoff_ms'])for k in sorted(work)if k.startswith('short')],row['issues'])
if __name__=='__main__':main()
