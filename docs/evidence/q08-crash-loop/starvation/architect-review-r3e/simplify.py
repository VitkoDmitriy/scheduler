from cycle import check
from random import Random
def patterns():
 r=Random(6800)
 for i in range(3000):
    m=r.choice([2,3,3,4]);k=r.choice([1,1,2,3])
    names='abcd'[:m]; order=names+'XYZ'[:k]+'H'
    yield dict(o=order,ls={c:r.randint(1500,3590)for c in names},p=1200,r=300,n=160,f=r.choice([5,6,10,12,20,30,60,100,300]))
count={}
for i,q in enumerate(patterns(),1):
    b=check(**q,v='gs')
    a=check(**q)
    pair=(a[0]if type(a)==tuple else a,b[0]if type(b)==tuple else b)
    count[pair]=count.get(pair,0)+1
    if pair==('saved','repeat'):
        print('loss',i,q,a,b);break
print(count)
