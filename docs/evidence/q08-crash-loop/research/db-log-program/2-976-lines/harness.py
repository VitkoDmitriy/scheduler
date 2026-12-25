#!/usr/bin/env python3
"""
Q08 Step 1 test harness (method.md draft 4 + Q08-architect-59 fixes).
- Mounts untouched service from architect-review-q08-cases/app/ with identical image,
  role (svc_app), rights (rights.sql), handover barrier (REVOKE CONNECT FROM PUBLIC,
  svc_app + wait for 0 sessions), and resource limits in BOTH --record and --no-record.
- Runs 20 Hz read-only snapshot poller (--record) and 4 Hz VM wall-vs-monotonic clock
  sampler (both arms) with raw unrounded timestamps.
Usage: python3 harness.py <work_dir> <prefix> [suite | --cases ...] [--record | --no-record]
"""
import argparse, datetime, hashlib, importlib.util, json, os, re, subprocess as sp, threading, time, urllib.request, uuid
from check import COMMON, workload_spec

HERE = os.path.dirname(os.path.abspath(__file__))
CASES_DIR = '/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/q08/architect-review-q08-cases'
APP = f'{CASES_DIR}/app'
RIGHTS_SQL = open(f'{HERE}/rights.sql').read()
RECORD_SQL = open(f'{HERE}/record.sql').read()
EXPORT_SQL = open(f'{HERE}/export.sql').read()

HARNESS_CFG = {
    'http_poll_interval_s': 1.0, 'snapshot_poll_interval_s': 0.05,
    'poll_timeout_s': 0.4, 'http_timeout_s': 1.5, 'ready_timeout_s': 0.5,
    'restart_wait_max_s': 20.0, 'killer_poll_s': 0.03, 'fixed_killer_poll_s': 0.02,
    'settle_poll_s': 0.15, 'settle_post_save_s': 1.2, 'settle_deadline_margin_s': 12.0,
    'min_ext_after_kw_s': 8.0, 'anchor_lead_s': 8, 'processes_per_schedule': 100,
    'first_user_base': 30000, 'first_user_stride': 30, 'clock_probe_interval_s': 15.0,
}
DOCKER_LIMITS = {
    'svc_memory': '144m', 'svc_pids': '1000', 'db_memory': '256m', 'db_pids': '200',
    'cpus': '1', 'db_max_connections': '200',
}
E_CLIENT = {
    'lost_start_s': 5.0, 'down_wait_timeout_s': 15.0, 'down_settle_s': 0.05,
    'down_hold_s': 0.5, 'retry_interval_s': 0.1, 'req_timeout_s': 2.0, 'client_cutoff_s': 38.0,
}
TIMETABLES = {
    'A': [0, 3, 18, 43, 80],
    'B': {'culprit1': [0, 6, 22, 47, 76], 'culprit2': [0, 3, 19, 44, 76]},
    'F': [0, 21, 46, 74],
}
RIGHTS = ['--cap-drop', 'ALL', '--cap-add', 'SETUID', '--cap-add', 'SETGID', '--security-opt', 'no-new-privileges']
SVC_LIMITS = ['--memory', DOCKER_LIMITS['svc_memory'], '--memory-swap', DOCKER_LIMITS['svc_memory'],
              '--pids-limit', DOCKER_LIMITS['svc_pids'], '--cpus', DOCKER_LIMITS['cpus']]
DB_LIMITS = ['--memory', DOCKER_LIMITS['db_memory'], '--memory-swap', DOCKER_LIMITS['db_memory'],
             '--pids-limit', DOCKER_LIMITS['db_pids'], '--cpus', DOCKER_LIMITS['cpus']]
CLK_JS = ("const f=()=>{const m0=process.hrtime.bigint();const w=Date.now();"
          "const m1=process.hrtime.bigint();console.log(w,Number(m0)/1e6,Number(m1)/1e6)};"
          "f();setInterval(f,250)")

def sh(*a, check=True, timeout=60, input_text=None):
    r = sp.run(a, input=input_text, capture_output=True, text=True, timeout=timeout)
    if check and r.returncode:
        raise RuntimeError(f'{a}: rc={r.returncode} stderr={r.stderr}')
    return r.stdout

def psql(db_c, dbname, sql=None, timeout=30, input_sql=None):
    if input_sql is not None:
        return sh('docker', 'exec', '-i', db_c, 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-d', dbname,
                  '-v', 'ON_ERROR_STOP=1', '-qAt', timeout=timeout, input_text=input_sql)
    return sh('docker', 'exec', db_c, 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-d', dbname,
              '-v', 'ON_ERROR_STOP=1', '-qAtc', sql, timeout=timeout)

def http_req(url, post=False, timeout=2.0):
    t_send = time.time()
    try:
        req = urllib.request.Request(url, method='POST' if post else 'GET')
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode()
            t_recv = time.time()
            return resp.status, json.loads(body or 'true'), t_send, t_recv, None
    except Exception as e:
        return None, None, t_send, time.time(), type(e).__name__ + ':' + str(e)[:60]

# --- Counted: observation endpoint / uptime helper ---
def up_time_between(t1, t2, outages):
    if t2 <= t1:
        return 0.0
    return max(0.0, (t2 - t1) - sum(max(0.0, min(t2, o['up_host_s']) - max(t1, o['kill_req_host_s']))
                                    for o in outages if o.get('kind') != 'final'))

def running_from_ledgers(d, ids, A, since_t):
    active = {}
    for nm in ids:
        try:
            lines = [l.split() for l in open(f'{d}/{nm}') if l.endswith('\n')]
        except Exception:
            continue
        cur = None
        for parts in lines:
            t_rel = int(parts[2]) / 1000.0 - A
            if t_rel <= since_t:
                continue
            due_s = round(int(parts[1]) / 1000.0 - A)
            if parts[0] == 'S':
                cur = due_s
            elif parts[0] == 'E' and cur == due_s:
                cur = None
        if cur is not None:
            active[nm] = cur
    return active

