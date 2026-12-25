from pathlib import Path
import sys,json,hashlib
root=Path(sys.argv[1]); dest=Path('traces'); dest.mkdir(exist_ok=True)
found={}
for path in sorted(root.rglob('0-unprotected-C')):
 if not (path/'long1').exists(): continue
 files={n.name:[l.split() for l in open(n) if l.endswith('\n')] for n in path.iterdir() if n.name.startswith(('long','shor'))}
 if len(files)!=8 or not all(files.values()):continue
 sha=hashlib.sha256(repr(sorted(files.items())).encode()).hexdigest()
 a=min(int(l[1]) for ll in files.values() for l in ll);t=lambda l:int(l[2])-a
 p=path/'record.json'
 r=json.load(open(p))['record'] if p.exists() else {}
 if sha in found and not r: continue
 row={'anchor':a,'file':str(path.relative_to(root)), 'hash':sha,'files':files,'record':r}
 found[sha]=row
for ind,row in enumerate(sorted(found.values(),key=lambda r:r['anchor'])):
 a=row['anchor'];files=row['files']
 pair=[max(t(l)-k for n,ll in files.items() if n.startswith('long') for l in ll if l[0]=='S' and k-2000<t(l)<k+2500) for k in (12000,27000)]
 print(ind, *pair, 'full' if row['record'] else 'raw', row['file'])
 json.dump(row,open(dest/('%02d.json'%ind),'w'))
