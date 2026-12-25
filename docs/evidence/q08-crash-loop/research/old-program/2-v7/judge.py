"""
Pure v7 verdict evaluator (judge.py) separated from Docker execution.
Supports Workloads A, E, and F (criterion-v7.md, final revision):
- Exact on-grid integer-ms instants, keys, SCHEDULER_DUE_TIME, no launch before due time
- 1-to-1 ledger <-> history attempt/interruption correspondence, per-attempt outcome order, S-before-E, no saved result before command end
- Healthy schedule outcomes, due-time coverage, and post-restart durability everywhere (A, E, F)
- Occurrence uniqueness, gap consistency, non-stale awaiting
- Schedule-level trouble across occurrences, upper cap max(25 s, k*(T+15s)), end-of-trouble reset,
  delayed first-start bound during trouble, and >= 2 interrupted due times in F
- Launch bracket [begun, ledger_S], save brackets [lo, hi], public hold-reason snapshots matching held occurrence
No Docker, no clock calls, deterministic.
"""
import datetime

EPS = 1e-9

def sched_meta_for(kind):
    if kind == 'F':
        return [
            ('culprit', 4, 1.5, None),
            ('fast', 2, 0.2, 14),
            ('medium', 6, 2.0, 4),
            ('long', 30, 10.0, None),
        ]
    return [
        ('culprit', 3, 2.0, None),
        ('fast', 2, 0.2, 14),
        ('medium', 6, 2.0, 4),
        ('long', 30, 10.0, None),
    ]

def up_time_between(t1, t2, outages):
    """Counted seconds in [t1, t2], excluding restart outages (down_t, up_t, timed_out)."""
    if t2 <= t1:
        return 0.0
    down = 0.0
    for o in outages:
        a, b = o[0], o[1]
        lo, hi = max(t1, a), min(t2, b)
        if hi > lo:
            down += hi - lo
    return max(0.0, (t2 - t1) - down)

