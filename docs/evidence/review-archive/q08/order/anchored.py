from model import *
# Keep each of 35 observed pairs of S, not just their averages. Attach a measured
# wave containing all six x times, their next n, and both long decisions relative
# to S. Decisions use priority m, NOT the date echoed in Docker's ledger.
U=[t['pair'] for t in T]
V=[tuple((-j[2],j[1],j[2]) for j in k) for k in H]
def jointly():return product(U,V)
def conditional():return product(U,product([h[0]for h in V],[h[1]for h in V]))
def recalc(d,tie):
 rows=[]
 for u in U:
    counts=[]
    for i in (0,1):
        counts.append(Counter(change(u,v[i],i,d,tie) for v in V))
    s,t=counts
    rows.append((s[2]*t[2]+s[1]*t[2]+s[2]*t[1],min(s[1]+s[2],t[1]+t[2],s[2]+t[2])))
 return sum(x for x,y in rows)*100/(len(U)*len(V)**2),sum(y for x,y in rows)*100/(len(U)*len(V))
if __name__=='__main__':
 for name,fn in [('anchored pairs and paired offsets',jointly),('anchored pairs and separately sampled offsets',conditional)]:
    print(name);fit(fn())
    for i in (0,1):
        c=Counter(x[i]for x,_ in fn())
        assert len(c)==len(set(u[i]for u in U)) and len(set(c[x]//sum(x==u[i]for u in U) for x in c))==1
    print('joint empirical timing frequencies identical:',Counter(tuple(x) for x,_ in fn())==Counter({x:k*(len(V) if fn==jointly else len(V)**2) for x,k in Counter(map(tuple,U)).items()}))
 if len(sys.argv)>1:
    print('Delta paired paired-long-tie conditional conditional-long-tie dependency-envelope')
    for d in range(-100,101,25):
        a0,a1=[evaluate(jointly(),d,z) for z in (False,True)]
        rate=lambda c:100*sum(v for k,v in c.items() if sum(k)>2)/sum(c.values())
        print(d,*[round(v,5)for v in (rate(a0),rate(a1),recalc(d,False)[0],recalc(d,True)[0],recalc(d,False)[1])])
