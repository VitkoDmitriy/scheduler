#!/usr/bin/env python3
"""Single-run Q15 benchmark harness on commit 3874536 (own copy).

Usage:
  bench.py <run_id> <mode:poll|next> <poll_ms> <max_sleep_ms> <scenario:idle100|idle1000|load20|single1|recovery> <out_json>
"""
import json
import math
import statistics
import subprocess
import sys
import time
import urllib.error
import urllib.request

IMAGE = "scheduler-audit-q15:3874536"
DURATION_S = 30.0


def sh(cmd, check=True, timeout=60):
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if check and res.returncode != 0:
        raise RuntimeError(f"cmd failed ({res.returncode}): {cmd}\nstdout: {res.stdout}\nstderr: {res.stderr}")
    return res


def http_req(port, method, path, body=None, timeout=15):
    url = f"http://127.0.0.1:{port}{path}"
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Content-Type": "application/json"} if body is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode()
            return resp.status, json.loads(raw) if raw else None
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, raw


def wait_healthz(port, target=200, timeout=30):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            code, _ = http_req(port, "GET", "/healthz", timeout=3)
            if code == target:
                return
        except Exception:
            pass
        time.sleep(0.1)
    raise RuntimeError(f"healthz did not reach {target} within {timeout}s")


def read_cpu_usec(container):
    out = sh(["docker", "exec", container, "cat", "/sys/fs/cgroup/cpu.stat"]).stdout
    for line in out.splitlines():
        if line.startswith("usage_usec "):
            return int(line.split()[1])
    raise RuntimeError(f"usage_usec not found in cpu.stat: {out}")


def psql(db_name, sql):
    return sh(["docker", "exec", db_name, "psql", "-U", "scheduler", "-d", "scheduler", "-Atc", sql]).stdout.strip()


def reset_pg_stats(db_name):
    psql(db_name, "create extension if not exists pg_stat_statements;")
    psql(db_name, "select pg_stat_statements_reset();")


def read_pg_stats(db_name):
    rows = psql(
        db_name,
        "select coalesce(sum(calls), 0), coalesce(round(sum(total_exec_time)::numeric, 2), 0) "
        "from pg_stat_statements "
        "where dbid = (select oid from pg_database where datname = 'scheduler') "
        "and query not like '%pg_stat_statements%' and query not like 'select 1%';",
    )
    parts = rows.split("|")
    total_calls = int(parts[0]) if parts and parts[0] else 0
    total_exec_ms = float(parts[1]) if len(parts) > 1 and parts[1] else 0.0
    top = psql(
        db_name,
        "select calls, round(total_exec_time::numeric, 2), left(regexp_replace(query, '\\s+', ' ', 'g'), 100) "
        "from pg_stat_statements "
        "where dbid = (select oid from pg_database where datname = 'scheduler') "
        "and query not like '%pg_stat_statements%' "
        "order by calls desc limit 8;",
    )
    return total_calls, total_exec_ms, top.splitlines() if top else []


def seed_idle_schedules(db_name, count):
    psql(
        db_name,
        f"insert into schedules (id, name, command, interval_seconds, timezone, env, retries, time_limit_seconds, state, created_at, next_due_at) "
        f"select gen_random_uuid(), 'idle-' || g, 'true', 3600, 'UTC', '{{}}'::jsonb, 0, 3600, 'active', now(), now() + interval '1 hour' "
        f"from generate_series(1, {count}) g;",
    )
    psql(db_name, "analyze schedules; analyze occurrences;")


def read_latencies_ms(db_name, since_iso):
    out = psql(
        db_name,
        f"select round((extract(epoch from (started_at - due_at)) * 1000)::numeric, 2) "
        f"from attempts where started_at >= '{since_iso}'::timestamptz and result is not null order by started_at;",
    )
    vals = [float(x) for x in out.splitlines() if x.strip()]
    if not vals:
        return {"count": 0, "median_ms": None, "p95_ms": None, "max_ms": None}
    vals_sorted = sorted(vals)
    p95_idx = min(len(vals_sorted) - 1, math.ceil(0.95 * len(vals_sorted)) - 1)
    return {
        "count": len(vals),
        "median_ms": round(statistics.median(vals_sorted), 1),
        "p95_ms": round(vals_sorted[p95_idx], 1),
        "max_ms": round(vals_sorted[-1], 1),
        "min_ms": round(vals_sorted[0], 1),
    }


