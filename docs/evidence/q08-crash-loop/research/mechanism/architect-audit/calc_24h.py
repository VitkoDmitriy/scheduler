#!/usr/bin/env python3
"""
Comprehensive calculations (zero containers) for Q08 Step 2:
1. Exact culprit deadline compliance + 100 jittered runs of Workloads A, B, B-alt, C, D, F for R3a & R3b
2. 24-hour and 7-day tables (T = 1 h and T = 24 h) for k = 1, 2, 3 culprits (permanent AND recurring),
   including worst-case evenly-spaced starts AND 200 random phase/period patterns,
   measuring: crashes/day1, crashes/day7, healthy command completion (10m, 59m55s / 23h59m55s),
   healthy extra attempts, and whether any healthy command ever fails to complete!
3. Refutation stress test: 600 s healthy job alongside culprit from t=0 (testing R3a vs R3b!).
"""
import math, random

SAVE_S = 0.03

def make_wait(s_n, trouble_elapsed, cap):
    if s_n <= 2:
        return 0.0
    raw = 5.0 * (2 ** (s_n - 3))
    lim = min(cap, max(25.0, trouble_elapsed))
    return min(raw, lim)

def run_sim(scheds, places, kw, T, fixed_kills=(), restart_fn=lambda: 0.3,
            mode='R3a', end_limit=None, stop_when_settled=True, check_deadlines=True):
    """
    mode:
      R3a: Single-suspect probation (probation=True on strikes>=2, cleared on clean 1st-attempt success)
           + backoff 0,0,5,10,20... capped at min(T+15, max(25, trouble))
           + cohort snap (when w >= 10s, snap earlier to existing held_until in (t_up+10, t_up+w))
      R3b: Same as R3a, EXCEPT probation yields once a waiting suspect reaches its own v7.1 deadline
           (never violates max(25, trouble) even next to a long wrongly-suspected command!)
    """
    st = {s['id']: dict(
        cfg=s, open_due=None, running=False, run_start=None, run_end=None,
        attempts_for_due=0, wait_since=0.0, last_saved=-1.0,
        trouble_start=None, last_int=None, strikes=0, held_until=0.0,
        probation=False, deadline=1e18,
        saved={}, starts=[], first_int_dues=set(),
        int_events=[],  # (crash_t, trouble_at_crash, next_start_t)
    ) for s in scheds}

    t = 0.0
    crashes = []
    outages = []  # (dn, up)
    cap = max(25.0, T + 10.0)
    fixed_idx = 0
    if end_limit is None:
        end_limit = kw + 150.0
    k_real = sum(1 for s in scheds if s['role'] == 'c')
    v7_cap = max(25.0, max(1, k_real) * (T + 15.0))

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
                if d > sc['last_saved'] - 1e-9 and d not in sc['saved']:
                    sc['open_due'] = d
                    sc['attempts_for_due'] = 0
                    sc['wait_since'] = max(d, sc['last_saved']) if sc['last_saved'] >= 0 else d

    def launch_eligible(now):
        taken = sum(1 for sc in st.values() if sc['running'])
        if taken >= places:
            return
        prob_busy = any(sc['running'] and sc['probation'] for sc in st.values())
        elig = [sc for sc in st.values()
                if sc['open_due'] is not None and not sc['running'] and now >= sc['held_until'] - 1e-9]
        elig.sort(key=lambda sc: (sc['wait_since'], sc['strikes'], sc['cfg']['uid']))
        for sc in elig:
            if taken >= places:
                break
            if sc['probation'] and prob_busy:
                if mode == 'R3b' and now >= sc['deadline'] - 1e-9:
                    pass  # yield probation to guarantee v7.1 deadline!
                else:
                    continue
            if sc['probation']:
                prob_busy = True
            sc['running'] = True
            sc['run_start'] = now
            sc['run_end'] = now + sc['cfg']['dur']
            sc['attempts_for_due'] += 1
            sc['starts'].append((sc['open_due'], now))
            if sc['int_events'] and sc['int_events'][-1][2] is None:
                sc['int_events'][-1] = (sc['int_events'][-1][0], sc['int_events'][-1][1], now)
            taken += 1

    def on_crash(now, trigger):
        rs = restart_fn()
        t_up = now + rs
        crashes.append((now, trigger))
        outages.append((now, t_up))
        cohort = [sc for sc in st.values() if sc['running']]
        for sc in cohort:
            sc['running'] = False
            sc['run_end'] = None
            sc['wait_since'] = sc['run_start']
            if sc['attempts_for_due'] == 1:
                sc['first_int_dues'].add(sc['open_due'])
        other_holds = sorted(
            sc['held_until'] for sc in st.values()
            if sc not in cohort and sc['held_until'] > t_up + 10.0
        )
        for sc in cohort:
            if sc['trouble_start'] is None:
                sc['trouble_start'] = now
            sc['last_int'] = now
            sc['strikes'] += 1
            if sc['strikes'] >= 2:
                sc['probation'] = True
            tr_up = uptime(sc['trouble_start'], now)
            w = make_wait(sc['strikes'], tr_up, cap)
            target = t_up + w
            if w >= 10.0 and other_holds:
                cand_h = next((h for h in other_holds if t_up + 10.0 < h < target), None)
                if cand_h is not None:
                    target = cand_h
            sc['held_until'] = max(sc['held_until'], target)
            # v7.1 individual deadline (for R3b yield and for deadline checking)
            dl_wait = min(v7_cap, max(25.0, tr_up))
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
                for wt in (sc['held_until'], sc['deadline'] if mode == 'R3b' else 1e18):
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
                if sc['trouble_start'] is not None and uptime(sc['last_int'], t) >= T + 15.0:
                    sc['trouble_start'] = None
                    sc['strikes'] = 0
            sc['open_due'] = None

    dl_breaches = []
    if check_deadlines:
        for sc in st.values():
            if sc['cfg']['role'] != 'c':
                continue
            for cr_t, tr_up, st_t in sc['int_events']:
                lim = min(v7_cap, max(25.0, tr_up))
                if st_t is None:
                    if uptime(cr_t, end_limit) > lim + 1e-6:
                        dl_breaches.append((sc['cfg']['id'], cr_t, 'unstarted'))
                else:
                    took = uptime(cr_t, st_t)
                    if took > lim + 1e-6:
                        dl_breaches.append((sc['cfg']['id'], cr_t, f'took={took:.2f} > {lim:.2f}'))
    return st, crashes, outages, dl_breaches

