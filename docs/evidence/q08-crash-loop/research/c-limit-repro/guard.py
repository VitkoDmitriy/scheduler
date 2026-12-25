import sys,json
from pathlib import Path
p=Path('observations')/('C-repeat'+sys.argv[1])
r=json.load(open(p/'out.jsonl'))
assert 'error' not in r,r
assert len(r['outages'])==7
counts=[]
for i in range(1,7):
    n='short'+str(i)
    save=[(k,v) for k,v in r['brackets'].items() if k.split(':')[0]==n]
    h=r['history'][n]
    visible={str(int(o['due']/1000-r['anchor'])) for o in h['occurrences'] if o['state']=='success'}
    counts.append(sum(t[1]<=40 and k.split(':')[1] in visible for k,t in save))
print('visible by 40',counts,'restart',*[round(b-a,4) for a,b,timeout in r['outages']])
if sys.argv[1]!='negative' and min(counts)<6:sys.exit(55)
