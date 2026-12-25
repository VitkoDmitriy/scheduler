from scan import report
from random import Random
def hard(n,s=168):
 r=Random(s)
 for t in range(n):
    T=r.choice([15000,30000,60000,120000,1800000,3600000,3600000,3600000,86400000])
    k=r.choice([1,2,2,3,3,3]);o='XYZ'[:k]
    def fault():return r.choice([5000,6000,10000,T-3000,T//2,T//6, r.randint(1,(T-3000)//1000)*1000])
    def period():return r.choice([10000,60000, T, T+10000, T+15000, T+60000,T*2,T//2, T*3])
    def duration():return r.choice([T-100,T-100,T-100,T-5000,T*2//3,T//2])
    others='abcdef'[:r.choice([0,1,2,3,7-k,6-k])]
    names='H'+o+others
    d=r.choice([0,0,1,2,3])
    offset={c:r.choice([0,0,1, r.randint(1,T*2//1000)*1000]) for c in names}
    if d==1:offset={c:i*(T+15000)//k for i,c in enumerate(o)}
    if d==2:offset={}
    if d==3:offset={c:r.randint(1,6)*1000 for c in names}
    yield ''.join(r.sample(names,len(names))),dict(T=T,D=T-100,offset=offset,rec=r.choice(['','',o,o,'X',o[1:]]),period={c:period()for c in o},faults=[fault()for c in o],others={c:(period(),duration()+30)for c in others})
if __name__=='__main__':
 report(hard(9500),'g',125)
