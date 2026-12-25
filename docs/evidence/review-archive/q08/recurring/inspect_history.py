"""Judge the three declared controls using HTTP snapshots, observer events and command lines only.
A pass for an expected defect means reproduction of that defect, never acceptable protection."""
import json,sys
from datetime import datetime,timezone
from pathlib import Path
def stamp(t):
    return datetime.fromtimestamp(t/1000,timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')

def check(d):
    ev=[json.loads(x) for x in (d/'events.jsonl').read_text().splitlines()]
    shots=[x for x in ev if x['event']=='public']
    before=next(x['history'] for x in ev if x['event']=='before')
    after=next(x['history'] for x in ev if x['event']=='after')
    assert before['items']==after['items'] and before['boot']!=after['boot']
    mode=before['mode']
    epoch=before['epoch']
    crashes={e['boot']:e['at'] for e in ev if e['event']=='crash'}
    targets={e['boot']:e for e in ev if e['event']=='target'}
    assert list(crashes)==list(targets)
    assert len(crashes)==(8 if mode=='immediate' else 5)
    assert len({e['boot'] for e in ev if e['event']=='ready'})==len(crashes)+2
    print(d.name,'injected',list(crashes.values()))
    for n in 'XY':
        h=before['items'][n]
        lines=[l.split() for l in (d/'ledger'/n).read_text().splitlines()]
        starts=[l for l in lines if l[0]=='S']
        ends=[l for l in lines if l[0]=='E']
        assert len(ends)+len(starts)==len(lines) and len(starts)==len(h['attempts'])
        accepted=[o['due'] for o in h['accepted']]
        skipped=[g['due'] for g in h['skipped']]
        if n=='Y' and mode=='wrong':
            # Due 12 is still behind open due 0. No acceptance or skip may be invented.
            assert accepted==[0] and not skipped and h['next']==12000
        else:
            assert sorted(accepted+skipped)==list(range(0,24000,3000 if n=='X' else 12000))
        assert all(g['why'] and g['newer'] in accepted and g['newer']>g['due'] for g in h['skipped'])
        saved={}
        for e in shots:
            for o in e['history']['items'][n]['accepted']:
                if o['state']=='success': saved.setdefault(o['due'],e['at'])
        assert sorted(saved)==[o['due'] for o in h['accepted'] if o['state']=='success']
        killed=[]
        ended=[]
        for a,(_,due,t,k,u,b) in zip(h['attempts'],starts):
            due=int(due)
            r=due-epoch
            t=int(t)-epoch
            assert k==n+'/'+stamp(due) and u==stamp(due)
            assert r==a['due'] and r in accepted and b==a['boot'] and r<=a['begun']<=t
            if n=='X' and a['kind']=='first':
                assert b in crashes and r==targets[b]['due'] and t==targets[b]['start']
                assert 300<=crashes[b]-t<1000
            if a['state']=='interrupted':
                assert b in crashes and t<=crashes[b]
                killed.append(r)
            else:
                assert a['state']=='success'
                ended.append((r,b))
                assert r in saved
        assert [(int(l[1])-epoch,l[4]) for l in ends if l[3]=='0']==ended
        assert len(ends)==len(saved)==len(ended)
        assert len(set(ended))==len(ended)
        print(n,'accepted',accepted,'skipped',skipped,'interruptions',killed,'first positive HTTP ms',saved)
        if n=='X':
            assert killed==accepted==sorted(saved)
            assert all([a['kind'] for a in h['attempts'] if a['due']==due]==['first','recovery'] for due in accepted)
            assert skipped==([] if mode=='immediate' else [9000,15000,18000])
            assert sum(t<24000 for t in saved.values())==(8 if mode=='immediate' else 4)
        else:
            if mode=='immediate':
                assert killed==[0]*8 and len(saved)==2 and min(saved.values())>24000
            elif mode=='wrong':
                assert not saved and killed==[0,0]
                assert h['waiting']['due']==0 and h['waiting']['reason']=='wrong suspect'
                assert h['accepted'][0]['state']=='open'
                print('held',h['waiting'])
            else:
                assert killed==[0,0,12000] and len(saved)==2 and max(saved.values())<24000
    print('matches predeclared observation')

for path in sys.argv[1:]:
    check(Path(path))
