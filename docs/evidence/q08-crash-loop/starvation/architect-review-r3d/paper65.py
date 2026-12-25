"""Q08 review. Integer wall milliseconds, no checker code. X,Y faults. H=long, M=medium, L=fast."""
from itertools import permutations
from types import SimpleNamespace
def calc(case,order,r=300,variant='',fault=1000):
    horizon={'A':60,'B':75,'C':62,'D':60,'F':60,'Z':7*86400}[case]*1000
    cut=35000 if case=='F' else 3615000
    specs=dict(X=(4000,1530)if case=='F' else (3000,2030),Y=(3000,2030),L=(2000,230),M=(6000,2030),H=(30000,10030))
    if case=='C':specs={c:(3000,9030 if c in 'UV' else 530)for c in order}
    if case=='Z':specs={'X':(180000,60030),'H':(4000000,3595030)}
    jobs={i:SimpleNamespace(period=specs[i][0],length=specs[i][1],due=None,last=-1,rank=0,run=None,index=0,
         n=0,gate=False,first=None,recent=0,hold=0,yield_at=0,duration=0,history={},decisions=[],launched=[],wait=0)
        for i in order}
    s=list(jobs.values()); time=0; down=0; deaths=[]; fail=[]; records=[]
    fixed=iter({'C':range(5000,40000,5000),'D':(1000,5000,9000)}.get(case,()))
    forever=10**14; nxt=next(fixed,forever)
    def allowance(j):return min(cut,max(25000,j.recent-j.first))
    def delay(j,crash=False):
        if j.n<3:return 0
        z=min(allowance(j)-5000,5000<<min(20,j.n-3))
        if z>=10000 and 's' not in variant:
            z=max((k.hold-time for k in s if (not crash or k not in cohort) and time+10000<k.hold<time+z),default=z)
        return z
    while time <= horizon+(0 if case in 'ZCD' else 90000):
        # Resolve a death before a save at equal time
        died=nxt==time
        if died:nxt=next(fixed,forever)
        for k,j in jobs.items():
            if k in 'XY' and j.run!=None and time<horizon and time-j.run==(fault if k=='X' else 1500) and (case!='F' or j.index==1):died=True
        if died:
            deaths.append(time)
            cohort=[k for k in s if k.run!=None]
            for j in s:
                if j.run is None:continue
                j.rank=j.run;j.duration=time-j.run;j.run=None
                j.n+=1;j.gate=j.n>=2
                if j.first is None:j.first=time-down
                j.recent=time-down
                j.wait=time-down;j.yield_at=time+r+allowance(j)-500
                j.hold=time+r+delay(j,True)
                if case=='Z':records.append((time,j.n,j.duration,j.hold-time-r,j.yield_at-time-r))
            time+=r;down+=r
        for j in s:
            if j.run!=None and time-j.run==j.length:
                j.history[j.due]=time;j.due=None;j.run=None
                if j.index==1:
                    j.gate=False;j.n=max(0,j.n-1)
                    if j.first!=None and time-down-j.recent>=cut:j.n=0;j.first=None
                elif j.first!=None and 'p' not in variant and j.n>=4:
                    j.hold=time+delay(j)
                if 'i'in variant:j.gate=False
            d=time//j.period*j.period
            if j.due==None and d>j.last:
                j.due=j.last=d;j.rank=max(d,max(j.history.values(),default=0));j.index=0
                j.decisions.append(d);j.wait=time-down
                if j.first!=None:
                    j.yield_at=j.rank+min(cut,max(25000,time-down-j.first))-500
        available=[k for k,j in jobs.items() if j.run==None and j.due!=None and time>=j.hold]
        prob=[k for k in available if jobs[k].gate]
        if prob and not any(j.run!=None and j.gate for j in s):
            key=lambda j:(j.rank,)if 'q' in variant else (j.duration,j.yield_at,-j.n,j.rank)
            prob.remove(min(prob,key=lambda k:key(jobs[k])))
        seats=(2 if case=='C'else 8)-sum(j.run!=None for j in s)
        for k in sorted([k for k in available if k not in prob or time>=jobs[k].yield_at],key=lambda k:jobs[k].rank)[:seats]:
            j=jobs[k];j.run=time;j.index+=1;j.launched.append((j.due,time))
            if k in 'XY' and j.first!=None and time-down-j.wait>allowance(j) and j.due<horizon:
                fail.append((k,'wait',j.due,time-down-j.wait,allowance(j)))
        if time>=horizon and all(j.due==None or j.due>=horizon for k,j in jobs.items()if k in 'XY'):break
        future=[nxt]
        for k,j in jobs.items():
            if j.run!=None:
                future.append(j.run+j.length)
                if k in 'XY' and (case!='F' or j.index==1):
                    kill=j.run+(fault if k=='X' else 1500)
                    if kill<horizon:future.append(kill)
            elif j.due==None:future.append(j.last+j.period)
            else:future.extend([j.hold,j.yield_at])
        time=min(x for x in future if x>time)
    def saved(k,d):return jobs[k].history.get(d,forever)
    def quota(k,a,b,end,n,row=True):
        seen=[saved(k,d)<=end for d in range(a,b+1,jobs[k].period)]
        if sum(seen)<n or (row and any(not x and not y for x,y in zip(seen,seen[1:]))):fail.append((k,'count',a,b,sum(seen)))
    if case=='Z':
        return len([d for d in deaths if d<=86400000]),saved('H',0),len(jobs['H'].launched),records[-6:],jobs['H'].launched[-3:],fail
    if case=='C':
        counts=[sum(t<=40000 for t in jobs[i].history.values())for i in 'abcdef']
        if min(counts)<6 or sum(v>=7 for v in counts)<4 or max(saved('U',0),saved('V',0))>59000:fail.append('C')
        return fail,counts,saved('U',0),saved('V',0)
    for k in 'LMH':
        j=jobs[k]
        for d in j.decisions:
            limit=max(d,9000 if case=='D' else 0)+j.length-30+(30000 if case=='B' else 25000 if case=='F' and k=='H' and not d else 15000)
            if limit<=horizon and saved(k,d)>limit:fail.append((k,'late',d,saved(k,d),limit))
    if case=='A':
        for k,start,stop,n in [('L',26000,38000,10),('M',30000,36000,4)]:
            quota(k,0,39000,40000,n,False);quota(k,start,stop,40000,(stop-start)//jobs[k].period,False)
            p=[0]+[t for t in jobs[k].history.values()if t<=40000]+[40000]
            if max(y-x for x,y in zip(p,p[1:]))>25000:fail.append('gap')
    quota('L',40000 if case=='B' else 26000,horizon-1200,horizon,17 if case=='D'else 14)
    quota('M',42000 if case=='B' else 30000,horizon-3000,horizon,5 if case in 'BD' else 4)
    for k,j in jobs.items():
        if k in 'XY':
            for d in j.decisions:
                if d<horizon and saved(k,d)-max([t for q,t in j.launched if q==d]or[0])>5000:fail.append((k,'settle',d))
            if len(set(d for d,t in j.launched if any(t<kill<t+j.length for kill in deaths)))<(2 if case=='F'else 1):fail.append('interruptions')
    return fail,len(deaths),[saved('M',0),saved('H',0),saved('H',30000)],deaths,jobs.get('X',jobs['M']).launched
if __name__=='__main__':
    for v in ('','s','sp','spq','spi','spiq'):
        print('omit',v)
        for case,names in [('A','XMH'),('B','XYMH'),('F','XMH'),('D','MH'),('C','UVabcdef')]:
            orders=[names[n:]+names[:n] for n in range(8)] if case=='C' else [''.join(w)+'L'for w in permutations(names)]
            samples=[calc(case,o,variant=v)for o in orders]
            wrong=[(o,s[0])for s,o in zip(samples,orders) if s[0]]
            print(case,len(samples),len(wrong),wrong[:1], 'min/max',*( [(min(q[1]for q in samples),max(q[1]for q in samples))] + [(min(q[2][i] for q in samples),max(q[2][i]for q in samples))for i in range(3)] if case!='C' else [samples[0]]))
    for case in ['A','B','F']:
        names='XYMH' if case=='B'else 'XMH'
        for order in [names+'L','H'+names[:-1]+'L']:
            print(case,order,calc(case,order))
    for r in (300,660,1000):
        print('A r',r,calc('A','HXML',r))
    for f in (1000,4000,4500,4600,5000,6000):
        print('Z',f,calc('Z','XH',fault=f))
