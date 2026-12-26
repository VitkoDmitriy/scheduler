import subprocess as sp,sys,time,datetime as dt,pathlib,json
root=pathlib.Path(__file__).parent.resolve()
for trial in sys.argv[1:]:
 name,data,sc,pg,limit=trial.split(',')
 assert name.replace('-','').isalnum()
 path=root/(name+'.log')
 with path.open('x') as f:
  print(dt.datetime.now(dt.timezone.utc),trial,flush=True)
  ret=sp.run(['python3','../../turn.py','alone','qa15-'+name,'--','python3','-B','-u','timed.py',name,data,sc,pg,limit],cwd=root,stdout=f,stderr=sp.STDOUT)
 if ret.returncode:
  print(path.read_text()[-850:]);sys.exit(ret.returncode)
 for line in path.read_text().splitlines():
  if line.startswith(('configuration ','observed ','txs ','quota ','after ')):print(line[:210],flush=True)
