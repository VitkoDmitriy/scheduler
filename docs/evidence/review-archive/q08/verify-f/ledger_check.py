"""Independent cross-check on captured command output only. Never infers a commit."""
import datetime as dt
import sys,json
from pathlib import Path
root=Path(__file__).resolve().parent
def load(path):
    return [x.split() for x in path.read_text().splitlines() if x.strip()]
for experiment in sys.argv[1:]:
    d=root/experiment
    for i,row in enumerate(map(json.loads,(d/'out.jsonl').read_text().splitlines())):
        path=next((d/'ledger').glob(str(i)+'-*'))
        if 'error' in row: print(path.name,row['error']); continue
        origin=int(load(path/'culprit')[0][1])
        counts={}
        issues=[]
        for name,period in [('fast',2),('medium',6),('long',30),('culprit',4 if row['kind']=='F' else 3)]:
            starts=[]; ends=[]
            for line in load(path/name):
                action,due,timestamp=line[:3]
                offset=int(due)-origin
                if offset<0 or offset%(1000*period): issues.append([name,offset,'off rhythm'])
                if action=='S':
                    stamp=dt.datetime.fromtimestamp(int(due)/1000,dt.timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')
                    if line[3:]!=[name+'/'+stamp,stamp]: issues.append([name,offset,'key or UTC'])
                    starts.append((offset,int(timestamp)-origin))
                if action=='E' and line[3]=='0': ends.append((offset,int(timestamp)-origin))
            if row['kind'] in ('A','F'):
                starts=[a for a in starts if a[1]<60000]
                ends=[a for a in ends if a[1]<60000]
            if name=='culprit':
                if row.get('e_stats') and row['e_stats']['confirmed_at_s'] is not None:
                    ts=row['e_stats']['confirmed_at_s']*1000
                    if any(s>ts for _,s in starts): issues.append([name,'late ledger line needs review'])
            counts[name]=[len(starts),len(starts)-len(set(due for due,_ in starts)),len(set(due for due,_ in ends))]
        print(experiment,path.name,counts,issues)

