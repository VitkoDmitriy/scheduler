"""One offline verification under the same measuring lock. No Docker calls."""
import sys, time, subprocess, pathlib
lock=pathlib.Path(sys.argv[1])
assert lock.name=='measuring.lock'
while True:
    try:
        lock.mkdir()
        break
    except FileExistsError:
        time.sleep(.2)
try:
    with open('five.txt','x') as out,open('five.err','x') as err:
        p=subprocess.run([sys.executable,'-B','five.py','histories'],stdout=out,stderr=err,timeout=10)
finally:
    lock.rmdir()
print('five exit',p.returncode)
sys.exit(p.returncode)
