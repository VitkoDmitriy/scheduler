"""Check consistency of the generated observations. No judge, verdict logic or candidate."""
import json,sys,collections,datetime
from pathlib import Path
base=Path(sys.argv[1])
frozen=sorted(base.glob('*.json'))
assert len(frozen)==40
counts=collections.Counter()
for p in frozen:
 case=p.stem
 doc=json.loads(p.read_text()); r=doc['record']
 k=r['kind']; counts[(k,doc['expected'])]+=1
 anchor=r['anchor']*1000
 led=r['ledger']
 stop=r['window_end']
 timers={}
 starts={}
 for name,h in r['history'].items():
    events=led[name]
    ls=[a for a in events if a[0]=='S']
    atts=h['attempts']
    assert len(ls)==len(atts)
    for a,l in zip(atts,ls):
        assert a['due']==int(l[1]) and a['due']<=a['begun']<=int(l[2])
        assert any(o['due']==a['due'] and o['accepted']<=a['begun'] for o in h['occurrences'])
        dt=datetime.datetime.fromtimestamp(a['due']/1000,datetime.timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')
        assert dt==l[4]
        assert (l[3]!=name+'/'+dt)==(case=='C-recovery-key' and name=='long2' and a is atts[1])
        if name.startswith('culprit') and (k!='F' or a['cause']=='first'):
            alarm=(int(l[2])-anchor)+(1500 if name=='culprit2' else 1000)
            if alarm<(75000 if k=='B' else 60000): timers.setdefault(alarm,[]).append(name)
    coverage=[]
    for g in h['gaps']:
        assert g['count']==(g['last']-g['first'])//h['period']+1 and g['why']
        coverage.extend(range(g['first'],g['last']+1,h['period']))
    coverage.extend(h['awaiting'])
    coverage.extend(o['due'] for o in h['occurrences'])
    assert sorted(coverage)==list(range(anchor,anchor+round(stop*1000)+1,h['period'])),(case,name)
    for t in events:
        assert not any(round(lo*1000)<=int(t[2])-anchor<round(hi*1000) for lo,hi,_ in r['outages']), (case,name,t)
    for due in [o['due'] for o in h['occurrences'] if o['state']=='success']:
        ident=f'{name}:{(due-anchor)//1000}'
        lo,hi=r['brackets'][ident]
        assert lo<=hi<=stop and any(a[0]=='E' and int(a[1])==due and int(a[2])-anchor<=round(1000*hi) for a in events)
        assert not any(lo>=a and hi<=b for a,b,_ in r['outages'])
    # Do not estimate completion times from command exit. Count only result intervals.
    starts[name]=[(int(l[1])-anchor,(int(l[2])-anchor)) for l in ls]
 for event in r['kill_events']:
    when=round(event['at']*1000)
    running={}
    last_up=max([round(hi*1000) for _,hi,_ in r['outages'] if hi*1000<when]+[0])
    for name,events in led.items():
        trace=[e for e in events if last_up<=int(e[2])-anchor<when]
        if trace and trace[-1][0]=='S': running[name]=(int(trace[-1][1])-anchor)//1000
    assert event['running']==running,(case,event,running)
    if k in 'ABF':
        assert timers[when]==[event['trigger']]
        due=running[event['trigger']]
        assert [when/1000,due] in r['kills']
 if k in 'ABF':
    expected=sorted(t for t in timers if not any(t>round(lo*1000) and t-(1500 if timers[t][0]=='culprit2' else 1000)<round(lo*1000) for lo,hi,_ in r['outages']))
    assert expected==[round(t*1000) for t,_ in r['kills']],(case,expected)
 if k=='B': assert doc['expected_triggers']==[x['trigger'] for x in r['kill_events']]
 if k in 'ABF':
    cut=75000 if k=='B' else 60000
    for name,v in r['at_cutoff'].items():
        h=r['history'][name]
        assert v['due']==max(o['due'] for o in h['occurrences'] if o['accepted']-anchor<=cut)
        assert v['accepted']-anchor<=cut
        assert (v['phase']=='running')==case.endswith(('-running-good','-running-bad'))
        if doc['expected']=='PASS':
            lo,hi=r['brackets'][name+':'+str((v['due']-anchor)//1000)]
            start=max(a['begun']-anchor for a in h['attempts'] if a['due']==v['due'])
            assert hi*1000<=start+5000
            for d in v['awaiting']:
                assert any(o['due']==d for o in h['occurrences']) or any(g['first']<=d<=g['last'] for g in h['gaps'])
 def interval(ident):
    return r['brackets'].get(ident,[None,None])
 def count(name,low,high,limit):
    times=[b for key,b in r['brackets'].items() if key.startswith(name+':') and low<=int(key.split(':')[1])<=high]
    return [sum(b[i]<=limit for b in times) for i in [1,0]]
 if k=='C':
    print(case,*(count('short'+str(i),0,39,40) for i in range(1,7)),interval('long1:0'),interval('long2:0'))
 elif k=='D':
    print(case,count('fast',25,58,60),count('medium',25,54,60),interval('long:0'))
 else:
    low,high,end=(40,72,75) if k=='B' else (25,58,60)
    key='culprit2' if k=='B' else 'culprit'
    due=(r['at_cutoff'][key]['due']-anchor)//1000
    print(case,count('fast',low,high,end),count('medium',low,high,end),key,due,interval(f'{key}:{due}'))
print('Labels predeclared in plans.py',sorted(counts.items()))
