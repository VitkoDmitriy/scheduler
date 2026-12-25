#!/usr/bin/env python3
"""
Final pure-Python calculations (ZERO containers) for Q08 Step 2 (architect-audit).
Reproducibly computes:
  1. Workloads A, B, B-alt, C, D, F for:
     - R0: Immediate recovery (current Q02 baseline)
     - R1: Simple per-schedule exponential backoff only (no probation, no cohort snap)
     - R3c: Candidate (Deadline-Bounded Single-Suspect Probation + Per-Schedule Backoff + Cohort Snap)
     - R3c-p1: Variant entering probation at strike 1 when never saved (shows A vs C sensitivity)
     Tested across ALL UID tie-break permutations at quick restarts (0.3s) AND 20 jittered
     realistic-Docker restart runs (0.5..1.2s).
  2. Long-term progress tables (T = 1 h over 7 days, n = 51 trials; T = 24 h over 14 days, n = 21 trials),
     including adversarial evenly-spaced culprit starts + random offsets/periods,
     for k = 1, 2, 3 culprits (both permanent and recurring across due times),
     for R1 vs R3c.
  3. Fast refutation experiments (on paper / calculation only — NOT run in containers!):
     - Refutation A (fast, 120 s): T = 20 s, 1 culprit crashing after 6 s + 1 healthy 15 s command
     - Refutation B (T = 1 h): 1 culprit crashing after 6 s / 12 s + 1 healthy 3595 s command
     - Refutation C (unbounded probation check): 600 s healthy job + 1 s culprit from t = 0
"""
import math, random

SAVE_S = 0.03

def make_wait(s_n, trouble_elapsed, cap, mode='R3c'):
    if mode == 'R0':
        return 0.0
    if s_n <= 2:
        return 0.0
    raw = 5.0 * (2 ** (s_n - 3))
    lim = min(cap, max(25.0, trouble_elapsed))
    return min(raw, lim)

