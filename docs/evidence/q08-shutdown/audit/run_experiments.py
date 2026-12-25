#!/usr/bin/env python3
"""Live experiments on scheduler commit 5570a36 for Q08-architect-71."""
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

IMAGE = "scheduler-audit-q08s:5570a36"
NET = "scheduler-audit-sd1-net"
DATA_VOL = "scheduler-audit-sd1-data"
DB_VOL = "scheduler-audit-sd1-db"
DB_NAME = "scheduler-audit-sd1-db"
APP1_NAME = "scheduler-audit-sd1-app1"
APP2_NAME = "scheduler-audit-sd1-app2"
HOLDER_NAME = "scheduler-audit-sd1-holder"
DB_URL = f"postgres://scheduler:scheduler@{DB_NAME}:5432/scheduler"


def sh(cmd, check=True, timeout=60):
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if check and res.returncode != 0:
        raise RuntimeError(f"cmd failed ({res.returncode}): {cmd}\nstdout: {res.stdout}\nstderr: {res.stderr}")
    return res


def cleanup():
    for name in [HOLDER_NAME, APP2_NAME, APP1_NAME, DB_NAME]:
        subprocess.run(["docker", "rm", "-f", name], capture_output=True)
    subprocess.run(["docker", "network", "rm", NET], capture_output=True)
    for vol in [DATA_VOL, DB_VOL]:
        subprocess.run(["docker", "volume", "rm", "-f", vol], capture_output=True)


def http_req(port, method, path, body=None, timeout=15):
    url = f"http://127.0.0.1:{port}{path}"
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Content-Type": "application/json"} if body is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dt = (time.monotonic() - t0) * 1000
            raw = resp.read().decode()
            return resp.status, json.loads(raw) if raw else None, round(dt, 1)
    except urllib.error.HTTPError as e:
        dt = (time.monotonic() - t0) * 1000
        raw = e.read().decode()
        try:
            parsed = json.loads(raw)
        except Exception:
            parsed = raw
        return e.code, parsed, round(dt, 1)
    except Exception as e:
        dt = (time.monotonic() - t0) * 1000
        return -1, str(e), round(dt, 1)


def wait_healthz(port, target=200, timeout=30):
    deadline = time.monotonic() + timeout
    last = None
    while time.monotonic() < deadline:
        code, body, dt = http_req(port, "GET", "/healthz", timeout=5)
        last = (code, body, dt)
        if code == target:
            return last
        time.sleep(0.2)
    raise RuntimeError(f"healthz did not reach {target} in {timeout}s, last={last}")


def read_data_file(path):
    res = sh(["docker", "exec", APP1_NAME, "cat", path], check=False)
    return res.stdout if res.returncode == 0 else ""


def wait_log_contains(path, substr, timeout=20):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        txt = read_data_file(path)
        if substr in txt:
            return txt
        time.sleep(0.15)
    raise RuntimeError(f"{path} did not contain {substr!r} within {timeout}s; got: {read_data_file(path)!r}")


def start_app(name, host_port=None):
    cmd = [
        "docker", "run", "-d", "--name", name,
        "--network", NET,
        "--init",
        "--cap-drop", "ALL",
        "--cap-add", "SETUID",
        "--cap-add", "SETGID",
        "--security-opt", "no-new-privileges:true",
        "--pids-limit", "4196",
        "-v", f"{DATA_VOL}:/data",
        "-e", "HOST=0.0.0.0",
        "-e", "PORT=3000",
        "-e", f"DATABASE_URL={DB_URL}",
        "-e", "PLACES=8",
        "-e", "PROCESSES_PER_COMMAND=512",
    ]
    if host_port is not None:
        cmd += ["-p", f"127.0.0.1:{host_port}:3000"]
    cmd.append(IMAGE)
    sh(cmd)
    if host_port is not None:
        out = sh(["docker", "port", name, "3000/tcp"]).stdout.strip()
        return int(out.rsplit(":", 1)[1])
    return None


