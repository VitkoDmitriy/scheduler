# architect, calculation only, no new rules: the simulators that already exist (AR by architect-audit from architect-review's proposal, R3d, R3e, sp)
# on the counterexamples that are already known, plus the operator procedure for R3d: pausing (= no further start of the culprits from day 2 on).
import sys
sys.argv=['x']; _t=open('./never.py').read()
for _a,_b in (("\nwit(); main()\n","\n"),("text=text.replace(old,patch+","patch+=PAUSE_PATCH\ntext=text.replace(old,patch+\"C.__dict__['PAUSED']=PAUSED\\n\"+")): assert _t.count(_a)==1; _t=_t.replace(_a,_b)
_t=_t.replace("ns=dict(sys=sys,","ns=dict(PAUSED=PAUSED,sys=sys,")
PAUSED={}; PAUSE_PATCH="""_o="and not sc['running'] and now >= sc['held_until'] - 1e-9]"; assert src.count(_o)==1; src=src.replace(_o,"and not sc['running'] and now >= sc['held_until'] - 1e-9 and now < PAUSED.get(sc['cfg']['id'],1e18)]")
"""
exec(_t)
def PAUSE(s,at,ids):
    PAUSED.clear(); PAUSED.update({i:at for i in ids}); st,*_=simulate(s,at+3*DAY); PAUSED.clear(); return st
P=60.; C=ns['C']; H=lambda d:dict(id='h',uid=30101,p=4000.,dur=d,role='h',offset=0.)
src=lambda cs:[dict(id=f'c{i}',uid=30000+i,p=p,dur=f+2,role='c',fault=f,offset=o) for i,(f,o,p) in enumerate(cs)]
helpers=[dict(id=i,uid=30000+n,p=p,dur=d,role='h',offset=0.) for n,(i,p,d) in enumerate((('a',1800.,2300.),('b',1800.,2500.),('c',1800.,2400.)))]+[dict(id='X',uid=30010,p=180.,dur=7.,role='c',fault=5.,offset=0.),dict(id='h',uid=30020,p=3660.,dur=3595.,role='h',offset=0.)]
cases=[('600 s + 5 s, command 3300 s',src([(600,0,P),(5,1807.5,P)])+[H(3300.)]),('3 x 30 s, command 3595 s',src([(30,0,P)]*3)+[H(3595.)]),('60/600/600 s, command 2600 s',src([(60,0,P),(600,1205,P),(600,2410,P)])+[H(2600.)]),
 ('1 culprit 5 s, 3 healthy jobs longer than their period',helpers),('1 culprit 5 s, command 3595 s',src([(5,0,P)])+[H(3595.)]),('1 culprit 600 s, command 3595 s',src([(600,0,P)])+[H(3595.)])]
V['R3e']=V['n1']; h=30*DAY
def line(lbl,v,s,st,crs):
    vic=[x for x in s if x['id']=='h'][0]; g,a,b=gaps(st,vic,h); r=sorted(st['h']['saved'].values())
    print(f"{v:5s} {lbl:55s} results in 30 days {len(r):4d}, first after {r[0]/3600 if r else float('inf'):7.1f} h, longest gap {g/3600:7.1f} h, crashes {len(crs):5d}, longest-wait breaches {st['_dl']}",flush=True)
for lbl,s in cases:
    for v in ('R3d','sp','R3e'):
        st,crs,_,dl=simulate(s,h,v=v); st['_dl']=len(dl); line(lbl,v,s,st,crs)
        if v!='sp' and not st['h']['saved']: print('      exact repetition of the state (crashes, seconds):',proof(['h']))
    st,crs,_,dl=C.run_ar_sim(s,8,h,T,end_limit=h,stop_when_settled=False); st['_dl']=len(dl); line(lbl,'AR',s,st,crs)
print('\nR3d, operator pauses all (and, where there are several, only all but one) culprits at different moments of day 2: hours until the healthy command has a result')
for lbl,s in cases:
    cul=[x['id'] for x in s if x['role']=='c']
    for keep in ([None]+(cul if len(cul)>1 else [])):
        out=[]
        for q in range(12):
            at=DAY+q*3600.*1.7+137.*q
            # a paused schedule gets no start: its due times end and its owed work is held. In the model: it never becomes eligible again.
            LOG.clear(); st=PAUSE(s,at,[c for c in cul if c!=keep]); r=[x for x in sorted(st['h']['saved'].values()) if x>at]; out.append((r[0]-at)/3600 if r else float('inf'))
        print(f"  {lbl:55s} still active: {keep or 'none'}: {min(out):.1f} to {max(out):.1f} h",flush=True)
