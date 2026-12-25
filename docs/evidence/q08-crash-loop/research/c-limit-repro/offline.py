import sys,subprocess as sp,time
from pathlib import Path
lock=Path(sys.argv[1])
assert lock.name=='measuring.lock'
while True:
    try:lock.mkdir();break
    except FileExistsError:time.sleep(1)
try:
    for name,script in [('observed',['analyse.py']),('phase',['paired.py',sys.argv[2]]),('model',['calc.py'])]:
        with open(name+'.txt','x') as file:
            result=sp.run([sys.executable,'-B',*script],stdout=file,stderr=sp.STDOUT,timeout=90 if name=='model' else 15)
        print(name,result.returncode,flush=True)
finally:lock.rmdir()
