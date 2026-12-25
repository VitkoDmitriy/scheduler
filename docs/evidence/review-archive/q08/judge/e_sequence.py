"""Cross-check E using command starts, injected reply loss and driver kill timestamps."""
import json
from pathlib import Path
rows=Path('pause4/out.jsonl').read_text().splitlines()
for i,row in enumerate(rows):
    r=json.loads(row)
    case=next(Path('pause4/ledger').glob(str(i)+'-*'))
    starts=[l.split() for l in (case/'culprit').read_text().splitlines() if l.startswith('S ')]
    anchor=int(starts[0][1])
    s=[(int(l[2])-anchor)/1000 for l in starts]
    marker=case/'killed-once'
    loss=(int(marker.read_text())-anchor)/1000 if marker.exists() else None
    conf=r['e_stats']['confirmed_at_s']
    later=[t for t in r['kill_times'] if loss and t>conf and conf>loss and max(s)<loss]
    print(r['kind'],'starts',s,'reply loss',loss,'confirmed',conf,'injected kills',r['kill_times'],'stale',later)
