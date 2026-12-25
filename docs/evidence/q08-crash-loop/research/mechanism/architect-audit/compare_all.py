#!/usr/bin/env python3
"""
Head-to-head pure-Python comparison (ZERO containers) for Q08-architect-66:
  1. AR:       architect-review's "Common release time + one rotating exception + cadence tie-breaker"
  2. S1:       Simpler candidate: growing wait + only 1 schedule at a time with strikes >= 2,
               NO cohort snap, NO hold after recovery success, pure Q07 wait_since order.
  3. R3c:      architect-audit's paper candidate (from Q08-architect-audit-28)
  4. R3c-top:  R3c fix candidate for slow-restart Workload A: probation only gates schedules
               in the current top strike tier (strikes >= max_active_strikes)
  5. R3c-p1:   R3c fix candidate: enter probation at strike 1 if never saved

Conditions match calc_final.py exactly:
  - Workloads A, B, C, D, F with 0.3s restarts (all UID perms) AND 0.5..1.2s restarts (20 jittered)
  - Adversarial swapped-cadence Workload A-swap (culprit p=30s, medium p=6s, long p=10s every 30s)
  - Long-term T = 1 h (7 days, n = 51 trials incl. adversarial evenly-spaced, k = 1, 2, 3, permanent & recurring)
"""
import math, random

SAVE_S = 0.03

def make_wait(s_n, trouble_elapsed, cap):
    if s_n <= 2:
        return 0.0
    raw = 5.0 * (2 ** (s_n - 3))
    lim = min(cap, max(25.0, trouble_elapsed))
    return min(raw, lim)

