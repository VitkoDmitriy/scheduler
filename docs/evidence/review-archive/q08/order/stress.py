from model import *
def ranges(u,h,d,tie=False):
 a1=Counter(change(u,j[0],0,d,tie) for j in h)
 a2=Counter(change(u,j[1],1,d,tie) for j in h)
 worst=min(a1[1]+a1[2],a2[1]+a2[2],a1[2]+a2[2])
 return a1[2],a2[2],worst
for d in range(-100,101,25):
 vals=[ranges(u,H,d) for u in A];print(d,'pairs displaced marginal and worst %',*[round(100*sum(col)/1155,4)for col in zip(*vals)])
 print(' tie if all longs win',round(100*sum(k for (l,r),k in evaluate(resample(),d,True).items() if l+r>2)/38115,4))
