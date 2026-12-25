#!/usr/bin/env python3
"""
Q08 v7.1 runner (all workloads A-F): runs Docker workloads using frozen spec.py
and delegates all verdict checks to judge.py.
Suites (all < 1 GB total RAM, zero swap):
  defects (A) : unprotected, x-postpone-forever, x-replace-culprit-occ, x-never-saves, timetable  (976 MB)
  B           : unprotected, timetable-b (also verifies alternating triggers)                     (544 MB)
  C           : unprotected (Q07 longest-waiting-first), x-started-first                          (544 MB)
  D           : unprotected, x-pause-after-two                                                    (544 MB)
  pause   (E) : E-pause-down, E-pause-lost, E-delete-down, E-delete-lost                          (832 MB)
  F           : unprotected, x-per-occurrence, x-most-interruptions, x-hold-after-first, timetable-f (976 MB)
  calm        : no-disturbance controls for A, B, C, D (all must PASS)                            (832 MB)
Usage: python3 defects_and_measurement.py <work_dir> <prefix> <defects | B | C | D | pause | F | calm>
"""
import datetime, json, os, re, statistics, subprocess as sp, sys, threading, time, urllib.request, uuid
from judge import judge, up_time_between
from spec import COMMON, DOCKER_LIMITS, E_CLIENT, TIMETABLES, workload_spec

W = os.path.abspath(sys.argv[1])
P = sys.argv[2]
SUITE = sys.argv[3] if len(sys.argv) > 3 else 'defects'
HERE = os.path.dirname(os.path.abspath(__file__))
APP = f'{HERE}/app'
RUN = f'q08-final={uuid.uuid4().hex}'
RIGHTS = ['--cap-drop', 'ALL', '--cap-add', 'SETUID', '--cap-add', 'SETGID', '--security-opt', 'no-new-privileges']
SVC_LIMITS = ['--memory', DOCKER_LIMITS['svc_memory'], '--memory-swap', DOCKER_LIMITS['svc_memory'], '--pids-limit', DOCKER_LIMITS['svc_pids'], '--cpus', DOCKER_LIMITS['cpus']]
DB_LIMITS = ['--memory', DOCKER_LIMITS['db_memory'], '--memory-swap', DOCKER_LIMITS['db_memory'], '--pids-limit', DOCKER_LIMITS['db_pids'], '--cpus', DOCKER_LIMITS['cpus']]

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

