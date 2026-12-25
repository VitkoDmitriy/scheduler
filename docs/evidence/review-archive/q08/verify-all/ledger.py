"""Report physical starts, extra starts and distinct E 0 lines inside the original windows."""
from pathlib import Path
import datetime as dt
import json
out=[]
for suite in ['defects3','B4','C5','D6','pause7','F8']:
 d=Path(suite)
 for i,row in enumerate(map(json.loads,(d/'out.jsonl').read_text().splitlines())):
    case=next((d/'ledger').glob(str(i)+'-*'))
    files=sorted(p for p in case.iterdir() if p.name not in ('killed-once','kill-on-change-reply'))
    events={p.name:[s.split() for s in p.read_text().splitlines()] for p in files}
    orig=min(int(e[1]) for evs in events.values() for e in evs)
    kind=row['kind'][:1]
    stop=1000*dict(A=60,B=75,C=62,D=60,E=40,F=60)[kind]
    for name,evs in events.items():
        starts=[]; completed=set(); early=set()
        for e in evs:
            due=int(e[1])-orig
            moment=int(e[2])-orig
            period=3 if kind=='C' else (4 if kind=='F' else 3) if name.startswith('culprit') else {'fast':2,'medium':6,'long':30}[name]
            assert due>=0 and due%(1000*period)==0
            if e[0]=='S':
                stamp=dt.datetime.fromtimestamp(int(e[1])/1000,dt.timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')
                assert e[3:]==[name+'/'+stamp,stamp] and moment>=due
                if moment<stop: starts.append(due)
            elif moment<stop and e[3]=='0':
                completed.add(due)
                if moment<40000: early.add(due)
        out.append([case.name,name,len(starts),len(starts)-len(set(starts)),len(completed),len(early)])
print('case schedule starts extras distinct-E0 E0-by-40')
for row in out: print(*row)
