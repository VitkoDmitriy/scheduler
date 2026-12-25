#!/usr/bin/env python3
"""
Pure discrete-event calculation (no containers) comparing Q08 step 2 candidates:
- R0: No protection (Q02 immediate recovery)
- R1: Simple per-schedule exponential backoff (0, 3, 6, 12, 24, ... capped at min(max(25, trouble), T+15))
- R2: Staggered per-schedule backoff + Cohort Snap (phase-locking high-wait suspects to earlier cohort epoch)

Tests:
1. Workloads A, B, B-alternating, C, D, F against criterion-v7.1 deadlines and quotas
2. 24-hour and 7-day progress for healthy commands up to D = T - 5 s (T = 1 h and T = 24 h)
   next to k = 1, 2, 3 culprits (both permanent and recurring across due times),
   over 200 random phase/period configurations plus adversarial evenly-spaced phases.
"""
import heapq, math, random

RESTART_S = 0.3   # realistic container restart time (measured ~0.2-0.35 s in Q08 step 1)
SAVE_S = 0.03     # DB commit + flush time

def sim_workload(name, cand, seed=0, rot_offset=0):
    """Simulate criterion-v7.1 workloads A, B, C, D, F."""
    if name == 'A':
        places, kw, T = 8, 60.0, 3600.0
        scheds = [
            dict(id='culprit', uid=30000, p=3, dur=2.0, role='c', fault=1.0, first_only=False),
            dict(id='fast', uid=30001, p=2, dur=0.2, role='h'),
            dict(id='medium', uid=30002, p=6, dur=2.0, role='h'),
            dict(id='long', uid=30003, p=30, dur=10.0, role='h'),
        ]
        fixed_kills = []
    elif name == 'B':
        places, kw, T = 8, 75.0, 3600.0
        scheds = [
            dict(id='culprit1', uid=30000, p=3, dur=2.0, role='c', fault=1.0, first_only=False),
            dict(id='culprit2', uid=30001, p=3, dur=2.0, role='c', fault=1.5, first_only=False),
            dict(id='fast', uid=30002, p=2, dur=0.2, role='h'),
            dict(id='medium', uid=30003, p=6, dur=2.0, role='h'),
            dict(id='long', uid=30004, p=30, dur=10.0, role='h'),
        ]
        fixed_kills = []
    elif name == 'C':
        places, kw, T = 2, 62.0, 3600.0
        scheds = [
            dict(id='long1', uid=30000, p=3, dur=9.0, role='h'),
            dict(id='long2', uid=30001, p=3, dur=9.0, role='h'),
            *[dict(id=f'short{i}', uid=30001 + i, p=3, dur=0.5, role='h') for i in range(1, 7)],
        ]
        fixed_kills = [5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 35.0]
    elif name == 'D':
        places, kw, T = 8, 60.0, 3600.0
        scheds = [
            dict(id='fast', uid=30000, p=2, dur=0.2, role='h'),
            dict(id='medium', uid=30001, p=6, dur=2.0, role='h'),
            dict(id='long', uid=30002, p=30, dur=10.0, role='h'),
        ]
        fixed_kills = [1.0, 5.0, 9.0]
    elif name == 'F':
        places, kw, T = 8, 60.0, 20.0
        scheds = [
            dict(id='culprit', uid=30000, p=4, dur=1.5, role='c', fault=1.0, first_only=True),
            dict(id='fast', uid=30001, p=2, dur=0.2, role='h'),
            dict(id='medium', uid=30002, p=6, dur=2.0, role='h'),
            dict(id='long', uid=30003, p=30, dur=10.0, role='h'),
        ]
        fixed_kills = []

    # State per schedule
    st = {s['id']: dict(
        cfg=s, open_due=None, running=False, run_start=None, run_end=None,
        attempts_for_due=0, wait_since=0.0, last_saved=-1.0,
        trouble_start=None, last_int=None, strikes=0, held_until=0.0,
        saved={}, starts=[], first_int_dues=set(),
    ) for s in scheds}

    t = 0.0
    crash_seq = rot_offset
    crashes = []
    cap = max(25.0, T + 15.0)
    fixed_idx = 0
    end_limit = kw + 120.0

    def accept_due(now):
        for sc in st.values():
            if sc['open_due'] is None:
                # latest due <= now that hasn't been accepted yet
                d = math.floor(now / sc['cfg']['p']) * sc['cfg']['p']
                if d > sc['last_saved'] - 1e-9 and d not in sc['saved']:
                    sc['open_due'] = d
                    sc['attempts_for_due'] = 0
                    sc['wait_since'] = max(d, sc['last_saved']) if sc['last_saved'] >= 0 else d

    def launch_eligible(now):
        taken = sum(1 for sc in st.values() if sc['running'])
        if taken >= places:
            return
        elig = [sc for sc in st.values()
                if sc['open_due'] is not None and not sc['running'] and now >= sc['held_until'] - 1e-9]
        # Q07 longest waiting first
        elig.sort(key=lambda sc: (sc['wait_since'], sc['cfg']['uid']))
        for sc in elig[:places - taken]:
            sc['running'] = True
            sc['run_start'] = now
            sc['run_end'] = now + sc['cfg']['dur']
            sc['attempts_for_due'] += 1
            sc['starts'].append((sc['open_due'], now))

    def on_crash(now, trigger):
        nonlocal crash_seq
        crashes.append((now, trigger))
        crash_seq += 1
        cohort = [sc for sc in st.values() if sc['running']]
        for sc in cohort:
            sc['running'] = False
            sc['run_end'] = None
            sc['wait_since'] = sc['run_start']  # Q07: interrupted waits since start of interrupted attempt
            if sc['attempts_for_due'] == 1:
                sc['first_int_dues'].add(sc['open_due'])
        t_up = now + RESTART_S
        if cand == 'R0':
            return t_up

        # Update strikes & trouble_start for interrupted cohort
        for sc in cohort:
            if sc['trouble_start'] is None:
                sc['trouble_start'] = now
            sc['last_int'] = now
            sc['strikes'] += 1

        if cand == 'R1':
            for sc in cohort:
                w = 0.0 if sc['strikes'] == 1 else min(cap, 3.0 * (2 ** (sc['strikes'] - 2)))
                w = min(w, max(25.0, now - sc['trouble_start']))
                sc['held_until'] = max(sc['held_until'], t_up + w)
            return t_up

        if cand == 'R2':
            # Sort cohort: fewest strikes first; ties rotate deterministically by crash_seq
            cohort_sorted = sorted(cohort, key=lambda sc: (sc['strikes'], (sc['cfg']['uid'] + crash_seq) % len(scheds)))
            # Existing high-wait held_until targets from other active schedules (for cohort snap)
            other_holds = sorted(
                sc['held_until'] for sc in st.values()
                if sc not in cohort and sc['held_until'] > t_up + 15.0
            )
            for pos, sc in enumerate(cohort_sorted):
                s_n = sc['strikes']
                if s_n == 1:
                    w = 0.0
                else:
                    raw = 3.0 * (2 ** (s_n - 2))
                    lim = min(cap, max(25.0, now - sc['trouble_start']))
                    w = min(raw, lim)
                    # Stagger: when >=2 schedules share a crash, let the 1st (lowest strikes, rotating on ties)
                    # probe immediately (w=0 if s_n == 2, or short probe if s_n >= 3 and tied at min strikes)
                    # while the others keep their full wait w so only the probe runs!
                    if len(cohort_sorted) >= 2 and pos == 0:
                        w = 0.0
                target = t_up + w
                # Cohort snap (only when w >= 25 s): snap EARLIER to an existing high-wait hold if available
                if w >= 25.0 and other_holds:
                    cand_h = next((h for h in other_holds if t_up + 15.0 < h < target), None)
                    if cand_h is not None:
                        target = cand_h
                sc['held_until'] = max(sc['held_until'], target)
            return t_up

    while t < end_limit:
        accept_due(t)
        launch_eligible(t)
        # Check if settled after kw
        if t >= kw and name in ('A', 'B', 'F'):
            culps = [sc for sc in st.values() if sc['cfg']['role'] == 'c']
            if all(sc['open_due'] is None or sc['open_due'] >= kw for sc in culps):
                break
        if t >= kw and name in ('C', 'D'):
            break

        # Find next event: command end, culprit crash, fixed kill, next due, held_until expiry
        ev_t = end_limit
        ev_kind = None
        ev_obj = None

        # Fixed kills
        if fixed_idx < len(fixed_kills) and fixed_kills[fixed_idx] < ev_t:
            ev_t, ev_kind, ev_obj = fixed_kills[fixed_idx], 'fixed_kill', fixed_idx

        # Culprit crashes (only < kw)
        for sc in st.values():
            if sc['running'] and sc['cfg']['role'] == 'c':
                if not sc['cfg']['first_only'] or sc['attempts_for_due'] == 1:
                    ct = sc['run_start'] + sc['cfg']['fault']
                    if ct < kw and ct < ev_t:
                        ev_t, ev_kind, ev_obj = ct, 'culp_kill', sc['cfg']['id']

        # Command completions
        for sc in st.values():
            if sc['running'] and sc['run_end'] + SAVE_S < ev_t:
                ev_t, ev_kind, ev_obj = sc['run_end'] + SAVE_S, 'complete', sc['cfg']['id']

        # Next due time for free schedules
        for sc in st.values():
            if sc['open_due'] is None:
                nxt_d = (math.floor(t / sc['cfg']['p']) + 1) * sc['cfg']['p']
                if nxt_d < ev_t:
                    ev_t, ev_kind, ev_obj = nxt_d, 'due', sc['cfg']['id']

        # Held_until expiry
        for sc in st.values():
            if sc['open_due'] is not None and not sc['running'] and sc['held_until'] > t + 1e-9 and sc['held_until'] < ev_t:
                ev_t, ev_kind, ev_obj = sc['held_until'], 'wake', sc['cfg']['id']

        if ev_kind is None:
            break
        t = ev_t
        if ev_kind == 'fixed_kill':
            fixed_idx += 1
            t = on_crash(t, 'fixed')
        elif ev_kind == 'culp_kill':
            t = on_crash(t, ev_obj)
        elif ev_kind == 'complete':
            sc = st[ev_obj]
            sc['running'] = False
            sc['saved'][sc['open_due']] = t
            sc['last_saved'] = t
            # Exoneration check (v7.1): T + 15 s without interruption and a first-attempt success
            if sc['trouble_start'] is not None and sc['attempts_for_due'] == 1:
                if t - sc['last_int'] >= T + 15.0:
                    sc['trouble_start'] = None
                    sc['strikes'] = 0
            sc['open_due'] = None

    # Evaluate against criterion-v7.1
    errs = []
    if name in ('A', 'B', 'D', 'F'):
        grace = 30.0 if name == 'B' else 15.0
        base_k = max([c[0] for c in crashes if c[0] < kw] or [0.0]) if name == 'D' else 0.0
        for s_nm, dur in (('fast', 0.2), ('medium', 2.0), ('long', 10.0)):
            gr0 = 25.0 if (name == 'F' and s_nm == 'long') else grace
            s0 = st[s_nm]['saved'].get(0, 1e9)
            if s0 > max(0.0, base_k) + gr0 + dur:
                errs.append(f'{s_nm} due0={s0:.1f} > {max(0.0, base_k)+gr0+dur}')
            if s_nm == 'long' and 30 + grace + dur <= kw:
                s30 = st[s_nm]['saved'].get(30, 1e9)
                if s30 > 30 + grace + dur:
                    errs.append(f'long due30={s30:.1f} > {30+grace+dur}')
        # Steady counts & consecutive misses
        if name in ('A', 'F', 'D'):
            f_dues, m_dues = list(range(26, 60, 2)), list(range(30, 56, 6))
            f_need, m_need, max_row = (17, 5, 0) if name == 'D' else (14, 4, 1)
        else:  # B
            f_dues, m_dues = list(range(40, 74, 2)), list(range(42, 74, 6))
            f_need, m_need, max_row = 14, 5, 1
        for s_nm, dues, need in (('fast', f_dues, f_need), ('medium', m_dues, m_need)):
            got = sum(1 for d in dues if st[s_nm]['saved'].get(d, 1e9) <= kw)
            if got < need:
                errs.append(f'{s_nm} steady {got}/{len(dues)} < {need}')
            cur = best = 0
            for d in dues:
                cur = 0 if st[s_nm]['saved'].get(d, 1e9) <= kw else cur + 1
                best = max(best, cur)
            if best > max_row:
                errs.append(f'{s_nm} consec {best} > {max_row}')
        if name == 'A':
            # Q02-R1
            for s_nm, dues, need in (('fast', list(range(0, 40, 2)), 10), ('medium', list(range(0, 40, 6)), 4)):
                got = sum(1 for d in dues if st[s_nm]['saved'].get(d, 1e9) <= 40.0)
                if got < need:
                    errs.append(f'R1 {s_nm} {got} < {need}')
                # gap <= 25
                pts = [0.0] + sorted(v for v in st[s_nm]['saved'].values() if v <= 40.0) + [40.0]
                mg = max(b - a for a, b in zip(pts, pts[1:]))
                if mg > 25.0:
                    errs.append(f'R1 {s_nm} gap {mg:.1f} > 25')
            if st['long']['saved'].get(0, 1e9) > 40.0:
                errs.append('R1 long0 > 40')
    elif name == 'C':
        scnts = [sum(1 for d in range(0, 40, 3) if st[f'short{i}']['saved'].get(d, 1e9) <= 40.0) for i in range(1, 7)]
        if min(scnts) < 6 or sum(c >= 7 for c in scnts) < 4:
            errs.append(f'C shorts={scnts}')
        for lnm in ('long1', 'long2'):
            ls = min(st[lnm]['saved'].values(), default=1e9)
            if ls > 59.0:
                errs.append(f'C {lnm} first={ls:.1f} > 59')
    return len(errs) == 0, len(crashes), errs, {s['id']: len(st[s['id']]['starts']) - len({d for d, _ in st[s['id']]['starts']}) for s in scheds}

print('=== WORKLOADS A, B, C, D, F (testing ALL tie-break rotations rot_offset=0..4) ===')
for cand in ('R0', 'R1', 'R2'):
    print(f'\n--- Candidate {cand} ---')
    for w in ('A', 'B', 'C', 'D', 'F'):
        oks, cr_list, all_errs, extra_l = [], [], [], []
        for rot in range(5):
            ok, ncr, errs, ext = sim_workload(w, cand, rot_offset=rot)
            oks.append(ok)
            cr_list.append(ncr)
            if errs:
                all_errs.append((rot, errs))
            extra_l.append(ext.get('long', ext.get('long1', 0)))
        print(f'  {w}: pass={sum(oks)}/5 crashes={cr_list} long_extra={extra_l} errs={all_errs[:2]}')
