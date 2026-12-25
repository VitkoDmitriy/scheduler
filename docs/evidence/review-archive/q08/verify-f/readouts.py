"""Account for all live controls, including errors and inconclusive outcomes."""
import json
from pathlib import Path
from collections import Counter
out=Counter()
for suite in ['defects3','pause4','F5','F6','F7']:
 d=Path(suite)
 rows=list(map(json.loads,(d/'out.jsonl').read_text().splitlines()))
 print(suite,json.loads((d/'metadata.json').read_text()))
 assert len(rows)==(5 if suite.startswith('F') else 4)
 for r in rows:
  name=r['mode']+' '+r['kind']
  expected='PASS' if r['mode'].startswith('timetable') or r['kind'].startswith('E-') else 'FAIL'
  got = r.get('status','ERROR')
  out[got]+=1
  print(' ',name,expected,got,'match' if expected==got else 'CHECK',r.get('error',''),r.get('kills'),r.get('window_end_s'),(r.get('e_stats') or {}).get('confirm_latency_s',''))
  for k,l in r.items():
   if l and (k.endswith('failures') or k=='inconclusive'):
    print('    ',k,len(l),l[:2])
print(out)
