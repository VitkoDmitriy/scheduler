import anchored as z
from anchored import *
def separation(t,b):
    a=sorted(i['s'] for n,ll in t['obs'].items() if n[0]=='l' for i in ll if b-2000<=i['s']<b+2500)
    assert len(a)==2
    return a[1]-a[0]
def simultaneous(t):
    return max(separation(t,b) for b in (12000,27000))<10
groups=[t for t in T if simultaneous(t)]
assert all(t['pair'][1]>500 and separation(t,27000)>1000 for t in T if not simultaneous(t))
sets=[j for t,j in zip(full,V) if simultaneous(t)]
z.U=[t['pair'] for t in groups]
z.V=sets
weight=len(groups)/len(T)
def run():
 print(len(groups),'paired positions;',len(sets),'paired offsets;', len(T)-len(groups),'serial seconds with no second loss. No losses inferred for the serial first moments in this statistic.')
 print('Timing fit all 35:')
 print(summary([t['pair'] for t in groups]+[t['pair'] for t in T if not simultaneous(t)]))
 print('Eligible simultaneous pairs only:')
 fit(conditional())
 assert len(groups)==32 and len(sets)==31
 for i in range(2):
    print('waves with late next acceptance >1 ms and typical lag',sum(max(s[i][1])>1 for s in sets),Counter(max(s[i][1]) for s in sets))
 if len(sys.argv)==1:return
 print('Delta paired paired-long-tie conditional conditional-long-tie marginal-dependence-envelope. All percentages for 35 runs.')
 for d in range(-100,101,25):
    a0,a1=[evaluate(jointly(),d,tie) for tie in (False,True)]
    rate=lambda c:100*sum(v for k,v in c.items() if sum(k)>2)/sum(c.values())
    print(d,*[round(weight*v,5) for v in (rate(a0),rate(a1),recalc(d,False)[0],recalc(d,True)[0],recalc(d,False)[1])])
if __name__=='__main__': run()
