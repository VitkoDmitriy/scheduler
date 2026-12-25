from grouped import *
base=evaluate(conditional(),0)
print("shift zero, paired strata",base)
print('conditional pair rate, full denominator treating serial as no losses',100*weight*sum(v for k,v in base.items() if sum(k)==2)/sum(base.values()))
print('serial first observed',[t['pair']for t in T if not simultaneous(t)])
grid=[(f,*[x*weight for x in z.recalc(-f,False)])for f in range(101)]
print('integer grid peak',*[max((t[i],t[0])for t in grid)for i in (1,2)])
print('rates',grid[0],grid[90])
print('matched donors',evaluate(jointly(),-90))
for i in (2,5):
 ll=[a(t,i) for t in full]
 near=[sorted((x,y)for _,_,x,y,*rest in ev)[-2:]for _,ev in ll]
 print(i,'last two short exits separate by <=2 ms',sum(q[1][0]-q[0][0]<=2 for q in near),len(ll),'their next decisions <=2ms apart',sum(abs(q[1][1]-q[0][1])<=2 for q in near))
print('scheduling priority predictions against actual next-round absence')
n=0; errors=[]
for t in full:
 for i in range(1,7):
    m,ss=a(t,i)
    lost=sorted(n for b,n,x,y,s,d in ss if max(x,y//3000*3000)>m)
    actual=sorted({'s'+str(k) for k in range(1,7)}-{n for b,n,x,y,s,d in snap(t,i+1)})
    n+=1
    if actual!=lost:errors.append((t['id'],i,actual,lost))
print(n,errors)
