from pathlib import Path
import json, subprocess as sp
for fn in sorted(Path('measured').glob('*/*/record.json')):
 d=fn.parent
 if not(d.parent/'status').exists()or not (d/'change.jsonl').exists():continue
 res=d.parent/(d.name+'.verdict')
 if res.exists():continue
 q=sp.run(['python3','-B','frozen/check.py',str(d),'frozen/review_benign.json'],capture_output=True,text=True)
 res.write_text(q.stdout);res.with_suffix('.error').write_text(q.stderr)
 print(fn,q.returncode,q.stdout.splitlines()[-1] if q.stdout else q.stderr[-150:],next((l for l in q.stdout.splitlines() if l.startswith(('FAILED','UNCLEAR','REVIEW'))),''))
