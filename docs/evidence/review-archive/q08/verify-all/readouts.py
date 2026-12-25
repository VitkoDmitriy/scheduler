"""Read every verdict and diagnostic. Docker script exit 0 alone is not evidence."""
from pathlib import Path
import json,collections
total=collections.Counter()
for suite in ['defects3','B4','C5','D6','pause7','F8']:
 d=Path(suite)
 if not (d/'metadata.json').exists(): continue
 rows=[json.loads(l) for l in (d/'out.jsonl').read_text().splitlines()]
 print(suite,json.loads((d/'metadata.json').read_text())['seconds'],'s')
 for r in rows:
    n,k=r['mode'],r['kind']
    intended='PASS' if n.startswith('timetable') or k[:1] in 'CDE' and n=='unprotected' else 'FAIL'
    got=r.get('status','ERROR')
    total[got]+=1
    print(n,k,got,'OK' if got==intended else 'MISMATCH',r.get('kills'),r.get('window_end_s'),r.get('error',''),(r.get('e_stats') or {}).get('confirm_latency_s',''))
    for z,items in r.items():
        if items and (z.endswith('failures') or z=='inconclusive'): print('  ',z,len(items),items[:2])
print(total)
