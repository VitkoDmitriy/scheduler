from rejudge import *
import hashlib,os,tarfile
with tarfile.open(Path(os.environ['ev'])/'size/correction/run.tar.gz') as files:
 n=0
 for i in files.getmembers():
  if not i.isfile() or Path(i.name).name.startswith('._'):continue
  t=files.extractfile(i).read();q=Path('size/run')/Path(i.name).parent.name/Path(i.name).name
  if not q.exists()or t!=q.read_bytes():print('mismatch',i.name)
  else:n+=1
 print(n,'archive files match')
for typ in ('check-976','check','check-D','check-B','check-C'):
 fn=runpy.run_path('size/'+typ+'.py')['check_run']
 for name in ['PA','PB','PF']:
  t,v,rules=test('size/run/'+name,fn)
  (Path('size')/(typ+'-'+name+'.out')).write_text(t)
  print(typ,name,v,rules)
