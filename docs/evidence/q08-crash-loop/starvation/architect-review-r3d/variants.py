from paper67 import calc
from itertools import combinations
samples=[
 ('XYH',(600,5),(0,1807.5),3595,False),
 ('XYZH',(30,30,30),(0,0,0),3595,False),
 ('XYZH',(60,600,600),(0,1205,2410),2600,False),
 ('XYH',(600,600),(0,1807.5),3595,False),
 ('XYZH',(5,6,6),(0,1205,2410),3595,False),
 ('XYZH',(6,6,6),(0,1205,2410),3595,False),
 ('XH',(6,),(0,),3595,False),
 ('XH',(60,),(0,),3595,True)]
variants=['g','gp','gs','gsp','g2','g123sp','']
def evaluate(o,f,off,d,rec,v):
 a=calc('Z',o,variant=v,faults=[i*1000 for i in f],offset={k:round(x*1000)for k,x in zip(o,off)},D=d*1000,rec=rec,limit=90)
 t=a.saves['H'].get(0,0)/1000
 return (t or '-')
print('order, delay, offset, D, recurring',variants)
for params in samples:print(*params,[evaluate(*params,v)for v in variants])
for v in ('gp','gs','g2','g3'):
 for mode in (False,True):
  diff=[]
  for o in ('XYH','XYZH'):
   for f in (5,6,15,30,60,120,300,600):
    for d in (1800,3000,3595):
     off=[3615*i/(len(o)-1)for i in range(len(o)-1)]
     pars=(o,(f,)*(len(o)-1),off,d,mode)
     t=evaluate(*pars,'g');u=evaluate(*pars,v)
     if (t=='-')!=(u=='-'):diff.append((o,f,d,t,u))
  print(v,mode,len(diff),'lost',sum(u=='-'for *_,t,u in diff),'gained',sum(t=='-'for *_,t,u in diff),diff[:5])
