"""Independent classification from raw public records and durable post-kill history."""
import json,sys,statistics as stats,math,csv
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
def table(name,fields):
    f=open(name+'.tsv','w')
    print(fields.replace(' ','\t'),file=f)
    def write(*vals):
        assert len(vals)==len(fields.split()),(name,vals)
        print(*(f'{x:.6f}' if isinstance(x,float) else x for x in vals),sep='\t',file=f)
    return write
def iso(x):return datetime.fromtimestamp(x/1000,timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')
def read(f):
    raw=f.parent
    r=json.load(open(f))
    assert r['kind']=='C' and 'error' not in r
    m=json.load(open(raw/'metadata.json'))
    assert m['clean'] and m['exit_code']==0
    return (raw.name.split('repeat')[1],r,next((raw/'ledger').iterdir()))
def labelled(c):
    return 'PASS' if c[0] else 'FAIL' if not c[1] else 'INCONCLUSIVE'
def check(v,both):
    return min(v)>=6 and (not both or sum(x>=7 for x in v)>=4)
def fmt(x):return '-' if x is None else f'{x:.3f}'
short=['short'+str(i) for i in range(1,7)]
long=['long1','long2']
total=table('runs','run counts restart_ms max_short40_s max_short62_s long1_s long2_s repeat_short repeat_long1 repeat_long2 min6 combined')
timing=table('outages','run number nominal docker_return observer_ready restart first_decision first_S offset_first_decision_from_docker_return')
results=table('delays','run name date accept attempt_begin S E ended absence_send first_read durable_lo durable_hi launch_delay delay_lo delay_hi')
summary=table('per-schedule','run name stop saved_min saved_max ledger_starts extra_starts gaps_by_due median_lo median_hi maximum_lo maximum_hi')
order=table('turns','run round name due acceptance prev_end rank long1_prev long2_prev first_begun status')
allruns=[read(x) for x in sorted(Path('observations').glob('C-repeat*/out.jsonl')) if (x.parent/'metadata.json').exists()]
for label,r,folder in allruns:
    z=r['anchor']*1000
    t=lambda ms:(int(ms)-z)/1000.
    h=r['history']
    assert set(h)==set(short+long)
    assert len(r['kills'])==len(r['outages'])==7 and len(r['extra_kill_ts'])==1 and r['window_end']>=62
    outages=r['outages']
    kills=[x[0] for x in outages]+r['extra_kill_ts']
    for s,ev in enumerate(r['kills']):
        assert ev['trigger']=='fixed-timer' and ev['t']==kills[s] and abs(ev['t']-5*(s+1))<1.5
        assert not outages[s][2] and 0<outages[s][1]-kills[s]<15
    life=lambda time:sum(x<time for x in kills)
    intervals=[];duration={};additional={};counts={};earliest={};physical={}
    for n in short+long:
        raw=[l.split() for l in (folder/n).read_text().splitlines()]
        ll=r['ledger'][n]
        assert ll==raw[:len(ll)],(n,len(raw),len(ll))
        assert h[n]['state']=='active'
        occ={x['due']:x for x in h[n]['occurrences']}
        assert len(occ)==len(h[n]['occurrences'])
        gaps=[]
        for g in h[n]['gaps']:
            dates=list(range(g['first'],g['last']+1,3000))
            assert g['why'] and g['count']==len(dates)
            gaps+=dates
        explanations=list(occ)+gaps+h[n]['awaiting']
        assert len(set(explanations))==len(explanations)
        assert set(range(z,z+62000,3000))<=set(explanations)
        starts=[]; stops={}; busy={}
        for line in ll:
            tag,d,at=line[:3];d=int(d); at=t(at); x=(d,life(at))
            if tag=='S':
                assert line[3:]==[n+'/'+iso(d),iso(d)] and (d-z)%3000==0 and t(d)<=at
                assert x not in busy
                busy[x]=at;starts.append((at,d))
            else:
                assert tag=='E' and line[3]=='0' and x in busy and at>=busy[x] and x not in stops
                stops[x]=at
        physical[n]=starts
        att=h[n]['attempts']
        assert len(starts)==len(att),(label,n,len(starts),len(att))
        done=[]; prior=set()
        for (s,d),a in zip(starts,att):
            b=t(a['begun']); accept=t(occ[d]['accepted'])
            assert d==a['due'] and t(d)<=accept<=b<=s and life(b)==life(s)
            L=life(s);end=stops.get((d,L))
            if s<=62:intervals.append((s,min(62,end if end else kills[L] if L<len(kills) else 62),n))
            if a['state']!='success':
                assert a['state'] in ('interrupted','running')
                continue
            assert a['code']=='exit 0' and occ[d]['state']=='success' and d not in prior
            prior.add(d)
            assert end is not None and end<=t(a['ended'])
            tag=n+':'+str((d-z)//1000)
            if s>62:continue
            lo,hi=r['brackets'].get(tag,[r['last_without'].get(tag,0),kills[-1]])
            lower=max(lo,end,t(a['ended']))
            upper=min([hi]+[t(o['accepted']) for dd,o in occ.items() if dd>d]+[k for k in kills if k>lower])
            assert lower<=upper+.002,(label,n,d,lower,upper)
            done.append((lower,upper,t(d)))
            results(label,n,int(t(d)),accept,b,s,end,t(a['ended']),lo,hi,lower,upper,s-t(d),lower-t(d),upper-t(d))
        for cut in [40,62]:
            p=[(s,d) for s,d in starts if s<=cut]
            reps=len(p)-len({d for s,d in p})
            lower=[a-d for a,b,d in done if b<=cut]
            upper=[b-d for a,b,d in done if b<=cut]
            low=len(lower); high=sum(a<=cut for a,b,d in done)
            summary(label,n,cut,low,high,len(p),reps,sum(t(d)<=cut for d in gaps),stats.median(lower) if low else '-',stats.median(upper) if low else '-',max(lower,default='-'),max(upper,default='-'))
            duration[n,cut]=max(upper,default=None)
            if cut==40:counts[n]=(low,high)
            if cut==62:additional[n]=reps
        if n in long:
            assert done[0][2]==0 and done[0][1]<=59
            earliest[n]=done[0][1]
    for s,e,n in intervals:assert sum(a<=s<b for a,b,name in intervals)<=2
    for j,(d,u,timeout) in enumerate(outages,1):
        b=5*j
        on=min(t(a['begun']) for n in h for a in h[n]['attempts'] if t(a['begun'])>=d)
        phys=min(s for n in h for s,_ in physical[n] if s>=d)
        timing(label,j,b,d,u,u-d,on,phys,on-d)
        priorlong=[max(t(a['begun']) for a in h[n]['attempts'] if t(a['begun'])<d) for n in long]
        for n in short:
            aa=h[n]['attempts']
            nxt=next(a for a in aa if t(a['begun'])>=d)
            dd=nxt['due']
            age=t(next(o['accepted'] for o in h[n]['occurrences'] if o['due']==dd))
            prev=max([t(a['ended']) for a in aa if t(a['begun'])<d and a['ended']] or [0])
            rank=max(t(dd),prev)
            served=t(nxt['begun'])<min(kills[j],40)
            status='served' if served else 'older longs' if rank>max(priorlong) else 'tie' if rank==max(priorlong) else 'started first' if label=='negative' else 'investigate'
            order(label,j,n,t(dd),age,prev,rank,*priorlong,t(nxt['begun']),status)
            if not served and label!='negative':print('MISSED',label,j,n,t(dd),age,prev,rank,*priorlong,t(nxt['begun']),status)
    low,high=zip(*(counts[n] for n in short))
    status=[labelled([check(v,both) for v in (low,high)]) for both in [False,True]]
    ss=''.join(str(a) if a==b else '?' for a,b in zip(low,high))
    rr=','.join(str(round((up-down)*1000)) for down,up,_ in outages)
    mx=[fmt(max((duration[n,last] for n in short if duration[n,last] is not None),default=None)) for last in [40,62]]
    longs=[fmt(earliest[n]) for n in long]
    total(label,ss,rr,*mx,*longs,sum(additional[n] for n in short),*[additional[n] for n in long],*status)
    print(label,ss,rr,'/'.join([mx[0],max(longs)]),*status)

