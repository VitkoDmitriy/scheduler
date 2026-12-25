"""Independent nonoverlapping examples. The second culprit first becomes due later.
A crash interrupts every command still running. Each culprit uses its full allowance.
A healthy command starts 1.01 s after any death. Saving takes 0.01 s.
Require every new culprit launch at least one second after any previous crash.
"""
def events(offset,f):
    launch=offset
    while launch<500000:
        yield (launch,launch+f)
        launch=launch+f+max(25,launch-offset)

for d,offset in [(600,1460),(3600,10510),(10800,24620),(86400,196990)]:
    end=d+.02
    hits=[]
    previous=-1
    for start,kill in sorted(list(events(0,1))+list(events(offset,1.5))):
        if kill>end: break
        assert start>=previous+1,(start,previous)
        previous=kill
        hits.append(kill)
        end=kill+1.01+d+.01
    print('D',d,'second due',offset,'last interruptions',hits[-10:],'end',end,'hours',round(end/3600,4))
