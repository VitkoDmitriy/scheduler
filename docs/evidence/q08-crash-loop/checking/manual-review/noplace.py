# For each status answer that says "no place" or "last run not cleaned up": how many commands were running at that moment?
import json,glob,os,sys
from collections import Counter
false=set(); tot=Counter(); runs=Counter(); full=Counter(); ex=[]
for p in sorted(glob.glob(sys.argv[1]+'/live/*/record.json')):
    r=json.load(open(p)); cid=os.path.basename(os.path.dirname(p)); a=r['anchor_s']
    kills=sorted(e['time_vm_ms']/1000-a for e in r.get('container_events',[]) if e['action']=='die')
    iv=[]
    for s,L in r['ledger'].items():
        st=None
        for l in L or []:
            t=int(l[2])/1000-a
            if l[0]=='S':
                if st is not None: iv.append((st,min([k for k in kills if k>=st] or [t])))
                st=t
            elif st is not None: iv.append((st,t)); st=None
        if st is not None: iv.append((st,min([k for k in kills if k>=st] or [1e9])))
    for q in r['http_polls']:
        w=q.get('waiting')
        if q['status']==200 and w and w['because'] in('no place','last run not cleaned up'):
            t0,t1=q['t_send_ms']/1000-a,q['t_recv_ms']/1000-a
            n=max(sum(x<=t<y for x,y in iv) for t in (t0,t1))
            tot[w['because']]+=1; runs[(w['because'],cid)]+=1
            if w['because']=='no place':
                k='full' if n>=r['places'] else 'free'; full[(cid[0] if cid[0]!='P' else cid,k)]+=1
                if k=='free': false.add(cid)
                if k=='free' and len(ex)<6: ex.append((cid,q['sched'],round(t0,2),n,r['places'],w['next']))
print(tot,'runs with no place:',len({c for b,c in runs if b=='no place'}))
print('places free vs full',Counter(k for (_,k),v in full.items() for _ in range(v)))
print('runs with a false one',len(false)); print(sorted(full.items())); print(ex)
