from grouped import *
from collections import Counter
from math import sqrt
def loss(t,w,b,delta):
 # Anchor the last long ledger start. Reuse the entire relative wave. No new independent timing per job.
 p=2 if b==12000 else 5
 m,s=a(w,p); shift=t['pair'][int(p==5)]-w['pair'][int(p==5)]+delta
 ls=[stamp+shift for stamp,n,*_ in snap(w,p) if n[0]=='l']
 assert max(ls)==m+shift
 assert max(x+shift for u,n,x,y,*_ in s)<max(ls)
 assert max(y+shift for u,n,x,y,*_ in s[:4])<b
 assert all(b-3000<y+shift<b+3000 for u,n,x,y,*_ in s)
 # the later long consumes the last slot, so count jobs behind it
 return sum(max(x+shift,(y+shift)//3000*3000)>max(ls) for u,n,x,y,*_ in s)
donors=[t for t in full if simultaneous(t)]
for d in range(-100,101,25):
 n=0;worst=0;pair=0
 for t in groups:
    L=[loss(t,w,12000,d) for w in donors];R=[loss(t,w,27000,d) for w in donors]
    assert max(L+R)<=2
    n+=sum(l+r>=3 for l,r in product(L,R));pair+=sum(l+r>=3 for l,r in zip(L,R))
    worst+=sum(l+r>=3 for l,r in zip(sorted(L,reverse=True),sorted(R,reverse=True)))
 assert pair==0
 freq=100*n/(len(T)*len(donors)**2)
 assert abs(freq-weight*recalc(d,False)[0])<1e-8
 print(d,'combined', n,'of',len(T)*len(donors)**2, 'frequency',round(freq,6),'aligning largest losses',round(100*worst/(len(T)*len(donors)),6))
print('Zero in 35, one-sided 95 percent iid upper limit',100*(1-.05**(1/35)))
print('physical E to service noticed exit ms',Counter(x-next(i['e']for i in t['obs'][n]if i['s']==st)for t in full for idx in [2,5]for u,n,x,y,st,d in a(t,idx)[1]))
