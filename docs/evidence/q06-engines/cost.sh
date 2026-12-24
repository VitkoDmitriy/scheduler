# Memory, CPU and database work of the two finalists with five schedules. Usage: bash cost.sh <prefix> <empty work dir>
# Own engine three times: as in the scenarios (looks every 50 ms), every 500 ms, and an idle PostgreSQL as the baseline.
P=$1; W=$(cd "$2" && pwd); APP=$(cd "$(dirname "$0")" && pwd)/app; HERE=$(cd "$(dirname "$0")" && pwd); docker network create $P >/dev/null || exit 1; IDS=$(mktemp); trap 'docker rm -f -v $(cat $IDS) >/dev/null 2>&1; docker rm -f -v $P-tpg $P-server >/dev/null 2>&1; docker network rm $P $P-inner >/dev/null 2>&1; rm -f $APP/cost-own-500.mjs' EXIT
mkdir -p $W/a $W/b $W/c; sed 's/await sleep(50))/await sleep(500))/' $APP/own.mjs > $APP/cost-own-500.mjs; cmp -s $APP/own.mjs $APP/cost-own-500.mjs && exit 1
for d in pg50 pg500 idle; do docker run -d --name $P-$d --network $P -e POSTGRES_PASSWORD=x postgres:17-alpine >> $IDS; done
python3 -c "
import subprocess as sp, sys; sys.path.insert(0, '$HERE'); import temporalpg
def sh(*a, t=60):
    r = sp.run(a, capture_output=True, text=True, timeout=t)
    if r.returncode: raise RuntimeError(r.stderr)
temporalpg.start('$P', ['$P-server'], sh, [])" || exit 1
A=$(( ($(date +%s) + 14) * 1000 ))
for d in pg50 pg500 tpg; do docker exec $P-$d psql -h 127.0.0.1 -U postgres -qc 'create database app'; done
run(){ docker run -d --init --name $P-$1 --network $P -v $APP:/app:ro -v $W/$2:/ledger -e CMDS= -e NAME=c -e ANCHOR=$A -e DB=postgres://postgres:x@$P-$3/app -e TEMPORAL=$P-server:7233 node:24-bookworm-slim node /app/$4 >> $IDS; }
run own50 a pg50 own.mjs; run own500 b pg500 cost-own-500.mjs; run temporal c tpg temporal.mjs
sleep 6; for c in own50 own500 temporal; do for s in s b c d e; do docker exec $P-$c node -e "fetch('http://127.0.0.1:3000/$s/create',{method:'POST'}).then(r=>console.log('$c create',r.status))"; done; done | sort | uniq -c
ALL="idle pg50 own50 pg500 own500 tpg server temporal"
snap(){ for c in $ALL; do echo "$c cpu $(docker exec $P-$c cat /sys/fs/cgroup/cpu.stat | awk '/^usage_usec/{print $2}') $(python3 -c 'import time;print(time.time())')"; done; for c in pg50 pg500 tpg; do echo "$c db $(docker exec $P-$c psql -U postgres -Atc "select sum(xact_commit + xact_rollback), sum(sessions) from pg_stat_database" | tr '|' ' ')"; done; }
while [ $(date +%s) -lt $((A / 1000 + 3)) ]; do sleep .2; done; snap > $W/1
while [ $(date +%s) -lt $((A / 1000 + 18)) ]; do sleep .2; done; snap > $W/2; docker stats --no-stream --format '{{.Name}} {{.MemUsage}}' $(for c in $ALL; do echo $P-$c; done) > $W/m
python3 - $W $P <<'PY'
import glob, sys
W, P = sys.argv[1:]; a, b = ({(l.split()[0], l.split()[1]): list(map(float, l.split()[2:])) for l in open(f'{W}/{n}')} for n in (1, 2)); m = dict(l.split()[:2] for l in open(f'{W}/m'))
for (c, k), x in a.items():
    y = b[c, k]
    if k == 'cpu': print(f'{c:9} {(y[0] - x[0]) / 1e4 / (y[1] - x[1]):5.1f} % of a core, {m[P + "-" + c]}'); span = y[1] - x[1]
    else: print(f'{c:9} {(y[0] - x[0]) / span:5.0f} transactions/s, {(y[1] - x[1]) / span:5.0f} new connections/s')
for n, d in (('own50', 'a'), ('own500', 'b'), ('temporal', 'c')):
    late = sorted((int(l.split()[2]) - int(l.split()[1])) / 1000 for f in glob.glob(f'{W}/{d}/*') for l in open(f) if l[0] == 'S'); print(f'{n:9} {len(late)} starts, after the due time: median {late[len(late) // 2]:.2f} s, latest {late[-1]:.2f} s')
PY
