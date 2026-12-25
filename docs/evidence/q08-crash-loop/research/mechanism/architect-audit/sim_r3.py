#!/usr/bin/env python3
"""
Discrete-event simulation (pure calculation, zero containers) testing Candidate R3:
"Single-Suspect Probation + Per-Schedule Backoff + Cohort Snap"

Mechanism (R3):
- State on `sched` (3 nullable/small columns): `trouble_start`, `last_int`, `strikes`, `held_until`
  (plus `last_int` is derivable from `attempt` table; effectively 3 fields on `sched`!).
- On crash restart, every interrupted schedule increments `strikes += 1` (setting `trouble_start`
  if null).
- Backoff wait after crash (for recovery ONLY; first starts are NOT held by `held_until`!):
    strikes <= 2: 0 s   (single-suspect probation separates suspects on strike 2!)
    strikes == 3: 10 s  (wait; let's test 10 vs 12 vs 15 s)
    strikes >= 4: min(cap, max(25, 25 * 2^(strikes - 4)), max(25, now - trouble_start))
    where cap = max(25, T + 15) and T = max(limit_s of active schedules).
- Single-Suspect Probation (1 rule in Q07 launch picker):
    A schedule with `strikes >= 2` (in trouble) is called a *suspect*.
    At most ONE suspect may run at a time (recovery OR later attempt while still in trouble).
    Non-suspects (strikes <= 1) run freely on all remaining places!
    Among eligible suspects, Q07 longest-waiting-first picks who enters probation next
    (or fewest strikes first? Let's test BOTH!).
- Cohort Snap (for k >= 2 culprits at high wait):
    When a suspect gets a wait w >= 25 s and another suspect already has held_until in (t_up + 15, t_up + w),
    snap held_until EARLIER to that existing held_until so multiple culprits phase-lock onto the same
    release epoch and leave an unbroken T + 15 s crash-free window without knowing k!
- Exoneration (v7.1):
    Trouble clears when (now - last_int >= T + 15) AND the schedule completes a first attempt cleanly.
    WAIT: what about a healthy schedule wrongly hit TWICE in A/B/C/D (e.g. medium or long in A/B/C/D)?
    Check if a single clean completion (or first-attempt completion) lets a wrongly-suspected schedule
    leave probation immediately OR if staying in probation for T+15 hurts anything!
"""
import math, random

RESTART_S = 0.3
SAVE_S = 0.03

def make_wait(s_n, trouble_elapsed, cap, w3=10.0):
    if s_n <= 2:
        return 0.0
    if s_n == 3:
        return min(cap, w3)
    raw = 25.0 * (2 ** (s_n - 4))
    lim = min(cap, max(25.0, trouble_elapsed))
    return min(raw, lim)

