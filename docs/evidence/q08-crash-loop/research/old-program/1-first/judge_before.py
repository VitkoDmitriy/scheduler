"""
Pure v6 verdict evaluator (judge.py) separated from Docker execution.
Takes a recorded run dict `rec` and returns structured failure / inconclusive reasons.
No Docker, no clock calls, deterministic.
"""
import datetime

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
    H = rec['history']
    L = rec['ledger']
    brackets = rec['brackets']  # dict of "sched:due_s" -> [lo, hi]
    kills = rec.get('kills', [])      # list of [kill_t, due_s]
    extra_kill_ts = rec.get('extra_kill_ts', [])  # non-disturbance kills (e.g., E lost-reply self-kill, final durability restart)
    outages = rec.get('outages', [])  # list of [down_t, up_t, timed_out]
    window_end = rec.get('window_end', 60.0)
    e_stats = rec.get('e_stats')

    healthy_failures = []
    culprit_spacing_failures = []
    culprit_identity_failures = []
    restart_failures = []
    e_failures = []
    inconclusive = []

    def br(sched, due_s):
        v = brackets.get(f'{sched}:{due_s}')
        return (v[0], v[1]) if v is not None else (None, None)

    # Gap 1: every restart must answer within 15 s
    for idx, o in enumerate(outages):
        down_t, up_t, timed_out = o[0], o[1], o[2]
        if timed_out or (up_t - down_t) > 15.0:
            restart_failures.append(f'restart#{idx+1}@{down_t:.1f}s took {up_t - down_t:.1f}s > 15s (timed_out={timed_out})')

    all_kill_ts = sorted([k[0] for k in kills] + list(extra_kill_ts))

    # Gap 5: keys, SCHEDULER_DUE_TIME, overlap, and repeat after saved result for EVERY schedule
    sched_meta = [('culprit', 3, 2.0, None), ('fast', 2, 0.2, 14), ('medium', 6, 2.0, 4), ('long', 30, 10.0, None)]
    for name, p_s, dur_s, _ in sched_meta:
        target_fails = culprit_identity_failures if name == 'culprit' else healthy_failures
        lines = L.get(name, [])
        events = []  # (ts_rel, tag, due_s, extra)
        for parts in lines:
            if parts[0] == 'S' and len(parts) >= 5:
                due_ms = int(parts[1])
                due_s = round(due_ms / 1000.0 - A)
                t_rel = int(parts[2]) / 1000.0 - A
                key, due_iso = parts[3], parts[4]
                want_iso = iso_utc(due_ms)
                want_key = f'{name}/{want_iso}'
                if key != want_key or due_iso != want_iso:
                    target_fails.append(f'{name} due={due_s} wrong key/due_time ({key}, {due_iso})')
                events.append((t_rel, 'S', due_s))
            elif parts[0] == 'E' and len(parts) >= 4:
                due_s = round(int(parts[1]) / 1000.0 - A)
                t_rel = int(parts[2]) / 1000.0 - A
                events.append((t_rel, 'E', due_s, parts[3]))
        events.sort(key=lambda x: x[0])
        # Overlap check: no second S while an earlier S is alive (no E and no kill in between)
        # Repeat check: no S after a durably saved result (t_rel > hi), and no S after E 0 without a kill in between
        active_start = None
        ended_dues = {}  # due_s -> latest E_ok time
        for ev in events:
            t_rel, tag, due_s = ev[0], ev[1], ev[2]
            if tag == 'S':
                if active_start is not None:
                    prev_t, prev_d = active_start
                    if not any(prev_t <= kt <= t_rel for kt in all_kill_ts):
                        target_fails.append(f'{name} overlap: due={due_s} started@{t_rel:.2f}s while due={prev_d}@{prev_t:.2f}s still alive')
                _, saved_hi = br(name, due_s)
                if saved_hi is not None and t_rel > saved_hi:
                    target_fails.append(f'{name} due={due_s} repeated@{t_rel:.2f}s after saved@{saved_hi:.2f}s')
                elif due_s in ended_dues and not any(ended_dues[due_s] <= kt <= t_rel for kt in all_kill_ts):
                    target_fails.append(f'{name} due={due_s} repeated@{t_rel:.2f}s without crash after completed@{ended_dues[due_s]:.2f}s')
                active_start = (t_rel, due_s)
            elif tag == 'E':
                if ev[3] == '0':
                    ended_dues[due_s] = t_rel
                if active_start is not None and active_start[1] == due_s:
                    active_start = None
        # Also forbid > 1 saved 'success' attempt for the same due time in durable history (retries=0 in Q08)
        if name in H:
            ok_counts = {}
            for a in H[name].get('attempts', []):
                if a.get('state') == 'success':
                    d_s = round(a['due'] / 1000.0 - A)
                    ok_counts[d_s] = ok_counts.get(d_s, 0) + 1
            for d_s, cnt in sorted(ok_counts.items()):
                if cnt > 1:
                    target_fails.append(f'{name} due={d_s} has {cnt} saved completions in history')

    missing_h = [name for name, _, _, _ in sched_meta if name not in H]
    if missing_h and (kind == 'A' or 'culprit' in missing_h):
        restart_failures.append(f'history missing after final restart: {missing_h}')
        all_fails = restart_failures + healthy_failures + culprit_spacing_failures + culprit_identity_failures + e_failures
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

    if kind == 'A':
        B = 15.0
        # Gap 4: check unexplained due times for EVERY schedule including culprit
        for name, p_s, dur_s, min_steady in sched_meta:
            h = H[name]
            accepted_dues = {round(o['due'] / 1000.0 - A) for o in h.get('occurrences', [])}
            gaps = [(round(g['first'] / 1000.0 - A), round(g['last'] / 1000.0 - A), g.get('why')) for g in h.get('gaps', [])]
            awaiting_dues = {round(d / 1000.0 - A) for d in h.get('awaiting', [])}
            check_until = 60
            for d_ in range(0, check_until, p_s):
                if d_ in accepted_dues:
                    continue
                if any(lo_ <= d_ <= hi_ and bool(why_) for lo_, hi_, why_ in gaps):
                    continue
                if d_ in awaiting_dues:
                    continue
                (culprit_identity_failures if name == 'culprit' else healthy_failures).append(
                    f'Q02-R1#6 {name} due={d_} unexplained (not accepted, skipped with reason, or visibly awaiting)')

        # Healthy schedules: fast, medium, long
        for name, p_s, dur_s, min_steady in [('fast', 2, 0.2, 14), ('medium', 6, 2.0, 4), ('long', 30, 10.0, None)]:
            h = H[name]
            ended_ok = {round(int(l[1]) / 1000.0 - A) for l in L.get(name, []) if l[0] == 'E' and l[3] == '0'}
            saved = {round(a['due'] / 1000.0 - A) for a in h.get('attempts', []) if a['state'] == 'success'} & ended_ok
            accepted_dues = {round(o['due'] / 1000.0 - A) for o in h.get('occurrences', [])}

            # Helper for bracketed time <= T
            def saved_by(due_s, limit_t):
                if due_s not in saved:
                    return (False, False)  # (opt_ok, pess_ok)
                lo, hi = br(name, due_s)
                if lo is None:
                    return (False, False)
                return (lo <= limit_t, hi <= limit_t)

            # Healthy v6 deadlines (B + D): due=0 and every accepted occurrence with deadline <= 60
            for due_s in sorted({0} | accepted_dues):
                deadline = due_s + B + dur_s
                if deadline <= 60.0:
                    opt_ok, pess_ok = saved_by(due_s, deadline)
                    if not opt_ok:
                        healthy_failures.append(f'{name} due={due_s} not saved by {deadline}s (bracket={br(name, due_s)})')
                    elif not pess_ok:
                        inconclusive.append(f'{name} due={due_s} bracket {br(name, due_s)} crosses {deadline}s')

            # Steady state [25, 60] using BOTH bounds (Gap 6)
            if min_steady is not None:
                eligible = [d_ for d_ in range(25, 60) if d_ % p_s == 0 and d_ + dur_s <= 59.0]
                opt_got = [d_ for d_ in eligible if saved_by(d_, 60.0)[0]]
                pess_got = [d_ for d_ in eligible if saved_by(d_, 60.0)[1]]
                if len(opt_got) < min_steady:
                    healthy_failures.append(f'{name} steady {len(opt_got)}/{len(eligible)} < {min_steady}')
                elif len(pess_got) < min_steady:
                    inconclusive.append(f'{name} steady count bracket [{len(pess_got)}, {len(opt_got)}] crosses {min_steady}')
                # Missing in a row: both bounds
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

            # All 8 Q02-R1 limits on [0, 40 s] using BOTH bounds (Gap 6)
            opt40 = sorted(d_ for d_ in saved if d_ < 40 and saved_by(d_, 40.0)[0])
            pess40 = sorted(d_ for d_ in saved if d_ < 40 and saved_by(d_, 40.0)[1])

            # Limit 1: first saved result <= 25 s
            min_lo = min((br(name, d_)[0] for d_ in saved if br(name, d_)[0] is not None), default=None)
            min_hi = min((br(name, d_)[1] for d_ in saved if br(name, d_)[1] is not None), default=None)
            if min_lo is None or min_lo > 25.0:
                healthy_failures.append(f'Q02-R1#1 {name} first result >25s')
            elif min_hi is None or min_hi > 25.0:
                inconclusive.append(f'Q02-R1#1 {name} first result bracket crosses 25s')

            # Limit 2: no accepted occurrence delayed > 25 s
            for due_s in sorted(d_ for d_ in accepted_dues if d_ + 25.0 <= 40.0):
                opt_ok, pess_ok = saved_by(due_s, due_s + 25.0)
                if not opt_ok:
                    healthy_failures.append(f'Q02-R1#2 {name} accepted due={due_s} delayed >25s')
                elif not pess_ok:
                    inconclusive.append(f'Q02-R1#2 {name} accepted due={due_s} delay bracket crosses 25s')

            # Limit 3: recurring schedule never goes > 25 s without saved result in [0, 40] (both bounds!)
            if name in ('fast', 'medium'):
                # Optimistic gap: assumes earlier save at hi (latest) and next save at lo (earliest)
                opt_intervals = [(0.0, 0.0)] + sorted([br(name, d_) for d_ in opt40], key=lambda x: x[0]) + [(40.0, 40.0)]
                opt_max_gap = max(max(0.0, opt_intervals[j + 1][0] - opt_intervals[j][1]) for j in range(len(opt_intervals) - 1))
                pess_intervals = [(0.0, 0.0)] + sorted([br(name, d_) for d_ in pess40], key=lambda x: x[1]) + [(40.0, 40.0)]
                pess_max_gap = max(pess_intervals[j + 1][1] - pess_intervals[j][0] for j in range(len(pess_intervals) - 1))
                if opt_max_gap > 25.0:
                    healthy_failures.append(f'Q02-R1#3 {name} gap {opt_max_gap:.1f}s >25s')
                elif pess_max_gap > 25.0:
                    inconclusive.append(f'Q02-R1#3 {name} gap bracket [{opt_max_gap:.1f},{pess_max_gap:.1f}] crosses 25s')

            # Limit 4: >= half saved in [0, 40]
            min40 = 10 if name == 'fast' else 4 if name == 'medium' else None
            if min40 is not None:
                if len(opt40) < min40:
                    healthy_failures.append(f'Q02-R1#4 {name}40 {len(opt40)}<{min40}')
                elif len(pess40) < min40:
                    inconclusive.append(f'Q02-R1#4 {name}40 bracket [{len(pess40)},{len(opt40)}] crosses {min40}')

            # Limit 5: from 25 s on, <= 1 due time without saved result (end <= 39)
            if name in ('fast', 'medium'):
                e40 = [d_ for d_ in range(25, 40) if d_ % p_s == 0 and d_ + dur_s <= 39.0]
                opt_miss40 = sum(1 for d_ in e40 if d_ not in opt40)
                pess_miss40 = sum(1 for d_ in e40 if d_ not in pess40)
                if opt_miss40 > 1:
                    healthy_failures.append(f'Q02-R1#5 {name} missed {opt_miss40}>1 in [25,39]')
                elif pess_miss40 > 1:
                    inconclusive.append(f'Q02-R1#5 {name} missed bracket [{opt_miss40},{pess_miss40}] crosses 1')

            # Limit 7 & 8
            if name == 'long':
                opt_ok, pess_ok = saved_by(0, 40.0)
                if not opt_ok:
                    healthy_failures.append('Q02-R1#7 long due=0 not saved by 40s')
                elif not pess_ok:
                    inconclusive.append('Q02-R1#7 long due=0 bracket crosses 40s')
            if h.get('state') != 'active':
                healthy_failures.append(f'Q02-R1#8 {name} state={h.get("state")}')

        # Culprit v6 checks (Gap 3: EVERY interrupted occurrence has its own deadline; Gap 6: both bounds on 5 s save)
        c_starts_by_due = {}
        for l in L.get('culprit', []):
            if l[0] == 'S' and len(l) >= 5:
                d_s = round(int(l[1]) / 1000.0 - A)
                t_s = int(l[2]) / 1000.0 - A
                c_starts_by_due.setdefault(d_s, []).append(t_s)
        c_ends_ok = {round(int(l[1]) / 1000.0 - A) for l in L.get('culprit', []) if l[0] == 'E' and l[3] == '0'}
        c_saved_dues = {round(a['due'] / 1000.0 - A) for a in H['culprit'].get('attempts', []) if a['state'] == 'success'} & c_ends_ok

        kills_by_due = {}
        for kt, d_s in kills:
            kills_by_due.setdefault(d_s, []).append(kt)
        int_dues = {round(a['due'] / 1000.0 - A) for a in H['culprit'].get('attempts', []) if a['state'] == 'interrupted'}

        if not kills_by_due or not int_dues:
            culprit_spacing_failures.append('culprit was never interrupted')
        else:
            for d_s in sorted(set(kills_by_due.keys()) | int_dues):
                dkills = sorted(kills_by_due.get(d_s, []))
                dstarts = sorted(c_starts_by_due.get(d_s, []))
                if not dkills:
                    continue
                k0 = dkills[0]
                for j, ki in enumerate(dkills):
                    trouble_up = up_time_between(k0, ki, outages)
                    allowed_up = max(25.0, trouble_up)
                    next_s = next((t for t in dstarts if t > ki), None)
                    if next_s is None:
                        culprit_spacing_failures.append(f'culprit due={d_s} crash#{j+1}@{ki:.1f}s: no next start (limit {allowed_up:.1f}s up)')
                    else:
                        waited_up = up_time_between(ki, next_s, outages)
                        if waited_up > allowed_up:
                            culprit_spacing_failures.append(f'culprit due={d_s} crash#{j+1}@{ki:.1f}s: waited {waited_up:.1f}s > {allowed_up:.1f}s up')
                # Every interrupted occurrence must complete after repair, saved <= 5 s after its final start (both bounds!)
                if d_s not in c_saved_dues:
                    culprit_identity_failures.append(f'culprit due={d_s} not completed (saved dues={sorted(c_saved_dues)})')
                elif dstarts:
                    last_start = dstarts[-1]
                    lo, hi = br('culprit', d_s)
                    if lo is None or lo > last_start + 5.0:
                        culprit_identity_failures.append(f'culprit due={d_s} saved >5s after start (bracket={br("culprit", d_s)}, start={last_start:.2f})')
                    elif hi > last_start + 5.0:
                        inconclusive.append(f'culprit due={d_s} save bracket [{lo:.2f},{hi:.2f}] crosses start+5s ({last_start+5.0:.2f}s)')

        if 0 not in c_saved_dues:
            msg = f'original due=0 not completed (saved dues={sorted(c_saved_dues)})'
            if msg not in culprit_identity_failures:
                culprit_identity_failures.append(msg)
        if any(o.get('reason') == 'replaced after hold' for o in H['culprit'].get('occurrences', [])):
            culprit_identity_failures.append('due=0 replaced after hold')

    if kind.startswith('E-'):
        want_state = 'paused' if '-pause-' in kind else 'deleted'
        if window_end < 40.0:
            e_failures.append(f'E observed only {window_end:.1f}s < 40s')
        if not e_stats or e_stats.get('confirmed_at_s') is None or e_stats['confirm_latency_s'] > 15.0:
            e_failures.append(f'not confirmed within 15s: {e_stats}')
        else:
            conf = e_stats['confirmed_at_s']
            c_beguns = [a['begun'] / 1000.0 - A for a in H['culprit'].get('attempts', []) if a.get('begun')]
            c_ledger_s = [int(l[2]) / 1000.0 - A for l in L.get('culprit', []) if l[0] == 'S']
            late_beguns = [round(b, 3) for b in c_beguns if b > conf]
            late_ledger = [round(t, 3) for t in c_ledger_s if t > conf]
            if late_beguns:
                e_failures.append(f'launches after confirmation: {late_beguns}')
            elif late_ledger:
                if len(c_ledger_s) > len(c_beguns):
                    e_failures.append(f'unrecorded launch after confirmation: ledger S@{late_ledger}')
                else:
                    # Gap 8: begun <= confirm but ledger S > confirm -> unclear ordering!
                    inconclusive.append(f'unclear launch order: ledger S@{late_ledger} after confirm@{conf:.3f}s with earlier begun')
        if H['culprit'].get('state') != want_state:
            e_failures.append(f'durable state {H["culprit"].get("state")} != {want_state}')
        if want_state == 'deleted':
            open_occ = [o for o in H['culprit'].get('occurrences', []) if o['state'] == 'open']
            if open_occ:
                e_failures.append(f'deleted schedule still has open occ: {open_occ}')
        if not e_stats or not e_stats.get('first_attempt_failed'):
            e_failures.append('first request did not observe outage/loss')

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
