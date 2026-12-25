#!/usr/bin/env python3
"""
Q08 v6 runner: runs Docker workloads and delegates all verdict checks to judge.py.
- Suite 'defects' (Workload A of criterion-v6.md: 60 s disturbance + dynamic recovery extension):
  1. unprotected           - Q07 engine without protection (must FAIL healthy limits)
  2. x-postpone-forever    - defective oracle: 1 h hold after 2 interruptions (must FAIL culprit spacing & completion)
  3. x-replace-culprit-occ - defective oracle: replaces due=0 with latest due time after 20 s hold (must FAIL occurrence spacing & identity)
  4. timetable             - fixed-timetable witness (culprit due=0 starts at 0, 3, 18, 43, 80 s; must PASS all v6 checks)
- Suite 'pause' (Workload E of criterion-v6.md, 40 s observation: pause & delete, each on an observed outage and with first success reply lost)
- Suite 'F' (Workload F of criterion-v7.md: recurring first-attempt crash every 4 s, LIMIT=20 s):
  1. unprotected           - recovery at once (must FAIL long deadlines)
  2. x-per-occurrence      - trouble counted per occurrence, reset on completion (must FAIL long deadlines)
  3. x-most-interruptions  - holds back schedule with most consecutive interruptions (penalizes long; must FAIL)
  4. x-hold-after-first    - recovers due=0 at once then holds back every later due time (must FAIL F)
  5. timetable-f           - fixed-timetable witness for F (must PASS all v7 F checks)
Usage: python3 defects_and_measurement.py <work_dir> <prefix> <defects | pause | F>
"""
import datetime, json, os, re, statistics, subprocess as sp, sys, threading, time, urllib.request, uuid
from judge import judge, up_time_between

W = os.path.abspath(sys.argv[1])
P = sys.argv[2]
SUITE = sys.argv[3] if len(sys.argv) > 3 else 'defects'
HERE = os.path.dirname(os.path.abspath(__file__))
APP = f'{HERE}/app'
RUN = f'q08-v6={uuid.uuid4().hex}'
RIGHTS = ['--cap-drop', 'ALL', '--cap-add', 'SETUID', '--cap-add', 'SETGID', '--security-opt', 'no-new-privileges']
SVC_LIMITS = ['--memory', '144m', '--memory-swap', '144m', '--pids-limit', '1000', '--cpus', '1']
DB_LIMITS = ['--memory', '256m', '--memory-swap', '256m', '--pids-limit', '200', '--cpus', '1']

def sh(*a, check=True, timeout=60):
    r = sp.run(a, capture_output=True, text=True, timeout=timeout)
    if check and r.returncode:
        raise RuntimeError(f'{a}: rc={r.returncode} stderr={r.stderr}')
    return r.stdout.strip()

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