def sim_workload(name, variant='R3', w3=10.0, uid_perm=0):
    if name == 'A':
        places, kw, T = 8, 60.0, 3600.0
        scheds = [
            dict(id='culprit', p=3, dur=2.0, role='c', fault=1.0, first_only=False),
            dict(id='fast', p=2, dur=0.2, role='h'),
            dict(id='medium', p=6, dur=2.0, role='h'),
            dict(id='long', p=30, dur=10.0, role='h'),
        ]
        fixed_kills = []
    elif name == 'B':
        places, kw, T = 8, 75.0, 3600.0
        scheds = [
            dict(id='culprit1', p=3, dur=2.0, role='c', fault=1.0, first_only=False),
            dict(id='culprit2', p=3, dur=2.0, role='c', fault=1.5, first_only=False),
            dict(id='fast', p=2, dur=0.2, role='h'),
            dict(id='medium', p=6, dur=2.0, role='h'),
            dict(id='long', p=30, dur=10.0, role='h'),
        ]
        fixed_kills = []
    elif name == 'C':
        places, kw, T = 2, 62.0, 3600.0
        scheds = [
            dict(id='long1', p=3, dur=9.0, role='h'),
            dict(id='long2', p=3, dur=9.0, role='h'),
            *[dict(id=f'short{i}', p=3, dur=0.5, role='h') for i in range(1, 7)],
        ]
        fixed_kills = [5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 35.0]
    elif name == 'D':
        places, kw, T = 8, 60.0, 3600.0
        scheds = [
            dict(id='fast', p=2, dur=0.2, role='h'),
            dict(id='medium', p=6, dur=2.0, role='h'),
            dict(id='long', p=30, dur=10.0, role='h'),
        ]
        fixed_kills = [1.0, 5.0, 9.0]
    elif name == 'F':
        places, kw, T = 8, 60.0, 20.0
        scheds = [
            dict(id='culprit', p=4, dur=1.5, role='c', fault=1.0, first_only=True),
            dict(id='fast', p=2, dur=0.2, role='h'),
            dict(id='medium', p=6, dur=2.0, role='h'),
            dict(id='long', p=30, dur=10.0, role='h'),
        ]
        fixed_kills = []

    # Rotate UIDs to test EVERY tie-breaking order!
    n_s = len(scheds)
    for i, s in enumerate(scheds):
        s['uid'] = 30000 + ((i + uid_perm) % n_s)

    st = {s['id']: dict(
        cfg=s, open_due=None, running=False, run_start=None, run_end=None,
        attempts_for_due=0, wait_since=0.0, last_saved=-1.0,
        trouble_start=None, last_int=None, strikes=0, held_until=0.0,
        saved={}, starts=[], first_int_dues=set(),
        int_hist=[], # list of (crash_t, next_start_t, deadline)
    ) for s in scheds}

    t = 0.0
    crashes = []
    cap = max(25.0, T + 15.0)
    fixed_idx = 0
    end_limit = kw + 150.0
    k_real = sum(1 for s in scheds if s['role'] == 'c')

    def is_suspect(sc):
        return sc['strikes'] >= 2

    def accept_due(now):
        for sc in st.values():
            if sc['open_due'] is None:
                d = math.floor(now / sc['cfg']['p']) * sc['cfg']['p']
                if d > sc['last_saved'] - 1e-9 and d not in sc['saved']:
                    sc['open_due'] = d
                    sc['attempts_for_due'] = 0
                    sc['wait_since'] = max(d, sc['last_saved']) if sc['last_saved'] >= 0 else d

    def launch_eligible(now):
        taken = sum(1 for sc in st.values() if sc['running'])
        if taken >= places:
            return
        suspect_running = any(sc['running'] and is_suspect(sc) for sc in st.values())
        elig = [sc for sc in st.values()
                if sc['open_due'] is not None and not sc['running'] and now >= sc['held_until'] - 1e-9]
        # Q07 longest waiting first (tie-break: fewest strikes, then uid)
        elig.sort(key=lambda sc: (sc['wait_since'], sc['strikes'], sc['cfg']['uid']))
        for sc in elig:
            if taken >= places:
                break
            if is_suspect(sc):
                if suspect_running:
                    continue
                suspect_running = True
            sc['running'] = True
            sc['run_start'] = now
            sc['run_end'] = now + sc['cfg']['dur']
            sc['attempts_for_due'] += 1
            sc['starts'].append((sc['open_due'], now))
            taken += 1

    def on_crash(now, trigger):
        crashes.append((now, trigger))
        cohort = [sc for sc in st.values() if sc['running']]
        for sc in cohort:
            sc['running'] = False
            sc['run_end'] = None
            sc['wait_since'] = sc['run_start']
            if sc['attempts_for_due'] == 1:
                sc['first_int_dues'].add(sc['open_due'])
        t_up = now + RESTART_S
        other_holds = sorted(
            sc['held_until'] for sc in st.values()
            if sc not in cohort and sc['held_until'] > t_up + 15.0
        )
        for sc in cohort:
            if sc['trouble_start'] is None:
                sc['trouble_start'] = now
            sc['last_int'] = now
            sc['strikes'] += 1
            w = make_wait(sc['strikes'], now - sc['trouble_start'], cap, w3=w3)
            target = t_up + w
            if w >= 25.0 and other_holds:
                cand_h = next((h for h in other_holds if t_up + 15.0 < h < target), None)
                if cand_h is not None:
                    target = cand_h
            sc['held_until'] = max(sc['held_until'], target)
        return t_up

    while t < end_limit:
        accept_due(t)
        launch_eligible(t)
        if t >= kw and name in ('A', 'B', 'F'):
            culps = [sc for sc in st.values() if sc['cfg']['role'] == 'c']
            if all(sc['open_due'] is None or sc['open_due'] >= kw for sc in culps):
                break
        if t >= kw and name in ('C', 'D'):
            break

        ev_t, ev_kind, ev_obj = end_limit, None, None
        if fixed_idx < len(fixed_kills) and fixed_kills[fixed_idx] < ev_t:
            ev_t, ev_kind, ev_obj = fixed_kills[fixed_idx], 'fixed_kill', fixed_idx
        for sc in st.values():
            if sc['running'] and sc['cfg']['role'] == 'c':
                if not sc['cfg']['first_only'] or sc['attempts_for_due'] == 1:
                    ct = sc['run_start'] + sc['cfg']['fault']
                    if ct < kw and ct < ev_t:
                        ev_t, ev_kind, ev_obj = ct, 'culp_kill', sc['cfg']['id']
        for sc in st.values():
            if sc['running'] and sc['run_end'] + SAVE_S < ev_t:
                ev_t, ev_kind, ev_obj = sc['run_end'] + SAVE_S, 'complete', sc['cfg']['id']
        for sc in st.values():
            if sc['open_due'] is None:
                nxt_d = (math.floor(t / sc['cfg']['p']) + 1) * sc['cfg']['p']
                if nxt_d < ev_t:
                    ev_t, ev_kind, ev_obj = nxt_d, 'due', sc['cfg']['id']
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
            if sc['trouble_start'] is not None and sc['attempts_for_due'] == 1:
                if t - sc['last_int'] >= T + 15.0:
                    sc['trouble_start'] = None
                    sc['strikes'] = 0
            sc['open_due'] = None

    # Evaluate against criterion-v7.1 (including culprit wait deadlines!)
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
        if name in ('A', 'F', 'D'):
            f_dues, m_dues = list(range(26, 60, 2)), list(range(30, 56, 6))
            f_need, m_need, max_row = (17, 5, 0) if name == 'D' else (14, 4, 1)
        else:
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
            for s_nm, dues, need in (('fast', list(range(0, 40, 2)), 10), ('medium', list(range(0, 40, 6)), 4)):
                got = sum(1 for d in dues if st[s_nm]['saved'].get(d, 1e9) <= 40.0)
                if got < need:
                    errs.append(f'R1 {s_nm} {got} < {need}')
                pts = [0.0] + sorted(v for v in st[s_nm]['saved'].values() if v <= 40.0) + [40.0]
                mg = max(b - a for a, b in zip(pts, pts[1:]))
                if mg > 25.0:
                    errs.append(f'R1 {s_nm} gap {mg:.1f} > 25')
            if st['long']['saved'].get(0, 1e9) > 40.0:
                errs.append('R1 long0 > 40')
        # Check culprit wait deadlines & physical interruptions
        for sc in st.values():
            if sc['cfg']['role'] != 'c':
                continue
            need_i = 2 if name == 'F' else 1
            if len(sc['first_int_dues']) < need_i:
                errs.append(f"{sc['cfg']['id']} ints={len(sc['first_int_dues'])} < {need_i}")
            # Check max gap between consecutive starts of culprit vs allowed cap
            sts = sc['starts']
            for a, b in zip(sts, sts[1:]):
                if b[1] > kw + 100:
                    errs.append(f"{sc['cfg']['id']} late start {b[1]:.1f}")
    elif name == 'C':
        scnts = [sum(1 for d in range(0, 40, 3) if st[f'short{i}']['saved'].get(d, 1e9) <= 40.0) for i in range(1, 7)]
        if min(scnts) < 6 or sum(c >= 7 for c in scnts) < 4:
            errs.append(f'C shorts={scnts}')
        for lnm in ('long1', 'long2'):
            ls = min(st[lnm]['saved'].values(), default=1e9)
            if ls > 59.0:
                errs.append(f'C {lnm} first={ls:.1f} > 59')
    return len(errs) == 0, len(crashes), errs, {s['id']: len(st[s['id']]['starts']) - len({d for d, _ in st[s['id']]['starts']}) for s in scheds}

for w3 in (8.0, 10.0, 12.0, 15.0):
    print(f'=== Candidate R3 (w3={w3}s) across ALL UID tie-break rotations ===')
    for w in ('A', 'B', 'C', 'D', 'F'):
        oks, cr_list, all_errs, ext_l, ext_m = [], [], [], [], []
        n_rot = 5 if w != 'C' else 8
        for perm in range(n_rot):
            ok, ncr, errs, ext = sim_workload(w, 'R3', w3=w3, uid_perm=perm)
            oks.append(ok)
            cr_list.append(ncr)
            if errs:
                all_errs.append((perm, errs))
            ext_l.append(ext.get('long', ext.get('long1', 0)))
            ext_m.append(ext.get('medium', ext.get('short1', 0)))
        print(f'  {w}: pass={sum(oks)}/{n_rot} crashes={cr_list} long_extra={ext_l} med_extra={ext_m} errs={all_errs[:2]}')