def main():
    if len(sys.argv) != 7:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    run_id, mode, poll_ms, max_sleep_ms, scenario, out_json = sys.argv[1:]
    prefix = f"scheduler-audit-q15-{run_id}"
    net = f"{prefix}-net"
    data_vol = f"{prefix}-data"
    db_vol = f"{prefix}-db"
    db_name = f"{prefix}-db"
    app_name = f"{prefix}-app"
    db_url = f"postgres://scheduler:scheduler@{db_name}:5432/scheduler"

    def cleanup():
        for c in (app_name, db_name):
            subprocess.run(["docker", "rm", "-f", c], capture_output=True)
        subprocess.run(["docker", "network", "rm", net], capture_output=True)
        for v in (data_vol, db_vol):
            subprocess.run(["docker", "volume", "rm", "-f", v], capture_output=True)

    cleanup()
    try:
        sh(["docker", "network", "create", net])
        sh(["docker", "volume", "create", data_vol])
        sh(["docker", "volume", "create", db_vol])
        sh([
            "docker", "run", "-d", "--name", db_name,
            "--network", net,
            "-e", "POSTGRES_USER=scheduler",
            "-e", "POSTGRES_PASSWORD=scheduler",
            "-e", "POSTGRES_DB=scheduler",
            "-v", f"{db_vol}:/var/lib/postgresql/data",
            "postgres:17-alpine",
            "-c", "shared_preload_libraries=pg_stat_statements",
            "-c", "pg_stat_statements.track=all",
        ])

        app_cmd = [
            "docker", "run", "-d", "--name", app_name,
            "--network", net,
            "--init",
            "--cap-drop", "ALL",
            "--cap-add", "SETUID",
            "--cap-add", "SETGID",
            "--security-opt", "no-new-privileges:true",
            "--pids-limit", "4196",
            "-v", f"{data_vol}:/data",
            "-p", "127.0.0.1:0:3000",
            "-e", "HOST=0.0.0.0",
            "-e", "PORT=3000",
            "-e", f"DATABASE_URL={db_url}",
            "-e", "PLACES=8",
            "-e", "PROCESSES_PER_COMMAND=512",
            "-e", f"WAIT_MODE={mode}",
            "-e", f"POLL_MS={poll_ms}",
            "-e", f"MAX_SLEEP_MS={max_sleep_ms}",
        ]
        if scenario == "recovery":
            app_cmd += ["-e", "ENABLE_TEST_CLOCK=1"]
        app_cmd.append(IMAGE)
        sh(app_cmd)
        port = int(sh(["docker", "port", app_name, "3000/tcp"]).stdout.strip().rsplit(":", 1)[1])
        wait_healthz(port, 200, timeout=30)

        result = {
            "run_id": run_id,
            "mode": mode,
            "poll_ms": int(poll_ms),
            "max_sleep_ms": int(max_sleep_ms),
            "scenario": scenario,
        }

        if scenario in ("idle100", "idle1000"):
            n = 100 if scenario == "idle100" else 1000
            seed_idle_schedules(db_name, n)
            # Restart app cleanly so it discovers the seeded schedules on startup without HTTP overhead
            sh(["docker", "restart", app_name])
            port = int(sh(["docker", "port", app_name, "3000/tcp"]).stdout.strip().rsplit(":", 1)[1])
            wait_healthz(port, 200, timeout=30)
            time.sleep(1.5)
            reset_pg_stats(db_name)
            db_u0 = read_cpu_usec(db_name)
            app_u0 = read_cpu_usec(app_name)
            t0 = time.monotonic()
            time.sleep(DURATION_S)
            elapsed = time.monotonic() - t0
            db_u1 = read_cpu_usec(db_name)
            app_u1 = read_cpu_usec(app_name)
            calls, exec_ms, top = read_pg_stats(db_name)
            explain = psql(
                db_name,
                "explain (analyze, format text) select id, open.due_at is not null from schedules "
                "left join occurrences open on open.schedule_id = id and open.outcome is null "
                "where state = 'active' and (open.due_at is not null or next_due_at <= now()) order by next_due_at;",
            )
            result.update({
                "elapsed_s": round(elapsed, 3),
                "pg_cpu_pct": round((db_u1 - db_u0) / (elapsed * 1_000_000) * 100, 3),
                "app_cpu_pct": round((app_u1 - app_u0) / (elapsed * 1_000_000) * 100, 3),
                "total_queries": calls,
                "qps": round(calls / elapsed, 2),
                "pg_exec_ms": exec_ms,
                "top_queries": top,
                "explain_findWork": explain.splitlines()[:8],
            })

        elif scenario in ("load20", "single1"):
            n = 20 if scenario == "load20" else 1
            for i in range(n):
                st, _ = http_req(port, "POST", "/schedules", {
                    "name": f"s-{i}",
                    "intervalSeconds": 1,
                    "command": "true",
                })
                assert st == 201, f"create schedule {i} failed: {st}"
                if n > 1:
                    time.sleep(0.045)
            time.sleep(2.0)
            since_iso = psql(db_name, "select to_char(now() at time zone 'UTC', 'YYYY-MM-DD\"T\"HH24:MI:SS.MS\"Z\"');")
            reset_pg_stats(db_name)
            db_u0 = read_cpu_usec(db_name)
            app_u0 = read_cpu_usec(app_name)
            t0 = time.monotonic()
            time.sleep(DURATION_S)
            elapsed = time.monotonic() - t0
            db_u1 = read_cpu_usec(db_name)
            app_u1 = read_cpu_usec(app_name)
            calls, exec_ms, top = read_pg_stats(db_name)
            time.sleep(0.5)
            lat = read_latencies_ms(db_name, since_iso)
            result.update({
                "elapsed_s": round(elapsed, 3),
                "pg_cpu_pct": round((db_u1 - db_u0) / (elapsed * 1_000_000) * 100, 3),
                "app_cpu_pct": round((app_u1 - app_u0) / (elapsed * 1_000_000) * 100, 3),
                "total_queries": calls,
                "qps": round(calls / elapsed, 2),
                "pg_exec_ms": exec_ms,
                "latency": lat,
                "top_queries": top,
            })

        elif scenario == "recovery":
            rec = {}
            # (a) SIGKILL mid-run
            st, s_kill = http_req(port, "POST", "/schedules", {
                "name": "rec-kill",
                "intervalSeconds": 2,
                "command": "printf 'START %s\\n' \"$SCHEDULER_IDEMPOTENCY_KEY\" >> /data/rec-kill.log; sleep 3; printf 'END %s\\n' \"$SCHEDULER_IDEMPOTENCY_KEY\" >> /data/rec-kill.log",
            })
            assert st == 201
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline:
                if "START " in sh(["docker", "exec", app_name, "cat", "/data/rec-kill.log"], check=False).stdout:
                    break
                time.sleep(0.1)
            sh(["docker", "kill", "-s", "SIGKILL", app_name])
            t_restart = time.monotonic()
            sh(["docker", "start", app_name])
            port = int(sh(["docker", "port", app_name, "3000/tcp"]).stdout.strip().rsplit(":", 1)[1])
            wait_healthz(port, 200, timeout=20)
            t_ready = time.monotonic()
            # Wait for recovered attempt to finish
            deadline = time.monotonic() + 12
            while time.monotonic() < deadline:
                if "END " in sh(["docker", "exec", app_name, "cat", "/data/rec-kill.log"], check=False).stdout:
                    break
                time.sleep(0.1)
            _, h_kill = http_req(port, "GET", f"/schedules/{s_kill['id']}/history?limit=5")
            psql(db_name, f"update schedules set state='deleted' where id='{s_kill['id']}';")
            time.sleep(0.5)
            rec["after_kill"] = {
                "ready_ms": round((t_ready - t_restart) * 1000, 1),
                "log": sh(["docker", "exec", app_name, "cat", "/data/rec-kill.log"]).stdout.splitlines(),
                "entries": h_kill["entries"],
            }

            # (b) 10s without database
            st, s_db = http_req(port, "POST", "/schedules", {
                "name": "rec-db",
                "intervalSeconds": 2,
                "command": "printf 'RUN %s\\n' \"$SCHEDULER_IDEMPOTENCY_KEY\" >> /data/rec-db.log",
            })
            assert st == 201
            time.sleep(2.5)
            t_down = time.monotonic()
            sh(["docker", "stop", db_name])
            time.sleep(10.0)
            before_lines = len(sh(["docker", "exec", app_name, "cat", "/data/rec-db.log"], check=False).stdout.splitlines())
            t_up = time.monotonic()
            sh(["docker", "start", db_name])
            wait_healthz(port, 200, timeout=20)
            t_db_ready = time.monotonic()
            # Wait for next occurrence after DB return
            deadline = time.monotonic() + 10
            t_resumed_run = None
            while time.monotonic() < deadline:
                lines = sh(["docker", "exec", app_name, "cat", "/data/rec-db.log"], check=False).stdout.splitlines()
                if len(lines) > before_lines:
                    t_resumed_run = time.monotonic()
                    break
                time.sleep(0.05)
            _, h_db = http_req(port, "GET", f"/schedules/{s_db['id']}/history?limit=10")
            psql(db_name, f"update schedules set state='deleted' where id='{s_db['id']}';")
            time.sleep(0.5)
            rec["after_10s_db_outage"] = {
                "outage_s": round(t_up - t_down, 2),
                "healthz_ready_after_db_start_ms": round((t_db_ready - t_up) * 1000, 1),
                "first_run_after_healthz_ms": round((t_resumed_run - t_db_ready) * 1000, 1) if t_resumed_run else None,
                "log_lines": len(sh(["docker", "exec", app_name, "cat", "/data/rec-db.log"], check=False).stdout.splitlines()),
                "entries": h_db["entries"][:4],
            }

            # (c) Clock jump forward (+60s) on a 30s schedule
            st, s_fwd = http_req(port, "POST", "/schedules", {
                "name": "rec-clock-fwd",
                "intervalSeconds": 30,
                "command": "printf 'FWD %s\\n' \"$SCHEDULER_IDEMPOTENCY_KEY\" >> /data/rec-fwd.log",
            })
            assert st == 201
            time.sleep(1.5)  # App is now sleeping for up to MAX_SLEEP_MS (5s)
            t_jump = time.monotonic()
            st_c, clk_fwd = http_req(port, "POST", "/__clock", {"offsetMs": 60_000})
            assert st_c == 200
            deadline = time.monotonic() + 10
            t_fwd_ran = None
            while time.monotonic() < deadline:
                if "FWD " in sh(["docker", "exec", app_name, "cat", "/data/rec-fwd.log"], check=False).stdout:
                    t_fwd_ran = time.monotonic()
                    break
                time.sleep(0.05)
            psql(db_name, f"update schedules set state='deleted' where id='{s_fwd['id']}';")
            rec["clock_jump_forward_60s"] = {
                "clock_reply": clk_fwd,
                "detected_and_ran_ms": round((t_fwd_ran - t_jump) * 1000, 1) if t_fwd_ran else None,
            }

            # (d) Clock jump backward (-60s) on a 3s schedule
            st, s_back = http_req(port, "POST", "/schedules", {
                "name": "rec-clock-back",
                "intervalSeconds": 3,
                "command": "printf 'BACK %s\\n' \"$SCHEDULER_IDEMPOTENCY_KEY\" >> /data/rec-back.log",
            })
            assert st == 201
            time.sleep(0.8)  # App is sleeping ~2.2s until T+3s
            st_c, clk_back = http_req(port, "POST", "/__clock", {"offsetMs": 0})  # -60s relative to +60s!
            assert st_c == 200
            reset_pg_stats(db_name)
            time.sleep(5.5)  # Past original 3s sleep; must NOT fire early and must NOT spin!
            premature = sh(["docker", "exec", app_name, "cat", "/data/rec-back.log"], check=False).stdout.splitlines()
            calls_back, _, _ = read_pg_stats(db_name)
            # Now restore clock past due time (+65s) and verify it runs promptly
            t_restore = time.monotonic()
            http_req(port, "POST", "/__clock", {"offsetMs": 65_000})
            deadline = time.monotonic() + 10
            t_back_ran = None
            while time.monotonic() < deadline:
                if "BACK " in sh(["docker", "exec", app_name, "cat", "/data/rec-back.log"], check=False).stdout:
                    t_back_ran = time.monotonic()
                    break
                time.sleep(0.05)
            rec["clock_jump_backward_60s"] = {
                "clock_reply": clk_back,
                "premature_runs_in_5_5s": len(premature),
                "queries_during_5_5s_wait": calls_back,
                "ran_after_time_caught_up_ms": round((t_back_ran - t_restore) * 1000, 1) if t_back_ran else None,
            }
            result["recovery"] = rec

        with open(out_json, "w") as f:
            json.dump(result, f, indent=2)
        print(json.dumps({k: v for k, v in result.items() if k not in ("top_queries", "explain_findWork", "recovery")}), flush=True)
        if "recovery" in result:
            print("RECOVERY:", json.dumps(result["recovery"], indent=2), flush=True)
    finally:
        cleanup()


if __name__ == "__main__":
    main()
