from pathlib import Path
import json,sys,statistics as s,collections
T=[]
for file in sorted(Path('traces').glob('*.json')):
 x=json.load(open(file));r=x['record'];a=x['anchor'];v=x['files']
 if not r:
    p=Path(sys.argv[1])/x['file']
    r=json.loads((p.parents[1]/'out.jsonl').read_text().splitlines()[0])
    if not r.get('history'):r={}
 if r:assert r['anchor']*1000==a
 q={}
 for n,ll in v.items():
    j=n[0]+n[-1];q[j]=[]
    for row in ll:
        mark,d,t=row[:3];t=int(t)-a;d=int(d)-a
        if mark=='S':q[j].append(dict(s=t,d=d,b=None,e=None,x=None,n=None))
        else:q[j][-1]['e']=t
    if r:
        h=r['history'][n]
        for k in q[j]:
            l=next((l for l in h['attempts'] if l['due']==a+k['d'] and 0<=k['s']-(l['begun']-a)<1000),None)
            if l:
                k['b']=l['begun']-a
                if l['ended']: k['x']=l['ended']-a
                nxt=next((z for z in h['occurrences'] if z['due']>l['due']),None)
                if nxt:k['n']=nxt['accepted']-a
 pair=[max(i['s']-B for n,ll in q.items() if n[0]=='l' for i in ll if B-2000<i['s']<B+2500) for B in (12000,27000)]
 ct=sorted([sum(k['e'] is not None and k['e']<=39950 for k in v) for n,v in q.items() if n[0]=='s'],reverse=True)
 T.append(dict(id=int(file.stem),a=a,obs=q,pair=pair,counts=ct,down=r.get('outages',[])))
 if r: assert all(l[1]<=40 for key,l in r['brackets'].items() if key.startswith('short') and any(j['d']==int(key.split(':')[1])*1000 and (j['e'] or 1e9)<=39950 for j in q['s'+key[5]]))
print(len(T),'unique, complete',sum(bool(x['down']) for x in T))
orig=[l.strip().split()for l in open(sys.argv[2]) if l[0] in '-0123456789' and len(l.strip().split())==3]
assert sorted(orig)==sorted([[str(u),str(v),''.join(map(str,t['counts']))] for t in T for u,v in [t['pair']]])
json.dump(T,open('sample.json','w'))
for t in T:
 q=t['obs']; print(t['id'],*t['pair'], ''.join(map(str,t['counts'])),end=' ')
 for b in (12000,27000):
    L=sorted(i for n,ll in q.items() if n[0]=='l' for i in ll if b-2000<=i['s']<b+2500) if False else [i for n,ll in q.items() if n[0]=='l' for i in ll if b-2000<=i['s']<b+2500]
    S=sorted([(i['s'],n,i['n'],i['x']) for n,ll in q.items() if n[0]=='s' for i in ll if b-2000<=i['s']<b+2500])
    print(' ', max(i['b'] or 0 for i in L)-b, min(i['s'] for i in L)-b,[str(v[1])+':'+str((v[2] or 0)-b) for v in S[-2:]], max((v[3] or 0) for v in S)-b,end=' ')
 print()