# ============================================================================
# Simulator for R3c, S1, R3c-top, R3c-p1 (identical base to calc_final.py)
# ============================================================================
def run_r_sim(scheds, places, kw, T, fixed_kills=(), restart_fn=lambda: 0.3,
              end_limit=None, stop_when_settled=True, mode='R3c'):
    st = {s['id']: dict(
        cfg=s, open_due=None, running=False, run_start=None, run_end=None,
        last_int_dur=1e18, attempts_for_due=0, wait_since=0.0, last_saved=-1.0, last_due=-1.0,
        trouble_start=None, last_int=None, strikes=0, held_until=0.0,
        probation=False, deadline=1e18,
        saved={}, starts=[], first_int_dues=set(),
        int_events=[], first_wait_events=[],
    ) for s in scheds}

    t = 0.0
    crashes, outages = [], []
    cap = max(25.0, T + 10.0)
    fixed_idx = 0
    if end_limit is None:
        end_limit = kw + 150.0
    k_real = sum(1 for s in scheds if s['role'] == 'c')
    v7_cap = max(25.0, max(1, k_real) * (T + 15.0))

    def uptime(a, b):
        if b <= a: return 0.0
        ov = sum(max(0.0, min(b, u) - max(a, d)) for d, u in outages)
        return max(0.0, (b - a) - ov)

    def accept_due(now):
        for sc in st.values():
            if sc['open_due'] is None:
                p, off = sc['cfg']['p'], sc['cfg'].get('offset', 0.0)
                if now < off - 1e-9: continue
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

    def is_gated(sc):
        if not sc['probation']:
            return False
        if mode == 'R3c-top':
            max_s = max((x['strikes'] for x in st.values() if x['probation']), default=0)
            return sc['strikes'] >= max_s
        return True

    def launch_eligible(now):
        taken = sum(1 for sc in st.values() if sc['running'])
        if taken >= places: return
        elig = [sc for sc in st.values()
                if sc['open_due'] is not None and not sc['running'] and now >= sc['held_until'] - 1e-9]
        if mode == 'S1':
            # Pure S1: growing wait + only 1 schedule at a time with strikes >= 2 (no deadline yield, pure Q07 wait_since)
            prob_busy = any(sc['running'] and sc['probation'] for sc in st.values())
            elig.sort(key=lambda sc: (sc['wait_since'], sc['cfg']['uid']))
            admissible = []
            for sc in elig:
                if sc['probation']:
                    if prob_busy: continue
                    prob_busy = True
                admissible.append(sc)
        else:
            prob_busy = any(sc['running'] and is_gated(sc) for sc in st.values())
            prob_elig = [sc for sc in elig if is_gated(sc)]
            chosen_prob = None
            if not prob_busy and prob_elig:
                prob_elig.sort(key=lambda sc: (round(sc['last_int_dur'], 2), sc['deadline'], -sc['strikes'], sc['wait_since'], sc['cfg']['uid']))
                chosen_prob = prob_elig[0]
            admissible = []
            for sc in elig:
                if not is_gated(sc) or sc is chosen_prob or now >= sc['deadline'] - 1e-9:
                    admissible.append(sc)
            admissible.sort(key=lambda sc: (sc['wait_since'], sc['cfg']['uid']))

        for sc in admissible:
            if taken >= places: break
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
        if mode != 'S1' and w >= 10.0:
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
            if mode == 'R3c-p1':
                if sc['strikes'] >= 2 or (sc['strikes'] == 1 and sc['last_saved'] < 0):
                    sc['probation'] = True
            elif sc['strikes'] >= 2:
                sc['probation'] = True
            tr_up = uptime(sc['trouble_start'], now)
            w = make_wait(sc['strikes'], tr_up, cap)
            target = snap_target(t_up, w, cohort_ids)
            sc['held_until'] = max(sc['held_until'], target)
            dl_wait = min(cap + 5.0, max(25.0, tr_up))
            sc['deadline'] = t_up + dl_wait - 0.5
            if mode != 'S1' and w >= 25.0:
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
                wts = (sc['held_until'],) if mode == 'S1' else (sc['held_until'], sc['deadline'])
                for wt in wts:
                    if wt > t + 1e-9 and wt < ev_t:
                        ev_t, ev_kind, ev_obj = wt, 'wake', sc['cfg']['id']
        if ev_kind is None: break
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
                if mode != 'S1':
                    sc['strikes'] = max(0, sc['strikes'] - 1)
                if sc['trouble_start'] is not None and uptime(sc['last_int'], t) >= T + 15.0:
                    sc['trouble_start'] = None
                    sc['strikes'] = 0
                    sc['last_int_dur'] = 1e18
            elif mode != 'S1' and sc['trouble_start'] is not None:
                tr_up = uptime(sc['trouble_start'], sc['last_int'])
                w = make_wait(sc['strikes'], tr_up, cap)
                if w >= 10.0:
                    target = snap_target(t, w, {id(sc)})
                    sc['held_until'] = max(sc['held_until'], target)
            sc['open_due'] = None

    dl_breaches = check_dl(st, outages, v7_cap, t if stop_when_settled else end_limit)
    return st, crashes, outages, dl_breaches

