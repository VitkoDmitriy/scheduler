#!/bin/bash
# Q15, own check by architect: what does asking every 200 ms cost at rest, with a large history?
# Unchanged service of commit 6596052 with its own Compose file. 1,000 schedules that aren't due. 30 s each.
set -eu
cd "$(dirname "$0")/src-6596052"; export SCHEDULER_PORT=0; C="docker compose -p architect-q15-cost"
trap '$C down -v --rmi local -t 1 >/dev/null 2>&1' EXIT
$C up -d --build --wait >/dev/null 2>&1 || true
sql() { $C exec -T db psql -U scheduler -d scheduler -Atqc "$1"; }
for i in $(seq 60); do sql "select 1 from schema_migrations where name like '005%'" 2>/dev/null | grep -q 1 && break; sleep 0.5; done
cpu() { docker exec "$($C ps -q "$1")" sh -c "grep usage_usec /sys/fs/cgroup/cpu.stat" | cut -d' ' -f2; }
measure() {
  sleep 5; local d s t; d=$(cpu db); s=$(cpu scheduler); t=$(date +%s); local x0; x0=$(sql "select xact_commit from pg_stat_database where datname='scheduler'")
  sleep 30; echo "$1: PostgreSQL $(( ($(cpu db)-d)/3000 ))/100 % of a core, service $(( ($(cpu scheduler)-s)/3000 ))/100 %, transactions $(( $(sql "select xact_commit from pg_stat_database where datname='scheduler'")-x0 )), database $(sql "select pg_size_pretty(pg_database_size('scheduler'))")"
}
sql "insert into schedules (id,name,command,interval_seconds,timezone,env,retries,time_limit_seconds,state,created_at,next_due_at) select gen_random_uuid(),'idle-'||g,'true',86400,'UTC','{}',0,3600,'active',now(),now()+interval '1 day' from generate_series(1,1000) g; analyze"
measure "1,000 schedules, no history"
sql "insert into occurrences (schedule_id,due_at,accepted_at,outcome,ended_at) select id, now()-g*interval '1 minute', now()-g*interval '1 minute','succeeded',now()-g*interval '1 minute' from schedules, generate_series(1,200) g; insert into attempts (id,schedule_id,due_at,number,started_at,result,ended_at,duration_ms,exit_code) select gen_random_uuid(),schedule_id,due_at,1,due_at,'succeeded',due_at,5,0 from occurrences"
sql "vacuum analyze"
measure "1,000 schedules, 200,000 finished runs"
sql "explain (analyze, costs off, timing off) select id, open.due_at is not null from schedules left join occurrences open on open.schedule_id = id and open.outcome is null where state='active' and (open.due_at is not null or next_due_at <= now()) order by next_due_at"