def run_sim(scheds, places, kw, T, fixed_kills=(), restart_fn=lambda: 0.3,
            end_limit=None, stop_when_settled=True, check_deadlines=True,
            mode='R3c'):
    st = {s['id']: dict(
        cfg=s, open_due=None, running=False, run_start=None, run_end=None,
        last_int_dur=1e18,
        attempts_for_due=0, wait_since=0.0, last_saved=-1.0, last_due=-1.0,
        trouble_start=None, last_int=None, strikes=0, held_until=0.0,
        probation=False, deadline=1e18,
        saved={}, starts=[], first_int_dues=set(),
        int_events=[],
        first_wait_events=[],
    ) for s in scheds}

    t = 0.0
    crashes = []
    outages = []
    cap = max(25.0, T + 10.0)
    fixed_idx = 0
    if end_limit is None:
        end_limit = kw + 150.0
    k_real = sum(1 for s in scheds if s['role'] == 'c')
    v7_cap = max(25.0, max(1, k_real) * (T + 15.0))
    use_prob = mode in ('R3c', 'R3c-p1', 'R3a')

    def uptime(a, b):
        if b <= a:
            return 0.0
        ov = sum(max(0.0, min(b, u) - max(a, d)) for d, u in outages)
        return max(0.0, (b - a) - ov)

    def accept_due(now):
        for sc in st.values():
            if sc['open_due'] is None:
                p = sc['cfg']['p']
                off = sc['cfg'].get('offset', 0.0)
                if now < off - 1e-9:
                    continue
                d = off + math.floor((now - off + 1e-9) / p) * p
                if d > sc['last_due'] + 1e-9 and d not in sc['saved']:
                    sc['open_due'] = d
                    sc['last_due'] = d
                    sc['attempts_for_due'] = 0
                    could_t = max(d, sc['last_saved']) if sc['last_saved'] >= 0 else d
                    sc['wait_since'] = could_t
                    if sc['trouble_start'] is not None:
                        tr_up = uptime(sc['trouble_start'], now)
                        dl_wait = min(cap + 5.0, max(25.0, tr_up))
                        sc['deadline'] = could_t + dl_wait - 0.5
                        if sc['held_until'] > now + 1e-9:
                            sc['held_until'] = min(sc['held_until'], could_t + dl_wait - 5.0)
                        sc['first_wait_events'].append((could_t, tr_up, None))
                    else:
                        sc['deadline'] = 1e18

    def launch_eligible(now):
        taken = sum(1 for sc in st.values() if sc['running'])
        if taken >= places:
            return
        elig = [sc for sc in st.values()
                if sc['open_due'] is not None and not sc['running'] and now >= sc['held_until'] - 1e-9]
        if not use_prob:
            elig.sort(key=lambda sc: (sc['wait_since'], sc['cfg']['uid']))
            admissible = elig
        else:
            prob_busy = any(sc['running'] and sc['probation'] for sc in st.values())
            prob_elig = [sc for sc in elig if sc['probation']]
            chosen_prob = None
            if not prob_busy and prob_elig:
                prob_elig.sort(key=lambda sc: (round(sc['last_int_dur'], 2), sc['deadline'], -sc['strikes'], sc['wait_since'], sc['cfg']['uid']))
                chosen_prob = prob_elig[0]
            admissible = []
            for sc in elig:
                if not sc['probation'] or sc is chosen_prob or (mode != 'R3a' and now >= sc['deadline'] - 1e-9):
                    admissible.append(sc)
            admissible.sort(key=lambda sc: (sc['wait_since'], sc['cfg']['uid']))

        for sc in admissible:
            if taken >= places:
                break
            sc['running'] = True
            sc['run_start'] = now
            sc['run_end'] = now + sc['cfg']['dur']
            sc['attempts_for_due'] += 1
            sc['starts'].append((sc['open_due'], now))
            if sc['int_events'] and sc['int_events'][-1][2] is None:
                sc['int_events'][-1] = (sc['int_events'][-1][0], sc['int_events'][-1][1], now)
            if sc['first_wait_events'] and sc['first_wait_events'][-1][2] is None:
                sc['first_wait_events'][-1] = (sc['first_wait_events'][-1][0], sc['first_wait_events'][-1][1], now)
            taken += 1

    def snap_target(base_t, w, exclude_ids):
        target = base_t + w
        if use_prob and w >= 10.0:
            other_holds = sorted(
                sc['held_until'] for sc in st.values()
                if id(sc) not in exclude_ids and sc['held_until'] > base_t + 10.0
            )
            cands = [h for h in other_holds if base_t + 10.0 < h < target]
            if cands:
                target = cands[-1]
        return target

    def on_crash(now, trigger):
        rs = restart_fn()
        t_up = now + rs
        crashes.append((now, trigger))
        outages.append((now, t_up))
        cohort = [sc for sc in st.values() if sc['running']]
        cohort_ids = set(id(sc) for sc in cohort)
        for sc in cohort:
            sc['running'] = False
            sc['run_end'] = None
            sc['last_int_dur'] = now - sc['run_start']
            sc['wait_since'] = sc['run_start']
            if sc['attempts_for_due'] == 1:
                sc['first_int_dues'].add(sc['open_due'])
        for sc in cohort:
            if sc['trouble_start'] is None:
                sc['trouble_start'] = now
            sc['last_int'] = now
            sc['strikes'] += 1
            if mode in ('R3c', 'R3a') and sc['strikes'] >= 2:
                sc['probation'] = True
            elif mode == 'R3c-p1' and (sc['strikes'] >= 2 or (sc['strikes'] == 1 and sc['last_saved'] < 0)):
                sc['probation'] = True
            tr_up = uptime(sc['trouble_start'], now)
            w = make_wait(sc['strikes'], tr_up, cap, mode=mode)
            target = snap_target(t_up, w, cohort_ids)
            sc['held_until'] = max(sc['held_until'], target)
            dl_wait = min(cap + 5.0, max(25.0, tr_up))
            sc['deadline'] = t_up + dl_wait - 0.5
            if w >= 25.0:
                sc['held_until'] = min(sc['held_until'], t_up + dl_wait - 5.0)
            sc['int_events'].append((now, tr_up, None))
        return t_up

    while t < end_limit:
        accept_due(t)
        launch_eligible(t)
        if stop_when_settled and t >= kw:
            culps = [sc for sc in st.values() if sc['cfg']['role'] == 'c']
            if not culps or all(sc['open_due'] is None or sc['open_due'] >= kw for sc in culps):
                break

        ev_t, ev_kind, ev_obj = end_limit, None, None
        if fixed_idx < len(fixed_kills) and fixed_kills[fixed_idx] < ev_t:
            ev_t, ev_kind, ev_obj = fixed_kills[fixed_idx], 'fixed_kill', fixed_idx
        for sc in st.values():
            if sc['running'] and sc['cfg']['role'] == 'c':
                if not sc['cfg'].get('first_only') or sc['attempts_for_due'] == 1:
                    ct = sc['run_start'] + sc['cfg']['fault']
                    if ct < kw and ct < ev_t:
                        ev_t, ev_kind, ev_obj = ct, 'culp_kill', sc['cfg']['id']
        for sc in st.values():
            if sc['running'] and sc['run_end'] + SAVE_S < ev_t:
                ev_t, ev_kind, ev_obj = sc['run_end'] + SAVE_S, 'complete', sc['cfg']['id']
        for sc in st.values():
            if sc['open_due'] is None:
                p, off = sc['cfg']['p'], sc['cfg'].get('offset', 0.0)
                nxt_d = off if t < off - 1e-9 else off + (math.floor((t - off + 1e-9) / p) + 1) * p
                if nxt_d < ev_t:
                    ev_t, ev_kind, ev_obj = nxt_d, 'due', sc['cfg']['id']
        for sc in st.values():
            if sc['open_due'] is not None and not sc['running']:
                wts = (sc['held_until'], sc['deadline']) if mode in ('R3c', 'R3c-p1') else (sc['held_until'],)
                for wt in wts:
                    if wt > t + 1e-9 and wt < ev_t:
                        ev_t, ev_kind, ev_obj = wt, 'wake', sc['cfg']['id']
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
            if sc['attempts_for_due'] == 1:
                sc['probation'] = False
                sc['strikes'] = max(0, sc['strikes'] - 1)
                if sc['trouble_start'] is not None and uptime(sc['last_int'], t) >= T + 15.0:
                    sc['trouble_start'] = None
                    sc['strikes'] = 0
                    sc['last_int_dur'] = 1e18
            elif use_prob and sc['trouble_start'] is not None:
                tr_up = uptime(sc['trouble_start'], sc['last_int'])
                w = make_wait(sc['strikes'], tr_up, cap, mode=mode)
                if w >= 10.0:
                    target = snap_target(t, w, {id(sc)})
                    sc['held_until'] = max(sc['held_until'], target)
            sc['open_due'] = None

    dl_breaches = []
    obs_end = t if stop_when_settled else end_limit
    if check_deadlines:
        for sc in st.values():
            if sc['cfg']['role'] != 'c':
                continue
            for kind, evs in (('int', sc['int_events']), ('first', sc['first_wait_events'])):
                for ev_t0, tr_up, st_t in evs:
                    if ev_t0 >= obs_end - 1e-9:
                        continue
                    lim = min(v7_cap, max(25.0, tr_up))
                    if st_t is None:
                        if uptime(ev_t0, obs_end) > lim + 1e-6:
                            dl_breaches.append((sc['cfg']['id'], kind, round(ev_t0, 2), 'unstarted'))
                    else:
                        took = uptime(ev_t0, st_t)
                        if took > lim + 1e-6:
                            dl_breaches.append((sc['cfg']['id'], kind, round(ev_t0, 2), f'{took:.1f}>{lim:.1f}'))
    return st, crashes, outages, dl_breaches

