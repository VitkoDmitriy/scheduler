"""Empirical paired traces, sensitivity only. All times in seconds relative to first due."""
import math,statistics,csv,sys,json
from pathlib import Path
from collections import Counter
from statistics import mean
short=['short'+str(j) for j in range(1,7)]
long=['long1','long2']
def cp(k,n):
    l,r=0.,1.
    for j in range(70):
        p=(l+r)/2
        if sum(math.comb(n,i)*p**i*(1-p)**(n-i) for i in range(k+1))>.05:l=p
        else:r=p
    return r
def J(n,tr):
    cutoff=n+2
    h=tr['history'];z=tr['anchor']*1000
    rel=lambda x:(x-z)/1000
    t,up,_=tr['outages'][n//5-1]; re=up-t
    L=[next(rel(a['begun']) for a in h[s]['attempts'] if rel(a['begun'])>=n) for s in long]
    pairs=[]
    for s in short:
        act=next(i for i in h[s]['attempts'] if rel(i['begun'])>=n)
        nxt=next(i for i in h[s]['occurrences'] if i['due']>act['due'])
        pairs.append((rel(act['begun']),rel(act['ended']),rel(nxt['accepted']),rel(nxt['due']),s,rel(act['due'])))
    pairs.sort()
    assert max(x[0] for x in pairs)<n+5 and max(x[5] for x in pairs)<=n-4
    mx=max(L)
    missed=sorted(s for _,e,a,d,s,q in pairs if max(e,d)>mx)
    observed=sorted(s for s in short if not any(n+5<=rel(i['begun'])<n+10 for i in h[s]['attempts']))
    assert missed==observed,(n,missed,observed)
    # A substituted continuous restart duration u shifts all events by u-re.
    # If the last long starts before cutoff and the next acceptance is on/after cutoff, this short loses.
    # All the corresponding command ends are strictly before max(L) here.
    assert all(x[1]<mx for x in pairs)
    assert all(cutoff-3<x[2]+.16-re and x[2]+.23-re<cutoff+3 for x in pairs)
    low=sorted([max(.16,re+cutoff-x[2]) for x in pairs])
    hi=min(.23,re+cutoff-mx)
    p1,p2,p3=[max(0,hi-v)/.07 for v in low[:3]]
    assert p3==0
    return [len(observed),re,t-n,mx-n,abs(L[0]-L[1]),abs(pairs[-1][1]-pairs[-2][1]),abs(pairs[-1][2]-pairs[-2][2]),max(x[2] for x in pairs)-mx,p1,p2]
def read(group,rows,out):
    by={10:[],25:[]}
    for label,path in rows:
        r=json.load(open(path))
        for n in by:
            xs=J(n,r)
            by[n].append(xs)
            print(group,label,n,*xs,sep='\t',file=out)
    flat=by[10]+by[25]
    print(group,'loss events by size',Counter(x[0] for x in flat))
    for i,name in [(1,'restart'),(2,'Docker return offset'),(3,'long max'),(4,'long delta'),(5,'last two ends delta'),(6,'last two accepts delta'),(7,'last accept - max long')]:
        vs=[x[i] for x in flat]
        print(name,'min/median/max ms',*[round(1000*op(vs),3) for op in [min,statistics.median,max]],'within 1 ms',sum(v<=.0010001 for v in vs))
    (a,b),(c,d)=[(mean(x[-2] for x in by[n]),mean(x[-1] for x in by[n])) for n in by]
    print('resampled p[>=1,2] at 12,27',a,b,c,d)
    print('if independent and disjoint two plus one or more:',b*c+(a-b)*d,'upper assuming iid pooling',((a+c)/2)**2)
    print('if independent within same observed run, paired times',mean(x[-1]*y[-2]+(x[-2]-x[-1])*y[-1] for x,y in zip(by[10],by[25])))
    return flat
def main():
    earlier=Path(sys.argv[1]);orig=[(s,earlier/'original'/(s+'.json')) for s in ('C','C-repeat1')]
    def new(d):return [(f.parent.name,f) for f in sorted((d/'observations').glob('C-repeat[0-9]*/out.jsonl')) if (f.parent/'metadata.json').exists()]
    orig+=new(earlier)
    runs=new(Path('.'))
    assert len(orig)==12 and len(runs)==10
    with open('paired-traces.tsv','w') as out:
        print('cohort run epoch missed restart offset later_long long_delta end_delta accept_delta span p_loss p_pair'.replace(' ','\t'),file=out)
        old=read('original',orig,out)
        fresh=read('prospective',runs,out)
        both=read('pooled',orig+runs,out)
    print('P at least one two-loss tuple /12 if p=147/200000',1-(1-147/200000)**12)
    print('conditional iid binary moments incidence^2 and one sided 95% squared')
    for flat in (old,fresh,both):
        k=sum(x[0]>0 for x in flat); n=len(flat)
        print(k,n,(k/n)**2,cp(k,n),cp(k,n)**2,'zero actual rejections 95% upper',cp(0,n//2))
    print('zero rejected needed',math.ceil(math.log(.05)/math.log(.995)))
    for n in [12000,200000]:print(n,cp(0,n))
    print('example matching measured timing scale at both boundaries, in ms')
    # launch short pairs 520 ms apart, release the places 520 ms later.
    # long before next acceptance by 52ms twice. each rank belongs to two short schedules.
    age=dict(L=20,X=0,Y=0,Z=0)
    counts=Counter()
    for t in range(5000,40000,5000):
        b=t+430
        launches=[]
        for n in sorted(age,key=lambda k:(age[k],k)):
            launches.append((n,age[n],b))
            if n=='L':
                age[n]=b
                break
            e=b+508
            accept=b+520+(52 if t in (10000,25000) and b==t+1470 else 0)
            age[n]=max(e,accept//3000*3000)
            counts[n]+=1
            b+=520
        print(t,launches)
    assert sorted(counts.values())==[6,6,7]
    print(counts)
if __name__=='__main__':main()