# ============================================================================
# Simulator for AR (architect-review: Common Release Time + Rotating Exception)
# ============================================================================
def run_ar_sim(scheds, places, kw, T, fixed_kills=(), restart_fn=lambda: 0.3,
               end_limit=None, stop_when_settled=True):
    ordered_ids = [s['id'] for s in sorted(scheds, key=lambda s: s['uid'])]
    N = len(ordered_ids)
    st = {s['id']: dict(
        cfg=s, open_due=None, running=False, run_start=None, run_end=None,
        attempts_for_due=0, wait_since=0.0, last_saved=-1.0, last_due=-1.0,
        # AR state:
        first_noticed=None, int_count=0, marked=False, C=0,
        boot_rel_s=0, paid_hold=False, held_until=0.0,
        # Tracking:
        trouble_start=None, last_int=None,
        saved={}, starts=[], first_int_dues=set(),
        int_events=[], first_wait_events=[],
    ) for s in scheds}

    t = 0.0
    boot_origin = 0.0
    boot_is_release = False
    boot_exempt_id = None
    rot_phase = 0   # 0 = ordinary protected boot, 1 = exempt boot
    rot_cursor = 0
    fallback_active = False

    crashes, outages = [], []
    fixed_idx = 0
    if end_limit is None:
        end_limit = kw + 150.0
    k_real = sum(1 for s in scheds if s['role'] == 'c')
    v7_cap = max(25.0, max(1, k_real) * (T + 15.0))
    U = max(20.0, T + 12.0)

    def uptime(a, b):
        if b <= a: return 0.0
        ov = sum(max(0.0, min(b, u) - max(a, d)) for d, u in outages)
        return max(0.0, (b - a) - ov)

    def ar_W(sc):
        return max(20.0, min(U, sc['C'] - 3.0))

    def accept_due(now):
        for sc in st.values():
            if sc['open_due'] is None:
                p, off = sc['cfg']['p'], sc['cfg'].get('offset', 0.0)
                if now < off - 1e-9: continue
                d = off + math.floor((now - off + 1e-9) / p) * p
                if d > sc['last_due'] + 1e-9 and d not in sc['saved']:
                    sc['open_due'] = d
                    sc['last_due'] = d
                    sc['attempts_for_due'] = 0
                    could_t = max(d, sc['last_saved']) if sc['last_saved'] >= 0 else d
                    sc['wait_since'] = could_t
                    sc['paid_hold'] = False
                    # Rule 4: new due time becoming ready during boot's active gate owes the remainder
                    if not boot_is_release and sc['marked'] and sc['cfg']['id'] != boot_exempt_id:
                        gate_end = boot_origin + ar_W(sc)
                        if now < gate_end - 1e-9:
                            sc['held_until'] = gate_end
                            sc['paid_hold'] = True
                        else:
                            sc['held_until'] = 0.0
                    else:
                        sc['held_until'] = 0.0
                    if sc['trouble_start'] is not None:
                        tr_up = uptime(sc['trouble_start'], now)
                        sc['first_wait_events'].append((could_t, tr_up, None))

    def launch_eligible(now):
        taken = sum(1 for sc in st.values() if sc['running'])
        if taken >= places: return
        elig = [sc for sc in st.values()
                if sc['open_due'] is not None and not sc['running'] and now >= sc['held_until'] - 1e-9]
        elig.sort(key=lambda sc: (sc['wait_since'], sc['cfg']['uid']))
        for sc in elig:
            if taken >= places: break
            sc['running'] = True
            sc['run_start'] = now
            sc['run_end'] = now + sc['cfg']['dur']
            sc['boot_rel_s'] = int(math.floor(max(0.0, now - boot_origin)))
            sc['paid_hold'] = False  # cleared on release into new attempt (Rule 5)
            sc['attempts_for_due'] += 1
            sc['starts'].append((sc['open_due'], now))
            if sc['int_events'] and sc['int_events'][-1][2] is None:
                sc['int_events'][-1] = (sc['int_events'][-1][0], sc['int_events'][-1][1], now)
            if sc['first_wait_events'] and sc['first_wait_events'][-1][2] is None:
                sc['first_wait_events'][-1] = (sc['first_wait_events'][-1][0], sc['first_wait_events'][-1][1], now)
            taken += 1

    def on_crash(now, trigger):
        nonlocal boot_origin, boot_is_release, boot_exempt_id, rot_phase, rot_cursor, fallback_active
        rs = restart_fn()
        t_up = now + rs
        crashes.append((now, trigger))
        outages.append((now, t_up))
        boot_origin = t_up

        cohort = [sc for sc in st.values() if sc['running']]
        # Check Rule 5 BEFORE clearing: any outstanding work that already paid part of a hold?
        has_paid_debt = any(sc['open_due'] is not None and not sc['running'] and sc['paid_hold'] for sc in st.values())

        for sc in cohort:
            sc['running'] = False
            sc['run_end'] = None
            sc['wait_since'] = sc['run_start']
            if sc['attempts_for_due'] == 1:
                sc['first_int_dues'].add(sc['open_due'])
            # Rule 1: credit C only when there was already an interruption in the streak
            if sc['int_count'] >= 1:
                sc['C'] += max(0, sc['boot_rel_s'] - 15)
            sc['int_count'] += 1
            if sc['first_noticed'] is None:
                sc['first_noticed'] = t_up
            if sc['trouble_start'] is None:
                sc['trouble_start'] = now
            sc['last_int'] = now
            tr_up = uptime(sc['trouble_start'], now)
            sc['int_events'].append((now, tr_up, None))

        # Rule 3: cadence tie-breaker among repeatedly interrupted schedules of this crash cohort
        rep_cohort = [sc for sc in cohort if sc['int_count'] >= 2]
        if len(rep_cohort) >= 2:
            min_p = min(sc['cfg']['p'] for sc in rep_cohort)
            if any(sc['cfg']['p'] > min_p for sc in rep_cohort):
                for sc in rep_cohort:
                    if sc['cfg']['p'] == min_p:
                        sc['marked'] = True
        # Rule 3: 50 s fallback (measured at restart)
        for sc in cohort:
            if sc['int_count'] >= 2 and sc['first_noticed'] is not None and (t_up - sc['first_noticed']) >= 50.0:
                sc['marked'] = True
                fallback_active = True

        # Rule 5: if any outstanding obligation already paid part of a wait -> release boot!
        if has_paid_debt:
            boot_is_release = True
            boot_exempt_id = None
            for sc in st.values():
                sc['held_until'] = 0.0
                sc['paid_hold'] = False
            return t_up

        boot_is_release = False
        boot_exempt_id = None
        # Rule 6: once 50 s fallback applies, alternate ordinary protected boots & exempt boots
        if fallback_active and any(sc['marked'] for sc in st.values()):
            if rot_phase == 1:
                boot_exempt_id = ordered_ids[rot_cursor]
                rot_cursor = (rot_cursor + 1) % N
            rot_phase = 1 - rot_phase

        # Rule 2 & 4: set holds from common origin t_up
        for sc in st.values():
            if sc['open_due'] is not None:
                if sc['marked'] and sc['cfg']['id'] != boot_exempt_id:
                    sc['held_until'] = boot_origin + ar_W(sc)
                    sc['paid_hold'] = True
                elif sc in cohort:
                    # 0.30 s control reserve for interrupted starts (Rule 2)
                    sc['held_until'] = boot_origin + 0.30
                    sc['paid_hold'] = False
                else:
                    sc['held_until'] = 0.0
            else:
                sc['held_until'] = 0.0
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
            if sc['open_due'] is not None and not sc['running'] and sc['held_until'] > t + 1e-9 and sc['held_until'] < ev_t:
                ev_t, ev_kind, ev_obj = sc['held_until'], 'wake', sc['cfg']['id']
        if ev_kind is None: break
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
                # Rule 1: clean first-attempt success resets policy credit & mark early
                sc['first_noticed'] = None
                sc['int_count'] = 0
                sc['marked'] = False
                sc['C'] = 0
                if sc['trouble_start'] is not None and uptime(sc['last_int'], t) >= T + 15.0:
                    sc['trouble_start'] = None
            sc['open_due'] = None

    dl_breaches = check_dl(st, outages, v7_cap, t if stop_when_settled else end_limit)
    return st, crashes, outages, dl_breaches

