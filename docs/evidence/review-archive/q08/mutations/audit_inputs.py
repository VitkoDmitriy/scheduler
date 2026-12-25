"""Sanity checks of this archived input set, independent of the supplied program."""
import json,sys,collections
from pathlib import Path
from generate import iso
root=Path(sys.argv[1])
bases=json.loads((root/'bases.json').read_text())
for b,r in bases.items():
    m=r['anchor']*1000
    for n,h in r['history'].items():
        ss=[x for x in r['ledger'][n] if x[0]=='S']
        attempts=h['attempts']
        if b=='B-committed' and n=='fast':
            attempts=attempts[:10]+attempts[11:]
        assert len(attempts)==len(ss),(b,n,len(attempts),len(ss))
        for a,s in zip(attempts,ss):
            due=a['due']
            assert due==int(s[1]) and due<=a['begun']<=int(s[2]),(b,n,a,s)
            assert s[3]==n+'/'+iso(due) and s[4]==iso(due)
            assert any(o['due']==due and o['accepted']<=a['begun'] for o in h['occurrences'])
        for key,(lo,hi) in r['brackets'].items():
            if not key.startswith(n+':'):continue
            d=m+1000*int(key.split(':')[1])
            assert any(a['due']==d and a['state']=='success' for a in attempts),(b,n,key)
            assert any(x[0]=='E' and int(x[1])==d and int(x[2])<=m+round(1000*hi) and x[3]=='0' for x in r['ledger'][n]),(b,n,key)
            assert lo<=hi<=r['extra_kill_ts'][-1],(b,n,key,lo,hi)
        explained=[o['due'] for o in h['occurrences']]+h['awaiting']
        for g in h['gaps']:
            ds=list(range(g['first'],g['last']+1,h['period']))
            assert g['why'] and len(ds)==g['count']
            explained+=ds
        assert len(set(explained))==len(explained)
        if h['state']=='active':
            assert not set(range(m,m+round(r['window_end']*1000),h['period']))-set(explained),(b,n)
        if n.startswith('culprit') and r['kind'][0] in 'ABF':
            limit=75 if r['kind']=='B' else 60
            for o in h['occurrences']:
                key=n+':'+str((o['due']-m)//1000)
                if (o['accepted']-m)/1000<=limit and r['brackets'].get(key,[None,1e9])[1]>limit:
                    beg=max(a['begun']-m for a in attempts if a['due']==o['due'])/1000
                    assert r['brackets'][key][1]<=beg+5,(b,n,key)
    if b.startswith('live-'):
        k=r['kind'][0]
        print(b,'kills',len(r['kills']),'max restart',round(max(u-a for a,u,_ in r['outages']),2))
        if k=='B':
            seq=[e['trigger'] for e in r['kills']]
            assert seq==['culprit1','culprit2']*3+['culprit1']
            print('B trigger order',seq)
        if k in 'ABDF':
            start=40 if k=='B' else 25
            stop=75 if k=='B' else 60
            for n,p,d in [('fast',2,.2),('medium',6,2),('long',30,10)]:
                data={int(q.split(':')[1]):hi for q,(lo,hi) in r['brackets'].items() if q.startswith(n+':')}
                wanted=[x for x in range(0,stop,p) if x>=start and x+d<=stop-1]
                missing=[x for x in wanted if data.get(x,1e6)>stop]
                assert not missing,(b,n,missing)
                print(n,'saved all',len(wanted),'steady dates, max delay',round(max(hi-x for x,hi in data.items() if x<stop),3))
            if k=='A':
                print('A first 40',dict((n,sum(key.startswith(n+':') and hi<=40 for key,(lo,hi) in r['brackets'].items())) for n in ('fast','medium','long')))
        if k=='E':
            e=r['e_stats']
            print('confirmed after',round(e['confirmed_at_s']-e['req_start_s'],3))
            assert max(int(x[2])-m for x in r['ledger']['culprit'] if x[0]=='S')<=e['confirmed_at_s']*1000
for run in ('C','C-repeat1'):
    r=json.loads(Path('observations',run,'out.jsonl').read_text())
    definite=[sum(hi<=40 for k,(lo,hi) in r['brackets'].items() if k.startswith(n+':')) for n in sorted(r['history']) if n.startswith('short')]
    possible=[sum(lo<=40 for k,(lo,hi) in r['brackets'].items() if k.startswith(n+':')) for n in sorted(r['history']) if n.startswith('short')]
    assert definite==possible
    print(run,definite)
    assert definite==([7]*6 if 'repeat' in run else [7]*4+[6,6])
all_cases=[json.loads(line) for line in (root/'cases.jsonl').read_text().splitlines()]
for label in ['missing-kill','missing-trigger','missing-restart','exit','wait-why','swap-outcomes','trigger-swap','deleted-open','end-without-start','repeat-after-save','result-without-end','early-start','late-start','key','in-flight-record-lost','extra-physical','unlaunched','wait-edge','both-required','status','late-confirmation','old-run-key']:
    assert any(c['id'].endswith(label) for c in all_cases),label
print('Checked seeds',len(bases),'cases',len(all_cases))
