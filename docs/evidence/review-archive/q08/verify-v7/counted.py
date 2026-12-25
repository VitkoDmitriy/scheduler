"""Arithmetic only. Reconstruct the one-source examples, counting uptime between crashes."""
from math import floor
day=86400
for recurring in (False,True):
    for wall in (False,True):
        crash=1
        age=0
        times=[]
        while crash<=7*day:
            times.append(crash)
            age=crash-times[0]-(0 if wall else len(times)-1)
            wait=min(3615,max(25,age))
            next_t=crash+1+wait
            if recurring:
                # two seconds for the successful recovery, then catch up to latest due
                if len(times)==1: due=0
                if next_t+2<due+180: due+=180; next_t=due
                else: next_t+=2; due=180*floor(next_t/180)
            crash=next_t+1
        def saved(D):
            return next(a+1.1+D+.1 for a,b in zip(times,times[1:]) if a+1.1+D+.1<=b)
        print('recurring',recurring,'clock',('wall' if wall else 'uptime'),'first four',times[:4],
              'days1/7',sum(t<=day for t in times),sum(t>6*day for t in times),
              'saved s for 600/3595',round(saved(600),1),round(saved(3595),1))

# T=20, k=1. At maturity, restart time already excluded. A healthy attempt
# delayed 20 s needs 19 more, but even a full 35 s wait before a
# one-second crashing command only gives 36 s of uptime.
print('required',20+19,'available',35+1)
# k=2, independent tracks in the original calculation allow a kill at 1.5
# although the only service died at 1 and cannot possibly restart before 2.
print('first starts',0,.5,'independent crash times',1,1.5,'first ready again',2)
