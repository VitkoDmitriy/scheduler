"""Calculations, no scheduler or candidate. Validate the assumptions of the fast-round
bound independently and construct example dispatch timetables in exact integer ms."""
from analyse_c import read_cases,short,long
from collections import Counter
from itertools import product
def check():
    rng={}
    def observe(k,v):
        lo,hi=rng.get(k,(v,v));rng[k]=min(lo,v),max(hi,v)
    n=0
    for label,r in read_cases():
        h=r['history']; n+=1; m=r['anchor']*1000
        assert len(r['kills'])==7
        for k in r['kills']: assert sorted(k['running'])==long,(label,k)
        attempts={i:h[i]['attempts'] for i in h}
        assert all(0<a[0]['begun']-m<3000 for name,a in attempts.items() if name in long)
        assert all(a[0]['begun']-m>5000 for name,a in attempts.items() if name in short)
        for s in range(5000,40000,5000):
            begin=m+s
            # Both earlier long attempts are present. Do not assume their timestamps coincide.
            a1,a2=sorted(max(p['begun'] for p in attempts[x] if p['begun']<begin) for x in long)
            l1,l2=sorted(min(p['begun'] for p in attempts[x] if p['begun']>=begin) for x in long)
            assert begin<l1<=l2<begin+5000
            observe('later long begun offset',l2-begin)
            observe('distance between long starts',l2-l1)
            served=[]
            for x in short:
                aa=attempts[x]
                nxt=next(p for p in aa if p['begun']>=begin)
                prev=max([p['ended'] for p in aa if p['begun']<begin] or [m])
                owe=next(o for o in h[x]['occurrences'] if o['due']==nxt['due'])
                assert owe['accepted']<begin
                rank=max(prev,owe['due'])
                served_now=nxt['begun']<begin+5000
                if rank!=a2: assert (rank<a2)==served_now,(label,x,s,rank-m,a2-m)
                if not served_now: continue
                end=nxt['ended']
                assert nxt['state']=='success' and end<l2
                hi=r['brackets'][f"{x}:{(nxt['due']-m)//1000}"][1]
                assert hi<(s+5000)/1000
                accepted=min(o['accepted'] for o in h[x]['occurrences'] if o['due']>nxt['due'])
                observe('time to next acceptance',accepted-end)
                observe('next acceptance offset',accepted-begin)
                observe('latest long minus earlier short end',l2-end)
                observe('short duration',end-nxt['begun'])
                observe('short launch offset',nxt['begun']-begin)
                assert 0<=accepted-end<500 and accepted<begin+3000
                assert end-nxt['begun']>=500
                served.append((nxt['begun'],x,end,accepted,rank))
            served.sort()
            if s in (5000,20000):
                assert l2-begin>1000
            if s in (20000,25000):
                # The first pair finish before the next pair. At 20 even a new due at
                # 21 for the first pair cannot let the next pair jump ahead of it.
                assert len(served)==6
                assert max(x[-1] for x in served[:2])<a1
                assert max(x[0] for x in served[:2])<l1
                assert max(max(x[-1] for x in served[:2]),a2)<l2
                assert max(x[2] for x in served[:2])<min(x[2] for x in served[2:])
                observe('first pair next accepted at 20/25',max(x[3] for x in served[:2])-begin)
                observe('second pair first end at 20/25',min(x[2] for x in served[2:])-begin)
                assert max(x[3] for x in served[:2])<begin+2000
                assert min(x[2] for x in served[2:])>begin+1000
    print('Assumptions checked on',n,'observed C records. Extrema in ms:')
    for k,v in sorted(rng.items()):print(k,v)
def example(tag,starts,lag,initial_long=True):
    # Pairs take two places together. At each restart, rank by Q07 using only the
    # time of the prior interruption or the max of end and latest accepted due.
    # Short pair releases places after 520 ms including cleanup, irrespective of save.
    # L stays until the next kill. No place is taken while merely owed.
    ages={n:0 for n in 'ABCL'}
    counts=Counter()
    firstlong=None
    print(tag,'  round   (pair:begin@rank in ms)')
    for t,start in enumerate(starts):
        epoch=5000*t
        order=sorted(ages,key=lambda n:(ages[n],n!='L' if initial_long else n=='L',n))
        when=epoch+start
        line=[]
        for name in order:
            assert ages[name]<=when
            line.append(f'{name}:{when}@{ages[name]}')
            if name=='L':
                if t==7: firstlong=when+9010
                ages[name]=when
                break
            end=when+500
            if t<7 and end>=epoch+5000:
                ages[name]=when
                break
            save=end+lag(t,name)
            if save<=40000:counts[name]+=1
            ages[name]=max(end,save//3000*3000)
            if 0<t<7: assert save<epoch+5000
            when+=520
        print('   ',epoch,' '.join(line))
    assert firstlong is not None and firstlong<=59000
    xs=[counts[n] for n in 'ABC']
    print('saves per short in pairs A B C:',xs,'long save',firstlong)
    return xs
if __name__=='__main__':
    # The slow-restart case has no slot for a completed short before 40. It
    # needs no consumption of retry budget, no suspension, and all seven kills.
    speeds=[30]+[420]*7
    for crossing in ((),(2,),(5,),(2,5)):
        xs=example('save lag 60 ms at '+str(crossing),speeds,
           lambda t,n:60 if t in crossing else 10)
        assert min(xs)==(6 if crossing else 7)
    assert example('ready after 4.7 s',[30]+[4700]*7,lambda t,n:10)==[0,0,0]
    # Separate tie/initialisation case, not the archived application. At zero
    # all accepted. Initial places become usable only at 2.05 s. If a first
    # run ends before 3 s, it waits from 3, the next possible due date.
    assert example('initial short tie, dispatch at 2.05 s',[2050]+[420]*7,
        lambda t,n:max(10,3000-2550) if t==0 and n=='A' else 10,False)==[8,8,8]
    check()