def run_case(idx, mode, kind, A):
    d = f'{W}/{idx}-{mode}-{kind}'
    os.makedirs(d, exist_ok=True)
    os.chmod(d, 0o777)
    c = f'{P}-{idx}'
    ids = ['culprit', 'fast', 'medium', 'long']
    is_f = (kind == 'F')
    periods = {'culprit': 4000 if is_f else 3000, 'fast': 2000, 'medium': 6000, 'long': 30000}
    durs = {'culprit': 1.5 if is_f else 2.0, 'fast': 0.2, 'medium': 2.0, 'long': 10.0}
    limit_ms = 20000 if is_f else 60000
    cmds = {i: f'sleep {durs[i]}; echo "E $DUE $(date +%s%3N) 0" >> /ledger/{i}; exit 0' for i in ids}
    for i in ids:
        open(f'{d}/{i}', 'w').close()
        os.chmod(f'{d}/{i}', 0o666)
    is_e = kind.startswith('E-')
    if is_e and kind.endswith('-lost'):
        open(f'{d}/kill-on-change-reply', 'w').close()

    sh('docker', 'run', '-d', '--init', '--label', RUN, *RIGHTS, *SVC_LIMITS,
       '--name', c, '--network', P, '-p', '127.0.0.1::3000',
       '-v', f'{APP}:/app:ro', '-v', f'{d}:/ledger',
       '-e', f'FIRST_USER={30000 + idx * 20}', '-e', f'ANCHOR={A * 1000}',
       '-e', 'SLOTS=8', '-e', f'LIMIT={limit_ms}', '-e', 'PROCESSES=100', '-e', f'MODE={mode}',
       '-e', f'DB=postgres://postgres:x@{P}-db/d{idx}',
       '-e', f'PERIODS={json.dumps(periods)}', '-e', f'COMMANDS={json.dumps(cmds)}',
       'node:24-bookworm-slim', 'node', '/app/service.mjs')

    port_lock = threading.Lock()
    docker_lock = threading.Lock()
    base = [None]
    def get_base():
        with port_lock:
            if not base[0]:
                try:
                    p = sh('docker', 'port', c, '3000', check=True, timeout=5).splitlines()[0]
                    base[0] = f'http://{p}/'
                except Exception:
                    return None
            return base[0]

    def reset_base():
        with port_lock:
            base[0] = None

    def inspect_instance():
        """Return (running_bool, started_at_str, started_epoch_s) to bind kill timers to one exact container lifetime."""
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
            frac = float('0.' + m.group(2)) if m.group(2) else 0.0
            epoch = dt.timestamp() + frac
        return parts[0] == 'true', parts[1], epoch

    at = lambda: time.time() - A
    for i in ids:
        while at() < 0:
            b = get_base()
            if b:
                st, _, _, _, _ = http_req(f'{b}{i}/create', post=True)
                if st == 200:
                    break
            time.sleep(0.1)
    assert at() < 0, f'{mode}/{kind}: not ready before anchor'

    last_without_send = {}
    first_with_recv = {}
    seen_saved = set()
    poll_ok = 0
    poll_err = 0
    stop_flag = threading.Event()
    kill_times = []   # [kill_t, due_s]
    extra_kill_ts = []  # non-disturbance kills (E self-kill, final durability restart)
    outages = []      # [down_t, up_t, timed_out]
    kill_errors = []
    culprit_snapshots = []  # [t_rel, waiting_dict]
    down_event = threading.Event()
    kill_window = 40.0 if is_e else 60.0

    def killer_thread():
        seen_starts = 0
        killed_dues = set()
        while not stop_flag.is_set() and at() < kill_window:
            try:
                lines = [l for l in open(f'{d}/culprit') if l.startswith('S ') and l.endswith('\n')]
            except Exception:
                lines = []
            if len(lines) > seen_starts:
                seen_starts = len(lines)
                parts = lines[-1].split()
                due_s = round(int(parts[1]) / 1000.0 - A)
                if is_f and due_s in killed_dues:
                    # Workload F: kill ONLY the first start of each due time; recovery succeeds!
                    continue
                start_ts = int(parts[2]) / 1000.0
                # Bind timer to exact container instance StartedAt (never PID, which repeats across restarts!)
                running_now, started_at, started_epoch = inspect_instance()
                if not running_now or not started_at:
                    continue
                if started_epoch is not None and started_epoch > start_ts + 0.05:
                    # Container already restarted after this S line was written -> original process is already dead!
                    continue
                if is_f:
                    killed_dues.add(due_s)
                wait_s = max(0.0, (start_ts + 1.0) - time.time())
                time.sleep(wait_s)
                if stop_flag.is_set() or at() >= kill_window:
                    break
                kt = None
                with docker_lock:
                    cur_running, cur_started_at, _ = inspect_instance()
                    if cur_running and cur_started_at == started_at:
                        rk = sp.run(['docker', 'kill', '-s', 'KILL', c], capture_output=True, text=True, timeout=15)
                        if rk.returncode != 0 and 'is not running' not in rk.stderr:
                            kill_errors.append(f'kill rc={rk.returncode}: {rk.stderr.strip()[:80]}')
                        kt = at()
                        kill_times.append([kt, due_s])
                        reset_base()
                        if is_e and kind.endswith('-down') and not down_event.is_set():
                            # Trigger on the first observed outage (even before second 4!)
                            down_event.set()
                            time.sleep(0.5)
                        rs = sp.run(['docker', 'start', c], capture_output=True, text=True, timeout=20)
                        if rs.returncode != 0:
                            kill_errors.append(f'start rc={rs.returncode}: {rs.stderr.strip()[:80]}')
                if kt is not None:
                    # Gap 1: wait up to 15.0 s for HTTP 200 (never abort early on stop_flag); record timed_out=True if > 15 s
                    t_up = None
                    while at() < kt + 15.0:
                        b3 = get_base()
                        if b3:
                            st3, _, _, tr3, _ = http_req(f'{b3}', timeout=0.5)
                            if st3 == 200:
                                t_up = tr3 - A
                                break
                        time.sleep(0.05)
                    if t_up is None:
                        outages.append([kt, at(), True])
                    else:
                        outages.append([kt, t_up, False])
            time.sleep(0.05)

    def poller_thread():
        nonlocal poll_ok, poll_err
        while not stop_flag.is_set():
            t_loop = time.time()
            b = get_base()
            if not b:
                poll_err += 1
                time.sleep(0.1)
                continue
            for i in ids:
                st, h, ts, tr, _ = http_req(f'{b}{i}', timeout=0.4)
                if st != 200 or not h:
                    poll_err += 1
                    continue
                poll_ok += 1
                ts_rel, tr_rel = ts - A, tr - A
                if i == 'culprit' and h.get('waiting'):
                    w = h['waiting']
                    if not culprit_snapshots or culprit_snapshots[-1][1] != w or (tr_rel - culprit_snapshots[-1][0]) >= 1.0:
                        culprit_snapshots.append([round(tr_rel, 3), w])
                saved_dues = {round(a['due'] / 1000.0 - A) for a in h.get('attempts', []) if a['state'] == 'success'}
                for due_s in saved_dues:
                    if (i, due_s) not in seen_saved:
                        seen_saved.add((i, due_s))
                        first_with_recv[(i, due_s)] = tr_rel
                p_s = int(periods[i] / 1000)
                max_d = int(max(0, ts_rel)) // p_s * p_s
                for due_s in range(0, max_d + 1, p_s):
                    if (i, due_s) not in seen_saved:
                        last_without_send[(i, due_s)] = ts_rel
            elapsed = time.time() - t_loop
            time.sleep(max(0.01, 0.1 - elapsed))

    e_stats = None
    def e_client_thread():
        nonlocal e_stats
        action = 'pause' if '-pause-' in kind else 'delete'
        if kind.endswith('-down'):
            down_event.wait(timeout=15.0)
            time.sleep(0.05)
        else:
            while at() < 5.0 and not stop_flag.is_set():
                time.sleep(0.05)
        t_req0 = at()
        tries = 0
        errs = []
        confirmed_at = None
        restarted_lost = False
        while at() < 38.0 and not stop_flag.is_set():
            tries += 1
            b = get_base()
            if not b:
                errs.append('down:no-port')
                time.sleep(0.1)
                continue
            st, _, ts, tr, err = http_req(f'{b}culprit/{action}', post=True, timeout=2.0)
            if st == 200:
                confirmed_at = tr - A
                break
            errs.append(err or f'status-{st}')
            if kind.endswith('-lost') and os.path.exists(f'{d}/killed-once') and not restarted_lost:
                restarted_lost = True
                with docker_lock:
                    extra_kill_ts.append(at())
                    reset_base()
                    rs = sp.run(['docker', 'start', c], capture_output=True, text=True, timeout=20)
                    if rs.returncode != 0:
                        kill_errors.append(f'lost-reply start rc={rs.returncode}: {rs.stderr.strip()[:80]}')
            time.sleep(0.1)
        e_stats = {
            'action': action,
            'variant': 'while-down' if kind.endswith('-down') else 'lost-reply',
            'req_start_s': round(t_req0, 3),
            'confirmed_at_s': round(confirmed_at, 3) if confirmed_at is not None else None,
            'confirm_latency_s': round(confirmed_at - t_req0, 3) if confirmed_at is not None else None,
            'attempts': tries,
            'errors_before_confirm': errs,
            'first_attempt_failed': len(errs) > 0,
            'killed_on_reply': os.path.exists(f'{d}/killed-once'),
        }

    kt = threading.Thread(target=killer_thread, daemon=True)
    pt = threading.Thread(target=poller_thread, daemon=True)
    kt.start(); pt.start()
    et = None
    if is_e:
        et = threading.Thread(target=e_client_thread, daemon=True)
        et.start()
        # Gap 7: observe full 40 s for E
        while at() < 40.0:
            time.sleep(0.1)
        window_end = at()
    else:
        while at() < 60.0:
            time.sleep(0.1)
        # Wait for killer_thread to finish any in-flight restart before computing dynamic deadline
        kt.join(timeout=17)
        # Gap 2 / v7: dynamic end until every interrupted culprit occurrence completes or its deadline + save buffer passes
        kills_by_due = {}
        for t_k, d_s in kill_times:
            kills_by_due.setdefault(d_s, []).append(t_k)
        ext_limit = 68.0
        cap_up = (20.0 + 15.0) if is_f else (3600.0 + 15.0)
        if kill_times:
            all_ks = sorted(t_k for t_k, _ in kill_times)
            trouble_up = up_time_between(all_ks[0], all_ks[-1], outages)
            last_out = next((o[1] for o in outages if abs(o[0] - all_ks[-1]) < 0.05), all_ks[-1] + 15.0)
            ext_limit = max(ext_limit, last_out + min(cap_up, max(25.0, trouble_up)) + 10.0)
        while at() < ext_limit:
            if kills_by_due and all(('culprit', d_s) in first_with_recv for d_s in kills_by_due):
                time.sleep(1.2)  # let post-completion acceptance/gap commit before final restart
                break
            time.sleep(0.15)
        window_end = at()

    stop_flag.set()
    kt.join(timeout=17); pt.join(timeout=5)
    if et:
        et.join(timeout=5)

    # Final restart to verify durability after restart
    sh('docker', 'kill', '-s', 'KILL', c, check=False)
    t_final_kill = at()
    extra_kill_ts.append(t_final_kill)
    reset_base()
    sh('docker', 'start', c, check=False)
    H = {}
    t_end = time.time()
    while time.time() - t_end < 15.0:
        b = get_base()
        if b:
            ok = True
            for i in ids:
                st, h, _, _, _ = http_req(f'{b}{i}', timeout=1.5)
                if st == 200 and h:
                    H[i] = h
                else:
                    ok = False
            if ok:
                break
        time.sleep(0.15)
    if len(H) < len(ids):
        outages.append([t_final_kill, at(), True])

    L = {i: [l.split() for l in open(f'{d}/{i}') if l.endswith('\n')] for i in ids}
    brackets = {f'{s}:{due_s}': [last_without_send.get((s, due_s), 0.0), tr] for (s, due_s), tr in first_with_recv.items()}

    rec = {
        'kind': kind,
        'anchor': A,
        'window_end': window_end,
        'history': H,
        'ledger': L,
        'brackets': brackets,
        'kills': kill_times,
        'extra_kill_ts': extra_kill_ts,
        'outages': outages,
        'e_stats': e_stats,
        'culprit_snapshots': culprit_snapshots,
        'time_limit_s': 20.0 if is_f else 3600.0,
        'k_culprits': 1,
    }
    verdict = judge(rec)
    if kill_errors:
        verdict['restart_failures'].extend(kill_errors)
        verdict['status'] = 'FAIL'
        verdict['v6_pass'] = False

    kill_t_only = [t for t, _ in kill_times]
    b_ms = [round((hi - lo) * 1000, 1) for (lo, hi) in brackets.values()]
    ck_ms = [round((hi - lo) * 1000, 1) for (lo, hi) in brackets.values() if any(lo <= k_ <= hi for k_ in kill_t_only)]

    return {
        'mode': mode,
        'kind': kind,
        'kills': len(kill_times),
        'kill_times': [round(k, 2) for k, _ in kill_times[:6]],
        'window_end_s': round(window_end, 1),
        **verdict,
        'e_stats': e_stats,
        'culprit_due0_starts_s': [round(int(l[2]) / 1000.0 - A, 2) for l in L['culprit'] if l[0] == 'S' and round(int(l[1]) / 1000.0 - A) == 0] if kind == 'A' else None,
        'measurement': {
            'polls_ok': poll_ok,
            'polls_err': poll_err,
            'bracket_ms_p50': round(statistics.median(b_ms), 1) if b_ms else None,
            'bracket_ms_max': max(b_ms) if b_ms else None,
            'cross_kill_ms_max': max(ck_ms) if ck_ms else None,
        },
    }