def check_dl(st, outages, v7_cap, obs_end):
    def uptime(a, b):
        if b <= a: return 0.0
        ov = sum(max(0.0, min(b, u) - max(a, d)) for d, u in outages)
        return max(0.0, (b - a) - ov)
    dl_breaches = []
    for sc in st.values():
        if sc['cfg']['role'] != 'c': continue
        for kind, evs in (('int', sc['int_events']), ('first', sc['first_wait_events'])):
            for ev_t0, tr_up, st_t in evs:
                if ev_t0 >= obs_end - 1e-9: continue
                lim = min(v7_cap, max(25.0, tr_up))
                if st_t is None:
                    if uptime(ev_t0, obs_end) > lim + 1e-6:
                        dl_breaches.append((sc['cfg']['id'], kind, round(ev_t0, 2), 'unstarted'))
                else:
                    took = uptime(ev_t0, st_t)
                    if took > lim + 1e-6:
                        dl_breaches.append((sc['cfg']['id'], kind, round(ev_t0, 2), f'{took:.1f}>{lim:.1f}'))
    return dl_breaches

def eval_workloads(label, runner, rs_label, rs_range):
    print(f'--- {label} (restarts={rs_label}) ---')
    for w in ('A', 'B', 'C', 'D', 'F', 'A-swap'):
        if w == 'A':
            places, kw, T, fk = 8, 60.0, 3600.0, ()
            base = [dict(id='culprit', p=3, dur=2.0, role='c', fault=1.0, first_only=False),
                    dict(id='fast', p=2, dur=0.2, role='h'), dict(id='medium', p=6, dur=2.0, role='h'), dict(id='long', p=30, dur=10.0, role='h')]
        elif w == 'A-swap':
            # Same as A except culprit has p=30s (slower cadence than medium p=6s!)
            places, kw, T, fk = 8, 60.0, 3600.0, ()
            base = [dict(id='culprit', p=30, dur=2.0, role='c', fault=1.0, first_only=False),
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
        rng = random.Random(123 + ord(w[0]))
        n_trials = len(base) if rs_range is None else 20
        passed, crs_all, errs_all, ext_m_all, ext_l_all = 0, [], [], [], []
        for trial in range(n_trials):
            perm = trial % len(base)
            scheds = [dict(s, uid=30000 + ((i + perm) % len(base))) for i, s in enumerate(base)]
            rfn = (lambda: 0.3) if rs_range is None else (lambda: rng.uniform(rs_range[0], rs_range[1]))
            st, crs, _, dlb = runner(scheds, places, kw, T, fixed_kills=fk, restart_fn=rfn,
                                     end_limit=kw + 150.0, stop_when_settled=(w in ('A','A-swap','B','F')))
            errs = list(dlb)
            if w in ('A', 'A-swap', 'B', 'D', 'F'):
                grace = 30.0 if w == 'B' else 15.0
                base_k = max([c[0] for c in crs if c[0] < kw] or [0.0]) if w == 'D' else 0.0
                for s_nm, dur in (('fast', 0.2), ('medium', 2.0), ('long', 10.0)):
                    gr0 = 25.0 if (w == 'F' and s_nm == 'long') else grace
                    s0 = st[s_nm]['saved'].get(0, 1e9)
                    if s0 > max(0.0, base_k) + gr0 + dur: errs.append(f'{s_nm}0={s0:.1f}')
                    if s_nm == 'long' and 30 + grace + dur <= kw:
                        s30 = st[s_nm]['saved'].get(30, 1e9)
                        if s30 > 30 + grace + dur: errs.append(f'long30={s30:.1f}')
                if w in ('A', 'A-swap', 'F', 'D'):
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
                if w in ('A', 'A-swap'):
                    for s_nm, dues, need in (('fast', list(range(0, 40, 2)), 10), ('medium', list(range(0, 40, 6)), 4)):
                        got = sum(1 for d in dues if st[s_nm]['saved'].get(d, 1e9) <= 40.0)
                        if got < need: errs.append(f'R1 {s_nm} {got}<{need}')
                        pts = [0.0] + sorted(v for v in st[s_nm]['saved'].values() if v <= 40.0) + [40.0]
                        if max(b - a for a, b in zip(pts, pts[1:])) > 25.0: errs.append(f'R1 {s_nm} gap')
                    if st['long']['saved'].get(0, 1e9) > 40.0: errs.append('R1 long0')
                for sc in st.values():
                    if sc['cfg']['role'] != 'c': continue
                    need_i = 2 if w == 'F' else 1
                    if len(sc['first_int_dues']) < need_i: errs.append(f'{sc["cfg"]["id"]} ints<{need_i}')
                ext_m_all.append(len(st['medium']['starts']) - len({d for d, _ in st['medium']['starts']}))
                ext_l_all.append(len(st['long']['starts']) - len({d for d, _ in st['long']['starts']}))
            elif w == 'C':
                scnts = [sum(1 for d in range(0, 40, 3) if st[f'short{i}']['saved'].get(d, 1e9) <= 40.0) for i in range(1, 7)]
                if min(scnts) < 6 or sum(c >= 7 for c in scnts) < 4: errs.append(f'C {scnts}')
                for lnm in ('long1', 'long2'):
                    if min(st[lnm]['saved'].values(), default=1e9) > 59.0: errs.append(f'C {lnm}>59')
            crs_all.append(len(crs))
            if not errs: passed += 1
            elif len(errs_all) < 2: errs_all.append((trial, errs))
        ex_s = f' med_ext={min(ext_m_all)}..{max(ext_m_all)} long_ext={min(ext_l_all)}..{max(ext_l_all)}' if ext_m_all else ''
        print(f'  {w:6s}: {passed:2d}/{n_trials:2d} PASS | cr={min(crs_all)}..{max(crs_all)}{ex_s} | errs={errs_all}')

def eval_longterm_1h(label, runner, n_rand=50):
    T = 3600.0
    horizon = 7 * 86400.0
    healthy_durs = [600.0, 3595.0]
    print(f'\n=== LONG-TERM 1h ({label}, 7d, n={n_rand+1} trials) ===')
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
                        per = 180.0
                    else:
                        off = rng.uniform(0, T + 15.0)
                        per = rng.choice([60.0, 180.0, 600.0, 1800.0, 3000.0, 5000.0])
                    scheds.append(dict(id=f'c{ci}', uid=30000+ci, p=per, dur=2.0, role='c',
                                       fault=1.0, first_only=first_only, offset=off))
                for hi, D in enumerate(healthy_durs):
                    scheds.append(dict(id=f'h{hi}', uid=30100+hi, p=max(D + 60.0, T), dur=D, role='h', offset=0.0))
                st, crs, _, dlb = runner(scheds, 8, horizon, T, end_limit=horizon, stop_when_settled=False)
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
            print(f'    k={k}: d1={min(c_day1)}..{max(c_day1)} d7={min(c_day7)}..{max(c_day7)} dl_bad={dl_bad} | {d_str}')

if __name__ == '__main__':
    runners = [
        ('AR',      run_ar_sim),
        ('S1',      lambda *a, **kw: run_r_sim(*a, mode='S1', **kw)),
        ('R3c',     lambda *a, **kw: run_r_sim(*a, mode='R3c', **kw)),
        ('R3c-top', lambda *a, **kw: run_r_sim(*a, mode='R3c-top', **kw)),
        ('R3c-p1',  lambda *a, **kw: run_r_sim(*a, mode='R3c-p1', **kw)),
    ]
    print('================ 1. WORKLOADS (A, B, C, D, F + A-swap) ================')
    for lbl, fn in runners:
        eval_workloads(lbl, fn, '0.3s (all UID perms)', None)
        eval_workloads(lbl, fn, '0.5..1.2s (20 jittered)', (0.5, 1.2))
    print('\n================ 2. LONG-TERM 1h (7d, n=51) ================')
    for lbl, fn in runners[:4]:
        eval_longterm_1h(lbl, fn, n_rand=50)
    print('\n================ 3. REFUTATION: 600s + culprit & 6s slow-leak + h3595 ================')
    for lbl, fn in runners[:4]:
        s600 = [dict(id='culprit', uid=30000, p=180.0, dur=2.0, role='c', fault=1.0, first_only=False),
                dict(id='h600', uid=30001, p=3600.0, dur=600.0, role='h')]
        st, crs, _, dlb = fn(s600, 8, 3600.0, 3600.0, end_limit=3700.0, stop_when_settled=False)
        print(f'  {lbl:7s} 600s+1s: cr={len(crs):2d} h600={st["h600"]["saved"].get(0.0)} starts={len(st["h600"]["starts"])} dl_bad={dlb[:2]}')
        s6s = [dict(id='culprit', uid=30000, p=180.0, dur=60.0, role='c', fault=6.0, first_only=False),
               dict(id='h3595', uid=30001, p=4000.0, dur=3595.0, role='h')]
        st, crs, _, dlb = fn(s6s, 8, 7*86400.0, 3600.0, end_limit=7*86400.0, stop_when_settled=False)
        print(f'  {lbl:7s} h3595+6s: d1={sum(1 for c,_ in crs if c<=86400):3d} h3595={st["h3595"]["saved"].get(0.0)} starts={len(st["h3595"]["starts"])} dl_bad={len(dlb)}')