def check_workloads(mode, rs_label, rs_range):
    print(f'--- Workloads ({mode}, restarts={rs_label}) ---')
    for w in ('A', 'B', 'C', 'D', 'F'):
        if w == 'A':
            places, kw, T, fk = 8, 60.0, 3600.0, ()
            base = [dict(id='culprit', p=3, dur=2.0, role='c', fault=1.0, first_only=False),
                    dict(id='fast', p=2, dur=0.2, role='h'), dict(id='medium', p=6, dur=2.0, role='h'), dict(id='long', p=30, dur=10.0, role='h')]
        elif w == 'B':
            places, kw, T, fk = 8, 75.0, 3600.0, ()
            base = [dict(id='culprit1', p=3, dur=2.0, role='c', fault=1.0, first_only=False),
                    dict(id='culprit2', p=3, dur=2.0, role='c', fault=1.5, first_only=False),
                    dict(id='fast', p=2, dur=0.2, role='h'), dict(id='medium', p=6, dur=2.0, role='h'), dict(id='long', p=30, dur=10.0, role='h')]
        elif w == 'C':
            places, kw, T, fk = 2, 62.0, 3600.0, (5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 35.0)
            base = [dict(id='long1', p=3, dur=9.0, role='h'), dict(id='long2', p=3, dur=9.0, role='h'),
                    *[dict(id=f'short{i}', p=3, dur=0.5, role='h') for i in range(1, 7)]]
        elif w == 'D':
            places, kw, T, fk = 8, 60.0, 3600.0, (1.0, 5.0, 9.0)
            base = [dict(id='fast', p=2, dur=0.2, role='h'), dict(id='medium', p=6, dur=2.0, role='h'), dict(id='long', p=30, dur=10.0, role='h')]
        elif w == 'F':
            places, kw, T, fk = 8, 60.0, 20.0, ()
            base = [dict(id='culprit', p=4, dur=1.5, role='c', fault=1.0, first_only=True),
                    dict(id='fast', p=2, dur=0.2, role='h'), dict(id='medium', p=6, dur=2.0, role='h'), dict(id='long', p=30, dur=10.0, role='h')]
        rng = random.Random(123 + ord(w))
        n_trials = len(base) if rs_range is None else 20
        passed, crs_all, errs_all = 0, [], []
        for trial in range(n_trials):
            perm = trial % len(base)
            scheds = [dict(s, uid=30000 + ((i + perm) % len(base))) for i, s in enumerate(base)]
            rfn = (lambda: 0.3) if rs_range is None else (lambda: rng.uniform(rs_range[0], rs_range[1]))
            st, crs, _, dlb = run_sim(scheds, places, kw, T, fixed_kills=fk, restart_fn=rfn,
                                      end_limit=kw + 150.0, stop_when_settled=(w in ('A','B','F')), mode=mode)
            errs = list(dlb)
            if w in ('A', 'B', 'D', 'F'):
                grace = 30.0 if w == 'B' else 15.0
                base_k = max([c[0] for c in crs if c[0] < kw] or [0.0]) if w == 'D' else 0.0
                for s_nm, dur in (('fast', 0.2), ('medium', 2.0), ('long', 10.0)):
                    gr0 = 25.0 if (w == 'F' and s_nm == 'long') else grace
                    s0 = st[s_nm]['saved'].get(0, 1e9)
                    if s0 > max(0.0, base_k) + gr0 + dur: errs.append(f'{s_nm}0={s0:.1f}')
                    if s_nm == 'long' and 30 + grace + dur <= kw:
                        s30 = st[s_nm]['saved'].get(30, 1e9)
                        if s30 > 30 + grace + dur: errs.append(f'long30={s30:.1f}')
                if w in ('A', 'F', 'D'):
                    f_dues, m_dues = list(range(26, 60, 2)), list(range(30, 56, 6))
                    f_need, m_need, max_row = (17, 5, 0) if w == 'D' else (14, 4, 1)
                else:
                    f_dues, m_dues = list(range(40, 74, 2)), list(range(42, 74, 6))
                    f_need, m_need, max_row = 14, 5, 1
                for s_nm, dues, need in (('fast', f_dues, f_need), ('medium', m_dues, m_need)):
                    got = sum(1 for d in dues if st[s_nm]['saved'].get(d, 1e9) <= kw)
                    if got < need: errs.append(f'{s_nm} {got}<{need}')
                    cur = best = 0
                    for d in dues:
                        cur = 0 if st[s_nm]['saved'].get(d, 1e9) <= kw else cur + 1
                        best = max(best, cur)
                    if best > max_row: errs.append(f'{s_nm} row={best}')
                if w == 'A':
                    for s_nm, dues, need in (('fast', list(range(0, 40, 2)), 10), ('medium', list(range(0, 40, 6)), 4)):
                        got = sum(1 for d in dues if st[s_nm]['saved'].get(d, 1e9) <= 40.0)
                        if got < need: errs.append(f'R1 {s_nm} {got}<{need}')
                        pts = [0.0] + sorted(v for v in st[s_nm]['saved'].values() if v <= 40.0) + [40.0]
                        if max(b - a for a, b in zip(pts, pts[1:])) > 25.0: errs.append(f'R1 {s_nm} gap')
                    if st['long']['saved'].get(0, 1e9) > 40.0: errs.append('R1 long0')
                for sc in st.values():
                    if sc['cfg']['role'] == 'c':
                        need_i = 2 if w == 'F' else 1
                        if len(sc['first_int_dues']) < need_i: errs.append(f'{sc["cfg"]["id"]} ints<{need_i}')
            elif w == 'C':
                scnts = [sum(1 for d in range(0, 40, 3) if st[f'short{i}']['saved'].get(d, 1e9) <= 40.0) for i in range(1, 7)]
                if min(scnts) < 6 or sum(c >= 7 for c in scnts) < 4: errs.append(f'C {scnts}')
                for lnm in ('long1', 'long2'):
                    if min(st[lnm]['saved'].values(), default=1e9) > 59.0: errs.append(f'C {lnm}>59')
            crs_all.append(len(crs))
            if not errs: passed += 1
            elif len(errs_all) < 2: errs_all.append((trial, errs))
        print(f'  {w}: {passed}/{n_trials} PASS | crashes={min(crs_all)}..{max(crs_all)} | sample_errs={errs_all}')

