"""Independent paper65 calendar with integer milliseconds. No processes, external packages or I/O."""
from itertools import permutations,combinations
from types import SimpleNamespace as Job
inf=10**15
def calc(case,order,r=300,variant='g',faults=None,D=3595000,T=3600000,offset=None,limit=80,align='prior',rec=False,warm=(),period=180000,others=None,alltime=False,as_n2=True):
    if case=='F':T=20000
    horizon={'A':60,'B':75,'C':62,'D':60,'F':60,'Z':10**10}[case]*1000
    cut=max(T+15000,25000)
    specs=dict(X=(4000,1530)if case=='F' else (3000,2030),Y=(3000,2030),L=(2000,230),M=(6000,2030),H=(30000,10030))
    if case=='C':specs={c:(3000,9030 if c in 'UV'else 530)for c in order}
    if case=='Z':specs={c:((period.get(c,180000)if isinstance(period,dict) else period,2030) if c!='H' else (T+60000,D+30))for c in order}
    if others:specs.update(others)
    offsets=offset or {}
    fault=({k:t for k,t in zip('XYZ',faults)} if faults else {k:t for k,t in zip('XY',[1000,1500]) if k in order})
    if as_n2 and case=='Z':
        for k,f in fault.items():specs[k]=(specs[k][0],f+2030)
    jobs={i:Job(id=i,period=specs[i][0],length=specs[i][1],due=None,last=-1,rank=0,run=None,index=0,
         solo=0,credit=0,n=0,gate=False,first=None,recent=0,hold=0,yield_at=0,duration=0,history={},decisions=[],launched=[],wait=0,
         finish=inf,expires=inf,nextdue=offsets.get(i,0),off=offsets.get(i,0),crashes=set()) for i in order}
    s=list(jobs.values()); time=down=0; deaths=[]; fail=[]; records=[]; states=[]; waits=[]
    fixed=iter(warm or {'C':range(5000,40000,5000),'D':(1000,5000,9000)}.get(case,()))
    nxt=next(fixed,inf)
    def proved(j):return j.n>=2 and j.solo>=(1 if 'l'in variant else 2)
    def scale():return 1 if 'u' in variant else max(1,sum(proved(j)for j in s))
    def allowance(j):return min((max(25000,scale()*(T+10000))+5000 if as_n2 else max(25000,scale()*(T+15000))),max(25000,j.recent-j.first))
    def legal(j):return min(max(25000,len(fault)*(T+15000)),max(25000,j.recent-j.first))
    def delay(j,at,exclude):
        if j.n<3:return 0
        z=min(allowance(j),scale()*(T+10000),5000<<min(20,j.n-3))
        if z>=10000 and align in ('prior','both') and 's' not in variant:
            z=max((k.hold-at for k in s if k.id not in exclude and at+10000<k.hold<at+z),default=z)
        return z
    while time<=horizon+(0 if case in 'ZCD' else 90000):
        triggers=''.join(j.id for j in s if j.expires==time)
        died=nxt==time or triggers
        if nxt==time:nxt=next(fixed,inf)
        if died:
            deaths.append(time);cohort={j.id:j for j in s if j.run!=None}
            suspects=sorted([j for j in cohort.values()if j.gate],key=lambda j:j.run)
            group=[j for j in suspects if proved(j)] or suspects
            if 'b' in variant:group=suspects
            pay=set(j.id for j in group) if group else set(cohort)
            if len(group)>1 and group[0].run<group[1].run and '2'not in variant:pay.discard(group[0].id)
            if len(suspects)==1 and 'o'not in variant:suspects[0].solo+=1
            elif len(cohort)==1:next(iter(cohort.values())).solo+=1
            for j in cohort.values():
                if j.id not in pay:
                    j.credit+=1
                    if j.credit==4 and 'e' not in variant:pay.add(j.id)
                if not as_n2 and j.id in pay:
                    j.credit=0;j.n+=1;j.gate=j.n>=2
            for j in cohort.values():
                j.crashes.add(j.due);j.rank=j.run;j.duration=time-j.run;j.run=None;j.finish=j.expires=inf
                if j.first is None:j.first=time-down
                j.recent=time-down;j.wait=time-down
                if j.id in pay:
                    if as_n2:j.credit=0;j.n+=1;j.gate=j.n>=2
                    j.yield_at=time+r+allowance(j)-500
                    j.hold=time+r+min(allowance(j)-5000,delay(j,time+r,cohort))
                else:
                    j.hold=time+r;j.yield_at=time+r if 'g' not in variant else time+r+allowance(j)-500
            if align in ('group','both') and 's'not in variant:
                small=min((j.hold for j in cohort.values() if j.hold>=time+r+10000),default=inf)
                for j in cohort.values():j.hold=min(j.hold,small)
            records.append((time,triggers,''.join(k for k in order if k in pay),{j.id:(j.duration if j.id in cohort else None,j.n,max(0,j.hold-time-r),max(0,j.yield_at-time-r)) for j in s}))
            # restart information for proving a cycle with only permanent faults while H is unfinished.
            if case=='Z':
                states.append(tuple((j.n,j.duration,max(0,j.hold-time-r),max(0,j.yield_at-time-r),time+r-j.rank,
                    None if j.first is None else allowance(j),j.gate,j.solo,j.credit)for j in s))
                if len(deaths)>=limit:break
            time+=r;down+=r
        for j in s:
            if j.finish==time:
                j.history[j.due]=time;j.due=None;j.run=None;j.finish=j.expires=inf
                if j.index==1:
                    j.gate=False;j.n=j.solo=j.credit=0
                    if j.first!=None and time-down-j.recent>=cut:j.n=0;j.first=None
                elif j.first!=None and 'p'not in variant and j.n>=4:
                    j.hold=time+delay(j,time,{j.id})
                if 'i'in variant:j.gate=False
            if j.due==None and j.nextdue<=time:
                d=j.off+((time-j.off)//j.period)*j.period
                j.due=j.last=d;j.rank=max(d,max(j.history.values(),default=0));j.index=0
                j.nextdue=d+j.period;j.decisions.append(d);j.wait=time-down-max(0,time-j.rank) if not died else time-down
                if j.first!=None:
                    j.yield_at=j.rank+allowance(j)-500
                    j.hold=min(j.hold,j.rank+allowance(j)-5000)
        if case=='Z' and not alltime and jobs['H'].history:break
        available=[j for j in s if j.run==None and j.due!=None and time>=j.hold]
        prob=[j for j in available if j.gate]
        if prob and not any(j.run!=None and j.gate for j in s):
            key=lambda j:(j.rank,)if 'q' in variant else (round(j.duration,-1) if as_n2 else j.duration,j.yield_at,-j.n,j.rank)
            prob.remove(min(prob,key=key))
        seats=(2 if case=='C'else 8)-sum(j.run!=None for j in s)
        for j in sorted([j for j in available if j not in prob or time>=j.yield_at],key=lambda j:j.rank)[:seats]:
            j.run=time;j.index+=1;j.launched.append((j.due,time));j.finish=time+j.length
            if j.id in fault and (not ((j.id in rec if isinstance(rec,str) else rec) or case=='F') or j.index==1):
                if time+fault[j.id]<horizon:
                    j.expires=time+fault[j.id]
                    if case=='Z':j.finish=inf
            if j.id in fault and j.first!=None:waits.append((time-down-j.wait,legal(j),time,j.id,scale(),j.n))
            if j.id in fault and j.first!=None and time-down-j.wait>legal(j) and j.due<horizon:
                fail.append((j.id,'wait',j.due,time-down-j.wait,legal(j)))
        if time>=horizon and all(j.due==None or j.due>=horizon for k,j in jobs.items()if k in fault):break
        future=[nxt]
        for j in s:
            if j.run!=None:future.extend([j.finish,j.expires])
            elif j.due==None:future.append(j.nextdue)
            else:future.extend([j.hold,j.yield_at])
        time=min(x for x in future if x>time)
    def saved(k,d):return jobs[k].history.get(d,inf)
    def quota(k,a,b,end,n,row=True):
        seen=[saved(k,d)<=end for d in range(a,b+1,jobs[k].period)]
        if sum(seen)<n or (row and any(not x and not y for x,y in zip(seen,seen[1:]))):fail.append((k,'count',a,b,sum(seen)))
    ans=Job(fail=fail,saves={k:j.history for k,j in jobs.items()},deaths=deaths,trace=records,states=states,jobs=jobs,waits=waits)
    if case=='Z':return ans
    if case=='C':
        ans.counts=[sum(t<=40000 for t in jobs[i].history.values())for i in 'abcdef']
        if min(ans.counts)<6 or sum(c>=7 for c in ans.counts)<4 or max(saved('U',0),saved('V',0))>59000:fail.append('C')
        return ans
    for k in 'LMH':
        j=jobs[k]
        for d in j.decisions:
            deadline=max(d,9000 if case=='D' else 0)+j.length-30+(30000 if case=='B' else 25000 if case=='F' and k=='H' and not d else 15000)
            if deadline<=horizon and saved(k,d)>deadline:fail.append((k,'late',d,saved(k,d),deadline))
    if case=='A':
        for k,start,stop,n in [('L',26000,38000,10),('M',30000,36000,4)]:
            quota(k,0,39000,40000,n,False);quota(k,start,stop,40000,(stop-start)//jobs[k].period,False)
            p=[0]+[t for t in jobs[k].history.values()if t<=40000]+[40000]
            if max(y-x for x,y in zip(p,p[1:]))>25000:fail.append('gap')
    quota('L',40000 if case=='B' else 26000,horizon-1200,horizon,17 if case=='D'else 14)
    quota('M',42000 if case=='B' else 30000,horizon-3000, horizon,5 if case in 'BD' else 4)
    for k in fault:
        j=jobs[k]
        for d in j.decisions:
            if d<horizon and saved(k,d)-max([t for q,t in j.launched if q==d]or[0])>5000:fail.append((k,'settle',d))
        if len(j.crashes)<(2 if case=='F'else 1):fail.append('interruptions')
    return ans

def short(variant='',align='prior',r=300):
    for case,names in [('A','XLMH'),('B','XYLMH'),('F','XLMH'),('D','LMH'),('C','UVabcdef')]:
        if case=='C':
            # preserve order of identical shorts and identical longs, all 40320 orders modulo those symmetries
            orders=[''.join('UV'[ix.index(i)] if i in ix else 'abcdef'[i-sum(x<i for x in ix)]for i in range(8))for ix in combinations(range(8),2)]
        else:orders=[''.join(w)for w in permutations(names)]
        samples=[calc(case,o,variant=variant,align=align,r=r)for o in orders]
        wrong=[(o,s.fail)for s,o in zip(samples,orders) if s.fail]
        if case!='C':values=[[s.saves[k].get(d,inf) for s in samples]for k,d in [('M',0),('H',0),('H',30000)]]
        else:values=[[min(s.counts)for s in samples],[sum(x>=7 for x in s.counts)for s in samples],[max(s.saves[k].get(0,inf)for k in 'UV') for s in samples]]
        print(align,variant or 'base',case,r,len(samples),len(wrong),wrong[:1],(min(len(q.deaths)for q in samples),max(len(q.deaths)for q in samples)),[(min(v),max(v))for v in values])
