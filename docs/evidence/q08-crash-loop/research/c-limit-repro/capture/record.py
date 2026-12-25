"""Archived Q08 external observer, just the successful fixtures, saving observations before verdicts."""
import datetime, json, os, re, statistics, subprocess as sp, sys, threading, time, urllib.request, uuid
def up_time_between(a,b,intervals):
    return b-a-sum(max(0,min(b,y)-max(a,x)) for x,y,_ in intervals)
from spec import COMMON, workload_spec

W = os.path.abspath(sys.argv[1])
P = sys.argv[2]
SUITE = sys.argv[3] if len(sys.argv) > 3 else 'defects'
HERE = os.path.dirname(os.path.abspath(__file__))
APP = f'{HERE}/app'
RUN = f'q08-final={uuid.uuid4().hex}'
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

def running_from_ledgers(d, ids, A, since_t):
    """Inspect ledger files right at a kill to see which schedules have an active S without E since last kill."""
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

def run_case(idx, mode, kind, A):
    spec = workload_spec(kind)
    d = f'{W}/{idx}-{mode}-{kind}'
    os.makedirs(d, exist_ok=True)
    os.chmod(d, 0o777)
    c = f'{P}-{idx}'
    scheds = spec['schedules']
    ids = [s['name'] for s in scheds]
    culprit_specs = [s for s in scheds if s['role'] == 'culprit']
    culprit_names = [s['name'] for s in culprit_specs]
    periods = {s['name']: s['period_s'] * 1000 for s in scheds}
    cmds = {s['name']: f'sleep {s["dur_s"]}; echo "E $DUE $(date +%s%3N) 0" >> /ledger/{s["name"]}; exit 0' for s in scheds}
    limit_ms = int(spec['time_limit_s'] * 1000)
    slots = spec['places']
    is_e = kind.startswith('E-')
    kill_window = spec['kill_window_s']

    for i in ids:
        open(f'{d}/{i}', 'w').close()
        os.chmod(f'{d}/{i}', 0o666)
    if is_e and kind.endswith('-lost'):
        open(f'{d}/kill-on-change-reply', 'w').close()

    sh('docker', 'run', '-d', '--init', '--label', RUN, *RIGHTS, *SVC_LIMITS,
       '--name', c, '--network', P, '-p', '127.0.0.1::3000',
       '-v', f'{APP}:/app:ro', '-v', f'{d}:/ledger',
       '-e', f'FIRST_USER={30000 + idx * 30}', '-e', f'ANCHOR={A * 1000}',
       '-e', f'SLOTS={slots}', '-e', f'LIMIT={limit_ms}', '-e', 'PROCESSES=100', '-e', f'MODE={mode}',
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
    kill_records = []   # {'t': kt, 'trigger': str|None, 'running': {sched: due_s}}
    extra_kill_ts = []
    outages = []        # [down_t, up_t, timed_out]
    kill_errors = []
    hold_samples = []   # [t_rel, sched_name, waiting_dict]
    down_event = threading.Event()
    last_kill_t_ref = [-1e9]

    def perform_kill(trigger, started_at, trig_due_s=None):
        """Kill exact container instance under docker_lock, record trigger & running schedules, restart, wait <= 15 s."""
        kt = None
        with docker_lock:
            cur_running, cur_started_at, _ = inspect_instance()
            if started_at is not None and (not cur_running or cur_started_at != started_at):
                return None
            if not cur_running:
                return None
            running_now = running_from_ledgers(d, ids, A, last_kill_t_ref[0])
            if trigger and trig_due_s is not None and trigger not in running_now:
                running_now[trigger] = trig_due_s
            rk = sp.run(['docker', 'kill', '-s', 'KILL', c], capture_output=True, text=True, timeout=15)
            if rk.returncode != 0 and 'is not running' not in rk.stderr:
                kill_errors.append(f'kill rc={rk.returncode}: {rk.stderr.strip()[:80]}')
            kt = at()
            last_kill_t_ref[0] = kt
            kill_records.append({'t': kt, 'trigger': trigger, 'running': running_now})
            reset_base()
            if is_e and kind.endswith('-down') and not down_event.is_set():
                down_event.set()
                time.sleep(0.5)
            rs = sp.run(['docker', 'start', c], capture_output=True, text=True, timeout=20)
            if rs.returncode != 0:
                kill_errors.append(f'start rc={rs.returncode}: {rs.stderr.strip()[:80]}')
        t_up = None
        while at() < kt + COMMON['restart_max_s']:
            b3 = get_base()
            if b3:
                st3, _, _, tr3, _ = http_req(f'{b3}', timeout=0.5)
                if st3 == 200:
                    t_up = tr3 - A
                    break
            time.sleep(0.05)
        outages.append([kt, at() if t_up is None else t_up, t_up is None])
        return kt

    def culprit_killer_thread():
        """Watch all culprit ledgers (1 in A/E/F, 2 in B) and schedule instance-bound kill timers."""
        seen = {cs['name']: 0 for cs in culprit_specs}
        killed_dues = {cs['name']: set() for cs in culprit_specs}
        pending = {}  # cname -> (fire_epoch, started_at, due_s)
        while not stop_flag.is_set() and at() < kill_window:
            now_epoch = time.time()
            # Scan all culprit ledgers for new starts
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
            # Fire whichever pending timer is due first (handles alternating culprits in B cleanly!)
            due_now = [(fire_ep, cname, st_at, due_s) for cname, (fire_ep, st_at, due_s) in pending.items() if now_epoch >= fire_ep]
            if due_now:
                due_now.sort()
                _, cname, st_at, due_s = due_now[0]
                del pending[cname]
                if at() < kill_window:
                    kt = perform_kill(cname, st_at, due_s)
                    if kt is not None:
                        # Any other pending timer bound to the dead container instance is now obsolete
                        pending = {k: v for k, v in pending.items() if v[1] != st_at}
            time.sleep(0.03)

    def fixed_killer_thread():
        """For Workloads C and D: kill at exact frozen timestamps (fixed_kill_times_s)."""
        for target_s in spec['fixed_kill_times_s']:
            while not stop_flag.is_set() and at() < target_s:
                time.sleep(0.02)
            if stop_flag.is_set():
                break
            perform_kill('fixed-timer', None, None)

    def poller_thread():
        nonlocal poll_ok, poll_err
        last_w = {}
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
                if h.get('waiting'):
                    w = h['waiting']
                    prev = last_w.get(i)
                    if not prev or prev[1] != w or (tr_rel - prev[0]) >= 1.0:
                        hold_samples.append([round(tr_rel, 3), i, w])
                        last_w[i] = (tr_rel, w)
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
            time.sleep(max(0.01, COMMON['poll_interval_s'] - elapsed))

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

    kt = threading.Thread(target=fixed_killer_thread if kind in ('C', 'D') else culprit_killer_thread, daemon=True)
    pt = threading.Thread(target=poller_thread, daemon=True)
    kt.start(); pt.start()
    et = None

    if is_e or kind in ('C', 'D'):
        if is_e:
            et = threading.Thread(target=e_client_thread, daemon=True)
            et.start()
        while at() < kill_window:
            time.sleep(0.1)
        window_end = at()
    else:
        # Workloads A, B, F: wait through kill_window, then settle EVERY owed culprit occurrence (v7.1!)
        while at() < kill_window:
            time.sleep(0.1)
        kt.join(timeout=17)
        cap_up = max(COMMON['culprit_wait_floor_s'], spec['k_culprits'] * (spec['time_limit_s'] + COMMON['cap_allowance_s']))
        ext_limit = kill_window + 8.0
        owed_by_c = {cn: set() for cn in culprit_names}
        for kr in kill_records:
            for cn in culprit_names:
                if cn in kr['running']:
                    owed_by_c[cn].add(kr['running'][cn])
        for cn in culprit_names:
            c_ks = sorted(kr['t'] for kr in kill_records if cn in kr['running'])
            if c_ks:
                trouble_up = up_time_between(c_ks[0], c_ks[-1], outages)
                last_out = next((o[1] for o in outages if abs(o[0] - c_ks[-1]) < 0.05), c_ks[-1] + 15.0)
                ext_limit = max(ext_limit, last_out + min(cap_up, max(COMMON['culprit_wait_floor_s'], trouble_up)) + 10.0)
        while at() < ext_limit:
            # Check if every culprit's owed occurrences at kill_window are saved (no open due < kill_window!)
            all_settled = True
            b_now = get_base()
            for cn in culprit_names:
                if any((cn, d_s) not in first_with_recv for d_s in owed_by_c[cn]):
                    all_settled = False
                    break
                if b_now:
                    st, ch, _, _, _ = http_req(f'{b_now}{cn}', timeout=0.5)
                    if st == 200 and ch:
                        open_owed = [o for o in ch.get('occurrences', []) if o.get('state') == 'open' and round(o['due'] / 1000.0 - A) < kill_window]
                        if open_owed:
                            all_settled = False
                            break
            if all_settled and any(owed_by_c[cn] for cn in culprit_names):
                time.sleep(1.2)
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
    def ledger_now():
        return {i:[l.split() for l in open(f'{d}/{i}') if l.endswith('\n')] for i in ids}
    H = {}
    t_end = time.time()
    while time.time() - t_end < COMMON['restart_max_s']:
        b = get_base()
        if b:
            before=ledger_now()
            ok = True
            for i in ids:
                st, h, _, _, _ = http_req(f'{b}{i}', timeout=1.5)
                if st == 200 and h:
                    H[i] = h
                else:
                    ok = False
            if ok and before==ledger_now():
                break
        time.sleep(0.15)
    if len(H) < len(ids):
        outages.append([t_final_kill, at(), True])

    if len(H)!=len(ids) or not ok or before!=ledger_now(): raise RuntimeError('unstable final read')
    L=before
    brackets = {f'{s}:{due_s}': [last_without_send.get((s, due_s), 0.0), tr] for (s, due_s), tr in first_with_recv.items()}
    culprit_snaps = [[t, w] for (t, nm, w) in hold_samples if nm == 'culprit'] if 'culprit' in culprit_names else None

    rec = {
        'last_without': {f'{nm}:{d}':ts for (nm,d),ts in last_without_send.items() if (nm,d) not in first_with_recv},
        'kind': kind,
        'anchor': A,
        'window_end': window_end,
        'history': H,
        'ledger': L,
        'brackets': brackets,
        'kills': kill_records,
        'extra_kill_ts': extra_kill_ts,
        'outages': outages,
        'e_stats': e_stats,
        'culprit_snapshots': culprit_snaps,
        'hold_samples': hold_samples,
        'time_limit_s': spec['time_limit_s'],
        'k_culprits': spec['k_culprits'],
        'require_b_alternating': (kind == 'B' and mode == 'timetable-b'),
    }
    if kill_errors: raise RuntimeError(kill_errors)
    return rec

def main():
    os.makedirs(W, exist_ok=True)
    net = False
    plans = {
        'A':[('timetable','A')],
        'B':[('timetable-b','B')],
        'C':[('unprotected','C')],
        'D':[('unprotected','D')],
        'E':[('unprotected','E-'+a+'-'+b) for a in ('pause','delete') for b in ('down','lost')],
        'F':[('timetable-f','F')]}
    if SUITE not in plans:
        raise ValueError(f'Unknown suite: {SUITE}')
    plan = plans[SUITE]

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