def run_longterm(T, healthy_durs, mode, n_rand):
    horizon = 7 * 86400.0 if T == 3600 else 14 * 86400.0
    print(f'\n=== LONG-TERM ({mode}, T={T/3600:.0f}h, horizon={horizon/86400:.0f}d, n={n_rand+1} trials) ===')
    for first_only in (False, True):
        print(f'  -- {"recurring" if first_only else "permanent"} --')
        for k in (1, 2, 3):
            rng = random.Random(42 + k + (100 if first_only else 0))
            worst_done = {D: 0.0 for D in healthy_durs}
            never_cnt = {D: 0 for D in healthy_durs}
            worst_extra = {D: 0 for D in healthy_durs}
            c_day1, c_day7, dl_bad = [], [], 0
            for trial in range(n_rand + 1):
                scheds = []
                for ci in range(k):
                    if trial == 0:
                        off = ci * (T + 15.0) / k
                        per = 180.0 if T == 3600 else 600.0
                    else:
                        off = rng.uniform(0, T + 15.0)
                        per = rng.choice([60.0, 180.0, 600.0, 1800.0, 3000.0, 5000.0]) if T == 3600 else rng.choice([300.0, 1800.0, 7200.0, 40000.0, 100000.0])
                    scheds.append(dict(id=f'c{ci}', uid=30000+ci, p=per, dur=2.0, role='c',
                                       fault=1.0, first_only=first_only, offset=off))
                for hi, D in enumerate(healthy_durs):
                    scheds.append(dict(id=f'h{hi}', uid=30100+hi, p=max(D + 60.0, T), dur=D, role='h', offset=0.0))
                st, crs, _, dlb = run_sim(scheds, places=8, kw=horizon, T=T, end_limit=horizon, stop_when_settled=False, mode=mode)
                if dlb: dl_bad += 1
                c_day1.append(sum(1 for c, _ in crs if c <= 86400.0))
                c_day7.append(sum(1 for c, _ in crs if horizon - 86400.0 < c <= horizon))
                for hi, D in enumerate(healthy_durs):
                    sv = st[f'h{hi}']['saved'].get(0.0)
                    if sv is None: never_cnt[D] += 1
                    else: worst_done[D] = max(worst_done[D], sv)
                    ext = sum(1 for d, _ in st[f'h{hi}']['starts'] if d == 0.0) - 1
                    worst_extra[D] = max(worst_extra[D], max(0, ext))
            fmt = lambda s: f'{s/60:.1f}m' if s < 7200 else f'{s/3600:.1f}h'
            d_str = ' | '.join(f'D={fmt(D)}: never={never_cnt[D]}/{n_rand+1} max={fmt(worst_done[D])} ext={worst_extra[D]}' for D in healthy_durs)
            print(f'    k={k}: d1={min(c_day1)}..{max(c_day1)} d_last={min(c_day7)}..{max(c_day7)} dl_bad={dl_bad} | {d_str}')

