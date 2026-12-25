"""Concrete separated calendars with the fixed waiting limits in longterm.txt.
This checks one reported worst for each constant, with all launches physically possible."""
import itertools
for w,d,phase in ((25,10,10.5),(900,600,299.5),(3600,600,600.5)):
    series=sorted((start+i*(w+f),start+i*(w+f)+f)
                  for start,f in ((0,1),(phase,1.5)) for i in range(1000))
    t=d+.02
    prev=-1
    kills=0
    for start,death in series:
        if death>t: break
        assert start>=prev+1
        prev=death
        t=death+1.02+d
        kills+=1
    assert t<series[-1][0]
    print('limit',w,'D',d,'phase',phase,'crashes',kills,'end',round(t,2),'minutes',round(t/60,3),'hours',round(t/3600,4))
