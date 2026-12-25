"""
Pure v7.1 (+ Workload C decision) verdict evaluator (judge.py) for Workloads A-F and calm controls.
Pipeline:
  1. Validate observer fixture consistency (broken collector records -> INCONCLUSIVE).
  2. Build one independent physical timeline from kills + ledger S/E on [0, window_end].
     Each E consumes at most one live S; every kill expires all live starts before it.
  3. Match service history 1-to-1 against the timeline per container life (prev_k, next_k],
     and enforce the per-schedule causal chain: command end -> result durable -> latest due accepted -> launch.
  4. Validate every published wait status and cutoff snapshot over its [t_send, t_recv] interval,
     classifying full messages against the reviewed table (unlisted -> INCONCLUSIVE).
  5. Evaluate workload criteria (A-F, calm, C combined >=6 each & >=4 with >=7) with strict 3-way
     interval verdicts (PASS / FAIL / INCONCLUSIVE).
  6. Compute comparison metrics on [0, compare_end] and settlement_metrics on (compare_end, window_end]
     using save-time bounds [save_lo, save_hi] for saved results and delays.
No Docker, no clock calls, deterministic. All constants from spec.py.
"""
import datetime, statistics
from dataclasses import dataclass
from typing import Optional
from spec import COMMON, Q02_R1, STATUS_MESSAGES, TOL, workload_spec

EPS = 1e-9
ORDER_TOL = 0.005
VALID_ATT_STATES = {'running', 'interrupted', 'success', 'failed', 'not started'}
VALID_OCC_STATES = {'open', 'success', 'failed', 'unknown', 'not started'}
OK_CODES = {'0', 'exit 0'}
OK_WHYS = {'', '0', 'exit 0', 'ok', 'success'}

@dataclass
class Run:
    sched: str
    due_ms: int
    s_t: float
    end_t: Optional[float] = None
    exit_code: Optional[str] = None
    outcome: str = 'live'   # 'live' | 'killed' | 'exited'
    kill_t: Optional[float] = None

def up_time_between(t1, t2, outages):
    if t2 <= t1:
        return 0.0
    return max(0.0, (t2 - t1) - sum(max(0.0, min(t2, o[1]) - max(t1, o[0])) for o in outages))

