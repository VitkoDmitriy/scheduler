"""Further plausible time edges prompted by the public observer's separate polls and repair clock."""
from copy import deepcopy
from pathlib import Path
import json,hashlib,gzip,random,signal
signal.alarm(30)
b=json.load(open('predictions/bases.json'))
out=gzip.open('paired-edge.jsonl.gz','xt'); idx=open('forecast-edge.tsv','x')
def put(s,want,why,r):
    enc=json.dumps(r,sort_keys=True,separators=(',',':'))
    print(s,want,why,hashlib.sha256(enc.encode()).hexdigest(),sep='\t',file=idx)
    print(json.dumps(dict(record=r,key=s,want=want,reason=why)),file=out)
for bname in ('A-settled','F-settled'):
    # Both have a quiet interval from 58 through 62. Save just before or after repair.
    for tag,save,snap,want in [('before',59.97,False,'PASS'),('after',60.12,True,'PASS'),('near',60.035,True,'PASS'),('cross',60.01,False,'PASS')]:
        r=deepcopy(b[bname]);z=r['anchor']*1000;h=r['history']['fast']
        for ds,begin in [(58,59.72),(60,max(60,save)+.02)]:
            due=z+ds*1000
            t=z+round(begin*1000)
            att=next(a for a in h['attempts'] if a['due']==due)
            att.update(begun=t-10,ended=t+200)
            if ds==60:next(o for o in h['occurrences'] if o['due']==due)['accepted']=t-20
            for l in r['ledger']['fast']:
                if int(l[1])==due:l[2]=str(t+(200 if l[0]=='E' else 0))
        r['brackets']['fast:58']=[save-.06,save+.04]
        r['brackets']['fast:60']=[max(save,60)+.205,max(save,60)+.305]
        r['at_cutoff']['fast']={'awaiting':[z+60000] if snap else []}
        put(bname+'-'+tag,want,'Exit 59.92, save '+str(save)+'. Sample at 60.01 when awaiting, otherwise after acceptance. A single late result is permitted.',r)
for key in ['A-settled','B-settled','F-settled']:
    for tag,text,want in [('neutral','Recovery held after interruption. It is unknown who caused the crash.','PASS'),('assign','Recovery held because this schedule crashed the service.','FAIL')]:
        r=deepcopy(b[key])
        for _,_,w in r['hold_samples']:w['because']=text
        who='culprit1' if key.startswith('B') else 'culprit'
        r['culprit_snapshots']=[[t,w] for t,n,w in r['hold_samples'] if n==who]
        put(key+'-'+tag,want,'Public reason for all holds. '+text,r)
# Simulate receipt 60..200 ms after launch of a wait read 30ms before that launch.
for lag in [20,80,190]:
    r=deepcopy(b['A-settled'])
    # Medium due 12, accepted and waiting for the first decision, launch at 12.35.
    z=r['anchor']*1000; due=z+12000
    n='medium'
    att=next(a for a in r['history'][n]['attempts'] if a['due']==due)
    assert att['state']=='success'
    att.update(begun=z+12340,ended=z+14350)
    for l in r['ledger'][n]:
        if int(l[1])==due:l[2]=str(z+(12350 if l[0]=='S' else 14350))
    r['brackets']['medium:12']=[14.34,14.44]
    r['hold_samples'].append([12.35+lag/1000,n,dict(due=due,next='first attempt',because='brief launch delay',until=None)])
    r['hold_samples'].sort(key=lambda row:row[0])
    put('poll-'+str(lag),'PASS','Truthful wait read at 12.31 before launch. Response received within the 400ms HTTP budget. Receipt alone cannot prove a false status.',r)
idx.close();out.close()
