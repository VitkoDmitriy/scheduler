from cycle import check
from itertools import product, permutations
from paper68 import short
for v in ['gs','gp','gq','gb','ge','gu']:
 short(v)
for v in ['gs','gp','gb']:
 fix=lost=other=0
 for f,dt,r in product([5,6,10,20,30], [(2300,2400,2500),(1900,2200,2400),(2100,2400,3300),(1810,1920,2040),(2500,3000,3100)], [300]):
    for l in permutations(dt):
     q=dict(ls=dict(zip('abc',l)),r=r,n=135,f=f)
     a=check(**q)
     b=check(**q,v=v)
     if a[0]=='saved' and b[0]=='repeat':
        if lost==0:print('regression',v,q,a,b,flush=True)
        lost+=1
     elif a[0]=='repeat' and b[0]=='saved':
        if fix==0:print('improvement',v,q,a,b,flush=True)
        fix+=1
     elif 'unknown' in [a,b]:other+=1
 print('total',v,fix,lost,other)
