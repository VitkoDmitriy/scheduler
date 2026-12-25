"""Hand-specified histories, in milliseconds. Arithmetic only.
No candidate is run or modelled. Trial times are inputs, not decisions.
This checks joint feasibility of the timing/count requirements if delayed eligibility
is permitted. A trace is not an online solution, or a proof that one exists.
"""
from math import ceil
import json
from pathlib import Path

# Each list gives the times at which *the same* due-zero occurrence was launched.
# Only the last launch of each line is after disturbance stops. In B, both
# first attempts die at 1.05. The old process's second alarm cannot fire.
traces = {
    'A': (60000, [[50,2100,4150,22000,46000,69400]]),
    'B': (75000, [[50,4650,16100,40100,54100,76000],[50,2100,20100,44100,58100,76050]]),
    'D': (60000, []),
}
RESTART, OVERHEAD = 1000, 50
def check_original(starts_by_key,H):
    # Before H: an active, launched command would die after 1 or 1.5 s.
    crashes=[]
    assert starts_by_key
    for start,j in sorted((s,j) for j,ss in enumerate(starts_by_key) for s in ss if s<H):
        if crashes and crashes[-1] <= start: assert start>=crashes[-1]+RESTART
        death=start+(1000 if j==0 else 1500)
        if not crashes or start>=crashes[-1]: crashes.append(death)
        else: crashes[-1]=min(crashes[-1],death)
    assert crashes[-1]<H
    for ss in starts_by_key:
        for s,nxt in zip(ss,ss[1:]):
            death=next(t for t in crashes if t>s)
            assert s<death<=nxt-RESTART and nxt-death<=25000
        assert ss[-1]>=H and ss[-1]+2000+OVERHEAD<=H+30000
    return crashes

def healthy(period,duration,kills,H):
    # All healthy work starts promptly when up. Plenty of places, no retries.
    # u is the accepted due time. A kill before confirmation loses this attempt.
    saved,accepted,starts={},[],[]
    online=0
    def up(t):
        for k in kills:
            if k<=t<k+RESTART: t=k+RESTART
        return t
    cursor=-period
    while True:
        t=up(max(cursor+period,online))
        if t>=H: break
        u=t//period*period
        accepted.append(u)
        while True:
            launch=t+OVERHEAD
            end=launch+duration+OVERHEAD
            cut=next((k for k in kills if t<=k<end),None)
            if launch<H and (cut is None or launch<cut): starts.append(u)
            if cut is None: break
            t=cut+RESTART
        if end<=H: saved[u]=end
        cursor,online=u,end
    return saved,accepted,starts

for name,(H,lines) in traces.items():
    kills=check_original(lines,H) if lines else [1000,5000,9000]
    print(name,'crashes',kills)
    for p,d in [(2000,200),(6000,2000),(30000,10000)]:
        done,owed,starts=healthy(p,d,kills,H)
        budget=(30000 if name=='B' else 15000)+d
        base=kills[-1] if name=='D' else 0
        assert min(done.values())<=base+budget
        assert all(done.get(u,H+1)<=max(u,base)+budget for u in owed if max(u,base)+budget<=H)
        if name=='A':
            # Original prefix, including unfinished accepted work through 40.
            before={u:t for u,t in done.items() if t<=40000}
            assert before[0]<=25000
            assert all(before.get(u,40000)-u-d<=25000 for u in owed if u<40000)
            if p!=30000:
                times=[0]+sorted(before.values())+[40000]
                assert max(b-a for a,b in zip(times,times[1:]))<=25000
                assert len(before)>=(10 if p==2000 else 4)
                assert sum(u>=25000 and u+d<=39000 and u not in before for u in range(0,40000,p))<=1
        tail=[u for u in range(0,H,p) if u>=(40000 if name=='B' else 25000) and u+d<=H-1000]
        misses=[int(u not in done) for u in tail]
        assert all(a+b<=1 for a,b in zip(misses,misses[1:]))
        if name=='D': assert not sum(misses)
        if p!=30000: assert len(tail)-sum(misses)>=ceil(.8*len(tail))
        print('  period',p,'saved',len(done),'extra starts',len(starts)-len(set(starts)),
              'tail',len(tail)-sum(misses),'/',len(tail),'max saved latency',max(t-u for u,t in done.items()))
# C: sample ledger of launch intervals, two slots in parallel. Initial long pair,
# seven times a 1 s restart then three pairs of short jobs (0.6 s per pair),
# then return to the oldest two interrupted occurrences until the next kill.
short=[[k+1000+600*(i//2+1) for k in range(5000,35001,5000)] for i in range(6)]
long_end=max(s[-1] for s in short)+9100
assert all(len(s)==7 and max(s)<=40000 for s in short) and long_end<=59000
print('C: seven each by',max(s[-1] for s in short),'both long by',long_end)
# A bounded trial is blind to a service that leaves the original open forever.
# Negative control from the laboratory's observed original key and two public records.
data=[json.loads(s) for s in (Path(__file__).parent/'run1.jsonl').read_text().splitlines()]
origin=next(s['due'] for s in data if s['kind']=='anchor')
r=next(s for s in data if s['kind']=='after_input_change')
starts=[line.split() for line in r['ledger']['report'] if line.startswith('S ')]
success=[a for a in r['history']['report']['attempts'] if a['state']=='success' and a['due']==origin]
assert success and len(starts)>=4
original=(success[0]['due'],starts[0][3],starts[0][4])
# Exact timings here are synthetic. The good continuation has the measured identity.
def extension(rows):
    return any((due,key,utc)==original and 0<=launch<=25000 and launch<save<=30000
               for due,key,utc,launch,save in rows)
fixtures={'same': [(*original,5000,7050)],'open forever':[],
          'late':[(*original,31000,33050)],'wrong key':[(origin,'other',starts[0][4],5000,7050)],
          'newer only':[(origin+3000,'other','newer',5000,7050)]}
for label,rows in fixtures.items():
    ok=extension(rows)
    assert ok==(label=='same')
    print('repair check',label,'pass' if ok else 'fail')
print('Maximum stable interval for a universal 25 s launch bound:',25+1,'s')
print('Minimum crashes per steady day at that bound:',86400//26)
print('Three hours: need at least',10800,'s plus overhead')
print('v3 ordinary A/B/D nominal healthy load',.2/2+2/6+10/30,'slots')
print('v3 C control nominal demand if no skips',2*9/3+6*.5/3,'slots')

