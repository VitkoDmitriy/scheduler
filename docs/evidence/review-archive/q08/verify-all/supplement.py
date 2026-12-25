"""Seven extra offline diagnostics. Run after the reproduction."""
from pathlib import Path
import json,sys,subprocess as sp,shutil,time
base=Path(__file__).resolve().parent
lock=Path(sys.argv[2])
work=Path(sys.argv[1])
assert lock.name=='measuring.lock' and work.name.startswith('architect-review-q08-')
src=work/'diagnostics-source'
shutil.copytree(base/'source',src)
sp.run(['shasum','-a','256','-c',str(base/'source.sha256')],cwd=src,capture_output=True,check=True,timeout=5)
sp.run(['shasum','-a','256','-c','diagnostics/predictions.sha256'],cwd=base,capture_output=True,check=True,timeout=5)
d=base/'diagnostics'
while True:
    try: lock.mkdir(); break
    except FileExistsError: time.sleep(3)
try:
    with (d/'out.jsonl').open('x') as out,(d/'stderr.txt').open('x') as err:
        print('start',time.strftime('%FT%TZ',time.gmtime()),flush=True)
        for cmd in [['python3','-B','new_cases.py',str(src)],['python3','-B','read.py',str(src)]]:
            r=sp.run(cmd,cwd=d,stdout=out,stderr=err,timeout=10)
            print(cmd[2],r.returncode,flush=True)
            if r.returncode: sys.exit(r.returncode)
finally:
    lock.rmdir()
for row in (d/'out.jsonl').read_text().splitlines():
    rec=json.loads(row)
    print(rec['name'],rec['exp'],rec['got'])
