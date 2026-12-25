"""One offline command at a time, 30 second bound, never remove another run's lock."""
from pathlib import Path
import sys,subprocess,time
lock=Path(sys.argv[1])
assert lock.name=='measuring.lock'
log=Path('runs')
log.mkdir(exist_ok=True)
while True:
    try:
        lock.mkdir()
        break
    except FileExistsError:
        time.sleep(.25)
try:
    i=1+len(list(log.glob('*.txt')))
    with (log/('%02d.txt'%i)).open('x') as f:
        print(time.strftime('%FT%TZ', time.gmtime()),sys.argv[2:],file=f,flush=True)
        try:
            x=subprocess.run([sys.executable,'-B',*sys.argv[2:]],stdout=f,stderr=subprocess.STDOUT,timeout=30)
            code=x.returncode
        except subprocess.TimeoutExpired:
            code=124
        print('exit',code,file=f)
finally:
    lock.rmdir()
print(f.name)
print(Path(f.name).read_text()[-1500:])
sys.exit(code)
