"""Independent calculation using a wall-time calendar. No service or candidate.
Rows store a wall timestamp and an event. One restart postpones recovery clocks,
interrupts running commands and consumes absolute time before a release.
"""
from math import floor
from random import Random
DAY=86400
END=DAY*7

def calendar(initial, convention):
    # Same offset and recovery assumptions as the question. In 'published'
    # a future release already scheduled on the wall grid also pauses on reboot.
    k=len(initial)
    events=[(t,'initial') for t in initial]
    origin=[None]*k
    due=[0]*k
    deaths=[]
    shifted=0
    while True:
        i=min(range(k),key=lambda i:(events[i][0],events[i][1] not in ('death','success'),i))
        instant,what=events[i]
        if instant>END: break
        if what=='death':
            active=instant-len(deaths)
            deaths.append(instant)
            up=instant+1
            for j,(when,kind) in enumerate(events):
                if kind in ('death','success'):
                    if origin[j] is None: origin[j]=active
                    budget=active-origin[j]
                    budget=max(25,min(3615*k,budget))
                    events[j]=(up+budget,'recover')
                elif kind=='grid' and convention!='published':
                    shifted+=1
                    events[j]=(max(up,when),kind)
                else:
                    events[j]=(when+1,kind)
        elif what=='initial' or what=='grid':
            if what=='initial' and convention=='latest':
                due[i]=floor(instant/180)*180
            elif what=='grid':
                due[i]=floor(instant/180)*180
            events[i]=(instant+1,'death')
        elif what=='recover':
            events[i]=(instant+2,'success')
        else:
            events[i]=(max(instant,due[i]+180),'grid')
    def finish(d):
        # Initial start at zero, then .1 s to launch after readiness.
        for prev,following in zip([None]+deaths,deaths+[END]):
            t=0 if prev is None else prev+1.1
            if t+d+.1 <= following: return t+d+.1
        raise RuntimeError('did not save')
    return (sum(t<=DAY for t in deaths),sum(t>6*DAY for t in deaths),finish(600),finish(3595)),deaths,shifted

# Use identical sample positions, including prior draws for v6 k=2 and 3.
rng=Random(1)
for _ in range(600): rng.uniform(0,4000)
offsets=[[0,rng.uniform(0,4000)] for _ in range(200)]
for k,series in [(1,[[0]]),(2,offsets)]:
    baseline=None
    for convention in ['published','wall-grid','latest']:
        results=[calendar(off,convention) for off in series]
        maxima=[max(xs) for xs in zip(*(r[0] for r in results))]
        if baseline is None: baseline=results
        print(k,convention,'per-column maxima',*(round(n,3) for n in maxima),
              'rounded',round(maxima[2]/60),round(maxima[3]/3600,1),
              'differing crash traces',sum(a[1]!=b[1] for a,b in zip(results,baseline)),'grid overlaps',sum(x[2] for x in results))
        if k==1: print('first 6',results[0][1][:6])
    if k==2: print('offsets past first period',sum(x[1]>=180 for x in series))
print('example offset 200')
for c in ('published','latest'):
    print(c,calendar([0,200],c)[1][:5])
