"""Arithmetic only. Earliest minus latest endpoints give conservative slack in seconds."""
from pathlib import Path
import json
def up(a,b,outs):
    return b-a-sum(max(0,min(b,y)-max(a,x)) for x,y,_ in outs)
for k in ['A','B','D','F']:
    r=json.loads(Path('original',k+'.json').read_text())
    W=75 if k=='B' else 60
    start=40 if k=='B' else 25
    H=r['history']; outs=r['outages']; K=r['kills']
    m=r['anchor']*1000
    def rel(t): return (t-m)/1000
    print(k,'max restart %.6f, spare %.6f'%((v:=max(y-x for x,y,_ in outs)),15-v))
    print('trigger order:',[f"{x['trigger']}@{x['t']:.3f}" for x in K])
    outcomes={}
    for n,h in H.items():
        a={}
        for p in h['attempts']:
            if p['state']=='success':
                d=int(rel(p['due']))
                assert n+':'+str(d) in r['brackets'] or rel(p['ended'])>=W
                if n+':'+str(d) not in r['brackets']: continue
                lo,hi=r['brackets'][n+':'+str(d)]
                assert any(o['state']=='success' and o['due']==p['due'] for o in h['occurrences'])
                assert any(x[0]=='E' and int(x[1])==p['due'] and rel(int(x[2]))<=hi and x[3]=='0' for x in r['ledger'][n])
                a[d]=(max(lo,rel(p['ended'])),hi)
        outcomes[n]=a
    for n,p,dur in [('fast',2,.2),('medium',6,2),('long',30,10)]:
        a=outcomes[n]
        def deadline(d):
            if k=='F' and n=='long': return 35 if d==0 else 55
            return (max(9,d) if k=='D' else d)+(30 if k=='B' else 15)+dur
        must=[d for d in range(0,W,p) if deadline(d)<=W]
        assert all(d in a for d in must)
        check=[(deadline(d)-a[d][1],d,a[d][1],deadline(d)) for d in must]
        steady=[x for x in range(0,W,p) if x>=start and x+dur<=W-1]
        target={'fast':14,'medium':5 if k=='B' else 4,'long':0}[n] if k!='D' else len(steady)
        dates=sorted(a[d][1] for d in steady if d in a)
        saved=sum(q<=W for q in dates)
        print(n,'limiting deadline (spare,due,upper,limit)',tuple(round(x,6) for x in min(check)),
              'steady definite/possible/required',saved,len(steady),target,
              'last upper %.6f, to close %.6f'%(max(dates),W-max(dates)),
              'to close on required count %.6f'%(W-dates[target-1]) if target else 'no count floor')
        if k=='A':
            old=[(t,y,x) for t,(x,y) in sorted(a.items()) if t<40 and (n!='long' or t==0)]
            old40=[(t,y,x) for t,y,x in old if y<=40]
            gaps=[y2-x1 for (_,_,x1),(_,y2,_) in zip(old40,old40[1:])]
            if n!='long':
                gaps+=[old40[0][1],40-old40[-1][-1]]
            ss=[z for z in old if z[0]>=25 and z[0]+dur<=39]
            print('  Q02-R1 first upper %.6f, spare %.6f'%(old[0][1],25-old[0][1]),
                  'worst accepted spare %.6f'%min(25-y+t for t,y,x in old),
                  'gap spare %.6f'%(25-max(gaps)) if gaps else 'gap n/a',
                  'count by 40',len(old40),'of',len(old),'steady',sum(y<=40 for t,y,x in ss),'of',len(ss))
    for n in sorted(n for n in H if n.startswith('culprit')):
        h=H[n]
        a=outcomes[n]
        kicks=[x['t'] for x in K if n in x['running']]
        def limit(k0):
            return max(25,min(r['k_culprits']*(r['time_limit_s']+15),up(kicks[0],k0,outs)))
        print(n,'interruptions',len(kicks),'required',2 if k=='F' else 1)
        for ix,pair in enumerate(zip(h['attempts'],[x for x in r['ledger'][n] if x[0]=='S'])):
            x,s=pair
            event=rel(x['begun']); at=rel(int(s[2])); due=int(rel(x['due']))
            assert x['due']==int(s[1])
            if ix==0: continue
            prev=h['attempts'][ix-1]
            pd=int(rel(prev['due']))
            if prev['state']=='interrupted' and at<r['window_end']:
                crash=next(t for t in kicks if rel(prev['begun'])<=t<=at)
                assert pd==due
                since=crash
                kind='recovery'
            elif prev['state']=='success' and due<=W:
                crash=max(t for t in kicks if t<=event)
                since=max(due,a[pd][0])
                kind='first since save'
            else:continue
            wait=up(since,at,outs)
            bound=limit(crash)
            print('  due',due,kind,'S %.3f wait<=%.6f bound %.6f spare>=%.6f'%(at,wait,bound,bound-wait))
            if x['state']=='success' and a[due][1]>W:
                print('  from start to owed save <=%.6f, spare>=%.6f'%(a[due][1]-event,5-a[due][1]+event))
