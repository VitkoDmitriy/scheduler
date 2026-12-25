from cycle import check
ls=dict(a=2300,b=2500,c=2400)
print(check(ls=ls,full=True))
for v in ['g','gs','gp','gsp','ge','gu','gb','g2','gq']:
 print('variant',v,check(ls=ls,v=v,n=200))
for h in [30,300,1800,3500,3599]:
 print('victim',h,check(ls=ls,h=h))
for f in [1,3,5,6,7,10,20,30]:
 print('killer',f,check(ls=ls,f=f))
for r in [100,200,400,600,1000]:
 print('restart',r,check(ls=ls,r=r))