def main():
    os.makedirs(W, exist_ok=True)
    net = False
    if SUITE == 'defects':
        plan = [
            ('unprotected', 'A'),
            ('x-postpone-forever', 'A'),
            ('x-replace-culprit-occ', 'A'),
            ('timetable', 'A'),
        ]
    elif SUITE == 'pause':
        plan = [
            ('unprotected', 'E-pause-down'),
            ('unprotected', 'E-pause-lost'),
            ('unprotected', 'E-delete-down'),
            ('unprotected', 'E-delete-lost'),
        ]
    elif SUITE == 'F':
        plan = [
            ('unprotected', 'F'),
            ('x-per-occurrence', 'F'),
            ('x-most-interruptions', 'F'),
            ('x-hold-after-first', 'F'),
            ('timetable-f', 'F'),
        ]
    else:
        raise ValueError(SUITE)

    try:
        sh('docker', 'network', 'create', '--label', RUN, P)
        net = True
        sh('docker', 'run', '-d', '--label', RUN, *DB_LIMITS, '--name', f'{P}-db', '--network', P,
           '-e', 'POSTGRES_PASSWORD=x', 'postgres:17-alpine', '-c', 'max_connections=200')
        while sp.run(['docker', 'exec', f'{P}-db', 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-qc', 'select 1'], capture_output=True).returncode:
            time.sleep(0.25)
        sh('docker', 'exec', f'{P}-db', 'sh', '-c', ' && '.join(f'createdb -h 127.0.0.1 -U postgres d{i}' for i in range(len(plan))))
        A = int(time.time()) + 8
        out = [None] * len(plan)
        def worker(i, m, k):
            try:
                out[i] = run_case(i, m, k, A)
            except Exception as e:
                out[i] = {'mode': m, 'kind': k, 'error': f'{type(e).__name__}: {e}'}
        threads = [threading.Thread(target=worker, args=(i, m, k)) for i, (m, k) in enumerate(plan)]
        for t in threads: t.start()
        for t in threads: t.join()
        for r in out:
            print(json.dumps(r))
    finally:
        ids = sh('docker', 'ps', '-aq', '--filter', f'label={RUN}', check=False).split()
        if ids:
            sh('docker', 'rm', '-f', '-v', *ids, check=False)
        if net:
            sh('docker', 'network', 'rm', P, check=False)

if __name__ == '__main__':
    main()
