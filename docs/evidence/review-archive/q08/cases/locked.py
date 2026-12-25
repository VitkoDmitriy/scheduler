import os,sys,time,subprocess as sp,signal
from pathlib import Path
lock=Path('/private/tmp/claude-501/s/846267384818/scratchpad/arch/measuring.lock')
while True:
 try:
  lock.mkdir(); break
 except FileExistsError:time.sleep(1)
try:
 s=time.monotonic()
 p=sp.Popen(['bash','go.sh'],cwd=sys.argv[1],start_new_session=True)
 try: rc=p.wait(155)
 except BaseException:
  os.killpg(p.pid,signal.SIGTERM);p.wait(10);raise
 print('exit',rc,'elapsed',round(time.monotonic()-s,2),file=sys.stderr)
 sys.exit(rc)
finally:lock.rmdir()
