"""Review starts around loss of reply from captured observations."""
import json
from pathlib import Path
for suite in ['defects3','pause4','F5','F6','F7']:
    d=Path(suite)
    print(suite,json.loads((d/'metadata.json').read_text())['seconds'],'s')
    for i,row in enumerate((d/'out.jsonl').read_text().splitlines()):
        r=json.loads(row)
        if 'error' in r:
            print('ERROR',r['error'])
            continue
        case=next((d/'ledger').glob(str(i)+'-*'))
        starts=[l.split() for l in (case/'culprit').read_text().splitlines() if l.startswith('S ')]
        anchor=int(starts[0][1])
        s=[(int(l[2])-anchor)/1000 for l in starts]
        x=r['e_stats']
        print(r['mode'],r['kind'],r['status'],r['v6_pass'],r['kills'],'kills','window',r['window_end_s'])
        if x is None:
            print('  failures',[len(r[key]) for key in ('healthy_failures','culprit_spacing_failures','culprit_identity_failures','restart_failures','inconclusive')])
            continue
        marker=case/'killed-once'
        loss=(int(marker.read_text())-anchor)/1000 if marker.exists() else None
        confirmed=x['confirmed_at_s']
        cut=loss if loss else confirmed
        print('  attempts',x['attempts'],'latency',x['confirm_latency_s'],'starts',s,'kills',r['kill_times'],'loss',loss,'ack',confirmed)
        if any(t>confirmed for t in s): print('  late line, check ordering')
        if x['variant']=='lost-reply':
            assert x['killed_on_reply'] and loss and loss<=confirmed
            assert len(r['kill_times'])==r['kills']
            if any(k>loss for k in r['kill_times']): print('  check timer after loss')