def main():
    report = {}
    cleanup()
    try:
        sh(["docker", "network", "create", NET])
        sh(["docker", "volume", "create", DATA_VOL])
        sh(["docker", "volume", "create", DB_VOL])
        sh([
            "docker", "run", "-d", "--name", DB_NAME,
            "--network", NET,
            "-e", "POSTGRES_USER=scheduler",
            "-e", "POSTGRES_PASSWORD=scheduler",
            "-e", "POSTGRES_DB=scheduler",
            "-v", f"{DB_VOL}:/var/lib/postgresql/data",
            "postgres:17-alpine",
        ])
        port = start_app(APP1_NAME, host_port=0)
        print(f"Started {APP1_NAME} on 127.0.0.1:{port}", flush=True)
        h0 = wait_healthz(port, 200, timeout=30)
        print(f"Initial healthz: {h0}", flush=True)

        # === EXP 1: SIGTERM on 5570a36 ===
        print("\n=== EXP 1: SIGTERM ===", flush=True)
        st, s1, _ = http_req(port, "POST", "/schedules", {
            "name": "exp1-sigterm",
            "intervalSeconds": 2,
            "command": "printf 'START %s %s\\n' \"$SCHEDULER_IDEMPOTENCY_KEY\" \"$(date +%s.%N)\" >> /data/exp1.log; sleep 4; printf 'END %s %s\\n' \"$SCHEDULER_IDEMPOTENCY_KEY\" \"$(date +%s.%N)\" >> /data/exp1.log",
        })
        assert st == 201, f"create S1 failed: {st} {s1}"
        s1_id = s1["id"]
        wait_log_contains("/data/exp1.log", "START ", timeout=10)
        t_stop = time.monotonic()
        sh(["docker", "stop", "-t", "10", APP1_NAME])
        stop_ms = round((time.monotonic() - t_stop) * 1000, 1)
        exit_code = sh(["docker", "inspect", "-f", "{{.State.ExitCode}}", APP1_NAME]).stdout.strip()
        # Start container again to inspect /data/exp1.log and recovery
        sh(["docker", "start", APP1_NAME])
        port = int(sh(["docker", "port", APP1_NAME, "3000/tcp"]).stdout.strip().rsplit(":", 1)[1])
        wait_healthz(port, 200, timeout=20)
        log_after_restart = read_data_file("/data/exp1.log")
        # Wait for the recovered attempt to complete (4s)
        wait_log_contains("/data/exp1.log", "END ", timeout=12)
        log_final = read_data_file("/data/exp1.log")
        _, hist1, _ = http_req(port, "GET", f"/schedules/{s1_id}/history?limit=10")
        report["exp1_sigterm"] = {
            "stop_duration_ms": stop_ms,
            "container_exit_code": int(exit_code),
            "log_right_after_restart": log_after_restart.splitlines(),
            "log_after_recovery": log_final.splitlines(),
            "history": hist1,
        }
        print(f"Exp 1 stop_ms={stop_ms} exit_code={exit_code}", flush=True)
        # Clean S1 from DB so it doesn't interfere with Exp 2/3 (or pause? 5570a36 has no pause route yet! Let's update state='deleted' directly in DB for clean isolation)
        sh(["docker", "exec", DB_NAME, "psql", "-U", "scheduler", "-d", "scheduler", "-c",
            f"update schedules set state='deleted' where id='{s1_id}';"])
        time.sleep(0.5)

        # === EXP 2: 20s without PostgreSQL on 5570a36 ===
        print("\n=== EXP 2: 20s DB OUTAGE ===", flush=True)
        pid_before = sh(["docker", "inspect", "-f", "{{.State.Pid}}", APP1_NAME]).stdout.strip()
        st, s2, _ = http_req(port, "POST", "/schedules", {
            "name": "exp2-outage",
            "intervalSeconds": 2,
            "command": "printf 'START %s\\n' \"$SCHEDULER_IDEMPOTENCY_KEY\" >> /data/exp2.log; (sleep 45 &) ; sleep 2.5; printf 'END %s\\n' \"$SCHEDULER_IDEMPOTENCY_KEY\" >> /data/exp2.log",
        })
        assert st == 201, f"create S2 failed: {st} {s2}"
        s2_id = s2["id"]
        s2_uid = sh(["docker", "exec", DB_NAME, "psql", "-U", "scheduler", "-d", "scheduler", "-Atc",
                     f"select user_number from schedules where id='{s2_id}';"]).stdout.strip()
        wait_log_contains("/data/exp2.log", "START ", timeout=10)
        t_outage = time.monotonic()
        sh(["docker", "stop", DB_NAME])
        print("DB stopped", flush=True)
        # Wait 4s so the 2.5s command finishes while DB is down
        time.sleep(4.0)
        log_mid_outage = read_data_file("/data/exp2.log")
        # Check whether helper process of s2_uid was cleaned up during outage!
        ps_uid = sh(["docker", "exec", APP1_NAME, "sh", "-c",
                     f"grep -l '^Uid:[[:space:]]*{s2_uid}\\b' /proc/[0-9]*/status 2>/dev/null || true"]).stdout.strip()
        h_out = http_req(port, "GET", "/healthz", timeout=10)
        g_out = http_req(port, "GET", "/schedules", timeout=12)
        p_out = http_req(port, "POST", "/schedules", {"name": "during-outage", "intervalSeconds": 10, "command": "true"}, timeout=12)
        elapsed = time.monotonic() - t_outage
        if elapsed < 20.0:
            time.sleep(20.0 - elapsed)
        outage_secs = round(time.monotonic() - t_outage, 2)
        pid_after = sh(["docker", "inspect", "-f", "{{.State.Pid}}", APP1_NAME]).stdout.strip()
        sh(["docker", "start", DB_NAME])
        print(f"DB restarted after {outage_secs}s", flush=True)
        h_back = wait_healthz(port, 200, timeout=20)
        # Wait 4s for saved result + latest due time to run
        time.sleep(4.0)
        # Delete S2 in DB to freeze history cleanly
        sh(["docker", "exec", DB_NAME, "psql", "-U", "scheduler", "-d", "scheduler", "-c",
            f"update schedules set state='deleted' where id='{s2_id}';"])
        time.sleep(3.0)
        log_after_outage = read_data_file("/data/exp2.log")
        _, hist2, _ = http_req(port, "GET", f"/schedules/{s2_id}/history?limit=10")
        report["exp2_db_outage"] = {
            "outage_seconds": outage_secs,
            "app_pid_before": pid_before,
            "app_pid_after": pid_after,
            "same_process": pid_before == pid_after,
            "uid_procs_during_outage": ps_uid.splitlines() if ps_uid else [],
            "log_mid_outage": log_mid_outage.splitlines(),
            "healthz_during_outage": {"status": h_out[0], "body": h_out[1], "ms": h_out[2]},
            "get_schedules_during_outage": {"status": g_out[0], "body": g_out[1], "ms": g_out[2]},
            "post_schedule_during_outage": {"status": p_out[0], "body": p_out[1], "ms": p_out[2]},
            "healthz_after_db_back": {"status": h_back[0], "ms": h_back[2]},
            "log_after_outage": log_after_outage.splitlines(),
            "history": hist2,
        }
        print(f"Exp 2 same_pid={pid_before == pid_after}, uid_left={len(report['exp2_db_outage']['uid_procs_during_outage'])}, healthz={h_out[0]}({h_out[2]}ms)", flush=True)

        # === EXP 3a: Second instance on 5570a36 ===
        print("\n=== EXP 3a: SECOND INSTANCE ON 5570a36 ===", flush=True)
        st, s3, _ = http_req(port, "POST", "/schedules", {
            "name": "exp3-second-instance",
            "intervalSeconds": 2,
            "command": "me=\"$(hostname):$$\"; printf 'START %s %s %s\\n' \"$me\" \"$SCHEDULER_IDEMPOTENCY_KEY\" \"$(date +%s.%3N)\" >> /data/exp3.log; sleep 5; printf 'END %s %s %s\\n' \"$me\" \"$SCHEDULER_IDEMPOTENCY_KEY\" \"$(date +%s.%3N)\" >> /data/exp3.log",
        })
        assert st == 201, f"create S3 failed: {st} {s3}"
        s3_id = s3["id"]
        wait_log_contains("/data/exp3.log", "START ", timeout=10)
        # Immediately start second instance against same DB!
        port2 = start_app(APP2_NAME, host_port=0)
        wait_healthz(port2, 200, timeout=15)
        time.sleep(6.5)
        sh(["docker", "exec", DB_NAME, "psql", "-U", "scheduler", "-d", "scheduler", "-c",
            f"update schedules set state='deleted' where id='{s3_id}';"])
        sh(["docker", "rm", "-f", APP2_NAME])
        time.sleep(1.0)
        log3 = read_data_file("/data/exp3.log")
        _, hist3, _ = http_req(port, "GET", f"/schedules/{s3_id}/history?limit=10")
        report["exp3a_second_instance"] = {
            "log": log3.splitlines(),
            "history": hist3,
        }
        print(f"Exp 3a log lines: {len(log3.splitlines())}", flush=True)

        # === EXP 3b: PostgreSQL session advisory lock on SIGKILL vs network disconnect ===
        print("\n=== EXP 3b: ADVISORY LOCK RELEASE ===", flush=True)
        keepalive = sh(["docker", "exec", DB_NAME, "psql", "-U", "scheduler", "-d", "scheduler", "-Atc",
                        "select name || '=' || setting || coalesce(unit,'') from pg_settings where name like 'tcp_keepalives_%';"]).stdout.strip().splitlines()

        def start_holder():
            sh(["docker", "rm", "-f", HOLDER_NAME], check=False)
            js = (
                "import pg from 'pg';"
                "const c = new pg.Client({ connectionString: process.env.DATABASE_URL, keepAlive: true });"
                "await c.connect();"
                "const r = await c.query('select pg_try_advisory_lock(777001) as ok');"
                "console.log('LOCK=' + r.rows[0].ok);"
                "setInterval(() => {}, 60000);"
            )
            sh([
                "docker", "run", "-d", "--name", HOLDER_NAME, "--network", NET,
                "-e", f"DATABASE_URL={DB_URL}",
                IMAGE, "node", "--input-type=module", "-e", js,
            ])
            for _ in range(50):
                res = sh(["docker", "logs", HOLDER_NAME], check=False)
                if "LOCK=true" in res.stdout:
                    return
                time.sleep(0.1)
            raise RuntimeError(f"holder failed to acquire advisory lock: stdout={res.stdout} stderr={res.stderr}")

        def probe_lock():
            out = sh(["docker", "exec", DB_NAME, "psql", "-U", "scheduler", "-d", "scheduler", "-Atc",
                      "select pg_try_advisory_lock(777001);"]).stdout.strip()
            return out == "t"

        # Case (i): SIGKILL
        start_holder()
        held_before_kill = not probe_lock()
        t_k = time.monotonic()
        sh(["docker", "kill", "-s", "SIGKILL", HOLDER_NAME])
        sigkill_ms = None
        while time.monotonic() - t_k < 10.0:
            if probe_lock():
                sigkill_ms = round((time.monotonic() - t_k) * 1000, 1)
                break
            time.sleep(0.05)
        sh(["docker", "rm", "-f", HOLDER_NAME], check=False)

        # Case (ii): Silent network disconnect (simulates crashed peer / partition without FIN/RST)
        start_holder()
        held_before_disc = not probe_lock()
        sh(["docker", "network", "disconnect", NET, HOLDER_NAME])
        disc_probes = []
        for sec in range(1, 7):
            time.sleep(1.0)
            disc_probes.append({"after_s": sec, "lock_free": probe_lock()})
        locks_row = sh(["docker", "exec", DB_NAME, "psql", "-U", "scheduler", "-d", "scheduler", "-Atc",
                        "select count(*) from pg_locks where locktype='advisory' and objid=777001 and granted;"]).stdout.strip()
        sh(["docker", "rm", "-f", HOLDER_NAME], check=False)

        report["exp3b_advisory_lock"] = {
            "pg_tcp_keepalives": keepalive,
            "sigkill_held_before": held_before_kill,
            "sigkill_release_ms": sigkill_ms,
            "disconnect_held_before": held_before_disc,
            "disconnect_probes": disc_probes,
            "advisory_locks_still_granted_after_6s_disconnect": int(locks_row),
        }
        print(f"Exp 3b sigkill_release_ms={sigkill_ms}, after_6s_disconnect_locks={locks_row}", flush=True)

        out_path = "/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/shutdown/live-results.json"
        with open(out_path, "w") as f:
            json.dump(report, f, indent=2)
        print(f"\nWrote {out_path}", flush=True)
    finally:
        cleanup()


if __name__ == "__main__":
    main()
