"""Independent arithmetic. No scheduler, observer or judge imports. Half-second ticks."""
start=[[0,12,44,94,152],[0,6,38,88,152]]
# Consider each planned timer. A crash between launch and expiry cancels that timer.
timers=sorted((s+delta,i,s) for i,delta in enumerate([2,3]) for s in start[i])
deaths=[]
for alarm,i,t in timers:
    if alarm>=150 or any(t<=d<alarm for d,_ in deaths): continue
    assert all(not d<=t<d+2 for d,_ in deaths)
    deaths.append((alarm,i))
print('kill(s), source:', [(d/2,i+1) for d,i in deaths])
assert [i for d,i in deaths]==[0,1,0,1,0,1,0]
def counted(a,b):
    return b-a-sum(max(0,min(b,t+2)-max(a,t)) for t,_ in deaths)
for i,seq in enumerate(start):
    inter=[next(t for t,_ in deaths if x<=t) for x in seq[:-1]]
    wait=[counted(t,x)/2 for t,x in zip(inter,seq[1:])]
    limits=[min(2*(3600+15),max(25,counted(inter[0],t)/2)) for t in inter]
    print(i+1,'interrupted at',[d/2 for d in inter],'wait',wait,'limit',limits)
    assert all(w<=b for w,b in zip(wait,limits))
    assert all(b>a for a,b in zip(inter,seq[1:]))
# Construct an outside witness for the three healthy command lengths. Independent of record generation.
# 1 s restart. Greedy Q03 at readiness, 20 ms to launch and 40 ms to persist.
for name,p,d in [('fast',2000,200),('medium',6000,2000),('long',30000,10000)]:
    t=0; saved={}; kills=[int(a*500) for a,_ in deaths]
    def up(t):
        return next((a+1000 for a in kills if a<=t<a+1000),t)
    while t<75000:
        t=up(t); due=t//p*p
        while True:
            end=t+20+d
            stop=next((a for a in kills if t<a<=end+40),None)
            if stop is None: break
            t=stop+1000
        saved[due]=end+40
        t=max(due+p,end+40)
    count=[i for i in range(0,75000,p) if i>=40000 and i+d<=74000]
    assert all(saved.get(i,75001)<75000 for i in count)
    worst=max(et-i for i,et in saved.items() if i+d+30000<=75000)
    assert worst<=30000+d
    print(name,'steady due',[i//1000 for i in count],'all saved by 75, max delay among enforceable deadlines',worst/1000,'s')
