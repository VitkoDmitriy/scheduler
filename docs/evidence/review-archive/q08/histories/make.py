"""Create independent scripted command records for v7.1. No judge or service imports."""
from pathlib import Path
from datetime import datetime,timezone
from plans import expect
import json,sys
out=Path(sys.argv[1]); out.mkdir()
A=1800000000
O=A*1000
X,Y='culprit','culprit2'
def stamp(t):
    return datetime.fromtimestamp((O+t)/1000,timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')

def data(label,opts):
    k=label[0]
    cutoff=dict(A=60000,B=75000,C=62000,D=60000,F=60000)[k]
    meta=dict(fast=(2000,200),medium=(6000,2000),long=(30000,10000))
    # Scripted first starts and recoveries, observed kills (ms, timer owner).
    cross=opts.get('cross')
    fault=opts.get('fault')
    focus=Y if k=='B' else X
    down=1000
    scripts={}
    if k=='A':
        scripts[X]=[0,3000,18000,43000,59400 if cross else 80000]
        crashes=[(t,X) for t in (1000,4000,19000,44000)]
    if k=='B':
        scripts[X]=[0,6000,22000,47000,74400 if cross else 76000]
        scripts[Y]=[0,3000,19000,44000,74000 if cross else 76000]
        if opts.get('together'): scripts[Y]=scripts[X].copy()
        if opts.get('neighbour'): scripts[Y][3]=49500
        crashes=[(t,X) for t in (1000,7000,23000,48000)]
        if not opts.get('together'):
            crashes.extend((t,Y) for t in (4500,20500,51000 if opts.get('neighbour') else 45500))
        crashes.sort()
    if k=='F':
        if opts.get('first'):
            scripts[X]=[0,2000,14000,16000,40000,42000,73000 if fault else 78600]
            crashes=[(t,X) for t in (1000,15000,41000)]
        else:
            scripts[X]=[0,2000,4000,21000,22580,46000,47580,59400 if cross else 74000]
            crashes=[(t,X) for t in (1000,5000,23580,48580)]
    for s in scripts: meta[s]=(4000,1500) if k=='F' else (3000,2000)
    culprits=list(scripts)
    end=cutoff
    if culprits:
        launch=scripts[focus][-1]
        end=opts.get('stop',launch+(1000 if fault=='early' else 6200 if fault else 2950))
    if k=='D':
        crashes=[(t,None) for t in (1000,5000,9000)]
        down=250
    if k=='C':
        # Fixed tie order for this illustrative two-place trace. 20 ms launch, 40 ms to save.
        down=800 if opts.get('reverse') else 300
        crashes=[(t,None) for t in range(5000,36000,5000)]
        meta={**{f'long{i}':(3000,9000) for i in [1,2]},**{f'short{i}':(3000,500) for i in range(1,7)}}
        shorts=[s for s in meta if s.startswith('short')]
        if opts.get('reverse'): shorts.reverse()
        pairs=[t+down+20 for t,_ in crashes]
        # Both 9s jobs start at t=.02. At each reboot, six older short
        # claims run first in three pairs. The 9s jobs then recover together.
        longs=[20]+[t+1680 for t in pairs]
        burst=longs[-1]+9060
        scripts['long1']=longs.copy()
        scripts['long2']=longs+[burst+1680]
        if not opts.get('missing'):
            scripts['long1'].append(burst+1680)
        for i,s in enumerate(shorts):
            scripts[s]=[t+i//2*560 for t in pairs+[burst]]
        if opts.get('missing'):
            # No new attempt of long1 while saving it. One free lane, then two.
            for i,s in enumerate(shorts):
                scripts[s]+=[burst+1680+560*(i+6*j) for j in range(3) if i+6*j<16]
            # long2 finishes at burst+10680, after 16 one-place starts.
            # The other place takes the next eligible work 9060ms after launch.
            a=burst+1680+16*560
            b=burst+1680+9060
            # Waiting order cycles among the six. Long2 re-enters after
            # short4's third single-lane completion and before short5's fourth.
            seq=shorts[4:]+shorts[:4]+['long2']+shorts[4:]+shorts[:4]+shorts[4:]
            clocks=[a,b]
            for s in seq:
                t=min(clocks)
                if t>=end: break
                scripts[s].append(t)
                clocks[clocks.index(t)]+=meta[s][1]+60
        else:
            second=burst+1680+9060
            for i,s in enumerate(shorts):
                scripts[s].append(second+i//2*560)
            for s in ('long1','long2'): scripts[s].append(second+1680)
    outages=[(t,t+(opts.get('last',down) if k=='D' and t==9000 else down)) for t,_ in crashes]
    def available(t):
        return next((b for a,b in outages if a<=t<b),t)
    rec=dict(kind=k,anchor=A,window_end=end/1000,history={},ledger={},brackets={},
             kills=[],extra_kill_ts=[(end+1)/1000],outages=[[a/1000,b/1000,False] for a,b in outages],
             e_stats=None,culprit_snapshots=[],time_limit_s=20 if k=='F' else 3600,
             k_culprits=len(culprits),places=2 if k=='C' else 8,
             kill_events=[],snapshots_by_schedule={},at_cutoff={},last_without={})
    active={t:{} for t,_ in crashes}
    spans=[]
    for name,(period,duration) in meta.items():
        h=dict(period=period,state='active',occurrences=[],attempts=[],gaps=[],awaiting=[])
        rec['history'][name]=h
        ledger=rec['ledger'][name]=[]
        if name in culprits: rec['snapshots_by_schedule'][name]=[]
        idx=0; prev=-period; free=0; prev_end=0
        while True:
            ready=available(max(prev+period,free))
            if ready>end: break
            due=ready//period*period
            gap=prev+period
            while gap<due:
                last=gap
                while last+period<due and (last+period<prev_end)==(gap<prev_end):
                    last+=period
                reason='newer, the one before was unfinished' if gap<prev_end else 'newer, unavailable'
                h['gaps'].append(dict(first=O+gap,last=O+last,count=(last-gap)//period+1,why=reason))
                gap=last+period
            prev=due
            o=dict(due=O+due,accepted=O+ready,state='open',reason=None)
            h['occurrences'].append(o)
            if name in culprits and ready<=cutoff:
                rec['at_cutoff'][name]=dict(due=O+due,accepted=O+ready,awaiting=list(range(O+due+period,O+cutoff+1,period)),phase='waiting')
            recovery=False
            while True:
                t=ready+20
                if name in scripts:
                    if idx<len(scripts[name]): t=scripts[name][idx]
                    elif k=='C': t=end+1
                assert t>=ready,(label,name,idx,due,ready,t)
                if name in culprits and t-ready>100:
                    samples=rec['snapshots_by_schedule'][name]
                    wait=dict(due=O+due,next='recovery' if recovery else 'first attempt',because='visible protective wait',until=O+t-10)
                    for a in range(ready+90,min(t-10,end),1000):
                        if available(a)==a: samples.append([a/1000,wait])
                if t>end:
                    free=end+1
                    break
                assert available(t)==t,(label,name,t)
                begin=max(ready,t-10)
                a=dict(due=O+due,begun=O+begin,state='running',lim=rec['time_limit_s']*1000,cause='recovery' if recovery else 'first')
                h['attempts'].append(a)
                iso=stamp(due)
                key=name+'/'+iso
                if name=='long2' and idx==1 and opts.get('wrong_key'): key+='-other'
                ledger.append(['S',str(O+due),str(O+t),key,iso])
                idx+=1
                exit_t=t+duration
                cut=next((c for c,_ in crashes if t<c<=exit_t),None)
                spans.extend([(t,1),(cut if cut else exit_t,-1)])
                if cut is not None:
                    active[cut][name]=due//1000
                    a['state']='interrupted'
                    ready=available(cut)
                    recovery=True
                    continue
                if name in culprits and t<=cutoff:
                    rec['at_cutoff'][name]['phase']='running' if exit_t>cutoff else 'unsaved'
                save=exit_t+40
                if name==focus and culprits and t==launch:
                    if fault=='missing': save=None
                    if fault=='late': save=t+5300
                    if fault=='edge': save=t+5020
                if name==X and opts.get('first') and t==42000: save=43900
                if k=='B' and name=='medium' and opts.get('medium_skip') and due in [48000,60000]: save=due+12100
                if k=='B' and name=='fast' and opts.get('fast_skip') and due==48000: save=54100
                if k=='C' and name=='short6' and idx==7 and 'seventh' in opts: save=opts['seventh']
                if k=='C' and name=='long1' and due==0 and opts.get('missing'): save=None
                if k=='D' and name=='long' and due==0 and 'when' in opts: save=opts['when']
                if k=='D' and name=='medium' and due==24000 and opts.get('skip'): save=36250
                if exit_t<=end:
                    ledger.append(['E',str(O+due),str(O+exit_t),'0'])
                ident=f'{name}:{due//1000}'
                if save is None or save>end:
                    a['state']='interrupted' # terminal durability restart
                    rec['last_without'][ident]=(end-10)/1000
                    free=end+1
                    break
                assert save>=exit_t and not any(exit_t<c<=save for c,_ in crashes),(label,name,due,exit_t,save)
                o['state']='success'
                a.update(state='success',ended=O+exit_t,code='exit 0')
                lo,hi=save-50,min(save+50,end)
                if available(hi)!=hi: hi=save
                if available(lo)!=lo: lo=available(lo)
                rec['brackets'][ident]=[lo/1000,hi/1000]
                free=save; prev_end=save
                break
            if o['state']=='open':
                h['awaiting']=list(range(O+due+period,O+end+1,period))
        if opts.get('punish') and name=='fast': h['state']='paused'
    rec['culprit_snapshots']=rec['snapshots_by_schedule'].get(X,[])
    for t,trig in crashes:
        who=active[t]
        rec['kill_events'].append(dict(at=t/1000,trigger=trig,running=who))
        rec['kills'].append([t/1000,who[trig] if trig else None])
    n=0
    for t,x in sorted(spans):
        n+=x
        assert 0<=n<=rec['places'],(k,t,n)
    return rec
with (out/'index.tsv').open('x') as f:
    for key,(status,why,opts) in expect.items():
        r=data(key,opts)
        doc=dict(expected=status,reason=why,record=r)
        if key.startswith('B-'):
            doc['expected_triggers']=([X]*4 if opts.get('together') else [X,Y,X,Y,X,X,Y] if opts.get('neighbour') else [X,Y,X,Y,X,Y,X])
            assert [x['trigger'] for x in r['kill_events']]==doc['expected_triggers']
        (out/(key+'.json')).write_text(json.dumps(doc,indent=1)+'\n')
        print(key,status,why,sep='\t',file=f)
print(len(expect),'records')