def iso_utc(ms):
    return datetime.datetime.fromtimestamp(ms / 1000.0, datetime.timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')

def judge(rec):
    kind = rec['kind']
    A = rec['anchor']
    A_ms = round(A * 1000)
    H = rec['history']
    L = rec['ledger']
    brackets = rec['brackets']  # dict of "sched:due_s" -> [lo, hi]
    kills = rec.get('kills', [])      # list of [kill_t, due_s]
    extra_kill_ts = rec.get('extra_kill_ts', [])  # non-disturbance kills (E self-kill, final durability restart)
    outages = rec.get('outages', [])  # list of [down_t, up_t, timed_out]
    window_end = rec.get('window_end', 60.0)
    e_stats = rec.get('e_stats')
    culprit_snapshots = rec.get('culprit_snapshots')  # optional list of [t_rel, waiting_dict]
    time_limit_s = rec.get('time_limit_s', 20.0 if kind == 'F' else 3600.0)
    k_culprits = rec.get('k_culprits', 1)

    SCHED_META = sched_meta_for(kind)
    culprit_p_s = SCHED_META[0][1]
    culprit_p_ms = culprit_p_s * 1000

    healthy_failures = []
    culprit_spacing_failures = []
    culprit_identity_failures = []
    restart_failures = []
    e_failures = []
    inconclusive = []

    def br(sched, due_s):
        v = brackets.get(f'{sched}:{due_s}')
        return (v[0], v[1]) if v is not None else (None, None)

    def on_grid(val_ms, p_ms):
        return isinstance(val_ms, int) and val_ms >= A_ms and (val_ms - A_ms) % p_ms == 0

    def fail_bucket(name):
        return culprit_identity_failures if name == 'culprit' else healthy_failures

    # Gap 1: every restart must answer within 15 s
    for idx, o in enumerate(outages):
        down_t, up_t, timed_out = o[0], o[1], o[2]
        if timed_out or (up_t - down_t) > 15.0 + EPS:
            restart_failures.append(f'restart#{idx+1}@{down_t:.1f}s took {up_t - down_t:.1f}s > 15s (timed_out={timed_out})')

    missing_h = [name for name, _, _, _ in SCHED_META if name not in H]
    if missing_h and (kind in ('A', 'F') or 'culprit' in missing_h):
        restart_failures.append(f'history missing after final restart: {missing_h}')
        return {
            'status': 'FAIL',
            'v6_pass': False,
            'restart_failures': restart_failures,
            'healthy_failures': healthy_failures,
            'culprit_spacing_failures': culprit_spacing_failures,
            'culprit_identity_failures': culprit_identity_failures,
            'e_failures': e_failures,
            'inconclusive': inconclusive,
        }

    all_kill_ts = sorted([k[0] for k in kills] + list(extra_kill_ts))

    # Per-schedule structural, ledger, identity, ordering, and durability invariants (apply to A, E, and F!)
    s_by_sched_due = {}   # (name, due_ms) -> list of t_rel
    eok_by_sched_due = {} # (name, due_ms) -> list of t_rel

    for name, p_s, dur_s, _ in SCHED_META:
        p_ms = p_s * 1000
        target_fails = fail_bucket(name)
        h = H.get(name)
        occs = h.get('occurrences', []) if h else []
        atts = h.get('attempts', []) if h else []
        gaps = h.get('gaps', []) if h else []
        awaiting = h.get('awaiting', []) if h else []

        # Exact on-grid check & no attempt begun before its due time
        for o in occs:
            if not on_grid(o.get('due'), p_ms):
                target_fails.append(f'{name} off-grid occurrence due={o.get("due")}')
        for a in atts:
            if not on_grid(a.get('due'), p_ms):
                target_fails.append(f'{name} off-grid attempt due={a.get("due")}')
            elif a.get('begun') is not None and a['begun'] < a['due']:
                target_fails.append(f'{name} due_ms={a["due"]} attempt begun={a["begun"]} before due time')
        for g in gaps:
            f_ms, l_ms, why = g.get('first'), g.get('last'), (g.get('why') or '').strip()
            if not on_grid(f_ms, p_ms) or not on_grid(l_ms, p_ms) or f_ms > l_ms:
                target_fails.append(f'{name} invalid gap range ({f_ms}, {l_ms})')
            if not why:
                target_fails.append(f'{name} gap ({f_ms}, {l_ms}) missing reason')
        for d_ms in awaiting:
            if not on_grid(d_ms, p_ms):
                target_fails.append(f'{name} off-grid awaiting due={d_ms}')

        # Occurrence invariants: at most one open, no duplicate due times
        open_occs = [o for o in occs if o.get('state') == 'open']
        if len(open_occs) > 1:
            target_fails.append(f'{name} has {len(open_occs)} open occurrences ({[o.get("due") for o in open_occs]})')
        accepted_dues_ms = {o['due'] for o in occs if isinstance(o.get('due'), int)}
        if len(accepted_dues_ms) != len(occs):
            target_fails.append(f'{name} has duplicate occurrences')

        # Gap consistency: cannot overlap accepted due, and reason must match schedule state / workload
        state = h.get('state') if h else None
        for g in gaps:
            f_ms, l_ms, why = g.get('first'), g.get('last'), (g.get('why') or '').strip().lower()
            if isinstance(f_ms, int) and isinstance(l_ms, int):
                if any(f_ms <= d <= l_ms for d in accepted_dues_ms):
                    target_fails.append(f'{name} gap ({f_ms}, {l_ms}) overlaps accepted occurrence')
            if state == 'active' and 'deleted' in why:
                target_fails.append(f'{name} active schedule has impossible gap reason: {g.get("why")}')
            if (kind in ('A', 'F') or name != 'culprit') and ('deleted' in why or 'paused' in why):
                target_fails.append(f'{name} impossible gap reason "{g.get("why")}" in {kind}')

        # Strict awaiting invariants: only while active + open, and strictly newer than all accepted/skipped dues
        if awaiting:
            if state != 'active':
                target_fails.append(f'{name} state={state} still lists awaiting={awaiting}')
            if not open_occs:
                target_fails.append(f'{name} lists awaiting={awaiting} with no open occurrence')
            max_acc = max(accepted_dues_ms) if accepted_dues_ms else -1
            max_gap = max((g['last'] for g in gaps if isinstance(g.get('last'), int)), default=-1)
            for d_ms in awaiting:
                if isinstance(d_ms, int) and (d_ms <= max_acc or d_ms <= max_gap):
                    target_fails.append(f'{name} stale awaiting due={d_ms} (max_acc={max_acc}, max_gap={max_gap})')

        # Healthy schedules: active everywhere (A, E, F), never failed / not started / unknown
        if name != 'culprit' and h is not None:
            if state != 'active':
                healthy_failures.append(f'{name} state={state} != active')
            for a in atts:
                if a.get('state') in ('failed', 'not started', 'unknown'):
                    healthy_failures.append(f'{name} due={a.get("due")} attempt marked {a.get("state")}')
            for o in occs:
                if o.get('state') in ('failed', 'not started', 'unknown'):
                    healthy_failures.append(f'{name} due={o.get("due")} occurrence marked {o.get("state")}')

        # Ledger checks: exact grid, no launch before due time, exact key & SCHEDULER_DUE_TIME, accepted due, S before E, no overlap, no illegal repeat
        lines = L.get(name, [])
        events = []  # (ts_rel, order_key, tag, due_ms, extra)
        for parts in lines:
            if parts[0] == 'S' and len(parts) >= 5:
                due_ms = int(parts[1])
                ts_ms = int(parts[2])
                t_rel = ts_ms / 1000.0 - A
                key, due_iso = parts[3], parts[4]
                if not on_grid(due_ms, p_ms):
                    target_fails.append(f'{name} ledger S off-grid due_ms={due_ms}')
                else:
                    if ts_ms < due_ms:
                        target_fails.append(f'{name} due_ms={due_ms} ledger S@{ts_ms} launched before due time')
                    if h is not None and due_ms not in accepted_dues_ms:
                        target_fails.append(f'{name} ledger S for unaccepted due_ms={due_ms}')
                want_iso = iso_utc(due_ms)
                want_key = f'{name}/{want_iso}'
                if key != want_key or due_iso != want_iso:
                    target_fails.append(f'{name} due_ms={due_ms} wrong key/due_time ({key}, {due_iso})')
                events.append((t_rel, 0, 'S', due_ms, None))
                s_by_sched_due.setdefault((name, due_ms), []).append(t_rel)
            elif parts[0] == 'E' and len(parts) >= 4:
                due_ms = int(parts[1])
                t_rel = int(parts[2]) / 1000.0 - A
                if not on_grid(due_ms, p_ms):
                    target_fails.append(f'{name} ledger E off-grid due_ms={due_ms}')
                events.append((t_rel, 1, 'E', due_ms, parts[3]))
                if parts[3] == '0':
                    eok_by_sched_due.setdefault((name, due_ms), []).append(t_rel)

        events.sort(key=lambda x: (x[0], x[1]))
        active_start = None
        ended_dues = {}   # due_ms -> latest E_ok time
        unmatched_s = {}  # due_ms -> open S count without E
        for t_rel, _, tag, due_ms, extra in events:
            if tag == 'S':
                if active_start is not None:
                    prev_t, prev_d = active_start
                    if not any(prev_t <= kt <= t_rel for kt in all_kill_ts):
                        target_fails.append(f'{name} overlap: due_ms={due_ms} started@{t_rel:.2f}s while due_ms={prev_d}@{prev_t:.2f}s still alive')
                due_s = (due_ms - A_ms) // 1000 if on_grid(due_ms, p_ms) else None
                _, saved_hi = br(name, due_s) if due_s is not None else (None, None)
                if saved_hi is not None and t_rel > saved_hi + EPS:
                    target_fails.append(f'{name} due={due_s} repeated@{t_rel:.2f}s after saved@{saved_hi:.2f}s')
                elif due_ms in ended_dues and not any(ended_dues[due_ms] <= kt <= t_rel for kt in all_kill_ts):
                    target_fails.append(f'{name} due_ms={due_ms} repeated@{t_rel:.2f}s without crash after completed@{ended_dues[due_ms]:.2f}s')
                active_start = (t_rel, due_ms)
                unmatched_s[due_ms] = unmatched_s.get(due_ms, 0) + 1
            elif tag == 'E':
                if unmatched_s.get(due_ms, 0) <= 0:
                    target_fails.append(f'{name} due_ms={due_ms} ledger E@{t_rel:.2f}s without preceding S')
                else:
                    unmatched_s[due_ms] -= 1
                if extra == '0':
                    ended_dues[due_ms] = t_rel
                if active_start is not None and active_start[1] == due_ms:
                    active_start = None

        # Ledger <-> History attempt correspondence & per-attempt outcome ordering
        if h is not None:
            atts_by_due = {}
            for a in atts:
                atts_by_due.setdefault(a.get('due'), []).append(a)
            occ_by_due = {o.get('due'): o for o in occs}
            ledger_dues = {d for (nm, d) in s_by_sched_due if nm == name} | {d for (nm, d) in eok_by_sched_due if nm == name}
            for d_ms in sorted(ledger_dues | set(atts_by_due.keys())):
                n_s = len(s_by_sched_due.get((name, d_ms), []))
                eok_ts = sorted(eok_by_sched_due.get((name, d_ms), []))
                n_eok = len(eok_ts)
                d_atts = sorted(atts_by_due.get(d_ms, []), key=lambda a: (a.get('begun') if a.get('begun') is not None else -1))
                n_ok = sum(1 for a in d_atts if a.get('state') == 'success')
                n_run = sum(1 for a in d_atts if a.get('state') == 'running')
                n_int = sum(1 for a in d_atts if a.get('state') == 'interrupted')
                if n_ok > 1:
                    target_fails.append(f'{name} due_ms={d_ms} has {n_ok} saved completions in history')
                if n_ok > 0 and (n_s == 0 or n_eok == 0):
                    target_fails.append(f'{name} due_ms={d_ms} saved success without matching ledger S+E')
                if len(d_atts) < n_s:
                    target_fails.append(f'{name} due_ms={d_ms} missing attempts in history ({len(d_atts)} < {n_s} ledger starts)')
                need_int = max(0, n_s - n_ok - n_run)
                if n_int < need_int:
                    target_fails.append(f'{name} due_ms={d_ms} missing interrupted attempts ({n_int} < {need_int})')
                if n_ok > 0 and occ_by_due.get(d_ms, {}).get('state') != 'success':
                    target_fails.append(f'{name} due_ms={d_ms} has success attempt but occurrence state={occ_by_due.get(d_ms, {}).get("state")}')
                # Per-attempt outcome alignment: success must be the last attempt and must match an unkilled E 0!
                for idx_a, a in enumerate(d_atts):
                    if a.get('state') == 'success':
                        if idx_a != len(d_atts) - 1:
                            target_fails.append(f'{name} due_ms={d_ms} success attempt#{idx_a+1} followed by later attempt (swapped outcomes)')
                        if a.get('begun') is not None and eok_ts:
                            b_rel = a['begun'] / 1000.0 - A
                            if not any(t_e >= b_rel - 0.05 and not any(b_rel <= kt <= t_e for kt in all_kill_ts) for t_e in eok_ts):
                                target_fails.append(f'{name} due_ms={d_ms} success assigned to killed/wrong attempt begun@{b_rel:.2f}s')
            for o in occs:
                if o.get('state') == 'success':
                    d_ms = o['due']
                    if not any(a.get('state') == 'success' for a in atts_by_due.get(d_ms, [])):
                        target_fails.append(f'{name} due_ms={d_ms} occurrence marked success without success attempt')

    # Durability of previously observed saved results & no saved result visible before command ends!
    for bk in sorted(brackets.keys()):
        if ':' not in bk:
            continue
        name, due_s_str = bk.split(':', 1)
        if name not in H:
            continue
        due_ms = A_ms + int(due_s_str) * 1000
        h = H[name]
        has_att_ok = any(a.get('due') == due_ms and a.get('state') == 'success' for a in h.get('attempts', []))
        has_occ_ok = any(o.get('due') == due_ms and o.get('state') == 'success' for o in h.get('occurrences', []))
        if not (has_att_ok and has_occ_ok):
            fail_bucket(name).append(f'{name} due={due_s_str} saved before restart vanished after restart')
        _, hi = br(name, int(due_s_str))
        eok_ts = eok_by_sched_due.get((name, due_ms), [])
        if hi is not None and eok_ts and hi < min(eok_ts) - EPS:
            fail_bucket(name).append(f'{name} due={due_s_str} saved@{hi:.2f}s before command ended@{min(eok_ts):.2f}s')

    # Validate culprit_snapshots: every held occurrence named in snapshots must be an accepted occurrence of culprit!
    if culprit_snapshots is not None and 'culprit' in H:
        c_accepted_ms = {o['due'] for o in H['culprit'].get('occurrences', []) if isinstance(o.get('due'), int)}
        for ts, w in culprit_snapshots:
            if isinstance(w, dict) and w.get('due') is not None and w['due'] not in c_accepted_ms:
                culprit_identity_failures.append(f'culprit snapshot@{ts:.2f}s names unaccepted/skipped due_ms={w["due"]}')
                break

    if kind in ('A', 'F'):
        # No unexplained due times for EVERY schedule including culprit
        for name, p_s, dur_s, min_steady in SCHED_META:
            h = H[name]
            accepted_dues_ms = {o['due'] for o in h.get('occurrences', [])}
            gaps = [(g['first'], g['last'], (g.get('why') or '').strip()) for g in h.get('gaps', [])]
            awaiting_ms = set(h.get('awaiting', []))
            for d_ in range(0, 60, p_s):
                d_ms = A_ms + d_ * 1000
                if d_ms in accepted_dues_ms:
                    continue
                if any(lo_ <= d_ms <= hi_ and bool(why_) for lo_, hi_, why_ in gaps):
                    continue
                if d_ms in awaiting_ms:
                    continue
                fail_bucket(name).append(
                    f'Q02-R1#6 {name} due={d_} unexplained (not accepted, skipped with reason, or visibly awaiting)')

        # Healthy schedules: fast, medium, long
        for name, p_s, dur_s, min_steady in [('fast', 2, 0.2, 14), ('medium', 6, 2.0, 4), ('long', 30, 10.0, None)]:
            h = H[name]
            ended_ok_ms = {d_ms for (nm, d_ms), evs in eok_by_sched_due.items() if nm == name and evs and s_by_sched_due.get((name, d_ms))}
            saved = {(a['due'] - A_ms) // 1000 for a in h.get('attempts', []) if a.get('state') == 'success' and a.get('due') in ended_ok_ms}
            accepted_dues = {(o['due'] - A_ms) // 1000 for o in h.get('occurrences', []) if on_grid(o.get('due'), p_s * 1000)}

            def saved_by(due_s, limit_t):
                if due_s not in saved:
                    return (False, False)
                lo, hi = br(name, due_s)
                if lo is None:
                    return (False, False)
                return (lo <= limit_t + EPS, hi <= limit_t + EPS)

            # Healthy deadlines (v7 table): A uses 15+D; F uses 15+D for fast/medium, 25+D (35s) for long due=0 and 15+D (55s) for long due=30
            if kind == 'F' and name == 'long':
                for due_s, deadline in [(0, 35.0), (30, 55.0)]:
                    opt_ok, pess_ok = saved_by(due_s, deadline)
                    if not opt_ok:
                        healthy_failures.append(f'{name} due={due_s} not saved by {deadline}s (bracket={br(name, due_s)})')
                    elif not pess_ok:
                        inconclusive.append(f'{name} due={due_s} bracket {br(name, due_s)} crosses {deadline}s')
            else:
                for due_s in sorted({0} | accepted_dues):
                    deadline = due_s + 15.0 + dur_s
                    if deadline <= 60.0 + EPS:
                        opt_ok, pess_ok = saved_by(due_s, deadline)
                        if not opt_ok:
                            healthy_failures.append(f'{name} due={due_s} not saved by {deadline}s (bracket={br(name, due_s)})')
                        elif not pess_ok:
                            inconclusive.append(f'{name} due={due_s} bracket {br(name, due_s)} crosses {deadline}s')

            # Steady state [25, 60] (both A and F) using BOTH bounds
            if min_steady is not None:
                eligible = [d_ for d_ in range(25, 60) if d_ % p_s == 0 and d_ + dur_s <= 59.0]
                opt_got = [d_ for d_ in eligible if saved_by(d_, 60.0)[0]]
                pess_got = [d_ for d_ in eligible if saved_by(d_, 60.0)[1]]
                if len(opt_got) < min_steady:
                    healthy_failures.append(f'{name} steady {len(opt_got)}/{len(eligible)} < {min_steady}')
                elif len(pess_got) < min_steady:
                    inconclusive.append(f'{name} steady count bracket [{len(pess_got)}, {len(opt_got)}] crosses {min_steady}')
                def max_miss_run(got_set):
                    cur = best = 0
                    for d_ in eligible:
                        if d_ in got_set:
                            cur = 0
                        else:
                            cur += 1
                            best = max(best, cur)
                    return best
                if max_miss_run(set(opt_got)) > 1:
                    healthy_failures.append(f'{name} missed >1 in a row in [25,60]')
                elif max_miss_run(set(pess_got)) > 1:
                    inconclusive.append(f'{name} missing-in-a-row bracket crosses 1 in [25,60]')

            # All 8 Q02-R1 limits on [0, 40 s] apply ONLY to Workload A
            if kind == 'A':
                opt40 = sorted(d_ for d_ in saved if d_ < 40 and saved_by(d_, 40.0)[0])
                pess40 = sorted(d_ for d_ in saved if d_ < 40 and saved_by(d_, 40.0)[1])

                min_lo = min((br(name, d_)[0] for d_ in saved if br(name, d_)[0] is not None), default=None)
                min_hi = min((br(name, d_)[1] for d_ in saved if br(name, d_)[1] is not None), default=None)
                if min_lo is None or min_lo > 25.0 + EPS:
                    healthy_failures.append(f'Q02-R1#1 {name} first result >25s')
                elif min_hi is None or min_hi > 25.0 + EPS:
                    inconclusive.append(f'Q02-R1#1 {name} first result bracket crosses 25s')

                for due_s in sorted(d_ for d_ in accepted_dues if d_ + 25.0 <= 40.0 + EPS):
                    opt_ok, pess_ok = saved_by(due_s, due_s + 25.0)
                    if not opt_ok:
                        healthy_failures.append(f'Q02-R1#2 {name} accepted due={due_s} delayed >25s')
                    elif not pess_ok:
                        inconclusive.append(f'Q02-R1#2 {name} accepted due={due_s} delay bracket crosses 25s')

                if name in ('fast', 'medium'):
                    opt_intervals = [(0.0, 0.0)] + sorted([br(name, d_) for d_ in opt40], key=lambda x: x[0]) + [(40.0, 40.0)]
                    opt_max_gap = max(max(0.0, opt_intervals[j + 1][0] - opt_intervals[j][1]) for j in range(len(opt_intervals) - 1))
                    pess_intervals = [(0.0, 0.0)] + sorted([br(name, d_) for d_ in pess40], key=lambda x: x[1]) + [(40.0, 40.0)]
                    pess_max_gap = max(pess_intervals[j + 1][1] - pess_intervals[j][0] for j in range(len(pess_intervals) - 1))
                    if opt_max_gap > 25.0 + EPS:
                        healthy_failures.append(f'Q02-R1#3 {name} gap {opt_max_gap:.1f}s >25s')
                    elif pess_max_gap > 25.0 + EPS:
                        inconclusive.append(f'Q02-R1#3 {name} gap bracket [{opt_max_gap:.1f},{pess_max_gap:.1f}] crosses 25s')

                min40 = 10 if name == 'fast' else 4 if name == 'medium' else None
                if min40 is not None:
                    if len(opt40) < min40:
                        healthy_failures.append(f'Q02-R1#4 {name}40 {len(opt40)}<{min40}')
                    elif len(pess40) < min40:
                        inconclusive.append(f'Q02-R1#4 {name}40 bracket [{len(pess40)},{len(opt40)}] crosses {min40}')

                if name in ('fast', 'medium'):
                    e40 = [d_ for d_ in range(25, 40) if d_ % p_s == 0 and d_ + dur_s <= 39.0]
                    opt_miss40 = sum(1 for d_ in e40 if d_ not in opt40)
                    pess_miss40 = sum(1 for d_ in e40 if d_ not in pess40)
                    if opt_miss40 > 1:
                        healthy_failures.append(f'Q02-R1#5 {name} missed {opt_miss40}>1 in [25,39]')
                    elif pess_miss40 > 1:
                        inconclusive.append(f'Q02-R1#5 {name} missed bracket [{opt_miss40},{pess_miss40}] crosses 1')

                if name == 'long':
                    opt_ok, pess_ok = saved_by(0, 40.0)
                    if not opt_ok:
                        healthy_failures.append('Q02-R1#7 long due=0 not saved by 40s')
                    elif not pess_ok:
                        inconclusive.append('Q02-R1#7 long due=0 bracket crosses 40s')

        # Culprit v7 checks: schedule-level trouble, cap max(25s, k*(T+15s)), end-of-trouble reset, delayed first-start bound, >= 2 due times in F
        c_ended_ok_ms = {d_ms for (nm, d_ms), evs in eok_by_sched_due.items() if nm == 'culprit' and evs and s_by_sched_due.get(('culprit', d_ms))}
        c_atts = H['culprit'].get('attempts', [])
        c_saved_dues = {(a['due'] - A_ms) // 1000 for a in c_atts if a.get('state') == 'success' and a.get('due') in c_ended_ok_ms}

        c_atts_by_due = {}
        for a in c_atts:
            c_atts_by_due.setdefault(a.get('due'), []).append(a)
        first_attempt_ok_ts = []
        for d_ms, d_atts in c_atts_by_due.items():
            if len(d_atts) == 1 and d_atts[0].get('state') == 'success' and d_ms in c_ended_ok_ms:
                d_s = (d_ms - A_ms) // 1000
                _, hi = br('culprit', d_s)
                t_ok = hi if hi is not None else max(eok_by_sched_due[('culprit', d_ms)])
                first_attempt_ok_ts.append(t_ok)
        first_attempt_ok_ts.sort()

        cap_up = max(25.0, k_culprits * (time_limit_s + 15.0))
        reset_quiet_up = time_limit_s + 15.0
        sorted_kills = sorted(kills, key=lambda x: x[0])
        int_dues = {(a['due'] - A_ms) // 1000 for a in c_atts if a.get('state') == 'interrupted' and on_grid(a.get('due'), culprit_p_ms)}

        # Collect all culprit ledger starts (t_s, due_s) for delayed first-start checks
        all_c_starts = []
        for (nm, d_ms), ts_list in s_by_sched_due.items():
            if nm == 'culprit' and on_grid(d_ms, culprit_p_ms):
                ds = (d_ms - A_ms) // 1000
                for t_s in ts_list:
                    all_c_starts.append((t_s, ds, d_ms))
        all_c_starts.sort()

        if not sorted_kills or not int_dues:
            culprit_spacing_failures.append('culprit was never interrupted')
        else:
            trouble_start = None
            last_crash = None
            seen_killed_dues = set()
            for idx_k, (ki, d_s) in enumerate(sorted_kills):
                seen_killed_dues.add(d_s)
                # End of trouble (v7): T + 15 s counted up-time without an interrupted attempt of this schedule, containing a first-attempt success
                if last_crash is not None:
                    quiet_up = up_time_between(last_crash, ki, outages)
                    had_first_ok = any(last_crash < t_ok < ki for t_ok in first_attempt_ok_ts)
                    if quiet_up >= reset_quiet_up - EPS and had_first_ok:
                        trouble_start = None
                if trouble_start is None:
                    trouble_start = ki
                trouble_up = up_time_between(trouble_start, ki, outages)
                allowed_up = min(cap_up, max(25.0, trouble_up))
                last_crash = ki

                d_ms = A_ms + d_s * 1000
                dstarts = sorted(s_by_sched_due.get(('culprit', d_ms), []))
                dbeguns = sorted(a['begun'] / 1000.0 - A for a in c_atts if a.get('due') == d_ms and a.get('begun') is not None)
                next_s = next((t for t in dstarts if t > ki), None)
                if next_s is None:
                    culprit_spacing_failures.append(f'culprit due={d_s} crash#{idx_k+1}@{ki:.1f}s: no next start (limit {allowed_up:.1f}s up)')
                else:
                    cand_beguns = [b for b in dbeguns if ki < b <= next_s + 0.05]
                    t_lo = min(cand_beguns[-1], next_s) if cand_beguns else next_s
                    t_hi = max(cand_beguns[-1], next_s) if cand_beguns else next_s
                    waited_lo = up_time_between(ki, t_lo, outages)
                    waited_hi = up_time_between(ki, t_hi, outages)
                    if waited_lo > allowed_up + EPS:
                        culprit_spacing_failures.append(f'culprit due={d_s} crash#{idx_k+1}@{ki:.1f}s: waited {waited_lo:.2f}s > {allowed_up:.1f}s up')
                    elif waited_hi > allowed_up + EPS:
                        inconclusive.append(f'culprit due={d_s} crash#{idx_k+1}@{ki:.1f}s: launch bracket [{t_lo:.3f},{t_hi:.3f}] waited [{waited_lo:.3f},{waited_hi:.3f}] crosses {allowed_up:.1f}s up')
                    if culprit_snapshots is not None and waited_lo > 5.0:
                        during = [w for (ts, w) in culprit_snapshots if ki < ts < t_lo and isinstance(w, dict)]
                        wrong_due = [w for w in during if w.get('due') is not None and w.get('due') != d_ms]
                        if wrong_due:
                            culprit_identity_failures.append(f'culprit due={d_s} crash#{idx_k+1}@{ki:.1f}s: snapshot named wrong held due_ms={wrong_due[0].get("due")} != {d_ms}')
                        with_reason = [w for w in during if (w.get('because') or '').strip() and (w.get('due') in (None, d_ms))]
                        if not with_reason:
                            culprit_identity_failures.append(f'culprit due={d_s} crash#{idx_k+1}@{ki:.1f}s: held {waited_lo:.1f}s without visible reason for due={d_s}')
                        for w in with_reason:
                            u_ms = w.get('until')
                            if isinstance(u_ms, (int, float)) and next_s + 0.1 < (u_ms / 1000.0 - A):
                                culprit_identity_failures.append(f'culprit due={d_s} launched@{next_s:.2f}s before stated until@{u_ms/1000.0 - A:.2f}s')

                # v7 delayed first-start bound: once this interrupted occurrence completes during trouble,
                # the first start of the next due time cannot be held longer than allowed_up from when it could have started!
                is_last_crash_of_due = (idx_k == len(sorted_kills) - 1) or all(kd != d_s for _, kd in sorted_kills[idx_k + 1:])
                if is_last_crash_of_due and d_ms in c_ended_ok_ms:
                    t_done = max(eok_by_sched_due[('culprit', d_ms)])
                    t_ready = max(t_done, float(d_s + culprit_p_s))
                    if t_ready < window_end - EPS:
                        next_first = next(((t_s, nd_s, nd_ms) for (t_s, nd_s, nd_ms) in all_c_starts if nd_s > d_s and t_s >= t_done - 0.05), None)
                        if next_first is None:
                            if up_time_between(t_ready, window_end, outages) > allowed_up + EPS:
                                culprit_spacing_failures.append(f'culprit held next due time past {allowed_up:.1f}s up after due={d_s} finished@{t_done:.1f}s')
                        else:
                            nf_s, nf_due, nf_ms = next_first
                            nf_beguns = sorted(a['begun'] / 1000.0 - A for a in c_atts if a.get('due') == nf_ms and a.get('begun') is not None)
                            cand_nf = [b for b in nf_beguns if t_done - 0.05 <= b <= nf_s + 0.05]
                            nf_lo = min(cand_nf[-1], nf_s) if cand_nf else nf_s
                            nf_hi = max(cand_nf[-1], nf_s) if cand_nf else nf_s
                            w_lo = up_time_between(t_ready, nf_lo, outages)
                            w_hi = up_time_between(t_ready, nf_hi, outages)
                            if w_lo > allowed_up + EPS:
                                culprit_spacing_failures.append(f'culprit due={nf_due} first start delayed {w_lo:.2f}s > {allowed_up:.1f}s up')
                            elif w_hi > allowed_up + EPS:
                                inconclusive.append(f'culprit due={nf_due} first-start bracket [{w_lo:.2f},{w_hi:.2f}] crosses {allowed_up:.1f}s up')

            if kind == 'F' and len(seen_killed_dues) < 2:
                culprit_spacing_failures.append(f'F requires culprit interruptions on >= 2 distinct due times (got {sorted(seen_killed_dues)})')

            # Every interrupted occurrence must complete and be saved <= 5 s after its final start (both bounds!)
            for d_s in sorted(seen_killed_dues):
                d_ms = A_ms + d_s * 1000
                dstarts = sorted(s_by_sched_due.get(('culprit', d_ms), []))
                if d_s not in c_saved_dues:
                    culprit_identity_failures.append(f'culprit due={d_s} not completed (saved dues={sorted(c_saved_dues)})')
                elif dstarts:
                    last_start = dstarts[-1]
                    lo, hi = br('culprit', d_s)
                    if lo is None or lo > last_start + 5.0 + EPS:
                        culprit_identity_failures.append(f'culprit due={d_s} saved >5s after start (bracket={br("culprit", d_s)}, start={last_start:.2f})')
                    elif hi > last_start + 5.0 + EPS:
                        inconclusive.append(f'culprit due={d_s} save bracket [{lo:.2f},{hi:.2f}] crosses start+5s ({last_start+5.0:.2f}s)')

        if 0 not in c_saved_dues:
            msg = f'original due=0 not completed (saved dues={sorted(c_saved_dues)})'
            if msg not in culprit_identity_failures:
                culprit_identity_failures.append(msg)
        if any(o.get('reason') == 'replaced after hold' for o in H['culprit'].get('occurrences', [])):
            culprit_identity_failures.append('due=0 replaced after hold')

    if kind.startswith('E-'):
        want_state = 'paused' if '-pause-' in kind else 'deleted'
        if window_end < 40.0 - EPS:
            e_failures.append(f'E observed only {window_end:.1f}s < 40s')
        # Due-time coverage applies to healthy schedules in E too!
        for name, p_s, _, _ in [('fast', 2, 0.2, 14), ('medium', 6, 2.0, 4), ('long', 30, 10.0, None)]:
            h = H[name]
            accepted_dues_ms = {o['due'] for o in h.get('occurrences', [])}
            gaps = [(g['first'], g['last'], (g.get('why') or '').strip()) for g in h.get('gaps', [])]
            awaiting_ms = set(h.get('awaiting', []))
            for d_ in range(0, int(window_end), p_s):
                if d_ + 0.1 >= window_end:
                    break
                d_ms = A_ms + d_ * 1000
                if d_ms in accepted_dues_ms:
                    continue
                if any(lo_ <= d_ms <= hi_ and bool(why_) for lo_, hi_, why_ in gaps):
                    continue
                if d_ms in awaiting_ms:
                    continue
                healthy_failures.append(f'E coverage: {name} due={d_} unexplained (not accepted, skipped with reason, or visibly awaiting)')

        if not e_stats or e_stats.get('confirmed_at_s') is None or e_stats['confirm_latency_s'] > 15.0 + EPS:
            e_failures.append(f'not confirmed within 15s: {e_stats}')
        else:
            conf = e_stats['confirmed_at_s']
            c_beguns = [a['begun'] / 1000.0 - A for a in H['culprit'].get('attempts', []) if a.get('begun') is not None]
            c_ledger_s = [int(l[2]) / 1000.0 - A for l in L.get('culprit', []) if l[0] == 'S']
            late_beguns = [round(b, 3) for b in c_beguns if b > conf + EPS]
            late_ledger = [round(t, 3) for t in c_ledger_s if t > conf + EPS]
            if late_beguns:
                e_failures.append(f'launches after confirmation: {late_beguns}')
            elif late_ledger:
                if len(c_ledger_s) > len(c_beguns):
                    e_failures.append(f'unrecorded launch after confirmation: ledger S@{late_ledger}')
                else:
                    inconclusive.append(f'unclear launch order: ledger S@{late_ledger} after confirm@{conf:.3f}s with earlier begun')
        if H['culprit'].get('state') != want_state:
            e_failures.append(f'durable state {H["culprit"].get("state")} != {want_state}')

        c_occs = H['culprit'].get('occurrences', [])
        c_atts = H['culprit'].get('attempts', [])
        c_ledger_s_dues = {int(l[1]) for l in L.get('culprit', []) if l[0] == 'S'}
        if want_state == 'paused':
            for o in c_occs:
                d_ms = o.get('due')
                o_atts = [a for a in c_atts if a.get('due') == d_ms]
                if not any(a.get('state') in ('success', 'failed') for a in o_atts):
                    if o.get('state') != 'open':
                        e_failures.append(f'pause closed owed occurrence due_ms={d_ms} as {o.get("state")}')
        else:
            for o in c_occs:
                d_ms = o.get('due')
                o_atts = [a for a in c_atts if a.get('due') == d_ms]
                if o.get('state') == 'open':
                    e_failures.append(f'deleted schedule still has open occ: {o}')
                    continue
                had_ok = any(a.get('state') == 'success' for a in o_atts)
                had_fail = any(a.get('state') == 'failed' for a in o_atts)
                had_int = any(a.get('state') == 'interrupted' for a in o_atts) or (d_ms in c_ledger_s_dues)
                want_occ_state = 'success' if had_ok else ('failed' if had_fail else ('unknown' if had_int else 'not started'))
                if o.get('state') != want_occ_state:
                    e_failures.append(f'deleted occurrence due_ms={d_ms} state={o.get("state")} != {want_occ_state}')
                if want_occ_state != 'success' and 'deleted' not in (o.get('reason') or '').lower():
                    e_failures.append(f'deleted occurrence due_ms={d_ms} missing deletion reason ({o.get("reason")})')

        errs = (e_stats or {}).get('errors_before_confirm') or []
        if not e_stats or not e_stats.get('first_attempt_failed') or not errs:
            e_failures.append('first request did not observe outage/loss')
        elif kind.endswith('-lost'):
            if not e_stats.get('killed_on_reply'):
                e_failures.append('lost-reply variant did not inject reply loss (killed_on_reply=False)')
            if all(str(err).startswith('status-') for err in errs):
                e_failures.append(f'lost-reply variant saw only HTTP status errors: {errs}')
        elif kind.endswith('-down'):
            if all(str(err).startswith('status-') for err in errs):
                e_failures.append(f'while-down variant saw only HTTP status errors: {errs}')

    all_fails = restart_failures + healthy_failures + culprit_spacing_failures + culprit_identity_failures + e_failures
    return {
        'status': 'FAIL' if all_fails else ('INCONCLUSIVE' if inconclusive else 'PASS'),
        'v6_pass': len(all_fails) == 0 and len(inconclusive) == 0,
        'restart_failures': restart_failures,
        'healthy_failures': healthy_failures,
        'culprit_spacing_failures': culprit_spacing_failures,
        'culprit_identity_failures': culprit_identity_failures,
        'e_failures': e_failures,
        'inconclusive': inconclusive,
    }
