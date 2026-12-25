from pathlib import Path
import json,statistics as st
q=json.load(open('completepairs.json'))
def range_ms(bounds):
 return '–'.join(str(round(st.median([t[i] for t in bounds]),1))for i in (0,1))
print('# Six paired measurements\n')
print('Each arm used a fresh service and database without other live measurements. on means record. Order alternates. Times in ms. Restart is the median of the lower and upper endpoints from Docker death to the first HTTP success, including measured clock uncertainty. H uses the rounded outage interval in the harness. Delay is median first physical S minus due among first launches in the stated window. Extra counts repeated S for the same schedule and due. API counts distinct matches seen by the fixed cutoff and retained after restart. For the per-schedule C 40 s rule see below. The final columns include settlement and the verification restart.\n')
print('| Arm | Kills | Restart | H | Delay | Extra | Seen | Final extra | Final skips | Final saved |\n|---|---:|---|---:|---:|---:|---:|---:|---:|---:|')
for a in ['PA','PB','PC','PD','PE1','PF']:
 for m in ['record','no-record']:
  r=q[a+'-'+m+'/'+a]; z=r['work']
  delays=[t[0]-int(d) for w in z.values() for d,t in w['started'].items() if t[0]<1000*r['window']]
  def total(n):return sum(len(x[n]) if isinstance(x[n],list)else x[n] for x in z.values())
  print('|',' | '.join(map(str,[a+' '+('on'if m=='record'else'off'),len(r['death_to_response']),range_ms(r['death_to_response']),round(st.median(r['speed_host_ms']),1),st.median(delays),total('additional_window'),total('early_observed_ms'),total('additional'),total('skip_ms'),total('api_saved_ms')])),'|')
print('\nBoth C arms, short1 through short6 by second 40, had 7,7,7,7,7,7 with no further matching command exit by that cutoff. Each long had a saved result before 59. This is corroboration through public evidence, not an independent WAL measurement without the record. Every API success used has a matching E and retained key. No observed saved result disappeared. Early cutoffs use receipt plus the upper clock bound. The extra count after the verification restart in E and F is timing-dependent. One pair per workload cannot establish measurement neutrality or the probability of a change.\n')
print('## Differences by schedule\n')
print('Each line shows the schedule and differing field, then values only with and only without the record. List elements are due offsets in ms. Scalar fields show both counts.\n')
for a in ('PA','PB','PC','PD','PE1','PF'):
 on,off=[q[a+'-'+m+'/'+a]['work']for m in ('record','no-record')]
 for s in on:
  for n in ['skip_ms','api_saved_ms','early_observed_ms','additional_window','additional','starts_window']:
   if on[s][n]!=off[s][n]:
    z,w=on[s][n],off[s][n]
    print('-',a,s,n,(sorted(set(z)-set(w)),sorted(set(w)-set(z))) if type(z)==list else [z,w])
print('\n## Trigger order in B\n')
for m in ('record','no-record'):
 k='PB-'+m+'/PB'
 rec=json.load(open(Path('measured')/k/'record.json'))
 deaths=[x['time_vm_ms']-rec['anchor_s']*1000 for x in rec['container_events']if x['action']=='die']
 for j,kill in enumerate(rec['kills']):
  t=deaths[j];prev=deaths[j-1] if j else -1
  running=[(int(l[2])-rec['anchor_s']*1000,s) for s,ls in rec['ledger'].items() if s.startswith('culprit')for l in ls if l[0]=='S' and prev<int(l[2])-rec['anchor_s']*1000<t]
  print('-',m,round(t,2),'ledger',running,'reported',kill['trigger'])