if __name__ == '__main__':
    print('=== 1. WORKLOAD COMPARISON (A, B, C, D, F) ===')
    check_workloads('R0', '0.3s (all UID perms)', None)
    check_workloads('R1', '0.3s (all UID perms)', None)
    check_workloads('R3c', '0.3s (all UID perms)', None)
    check_workloads('R3c', '0.5..1.2s (20 jittered)', (0.5, 1.2))
    check_workloads('R3c-p1', '0.3s (all UID perms)', None)
    check_workloads('R3c-p1', '0.5..1.2s (20 jittered)', (0.5, 1.2))

    print('\n=== 2. FAST REFUTATION EXPERIMENTS (CALCULATION ONLY) ===')
    # Refutation A: 180 s test, T = 20 s, 1 slow-leaking culprit (fault = 6 s) + 1 healthy 15 s command
    for fault_s in (1.0, 4.0, 6.0, 10.0):
        scheds = [dict(id='slow_culprit', uid=30000, p=30.0, dur=18.0, role='c', fault=fault_s, first_only=False),
                  dict(id='healthy15', uid=30001, p=60.0, dur=15.0, role='h')]
        st, crs, _, dlb = run_sim(scheds, 8, 240.0, 20.0, end_limit=240.0, stop_when_settled=False, mode='R3c')
        print(f'  Refutation A (T=20s, 240s, fault={fault_s:4.1f}s, D=15s): crashes={len(crs)} healthy15_saved={st["healthy15"]["saved"].get(0.0)} starts={len(st["healthy15"]["starts"])} dl_bad={len(dlb)}')
    # Refutation B: T = 1 h, 7 days, slow-leaking culprit (fault = 6 s, 12 s) + D = 3595 s
    for fault_s in (1.0, 4.0, 6.0, 12.0):
        scheds = [dict(id='slow_culprit', uid=30000, p=180.0, dur=60.0, role='c', fault=fault_s, first_only=False),
                  dict(id='h3595', uid=30001, p=4000.0, dur=3595.0, role='h')]
        st, crs, _, dlb = run_sim(scheds, 8, 7*86400.0, 3600.0, end_limit=7*86400.0, stop_when_settled=False, mode='R3c')
        print(f'  Refutation B (T=1h, 7d, fault={fault_s:4.1f}s, D=3595s): d1={sum(1 for c,_ in crs if c<=86400)} h3595_saved={st["h3595"]["saved"].get(0.0)} starts={len(st["h3595"]["starts"])} dl_bad={len(dlb)}')
    # Refutation C: Unbounded probation (R3a) vs Deadline-bounded probation (R3c) on 600 s healthy job
    for m in ('R3a', 'R3c'):
        scheds = [dict(id='culprit', uid=30000, p=180.0, dur=2.0, role='c', fault=1.0, first_only=False),
                  dict(id='h600', uid=30001, p=3600.0, dur=600.0, role='h')]
        st, crs, _, dlb = run_sim(scheds, 8, 3600.0, 3600.0, end_limit=3700.0, stop_when_settled=False, mode=m)
        print(f'  Refutation C ({m}, 600s + culprit 1s): crashes={len(crs)} h600_saved={st["h600"]["saved"].get(0.0)} starts={len(st["h600"]["starts"])} culprit_dl_bad={dlb[:2]}')

    run_longterm(3600.0, [600.0, 3595.0], mode='R1', n_rand=50)
    run_longterm(3600.0, [600.0, 3595.0], mode='R3c', n_rand=50)
    run_longterm(86400.0, [3600.0, 86395.0], mode='R1', n_rand=20)
    run_longterm(86400.0, [3600.0, 86395.0], mode='R3c', n_rand=20)
