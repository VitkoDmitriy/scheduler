import json,gzip,difflib
from pathlib import Path
def read(f):
 if not f.exists():return []
 if f.suffix=='.jsonl':return [json.dumps(json.loads(l),sort_keys=True)+'\n' for l in f.read_text().splitlines()]
 if f.suffix=='.json':return json.dumps(json.loads(f.read_text()),indent=1,sort_keys=True).splitlines(keepends=True)
 return f.read_text().splitlines(keepends=True)
out=Path('adaptation-diffs');out.mkdir()
for p in sorted(Path('first').glob('S*')):
 d=Path('adapted')/p.name
 for src,dst in [(p,d),(d,Path('baselinepolls')/p.name)]:
  if not dst.exists():continue
  diff=[]
  for name in sorted({z.name for z in src.iterdir()}|{'review.json'}):
   if name not in ('mapping.json','out','err'):
    diff.extend(difflib.unified_diff(read(src/name),read(dst/name),str(src/name),str(dst/name),n=1))
  txt=''.join(diff)
  (out/(p.name+'-'+dst.parent.name+'.diff.gz')).write_bytes(gzip.compress(txt.encode(),mtime=0))
  print(p.name,dst.parent.name,len(txt))
