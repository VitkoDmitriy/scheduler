from model import *
# Test priorities in every complete measured cycle, including the two rounds that lost turns.
from collections import Counter
c=Counter()
for t in full:
    for i in range(1,7):
        m,ss=a(t,i)
        assert max(x for b,n,x,y,*_ in ss)<m
        lost=[n for b,n,x,y,*_ in ss if max(x,y//3000*3000)>m]
        actual=sorted(n for n in t['obs'] if n.startswith('s') and not any(row[1]==n for row in snap(t,i+1)))
        assert sorted(lost)==actual
        c[len(lost)]+=1
        if lost:print('observed loss',t['id'],i,lost,'next at', [n for _,n,*_ in snap(t,i+2)][:2])
print('replayed rounds',c)
# Ranges at 1,3,4,6. Last decision is after the rank of every short, or before no eligible newer grid point.
for i in [1,3,4,6]:
    phases=[a(t,i) for t in full]
    print(i,'latest L range',min(m for m,s in phases)-100,max(m for m,s in phases)+100,'max n',max(y for m,s in phases for u,n,x,y,*_ in s)+100)
    for m,s in phases:
        for d in range(-100,101):
            assert all(max(x+d,(y+d)//3000*3000)<m+d for u,n,x,y,*_ in s)
# Those missing at 12 wait through the 15s round and therefore lead at 20.
# Check their rank after the first two short jobs versus that after every later short.
for t in full:
    m,s=a(t,4)
    for d in range(-100,101):
        ranks=[max(x+d, (y+d)//3000*3000) for b,n,x,y,*_ in s]
        assert max(ranks[:2]) < min(ranks[2:])
        assert max(ranks[:2]) < min(b+d for b,n,*_ in snap(t,4) if n.startswith('l'))
# All draws of paired onset + measured relative history. Eligibility of each short is exactly max(x, floor(n/3000)*3000).
for i in [2,5]:
    gaps=[]
    for t in full:
        m,s=a(t,i)
        for u in A:
            delta=u[int(i==5)]-startup(t)[int(i==5)]
            for d in [-100,-75,-50,-25,0,25,50,75,100]:
                phase=d+delta
                b=i*5000+2000
                assert b-3000 < m+phase < b+3000
                assert all(x<m and y+phase<b+3000 for _,n,x,y,*_ in s)
                assert max(y for _,n,x,y,*_ in s[:4])+phase<b
                gaps.append((max(y for _,n,x,y,*_ in s)-m))
                lost=[n for _,n,x,y,*_ in s if max(x+phase,(y+phase)//3000*3000)>m+phase]
                assert len(lost)==change(u,block(t,i),int(i==5),d)
                if i==5:assert not set(lost).intersection(v[1] for v in s[:2])
    print('phase',i,'gap range',min(gaps),max(gaps),'total checks',len(gaps))
print('No repeated victim under the stipulated quick-wave envelope. Two missed phases are separated by a full round of catch-up.')
