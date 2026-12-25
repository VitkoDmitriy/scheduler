#!/bin/sh
set -eu
: "$1" "$2"
w=$1
lock=$2
test -d "$w" && test "$(basename "$lock")" = measuring.lock
cp -R capture "$w/master"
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
(cd "$w/master" && shasum -a 256 -c "$OLDPWD/source.sha256")
for i in 01 02 03 04 05 06 07 08 09 10; do
  python3 -B repeat.py "$w" "$lock" C "$i"
  sleep 3
done
