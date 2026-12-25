from fit import *
import math,sys
# Keep the pair of first-ledger-start times from one run. Use first S instead of service begun
# for this splice so the two ledger-only runs can inform startup and be used as a check.
def startup(t):
 return tuple(min(k['s'] for n,ll in t['obs'].items() if n.startswith('s') for k in ll if i*5000<=k['s']<(i+1)*5000)-i*5000-400 for i in (2,5))
def block(t,i):
 m,ss=a(t,i);phase=0 if i==2 else 1
 dd=m-i*5000-2000
 return (dd-startup(t)[phase],tuple(y-m for _,_,_,y,*_ in ss),t['pair'][phase]-dd)
A=[startup(t) for t in T]; H=[(block(t,2),block(t,5))for t in full]
# A missing turn occurs only if last long has earlier priority than an eligible short,
# including its last observed exit. The priority is based on begun, not S.
# Exact ties get a separate sensitivity check.
def change(u,h,i,d,tie=False):
 off=u[i]+h[0]+d
 assert -1000<off<1000 and max(h[1])+off<1000
 return sum(1 for gap in h[1] if off+gap>=0 and (off<0 or (tie and off==0)))
def evaluate(g,d,tie=False):
 ans=Counter()
 for u,(j,k) in g:
    l,r=change(u,j,0,d,tie),change(u,k,1,d,tie)
    ans[l,r]+=1
 return ans
def line(label,gen):
 print(label)
 print('delta trials zero one two min6_pct combined_pct')
 for d in [-100,-75,-50,-25,0,25,50,75,100]:
    c=evaluate(gen(),d);N=sum(c.values()); assert max(max(k) for k in c)<=2
    sm=sum(v for (l,r),v in c.items() if l>0 and r>0)
    # A short that loses at 12 catches up first in the 20-second round, ahead of all
    # who ran at 15. It remains ahead in the 25-second round and cannot lose at 27.
    # Thus losers in the two rounds are disjoint. Checked independently in checkrank.py.
    anyloss=N-c[0,0]
    print(d,N,N-anyloss,anyloss-sm,sm,0,round(100*sum(v for (l,r),v in c.items() if l+r>2)/N,5))
def resample():return product(A,product([h[0]for h in H],[h[1]for h in H]))
def paired():return product(A,H)
def trace():return zip([startup(t)for t in full],H)
if __name__=='__main__':
 print('calibration on existing 35, paired trigger offsets')
 print(summary([t['pair']for t in T]))
 for name,gen in [('paired',paired),('conditional',resample),('trace',trace)]:
    print(name);fit(gen())
    print('loss counts',evaluate(gen(),0))
 print('direct first/second turn shared lag >1 ms', [sum(max(h[i][1])>1 for h in H)for i in range(2)])
 if len(sys.argv)>1:
    for name,gen in [('conditional',resample),('paired',paired),('trace',trace)]:
        line(name,gen)