def iso_utc(ms):
    return datetime.datetime.fromtimestamp(ms / 1000.0, datetime.timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')

def parse_kills(kills, default_culprit=None):
    out = []
    for k in kills:
        if isinstance(k, dict):
            out.append({'t': float(k['t']), 'trigger': k.get('trigger'),
                        'running': {str(nm): int(ds) for nm, ds in (k.get('running') or {}).items()}, 'is_dict': True})
        elif isinstance(k, (list, tuple)):
            if len(k) == 2:
                out.append({'t': float(k[0]), 'trigger': default_culprit,
                            'running': {default_culprit: int(k[1])} if default_culprit else {}, 'is_dict': False})
            elif len(k) >= 3:
                trig = k[2]
                running = k[3] if len(k) >= 4 and isinstance(k[3], dict) else ({trig: int(k[1])} if trig else {})
                out.append({'t': float(k[0]), 'trigger': trig, 'running': running, 'is_dict': False})
    return sorted(out, key=lambda x: x['t'])

def _bound_check(opt_ok, pess_ok, fail_list, inc_list, fail_msg, inc_msg):
    if not opt_ok:
        fail_list.append(fail_msg)
    elif not pess_ok:
        inc_list.append(inc_msg)

def _clip(ivs, lo=-float('inf'), hi=float('inf')):
    out = []
    for a, b in ivs:
        na, nb = max(a, lo), min(b, hi)
        if na <= nb + EPS:
            out.append((na, nb))
    return out

def _cut(ivs, lo, hi):
    if hi <= lo + EPS:
        return ivs
    out = []
    for a, b in ivs:
        if b <= lo + EPS or a >= hi - EPS:
            out.append((a, b))
        else:
            if a < lo - EPS:
                out.append((a, lo))
            if b > hi + EPS:
                out.append((hi, b))
    return out

def judge(rec):
    kind = rec['kind']
    W = workload_spec(kind)
    A = rec['anchor']
    A_ms = round(A * 1000)
    H, L = rec['history'], rec['ledger']
    brackets, last_without = rec.get('brackets') or {}, rec.get('last_without') or {}
    outages = rec.get('outages', [])
    window_end = float(rec.get('window_end', W['kill_window_s']))
    e_stats = rec.get('e_stats')
    hold_samples, culprit_snapshots = rec.get('hold_samples'), rec.get('culprit_snapshots')
    at_cutoff = rec.get('at_cutoff')
    time_limit_s = float(rec.get('time_limit_s', (rec['timeout_ms'] / 1000.0) if rec.get('timeout_ms') else W['time_limit_s']))
    k_culprits = rec.get('k_culprits', W['k_culprits'])
    no_kills = bool(rec.get('no_kills', False))
    status_map = dict(STATUS_MESSAGES)
    if isinstance(rec.get('status_messages'), dict):
        status_map.update(rec['status_messages'])

    scheds = W['schedules']
    sched_by_name = {s['name']: s for s in scheds}
    culprit_names = [s['name'] for s in scheds if s['role'] == 'culprit']
    healthy_scheds = [s for s in scheds if s['role'] == 'healthy']
    norm_kills = parse_kills(rec.get('kills', []), default_culprit=(culprit_names[0] if len(culprit_names) == 1 else None))

    restart_fails, healthy_fails, spacing_fails, identity_fails, e_fails, inc = [], [], [], [], [], []
    fb = lambda nm: identity_fails if nm in culprit_names else healthy_fails
    on_grid = lambda v, p_ms: isinstance(v, int) and v >= A_ms and (v - A_ms) % p_ms == 0
    raw_br = lambda nm, ds: (float(brackets[f'{nm}:{ds}'][0]), float(brackets[f'{nm}:{ds}'][1])) if f'{nm}:{ds}' in brackets else (None, None)

    # 1. Observer fixture consistency & restart limits
    if rec.get('places') is not None and rec['places'] != W['places']:
        inc.append(f'fixture mismatch: places={rec["places"]} != {W["places"]}')
    if k_culprits != W['k_culprits']:
        inc.append(f'fixture mismatch: k_culprits={k_culprits} != {W["k_culprits"]}')
    for idx, (dt, ut, to) in enumerate(outages):
        if ut < dt - EPS:
            restart_fails.append(f'restart#{idx+1} inverted outage [{dt:.2f}, {ut:.2f}]')
        elif to or (ut - dt) > COMMON['restart_max_s'] + EPS:
            restart_fails.append(f'restart#{idx+1}@{dt:.1f}s took {ut - dt:.1f}s > {COMMON["restart_max_s"]:.0f}s (timed_out={to})')
    for idx, k in enumerate(norm_kills):
        if k['t'] < -EPS:
            inc.append(f'fixture error: kill#{idx+1}@{k["t"]:.2f}s predates anchor')
        if not any(abs(o[0] - k['t']) <= 0.15 for o in outages):
            inc.append(f'fixture error: kill#{idx+1}@{k["t"]:.2f}s missing restart outage')
        if k['is_dict']:
            trig = k['trigger']
            if kind in ('C', 'D'):
                if trig is not None and trig != 'fixed-timer':
                    inc.append(f'fixture error: kill#{idx+1} invalid trigger={trig!r}')
            elif not trig or trig not in culprit_names:
                inc.append(f'fixture error: kill#{idx+1} invalid trigger={trig!r}')
            for nm, ds in k['running'].items():
                if nm not in sched_by_name or not on_grid(A_ms + ds * 1000, sched_by_name[nm]['period_s'] * 1000):
                    inc.append(f'fixture error: kill#{idx+1} invalid running {nm}:{ds}')

    missing_h = [s['name'] for s in scheds if s['name'] not in H]
    if missing_h and (not kind.startswith('E-') or 'culprit' in missing_h):
        restart_fails.append(f'history missing after final restart: {missing_h}')
        return {'status': 'FAIL', 'v6_pass': False, 'restart_failures': restart_fails, 'healthy_failures': healthy_fails,
                'culprit_spacing_failures': spacing_fails, 'culprit_identity_failures': identity_fails,
                'e_failures': e_fails, 'inconclusive': inc, 'metrics': {}}

    all_kill_ts = sorted([k['t'] for k in norm_kills] + list(rec.get('extra_kill_ts') or []))
    win_kill_ts = [kt for kt in all_kill_ts if kt <= window_end + EPS]
    first_post_kill = next((kt for kt in all_kill_ts if kt > window_end + EPS), None)

    # 2. Independent Physical Timeline (kills + ledger S/E on [0, window_end])
    runs_by_sched, runs_by_due, all_eok_dues = {}, {}, {}
    for s in scheds:
        nm, p_ms = s['name'], s['period_s'] * 1000
        tf = fb(nm)
        evs, eok_full = [], set()
        for parts in L.get(nm, []):
            if not parts:
                continue
            try:
                if parts[0] == 'S' and len(parts) >= 5:
                    dm, ts_ms = int(parts[1]), int(parts[2])
                    evs.append((ts_ms / 1000.0 - A, 1, 'S', dm, (ts_ms, parts[3], parts[4])))
                elif parts[0] == 'E' and len(parts) >= 4:
                    dm, ts_ms = int(parts[1]), int(parts[2])
                    if parts[3] == '0':
                        eok_full.add(dm)
                    evs.append((ts_ms / 1000.0 - A, 0, 'E', dm, parts[3]))
                else:
                    tf.append(f'{nm} malformed ledger line: {parts}')
            except ValueError:
                tf.append(f'{nm} malformed ledger line: {parts}')
        all_eok_dues[nm] = eok_full
        evs.extend((kt, 2, 'K', -1, None) for kt in all_kill_ts)
        evs.sort(key=lambda x: (x[0], x[1]))

        live_run, completed_dues, s_runs = None, {}, []
        for t_rel, _, tag, dm, payload in evs:
            if tag == 'K':
                if live_run is not None:
                    live_run.outcome, live_run.kill_t, live_run = 'killed', t_rel, None
            elif tag == 'S':
                if t_rel > window_end + EPS:
                    continue
                ts_ms, key, due_iso = payload
                if not on_grid(dm, p_ms):
                    tf.append(f'{nm} ledger S off-grid due_ms={dm}')
                elif ts_ms < dm:
                    tf.append(f'{nm} due_ms={dm} ledger S@{ts_ms} launched before due time')
                want_iso = iso_utc(dm)
                if key != f'{nm}/{want_iso}' or due_iso != want_iso:
                    tf.append(f'{nm} due_ms={dm} wrong key/due_time ({key}, {due_iso})')
                if live_run is not None:
                    tf.append(f'{nm} overlap: due_ms={dm} started@{t_rel:.2f}s while due_ms={live_run.due_ms}@{live_run.s_t:.2f}s still alive')
                ds = (dm - A_ms) // 1000 if on_grid(dm, p_ms) else None
                _, shi = raw_br(nm, ds) if ds is not None else (None, None)
                if shi is not None and t_rel > shi + EPS:
                    tf.append(f'{nm} due={ds} repeated@{t_rel:.2f}s after saved@{shi:.2f}s')
                elif dm in completed_dues and not any(completed_dues[dm] <= kt <= t_rel for kt in win_kill_ts):
                    tf.append(f'{nm} due_ms={dm} repeated@{t_rel:.2f}s without crash after completed@{completed_dues[dm]:.2f}s')
                run = Run(nm, dm, t_rel)
                s_runs.append(run)
                runs_by_due.setdefault((nm, dm), []).append(run)
                live_run = run
            elif tag == 'E':
                if t_rel > window_end + EPS and (live_run is None or live_run.due_ms != dm):
                    continue
                if not on_grid(dm, p_ms):
                    tf.append(f'{nm} ledger E off-grid due_ms={dm}')
                if live_run is None or live_run.due_ms != dm:
                    tf.append(f'{nm} due_ms={dm} ledger E@{t_rel:.2f}s without matching live S')
                    continue
                live_run.end_t, live_run.exit_code, live_run.outcome = t_rel, payload, 'exited'
                completed_dues[dm] = t_rel
                if payload != '0' and (not kind.startswith('E-') or s['role'] == 'healthy'):
                    tf.append(f'{nm} due_ms={dm} ledger E non-zero exit code={payload}')
                live_run = None
        runs_by_sched[nm] = s_runs

    for idx, k in enumerate(norm_kills):
        if k['is_dict'] and (k['running'] or kind in ('A', 'B', 'F') or kind.startswith('E-')):
            for s in scheds:
                nm = s['name']
                if any(r.s_t <= k['t'] - 0.15 and r.outcome == 'killed' and abs((r.kill_t or -1e9) - k['t']) <= EPS for r in runs_by_sched[nm]) and nm not in k['running']:
                    inc.append(f'fixture error: kill#{idx+1}@{k["t"]:.2f}s roster omits live victim {nm}')

    # Validate explicit save brackets & durability
    save_bounds = {}  # (nm, due_s) -> (lo, hi, is_censored)
    for bk, val in brackets.items():
        if ':' not in bk:
            healthy_fails.append(f'malformed bracket key {bk}'); continue
        nm, ds_str = bk.split(':', 1)
        if nm not in sched_by_name:
            healthy_fails.append(f'bracket for unknown schedule {nm}'); continue
        ds_int, dm = int(ds_str), A_ms + int(ds_str) * 1000
        tf = fb(nm)
        if not on_grid(dm, sched_by_name[nm]['period_s'] * 1000):
            tf.append(f'{nm} off-grid bracket due={ds_str}')
        lo, hi = float(val[0]), float(val[1])
        if lo > hi + EPS: tf.append(f'{nm} due={ds_str} inverted bracket [{lo},{hi}]')
        if lo < -EPS: tf.append(f'{nm} due={ds_str} negative bracket lo={lo}')
        if hi < ds_int - EPS: tf.append(f'{nm} due={ds_str} saved@{hi:.2f}s before due time {ds_int}s')
        if nm in H:
            h = H[nm]
            if not (any(a.get('due') == dm and a.get('state') == 'success' for a in h.get('attempts', []))
                    and any(o.get('due') == dm and o.get('state') == 'success' for o in h.get('occurrences', []))):
                tf.append(f'{nm} due={ds_str} saved before restart vanished after restart')
        ex_runs = [r for r in runs_by_due.get((nm, dm), []) if r.outcome == 'exited' and r.exit_code == '0']
        if ex_runs and hi < min(r.end_t for r in ex_runs) - EPS:
            tf.append(f'{nm} due={ds_str} saved@{hi:.2f}s before command ended@{min(r.end_t for r in ex_runs):.2f}s')
        save_bounds[(nm, ds_int)] = (max(lo, min(r.end_t for r in ex_runs)) if ex_runs else lo, hi, False)

    # 3. 1-to-1 Matching of Service History to Physical Timeline + Rule 1 (Causal chain)
    lim_expected_ms = round(time_limit_s * 1000)
    uncertain_atts = {s['name']: [] for s in scheds}
    for s in scheds:
        nm, p_ms = s['name'], s['period_s'] * 1000
        tf, h = fb(nm), H.get(nm)
        if h is None:
            continue
        state, occs, atts, gaps, awaiting = h.get('state'), h.get('occurrences', []), h.get('attempts', []), h.get('gaps', []), h.get('awaiting', [])
        must_succeed = (not kind.startswith('E-') or s['role'] == 'healthy')
        if must_succeed and state != 'active':
            tf.append(f'{nm} state={state} != active')

        occ_by_due = {}
        for o in occs:
            dm, ost = o.get('due'), o.get('state')
            if not on_grid(dm, p_ms): tf.append(f'{nm} off-grid occurrence due={dm}')
            if ost not in VALID_OCC_STATES: tf.append(f'{nm} invalid occurrence state={ost}')
            if must_succeed and ost in ('failed', 'not started', 'unknown'): tf.append(f'{nm} due={dm} occurrence marked {ost}')
            if ost in ('open', 'success') and o.get('reason'): tf.append(f'{nm} due={dm} {ost} occurrence has reason={o["reason"]!r}')
            if isinstance(o.get('accepted'), (int, float)) and isinstance(dm, int):
                if o['accepted'] < dm:
                    tf.append(f'{nm} due_ms={dm} accepted={o["accepted"]} before due time')
                elif on_grid(dm, p_ms) and o['accepted'] >= dm + p_ms:
                    tf.append(f'{nm} due={(dm - A_ms)//1000} stale acceptance@{o["accepted"]/1000.0 - A:.3f}s after newer due={(dm + p_ms - A_ms)//1000} passed')
            if dm in occ_by_due: tf.append(f'{nm} has duplicate occurrences')
            occ_by_due[dm] = o
        acc_ms = {dm for dm in occ_by_due if isinstance(dm, int)}
        open_occs = [o for o in occs if o.get('state') == 'open']
        if len(open_occs) > 1: tf.append(f'{nm} has {len(open_occs)} open occurrences')
        if len(open_occs) == 1 and acc_ms and open_occs[0].get('due') != max(acc_ms):
            tf.append(f'{nm} open occurrence due={open_occs[0].get("due")} is not latest')

        valid_gaps = []
        for g in gaps:
            if g.get('sched') is not None and g['sched'] != nm:
                tf.append(f'{nm} gap owned by wrong schedule {g["sched"]!r}')
            f_ms, l_ms, why = g.get('first'), g.get('last'), (g.get('why') or '').strip()
            if not on_grid(f_ms, p_ms) or not on_grid(l_ms, p_ms) or f_ms > l_ms:
                tf.append(f'{nm} invalid gap range ({f_ms}, {l_ms})'); continue
            if isinstance(g.get('count'), int) and g['count'] != 1 + (l_ms - f_ms) // p_ms:
                tf.append(f'{nm} gap ({f_ms},{l_ms}) wrong count {g["count"]} != {1 + (l_ms - f_ms) // p_ms}')
            if not why: tf.append(f'{nm} gap ({f_ms}, {l_ms}) missing reason')
            else: valid_gaps.append((f_ms, l_ms))
            if any(f_ms <= d <= l_ms for d in acc_ms): tf.append(f'{nm} gap ({f_ms}, {l_ms}) overlaps accepted occurrence')
            wl = why.lower()
            if state == 'active' and len(open_occs) == 1 and isinstance(open_occs[0].get('due'), int) and l_ms > open_occs[0]['due'] and 'paused' not in wl:
                tf.append(f'{nm} active schedule has gap ({f_ms}, {l_ms}) after open due={open_occs[0]["due"]}')
            if (state == 'active' and 'deleted' in wl) or ((not kind.startswith('E-') or nm != 'culprit') and ('deleted' in wl or 'paused' in wl)):
                tf.append(f'{nm} impossible gap reason "{why}" in {kind}')
        valid_gaps.sort()
        for j in range(len(valid_gaps) - 1):
            if valid_gaps[j][1] >= valid_gaps[j + 1][0]: tf.append(f'{nm} overlapping gaps {valid_gaps[j]} and {valid_gaps[j+1]}')
        if acc_ms:
            for d_chk in range(A_ms, max(acc_ms), p_ms):
                if d_chk not in acc_ms and not any(lo_ <= d_chk <= hi_ for lo_, hi_ in valid_gaps):
                    tf.append(f'{nm} hole before accepted due={(max(acc_ms) - A_ms)//1000}: due={(d_chk - A_ms)//1000} unexplained')

        if len(awaiting) != len(set(awaiting)): tf.append(f'{nm} duplicate entries in awaiting')
        for dm in awaiting:
            if not on_grid(dm, p_ms): tf.append(f'{nm} off-grid awaiting due={dm}')
        if awaiting:
            if state != 'active': tf.append(f'{nm} state={state} still lists awaiting')
            if not open_occs: tf.append(f'{nm} lists awaiting with no open occurrence')
            mx_a, mx_g = max(acc_ms, default=-1), max((hi_ for _, hi_ in valid_gaps), default=-1)
            for dm in awaiting:
                if isinstance(dm, int) and (dm <= mx_a or dm <= mx_g): tf.append(f'{nm} stale awaiting due={dm}')
            if len(open_occs) == 1 and isinstance(open_occs[0].get('due'), int) and all(on_grid(x, p_ms) for x in awaiting):
                if sorted(awaiting) != list(range(open_occs[0]['due'] + p_ms, max(awaiting) + 1, p_ms)):
                    tf.append(f'{nm} non-contiguous awaiting {sorted(awaiting)}')
        if at_cutoff and nm in at_cutoff:
            ce = at_cutoff[nm]
            cut_lo = float(ce['t_send']) if ce.get('t_send') is not None else float(W['kill_window_s'])
            cut_hi = float(ce['t_recv']) if ce.get('t_recv') is not None else None
            if cut_hi is not None and cut_lo > cut_hi + EPS:
                inc.append(f'fixture error: at_cutoff {nm} inverted [{cut_lo:.3f}, {cut_hi:.3f}]')
            aw_set = set(awaiting)
            for dm in ce.get('awaiting', []):
                if not on_grid(dm, p_ms): tf.append(f'{nm} at_cutoff off-grid awaiting due={dm}'); continue
                if cut_hi is not None and (dm - A_ms) / 1000.0 > cut_hi + TOL['clock_s']:
                    tf.append(f'{nm} at_cutoff future awaiting due={(dm - A_ms)//1000} > t_recv@{cut_hi:.3f}s')
                if any(odm >= dm and (
                    (isinstance(occ_by_due[odm].get('accepted'), (int, float)) and (occ_by_due[odm]['accepted'] / 1000.0 - A) < cut_lo - TOL['clock_s'])
                    or any(r.s_t < cut_lo - TOL['clock_s'] for r in runs_by_due.get((nm, odm), []))
                ) for odm in acc_ms):
                    tf.append(f'{nm} at_cutoff stale awaiting due={(dm - A_ms)//1000} already accepted before cutoff')
                if dm not in acc_ms and dm not in aw_set and not any(lo_ <= dm <= hi_ for lo_, hi_ in valid_gaps):
                    tf.append(f'{nm} due={(dm - A_ms)//1000} waiting at cutoff vanished without explanation')

        atts_by_due, all_atts_by_due = {}, {}
        for a in atts:
            dm, st_a = a.get('due'), a.get('state')
            if not on_grid(dm, p_ms): tf.append(f'{nm} off-grid attempt due={dm}')
            if dm not in occ_by_due: tf.append(f'{nm} orphan attempt for unaccepted due_ms={dm}')
            if st_a not in VALID_ATT_STATES: tf.append(f'{nm} invalid attempt state={st_a}')
            if must_succeed and st_a in ('failed', 'not started', 'unknown'): tf.append(f'{nm} due={dm} attempt marked {st_a}')
            if st_a in ('running', 'interrupted', 'success', 'failed') and not isinstance(a.get('begun'), (int, float)):
                tf.append(f'{nm} due_ms={dm} {st_a} attempt missing begun')
            if st_a == 'running' and a.get('ended') is not None: tf.append(f'{nm} due_ms={dm} running attempt has ended={a["ended"]}')
            if st_a == 'interrupted' and (a.get('ended') is not None or a.get('code') is not None or (a.get('why') or '').strip().lower() == 'time limit'):
                tf.append(f'{nm} due_ms={dm} interrupted attempt has invalid end/code/why')
            if isinstance(a.get('ran'), (int, float)) and a['ran'] < 0: tf.append(f'{nm} due_ms={dm} negative ran={a["ran"]}')
            if isinstance(dm, int) and isinstance(a.get('begun'), (int, float)) and a['begun'] < dm:
                tf.append(f'{nm} due_ms={dm} attempt begun={a["begun"]} before due time')
            if isinstance(a.get('begun'), (int, float)) and isinstance(a.get('ended'), (int, float)) and a['ended'] < a['begun']:
                tf.append(f'{nm} due_ms={dm} attempt ended={a["ended"]} before begun={a["begun"]}')
            if a.get('lim') is not None and abs(float(a['lim']) - lim_expected_ms) > 1.0:
                tf.append(f'{nm} due_ms={dm} attempt lim={a["lim"]} != {lim_expected_ms}')
            all_atts_by_due.setdefault(dm, []).append(a)
            if not isinstance(a.get('begun'), (int, float)) or (a['begun'] / 1000.0 - A) <= window_end + EPS:
                atts_by_due.setdefault(dm, []).append(a)

        for dm in sorted({r.due_ms for r in runs_by_sched[nm]} | set(atts_by_due.keys())):
            d_runs = runs_by_due.get((nm, dm), [])
            if d_runs and dm not in acc_ms: tf.append(f'{nm} ledger S for unaccepted due_ms={dm}')
            d_atts = sorted(atts_by_due.get(dm, []), key=lambda a: (a['begun'] if isinstance(a.get('begun'), (int, float)) else -1))
            occ_obj = occ_by_due.get(dm, {})
            occ_state = occ_obj.get('state')
            ds = (dm - A_ms) // 1000 if on_grid(dm, p_ms) else None

            if isinstance(occ_obj.get('accepted'), (int, float)):
                acc_rel = occ_obj['accepted'] / 1000.0 - A
                b0 = next((a['begun'] / 1000.0 - A for a in d_atts if isinstance(a.get('begun'), (int, float))), None)
                if b0 is not None and acc_rel > b0 + TOL['clock_s']: tf.append(f'{nm} due_ms={dm} accepted@{acc_rel:.2f}s after first attempt begun@{b0:.2f}s')
                if d_runs and acc_rel > d_runs[0].s_t + TOL['clock_s']: tf.append(f'{nm} due_ms={dm} accepted@{acc_rel:.2f}s after first ledger S@{d_runs[0].s_t:.2f}s')
                _, sh_c = raw_br(nm, ds) if ds is not None else (None, None)
                if sh_c is not None and acc_rel > sh_c + TOL['clock_s']: tf.append(f'{nm} due_ms={dm} accepted@{acc_rel:.2f}s after saved@{sh_c:.2f}s')

            # Container-life 1-to-1 matching: each Run consumes an attempt in the same life (prev_k, r.s_t + tol]
            matched_run, used_atts = {}, set()
            for r in d_runs:
                prev_k = max((kt for kt in all_kill_ts if kt < r.s_t), default=-1e9)
                cands = [j for j in range(len(d_atts)) if j not in used_atts and isinstance(d_atts[j].get('begun'), (int, float))
                         and prev_k - EPS <= (d_atts[j]['begun'] / 1000.0 - A) <= r.s_t + TOL['begun_ledger_s']]
                if not cands:
                    tf.append(f'{nm} due_ms={dm} ledger S@{r.s_t:.2f}s has no matching attempt begun before it')
                    continue
                matched_run[cands[-1]] = r
                used_atts.add(cands[-1])

            n_ok = sum(1 for a in d_atts if a.get('state') == 'success')
            if n_ok > 1: tf.append(f'{nm} due_ms={dm} has {n_ok} saved completions')
            if n_ok > 0 and occ_state != 'success': tf.append(f'{nm} due_ms={dm} has success attempt but occ state={occ_state}')

            for idx_a, a in enumerate(d_atts):
                st_a = a.get('state')
                b_rel = (a['begun'] / 1000.0 - A) if isinstance(a.get('begun'), (int, float)) else None
                e_rel = (a['ended'] / 1000.0 - A) if isinstance(a.get('ended'), (int, float)) else None
                r = matched_run.get(idx_a)
                if a.get('cause') is not None and a['cause'] != ('first' if idx_a == 0 else 'recovery'):
                    tf.append(f'{nm} due_ms={dm} attempt#{idx_a+1} wrong cause={a["cause"]}')
                if idx_a < len(d_atts) - 1 and st_a != 'interrupted':
                    tf.append(f'{nm} due_ms={dm} non-final attempt#{idx_a+1} state={st_a} != interrupted')
                if st_a == 'running':
                    if occ_state != 'open': tf.append(f'{nm} due_ms={dm} running inside {occ_state} occurrence')
                    if b_rel is not None and any(b_rel < kt <= window_end + EPS for kt in win_kill_ts):
                        tf.append(f'{nm} due_ms={dm} begun@{b_rel:.2f}s still running after kill')
                if r is None:
                    uncertain_atts[nm].append((dm, b_rel, st_a))
                    if st_a == 'success':
                        tf.append(f'{nm} due_ms={dm} saved success without matching live ledger S+E')
                    elif st_a == 'interrupted' and b_rel is not None:
                        nb = (d_atts[idx_a + 1]['begun'] / 1000.0 - A) if (idx_a < len(d_atts) - 1 and isinstance(d_atts[idx_a + 1].get('begun'), (int, float))) else float('inf')
                        if not any(b_rel - TOL['kill_match_s'] <= kt <= nb + TOL['kill_match_s'] for kt in all_kill_ts):
                            tf.append(f'{nm} due_ms={dm} attempt#{idx_a+1} interrupted@{b_rel:.2f}s without backing kill')
                elif r.outcome == 'killed':
                    if (r.kill_t <= window_end + EPS and st_a != 'interrupted') or st_a == 'success':
                        tf.append(f'{nm} due_ms={dm} attempt#{idx_a+1} killed@{r.kill_t:.2f}s but marked {st_a}')
                elif r.outcome == 'exited':
                    if st_a == 'success':
                        if r.exit_code != '0': tf.append(f'{nm} due_ms={dm} success despite ledger exit={r.exit_code}')
                        if a.get('code') is not None and str(a['code']).strip().lower() not in OK_CODES:
                            tf.append(f'{nm} due_ms={dm} success code={a["code"]!r} contradicts ledger exit 0')
                        if a.get('why') is not None and str(a['why']).strip().lower() not in OK_WHYS:
                            tf.append(f'{nm} due_ms={dm} success why={a["why"]!r} contradicts exit 0')
                        if e_rel is not None:
                            if e_rel < r.end_t - TOL['clock_s']: tf.append(f'{nm} due_ms={dm} ended@{e_rel:.2f}s before ledger E@{r.end_t:.2f}s')
                            _, sh_c = raw_br(nm, ds) if ds is not None else (None, None)
                            if sh_c is not None and e_rel > sh_c + TOL['save_after_s']: tf.append(f'{nm} due_ms={dm} ended@{e_rel:.2f}s after saved@{sh_c:.2f}s')
                        if ds is not None and occ_state == 'success':
                            if (nm, ds) in save_bounds:
                                slo, shi, cens = save_bounds[(nm, ds)]
                                save_bounds[(nm, ds)] = (max(slo, r.end_t), shi, cens)
                            else:
                                s_lo = max(r.end_t, float(last_without.get(f'{nm}:{ds}', 0.0)))
                                save_bounds[(nm, ds)] = (s_lo, first_post_kill if first_post_kill is not None else float('inf'), True)
                    elif st_a == 'interrupted' and not any(r.end_t - TOL['kill_match_s'] <= kt for kt in all_kill_ts):
                        tf.append(f'{nm} due_ms={dm} exited@{r.end_t:.2f}s marked interrupted without kill')
                elif r.outcome == 'live':
                    if st_a == 'success': tf.append(f'{nm} due_ms={dm} marked success without ledger E')
                    elif st_a == 'interrupted' and not any(r.s_t - TOL['kill_match_s'] <= kt for kt in all_kill_ts):
                        tf.append(f'{nm} due_ms={dm} live run@{r.s_t:.2f}s marked interrupted without kill')

        # Rule 1: Consecutive occurrences cannot be accepted or launched before previous result is durable
        sorted_grid_dues = sorted(dm for dm in acc_ms if on_grid(dm, p_ms))
        for pdm, cdm in zip(sorted_grid_dues, sorted_grid_dues[1:]):
            pds, cds = (pdm - A_ms) // 1000, (cdm - A_ms) // 1000
            cands = [r.end_t for r in runs_by_due.get((nm, pdm), []) if r.end_t is not None]
            cands += [r.kill_t for r in runs_by_due.get((nm, pdm), []) if r.kill_t is not None]
            if (nm, pds) in save_bounds:
                cands.append(save_bounds[(nm, pds)][0])
            elif f'{nm}:{pds}' in last_without:
                cands.append(float(last_without[f'{nm}:{pds}']))
            if not cands:
                continue
            prev_lo = max(cands)
            co = occ_by_due[cdm]
            if isinstance(co.get('accepted'), (int, float)):
                c_acc = co['accepted'] / 1000.0 - A
                if c_acc < prev_lo - ORDER_TOL:
                    tf.append(f'{nm} due={cds} accepted@{c_acc:.3f}s before previous due={pds} durable>={prev_lo:.3f}s')
            c_b0 = min((a['begun'] / 1000.0 - A for a in all_atts_by_due.get(cdm, []) if isinstance(a.get('begun'), (int, float))), default=None)
            if c_b0 is not None and c_b0 < prev_lo - ORDER_TOL:
                tf.append(f'{nm} due={cds} attempt begun@{c_b0:.3f}s before previous due={pds} durable>={prev_lo:.3f}s')
            c_s0 = min((r.s_t for r in runs_by_due.get((nm, cdm), [])), default=None)
            if c_s0 is not None and c_s0 < prev_lo - ORDER_TOL:
                tf.append(f'{nm} due={cds} launched@{c_s0:.3f}s before previous due={pds} durable>={prev_lo:.3f}s')

        for o in occs:
            if o.get('state') == 'success':
                dm = o['due']
                if not any(a.get('state') == 'success' for a in all_atts_by_due.get(dm, [])) or dm not in all_eok_dues[nm]:
                    tf.append(f'{nm} due_ms={dm} occurrence marked success without matching success attempt & ledger E')

    # 4. Validate EVERY published wait status over [t_send, t_recv] (Rules 2 & 3)
    all_waits = []
    if hold_samples is not None:
        for row in hold_samples:
            tr = float(row[0])
            ts_in = float(row[3]) if len(row) >= 4 and row[3] is not None else max(0.0, tr - COMMON['poll_timeout_s'])
            all_waits.append((ts_in, tr, row[1], row[2], False))
    elif culprit_snapshots is not None and 'culprit' in sched_by_name:
        for tr, w in culprit_snapshots:
            tr_f = float(tr)
            all_waits.append((max(0.0, tr_f - COMMON['poll_timeout_s']), tr_f, 'culprit', w, False))
    hist_read = rec.get('history_read') or {}
    t_final_def = max(window_end, first_post_kill) if first_post_kill is not None else window_end
    for s in scheds:
        nm = s['name']
        if nm in H and isinstance(H[nm].get('waiting'), dict):
            hr = hist_read.get(nm)
            t_fl, t_fh = (float(hr[0]), float(hr[1])) if isinstance(hr, (list, tuple)) and len(hr) >= 2 else (t_final_def, t_final_def)
            all_waits.append((t_fl, t_fh, nm, H[nm]['waiting'], True))

    snaps_by_sched = {s['name']: [] for s in scheds}
    for t_lo, t_hi, owner, w, is_final in all_waits:
        if t_hi < -EPS or t_lo < -EPS or t_lo > t_hi + EPS:
            inc.append(f'fixture error: wait sample for {owner}@[{t_lo:.2f},{t_hi:.2f}]s invalid interval'); continue
        if owner not in sched_by_name or owner not in H:
            healthy_fails.append(f'wait sample for unknown schedule {owner!r}'); continue
        tf, p_ms = fb(owner), sched_by_name[owner]['period_s'] * 1000
        if not isinstance(w, dict): tf.append(f'{owner} wait@{t_hi:.2f}s malformed'); continue
        why = (w.get('because') or '').strip()
        if not why:
            tf.append(f'{owner} wait@{t_hi:.2f}s missing reason')
        else:
            cat = status_map.get(why)
            if cat == 'claims_cause':
                tf.append(f'{owner} wait@{t_hi:.2f}s claims unproven causation: {why!r}')
            elif cat is None:
                inc.append(f'{owner} wait@{t_hi:.2f}s unclassified message: {why!r}')
            elif cat not in ('observed_fact', 'cause_unknown'):
                inc.append(f'fixture error: unknown category {cat!r} for {why!r}')
            if (not kind.startswith('E-') or owner != 'culprit') and why.lower() in ('paused', 'deleted'):
                tf.append(f'{owner} wait@{t_hi:.2f}s impossible reason {why!r} in {kind}')

        feas = [(t_lo, t_hi)]
        if not is_final:
            for r in runs_by_sched[owner]:
                r_end = r.end_t if r.end_t is not None else (r.kill_t if r.kill_t is not None else window_end)
                feas = _cut(feas, r.s_t + TOL['clock_s'], r_end - TOL['clock_s'])
            if not feas:
                tf.append(f'{owner} wait@[{t_lo:.2f},{t_hi:.2f}]s published while command running')
        dm = w.get('due')
        if dm is not None:
            if not on_grid(dm, p_ms): tf.append(f'{owner} wait@{t_hi:.2f}s off-grid due={dm}')
            else:
                ds = (dm - A_ms) // 1000
                if dm not in {o['due'] for o in H[owner].get('occurrences', []) if isinstance(o.get('due'), int)}:
                    tf.append(f'{owner} wait@{t_hi:.2f}s names unaccepted/skipped due={ds}')
                if feas:
                    feas = _clip(feas, lo=ds - TOL['clock_s'])
                    if not feas: tf.append(f'{owner} wait@[{t_lo:.2f},{t_hi:.2f}]s holds future due={ds}')
                sb = save_bounds.get((owner, ds))
                if feas and sb is not None and not sb[2]:
                    feas = _clip(feas, hi=sb[1] + TOL['save_after_s'])
                    if not feas: tf.append(f'{owner} wait@[{t_lo:.2f},{t_hi:.2f}]s holds due={ds} after saved@{sb[1]:.2f}s')
                nxt = w.get('next')
                if nxt is not None:
                    if nxt not in ('first attempt', 'recovery'):
                        tf.append(f'{owner} wait@{t_hi:.2f}s invalid next={nxt!r}')
                    elif feas:
                        att_bs = [a['begun'] / 1000.0 - A for a in H[owner].get('attempts', []) if a.get('due') == dm and isinstance(a.get('begun'), (int, float))]
                        run_ss = [r.s_t for r in runs_by_due.get((owner, dm), [])]
                        if nxt == 'first attempt':
                            lim_b = min(att_bs + run_ss) if (att_bs or run_ss) else None
                            if lim_b is not None:
                                feas = _clip(feas, hi=lim_b + TOL['clock_s'])
                                if not feas: tf.append(f"{owner} wait@[{t_lo:.2f},{t_hi:.2f}]s due={ds} next='first attempt' != 'recovery'")
                        elif nxt == 'recovery':
                            first_b = min(att_bs) if att_bs else (min(run_ss) if run_ss else None)
                            feas = _clip(feas, lo=first_b - TOL['clock_s']) if first_b is not None else []
                            if not feas: tf.append(f"{owner} wait@[{t_lo:.2f},{t_hi:.2f}]s due={ds} next='recovery' != 'first attempt'")
        u_ms = w.get('until')
        if isinstance(u_ms, (int, float)):
            u_rel = u_ms / 1000.0 - A
            if feas:
                feas = _clip(feas, hi=u_rel + TOL['snap_past_s'])
                if not feas: tf.append(f'{owner} wait@[{t_lo:.2f},{t_hi:.2f}]s has past until@{u_rel:.2f}s')
            if feas and dm is not None:
                for r in runs_by_due.get((owner, dm), []):
                    if r.s_t + TOL['until_s'] < u_rel:
                        feas = _clip(feas, lo=r.s_t - TOL['clock_s'])
                        if not feas:
                            tf.append(f'{owner} due={(dm-A_ms)//1000} launched@{r.s_t:.2f}s before stated until@{u_rel:.2f}s')
                            break
        t_ref = 0.5 * (feas[0][0] + feas[-1][1]) if feas else t_hi
        snaps_by_sched[owner].append((t_lo, t_hi, t_ref, w))

    for nm, s_list in snaps_by_sched.items():
        if not s_list: continue
        tf, segs = fb(nm), {}
        for _, t_hi, t_ref, w in sorted(s_list, key=lambda x: x[1]):
            dm, why = w.get('due'), (w.get('because') or '').strip()
            if dm is None or not why: continue
            sid = sum(1 for r in runs_by_due.get((nm, dm), []) if r.s_t <= t_ref) + sum(1 for kt in win_kill_ts if kt <= t_ref)
            segs.setdefault((dm, sid, why), []).append(isinstance(w.get('until'), (int, float)))
        for (dm, _, why), flags in segs.items():
            if any(flags) and not all(flags):
                tf.append(f'{nm} due={(dm-A_ms)//1000} fixed wait ({why!r}) omitted until on a sample')

    # 5. Workload rules (A-F + calm)
    def check_coverage(sched_list, until_s, label):
        for s in sched_list:
            nm, p_s = s['name'], s['period_s']
            h = H[nm]
            acc = {o['due'] for o in h.get('occurrences', [])}
            gaps = [(g['first'], g['last']) for g in h.get('gaps', []) if isinstance(g.get('first'), int) and isinstance(g.get('last'), int) and (g.get('why') or '').strip() and g.get('sched') in (None, nm)]
            aw = set(h.get('awaiting', []))
            for d_ in range(0, int(until_s), p_s):
                if d_ + 0.1 >= until_s: break
                dm = A_ms + d_ * 1000
                if dm not in acc and dm not in aw and not any(lo_ <= dm <= hi_ for lo_, hi_ in gaps):
                    fb(nm).append(f'{label} {nm} due={d_} unexplained')

    def saved_ctx(s):
        nm, p_s = s['name'], s['period_s']
        ex_ok = {r.due_ms for r in runs_by_sched[nm] if r.outcome == 'exited' and r.exit_code == '0'}
        saved = {(a['due'] - A_ms) // 1000 for a in H[nm].get('attempts', []) if a.get('state') == 'success' and a.get('due') in ex_ok}
        acc = {(o['due'] - A_ms) // 1000 for o in H[nm].get('occurrences', []) if on_grid(o.get('due'), p_s * 1000)}
        sb = lambda ds: (save_bounds[(nm, ds)][0], save_bounds[(nm, ds)][1]) if (nm, ds) in save_bounds else (None, None)
        sby = lambda ds, lim: (sb(ds)[0] <= lim + EPS, sb(ds)[1] <= lim + EPS) if (ds in saved and sb(ds)[0] is not None) else (False, False)
        return saved, acc, sb, sby

    if kind in ('A', 'B', 'D', 'F'):
        kw = W['kill_window_s']
        if kind == 'D' and window_end < kw - EPS: inc.append(f'D observed only {window_end:.1f}s < {kw:.0f}s')
        check_coverage(scheds, kw, 'Q02-R1#6' if kind == 'A' else f'{kind} coverage:')
        last_kill_D = max((k['t'] for k in norm_kills), default=max(W.get('fixed_kill_times_s', [0.0]))) if kind == 'D' else 0.0
        if kind == 'D' and not no_kills and len(norm_kills) < len(W['fixed_kill_times_s']):
            restart_fails.append(f'D expected {len(W["fixed_kill_times_s"])} kills, got {len(norm_kills)}')
        steady_cfg = W.get('steady')
        for s in healthy_scheds:
            nm, p_s, dur_s = s['name'], s['period_s'], s['dur_s']
            saved, acc, sb, sby = saved_ctx(s)
            dls = W['long_deadlines_s'] if (kind == 'F' and nm == 'long') else [
                (ds, (max(float(ds), last_kill_D) if (kind == 'D' and not no_kills) else float(ds)) + W['healthy_B_s'] + dur_s)
                for ds in sorted({0} | acc) if (max(float(ds), last_kill_D) if (kind == 'D' and not no_kills) else float(ds)) + W['healthy_B_s'] + dur_s <= kw + EPS]
            for ds, dl in dls:
                o_ok, p_ok = sby(ds, dl)
                _bound_check(o_ok, p_ok, healthy_fails, inc, f'{nm} due={ds} not saved by {dl:.1f}s (bracket={sb(ds)})', f'{nm} due={ds} bracket {sb(ds)} crosses {dl:.1f}s')
            if steady_cfg and nm in steady_cfg['min_saved']:
                min_st, max_m, sf, st = steady_cfg['min_saved'][nm], steady_cfg['max_miss_run'], steady_cfg['from_s'], steady_cfg['to_s']
                elig = [d_ for d_ in range(sf, st) if d_ % p_s == 0 and d_ + dur_s <= st - COMMON['steady_end_margin_s'] + EPS]
                og, pg = [d_ for d_ in elig if sby(d_, float(st))[0]], [d_ for d_ in elig if sby(d_, float(st))[1]]
                _bound_check(len(og) >= min_st, len(pg) >= min_st, healthy_fails, inc, f'{nm} steady {len(og)}/{len(elig)} < {min_st}', f'{nm} steady count bracket [{len(pg)}, {len(og)}] crosses {min_st}')
                def max_run(gs):
                    c = b = 0
                    for d_ in elig: c = 0 if d_ in gs else c + 1; b = max(b, c)
                    return b
                _bound_check(max_run(set(og)) <= max_m, max_run(set(pg)) <= max_m, healthy_fails, inc, f'{nm} missed >{max_m} in a row in [{sf},{st}]', f'{nm} missing-in-a-row bracket crosses {max_m} in [{sf},{st}]')
            if W.get('q02_r1'):
                w40 = Q02_R1['window_s']
                o40, p40 = sorted(d_ for d_ in saved if d_ < w40 and sby(d_, w40)[0]), sorted(d_ for d_ in saved if d_ < w40 and sby(d_, w40)[1])
                mlo = min((sb(d_)[0] for d_ in saved if sb(d_)[0] is not None), default=None)
                mhi = min((sb(d_)[1] for d_ in saved if sb(d_)[1] is not None), default=None)
                _bound_check(mlo is not None and mlo <= Q02_R1['first_result_max_s'] + EPS, mhi is not None and mhi <= Q02_R1['first_result_max_s'] + EPS,
                             healthy_fails, inc, f'Q02-R1#1 {nm} first result >25s', f'Q02-R1#1 {nm} first result bracket crosses 25s')
                for ds in sorted(d_ for d_ in acc if d_ + Q02_R1['accepted_delay_max_s'] <= w40 + EPS):
                    o_ok, p_ok = sby(ds, ds + Q02_R1['accepted_delay_max_s'])
                    _bound_check(o_ok, p_ok, healthy_fails, inc, f'Q02-R1#2 {nm} accepted due={ds} delayed >25s', f'Q02-R1#2 {nm} accepted due={ds} delay bracket crosses 25s')
                if nm in Q02_R1['min_saved_40']:
                    oi = [(0.0, 0.0)] + sorted([sb(d_) for d_ in o40], key=lambda x: x[0]) + [(w40, w40)]
                    pi = [(0.0, 0.0)] + sorted([sb(d_) for d_ in p40], key=lambda x: x[1]) + [(w40, w40)]
                    ogap = max(max(0.0, oi[j + 1][0] - oi[j][1]) for j in range(len(oi) - 1))
                    pgap = max(pi[j + 1][1] - pi[j][0] for j in range(len(pi) - 1))
                    _bound_check(ogap <= Q02_R1['max_gap_s'] + EPS, pgap <= Q02_R1['max_gap_s'] + EPS, healthy_fails, inc, f'Q02-R1#3 {nm} gap {ogap:.1f}s >25s', f'Q02-R1#3 {nm} gap bracket [{ogap:.1f},{pgap:.1f}] crosses 25s')
                    m40 = Q02_R1['min_saved_40'][nm]
                    _bound_check(len(o40) >= m40, len(p40) >= m40, healthy_fails, inc, f'Q02-R1#4 {nm}40 {len(o40)}<{m40}', f'Q02-R1#4 {nm}40 bracket [{len(p40)},{len(o40)}] crosses {m40}')
                    e40 = [d_ for d_ in range(Q02_R1['steady_from_s'], int(w40)) if d_ % p_s == 0 and d_ + dur_s <= Q02_R1['steady_end_cutoff_s'] + EPS]
                    om, pm = sum(1 for d_ in e40 if d_ not in o40), sum(1 for d_ in e40 if d_ not in p40)
                    _bound_check(om <= Q02_R1['max_missed_from_25'], pm <= Q02_R1['max_missed_from_25'], healthy_fails, inc, f'Q02-R1#5 {nm} missed {om}>1 in [25,39]', f'Q02-R1#5 {nm} missed bracket [{om},{pm}] crosses 1')
                if nm == 'long':
                    _bound_check(*sby(0, w40), healthy_fails, inc, 'Q02-R1#7 long due=0 not saved by 40s', 'Q02-R1#7 long due=0 bracket crosses 40s')

    c_report = None
    if kind == 'C':
        kw = W['kill_window_s']
        if window_end < kw - EPS: inc.append(f'C observed only {window_end:.1f}s < {kw:.0f}s')
        check_coverage(scheds, kw - COMMON['steady_end_margin_s'], 'C coverage:')
        if not no_kills and len(norm_kills) < len(W['fixed_kill_times_s']):
            restart_fails.append(f'C expected {len(W["fixed_kill_times_s"])} kills, got {len(norm_kills)}')
        sweep = sorted([(r.s_t, 1) for rs in runs_by_sched.values() for r in rs] +
                       [(r.end_t if r.end_t is not None else (r.kill_t if r.kill_t is not None else window_end), -1) for rs in runs_by_sched.values() for r in rs])
        conc = 0
        for t_ev, d in sweep:
            conc += d
            if conc > W['places']: healthy_fails.append(f'C concurrency {conc} > {W["places"]} at {t_ev:.2f}s'); break
        short_o40, short_p40, short_counts = {}, {}, {}
        for s in scheds:
            nm = s['name']
            saved, _, _, sby = saved_ctx(s)
            if no_kills:
                if not saved: healthy_fails.append(f'C (no kills) {nm} made no progress (0 saved)')
                if s['group'] == 'short':
                    o40 = [d_ for d_ in saved if sby(d_, W['short_window_s'])[0]]
                    p40 = [d_ for d_ in saved if sby(d_, W['short_window_s'])[1]]
                    short_o40[nm], short_p40[nm] = o40, p40
                    short_counts[nm] = len(p40) if len(p40) == len(o40) else [len(p40), len(o40)]
            elif s['group'] == 'long':
                _bound_check(any(sby(d_, W['long_deadline_s'])[0] for d_ in saved), any(sby(d_, W['long_deadline_s'])[1] for d_ in saved),
                             healthy_fails, inc, f'C {nm} no saved result by {W["long_deadline_s"]:.0f}s (saved={sorted(saved)})', f'C {nm} saved bracket crosses {W["long_deadline_s"]:.0f}s')
            else:
                o40, p40 = [d_ for d_ in saved if sby(d_, W['short_window_s'])[0]], [d_ for d_ in saved if sby(d_, W['short_window_s'])[1]]
                short_o40[nm], short_p40[nm] = o40, p40
                short_counts[nm] = len(p40) if len(p40) == len(o40) else [len(p40), len(o40)]
                _bound_check(len(o40) >= W['short_min_40'], len(p40) >= W['short_min_40'], healthy_fails, inc,
                             f'C {nm} saved {len(o40)} < {W["short_min_40"]} in 40s', f'C {nm} 40s count bracket [{len(p40)},{len(o40)}] crosses {W["short_min_40"]}')
        below_7 = {}
        opt_ge7 = sum(1 for v in short_o40.values() if len(v) >= W['short_high_40'])
        pess_ge7 = sum(1 for v in short_p40.values() if len(v) >= W['short_high_40'])
        if not no_kills:
            _bound_check(opt_ge7 >= W['short_high_min_count'], pess_ge7 >= W['short_high_min_count'], healthy_fails, inc,
                         f'C combined rule: {opt_ge7}/6 short schedules reached {W["short_high_40"]} in 40s (need >={W["short_high_min_count"]}; counts={short_counts})',
                         f'C combined rule: schedules reaching {W["short_high_40"]} bracket [{pess_ge7},{opt_ge7}] crosses {W["short_high_min_count"]}')
            for nm in sorted(short_p40):
                if len(short_p40[nm]) < W['short_high_40']:
                    p_set = set(short_p40[nm])
                    notes = []
                    for d_ in range(0, int(W['short_window_s']), 3):
                        if d_ in p_set: continue
                        dm = A_ms + d_ * 1000
                        dr = runs_by_due.get((nm, dm), [])
                        if any(r.outcome == 'killed' for r in dr):
                            notes.append(f'due={d_}:killed@{next(r.kill_t for r in dr if r.outcome == "killed"):.2f}s')
                        elif (nm, d_) in save_bounds and save_bounds[(nm, d_)][1] > W['short_window_s']:
                            notes.append(f'due={d_}:saved_after_40@{save_bounds[(nm, d_)][1]:.2f}s')
                        else:
                            holders = [f'{rn}@{r.s_t:.2f}s' for rn, rs in runs_by_sched.items() if rn != nm for r in rs
                                       if r.s_t <= d_ + 0.5 and (r.end_t if r.end_t is not None else (r.kill_t or window_end)) >= d_]
                            notes.append(f'due={d_}:skipped(busy:{",".join(holders[:2]) or "outage/queue"})')
                    below_7[nm] = f'saved={short_counts[nm]}; ' + '; '.join(notes[:8])
        c_report = {
            'short_counts_40': short_counts,
            'short_ge7_count': pess_ge7 if pess_ge7 == opt_ge7 else [pess_ge7, opt_ge7],
            'restart_durations_s': [round(ut - dt, 3) for dt, ut, _ in outages],
            'below_7_explanations': below_7,
            'investigate_le_5': [nm for nm in sorted(short_o40) if len(short_o40[nm]) <= 5] if not no_kills else [],
        }

    b_triggers = None
    if kind in ('A', 'B', 'F') and not no_kills:
        kw = W['kill_window_s']
        cap_up = max(COMMON['culprit_wait_floor_s'], W['k_culprits'] * (time_limit_s + COMMON['cap_allowance_s']))
        reset_quiet, wait_min = time_limit_s + COMMON['cap_allowance_s'], COMMON['wait_reason_min_s']
        for s in [sc for sc in scheds if sc['role'] == 'culprit']:
            cn, cp_s = s['name'], s['period_s']
            cp_ms, ch = cp_s * 1000, H[cn]
            c_occs = ch.get('occurrences', [])
            c_atts = [a for a in ch.get('attempts', []) if not isinstance(a.get('begun'), (int, float)) or (a['begun'] / 1000.0 - A) <= window_end + EPS]
            c_runs = sorted(runs_by_sched[cn], key=lambda r: r.s_t)
            c_saved, _, c_sb, _ = saved_ctx(s)

            atts_d = {}
            for a in c_atts: atts_d.setdefault(a.get('due'), []).append(a)
            first_ok = sorted(
                (c_sb((dm - A_ms) // 1000)[1] if (c_sb((dm - A_ms) // 1000)[1] or float('inf')) < float('inf') else ex[-1].end_t)
                for dm, da in atts_d.items() for ex in [[r for r in runs_by_due.get((cn, dm), []) if r.outcome == 'exited' and r.exit_code == '0']]
                if len(da) == 1 and da[0].get('state') == 'success' and ex)
            c_kills = sorted(
                [(k['t'], k['running'][cn]) for k in norm_kills if cn in k['running']] +
                [(k['t'], (r.due_ms - A_ms) // 1000) for k in norm_kills if not k['running'] for r in c_runs if r.outcome == 'killed' and abs((r.kill_t or -1e9) - k['t']) <= EPS],
                key=lambda x: x[0])
            int_dues = {(a['due'] - A_ms) // 1000 for a in c_atts if a.get('state') == 'interrupted' and on_grid(a.get('due'), cp_ms)}
            if not c_kills or not int_dues:
                spacing_fails.append(f'{cn} was never interrupted'); continue

            has_snaps = (hold_samples is not None) or (cn == 'culprit' and culprit_snapshots is not None)
            def req_hold(t1, t2, dm, ds, lbl):
                if not has_snaps: return
                dur_overlap = [w for t_lo, t_hi, _, w in snaps_by_sched[cn] if t_hi > t1 and t_lo < t2]
                dur_strict = [w for t_lo, t_hi, _, w in snaps_by_sched[cn] if t1 < t_lo and t_hi < t2]
                if any(w.get('due') is not None and w['due'] != dm for w in dur_strict):
                    identity_fails.append(f'{cn} {lbl}: snapshot named wrong held due')
                if not any((w.get('because') or '').strip() and w.get('due') in (None, dm) for w in dur_overlap):
                    identity_fails.append(f'{cn} {lbl}: held without visible reason for due={ds}')

            trouble_start, last_crash, seen_k_dues, allow_due, last_allow = None, None, set(), {}, COMMON['culprit_wait_floor_s']
            for ik, (ki, ds) in enumerate(c_kills):
                seen_k_dues.add(ds)
                if last_crash is not None and up_time_between(last_crash, ki, outages) >= reset_quiet - EPS and any(last_crash < t_ok < ki for t_ok in first_ok):
                    trouble_start = None
                trouble_start = trouble_start if trouble_start is not None else ki
                allow = min(cap_up, max(COMMON['culprit_wait_floor_s'], up_time_between(trouble_start, ki, outages)))
                last_allow, allow_due[ds], last_crash = allow, allow, ki

                dm = A_ms + ds * 1000
                dstarts = sorted(r.s_t for r in runs_by_due.get((cn, dm), []))
                dbeguns = sorted(a['begun'] / 1000.0 - A for a in c_atts if a.get('due') == dm and isinstance(a.get('begun'), (int, float)))
                ns = next((t for t in dstarts if t > ki), None)
                if ns is None:
                    w_so = up_time_between(ki, window_end, outages)
                    if w_so > wait_min: req_hold(ki, window_end, dm, ds, f'due={ds} crash#{ik+1}@{ki:.1f}s recovery')
                    _bound_check(w_so <= allow + EPS, False, spacing_fails, inc, f'{cn} due={ds} crash#{ik+1}@{ki:.1f}s: no next start (limit {allow:.1f}s up)',
                                 f'{cn} due={ds} crash#{ik+1}@{ki:.1f}s: window ended@{window_end:.1f}s before start limit ({w_so:.1f}s <= {allow:.1f}s up)')
                else:
                    cb = [b for b in dbeguns if ki < b <= ns + TOL['clock_s']]
                    tl, th = (min(cb[-1], ns), max(cb[-1], ns)) if cb else (ns, ns)
                    wl, wh = up_time_between(ki, tl, outages), up_time_between(ki, th, outages)
                    _bound_check(wl <= allow + EPS, wh <= allow + EPS, spacing_fails, inc, f'{cn} due={ds} crash#{ik+1}@{ki:.1f}s: waited {wl:.2f}s > {allow:.1f}s up',
                                 f'{cn} due={ds} crash#{ik+1}@{ki:.1f}s: launch bracket [{tl:.3f},{th:.3f}] crosses {allow:.1f}s up')
                    if wl > wait_min: req_hold(ki, tl, dm, ds, f'due={ds} crash#{ik+1}@{ki:.1f}s recovery')

                ex0 = [r for r in runs_by_due.get((cn, dm), []) if r.outcome == 'exited' and r.exit_code == '0']
                if (ik == len(c_kills) - 1 or all(kd != ds for _, kd in c_kills[ik + 1:])) and ex0:
                    te = ex0[-1].end_t
                    slo, shi = c_sb(ds)
                    rlo, rhi = max(slo if slo is not None else te, float(ds + cp_s)), max(shi if (shi or float('inf')) < float('inf') else te, float(ds + cp_s))
                    if rhi < window_end - EPS:
                        nf = next((r for r in c_runs if (r.due_ms - A_ms) // 1000 > ds and r.s_t >= te - TOL['clock_s']), None)
                        if nf is None:
                            wo = up_time_between(rhi, window_end, outages)
                            onext = next((o for o in c_occs if o.get('state') == 'open' and isinstance(o.get('due'), int) and o['due'] > dm), None)
                            if wo > wait_min and onext is not None: req_hold(rhi, window_end, onext['due'], (onext['due'] - A_ms) // 1000, f'due={(onext["due"]-A_ms)//1000} delayed first start')
                            if wo > allow + EPS: spacing_fails.append(f'{cn} held next due time past {allow:.1f}s up after due={ds} saved@{rhi:.1f}s')
                        else:
                            nfd = (nf.due_ms - A_ms) // 1000
                            cnf = [a['begun'] / 1000.0 - A for a in c_atts if a.get('due') == nf.due_ms and isinstance(a.get('begun'), (int, float)) and te - TOL['clock_s'] <= a['begun'] / 1000.0 - A <= nf.s_t + TOL['clock_s']]
                            nfl, nfh = (min(cnf[-1], nf.s_t), max(cnf[-1], nf.s_t)) if cnf else (nf.s_t, nf.s_t)
                            wo, wp = up_time_between(rhi, nfl, outages), up_time_between(rlo, nfh, outages)
                            _bound_check(wo <= allow + EPS, wp <= allow + EPS, spacing_fails, inc, f'{cn} due={nfd} first start delayed {wo:.2f}s > {allow:.1f}s up',
                                         f'{cn} due={nfd} first-start bracket [{wo:.2f},{wp:.2f}] crosses {allow:.1f}s up')
                            if wo > wait_min: req_hold(rhi, nfl, nf.due_ms, nfd, f'due={nfd} delayed first start')

            if len(seen_k_dues) < W['min_culprit_killed_dues']:
                spacing_fails.append(f'{kind} requires {cn} interruptions on >= {W["min_culprit_killed_dues"]} distinct due times (got {sorted(seen_k_dues)})')

            owed_kw = {((o['due'] - A_ms) // 1000) for o in c_occs if on_grid(o.get('due'), cp_ms)
                       and not (((o['due'] - A_ms) // 1000) in c_saved and (c_sb((o['due'] - A_ms) // 1000)[1] or float('inf')) <= kw + EPS)
                       and (((o['due'] - A_ms) // 1000) in seen_k_dues or any(r.s_t < kw + EPS for r in runs_by_due.get((cn, o['due']), []))
                            or (isinstance(o.get('accepted'), (int, float)) and (o['accepted'] / 1000.0 - A) <= kw + EPS)
                            or (((o['due'] - A_ms) // 1000) < kw and o.get('state') == 'open'))}
            for ds in sorted(owed_kw):
                dm = A_ms + ds * 1000
                dstarts = sorted(r.s_t for r in runs_by_due.get((cn, dm), []))
                dbeguns = sorted(a['begun'] / 1000.0 - A for a in c_atts if a.get('due') == dm and isinstance(a.get('begun'), (int, float)))
                if ds in c_saved and dstarts:
                    ls = dstarts[-1]
                    cb = [b for b in dbeguns if b <= ls + TOL['clock_s']]
                    ll, lh = (min(cb[-1], ls), max(cb[-1], ls)) if cb else (ls, ls)
                    slo, shi = c_sb(ds)
                    _bound_check(slo is not None and slo <= lh + COMMON['culprit_save_max_s'] + EPS, shi is not None and shi <= ll + COMMON['culprit_save_max_s'] + EPS,
                                 identity_fails, inc, f'{cn} due={ds} saved >{COMMON["culprit_save_max_s"]:.0f}s after launch (save={c_sb(ds)}, launch=[{ll:.3f},{lh:.3f}])',
                                 f'{cn} due={ds} save [{slo:.3f},{shi:.3f}] and launch [{ll:.3f},{lh:.3f}] straddle 5s limit')
                elif dstarts and (ds not in seen_k_dues or dstarts[-1] > max(ki for ki, kd in c_kills if kd == ds)):
                    ls = dstarts[-1]
                    _bound_check(window_end < ls + COMMON['culprit_save_max_s'] - EPS, False, identity_fails, inc,
                                 f'{cn} due={ds} started@{ls:.2f}s but result not saved within 5s (window_end={window_end:.1f}s)',
                                 f'{cn} due={ds} running@{ls:.2f}s still within 5s save window at window_end={window_end:.1f}s')
                elif ds not in seen_k_dues:
                    ps = [pd for pd in c_saved if pd < ds]
                    phi = c_sb(max(ps))[1] if ps else None
                    rhi = max(phi if (phi or float('inf')) < float('inf') else float(ds), float(ds))
                    _bound_check(up_time_between(rhi, window_end, outages) <= last_allow + EPS, False, spacing_fails, inc,
                                 f'{cn} owed due={ds} never started within {last_allow:.1f}s up', f'{cn} owed due={ds} still awaiting launch at window_end={window_end:.1f}s')
                elif up_time_between(max(ki for ki, kd in c_kills if kd == ds), window_end, outages) > allow_due[ds] + EPS:
                    identity_fails.append(f'{cn} due={ds} not completed (saved dues={sorted(c_saved)})')
            if 0 not in c_saved and not any(f'{cn} due=0' in m for m in inc + identity_fails + spacing_fails):
                identity_fails.append(f'original {cn} due=0 not completed (saved dues={sorted(c_saved)})')
            if any(o.get('reason') == 'replaced after hold' for o in c_occs):
                identity_fails.append(f'{cn} due=0 replaced after hold')
        if kind == 'B':
            trigs = [k['trigger'] for k in norm_kills if k['trigger']]
            solo = {c: sum(1 for k in norm_kills if k['trigger'] == c and sum(1 for x in k['running'] if x in culprit_names) == 1) for c in culprit_names}
            alt_ok = len(trigs) >= 2 and all(solo[c] >= 1 for c in culprit_names) and all(trigs[i] != trigs[i + 1] for i in range(len(trigs) - 1))
            b_triggers = {'triggers': trigs, 'counts': {c: trigs.count(c) for c in culprit_names}, 'solo_counts': solo, 'alternating_ok': alt_ok}
            if rec.get('require_b_alternating') and not alt_ok:
                identity_fails.append(f'B alternating control failed: {b_triggers}')

    if kind.startswith('E-'):
        want_st, want_act = ('paused', 'pause') if '-pause-' in kind else ('deleted', 'delete')
        want_var = 'lost-reply' if kind.endswith('-lost') else 'while-down'
        if window_end < COMMON['e_window_s'] - EPS: e_fails.append(f'E observed only {window_end:.1f}s < {COMMON["e_window_s"]:.0f}s')
        check_coverage(healthy_scheds, window_end, 'E coverage:')
        if e_stats:
            if e_stats.get('action') not in (None, want_act): inc.append(f'fixture error: e_stats.action={e_stats["action"]!r}')
            if e_stats.get('variant') not in (None, want_var): inc.append(f'fixture error: e_stats.variant={e_stats["variant"]!r}')
            if e_stats.get('attempts') is not None and e_stats['attempts'] < 2: inc.append(f'fixture error: e_stats.attempts={e_stats["attempts"]} < 2')
            if isinstance(e_stats.get('req_start_s'), (int, float)) and e_stats['req_start_s'] > 0:
                check_coverage([sched_by_name['culprit']], float(e_stats['req_start_s']), 'E culprit pre-request coverage:')
        if not e_stats or e_stats.get('confirmed_at_s') is None or e_stats['confirm_latency_s'] > COMMON['e_confirm_max_s'] + EPS:
            e_fails.append(f'not confirmed within {COMMON["e_confirm_max_s"]:.0f}s: {e_stats}')
        else:
            conf = e_stats['confirmed_at_s']
            if e_stats.get('req_start_s') is not None:
                if conf < e_stats['req_start_s'] - EPS: e_fails.append(f'inverted e_stats timestamps')
                elif conf - e_stats['req_start_s'] > COMMON['e_confirm_max_s'] + EPS: e_fails.append(f'confirm latency > {COMMON["e_confirm_max_s"]:.0f}s')
            cb = [a['begun'] / 1000.0 - A for a in H['culprit'].get('attempts', []) if isinstance(a.get('begun'), (int, float))]
            cl = [int(l[2]) / 1000.0 - A for l in L.get('culprit', []) if l and l[0] == 'S']
            if any(b > conf + EPS for b in cb): e_fails.append(f'launches after confirmation: {[round(b, 3) for b in cb if b > conf + EPS]}')
            elif any(t > conf + EPS for t in cl):
                late_l = [round(t, 3) for t in cl if t > conf + EPS]
                (e_fails if len(cl) > len(cb) else inc).append(f'{"unrecorded launch after confirmation" if len(cl) > len(cb) else "unclear launch order"}: ledger S@{late_l}')
        if H['culprit'].get('state') != want_st: e_fails.append(f'durable state {H["culprit"].get("state")} != {want_st}')
        c_occs, c_atts = H['culprit'].get('occurrences', []), H['culprit'].get('attempts', [])
        c_ls_dues = {int(l[1]) for l in L.get('culprit', []) if l and l[0] == 'S'}
        if want_st == 'paused':
            open_p = [o for o in c_occs if o.get('state') == 'open']
            for o in c_occs:
                if not any(a.get('state') in ('success', 'failed') for a in c_atts if a.get('due') == o.get('due')) and o.get('state') != 'open':
                    e_fails.append(f'pause closed owed occurrence due_ms={o.get("due")} as {o.get("state")}')
            if open_p and isinstance(H['culprit'].get('waiting'), dict) and H['culprit']['waiting'].get('due') != open_p[0]['due']:
                e_fails.append(f'paused waiting.due != open due')
        else:
            for o in c_occs:
                dm = o.get('due')
                if o.get('state') == 'open': e_fails.append(f'deleted schedule still has open occ'); continue
                oa = [a for a in c_atts if a.get('due') == dm]
                want_o = 'success' if any(a.get('state') == 'success' for a in oa) else ('failed' if any(a.get('state') == 'failed' for a in oa) else ('unknown' if (any(a.get('state') == 'interrupted' for a in oa) or dm in c_ls_dues) else 'not started'))
                if o.get('state') != want_o: e_fails.append(f'deleted occurrence due_ms={dm} state={o.get("state")} != {want_o}')
                if want_o != 'success' and 'deleted' not in (o.get('reason') or '').lower(): e_fails.append(f'deleted occurrence due_ms={dm} missing deletion reason')
        errs = (e_stats or {}).get('errors_before_confirm') or []
        if not e_stats or not e_stats.get('first_attempt_failed') or not errs: e_fails.append('first request did not observe outage/loss')
        elif kind.endswith('-lost') and not e_stats.get('killed_on_reply'): e_fails.append('lost-reply variant did not inject reply loss (killed_on_reply=False)')
        if errs and all(str(err).startswith('status-') for err in errs): e_fails.append(f'{want_var} variant saw only HTTP status errors: {errs}')

    # 6. Comparison metrics on [0, compare_end] + separate settlement_metrics (Rule 4: save-time bounds)
    compare_end = min(window_end, float(W['kill_window_s']))
    def build_metrics(t_lo, t_hi):
        out_m = {}
        is_base = (t_lo == 0.0)
        in_p = lambda t: (t >= -EPS if is_base else t > t_lo + EPS) and t <= t_hi + EPS
        for s in scheds:
            nm, p_s = s['name'], s['period_s']
            p_ms, h = p_s * 1000, H.get(nm) or {}
            p_runs = [r for r in runs_by_sched[nm] if in_p(r.s_t)]
            pc = {}
            for r in p_runs: pc[r.due_ms] = pc.get(r.due_ms, 0) + 1
            prior_dues = {r.due_ms for r in runs_by_sched[nm] if r.s_t <= t_lo + EPS} if not is_base else set()
            add_phys = sum(cnt if dm in prior_dues else max(0, cnt - 1) for dm, cnt in pc.items())
            unc_cnt = sum(1 for (_, b_rel, _) in uncertain_atts[nm] if b_rel is not None and in_p(b_rel))
            ex_ok_all = {r.due_ms for r in runs_by_sched[nm] if r.outcome == 'exited' and r.exit_code == '0'}
            saved_all = sorted({(a['due'] - A_ms) // 1000 for a in h.get('attempts', []) if a.get('state') == 'success' and a.get('due') in ex_ok_all and (nm, (a['due'] - A_ms) // 1000) in save_bounds})
            s_def, s_poss = [], []
            for ds in saved_all:
                slo, shi, _ = save_bounds[(nm, ds)]
                if (slo >= -EPS if is_base else slo > t_lo + EPS) and shi <= t_hi + EPS:
                    s_def.append(ds)
                if (slo <= t_hi + EPS) if is_base else (shi > t_lo + EPS and slo <= t_hi + EPS):
                    s_poss.append(ds)
            s_def_set = set(s_def)
            def_d = [(round(save_bounds[(nm, ds)][0] - ds, 3), round(save_bounds[(nm, ds)][1] - ds, 3)) for ds in s_def if not save_bounds[(nm, ds)][2]]
            str_d = [(round(save_bounds[(nm, ds)][0] - ds, 3), round(save_bounds[(nm, ds)][1] - ds, 3)) for ds in s_poss if ds not in s_def_set and not save_bounds[(nm, ds)][2]]
            d_lo_def, d_hi_def = [x[0] for x in def_d], [x[1] for x in def_d]
            d_lo_all, d_hi_all = d_lo_def + [x[0] for x in str_d], d_hi_def + [x[1] for x in str_d]
            p50_lo = min(statistics.median(d_lo_def + sorted(x[0] for x in str_d)[:k]) for k in range(len(str_d) + 1) if d_lo_def or k) if d_lo_all else None
            p50_hi = max(statistics.median(d_hi_def + sorted((x[1] for x in str_d), reverse=True)[:k]) for k in range(len(str_d) + 1) if d_hi_def or k) if d_hi_all else None
            skipped = 0
            for g in h.get('gaps', []):
                if isinstance(g.get('first'), int) and isinstance(g.get('last'), int) and g['last'] >= g['first'] and g.get('sched') in (None, nm):
                    glo = max(g['first'], A_ms + (int(t_lo) // p_s + (1 if not is_base else 0)) * p_ms) if not is_base else g['first']
                    ghi = min(g['last'], A_ms + (int(t_hi) // p_s) * p_ms)
                    if ghi >= glo: skipped += 1 + (ghi - glo) // p_ms
            cens_lo, cens_hi = len(s_def) - len(def_d), len(s_poss) - len(def_d) - len(str_d)
            out_m[nm] = {
                'saved_count': len(s_def) if len(s_def) == len(s_poss) else [len(s_def), len(s_poss)],
                'saved_count_min': len(s_def), 'saved_count_max': len(s_poss),
                'physical_starts': len(p_runs), 'total_attempts': len(p_runs) + unc_cnt,
                'additional_attempts': add_phys, 'uncertain_attempts': unc_cnt, 'skipped_count': skipped,
                'delay_n': len(def_d) if not str_d else [len(def_d), len(def_d) + len(str_d)],
                'delay_censored': cens_lo if cens_lo == cens_hi else [cens_lo, cens_hi],
                'delay_p50_lo_s': round(p50_lo, 3) if p50_lo is not None else None, 'delay_p50_s': round(p50_hi, 3) if p50_hi is not None else None,
                'delay_max_lo_s': round(max(d_lo_def), 3) if d_lo_def else (round(min(x[0] for x in str_d), 3) if str_d else None),
                'delay_max_s': round(max(d_hi_all), 3) if d_hi_all else None,
            }
        return out_m

    all_fails = restart_fails + healthy_fails + spacing_fails + identity_fails + e_fails
    res = {
        'status': 'FAIL' if all_fails else ('INCONCLUSIVE' if inc else 'PASS'),
        'v6_pass': not all_fails and not inc,
        'restart_failures': restart_fails, 'healthy_failures': healthy_fails,
        'culprit_spacing_failures': spacing_fails, 'culprit_identity_failures': identity_fails,
        'e_failures': e_fails, 'inconclusive': inc,
        'compare_window_s': round(compare_end, 3), 'metrics': build_metrics(0.0, compare_end),
    }
    if window_end > compare_end + 0.05: res['settlement_metrics'] = build_metrics(compare_end, window_end)
    if b_triggers is not None: res['b_triggers'] = b_triggers
    if c_report is not None: res['c_report'] = c_report
    return res
