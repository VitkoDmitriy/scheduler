from pathlib import Path
import json,statistics as st
for d in sorted(Path('copy/run-log').iterdir()):
 r=json.load(open(d/'record.json'))['record']
 changes=list(map(json.loads,open(d/'change.jsonl')))
 gaps=[];ack=[]
 for n in r['ledger']:
    timeline=[(int(due),int(ts)) for kind,due,ts,*rest in r['ledger'][n] if kind=='S']
    transactions=[(c['row']['due'],c['saved'])for c in changes if c['tbl']=='attempt' and c['op']=='INSERT' and c['row']['sched']==n]
    assert [x[0] for x in timeline]==[x[0]for x in transactions]
    assert len(r['ledger'][n])==len((d/n).read_text().splitlines())
    gaps.extend(t[1]-b[1] for t,b in zip(timeline,transactions))
    f=d/('commit-ts-'+n)
    if f.exists():
        responses=[tuple(map(int,l.split())) for l in f.read_text().splitlines()]
        assert [t[0] for t in responses]==[x[0] for x in timeline]
        ack.extend(t[1]-b[1] for t,b in zip(timeline,responses))
 print(d.name,'ms from PG stamp to S, n min median max',len(gaps),min(gaps),st.median(gaps),max(gaps),'pre-stamp',sum(g<0 for g in gaps),'pre-ACK',sum(x<0 for x in ack),'of',len(ack))
