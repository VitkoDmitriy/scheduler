from pathlib import Path
import os,subprocess,sys,signal,time
lock=Path(sys.argv[1])
p=subprocess.Popen(['bash','go.sh','log'],cwd='copy',start_new_session=True)
started=time.monotonic()
while p.poll() is None:
    if time.monotonic()-started>1000 or (Path('copy/log.out').exists() and time.time()-Path('copy/log.out').stat().st_ctime>185):
        os.killpg(p.pid,signal.SIGTERM)
        p.wait(timeout=5)
        raise TimeoutError()
    time.sleep(0.5)
print('exit',p.returncode,'elapsed incl lock',round(time.monotonic()-started,2))
sys.exit(p.returncode)
