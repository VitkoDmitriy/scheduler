"""Attribute B by Docker lifetimes and command timestamps before comparing with printed triggers."""
import json
from pathlib import Path
from collections import Counter
d=Path('B4')
prefix=json.loads((d/'metadata.json').read_text())['prefix']
events=[line.split() for line in (d/'events.txt').read_text().splitlines() if line.strip()]
for idx,case in enumerate(sorted((d/'ledger').iterdir())):
    logs={n:[l.split() for l in (case/n).read_text().splitlines()] for n in ('culprit1','culprit2')}
    epoch=int(logs['culprit1'][0][1])
    life=-1
    derived=[]
    solos=Counter()
    print(case.name,'times ms from anchor')
    for ns,action,name in events:
        if name!=prefix+'-'+str(idx): continue
        t=int(ns)/1e6-epoch
        if action=='start': life=t; continue
        if action!='kill' or t>75000: continue
        alarms={}
        for n,ts in logs.items():
            live=[row for row in ts if life <= int(row[2])-epoch <= t]
            if live and live[-1][0]=='S':
                alarms[n]=int(live[-1][2])-epoch+(1000 if n=='culprit1' else 1500)
        if not alarms:
            print('No pending timer for kill at',t)
            derived.append(None)
            continue
        seq=sorted(alarms,key=alarms.get)
        owner=seq[0]
        if len(seq)==1: solos[owner]+=1
        derived.append(owner)
        print(len(derived),round(t,2),owner,alarms,'lateness_ms',round(t-alarms[owner],2),'other-also-due',len(seq)>1 and alarms[seq[1]]<=t)
    record=json.loads((d/'out.jsonl').read_text().splitlines()[idx])
    b=record['b_triggers']
    print('physical kills',len(derived),'triggers',dict(Counter(derived)),'solo',dict(solos),'exact sequence',derived==b['triggers'],'program',len(b['triggers']),b['counts'],b['solo_counts'],'alternating',b['alternating_ok'])
