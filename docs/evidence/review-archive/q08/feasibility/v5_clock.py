"""Arithmetic from the revised clock. Full allowed waits, 1 s restarts,
one culprit causing death 1 s after each launch, spare places, no pause.
Trouble advances throughout uptime, including the culprit's second of running.
Save cost and launch cost for healthy work are 50 ms each. Timeout exceeds duration.
"""
for cap in (25,900,3600,None):
    wall=1
    age=0
    deaths=[]
    while wall<86400:
        deaths.append(wall)
        wait=cap or max(25,age)
        wall+=1+wait+1
        age+=wait+1
    print(cap or 'growing',len(deaths),'first four',deaths[:4])
    for duration in (3600,10800):
        ends=[a+1+.05+duration+.05 for a,b in zip(deaths,deaths[1:]+[wall]) if a+1+.05+duration+.05<b]
        print('duration',duration,'first saved',round(ends[0],2) if ends else 'no gap')

