from diagnostic import *
from itertools import product
from statistics import mean,median,pstdev
from math import sqrt
def corr(l):
 x,y=zip(*l);return (mean(i*j for i,j in l)-mean(x)*mean(y))/pstdev(x)/pstdev(y)
def summary(l):
 return tuple(round(x,2) for a in zip(*l) for x in [median(a),mean(a),pstdev(a)])+(round(corr(l),3),)
# per-phase offsets of dispatch, last long priority time and latest next admission
def parts(t,i):
    m,s=a(t,i)
    b=i*5000+2000
    early=s[0][0];off=early-b+1600
    obs=t['pair'][int(i==5)]
    return (off,m-b-off,tuple(y-m for _,_,_,y,*_ in s),obs-m+b)
p=[tuple(parts(t,i) for i in [2,5]) for t in full]
U=[(t[0][0],t[1][0])for t in p]
J=[tuple((ph[1],ph[2],ph[3])for ph in t) for t in p]
def fit(l):
 pairs=[];loss=Counter();nloss=[0,0];many=[0,0];early=[0,0]
 for u,j in l:
    pair=[];miss=[]
    for i in [0,1]:
        m=u[i]+j[i][0];g=j[i][1];pair.append(m+j[i][2])
        miss.append(sum(m<0<=m+a for a in g));early[i]+=pair[-1]<0
        nloss[i]+=miss[-1]>0;many[i]+=miss[-1]>1
    loss[tuple(miss)]+=1;pairs.append(pair)
 N=len(pairs)
 print(N,summary(pairs),'early',*[round(u/N,3) for u in early], 'losses',*[round(u/N,4)for u in nloss], 'paired',*[round(u/N,4)for u in many], 'rejection %',100*sum(v for (l,r),v in loss.items() if l+r>2)/N)
if __name__=='__main__':
 print('35 observed', summary([t['pair']for t in T]))
 print('33 observed');fit(zip(U,J))
 print('paired first,paired service');fit(product(U,J))
 print('paired first,independent service');fit(product(U,product([j[0] for j in J],[j[1] for j in J])))
 print('first covariance',summary(U))
 print('lag covariance',summary([(j[0][0],j[1][0])for j in J]))
 print('overall median end notice',S.median(x-k for t in full for i in (2,5) for b,n,x,y,k,d in a(t,i)[1]))
