from pathlib import Path
p=Path('paper67.py').read_text().split("if __name__")[0]
p=p.replace("case,order,r=300,variant=''","case,order,r=300,variant='g'").replace("rec=False):","rec=False,warm=(),period=180000,others=None,alltime=False):")
p=p.replace("180000,2030","period.get(c,180000)if isinstance(period,dict) else period,2030").replace("offsets=offset or {}","if others:specs.update(others)\n    offsets=offset or {}")
p=p.replace('n=0,gate','solo=0,credit=0,n=0,gate').replace('states=[]','states=[]; waits=[]')
p=p.replace('fixed=iter({','fixed=iter(warm or {')
p=p.replace('def allowance(j):return min(cut,max(25000,j.recent-j.first))','''def proved(j):return j.n>=2 and j.solo>=2
    def scale():return 1 if 'u' in variant else max(1,sum(proved(j)for j in s))
    def allowance(j):return min(max(25000,scale()*(T+15000)),max(25000,j.recent-j.first))
    def legal(j):return min(max(25000,len(fault)*(T+15000)),max(25000,j.recent-j.first))''')
p=p.replace('min(allowance(j),T+10000,','min(allowance(j),scale()*(T+10000),')
a=p.index('            pay=')
b=p.index('                j.crashes.add',a)
p=p[:a]+'''            group=[j for j in suspects if proved(j)] or suspects
            if 'b' in variant:group=suspects
            pay=set(j.id for j in group) if group else set(cohort)
            if len(group)>1 and group[0].run<group[1].run and '2'not in variant:pay.discard(group[0].id)
            if len(suspects)==1 and 'o'not in variant:suspects[0].solo+=1
            elif len(cohort)==1:next(iter(cohort.values())).solo+=1
            for j in cohort.values():
                if j.id not in pay:
                    j.credit+=1
                    if j.credit==4 and 'e' not in variant:pay.add(j.id)
                if j.id in pay:
                    j.credit=0;j.n+=1;j.gate=j.n>=2
            for j in cohort.values():
''' + p[b:]
p=p.replace('                    j.n+=1;j.gate=j.n>=2\n','')
p=p.replace('j.gate=False;j.n=max(0,j.n-1)if \'3\'in variant else 0','j.gate=False;j.n=j.solo=j.credit=0')
p=p.replace("j.gate)for j in s","j.gate,j.solo,j.credit)for j in s")
p=p.replace("if case=='Z' and jobs['H'].history:","if case=='Z' and not alltime and jobs['H'].history:")
p=p.replace("if j.id in fault and j.first!=None and time-down-j.wait>allowance(j) and j.due<horizon:","""if j.id in fault and j.first!=None:waits.append((time-down-j.wait,legal(j),time,j.id,scale(),j.n))
            if j.id in fault and j.first!=None and time-down-j.wait>legal(j) and j.due<horizon:""").replace("j.due,time-down-j.wait,allowance(j)","j.due,time-down-j.wait,legal(j)")
p=p.replace("states=states,jobs=jobs","states=states,jobs=jobs,waits=waits")
Path('paper68.py').write_text(p)
