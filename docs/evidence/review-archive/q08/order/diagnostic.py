import json,statistics as S
from collections import Counter
T=json.load(open('sample.json'))
def snap(t,i):
 ev=sorted((k['b'],n,k['x'],k['n'],k['s'],k['d']) for n,v in t['obs'].items() for k in v if i*5000<=k['s']<(i+1)*5000)
 return ev
def a(t,i):
 ev=snap(t,i);mx=max(u for u,n,*_ in ev if n[0]=='l')
 ss=[e for e in ev if e[1][0]=='s']
 return mx,ss
full=[t for t in T if t['down']]
if __name__=='__main__':
 for i in range(1,8):
    A=[a(t,i)for t in full]
    print(i,'max long',min(m-i*5000 for m,s in A),max(m-i*5000 for m,s in A),'max reaccept',max(y-i*5000 for m,s in A for u,n,x,y,_,_ in s),'rank-invalid',sum(x>=m for m,s in A for u,n,x,y,_,_ in s),'loss by gap', Counter(max(y for u,n,x,y,_,_ in s)-m for m,s in A),'lengths',Counter(len(s) for _,s in A))
 for i in (2,5):
    print('phase',i)
    for t in full:
        m,s=a(t,i);b=i*5000+2000
        if max(y for _,_,_,y,*_ in s)>m:print(t['id'],m-b,[y-m for _,_,_,y,*_ in s][-2:])
 for t in full:
    for i in range(1,7):
        m,s=a(t,i);skip=sorted([n for u,n,x,y,_,_ in s if max(x,y//3000*3000)>m])
        nxt=sorted(set(['s'+str(j) for j in range(1,7)])-set(k[1] for k in snap(t,i+1)))
        if skip!=nxt:print('error',t['id'],i,skip,nxt)
