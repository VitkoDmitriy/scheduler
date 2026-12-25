"""All live C runs without protection: when did the second long command start, relative to the due times 12 s and 27 s?
Reads only the lines written by the commands. Usage: c_moments.py ROOT"""
import os,sys,hashlib,statistics as st
seen={}
for d,sub,f in os.walk(sys.argv[1]):
    if 'node_modules' in d: continue
    if d.endswith('0-unprotected-C') and 'long1' in f:
        L={n:[l.split() for l in open(f'{d}/{n}') if l.endswith('\n')] for n in f if n[:4] in('long','shor')}
        h=hashlib.sha256(repr(sorted(L.items())).encode()).hexdigest()
        dues=[int(l[1]) for v in L.values() for l in v]
        if not dues or len(L)!=8: continue
        A=min(dues); t=lambda l:(int(l[2])-A)/1000
        n=sorted((sum(l[0]=='E' and t(l)<=39.95 for l in v) for k,v in L.items() if k[0]=='s'),reverse=True)
        x=[]
        for lo,B in((10,12),(25,27)):
            s=[max([t(l) for l in L[k] if l[0]=='S' and lo<t(l)<lo+5.3 and t(l)<lo+4.5] or [9e9]) for k in('long1','long2')]
            x.append(round((max(s)-B)*1000))
        seen[h]=(x,n,d)
rows=sorted(seen.values(),key=lambda r:r[0])
for x,n,d in rows: print(*x,''.join(map(str,n)),d.replace(sys.argv[1],'')[-70:],sep='\t')
a=[r[0][0] for r in rows]; b=[r[0][1] for r in rows]; m=lambda v:st.mean(v)
c=sum((p-m(a))*(q-m(b)) for p,q in zip(a,b))/(len(a)*st.pstdev(a)*st.pstdev(b))
print(len(rows),'runs; ms after 12 s: median',st.median(a),'sd',round(st.pstdev(a)),'; after 27 s: median',st.median(b),'sd',round(st.pstdev(b)),'; correlation',round(c,2),'; runs with a six:',sum(6 in r[1] for r in rows),'; lowest',min(r[1][-1] for r in rows))
