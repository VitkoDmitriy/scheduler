python3 - "$w" <<'PY'
import subprocess,sys,os
w=sys.argv[1]
name='architect-review-q08-install-'+os.path.basename(w)
try:
    subprocess.run(['docker','run','--rm','--name',name,'--memory','256m','--memory-swap','256m','--pids-limit','100','--cpus','1','-v',w+'/master/app:/app','-w','/app','node:24-bookworm-slim','npm','ci','--ignore-scripts'],check=True,timeout=60)
except subprocess.TimeoutExpired:
    subprocess.run(['docker','rm','-f',name],timeout=10)
    raise
PY
