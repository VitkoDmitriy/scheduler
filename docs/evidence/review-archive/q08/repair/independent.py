"""Independent arithmetic from criterion v4 and longterm.txt, no scheduler.
All results in seconds. Synthetic maximum waits are equalities for this calculation only.
Absolute t=0 first launch, kill after f seconds, 1 s downtime, positive infinitesimal
launch/save margin (ties fail). B phases in half-second steps. No measured timings.
"""
from bisect import bisect_left
from math import floor, ceil

DAY=86400
durations=(10,600,3600,10800,86400)
def calendar(f,kind,cap,horizon):
    # Closed form. C1=f, C2=25+2f for proportional, then double absolute
    # death dates until first cap, then arithmetic spacing. Exact half seconds.
    if kind=='fixed':
        pivot=f
        early=[]
    else:
        early=[f]
        pivot=25+2*f
        while pivot-f<cap and pivot<horizon:
            early.append(pivot)
            pivot*=2
    return early+[pivot+i*(cap+f) for i in range(1+max(0,ceil((horizon-pivot)/(cap+f))))]

def first(a,b,shift,d):
    i=j=0
    finish=d
    while True:
        t=a[i] if i<len(a) else float('inf')
        u=b[j]+shift if j<len(b) else float('inf')
        k=min(t,u)
        if finish<k: return finish
        if t==k: i+=1
        if u==k: j+=1
        finish=k+1+d

def upper(a,b,d):
    # Independent theoretical fault calendars (ignore impossible or interrupted starts).
    # A second process cannot make it earlier. Stop scanning phases once A alone finishes.
    bound=first(a,[],0,d)
    worst=max((first(a,b,s/2,d),s/2) for s in range(int(2*bound)+1))
    if worst[0]>=a[-1] or worst[0]>=b[-1]:
        print('WARNING: horizon insufficient')
    return bound,worst

for kind,cap in [('fixed',25),('fixed',900),('fixed',3600),('growth',10**9),('growth',3600),('growth',86400)]:
    a,b=[calendar(f,kind,cap,9*DAY) for f in [1,1.5]]
    n=bisect_left(a,DAY)
    print(kind,cap,'death count A, B alone, sum',n,bisect_left(b,DAY),n+bisect_left(b,DAY))
    if kind=='growth' and cap==10**9:
        print('A through next day',a[:n+1]);print('B alone',b[:bisect_left(b,DAY)+1])
    for h in [60,3600,DAY]:
        k=bisect_left(a,h)
        previous=a[k-1]
        wait=a[k]-1-previous
        # If in flight at h the launch is already done.
        print('repair',h,'last death',previous,'allowance',wait,'remaining',max(0,previous+wait-h))
    for d in durations:
        if d>=cap:
            print('duration',d,'never (even A alone)')
        else:
            print('duration',d,'one / (two independent, phase)',upper(a,b,d))

print('Other permitted histories can have more remaining at the same repair time.')
for h,dates in [(60,[1,21,41,59]),(75,[1,21,41,74])]:
    for t,u in zip(dates,dates[1:]): assert 2<=u-t<=max(25,t-dates[0])+1
    due=dates[-1]+max(25,dates[-1]-dates[0])
    print('repair',h,'deaths',dates,'latest restart of command',due,'remaining',due-h)
# Q07 allows only one application generation. Two simultaneous attempts die
# in its first crash. If both always consume the allowance their dates remain equal.
print('Simultaneous first launches, latest launches together: both interrupted at the same 13 deaths.')
# A 3-hour old/wall-clock-pause delay is unconstrained unless applying the age window to eligible time.
print('After one day, two interruptions at 1 and 86401 would allow another',86401-1,'seconds under literal elapsed time.')