def run_case(idx, mode, kind, A, no_kills=False):
    spec = workload_spec(kind)
    d = f'{W}/{idx}-{mode}-{kind}{"-calm" if no_kills else ""}'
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
       '-e', f'FIRST_USER={COMMON["first_user_base"] + idx * COMMON["first_user_stride"]}', '-e', f'ANCHOR={A * 1000}',
       '-e', f'SLOTS={slots}', '-e', f'LIMIT={limit_ms}', '-e', f'PROCESSES={COMMON["processes_per_schedule"]}', '-e', f'MODE={mode}',
       '-e', f'DB=postgres://postgres:x@{P}-db/d{idx}',
       '-e', f'PERIODS={json.dumps(periods)}', '-e', f'COMMANDS={json.dumps(cmds)}',
       '-e', f'TIMETABLES={json.dumps(TIMETABLES)}',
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
    hold_samples = []   # [t_recv_rel, sched_name, waiting_dict, t_send_rel]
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
            rk = sp.run(['docker', 'kill', '-s', 'KILL', c], capture_output=True, text=True, timeout=15)
            if rk.returncode != 0 and 'is not running' not in rk.stderr:
                kill_errors.append(f'kill rc={rk.returncode}: {rk.stderr.strip()[:80]}')
            kt = at()
            running_now = running_from_ledgers(d, ids, A, last_kill_t_ref[0])
            if trigger and trig_due_s is not None and trigger not in running_now:
                running_now[trigger] = trig_due_s
            last_kill_t_ref[0] = kt
            kill_records.append({'t': kt, 'trigger': trigger, 'running': running_now})
            reset_base()
            if is_e and kind.endswith('-down') and not down_event.is_set():
                down_event.set()
                time.sleep(E_CLIENT['down_hold_s'])
            rs = sp.run(['docker', 'start', c], capture_output=True, text=True, timeout=20)
            if rs.returncode != 0:
                kill_errors.append(f'start rc={rs.returncode}: {rs.stderr.strip()[:80]}')
        t_up = None
        while at() < kt + COMMON['restart_max_s']:
            b3 = get_base()
            if b3:
                st3, _, _, tr3, _ = http_req(f'{b3}', timeout=COMMON['ready_timeout_s'])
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
            time.sleep(COMMON['killer_poll_s'])

    def fixed_killer_thread():
        """For Workloads C and D: kill at exact frozen timestamps (fixed_kill_times_s)."""
        for target_s in spec['fixed_kill_times_s']:
            while not stop_flag.is_set() and at() < target_s:
                time.sleep(COMMON['fixed_killer_poll_s'])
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
                st, h, ts, tr, _ = http_req(f'{b}{i}', timeout=COMMON['poll_timeout_s'])
                if st != 200 or not h:
                    poll_err += 1
                    continue
                poll_ok += 1
                ts_rel, tr_rel = ts - A, tr - A
                if h.get('waiting'):
                    w = h['waiting']
                    prev = last_w.get(i)
                    if not prev or prev[1] != w or (tr_rel - prev[0]) >= COMMON['hold_sample_repeat_s']:
                        hold_samples.append([round(tr_rel, 3), i, w, round(ts_rel, 3)])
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
            down_event.wait(timeout=E_CLIENT['down_wait_timeout_s'])
            time.sleep(E_CLIENT['down_settle_s'])
        else:
            while at() < E_CLIENT['lost_start_s'] and not stop_flag.is_set():
                time.sleep(0.05)
        t_req0 = at()
        tries = 0
        errs = []
        confirmed_at = None
        restarted_lost = False
        while at() < E_CLIENT['client_cutoff_s'] and not stop_flag.is_set():
            tries += 1
            b = get_base()
            if not b:
                errs.append('down:no-port')
                time.sleep(E_CLIENT['retry_interval_s'])
                continue
            st, _, ts, tr, err = http_req(f'{b}culprit/{action}', post=True, timeout=E_CLIENT['req_timeout_s'])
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
            time.sleep(E_CLIENT['retry_interval_s'])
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

    kt = None if no_kills else threading.Thread(target=fixed_killer_thread if kind in ('C', 'D') else culprit_killer_thread, daemon=True)
    pt = threading.Thread(target=poller_thread, daemon=True)
    if kt:
        kt.start()
    pt.start()
    et = None

    at_cutoff = None
    if is_e or kind in ('C', 'D') or no_kills:
        if is_e:
            et = threading.Thread(target=e_client_thread, daemon=True)
            et.start()
        while at() < kill_window:
            time.sleep(COMMON['poll_interval_s'])
        window_end = at()
    else:
        # Workloads A, B, F: wait through kill_window, then follow the REAL deadline of every owed start and its 5 s save!
        while at() < kill_window:
            time.sleep(COMMON['poll_interval_s'])
        if kt:
            kt.join(timeout=COMMON['restart_max_s'] + 2.0)
        # Capture at_cutoff awaiting snapshot for every schedule right at kill_window
        b_cut = get_base()
        if b_cut:
            snap_cut = {}
            for i in ids:
                st_c, hc, ts_c, tr_c, _ = http_req(f'{b_cut}{i}', timeout=COMMON['ready_timeout_s'])
                if st_c == 200 and hc:
                    snap_cut[i] = {'awaiting': hc.get('awaiting', []), 't_send': round(ts_c - A, 3), 't_recv': round(tr_c - A, 3)}
            if snap_cut:
                at_cutoff = snap_cut
        cap_up = max(COMMON['culprit_wait_floor_s'], spec['k_culprits'] * (spec['time_limit_s'] + COMMON['cap_allowance_s']))
        margin = COMMON['culprit_save_max_s'] + COMMON['settle_deadline_margin_s']
        ext_limit = kill_window + COMMON['min_ext_after_kw_s']
        owed_by_c = {cn: set() for cn in culprit_names}
        allowed_by_c = {cn: COMMON['culprit_wait_floor_s'] for cn in culprit_names}
        for kr in kill_records:
            for cn in culprit_names:
                if cn in kr['running']:
                    owed_by_c[cn].add(kr['running'][cn])
        for cn in culprit_names:
            c_ks = sorted(kr['t'] for kr in kill_records if cn in kr['running'])
            if c_ks:
                trouble_up = up_time_between(c_ks[0], c_ks[-1], outages)
                allowed_by_c[cn] = min(cap_up, max(COMMON['culprit_wait_floor_s'], trouble_up))
                last_out = next((o[1] for o in outages if abs(o[0] - c_ks[-1]) < 0.05), c_ks[-1] + COMMON['restart_max_s'])
                ext_limit = max(ext_limit, last_out + allowed_by_c[cn] + margin)
        while at() < ext_limit:
            all_settled = True
            b_now = get_base()
            for cn in culprit_names:
                if any((cn, d_s) not in first_with_recv for d_s in owed_by_c[cn]):
                    all_settled = False
                if not b_now:
                    all_settled = False
                    continue
                st, ch, _, _, _ = http_req(f'{b_now}{cn}', timeout=COMMON['ready_timeout_s'])
                if st != 200 or not ch:
                    all_settled = False
                    continue
                for o in ch.get('occurrences', []):
                    d_s = round(o['due'] / 1000.0 - A)
                    if o.get('state') == 'open' and d_s < kill_window:
                        all_settled = False
                        # Follow real deadline of this owed occurrence (waiting for first start OR already started!)
                        o_atts = [a for a in ch.get('attempts', []) if round(a['due'] / 1000.0 - A) == d_s]
                        if not o_atts:
                            prev_saves = [first_with_recv[(cn, pd)] for (sc2, pd) in first_with_recv if sc2 == cn and pd < d_s]
                            ref_t = max(max(prev_saves) if prev_saves else float(d_s), float(d_s))
                            out_after = sum(max(0.0, o2[1] - max(ref_t, o2[0])) for o2 in outages if o2[1] > ref_t)
                            ext_limit = max(ext_limit, ref_t + out_after + allowed_by_c[cn] + margin)
                        else:
                            last_a = o_atts[-1]
                            if last_a.get('state') == 'running' and last_a.get('begun'):
                                t_st = last_a['begun'] / 1000.0 - A
                                ext_limit = max(ext_limit, t_st + margin)
            if all_settled and any(owed_by_c[cn] for cn in culprit_names):
                time.sleep(COMMON['settle_post_save_s'])
                break
            time.sleep(COMMON['settle_poll_s'])
        window_end = at()

    stop_flag.set()
    if kt:
        kt.join(timeout=17)
    pt.join(timeout=5)
    if et:
        et.join(timeout=5)

    # Final restart to verify durability after restart
    sh('docker', 'kill', '-s', 'KILL', c, check=False)
    t_final_kill = at()
    extra_kill_ts.append(t_final_kill)
    reset_base()
    sh('docker', 'start', c, check=False)
    H, hist_read = {}, {}
    t_end = time.time()
    while time.time() - t_end < COMMON['restart_max_s']:
        b = get_base()
        if b:
            ok = True
            for i in ids:
                st, h, ts_h, tr_h, _ = http_req(f'{b}{i}', timeout=COMMON['http_timeout_s'])
                if st == 200 and h:
                    H[i] = h
                    hist_read[i] = [round(ts_h - A, 3), round(tr_h - A, 3)]
                else:
                    ok = False
            if ok:
                break
        time.sleep(COMMON['settle_poll_s'])
    if len(H) < len(ids):
        outages.append([t_final_kill, at(), True])

    open(f'{d}/change.jsonl', 'w').write(sh('docker', 'exec', f'{P}-db', 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-d', f'd{idx}', '-Atc', 'select row_to_json(x) from (select c.*, extract(epoch from pg_xact_commit_timestamp(tx::xid)) * 1000 as saved from change c order by seq) x'))
    L = {i: [l.split() for l in open(f'{d}/{i}') if l.endswith('\n')] for i in ids}
    brackets = {f'{s}:{due_s}': [last_without_send.get((s, due_s), 0.0), tr] for (s, due_s), tr in first_with_recv.items()}
    lw_map = {f'{s}:{due_s}': round(ts, 6) for (s, due_s), ts in last_without_send.items()}
    culprit_snaps = [[row[0], row[2]] for row in hold_samples if row[1] == 'culprit'] if 'culprit' in culprit_names else None

    rec = {
        'kind': kind,
        'anchor': A,
        'places': slots,
        'window_end': window_end,
        'history': H,
        'ledger': L,
        'brackets': brackets,
        'last_without': lw_map,
        'kills': kill_records,
        'extra_kill_ts': extra_kill_ts,
        'outages': outages,
        'e_stats': e_stats,
        'culprit_snapshots': culprit_snaps,
        'hold_samples': hold_samples,
        'at_cutoff': at_cutoff,
        'history_read': hist_read,
        'time_limit_s': spec['time_limit_s'],
        'k_culprits': spec['k_culprits'],
        'no_kills': no_kills,
        'require_b_alternating': (kind == 'B' and mode == 'timetable-b' and not no_kills),
    }
    verdict = judge(rec)
    if kill_errors:
        verdict['restart_failures'].extend(kill_errors)
        verdict['status'] = 'FAIL'
        verdict['v6_pass'] = False

    rec_path = f'{d}/record.json'
    with open(rec_path, 'w') as rf:
        json.dump({'mode': mode, 'kind': kind, 'no_kills': no_kills, 'record': rec, 'verdict': verdict}, rf)

    kill_t_only = [kr['t'] for kr in kill_records]
    b_ms = [round((hi - lo) * 1000, 1) for (lo, hi) in brackets.values()]
    ck_ms = [round((hi - lo) * 1000, 1) for (lo, hi) in brackets.values() if any(lo <= k_ <= hi for k_ in kill_t_only)]

    extra_c = {}
    if kind == 'C' and mode == 'unprotected' and not no_kills and (verdict.get('c_report') or {}).get('investigate_le_5'):
        extra_c['c_investigation_required'] = f"unprotected C had <=5 saved results in 40s for {verdict['c_report']['investigate_le_5']}"

    return {
        'mode': mode,
        'kind': kind,
        'kills': len(kill_records),
        'kill_times': [round(kr['t'], 2) for kr in kill_records[:8]],
        'kill_triggers': [kr['trigger'] for kr in kill_records[:8]],
        'window_end_s': round(window_end, 1),
        'record_path': rec_path,
        **verdict,
        **extra_c,
        'e_stats': e_stats,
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
    plans = {
        'defects': [
            ('unprotected', 'A'),
            ('x-postpone-forever', 'A'),
            ('x-replace-culprit-occ', 'A'),
            ('x-never-saves', 'A'),
            ('timetable', 'A'),
        ],
        'B': [
            ('unprotected', 'B'),
            ('timetable-b', 'B'),
        ],
        'C': [
            ('unprotected', 'C'),
            ('x-started-first', 'C'),
        ],
        'log': [
            ('unprotected', 'C'),
            ('x-early-accept', 'C'),
            ('x-launch-before-commit', 'C'),
            ('slow-commit', 'C'),
        ],
        'D': [
            ('unprotected', 'D'),
            ('x-pause-after-two', 'D'),
        ],
        'pause': [
            ('unprotected', 'E-pause-down'),
            ('unprotected', 'E-pause-lost'),
            ('unprotected', 'E-delete-down'),
            ('unprotected', 'E-delete-lost'),
        ],
        'F': [
            ('unprotected', 'F', False),
            ('x-per-occurrence', 'F', False),
            ('x-most-interruptions', 'F', False),
            ('x-hold-after-first', 'F', False),
            ('timetable-f', 'F', False),
        ],
        'calm': [
            ('unprotected', 'A', True),
            ('unprotected', 'B', True),
            ('unprotected', 'C', True),
            ('unprotected', 'D', True),
        ],
    }
    if SUITE not in plans:
        raise ValueError(f'Unknown suite: {SUITE}')
    plan = [p if len(p) == 3 else (p[0], p[1], False) for p in plans[SUITE]]

    try:
        sh('docker', 'network', 'create', '--label', RUN, P)
        net = True
        sh('docker', 'run', '-d', '--label', RUN, *DB_LIMITS, '--name', f'{P}-db', '--network', P,
           '-e', 'POSTGRES_PASSWORD=x', 'postgres:17-alpine', '-c', 'track_commit_timestamp=on', '-c', f'max_connections={DOCKER_LIMITS["db_max_connections"]}')
        while sp.run(['docker', 'exec', f'{P}-db', 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-qc', 'select 1'], capture_output=True).returncode:
            time.sleep(0.25)
        sh('docker', 'exec', f'{P}-db', 'sh', '-c', ' && '.join(f'createdb -h 127.0.0.1 -U postgres d{i}' for i in range(len(plan))))
        A = int(time.time()) + COMMON['anchor_lead_s']
        out = [None] * len(plan)
        def worker(i, m, k, nk):
            try:
                out[i] = run_case(i, m, k, A, no_kills=nk)
            except Exception as e:
                out[i] = {'mode': m, 'kind': k, 'no_kills': nk, 'error': f'{type(e).__name__}: {e}'}
        threads = [threading.Thread(target=worker, args=(i, m, k, nk)) for i, (m, k, nk) in enumerate(plan)]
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