class VMClockProbe:
    def __init__(self, db_c):
        self.lock = threading.Lock()
        self.proc = sp.Popen(
            ['docker', 'exec', '-i', db_c, 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-d', 'postgres', '-qAt'],
            stdin=sp.PIPE, stdout=sp.PIPE, stderr=sp.DEVNULL, text=True, bufsize=1
        )
        self.sample('warmup')

    def sample(self, phase):
        with self.lock:
            t0 = time.time() * 1000.0
            self.proc.stdin.write("SELECT (extract(epoch from clock_timestamp()) * 1000)::text;\n")
            self.proc.stdin.flush()
            line = self.proc.stdout.readline().strip()
            t1 = time.time() * 1000.0
        t_vm = float(line)
        rtt = t1 - t0
        return {'phase': phase, 't_host_send_ms': t0, 't_host_recv_ms': t1, 't_vm_ms': t_vm,
                'rtt_ms': rtt, 'offset_mid_ms': t_vm - 0.5 * (t0 + t1), 'half_rtt_ms': 0.5 * rtt}

    def close(self):
        try:
            self.proc.stdin.close()
            self.proc.wait(timeout=3)
        except Exception:
            self.proc.kill()

class SnapshotPoller:
    """20 Hz read-only snapshot + WAL insert/flush LSN poller."""
    def __init__(self, db_c, dbname, out_path):
        self.out_path, self.stop_ev, self.count = out_path, threading.Event(), 0
        self.proc = sp.Popen(
            ['docker', 'exec', '-i', db_c, 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-d', dbname, '-qAt'],
            stdin=sp.PIPE, stdout=sp.PIPE, stderr=sp.DEVNULL, text=True, bufsize=1
        )
        self.proc.stdin.write("SET default_transaction_read_only = on;\n")
        self.proc.stdin.flush()
        self.thread = threading.Thread(target=self._run, daemon=True)

    def start(self):
        self.thread.start()

    def _run(self):
        # --- Counted: sampling SQL ---
        q1 = ("SELECT pg_current_snapshot()::text || ' ' || pg_current_wal_insert_lsn()::text "
              "|| ' ' || pg_current_wal_flush_lsn()::text;\n")
        q2 = "SELECT (extract(epoch from clock_timestamp()) * 1000)::text;\n"
        with open(self.out_path, 'w') as f:
            while not self.stop_ev.is_set():
                t0 = time.monotonic()
                try:
                    self.proc.stdin.write(q1)
                    self.proc.stdin.flush()
                    line1 = self.proc.stdout.readline().strip()
                    self.proc.stdin.write(q2)
                    self.proc.stdin.flush()
                    line2 = self.proc.stdout.readline().strip()
                except Exception:
                    break
                if not line1 or not line2:
                    break
                parts = line1.split(' ')
                if len(parts) == 3:
                    f.write(json.dumps({'snap': parts[0], 'written': parts[1], 'disk': parts[2],
                                        'at_vm_ms': float(line2)}) + '\n')
                    self.count += 1
                rem = HARNESS_CFG['snapshot_poll_interval_s'] - (time.monotonic() - t0)
                if rem > 0.002:
                    self.stop_ev.wait(rem)

    def stop(self):
        self.stop_ev.set()
        self.thread.join(timeout=3)
        try:
            self.proc.stdin.close()
            self.proc.wait(timeout=3)
        except Exception:
            self.proc.kill()

# --- Counted: start check, drain barrier and proof of settlement ---
def wait_svc_drained(db_c, dbname, timeout_s=5.0):
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        n = int(psql(db_c, dbname,
                     "SELECT count(*)::int FROM pg_stat_activity WHERE datname = current_database() "
                     "AND usename = 'svc_app'").strip())
        if n == 0:
            return 0
        time.sleep(0.05)
    return n

def query_start_proof(db_c, dbname):
    raw = psql(db_c, dbname, """
        SELECT jsonb_build_object(
            'fsync', current_setting('fsync'),
            'connect_revoked', NOT has_database_privilege('svc_app', current_database(), 'CONNECT'),
            'svc_conns', (SELECT count(*)::int FROM pg_stat_activity
                WHERE datname = current_database() AND usename = 'svc_app'),
            'tables', COALESCE((SELECT json_agg(json_build_object('name', cl.relname,
                'owner', pg_get_userbyid(cl.relowner), 'persistence', cl.relpersistence) ORDER BY cl.relname)
                FROM pg_class cl JOIN pg_namespace ns ON ns.oid = cl.relnamespace
                WHERE ns.nspname = 'public' AND cl.relkind IN ('r', 'p')), '[]'::json),
            'sequences', COALESCE((SELECT json_agg(json_build_object('name', cl.relname,
                'owner', pg_get_userbyid(cl.relowner)) ORDER BY cl.relname)
                FROM pg_class cl JOIN pg_namespace ns ON ns.oid = cl.relnamespace
                WHERE ns.nspname = 'public' AND cl.relkind = 'S'), '[]'::json),
            'extra_objects', (SELECT count(*)::int FROM pg_class cl JOIN pg_namespace ns ON ns.oid = cl.relnamespace
                WHERE (ns.nspname = 'public' AND cl.relkind NOT IN ('r', 'p', 'S', 'i', 'I'))
                   OR (ns.nspname LIKE 'pg_temp_%' AND pg_get_userbyid(cl.relowner) = 'svc_app')),
            'triggers', COALESCE((SELECT json_agg(json_build_object('table', c.relname, 'trigger', t.tgname,
                'enabled', t.tgenabled) ORDER BY c.relname, t.tgname) FROM pg_trigger t
                JOIN pg_class c ON c.oid = t.tgrelid JOIN pg_namespace n ON n.oid = c.relnamespace
                WHERE NOT t.tgisinternal AND n.nspname = 'public'), '[]'::json),
            'at_vm_ms', extract(epoch from clock_timestamp())::float8 * 1000
        )::text
    """).strip()
    return json.loads(raw)

def wait_no_open_tx(db_c, dbname, timeout_s=10.0):
    deadline, last = time.time() + timeout_s, None
    while time.time() < deadline:
        raw = psql(db_c, dbname, """
            SELECT json_build_object(
                'open_transactions', (SELECT count(*)::int FROM pg_stat_activity WHERE datname = current_database()
                    AND pid <> pg_backend_pid() AND xact_start IS NOT NULL),
                'prepared_xacts', (SELECT count(*)::int FROM pg_prepared_xacts WHERE database = current_database()),
                'snapshot_xmin', pg_snapshot_xmin(pg_current_snapshot())::text,
                'at_vm_ms', extract(epoch from clock_timestamp())::float8 * 1000
            )::text
        """).strip()
        last = json.loads(raw)
        if last['open_transactions'] == 0 and last['prepared_xacts'] == 0:
            return last
        time.sleep(0.05)
    return last

def dump_final_tables_norecord(db_c, dbname):
    raw = psql(db_c, dbname, input_sql="""
        BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY;
        SELECT json_build_object(
            'at_vm_ms', extract(epoch from clock_timestamp())::float8 * 1000,
            'snapshot', pg_current_snapshot()::text, 'fsync', current_setting('fsync'),
            'tables', COALESCE((SELECT json_agg(json_build_object('name', cl.relname, 'persistence', cl.relpersistence)
                ORDER BY cl.relname) FROM pg_class cl JOIN pg_namespace ns ON ns.oid = cl.relnamespace
                WHERE ns.nspname = 'public' AND cl.relkind IN ('r', 'p')), '[]'::json),
            'triggers', COALESCE((SELECT json_agg(json_build_object('table', cl.relname, 'trigger', tg.tgname,
                'enabled', tg.tgenabled) ORDER BY cl.relname, tg.tgname) FROM pg_trigger tg
                JOIN pg_class cl ON cl.oid = tg.tgrelid JOIN pg_namespace ns ON ns.oid = cl.relnamespace
                WHERE NOT tg.tgisinternal AND ns.nspname = 'public'), '[]'::json),
            'final_tables', json_build_object(
                'sched', COALESCE((SELECT json_agg(t ORDER BY t.id) FROM public.sched t), '[]'::json),
                'occ', COALESCE((SELECT json_agg(t ORDER BY t.sched, t.due) FROM public.occ t), '[]'::json),
                'attempt', COALESCE((SELECT json_agg(t ORDER BY t.n) FROM public.attempt t), '[]'::json),
                'gap', COALESCE((SELECT json_agg(t ORDER BY t.sched, t.first, t.last, t.count, t.why) FROM public.gap t), '[]'::json))
        )::text;
        COMMIT;
    """).strip()
    return json.loads(raw)

def run_case(idx, mode, kind, A, W, P, RUN, db_c, db_settings, record_enabled, clock_probe, no_kills=False, fixture=None, case_id=None):
    spec = workload_spec(kind)
    dbname = f'd{idx}'
    tag = case_id or f'{idx}-{mode}-{kind}{"-" + fixture if fixture else ""}{"-calm" if no_kills else ""}'
    d = f'{W}/{tag}'
    os.makedirs(d, exist_ok=True)
    os.chmod(d, 0o777)
    c = f'{P}-{idx}'
    scheds = spec['schedules']
    ids = [s['name'] for s in scheds]
    culprit_specs = [s for s in scheds if s['role'] == 'culprit']
    culprit_names = [s['name'] for s in culprit_specs]
    periods = {s['name']: s['period_s'] * 1000 for s in scheds}
    cmds = {s['name']: f'sleep {s["dur_s"]}; echo "E $DUE $(date +%s%3N) 0" >> /ledger/{s["name"]}; exit 0' for s in scheds}
    limit_ms, slots, is_e, kill_window = int(spec['time_limit_s'] * 1000), spec['places'], kind.startswith('E-'), spec['kill_window_s']

    for i in ids:
        open(f'{d}/{i}', 'w').close()
        os.chmod(f'{d}/{i}', 0o666)
    if is_e and kind.endswith('-lost'):
        open(f'{d}/kill-on-change-reply', 'w').close()

    env_args = [
        '-e', f'FIRST_USER={HARNESS_CFG["first_user_base"] + idx * HARNESS_CFG["first_user_stride"]}',
        '-e', f'ANCHOR={A * 1000}', '-e', f'SLOTS={slots}', '-e', f'LIMIT={limit_ms}',
        '-e', f'PROCESSES={HARNESS_CFG["processes_per_schedule"]}', '-e', f'MODE={mode}',
        '-e', f'DB=postgres://svc_app:x@{db_c}/{dbname}', '-e', f'PERIODS={json.dumps(periods)}',
        '-e', f'COMMANDS={json.dumps(cmds)}', '-e', f'TIMETABLES={json.dumps(TIMETABLES)}',
    ]
    if fixture:
        env_args += ['-e', f'FIXTURE={fixture}']

    sh('docker', 'run', '-d', '--init', '--label', RUN, *RIGHTS, *SVC_LIMITS,
       '--name', c, '--network', P, '-p', '127.0.0.1::3000',
       '-v', f'{APP}:/app:ro', '-v', f'{d}:/ledger', *env_args,
       'node:24-bookworm-slim', 'node', '/app/service.mjs')

    port_lock, docker_lock, base = threading.Lock(), threading.Lock(), [None]
    def get_base():
        with port_lock:
            if not base[0]:
                try:
                    p = sh('docker', 'port', c, '3000', check=True, timeout=5).strip().splitlines()[0]
                    base[0] = f'http://{p}/'
                except Exception:
                    return None
            return base[0]

    def reset_base():
        with port_lock:
            base[0] = None

    def inspect_instance():
        r = sp.run(['docker', 'inspect', '--format', '{{.State.Running}} {{.State.StartedAt}}', c],
                   capture_output=True, text=True, timeout=10)
        if r.returncode != 0:
            return False, None, None
        parts = r.stdout.strip().split(None, 1)
        if len(parts) != 2:
            return False, None, None
        m = re.match(r'^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})(?:\.(\d+))?Z$', parts[1])
        epoch = None
        if m:
            dt = datetime.datetime.strptime(m.group(1), '%Y-%m-%dT%H:%M:%S').replace(tzinfo=datetime.timezone.utc)
            epoch = dt.timestamp() + (float('0.' + m.group(2)) if m.group(2) else 0.0)
        return parts[0] == 'true', parts[1], epoch

    at = lambda: time.time() - A
    while at() < -1.0:
        b = get_base()
        if b:
            st, _, _, _, _ = http_req(f'{b}', timeout=HARNESS_CFG['ready_timeout_s'])
            if st == 200:
                break
        time.sleep(0.05)
    assert at() < 0, f'{tag}: service did not finish setup() before anchor'

    # --- Counted: handover barrier & rights assertions (identical in both arms) ---
    sched_before = int(psql(db_c, dbname, 'SELECT count(*)::int FROM public.sched').strip())
    assert sched_before == 0, f'{tag}: expected 0 schedules before handover, got {sched_before}'
    psql(db_c, 'postgres', f'REVOKE CONNECT ON DATABASE {dbname} FROM PUBLIC, svc_app;')
    psql(db_c, dbname, input_sql=RIGHTS_SQL)
    drained = wait_svc_drained(db_c, dbname)
    assert drained == 0, f'{tag}: {drained} svc_app sessions survived handover drain'
    if record_enabled:
        psql(db_c, dbname, input_sql=RECORD_SQL)
    st_info = query_start_proof(db_c, dbname)
    psql(db_c, 'postgres', f'GRANT CONNECT ON DATABASE {dbname} TO svc_app;')
    record_proof = {'start': {'installed': record_enabled, 'sched_rows_before': sched_before, **st_info}}

    snap_poller = None
    if record_enabled:
        snap_poller = SnapshotPoller(db_c, dbname, f'{d}/snapshots.jsonl')
        snap_poller.start()

    for i in ids:
        while at() < 0:
            b = get_base()
            if b:
                st, _, _, _, _ = http_req(f'{b}{i}/create', post=True)
                if st == 200:
                    break
            time.sleep(0.05)
    assert at() < 0, f'{tag}: schedules not created before anchor'

    clock_probes = [clock_probe.sample('start')]
    http_polls, first_with_recv, stop_flag = [], {}, threading.Event()
    kill_records, extra_kill_ts, outages, kill_errors = [], [], [], []
    down_event, last_kill_t_ref = threading.Event(), [-1e9]

    def wait_ready(t_ref):
        # --- Counted: restart readiness test ---
        while at() < t_ref + HARNESS_CFG['restart_wait_max_s']:
            b3 = get_base()
            if b3:
                st3, _, _, tr3, _ = http_req(f'{b3}', timeout=HARNESS_CFG['ready_timeout_s'])
                if st3 == 200:
                    return tr3 - A, False
            time.sleep(0.05)
        return at(), True

    def perform_kill(trigger, started_at, trig_due_s=None):
        with docker_lock:
            cur_running, cur_started_at, _ = inspect_instance()
            if started_at is not None and (not cur_running or cur_started_at != started_at):
                return None
            if not cur_running:
                return None
            t_req = at()
            rk = sp.run(['docker', 'kill', '-s', 'KILL', c], capture_output=True, text=True, timeout=15)
            if rk.returncode != 0 and 'is not running' not in rk.stderr:
                kill_errors.append(f'kill rc={rk.returncode}: {rk.stderr.strip()[:80]}')
            kt = at()
            running_now = running_from_ledgers(d, ids, A, last_kill_t_ref[0])
            if trigger and trig_due_s is not None and trigger not in running_now:
                running_now[trigger] = trig_due_s
            last_kill_t_ref[0] = kt
            kill_records.append({'t_s': kt, 'trigger': trigger, 'running': running_now})
            reset_base()
            if is_e and kind.endswith('-down') and not down_event.is_set():
                down_event.set()
                time.sleep(E_CLIENT['down_hold_s'])
            rs = sp.run(['docker', 'start', c], capture_output=True, text=True, timeout=20)
            if rs.returncode != 0:
                kill_errors.append(f'start rc={rs.returncode}: {rs.stderr.strip()[:80]}')
        t_up, late = wait_ready(t_req)
        outages.append({'kind': 'injected', 'kill_req_host_s': t_req, 'kill_ret_host_s': kt,
                        'up_host_s': t_up, 'late': late})
        return kt

    def culprit_killer_thread():
        seen = {cs['name']: 0 for cs in culprit_specs}
        killed_dues = {cs['name']: set() for cs in culprit_specs}
        pending = {}
        while not stop_flag.is_set() and at() < kill_window:
            now_epoch = time.time()
            for cs in culprit_specs:
                cname = cs['name']
                try:
                    lines = [l for l in open(f'{d}/{cname}') if l.startswith('S ') and l.endswith('\n')]
                except Exception:
                    lines = []
                if len(lines) > seen[cname]:
                    seen[cname] = len(lines)
                    parts = lines[-1].split()
                    due_s = round(int(parts[1]) / 1000.0 - A)
                    if cs.get('first_only') and due_s in killed_dues[cname]:
                        continue
                    start_ts = int(parts[2]) / 1000.0
                    running_now, started_at, started_epoch = inspect_instance()
                    if not running_now or not started_at:
                        continue
                    if started_epoch is not None and started_epoch > start_ts + 0.05:
                        continue
                    if cs.get('first_only'):
                        killed_dues[cname].add(due_s)
                    pending[cname] = (start_ts + cs['fault_s'], started_at, due_s)
            due_now = [(ep, cn, sa, ds) for cn, (ep, sa, ds) in pending.items() if now_epoch >= ep]
            if due_now:
                due_now.sort()
                _, cname, st_at, due_s = due_now[0]
                del pending[cname]
                if at() < kill_window:
                    kt = perform_kill(cname, st_at, due_s)
                    if kt is not None:
                        pending = {k: v for k, v in pending.items() if v[1] != st_at}
            time.sleep(HARNESS_CFG['killer_poll_s'])

    def fixed_killer_thread():
        for target_s in spec['fixed_kill_times_s']:
            while not stop_flag.is_set() and at() < target_s:
                time.sleep(HARNESS_CFG['fixed_killer_poll_s'])
            if stop_flag.is_set():
                break
            perform_kill('fixed-timer', None, None)

    def poller_thread():
        next_clock, scheduled_untils = time.time() + HARNESS_CFG['clock_probe_interval_s'], set()
        def poll_one(sched_id):
            b = get_base()
            if not b:
                return None
            st, h, ts, tr, _ = http_req(f'{b}{sched_id}', timeout=HARNESS_CFG['poll_timeout_s'])
            if st != 200 or not h:
                return None
            saved_dues = sorted(a['due'] for a in h.get('attempts', []) if a.get('state') == 'success')
            saved_atts = [[a['attempt'], a['due'], a['state'], a.get('code'), a.get('ended')]
                          for a in h.get('attempts', []) if a.get('state') in ('success', 'failed')]
            for dm in saved_dues:
                due_s = round(dm / 1000.0 - A)
                if (sched_id, due_s) not in first_with_recv:
                    first_with_recv[(sched_id, due_s)] = tr - A
            http_polls.append({
                'sched': sched_id, 't_send_ms': ts * 1000.0, 't_recv_ms': tr * 1000.0, 'status': st,
                'state': h.get('state'), 'waiting': h.get('waiting'), 'awaiting': h.get('awaiting', []),
                'occ_dues_open': [o['due'] for o in h.get('occurrences', []) if o.get('state') == 'open'],
                'saved_dues': saved_dues, 'saved_attempts': saved_atts,
            })
            w = h.get('waiting')
            if w and w.get('until'):
                u_s, key_u = w['until'] / 1000.0, (sched_id, w['until'])
                if key_u not in scheduled_untils and u_s - time.time() > 0.15:
                    scheduled_untils.add(key_u)
                    def fire_near(sid=sched_id, target=u_s - 0.10):
                        dt_w = target - time.time()
                        if dt_w > 0:
                            stop_flag.wait(dt_w)
                        if not stop_flag.is_set():
                            poll_one(sid)
                    threading.Thread(target=fire_near, daemon=True).start()
            return w

        while not stop_flag.is_set():
            t_loop = time.time()
            if t_loop >= next_clock:
                clock_probes.append(clock_probe.sample('during'))
                next_clock = t_loop + HARNESS_CFG['clock_probe_interval_s']
            any_wait = any(poll_one(i) for i in ids)
            t_rel = at()
            interval = 0.35 if (any_wait or 16.0 <= t_rel <= 18.6) else HARNESS_CFG['http_poll_interval_s']
            time.sleep(max(0.05, interval - (time.time() - t_loop)))

    e_stats = None
    def e_client_thread():
        nonlocal e_stats
        action = 'pause' if '-pause-' in kind else 'delete'
        if kind.endswith('-down'):
            down_event.wait(timeout=E_CLIENT['down_wait_timeout_s'])
            time.sleep(E_CLIENT['down_settle_s'])
        else:
            while at() < E_CLIENT['lost_start_s'] and not stop_flag.is_set():
                time.sleep(0.05)
        t_req0 = at()
        tries, errs, confirmed_at, restarted_lost = 0, [], None, False
        while at() < E_CLIENT['client_cutoff_s'] and not stop_flag.is_set():
            tries += 1
            b = get_base()
            if not b:
                errs.append('down:no-port')
                time.sleep(E_CLIENT['retry_interval_s'])
                continue
            st, _, ts_r, tr, err = http_req(f'{b}culprit/{action}', post=True, timeout=E_CLIENT['req_timeout_s'])
            # --- Counted: E client success & lost-reply predicates ---
            if st == 200:
                confirmed_at = tr - A
                break
            errs.append(err or f'status-{st}')
            if kind.endswith('-lost') and os.path.exists(f'{d}/killed-once') and not restarted_lost:
                restarted_lost = True
                t_lost = at()
                with docker_lock:
                    extra_kill_ts.append(t_lost)
                    reset_base()
                    rs = sp.run(['docker', 'start', c], capture_output=True, text=True, timeout=20)
                    if rs.returncode != 0:
                        kill_errors.append(f'lost-reply start rc={rs.returncode}: {rs.stderr.strip()[:80]}')
                t_up_l, late_l = wait_ready(ts_r - A)
                outages.append({'kind': 'lost-reply', 'kill_req_host_s': ts_r - A, 'kill_ret_host_s': t_lost,
                                'up_host_s': t_up_l, 'late': late_l})
            time.sleep(E_CLIENT['retry_interval_s'])
        e_stats = {
            'action': action, 'variant': 'while-down' if kind.endswith('-down') else 'lost-reply',
            'req_start_s': t_req0, 'confirmed_at_s': confirmed_at,
            'confirm_latency_s': (confirmed_at - t_req0) if confirmed_at is not None else None,
            'attempts': tries, 'errors_before_confirm': errs,
            'first_attempt_failed': len(errs) > 0, 'killed_on_reply': os.path.exists(f'{d}/killed-once'),
        }

    kt = None if no_kills else threading.Thread(
        target=fixed_killer_thread if kind in ('C', 'D') else culprit_killer_thread, daemon=True)
    pt = threading.Thread(target=poller_thread, daemon=True)
    if kt:
        kt.start()
    pt.start()
    et = None

    if is_e or kind in ('C', 'D') or no_kills:
        if is_e:
            et = threading.Thread(target=e_client_thread, daemon=True)
            et.start()
        while at() < kill_window:
            time.sleep(0.1)
        window_end = at()
    else:
        while at() < kill_window:
            time.sleep(0.1)
        if kt:
            kt.join(timeout=HARNESS_CFG['restart_wait_max_s'] + 2.0)
        # --- Counted: observation endpoint / owed settlement calculation ---
        cap_up = max(COMMON['culprit_wait_floor_s'],
                     spec['k_culprits'] * (spec['time_limit_s'] + COMMON['cap_allowance_s']))
        margin = COMMON['culprit_save_max_s'] + HARNESS_CFG['settle_deadline_margin_s']
        ext_limit = kill_window + HARNESS_CFG['min_ext_after_kw_s']
        owed_by_c = {cn: {kr['running'][cn] for kr in kill_records if cn in kr['running']} for cn in culprit_names}
        allowed_by_c = {cn: COMMON['culprit_wait_floor_s'] for cn in culprit_names}
        for cn in culprit_names:
            c_ks = sorted(kr['t_s'] for kr in kill_records if cn in kr['running'])
            if c_ks:
                trouble_up = up_time_between(c_ks[0], c_ks[-1], outages)
                allowed_by_c[cn] = min(cap_up, max(COMMON['culprit_wait_floor_s'], trouble_up))
                last_out = next((o['up_host_s'] for o in outages if abs(o['kill_ret_host_s'] - c_ks[-1]) < 0.05),
                                c_ks[-1] + COMMON['restart_max_s'])
                ext_limit = max(ext_limit, last_out + allowed_by_c[cn] + margin)
        while at() < ext_limit:
            all_settled, b_now = True, get_base()
            for cn in culprit_names:
                if any((cn, d_s) not in first_with_recv for d_s in owed_by_c[cn]) or not b_now:
                    all_settled = False
                    if not b_now:
                        continue
                st, ch, _, _, _ = http_req(f'{b_now}{cn}', timeout=HARNESS_CFG['ready_timeout_s'])
                if st != 200 or not ch:
                    all_settled = False
                    continue
                for o in ch.get('occurrences', []):
                    d_s = round(o['due'] / 1000.0 - A)
                    if o.get('state') == 'open' and d_s < kill_window:
                        all_settled = False
                        o_atts = [a for a in ch.get('attempts', []) if round(a['due'] / 1000.0 - A) == d_s]
                        if not o_atts:
                            ps = [first_with_recv[(cn, pd)] for (sc2, pd) in first_with_recv if sc2 == cn and pd < d_s]
                            ref_t = max(max(ps) if ps else float(d_s), float(d_s))
                            out_a = sum(max(0.0, o2['up_host_s'] - max(ref_t, o2['kill_req_host_s']))
                                        for o2 in outages if o2['up_host_s'] > ref_t)
                            ext_limit = max(ext_limit, ref_t + out_a + allowed_by_c[cn] + margin)
                        elif o_atts[-1].get('state') == 'running' and o_atts[-1].get('begun'):
                            ext_limit = max(ext_limit, o_atts[-1]['begun'] / 1000.0 - A + margin)
            if all_settled and any(owed_by_c[cn] for cn in culprit_names):
                time.sleep(HARNESS_CFG['settle_post_save_s'])
                break
            time.sleep(HARNESS_CFG['settle_poll_s'])
        window_end = at()

    stop_flag.set()
    if kt:
        kt.join(timeout=22)
    pt.join(timeout=5)
    if et:
        et.join(timeout=5)

    # Final restart to verify durability through public HTTP API
    t_fk_req = at()
    sh('docker', 'kill', '-s', 'KILL', c, check=False)
    t_final_kill = at()
    extra_kill_ts.append(t_final_kill)
    reset_base()
    sh('docker', 'start', c, check=False)
    H, hist_read, t_end, waited_e, t_up_final = {}, {}, time.time(), False, None
    while time.time() - t_end < HARNESS_CFG['restart_wait_max_s']:
        b = get_base()
        if b:
            if t_up_final is None:
                st_r, _, _, tr_r, _ = http_req(f'{b}', timeout=HARNESS_CFG['ready_timeout_s'])
                if st_r == 200:
                    t_up_final = tr_r - A
                    if is_e and not waited_e:
                        waited_e = True
                        time.sleep(1.5)
                        continue
            ok = True
            for i in ids:
                st, h, ts_h, tr_h, _ = http_req(f'{b}{i}', timeout=HARNESS_CFG['http_timeout_s'])
                if st == 200 and h:
                    H[i] = h
                    hist_read[i] = [ts_h * 1000.0, tr_h * 1000.0]
                else:
                    ok = False
            if ok:
                break
        time.sleep(HARNESS_CFG['settle_poll_s'])
    # --- Counted: final restart outcome ---
    outages.append({'kind': 'final', 'kill_req_host_s': t_fk_req, 'kill_ret_host_s': t_final_kill,
                    'up_host_s': at() if t_up_final is None else t_up_final, 'late': len(H) < len(ids)})
    clock_probes.append(clock_probe.sample('end'))

    sh('docker', 'kill', '-s', 'KILL', c, check=False)
    if snap_poller:
        snap_poller.stop()
    tx_state = wait_no_open_tx(db_c, dbname)

    n_changes = 0
    if record_enabled:
        raw_exp = psql(db_c, dbname, input_sql=EXPORT_SQL, timeout=60)
        exp_lines = [ln for ln in raw_exp.splitlines() if ln.strip()]
        assert exp_lines, f'{tag}: empty single-snapshot export'
        exp_meta, lines = json.loads(exp_lines[0]), exp_lines[1:]
        ch_bytes = ('\n'.join(lines) + '\n').encode('utf-8') if lines else b''
        with open(f'{d}/change.jsonl', 'wb') as cf:
            cf.write(ch_bytes)
        n_changes, file_sha = len(lines), hashlib.sha256(ch_bytes).hexdigest()
        with open(f'{d}/final_tables.json', 'w') as tf:
            json.dump(exp_meta['final_tables'], tf)
        record_proof['end'] = {
            **tx_state, 'at_vm_ms': exp_meta['at_vm_ms'], 'snapshot': exp_meta['snapshot'],
            'fsync': exp_meta['fsync'], 'tables': exp_meta['tables'], 'triggers': exp_meta['triggers'],
            'ddl_events': exp_meta['ddl_events'], 'change_count_db': exp_meta['change_count'],
            'change_count_file': n_changes, 'change_sha256_db': exp_meta['change_sha256'],
            'change_sha256_file': file_sha,
            'sha256_match': (file_sha == exp_meta['change_sha256'] and n_changes == exp_meta['change_count']),
            'snapshot_polls': snap_poller.count if snap_poller else 0,
        }
        psql(db_c, dbname, 'DROP EVENT TRIGGER IF EXISTS test_record_ddl; DROP SCHEMA test_record CASCADE;')
        record_proof['removed'] = {'dropped': True, 'remaining_triggers': len(query_start_proof(db_c, dbname)['triggers'])}
    else:
        exp_meta = dump_final_tables_norecord(db_c, dbname)
        with open(f'{d}/final_tables.json', 'w') as tf:
            json.dump(exp_meta['final_tables'], tf)
        record_proof['end'] = {
            **tx_state, 'at_vm_ms': exp_meta['at_vm_ms'], 'snapshot': exp_meta['snapshot'],
            'fsync': exp_meta['fsync'], 'tables': exp_meta['tables'], 'triggers': exp_meta['triggers'],
        }

    L = {i: [l.split() for l in open(f'{d}/{i}') if l.endswith('\n')] for i in ids}
    rec = {
        'format_version': 'method-v5', 'expected_tables': ['attempt', 'gap', 'occ', 'sched'],
        'case_id': case_id or tag, 'mode': mode, 'kind': kind, 'fixture': fixture,
        'no_kills': no_kills, 'record_enabled': record_enabled, 'anchor_s': A, 'container_name': c,
        'places': slots, 'time_limit_s': spec['time_limit_s'], 'k_culprits': spec['k_culprits'],
        'window_end_s': window_end, 'db_settings': db_settings, 'record_proof': record_proof,
        'clock_probes': clock_probes, 'vm_clock_samples': [], 'kills': kill_records,
        'extra_kill_ts_s': extra_kill_ts, 'outages': outages, 'container_events': [],
        'http_polls': http_polls, 'history': H, 'history_read': hist_read,
        'e_stats': e_stats, 'ledger': L, 'kill_errors': kill_errors,
    }
    return d, c, rec, n_changes

# --- Counted: attach actual container die timestamps to outages ---
def bind_die_events(rec):
    A = rec['anchor_s']
    dies = sorted(e['time_vm_ms'] / 1000.0 - A for e in rec['container_events'] if e['action'] == 'die')
    outages = sorted(rec['outages'], key=lambda o: o['kill_req_host_s'])
    for i, o in enumerate(outages):
        if i < len(dies):
            o['die_vm_s'] = dies[i]
    rec['outages'] = outages

def load_case_table():
    sp_mod = importlib.util.spec_from_file_location('ar_cases', f'{CASES_DIR}/cases.py')
    mod = importlib.util.module_from_spec(sp_mod)
    sp_mod.loader.exec_module(mod)
    out = {}
    for cid, scen, svc, defect, rule, exp, reason, src in mod.R:
        if not svc.startswith('live '):
            continue
        calm = scen.endswith(' calm')
        kind = scen[:-5] if calm else scen
        parts = svc.split()
        fx = parts[3] if len(parts) >= 4 and parts[2] == '+' else None
        out[cid] = (parts[1], kind, calm, fx, cid)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('work_dir')
    ap.add_argument('prefix')
    ap.add_argument('suite', nargs='?', default=None)
    ap.add_argument('--cases', nargs='+', default=None)
    g = ap.add_mutually_exclusive_group()
    g.add_argument('--record', dest='record', action='store_true', default=True)
    g.add_argument('--no-record', dest='record', action='store_false')
    args = ap.parse_args()

    W, P, RUN = os.path.abspath(args.work_dir), args.prefix, f'q08-check2={uuid.uuid4().hex}'
    if args.cases:
        tbl = load_case_table()
        plan = [tbl[cid] for cid in args.cases]
        assert len(plan) <= 3, f'At most 3 services at once, got {len(plan)}'
        has_c = any(k == 'C' and not nk for _, k, nk, _, _ in plan)
        assert not (has_c and any(k != 'C' or nk for _, k, nk, _, _ in plan)), 'C may only run with C'
    else:
        plans = {'PA': [('timetable', 'A', False, None, 'PA')], 'PD': [('unprotected', 'D', False, None, 'PD')]}
        plan = plans[args.suite]

    os.makedirs(W, exist_ok=True)
    net, clock_probe, ev_proc, clk_proc = False, None, None, None
    ev_lines, vm_samples = [], []
    def _read_lines(proc, dst):
        for line in proc.stdout:
            dst.append(line.strip())
    try:
        ev_proc = sp.Popen(
            ['docker', 'events', '--filter', f'name={P}', '--filter', 'event=die', '--filter', 'event=start',
             '--format', '{{.TimeNano}} {{.Action}} {{.Actor.Attributes.name}}'],
            stdout=sp.PIPE, stderr=sp.DEVNULL, text=True, bufsize=1
        )
        ev_t = threading.Thread(target=_read_lines, args=(ev_proc, ev_lines), daemon=True)
        ev_t.start()
        clk_raw = []
        clk_proc = sp.Popen(
            ['docker', 'run', '--rm', '--label', RUN, '--memory', '48m', '--memory-swap', '48m',
             '--pids-limit', '32', '--cpus', '0.1', '--name', f'{P}-clk',
             'node:24-bookworm-slim', 'node', '-e', CLK_JS],
            stdout=sp.PIPE, stderr=sp.DEVNULL, text=True, bufsize=1
        )
        clk_t = threading.Thread(target=_read_lines, args=(clk_proc, clk_raw), daemon=True)
        clk_t.start()
        time.sleep(0.2)
        sh('docker', 'network', 'create', '--label', RUN, P)
        net = True
        db_c = f'{P}-db'
        sh('docker', 'run', '-d', '--label', RUN, *DB_LIMITS, '--name', db_c, '--network', P,
           '-e', 'POSTGRES_PASSWORD=x', 'postgres:17-alpine',
           '-c', 'track_commit_timestamp=on', '-c', f'max_connections={DOCKER_LIMITS["db_max_connections"]}')
        while sp.run(['docker', 'exec', db_c, 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-qc', 'select 1'],
                     capture_output=True).returncode:
            time.sleep(0.2)
        db_settings = json.loads(psql(db_c, 'postgres', """
            SELECT json_build_object('version', version(), 'fsync', current_setting('fsync'),
                'synchronous_commit', current_setting('synchronous_commit'),
                'track_commit_timestamp', current_setting('track_commit_timestamp'),
                'full_page_writes', current_setting('full_page_writes'),
                'wal_sync_method', current_setting('wal_sync_method'),
                'default_transaction_isolation', current_setting('default_transaction_isolation'))::text
        """).strip())
        psql(db_c, 'postgres', "CREATE ROLE svc_app LOGIN PASSWORD 'x';")
        for i in range(len(plan)):
            psql(db_c, 'postgres', f"CREATE DATABASE d{i};")
            psql(db_c, 'postgres', f"GRANT CONNECT ON DATABASE d{i} TO svc_app;")
            psql(db_c, f'd{i}', "GRANT USAGE, CREATE ON SCHEMA public TO svc_app;")
        clock_probe = VMClockProbe(db_c)

        A = int(time.time()) + HARNESS_CFG['anchor_lead_s']
        results = [None] * len(plan)
        def worker(i, m, k, nk, fx, cid):
            try:
                results[i] = run_case(i, m, k, A, W, P, RUN, db_c, db_settings, args.record, clock_probe,
                                      no_kills=nk, fixture=fx, case_id=cid)
            except Exception as e:
                results[i] = ('ERR', f'{P}-{i}', {'case_id': cid, 'mode': m, 'kind': k,
                                                  'error': f'{type(e).__name__}: {e}'}, 0)
        threads = [threading.Thread(target=worker, args=(i, m, k, nk, fx, cid))
                   for i, (m, k, nk, fx, cid) in enumerate(plan)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        time.sleep(0.3)
        for pr, th in ((ev_proc, ev_t), (clk_proc, clk_t)):
            if pr:
                pr.terminate()
                try:
                    pr.wait(timeout=3)
                except Exception:
                    pr.kill()
                th.join(timeout=2)
        all_evs = []
        for line in ev_lines:
            parts = line.split()
            if len(parts) >= 3:
                all_evs.append({'time_vm_ms': int(parts[0]) / 1e6, 'action': parts[1], 'container': parts[2]})
        for line in clk_raw:
            parts = line.split()
            if len(parts) == 3:
                vm_samples.append([float(parts[0]), float(parts[1]), float(parts[2])])

        for item in results:
            d, cname, rec, n_ch = item
            if d == 'ERR':
                print(json.dumps(rec))
                continue
            rec['container_events'] = [e for e in all_evs if e['container'] == cname]
            rec['vm_clock_samples'] = vm_samples
            bind_die_events(rec)
            rec_path = f'{d}/record.json'
            with open(rec_path, 'w') as rf:
                json.dump(rec, rf)
            end = rec['record_proof']['end']
            print(json.dumps({
                'case_id': rec['case_id'], 'mode': rec['mode'], 'kind': rec['kind'],
                'record_enabled': rec['record_enabled'], 'kills': len(rec['kills']),
                'svc_conns_start': rec['record_proof']['start'].get('svc_conns'),
                'connect_revoked': rec['record_proof']['start'].get('connect_revoked'),
                'vm_clock_samples': len(vm_samples),
                'restarts_ok': all(not o['late'] for o in rec['outages']),
                'changes': n_ch, 'sha256_match': end.get('sha256_match'),
                'ddl_events': len(end.get('ddl_events', [])),
                'snapshot_polls': end.get('snapshot_polls', 0),
                'open_tx_end': end['open_transactions'], 'prepared_end': end['prepared_xacts'],
                'record_path': rec_path,
            }))
    finally:
        for pr in (ev_proc, clk_proc):
            if pr and pr.poll() is None:
                pr.terminate()
                try:
                    pr.wait(timeout=2)
                except Exception:
                    pr.kill()
        if clock_probe:
            clock_probe.close()
        ids = sh('docker', 'ps', '-aq', '--filter', f'label={RUN}', check=False).split()
        if ids:
            sh('docker', 'rm', '-f', '-v', *ids, check=False)
        if net:
            sh('docker', 'network', 'rm', P, check=False)

if __name__ == '__main__':
    main()
