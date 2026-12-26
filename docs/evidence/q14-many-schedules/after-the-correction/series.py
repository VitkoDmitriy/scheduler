from pathlib import Path
import sys,subprocess as sp,datetime as dt
base=Path(__file__).resolve().parent
v=sys.argv[1]
for label in sys.argv[2:]:
 file=base/v/(label+'.log')
 with file.open('x') as f:
  print(label,dt.datetime.now(dt.timezone.utc),flush=True)
  rc=sp.run(['python3','../../turn.py','alone','qa16-'+v+'-'+label,'--','python3','-B','-u','trial.py',v,label],stdout=f,stderr=sp.STDOUT,cwd=base).returncode
 if rc:
  print(file.read_text()[-1350:]);sys.exit(rc)
 for l in file.read_text().splitlines():
  if l.startswith(('observation','captured','timeouts','end ','removed')):print(l[:210],flush=True)