# --- 1. Test 24h & 7d tables for k=1,2,3 (permanent & recurring) for T=1h AND T=24h ---
def run_longterm(T, healthy_durs, mode='R3b', n_rand=50):
    print(f'\n================ LONG-TERM ({mode}, T={T}s = {T/3600:.0f}h) ================')
    horizon = 7 * 86400.0 if T == 3600 else 14 * 86400.0
    for first_only in (False, True):
        kind_s = 'recurring (1st fails, rec succeeds)' if first_only else 'permanent (never recovers)'
        print(f'\n-- {kind_s} --')
        for k in (1, 2, 3):
            # Test adversarial evenly-spaced starts + n_rand random starts/periods
            rng = random.Random(42 + k + (100 if first_only else 0))
            worst_done = {D: 0.0 for D in healthy_durs}
            never_cnt = {D: 0 for D in healthy_durs}
            worst_extra = {D: 0 for D in healthy_durs}
            c_day1, c_day7, dl_bad = [], [], 0
            for trial in range(n_rand + 1):
                scheds = []
                for ci in range(k):
                    if trial == 0:
                        # Adversarial evenly-spaced offsets across T+15!
                        off = ci * (T + 15.0) / k
                        per = 180.0 if T == 3600 else 600.0
                    else:
                        off = rng.uniform(0, T + 15.0)
                        per = rng.choice([60.0, 180.0, 600.0, 1800.0, 3000.0, 5000.0]) if T == 3600 else rng.choice([300.0, 1800.0, 7200.0, 40000.0, 60000.0])
                    scheds.append(dict(id=f'c{ci}', uid=30000+ci, p=per, dur=2.0, role='c',
                                       fault=1.0, first_only=first_only, offset=off))
                for hi, D in enumerate(healthy_durs):
                    scheds.append(dict(id=f'h{hi}', uid=30100+hi, p=max(D + 60.0, T), dur=D, role='h', offset=0.0))
                st, crashes, _, dlb = run_sim(
                    scheds, places=8, kw=horizon, T=T, mode=mode,
                    end_limit=horizon, stop_when_settled=False, check_deadlines=True)
                if dlb:
                    dl_bad += 1
                c_day1.append(sum(1 for c, _ in crashes if c <= 86400.0))
                c_day7.append(sum(1 for c, _ in crashes if horizon - 86400.0 < c <= horizon))
                for hi, D in enumerate(healthy_durs):
                    sv = st[f'h{hi}']['saved'].get(0.0)
                    if sv is None:
                        never_cnt[D] += 1
                    else:
                        worst_done[D] = max(worst_done[D], sv)
                    ext = sum(1 for d, _ in st[f'h{hi}']['starts'] if d == 0.0) - 1
                    worst_extra[D] = max(worst_extra[D], max(0, ext))
            fmt = lambda s: f'{s/60:.1f}m' if s < 7200 else f'{s/3600:.1f}h'
            d_str = ' | '.join(f'D={fmt(D)}: never={never_cnt[D]}/{n_rand+1} max={fmt(worst_done[D])} max_ext={worst_extra[D]}' for D in healthy_durs)
            print(f'  k={k}: d1={min(c_day1)}..{max(c_day1)} d_last={min(c_day7)}..{max(c_day7)} dl_bad={dl_bad} | {d_str}')

# --- 2. Test refutation scenario: 600 s healthy job alongside culprit from t=0 ---
print('=== REFUTATION TEST: 600s healthy job + culprit from t=0 (T=3600) ===')
for m in ('R3a', 'R3b'):
    scheds = [
        dict(id='culprit', uid=30000, p=180.0, dur=2.0, role='c', fault=1.0, first_only=False),
        dict(id='h600', uid=30001, p=3600.0, dur=600.0, role='h'),
    ]
    st, crs, _, dlb = run_sim(scheds, places=8, kw=3600.0, T=3600.0, mode=m, end_limit=3700.0, stop_when_settled=False)
    print(f'  {m}: crashes={len(crs)} h600_saved={st["h600"]["saved"].get(0.0)} h600_starts={len(st["h600"]["starts"])} culprit_dl_breaches={dlb[:3]}')

run_longterm(3600.0, [600.0, 3595.0], mode='R3b', n_rand=50)
run_longterm(86400.0, [3600.0, 86395.0], mode='R3b', n_rand=20)
