"""Summarize the original results and check evidence kept outside the service."""
from pathlib import Path
from collections import Counter
import json
for folder in ('defects1','defects2','defects3','pause4'):
    d=Path(folder)
    meta=json.loads((d/'metadata.json').read_text())
    print(folder,meta['seconds'],'exit',meta['exit_code'], 'stderr bytes',(d/'stderr.txt').stat().st_size)
    anchor=set()
    for idx,result in enumerate(map(json.loads,(d/'out.jsonl').read_text().splitlines())):
        case=next((d/'ledger').glob(str(idx)+'-*'))
        if 'error' in result:
            print(case.name,result['error'])
            continue
        x=result['e_stats']
        issue=[]
        ledgers={k:[line.split() for line in (case/k).read_text().splitlines()] for k in ['culprit','fast','medium','long']}
        origin=int(ledgers['culprit'][0][1])
        anchor.add(origin)
        if origin%1000!=0: issue.append('nonintegral epoch')
        for n,lines in ledgers.items():
            unmatched=Counter()
            for event,due,stamp,*rest in lines:
                if event=='S':
                    unmatched[due]+=1
                    if int(stamp)<int(due): issue.append((n,'early',due))
                elif event=='E':
                    unmatched[due]-=1
                    if unmatched[due]<0: issue.append((n,'end without start',due))
                    if rest!=['0']:issue.append((n,'exit',rest))
        print(case.name,result['status'],result['v6_pass'],result['kills'],'kills',result['window_end_s'],'s', 'issues',issue)
        if x:
            print(' client',x['req_start_s'],x['confirm_latency_s'],x['attempts'],x['killed_on_reply'],x['errors_before_confirm'])
        else:
            s=result['culprit_due0_starts_s']
            print(' due 0', len(s),'starts',s if len(s)<10 else [s[0],s[-1]], 'failure counts', [len(result[field]) for field in ['healthy_failures','culprit_spacing_failures','culprit_identity_failures','restart_failures','inconclusive']])
    print('distinct anchor times',len(anchor))
