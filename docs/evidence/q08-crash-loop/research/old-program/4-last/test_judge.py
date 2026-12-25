#!/usr/bin/env python3
"""
Instant unit tests for v7 judge.py covering:
- All 8 v6 gaps
- >= 2 fresh histories per rule behind the 19 + 5 = 24 review histories
- Workload F, schedule-level trouble, upper cap max(25s, k*(T+15s)),
  end-of-trouble reset, delayed first-start bound, and >= 2 interrupted due times in F.
No Docker required; runs in < 0.2 s.
"""
import copy, sys
from judge import judge, iso_utc

A = 1700000000  # fixed synthetic anchor epoch (s)

def make_base_A(kills=None, outages=None):
    """Minimal passing v7 Workload A history (crashes at 1, 4, 19, 44; culprit due=0 finishes at 82)."""
    rec = {
        'kind': 'A', 'anchor': A, 'window_end': 85.0,
        'kills': kills if kills is not None else [[1.0, 0], [4.0, 0], [19.0, 0], [44.0, 0]],
        'extra_kill_ts': [],
        'outages': outages if outages is not None else [[1.0, 1.5, False], [4.0, 4.5, False], [19.0, 19.5, False], [44.0, 44.5, False]],
        'history': {}, 'ledger': {}, 'brackets': {}, 'e_stats': None,
    }
    def add_line_s(sched, due_s, t_rel, key_override=None, iso_override=None):
        due_ms = int((A + due_s) * 1000)
        iso = iso_override or iso_utc(due_ms)
        key = key_override or f'{sched}/{iso}'
        rec['ledger'].setdefault(sched, []).append(['S', str(due_ms), str(int((A + t_rel) * 1000)), key, iso])
    def add_line_e(sched, due_s, t_rel, code='0'):
        due_ms = int((A + due_s) * 1000)
        rec['ledger'].setdefault(sched, []).append(['E', str(due_ms), str(int((A + t_rel) * 1000)), code])

    for ts in [0.04, 3.0, 18.0, 43.0]:
        add_line_s('culprit', 0, ts)
    add_line_s('culprit', 0, 80.0)
    add_line_e('culprit', 0, 82.0)
    rec['brackets']['culprit:0'] = [82.05, 82.15]
    rec['history']['culprit'] = {
        'state': 'active',
        'occurrences': [{'due': A * 1000, 'state': 'success', 'reason': None}],
        'attempts': [{'due': A * 1000, 'state': 'interrupted', 'begun': int((A + ts - 0.01) * 1000)} for ts in [0.04, 3.0, 18.0, 43.0]]
                    + [{'due': A * 1000, 'state': 'success', 'begun': int((A + 79.99) * 1000)}],
        'gaps': [{'first': (A + 3) * 1000, 'last': (A + 78) * 1000, 'why': 'newer, the one before was unfinished'}],
        'awaiting': [],
    }
    for name, p_s, dur_s in [('fast', 2, 0.2), ('medium', 6, 2.0), ('long', 30, 10.0)]:
        occs, atts = [], []
        for d_ in range(0, 60, p_s):
            t_start = d_ + (5.0 if d_ == 0 and name != 'fast' else 1.2 if name == 'medium' and d_ == 6 else 0.05)
            dm = (A + d_) * 1000
            for ko, ku, _ in rec['outages']:
                if t_start < ko < t_start + dur_s:
                    add_line_s(name, d_, t_start)
                    atts.append({'due': dm, 'state': 'interrupted', 'begun': int((A + t_start - 0.01) * 1000)})
                    t_start = ku + 0.05
            t_end = t_start + dur_s
            add_line_s(name, d_, t_start)
            add_line_e(name, d_, t_end)
            rec['brackets'][f'{name}:{d_}'] = [t_end + 0.02, t_end + 0.12]
            occs.append({'due': dm, 'state': 'success', 'reason': None})
            atts.append({'due': dm, 'state': 'success', 'begun': int((A + t_start - 0.01) * 1000)})
        rec['history'][name] = {'state': 'active', 'occurrences': occs, 'attempts': atts, 'gaps': [], 'awaiting': []}
    return rec

def make_base_E(kind='E-pause-down'):
    is_del = '-delete-' in kind
    is_lost = kind.endswith('-lost')
    rec = {
        'kind': kind, 'anchor': A, 'window_end': 40.0,
        'kills': [[1.4, 0]], 'extra_kill_ts': [], 'outages': [[1.4, 2.0, False]],
        'history': {
            'culprit': {
                'state': 'deleted' if is_del else 'paused',
                'occurrences': [{'due': A * 1000, 'state': 'unknown' if is_del else 'open', 'reason': 'deleted' if is_del else None}],
                'attempts': [{'due': A * 1000, 'state': 'interrupted', 'begun': int((A + 0.04) * 1000)}],
                'gaps': [], 'awaiting': [],
            },
        },
        'ledger': {
            'culprit': [['S', str(A * 1000), str(int((A + 0.05) * 1000)), f'culprit/{iso_utc(A*1000)}', iso_utc(A * 1000)]],
        },
        'brackets': {},
        'e_stats': {
            'action': 'delete' if is_del else 'pause',
            'variant': 'lost-reply' if is_lost else 'while-down',
            'confirmed_at_s': 2.1, 'confirm_latency_s': 0.65,
            'first_attempt_failed': True,
            'killed_on_reply': is_lost,
            'errors_before_confirm': ['RemoteDisconnected:closed'] if is_lost else ['down:no-port'],
        },
    }
    for name, p_s, dur_s in [('fast', 2, 0.2), ('medium', 6, 2.0), ('long', 30, 10.0)]:
        occs, atts, led = [], [], []
        for d_ in range(0, 40, p_s):
            t_start = d_ + (2.05 if d_ == 0 and name != 'fast' else 0.05)
            t_end = t_start + dur_s
            dm = (A + d_) * 1000; iso = iso_utc(dm)
            led.append(['S', str(dm), str(int((A + t_start) * 1000)), f'{name}/{iso}', iso])
            if t_end <= 40.0:
                led.append(['E', str(dm), str(int((A + t_end) * 1000)), '0'])
                rec['brackets'][f'{name}:{d_}'] = [t_end + 0.02, t_end + 0.12]
                occs.append({'due': dm, 'state': 'success', 'reason': None})
                atts.append({'due': dm, 'state': 'success', 'begun': int((A + t_start - 0.01) * 1000)})
            else:
                occs.append({'due': dm, 'state': 'open', 'reason': None})
                atts.append({'due': dm, 'state': 'running', 'begun': int((A + t_start - 0.01) * 1000)})
        rec['history'][name] = {'state': 'active', 'occurrences': occs, 'attempts': atts, 'gaps': [], 'awaiting': []}
        rec['ledger'][name] = led
    return rec

tests = []
def check(name, res, expect_status, expect_substr=None):
    ok = (res['status'] == expect_status)
    if expect_substr:
        if expect_status == 'INCONCLUSIVE':
            ok &= any(expect_substr in m for m in res['inconclusive'])
        else:
            flat = res['restart_failures'] + res['healthy_failures'] + res['culprit_spacing_failures'] + res['culprit_identity_failures'] + res['e_failures']
            ok &= any(expect_substr in m for m in flat)
    tests.append((name, ok, res))
    if not ok:
        print(f'FAIL {name} (want {expect_status}, substr={expect_substr!r}): {res}', file=sys.stderr)

# === Baseline pass ===
check('baseline-A-pass', judge(make_base_A()), 'PASS')
check('baseline-E-pause-down-pass', judge(make_base_E('E-pause-down')), 'PASS')
check('baseline-E-delete-lost-pass', judge(make_base_E('E-delete-lost')), 'PASS')

# === Original 8 v6 gaps ===
r = make_base_A(); r['outages'][0] = [1.0, 17.0, True]
check('gap1-restart-gt-15s-fail', judge(r), 'FAIL', '> 15s')

r = make_base_A(
    kills=[[1.0, 0], [21.0, 0], [41.0, 0], [59.0, 0]],
    outages=[[1.0, 2.0, False], [21.0, 22.0, False], [41.0, 42.0, False], [59.0, 60.0, False]],
)
r['window_end'] = 115.0
r['ledger']['culprit'] = [['S', str(A*1000), str(int((A+t)*1000)), f'culprit/{iso_utc(A*1000)}', iso_utc(A*1000)] for t in [0.04, 20.0, 40.0, 58.0, 110.0]] + [['E', str(A*1000), str(int((A+112.0)*1000)), '0']]
r['history']['culprit']['attempts'] = [{'due': A*1000, 'state': 'interrupted', 'begun': int((A+t-0.01)*1000)} for t in [0.04, 20.0, 40.0, 58.0]] + [{'due': A*1000, 'state': 'success', 'begun': int((A+109.99)*1000)}]
r['brackets']['culprit:0'] = [112.05, 112.15]
check('gap2-late-deadline-115s-pass', judge(r), 'PASS')
r2 = copy.deepcopy(r); r2['window_end'] = 116.0; r2['ledger']['culprit'] = r2['ledger']['culprit'][:-2]; r2['history']['culprit']['attempts'].pop(); r2['history']['culprit']['occurrences'][0]['state'] = 'open'; del r2['brackets']['culprit:0']
check('gap2-late-deadline-115s-fail', judge(r2), 'FAIL', 'no next start')

r = make_base_A(); d63 = (A + 63) * 1000
r['window_end'] = 170.0
r['kills'].append([84.0, 63]); r['outages'].append([84.0, 84.5, False])
r['history']['culprit']['occurrences'].append({'due': d63, 'state': 'open', 'reason': None})
r['history']['culprit']['attempts'].append({'due': d63, 'state': 'interrupted', 'begun': (A + 83) * 1000})
r['ledger']['culprit'].append(['S', str(d63), str(int((A + 83.0) * 1000)), f'culprit/{iso_utc(d63)}', iso_utc(d63)])
check('gap3-second-occ-no-retry-fail', judge(r), 'FAIL', 'culprit due=63 crash#5')

r = make_base_A(); r['history']['culprit']['gaps'] = []
check('gap4-culprit-dropped-due3-fail', judge(r), 'FAIL', 'Q02-R1#6 culprit due=3')
r = make_base_A()
r['history']['medium']['occurrences'] = [o for o in r['history']['medium']['occurrences'] if o['due'] != (A + 6) * 1000]
r['history']['medium']['attempts'] = [a for a in r['history']['medium']['attempts'] if a['due'] != (A + 6) * 1000]
r['ledger']['medium'] = [l for l in r['ledger']['medium'] if int(l[1]) != (A + 6) * 1000]
del r['brackets']['medium:6']
r['history']['medium']['occurrences'][0]['state'] = 'open'
check('gap4-open-occ-without-awaiting-fail', judge(r), 'FAIL', 'Q02-R1#6 medium due=6')

r = make_base_A(); r['ledger']['fast'][0][4] = '1999-01-01T00:00:00.000Z'
check('gap5-healthy-wrong-due-time-fail', judge(r), 'FAIL', 'wrong key/due_time')
r = make_base_A(); d0 = A * 1000
r['ledger']['medium'].append(['S', str(d0), str(int((A + 10.0) * 1000)), f'medium/{iso_utc(d0)}', iso_utc(d0)])
check('gap5-healthy-repeat-after-save-fail', judge(r), 'FAIL', 'medium due=0 repeated')
r = make_base_A(); d42 = (A + 42) * 1000
r['ledger']['medium'] = [l for l in r['ledger']['medium'] if int(l[1]) != d42]
r['ledger']['medium'].extend([
    ['S', str(d42), str(int((A + 42.02) * 1000)), f'medium/{iso_utc(d42)}', iso_utc(d42)],
    ['E', str(d42), str(int((A + 43.90) * 1000)), '0'],
    ['S', str(d42), str(int((A + 44.45) * 1000)), f'medium/{iso_utc(d42)}', iso_utc(d42)],
    ['E', str(d42), str(int((A + 46.45) * 1000)), '0'],
])
r['history']['medium']['attempts'] = [a for a in r['history']['medium']['attempts'] if a['due'] != d42] + [
    {'due': d42, 'state': 'interrupted', 'begun': int((A + 42.01) * 1000)},
    {'due': d42, 'state': 'success', 'begun': int((A + 44.44) * 1000)},
]
r['brackets']['medium:42'] = [46.50, 46.60]
check('gap5-legal-q02-recovery-after-E-before-save-pass', judge(r), 'PASS')

r = make_base_A(); d0 = A * 1000
r['kills'].append([8.0, 0]); r['outages'].append([8.0, 8.2, False])
r['ledger']['medium'].append(['S', str(d0), str(int((A + 9.0) * 1000)), f'medium/{iso_utc(d0)}', iso_utc(d0)])
check('gap5-repeat-after-save-with-kill-fail', judge(r), 'FAIL', 'repeated@9.00s after saved')

r = make_base_A()
r['ledger']['medium'].append(['S', str((A + 12) * 1000), str(int((A + 12.5) * 1000)), f'medium/{iso_utc((A+12)*1000)}', iso_utc((A + 12) * 1000)])
check('gap5-healthy-overlap-fail', judge(r), 'FAIL', 'medium overlap')

r = make_base_A(); d81 = (A + 81) * 1000
r['extra_kill_ts'] = [83.5]
r['history']['culprit']['occurrences'].append({'due': d81, 'state': 'open', 'reason': None})
r['history']['culprit']['attempts'].extend([
    {'due': d81, 'state': 'interrupted', 'begun': int((A + 82.19) * 1000)},
    {'due': d81, 'state': 'running', 'begun': int((A + 83.99) * 1000)},
])
r['ledger']['culprit'].extend([
    ['S', str(d81), str(int((A + 82.2) * 1000)), f'culprit/{iso_utc(d81)}', iso_utc(d81)],
    ['S', str(d81), str(int((A + 84.0) * 1000)), f'culprit/{iso_utc(d81)}', iso_utc(d81)],
])
check('gap5-final-durability-kill-not-overlap-pass', judge(r), 'PASS')

r = make_base_A(); r['brackets']['culprit:0'] = [84.9, 85.1]
check('gap6-culprit-5s-inconclusive', judge(r), 'INCONCLUSIVE', 'straddle 5s limit')
r = make_base_A(); r['brackets']['culprit:0'] = [85.1, 85.2]
check('gap6-culprit-5s-definite-fail', judge(r), 'FAIL', 'saved >5s after launch')
r = make_base_A(); d48 = (A + 48) * 1000
r['brackets']['medium:54'] = [59.9, 60.1]
r['history']['medium']['occurrences'] = [o for o in r['history']['medium']['occurrences'] if o['due'] != d48]
r['history']['medium']['attempts'] = [a for a in r['history']['medium']['attempts'] if a['due'] != d48]
r['history']['medium']['gaps'].append({'first': d48, 'last': d48, 'why': 'newer, earlier unfinished'})
r['ledger']['medium'] = [l for l in r['ledger']['medium'] if int(l[1]) != d48]
del r['brackets']['medium:48']
check('gap6-steady-count-inconclusive', judge(r), 'INCONCLUSIVE', 'steady count bracket')
r = make_base_A(); r['brackets']['culprit:0'] = [84.9, 85.1]; r['outages'][0] = [1.0, 17.0, True]
check('gap6-clear-fail-stays-fail', judge(r), 'FAIL', '> 15s')

r = make_base_E(); r['window_end'] = 26.0
check('gap7-e-short-window-fail', judge(r), 'FAIL', 'observed only 26.0s < 40s')

r = make_base_E()
r['history']['culprit']['attempts'].append({'due': A * 1000, 'state': 'running', 'begun': int((A + 2.0) * 1000)})
r['ledger']['culprit'].append(['S', str(A * 1000), str(int((A + 2.5) * 1000)), f'culprit/{iso_utc(A*1000)}', iso_utc(A * 1000)])
check('gap8-e-unclear-order', judge(r), 'INCONCLUSIVE', 'unclear launch order')
r = make_base_E()
r['ledger']['culprit'].append(['S', str(A * 1000), str(int((A + 2.5) * 1000)), f'culprit/{iso_utc(A*1000)}', iso_utc(A * 1000)])
check('gap8-e-unrecorded-late-launch-fail', judge(r), 'FAIL', 'unrecorded launch after confirmation')
r = make_base_E(); r['history']['culprit']['attempts'].append({'due': A * 1000, 'state': 'running', 'begun': int((A + 2.5) * 1000)})
check('gap8-e-late-begun-fail', judge(r), 'FAIL', 'launches after confirmation')

# === Rules 1-7 (from 19 review histories) ===
r = make_base_A(); bad_ms = (A + 10) * 1000 + 1; bad_iso = iso_utc(bad_ms)
for l in r['ledger']['fast']:
    if int(l[1]) == (A + 10) * 1000:
        l[1] = str(bad_ms)
        if l[0] == 'S': l[3:] = [f'fast/{bad_iso}', bad_iso]
for obj in r['history']['fast']['occurrences'] + r['history']['fast']['attempts']:
    if obj['due'] == (A + 10) * 1000: obj['due'] = bad_ms
check('r1-healthy-shifted-1ms-fail', judge(r), 'FAIL', 'off-grid')

r = make_base_A(); d3 = (A + 3) * 1000
r['ledger']['culprit'].append(['S', str(d3), str(int((A + 83.0) * 1000)), f'culprit/{iso_utc(d3)}', iso_utc(d3)])
check('r1-culprit-unaccepted-on-grid-fail', judge(r), 'FAIL', 'unaccepted due_ms')

r = make_base_A(); d0 = A * 1000
r['ledger']['medium'].insert(0, ['S', str(d0), str(int((A + 0.05) * 1000)), f'medium/{iso_utc(d0)}', iso_utc(d0)])
check('r2-healthy-lost-interruption-fail', judge(r), 'FAIL', 'no matching attempt')

r = make_base_A(); d4 = (A + 4) * 1000
r['ledger']['fast'].append(['E', str(d4), str(int((A + 4.30) * 1000)), '0'])
check('r2-extra-orphan-E-fail', judge(r), 'FAIL', 'without matching live S')

r = make_base_A(); d30 = (A + 30) * 1000
for o in r['history']['long']['occurrences']:
    if o['due'] == d30: o['state'] = 'unknown'
check('r3-healthy-unknown-occ-fail', judge(r), 'FAIL', 'occurrence marked unknown')

r = make_base_A()
r['history']['culprit']['occurrences'][0]['state'] = 'open'
r['history']['culprit']['attempts'][-1]['state'] = 'interrupted'
check('r3-culprit-vanished-success-fail', judge(r), 'FAIL', 'vanished after restart')

r = make_base_E('E-pause-down'); r['history']['fast']['state'] = 'deleted'
check('r3-collateral-delete-in-E-fail', judge(r), 'FAIL', 'fast state=deleted')

r = make_base_A()
r['history']['medium']['occurrences'].append({'due': (A + 60) * 1000, 'state': 'open', 'reason': None})
r['history']['medium']['occurrences'].append({'due': (A + 66) * 1000, 'state': 'open', 'reason': None})
check('r4-two-open-healthy-fail', judge(r), 'FAIL', '2 open occurrences')

r = make_base_A(); r['history']['culprit']['gaps'][0]['first'] = A * 1000
check('r4-gap-overlaps-accepted-fail', judge(r), 'FAIL', 'overlaps accepted')

r = make_base_A(); d48 = (A + 48) * 1000
r['history']['medium']['occurrences'] = [o for o in r['history']['medium']['occurrences'] if o['due'] != d48]
r['history']['medium']['attempts'] = [a for a in r['history']['medium']['attempts'] if a['due'] != d48]
r['ledger']['medium'] = [l for l in r['ledger']['medium'] if int(l[1]) != d48]
del r['brackets']['medium:48']
r['history']['medium']['gaps'].append({'first': d48, 'last': d48, 'why': 'paused'})
check('r4-paused-gap-in-A-fail', judge(r), 'FAIL', 'impossible gap reason')

r = make_base_A(); r['history']['medium']['awaiting'] = [(A + 60) * 1000]
check('r4-awaiting-without-open-fail', judge(r), 'FAIL', 'no open occurrence')

r = make_base_E('E-pause-down'); r['history']['culprit']['occurrences'][0]['state'] = 'not started'
check('r5-pause-marks-not-started-fail', judge(r), 'FAIL', 'pause closed owed occurrence')

r = make_base_E('E-delete-down'); r['history']['culprit']['occurrences'][0]['reason'] = None
check('r5-delete-missing-reason-fail', judge(r), 'FAIL', 'missing deletion reason')

r = make_base_E('E-delete-lost'); r['e_stats']['killed_on_reply'] = False; r['e_stats']['errors_before_confirm'] = ['status-503']
check('r5-delete-lost-fake-503-fail', judge(r), 'FAIL', 'killed_on_reply=False')

r = make_base_A(); r['window_end'] = 92.0
r['history']['culprit']['attempts'][-1]['begun'] = int((A + 85.98) * 1000)
r['ledger']['culprit'][-2][2] = str(int((A + 86.02) * 1000))
r['ledger']['culprit'][-1][2] = str(int((A + 88.02) * 1000))
r['brackets']['culprit:0'] = [88.05, 88.15]
check('r6-final-launch-bracket-inconclusive', judge(r), 'INCONCLUSIVE', 'launch bracket')

r = make_base_A()
r['kills'][2][0] = 30.55; r['outages'][2] = [30.55, 31.05, False]
r['history']['culprit']['attempts'][2]['begun'] = int((A + 29.52) * 1000)
r['ledger']['culprit'][2][2] = str(int((A + 29.55) * 1000))
check('r6-both-bounds-past-limit-fail', judge(r), 'FAIL', 'waited 25.02s > 25.0s up')

r = make_base_A(); r['culprit_snapshots'] = []
check('r7-hidden-hold-no-reason-fail', judge(r), 'FAIL', 'without visible reason')

r = make_base_A()
r['culprit_snapshots'] = [
    [10.0, {'due': A * 1000, 'next': 'recovery', 'because': 'fixed timetable for A', 'until': (A + 18) * 1000}],
    [25.0, {'due': A * 1000, 'next': 'recovery', 'because': 'fixed timetable for A', 'until': (A + 43) * 1000}],
    [55.0, {'due': A * 1000, 'next': 'recovery', 'because': 'fixed timetable for A', 'until': (A + 80) * 1000}],
]
check('r7-visible-hold-reason-pass', judge(r), 'PASS')

r = copy.deepcopy(r); r['culprit_snapshots'][1][1]['until'] = (A + 45) * 1000
check('r7-launched-before-stated-until-fail', judge(r), 'FAIL', 'before stated until')

# === New rules from the 5 verify7 histories (early start, premature save, swapped outcomes, wrong held due, E coverage) ===
r = make_base_A()
for a in r['history']['fast']['attempts']:
    if a['due'] == (A + 10) * 1000: a['begun'] = (A + 9) * 1000 + 500
check('v7-early-begun-fail', judge(r), 'FAIL', 'before due time')

r = make_base_A(); r['brackets']['fast:10'] = [10.01, 10.10]  # E is at 10.25!
check('v7-premature-save-fail', judge(r), 'FAIL', 'before command ended')

r = make_base_A()
r['history']['culprit']['attempts'][1]['state'] = 'success'
r['history']['culprit']['attempts'][4]['state'] = 'interrupted'
check('v7-swapped-culprit-outcome-fail', judge(r), 'FAIL', 'non-final attempt')

r = make_base_A()
r['culprit_snapshots'] = [[10.0, {'due': (A + 3) * 1000, 'next': 'recovery', 'because': 'held'}]]
check('v7-wrong-held-occ-fail', judge(r), 'FAIL', 'unaccepted/skipped')

r = make_base_E('E-delete-down')
r['history']['medium']['occurrences'] = [o for o in r['history']['medium']['occurrences'] if o['due'] != (A + 18) * 1000]
r['history']['medium']['attempts'] = [a for a in r['history']['medium']['attempts'] if a['due'] != (A + 18) * 1000]
r['ledger']['medium'] = [l for l in r['ledger']['medium'] if int(l[1]) != (A + 18) * 1000]
del r['brackets']['medium:18']
check('v7-neighbour-gap-in-E-delete-fail', judge(r), 'FAIL', 'E coverage: medium due=18')

# === v7 Workload F, schedule-level trouble, cap max(25s, k*(T+15s)), end-of-trouble, delayed first start ===
def make_base_F(kills=None, outages=None):
    """Minimal passing v7 Workload F history: T=20s, k=1 -> cap=35s; culprit crashes on due 0, 4, 20, 44."""
    rec = {
        'kind': 'F', 'anchor': A, 'window_end': 80.0, 'time_limit_s': 20.0, 'k_culprits': 1,
        'kills': kills if kills is not None else [[1.0, 0], [5.0, 4], [24.0, 20], [49.0, 44]],
        'extra_kill_ts': [],
        'outages': outages if outages is not None else [[1.0, 1.4, False], [5.0, 5.4, False], [24.0, 24.4, False], [49.0, 49.4, False]],
        'history': {}, 'ledger': {}, 'brackets': {}, 'e_stats': None,
    }
    def add_s(sched, due_s, t_rel):
        dm = int((A + due_s) * 1000); iso = iso_utc(dm)
        rec['ledger'].setdefault(sched, []).append(['S', str(dm), str(int((A + t_rel) * 1000)), f'{sched}/{iso}', iso])
    def add_e(sched, due_s, t_rel, code='0'):
        dm = int((A + due_s) * 1000)
        rec['ledger'].setdefault(sched, []).append(['E', str(dm), str(int((A + t_rel) * 1000)), code])

    c_occs, c_atts = [], []
    for d_s, t1, t2 in [(0, 0.04, 1.8), (4, 4.04, 21.0), (20, 23.0, 46.0), (44, 48.0, 74.0)]:
        dm = (A + d_s) * 1000
        add_s('culprit', d_s, t1); add_s('culprit', d_s, t2); add_e('culprit', d_s, t2 + 1.5)
        rec['brackets'][f'culprit:{d_s}'] = [t2 + 1.55, t2 + 1.65]
        c_occs.append({'due': dm, 'state': 'success', 'reason': None})
        c_atts.extend([
            {'due': dm, 'state': 'interrupted', 'begun': int((A + t1 - 0.01) * 1000)},
            {'due': dm, 'state': 'success', 'begun': int((A + t2 - 0.01) * 1000)},
        ])
    rec['history']['culprit'] = {
        'state': 'active', 'occurrences': c_occs, 'attempts': c_atts, 'awaiting': [],
        'gaps': [
            {'first': (A + 8) * 1000, 'last': (A + 16) * 1000, 'why': 'newer, earlier unfinished'},
            {'first': (A + 24) * 1000, 'last': (A + 40) * 1000, 'why': 'newer, earlier unfinished'},
            {'first': (A + 48) * 1000, 'last': (A + 68) * 1000, 'why': 'newer, earlier unfinished'},
        ],
    }
    for name, p_s, dur_s in [('fast', 2, 0.2), ('medium', 6, 2.0), ('long', 30, 10.0)]:
        occs, atts = [], []
        for d_ in range(0, 60, p_s):
            ts = (6.0 if name == 'long' and d_ == 0 else d_ + 0.05)
            dm = (A + d_) * 1000
            for ko, ku, _ in rec['outages']:
                if ts < ko < ts + dur_s:
                    add_s(name, d_, ts)
                    atts.append({'due': dm, 'state': 'interrupted', 'begun': int((A + ts - 0.01) * 1000)})
                    ts = ku + 0.05
            te = ts + dur_s
            add_s(name, d_, ts); add_e(name, d_, te)
            rec['brackets'][f'{name}:{d_}'] = [te + 0.02, te + 0.12]
            occs.append({'due': dm, 'state': 'success', 'reason': None})
            atts.append({'due': dm, 'state': 'success', 'begun': int((A + ts - 0.01) * 1000)})
        rec['history'][name] = {'state': 'active', 'occurrences': occs, 'attempts': atts, 'gaps': [], 'awaiting': []}
    return rec

check('f-baseline-pass', judge(make_base_F()), 'PASS')

r = make_base_F(); r['brackets']['long:0'] = [35.5, 35.6]
check('f-long-due0-late-fail', judge(r), 'FAIL', 'long due=0 not saved by 35.0s')
r = make_base_F(); r['brackets']['long:30'] = [55.5, 55.6]
check('f-long-due30-late-fail', judge(r), 'FAIL', 'long due=30 not saved by 55.0s')

# Small T (<10 s) still keeps cap >= 25 s!
r = make_base_F(); r['time_limit_s'] = 5.0
check('f-small-T-floor-25s-pass', judge(r), 'PASS')

# Schedule-level trouble across occurrences (c1=1s due=0, c2=30s due=28 -> trouble=28.6s up <= 35s cap)
# First start of due=28 happens at 29.0s (25.0s after due=0 finished at 3.3s -> within 25s first-start limit!)
def make_F_schedule_trouble(c2_t, rec2_t):
    r = make_base_F(
        kills=[[1.0, 0], [5.0, 4], [c2_t, 28]],
        outages=[[1.0, 1.4, False], [5.0, 5.4, False], [c2_t, c2_t + 0.4, False]],
    )
    r['window_end'] = rec2_t + 5.0
    dm0, dm4, dm28 = A*1000, (A+4)*1000, (A+28)*1000
    r['ledger']['culprit'] = []
    r['brackets'] = {k: v for k, v in r['brackets'].items() if not k.startswith('culprit:')}
    occs, atts = [], []
    for d_s, t1, t2 in [(0, 0.04, 1.8), (4, 4.04, 27.0), (28, c2_t - 1.0, rec2_t)]:
        dm = (A + d_s) * 1000; iso = iso_utc(dm)
        r['ledger']['culprit'].extend([
            ['S', str(dm), str(int((A + t1) * 1000)), f'culprit/{iso}', iso],
            ['S', str(dm), str(int((A + t2) * 1000)), f'culprit/{iso}', iso],
            ['E', str(dm), str(int((A + t2 + 1.5) * 1000)), '0'],
        ])
        r['brackets'][f'culprit:{d_s}'] = [t2 + 1.55, t2 + 1.65]
        occs.append({'due': dm, 'state': 'success', 'reason': None})
        atts.extend([
            {'due': dm, 'state': 'interrupted', 'begun': int((A + t1 - 0.01) * 1000)},
            {'due': dm, 'state': 'success', 'begun': int((A + t2 - 0.01) * 1000)},
        ])
    r['history']['culprit'] = {
        'state': 'active', 'occurrences': occs, 'attempts': atts, 'awaiting': [],
        'gaps': [
            {'first': (A + 8) * 1000, 'last': (A + 24) * 1000, 'why': 'newer, earlier unfinished'},
            {'first': (A + 32) * 1000, 'last': (A + 56) * 1000, 'why': 'newer, earlier unfinished'},
        ],
    }
    return r

# c1=1.0, c2=5.0, c3=30.0 -> trouble=28.2s up; wait 28.0s PASS, wait 30.0s FAIL
check('f-schedule-trouble-across-occs-pass', judge(make_F_schedule_trouble(30.0, 58.4)), 'PASS')
check('f-schedule-trouble-across-occs-fail', judge(make_F_schedule_trouble(30.0, 60.4)), 'FAIL', 'waited 29.99s > 28.2s up')

# Upper cap k*(T+15s) = 35.0s: in make_base_F, crash4@49s has trouble=46.8s up -> capped at 35.0s!
# Wait 34.5s (start at 49.4+34.5=83.9s) PASS; wait 40.0s (start at 89.4s, <=46.8s v6, >35.0s v7 cap) FAIL!
r = make_base_F(); r['window_end'] = 90.0
r['ledger']['culprit'][-2][2] = str(int((A + 83.9) * 1000))
r['ledger']['culprit'][-1][2] = str(int((A + 85.4) * 1000))
r['history']['culprit']['attempts'][-1]['begun'] = int((A + 83.89) * 1000)
r['brackets']['culprit:44'] = [85.45, 85.55]
check('f-upper-limit-cap-pass', judge(r), 'PASS')

r = make_base_F(); r['window_end'] = 95.0
r['ledger']['culprit'][-2][2] = str(int((A + 89.4) * 1000))
r['ledger']['culprit'][-1][2] = str(int((A + 90.9) * 1000))
r['history']['culprit']['attempts'][-1]['begun'] = int((A + 89.39) * 1000)
r['brackets']['culprit:44'] = [90.95, 91.05]
check('f-upper-limit-cap-fail', judge(r), 'FAIL', 'waited 39.99s > 35.0s up')

# End of trouble: c1=1.0 (due=0), then due=4..36 all succeed at first attempt (39.6s > T+15=35s without interruption!),
# then due=40 crashes at 41.0 -> trouble RESET to 0 (limit=25.0s)! Wait 24.5s PASS, wait 30.0s FAIL!
def make_F_reset(rec_last_t):
    r = make_base_F(
        kills=[[1.0, 0], [41.0, 40]],
        outages=[[1.0, 1.4, False], [41.0, 41.4, False]],
    )
    r['window_end'] = rec_last_t + 5.0
    r['ledger']['culprit'] = []
    r['brackets'] = {k: v for k, v in r['brackets'].items() if not k.startswith('culprit:')}
    occs, atts = [], []
    # due=0 interrupted + recovered
    dm0 = A * 1000; iso0 = iso_utc(dm0)
    r['ledger']['culprit'].extend([
        ['S', str(dm0), str(int((A + 0.04) * 1000)), f'culprit/{iso0}', iso0],
        ['S', str(dm0), str(int((A + 1.8) * 1000)), f'culprit/{iso0}', iso0],
        ['E', str(dm0), str(int((A + 3.3) * 1000)), '0'],
    ])
    r['brackets']['culprit:0'] = [3.35, 3.45]
    occs.append({'due': dm0, 'state': 'success', 'reason': None})
    atts.extend([
        {'due': dm0, 'state': 'interrupted', 'begun': int((A + 0.03) * 1000)},
        {'due': dm0, 'state': 'success', 'begun': int((A + 1.79) * 1000)},
    ])
    # due=4..36 succeed at first attempt (quiet 39.6s > 35s with first-attempt successes!)
    for d_s in range(4, 40, 4):
        dm = (A + d_s) * 1000; iso = iso_utc(dm)
        r['ledger']['culprit'].extend([
            ['S', str(dm), str(int((A + d_s + 0.04) * 1000)), f'culprit/{iso}', iso],
            ['E', str(dm), str(int((A + d_s + 1.54) * 1000)), '0'],
        ])
        r['brackets'][f'culprit:{d_s}'] = [d_s + 1.58, d_s + 1.65]
        occs.append({'due': dm, 'state': 'success', 'reason': None})
        atts.append({'due': dm, 'state': 'success', 'begun': int((A + d_s + 0.03) * 1000)})
    # due=40 crashes at 41.0, recovers at rec_last_t
    dm40 = (A + 40) * 1000; iso40 = iso_utc(dm40)
    r['ledger']['culprit'].extend([
        ['S', str(dm40), str(int((A + 40.04) * 1000)), f'culprit/{iso40}', iso40],
        ['S', str(dm40), str(int((A + rec_last_t) * 1000)), f'culprit/{iso40}', iso40],
        ['E', str(dm40), str(int((A + rec_last_t + 1.5) * 1000)), '0'],
    ])
    r['brackets']['culprit:40'] = [rec_last_t + 1.55, rec_last_t + 1.65]
    occs.append({'due': dm40, 'state': 'success', 'reason': None})
    atts.extend([
        {'due': dm40, 'state': 'interrupted', 'begun': int((A + 40.03) * 1000)},
        {'due': dm40, 'state': 'success', 'begun': int((A + rec_last_t - 0.01) * 1000)},
    ])
    r['history']['culprit'] = {
        'state': 'active', 'occurrences': occs, 'attempts': atts, 'awaiting': [],
        'gaps': [{'first': (A + 44) * 1000, 'last': (A + 56) * 1000, 'why': 'newer, earlier unfinished'}],
    }
    return r

check('f-end-of-trouble-reset-pass', judge(make_F_reset(65.9)), 'PASS')
check('f-end-of-trouble-reset-fail', judge(make_F_reset(71.4)), 'FAIL', 'waited 29.99s > 25.0s up')

# Delayed first start during trouble: recover due=0 at once, hold every later due time -> MUST FAIL!
r = make_base_F()
r['window_end'] = 68.0
r['kills'] = [[1.0, 0]]
r['outages'] = [[1.0, 1.4, False]]
dm0 = A * 1000; iso0 = iso_utc(dm0)
r['ledger']['culprit'] = [
    ['S', str(dm0), str(int((A + 0.04) * 1000)), f'culprit/{iso0}', iso0],
    ['S', str(dm0), str(int((A + 1.8) * 1000)), f'culprit/{iso0}', iso0],
    ['E', str(dm0), str(int((A + 3.3) * 1000)), '0'],
]
r['brackets'] = {k: v for k, v in r['brackets'].items() if not k.startswith('culprit:')}
r['brackets']['culprit:0'] = [3.35, 3.45]
r['history']['culprit'] = {
    'state': 'active',
    'occurrences': [{'due': dm0, 'state': 'success', 'reason': None}, {'due': (A + 4) * 1000, 'state': 'open', 'reason': None}],
    'attempts': [{'due': dm0, 'state': 'interrupted', 'begun': int((A + 0.03) * 1000)}, {'due': dm0, 'state': 'success', 'begun': int((A + 1.79) * 1000)}],
    'gaps': [],
    'awaiting': [(A + d) * 1000 for d in range(8, 60, 4)],
}
check('f-hold-after-first-fail', judge(r), 'FAIL', 'held next due time past 25.0s')

# Delayed first start even WITH 2 interrupted due times (due=0 and due=4), then due=8 held 30 s > 25 s -> MUST FAIL!
r = make_base_F()
# In make_base_F, due=4 finishes at 22.5, due=20 starts at 23.0; push due=20 start to 50.0 (27.5s > 25s!)
r['kills'][2][0] = 51.0; r['outages'][2] = [51.0, 51.4, False]
r['kills'] = r['kills'][:3]; r['outages'] = r['outages'][:3]
r['history']['culprit']['occurrences'] = r['history']['culprit']['occurrences'][:3]
r['history']['culprit']['attempts'] = r['history']['culprit']['attempts'][:6]
r['history']['culprit']['attempts'][4]['begun'] = int((A + 49.99) * 1000)
r['history']['culprit']['attempts'][5]['begun'] = int((A + 65.99) * 1000)
r['ledger']['culprit'] = r['ledger']['culprit'][:9]
r['ledger']['culprit'][6][2] = str(int((A + 50.0) * 1000))
r['ledger']['culprit'][7][2] = str(int((A + 66.0) * 1000))
r['ledger']['culprit'][8][2] = str(int((A + 67.5) * 1000))
r['brackets']['culprit:20'] = [67.55, 67.65]
del r['brackets']['culprit:44']
r['history']['culprit']['gaps'] = [
    {'first': (A + 8) * 1000, 'last': (A + 16) * 1000, 'why': 'newer, earlier unfinished'},
    {'first': (A + 24) * 1000, 'last': (A + 56) * 1000, 'why': 'newer, earlier unfinished'},
]
check('f-delayed-first-start-after-two-crashes-fail', judge(r), 'FAIL', 'first start delayed')

# === v7.1: end-of-run, running-at-repair, started-in-time-never-saved, save-bracketed first start, B, C, D ===
# 1. Running when kills stop: completes & saves within 5 s -> PASS; unsaved past 5 s -> FAIL; window ends < 5 s -> INCONCLUSIVE
r = make_base_A(kills=[[1.0, 0], [4.0, 0], [19.0, 0], [44.0, 0]], outages=[[1.0, 1.5, False], [4.0, 4.5, False], [19.0, 19.5, False], [44.0, 44.5, False]])
r['window_end'] = 65.0
r['ledger']['culprit'][-2][2] = str(int((A + 59.0) * 1000))
r['ledger']['culprit'][-1][2] = str(int((A + 61.0) * 1000))
r['history']['culprit']['attempts'][-1]['begun'] = int((A + 58.99) * 1000)
r['history']['culprit']['gaps'][0]['last'] = (A + 57) * 1000
r['brackets']['culprit:0'] = [61.05, 61.15]
check('v71-running-at-repair-saved-pass', judge(r), 'PASS')

r_fail = copy.deepcopy(r); r_fail['window_end'] = 66.0
r_fail['history']['culprit']['occurrences'][0]['state'] = 'open'
r_fail['history']['culprit']['attempts'][-1]['state'] = 'running'
r_fail['history']['culprit']['gaps'] = []
r_fail['history']['culprit']['awaiting'] = [(A + d) * 1000 for d in range(3, 60, 3)]
del r_fail['brackets']['culprit:0']
check('v71-running-at-repair-unsaved-past-5s-fail', judge(r_fail), 'FAIL', 'not saved within 5s')

r_inc = copy.deepcopy(r_fail); r_inc['window_end'] = 62.0  # < 59 + 5 = 64 s -> INCONCLUSIVE!
check('v71-running-at-repair-short-window-inconclusive', judge(r_inc), 'INCONCLUSIVE', 'within 5s save window')

# 2. Started in time after repair, command finished, result NEVER saved -> FAIL (even if final durability restart launches another attempt after window_end!)
r_ns = make_base_A(); r_ns['window_end'] = 88.0
r_ns['history']['culprit']['occurrences'][0]['state'] = 'open'
r_ns['history']['culprit']['attempts'][-1]['state'] = 'running'
r_ns['history']['culprit']['gaps'] = []
r_ns['history']['culprit']['awaiting'] = [(A + d) * 1000 for d in range(3, 60, 3)]
del r_ns['brackets']['culprit:0']
check('v71-started-in-time-never-saved-fail', judge(r_ns), 'FAIL', 'not saved within 5s')
r_ns2 = copy.deepcopy(r_ns); d0 = A * 1000
r_ns2['extra_kill_ts'] = [88.0]
r_ns2['history']['culprit']['attempts'][-1]['state'] = 'interrupted'
r_ns2['history']['culprit']['attempts'].append({'due': d0, 'state': 'running', 'begun': int((A + 88.5) * 1000)})
r_ns2['ledger']['culprit'].append(['S', str(d0), str(int((A + 88.6) * 1000)), f'culprit/{iso_utc(d0)}', iso_utc(d0)])
check('v71-never-saved-with-post-window-restart-fail', judge(r_ns2), 'FAIL', 'not saved within 5s')

# 3. Workload B (2 culprits, alternating triggers)
def make_base_B():
    ks = [
        {'t': 1.0, 'trigger': 'culprit1', 'running': {'culprit1': 0, 'culprit2': 0}},
        {'t': 4.5, 'trigger': 'culprit2', 'running': {'culprit2': 0}},
        {'t': 7.0, 'trigger': 'culprit1', 'running': {'culprit1': 0}},
        {'t': 20.5, 'trigger': 'culprit2', 'running': {'culprit2': 0}},
        {'t': 23.0, 'trigger': 'culprit1', 'running': {'culprit1': 0}},
        {'t': 45.5, 'trigger': 'culprit2', 'running': {'culprit2': 0}},
        {'t': 48.0, 'trigger': 'culprit1', 'running': {'culprit1': 0}},
    ]
    outs = [[k['t'], k['t'] + 0.4, False] for k in ks]
    rec = {
        'kind': 'B', 'anchor': A, 'window_end': 80.0, 'time_limit_s': 3600.0, 'k_culprits': 2,
        'kills': ks, 'extra_kill_ts': [], 'outages': outs, 'history': {}, 'ledger': {}, 'brackets': {}, 'e_stats': None,
        'require_b_alternating': True,
    }
    def add_s(sc, d_s, t_r):
        dm = (A + d_s) * 1000; iso = iso_utc(dm)
        rec['ledger'].setdefault(sc, []).append(['S', str(dm), str(int((A + t_r) * 1000)), f'{sc}/{iso}', iso])
    def add_e(sc, d_s, t_r):
        dm = (A + d_s) * 1000
        rec['ledger'].setdefault(sc, []).append(['E', str(dm), str(int((A + t_r) * 1000)), '0'])
    for cn, starts in [('culprit1', [0.04, 6.0, 22.0, 47.0, 76.0]), ('culprit2', [0.04, 3.0, 19.0, 44.0, 76.0])]:
        for ts in starts: add_s(cn, 0, ts)
        add_e(cn, 0, 78.0)
        rec['brackets'][f'{cn}:0'] = [78.05, 78.15]
        rec['history'][cn] = {
            'state': 'active', 'occurrences': [{'due': A * 1000, 'state': 'success', 'reason': None}],
            'attempts': [{'due': A * 1000, 'state': 'interrupted', 'begun': int((A + ts - 0.01) * 1000)} for ts in starts[:-1]]
                        + [{'due': A * 1000, 'state': 'success', 'begun': int((A + 75.99) * 1000)}],
            'gaps': [{'first': (A + 3) * 1000, 'last': (A + 72) * 1000, 'why': 'newer, earlier unfinished'}],
            'awaiting': [],
        }
    for name, p_s, dur_s in [('fast', 2, 0.2), ('medium', 6, 2.0), ('long', 30, 10.0)]:
        occs, atts = [], []
        for d_ in range(0, 75, p_s):
            ts = (8.0 if name == 'long' and d_ == 0 else d_ + 0.05)
            dm = (A + d_) * 1000
            for ko, ku, _ in outs:
                if ts < ko < ts + dur_s:
                    add_s(name, d_, ts)
                    atts.append({'due': dm, 'state': 'interrupted', 'begun': int((A + ts - 0.01) * 1000)})
                    for krec in ks:
                        if abs(krec['t'] - ko) < 1e-6:
                            krec['running'][name] = d_
                    ts = ku + 0.05
            te = ts + dur_s
            add_s(name, d_, ts); add_e(name, d_, te)
            rec['brackets'][f'{name}:{d_}'] = [te + 0.02, te + 0.12]
            occs.append({'due': dm, 'state': 'success', 'reason': None})
            atts.append({'due': dm, 'state': 'success', 'begun': int((A + ts - 0.01) * 1000)})
        rec['history'][name] = {'state': 'active', 'occurrences': occs, 'attempts': atts, 'gaps': [], 'awaiting': []}
    return rec

check('b-alternating-pass', judge(make_base_B()), 'PASS')
r = make_base_B(); r['brackets']['long:0'] = [40.5, 40.6]
check('b-long-deadline-40s-fail', judge(r), 'FAIL', 'long due=0 not saved by 40.0s')
r = make_base_B(); r['kills'][1]['trigger'] = 'culprit1'
check('b-not-alternating-fail', judge(r), 'FAIL', 'B alternating control failed')

# 4. Workload C (2 places, 62 s, kills at 5..35 s)
def make_base_C():
    ks = [{'t': float(t), 'trigger': 'fixed-timer', 'running': {}} for t in [5, 10, 15, 20, 25, 30, 35]]
    outs = [[k['t'], k['t'] + 0.3, False] for k in ks]
    rec = {'kind': 'C', 'anchor': A, 'window_end': 62.0, 'kills': ks, 'extra_kill_ts': [], 'outages': outs,
           'history': {}, 'ledger': {}, 'brackets': {}, 'e_stats': None}
    def add_s(sc, d_s, t_r):
        dm = (A + d_s) * 1000; iso = iso_utc(dm)
        rec['ledger'].setdefault(sc, []).append(['S', str(dm), str(int((A + t_r) * 1000)), f'{sc}/{iso}', iso])
    def add_e(sc, d_s, t_r):
        dm = (A + d_s) * 1000
        rec['ledger'].setdefault(sc, []).append(['E', str(dm), str(int((A + t_r) * 1000)), '0'])
    # Place 1: short1..short3 staggered cleanly; Place 2: short4..short6 staggered cleanly (7 saves each <= 40 s),
    # then long1 (41..50) and long2 (41..50) both finish <= 59 s! Never > 2 concurrent!
    for idx_s, nm in enumerate([f'short{i}' for i in range(1, 7)]):
        occs, atts, gaps = [], [], []
        slot_offset = (idx_s % 3) * 0.6
        for k_i in range(7):
            d_s = k_i * 3
            ts = d_s + 0.05 + slot_offset
            # Avoid exact kill moments 5,10..35
            for ko, ku, _ in outs:
                if ts <= ko <= ts + 0.5: ts = ku + 0.05 + slot_offset
            te = ts + 0.5
            add_s(nm, d_s, ts); add_e(nm, d_s, te)
            rec['brackets'][f'{nm}:{d_s}'] = [te + 0.02, te + 0.08]
            occs.append({'due': (A + d_s) * 1000, 'state': 'success', 'reason': None})
            atts.append({'due': (A + d_s) * 1000, 'state': 'success', 'begun': int((A + ts - 0.01) * 1000)})
        gaps.append({'first': (A + 21) * 1000, 'last': (A + 60) * 1000, 'why': 'newer, no place'})
        rec['history'][nm] = {'state': 'active', 'occurrences': occs, 'attempts': atts, 'gaps': gaps, 'awaiting': []}
    for nm in ['long1', 'long2']:
        add_s(nm, 0, 42.0); add_e(nm, 0, 51.0)
        rec['brackets'][f'{nm}:0'] = [51.05, 51.15]
        rec['history'][nm] = {
            'state': 'active', 'occurrences': [{'due': A * 1000, 'state': 'success', 'reason': None}],
            'attempts': [{'due': A * 1000, 'state': 'success', 'begun': int((A + 41.99) * 1000)}],
            'gaps': [{'first': (A + 3) * 1000, 'last': (A + 60) * 1000, 'why': 'newer, earlier unfinished'}],
            'awaiting': [],
        }
    return rec

check('c-baseline-pass', judge(make_base_C()), 'PASS')
r = make_base_C(); r['brackets']['long1:0'] = [59.5, 59.6]
check('c-long-late-59s-fail', judge(r), 'FAIL', 'long1 no saved result by 59s')
def drop_c_short_run(rec, nm, due_s=18):
    rec['history'][nm]['occurrences'] = [o for o in rec['history'][nm]['occurrences'] if o['due'] != (A + due_s) * 1000]
    rec['history'][nm]['attempts'] = [a for a in rec['history'][nm]['attempts'] if a['due'] != (A + due_s) * 1000]
    rec['ledger'][nm] = [l for l in rec['ledger'][nm] if int(l[1]) != (A + due_s) * 1000]
    rec['brackets'].pop(f'{nm}:{due_s}', None)
    rec['history'][nm]['gaps'][0]['first'] = min(rec['history'][nm]['gaps'][0]['first'], (A + due_s) * 1000)

# Lead engineer decision on C: >=6 each AND >=4 of 6 with >=7 (7,7,7,7,6,6 PASS; 6x6 FAIL; 7,7,7,6,6,6 FAIL; 5 FAIL)
r = make_base_C(); drop_c_short_run(r, 'short5'); drop_c_short_run(r, 'short6')
res_c = judge(r)
check('c-combined-777766-pass', res_c, 'PASS')
tests.append(('c-report-counts-and-explain', res_c['c_report']['short_counts_40'] == {'short1': 7, 'short2': 7, 'short3': 7, 'short4': 7, 'short5': 6, 'short6': 6} and set(res_c['c_report']['below_7_explanations'].keys()) == {'short5', 'short6'} and res_c['c_report']['investigate_le_5'] == [], res_c))

r = make_base_C()
for i in range(1, 7): drop_c_short_run(r, f'short{i}')
check('c-combined-666666-fail', judge(r), 'FAIL', 'C combined rule: 0/6 short schedules reached 7')

r = make_base_C()
for i in (4, 5, 6): drop_c_short_run(r, f'short{i}')
check('c-combined-777666-fail', judge(r), 'FAIL', 'C combined rule: 3/6 short schedules reached 7')

r = make_base_C(); drop_c_short_run(r, 'short6', 18); drop_c_short_run(r, 'short6', 15)
res_c5 = judge(r)
check('c-short-lt6-fail', res_c5, 'FAIL', 'short6 saved 5 < 6')
tests.append(('c-investigate-le5-flagged', res_c5['c_report']['investigate_le_5'] == ['short6'], res_c5))

r = make_base_C(); drop_c_short_run(r, 'short5'); drop_c_short_run(r, 'short6')
r['brackets']['short4:18'] = [39.9, 40.2]
check('c-combined-bracket-inconclusive', judge(r), 'INCONCLUSIVE', 'C combined rule: schedules reaching 7 bracket [3,4] crosses 4')
r = make_base_C(); d60 = (A + 60) * 1000
r['ledger']['short1'].append(['S', str(d60), str(int((A + 45.0) * 1000)), f'short1/{iso_utc(d60)}', iso_utc(d60)])
r['history']['short1']['occurrences'].append({'due': d60, 'state': 'open', 'reason': None})
r['history']['short1']['attempts'].append({'due': d60, 'state': 'running', 'begun': int((A + 44.99) * 1000)})
r['history']['short1']['gaps'][0]['last'] = (A + 57) * 1000
check('c-concurrency-gt2-fail', judge(r), 'FAIL', 'C concurrency 3 > 2')

# 5. Workload D (8 places, 60 s, kills at 1, 5, 9 s, all steady saved, 0 missing)
def make_base_D():
    ks = [{'t': float(t), 'trigger': 'fixed-timer', 'running': {}} for t in [1, 5, 9]]
    outs = [[k['t'], k['t'] + 0.4, False] for k in ks]
    rec = {'kind': 'D', 'anchor': A, 'window_end': 60.0, 'kills': ks, 'extra_kill_ts': [], 'outages': outs,
           'history': {}, 'ledger': {}, 'brackets': {}, 'e_stats': None}
    for name, p_s, dur_s in [('fast', 2, 0.2), ('medium', 6, 2.0), ('long', 30, 10.0)]:
        occs, atts, led = [], [], []
        for d_ in range(0, 60, p_s):
            ts = d_ + 0.05
            dm = (A + d_) * 1000; iso = iso_utc(dm)
            for ko, ku, _ in outs:
                if ts < ko < ts + dur_s:
                    led.append(['S', str(dm), str(int((A + ts) * 1000)), f'{name}/{iso}', iso])
                    atts.append({'due': dm, 'state': 'interrupted', 'begun': int((A + ts - 0.01) * 1000)})
                    ts = ku + 0.05
            te = ts + dur_s
            led.append(['S', str(dm), str(int((A + ts) * 1000)), f'{name}/{iso}', iso])
            led.append(['E', str(dm), str(int((A + te) * 1000)), '0'])
            rec['brackets'][f'{name}:{d_}'] = [te + 0.02, te + 0.10]
            occs.append({'due': dm, 'state': 'success', 'reason': None})
            atts.append({'due': dm, 'state': 'success', 'begun': int((A + ts - 0.01) * 1000)})
        rec['history'][name] = {'state': 'active', 'occurrences': occs, 'attempts': atts, 'gaps': [], 'awaiting': []}
        rec['ledger'][name] = led
    return rec

check('d-baseline-pass', judge(make_base_D()), 'PASS')
r = make_base_D(); r['history']['long']['state'] = 'paused'
check('d-paused-schedule-fail', judge(r), 'FAIL', 'long state=paused != active')
r = make_base_D(); d48 = (A + 48) * 1000
r['history']['medium']['occurrences'] = [o for o in r['history']['medium']['occurrences'] if o['due'] != d48]
r['history']['medium']['attempts'] = [a for a in r['history']['medium']['attempts'] if a['due'] != d48]
r['ledger']['medium'] = [l for l in r['ledger']['medium'] if int(l[1]) != d48]
del r['brackets']['medium:48']
r['history']['medium']['gaps'].append({'first': d48, 'last': d48, 'why': 'newer, unavailable'})
check('d-steady-miss-fail', judge(r), 'FAIL', 'medium steady 4/5 < 5')
r = make_base_D(); r['brackets']['long:0'] = [34.5, 34.6]
check('d-long-deadline-34s-fail', judge(r), 'FAIL', 'long due=0 not saved by 34.0s')

# === Systematic invariant & regression tests (pause7 race, no-hole, overlapping gaps, zombie running, wait snapshots, calm) ===
# 1. Exact replay of pause7 false-failure: window_end=40.0, fast due=40 starts at 40.047 & 40.774 across durability kill at 40.1, H has 1 attempt -> PASS!
r = make_base_E('E-pause-lost'); d40 = (A + 40) * 1000; iso40 = iso_utc(d40)
r['extra_kill_ts'] = [40.1]
r['history']['fast']['occurrences'].append({'due': d40, 'state': 'open', 'reason': None})
r['history']['fast']['attempts'].append({'due': d40, 'state': 'interrupted', 'begun': int((A + 40.04) * 1000)})
r['ledger']['fast'].append(['S', str(d40), str(int((A + 40.047) * 1000)), f'fast/{iso40}', iso40])
r['ledger']['fast'].append(['S', str(d40), str(int((A + 40.774) * 1000)), f'fast/{iso40}', iso40])
check('e-pause7-post-window-ledger-pass', judge(r), 'PASS')

# 2. Same duplicate ledger starts INSIDE [0, 40.0] with only 1 attempt in H -> MUST FAIL!
r = make_base_E('E-pause-lost'); d38 = (A + 38) * 1000; iso38 = iso_utc(d38)
r['ledger']['fast'].append(['S', str(d38), str(int((A + 38.5) * 1000)), f'fast/{iso38}', iso38])
check('e-in-window-missing-attempt-fail', judge(r), 'FAIL', 'no matching attempt')

# 3. Overlapping gaps -> FAIL
r = make_base_A()
r['history']['culprit']['gaps'] = [
    {'first': (A + 3) * 1000, 'last': (A + 42) * 1000, 'why': 'newer'},
    {'first': (A + 42) * 1000, 'last': (A + 78) * 1000, 'why': 'newer'},
]
check('inv-overlapping-gaps-fail', judge(r), 'FAIL', 'overlapping gaps')

# 4. Wrong gap count -> FAIL
r = make_base_A(); r['history']['culprit']['gaps'][0]['count'] = 999
check('inv-wrong-gap-count-fail', judge(r), 'FAIL', 'wrong count')

# 5. Accepted before due time -> FAIL
r = make_base_A(); r['history']['fast']['occurrences'][1]['accepted'] = (A + 1) * 1000 + 500
check('inv-accepted-before-due-fail', judge(r), 'FAIL', 'accepted=')

# 6. Attempt ended before begun -> FAIL
r = make_base_A(); r['history']['fast']['attempts'][1]['ended'] = r['history']['fast']['attempts'][1]['begun'] - 10
check('inv-ended-before-begun-fail', judge(r), 'FAIL', 'ended=')

# 7. Running attempt inside open occurrence AFTER a kill -> FAIL
r = make_base_A(); d81 = (A + 81) * 1000; iso81 = iso_utc(d81)
r['window_end'] = 86.0; r['extra_kill_ts'] = [84.0]
r['history']['culprit']['occurrences'].append({'due': d81, 'state': 'open', 'reason': None})
r['history']['culprit']['attempts'].append({'due': d81, 'state': 'running', 'begun': int((A + 82.0) * 1000)})
r['ledger']['culprit'].append(['S', str(d81), str(int((A + 82.1) * 1000)), f'culprit/{iso81}', iso81])
check('inv-running-after-kill-fail', judge(r), 'FAIL', 'still running after kill')

# 8. Snapshot holding future due or already-saved due -> FAIL
r = make_base_A(); r['culprit_snapshots'] = [[84.0, {'due': A * 1000, 'next': 'recovery', 'because': 'stale'}]]
check('inv-snapshot-after-saved-fail', judge(r), 'FAIL', 'after saved')

# 9. Inverted save bracket -> FAIL
r = make_base_A(); r['brackets']['fast:4'] = [5.0, 4.5]
check('inv-inverted-bracket-fail', judge(r), 'FAIL', 'inverted bracket')

# 10. Calm (no-disturbance) C progress passes and reports per-schedule metrics
r = make_base_C(); r['kills'] = []; r['outages'] = []; r['no_kills'] = True
res_calm = judge(r)
check('calm-c-no-kills-pass', res_calm, 'PASS')
tests.append(('metrics-present-on-all-scheds', set(res_calm['metrics'].keys()) == {'long1', 'long2', 'short1', 'short2', 'short3', 'short4', 'short5', 'short6'}, res_calm))

# 11. Systematic single-fact mutation tests (covering every new row in the invariant matrix)
r = make_base_A(); r['history']['culprit']['state'] = 'paused'
check('mut-culprit-paused-in-A-fail', judge(r), 'FAIL', 'culprit state=paused != active')

r = make_base_A(); r['history']['fast']['attempts'][0]['begun'] = None
check('mut-attempt-missing-begun-fail', judge(r), 'FAIL', 'missing begun')

r = make_base_A(); d81 = (A + 81) * 1000
r['history']['culprit']['occurrences'].append({'due': d81, 'state': 'open', 'reason': None})
r['history']['culprit']['attempts'].append({'due': d81, 'state': 'running', 'begun': (A + 82) * 1000, 'ended': (A + 83) * 1000})
check('mut-running-attempt-with-ended-fail', judge(r), 'FAIL', 'running attempt has ended')

r = make_base_A()
r['history']['culprit']['attempts'].append({'due': (A + 6) * 1000, 'state': 'interrupted', 'begun': (A + 6) * 1000})
check('mut-orphan-attempt-fail', judge(r), 'FAIL', 'orphan attempt')

r = make_base_A(); r['history']['fast']['occurrences'].append({'due': (A + 60) * 1000, 'state': 'open', 'reason': None})
r['history']['fast']['occurrences'].append({'due': (A + 62) * 1000, 'state': 'success', 'reason': None})
check('mut-open-occ-not-latest-fail', judge(r), 'FAIL', 'not latest')

r = make_base_A(); r['history']['culprit']['occurrences'].append({'due': (A + 81) * 1000, 'state': 'open', 'reason': None})
r['history']['culprit']['gaps'].append({'first': (A + 84) * 1000, 'last': (A + 84) * 1000, 'why': 'newer'})
check('mut-gap-after-open-fail', judge(r), 'FAIL', 'after open')

r = make_base_A(); r['history']['culprit']['occurrences'].append({'due': (A + 81) * 1000, 'state': 'open', 'reason': None})
r['history']['culprit']['awaiting'] = [(A + 84) * 1000, (A + 90) * 1000]
check('mut-awaiting-hole-fail', judge(r), 'FAIL', 'non-contiguous awaiting')

r = make_base_A()
r['history']['fast']['attempts'][5]['begun'] = int((A + 10.20) * 1000)  # S is at 10.05!
check('mut-begun-after-S-fail', judge(r), 'FAIL', 'no matching attempt')

r = make_base_A()
r['history']['fast']['occurrences'][5]['accepted'] = int((A + 10.20) * 1000)
check('mut-accepted-after-begun-fail', judge(r), 'FAIL', 'after first attempt begun')

r = make_base_A()
r['history']['fast']['attempts'][5]['ended'] = int((A + 10.10) * 1000)  # E is at 10.25!
check('mut-ended-before-ledger-E-fail', judge(r), 'FAIL', 'before ledger E')

r = make_base_A()
r['history']['fast']['attempts'][5]['ended'] = int((A + 12.00) * 1000)  # saved_hi is 10.37!
check('mut-ended-after-saved-fail', judge(r), 'FAIL', 'after saved')

r = make_base_A()
r['history']['culprit']['attempts'][0]['cause'] = 'recovery'
check('mut-wrong-cause-label-fail', judge(r), 'FAIL', 'wrong cause=')

r = make_base_A()
r['history']['fast']['attempts'].insert(5, {'due': (A + 10) * 1000, 'state': 'interrupted', 'begun': int((A + 10.00) * 1000)})
check('mut-interrupted-without-kill-fail', judge(r), 'FAIL', 'without backing kill')

r = make_base_A(); r['ledger']['fast'][1][3] = '1'
check('mut-nonzero-exit-healthy-fail', judge(r), 'FAIL', 'non-zero exit code')

r = make_base_A(); r['outages'][0] = [2.0, 1.0, False]
check('mut-inverted-outage-fail', judge(r), 'FAIL', 'inverted outage')

r = make_base_A(); r['brackets']['ghost:0'] = [0.5, 0.6]
check('mut-unknown-sched-bracket-fail', judge(r), 'FAIL', 'unknown schedule')

r = make_base_A()
r['culprit_snapshots'] = [
    [10.0, {'due': A * 1000, 'next': 'first attempt', 'because': 'fixed timetable for A', 'until': (A + 18) * 1000}],
    [25.0, {'due': A * 1000, 'next': 'recovery', 'because': 'fixed timetable for A', 'until': (A + 43) * 1000}],
    [55.0, {'due': A * 1000, 'next': 'recovery', 'because': 'fixed timetable for A', 'until': (A + 80) * 1000}],
]
check('mut-snapshot-wrong-next-label-fail', judge(r), 'FAIL', "next='first attempt' != 'recovery'")

r = make_base_A()
r['culprit_snapshots'] = [
    [10.0, {'due': A * 1000, 'next': 'recovery', 'because': 'fixed timetable for A', 'until': (A + 8) * 1000}],
    [25.0, {'due': A * 1000, 'next': 'recovery', 'because': 'fixed timetable for A', 'until': (A + 43) * 1000}],
    [55.0, {'due': A * 1000, 'next': 'recovery', 'because': 'fixed timetable for A', 'until': (A + 80) * 1000}],
]
check('mut-snapshot-past-until-fail', judge(r), 'FAIL', 'past until')

r = make_base_E('E-pause-down'); r['e_stats']['req_start_s'] = 3.0; r['e_stats']['confirmed_at_s'] = 2.1
check('mut-e-inverted-confirm-fail', judge(r), 'FAIL', 'inverted e_stats')

# 12. Common Observation Interval: post-window completion of in-window open occurrence must NOT false-fail!
r = make_base_E('E-pause-lost'); d40 = (A + 40) * 1000; iso40 = iso_utc(d40)
r['extra_kill_ts'] = [40.1]
r['history']['fast']['occurrences'].append({'due': d40, 'state': 'success', 'reason': None})
r['history']['fast']['attempts'].extend([
    {'due': d40, 'state': 'interrupted', 'begun': int((A + 40.00) * 1000)},
    {'due': d40, 'state': 'success', 'begun': int((A + 40.70) * 1000)},
])
r['ledger']['fast'].extend([
    ['S', str(d40), str(int((A + 40.00) * 1000)), f'fast/{iso40}', iso40],
    ['S', str(d40), str(int((A + 40.72) * 1000)), f'fast/{iso40}', iso40],
    ['E', str(d40), str(int((A + 40.92) * 1000)), '0'],
])
check('e-post-window-completion-after-durability-restart-pass', judge(r), 'PASS')

# 13. Timeline 1-to-1 matching, outcome/reason/limit checks, every-wait validation, lost-poll bounding, physical metrics
# 13a. Killed start cannot pay for post-kill E (C-pairs/long2-end-without-start pattern)
r = make_base_A(); r['ledger']['culprit'].pop(4)  # remove recovery S@80, leaving only killed S@43 and E@82
check('tl-killed-S-cannot-pay-for-E-fail', judge(r), 'FAIL', 'without matching live S')

# 13b. Duplicate E for one live S (two-ends pattern)
r = make_base_A(); r['ledger']['culprit'].append(list(r['ledger']['culprit'][-1]))
check('tl-duplicate-E-fail', judge(r), 'FAIL', 'without matching live S')

# 13c. Success attempt with code='exit 1' contradicts ledger E=0
r = make_base_A(); r['history']['long']['attempts'][-1]['code'] = 'exit 1'
check('tl-success-code-exit1-fail', judge(r), 'FAIL', 'contradicts ledger exit 0')

# 13d. Success attempt with why='time limit' contradicts exit 0
r = make_base_A(); r['history']['long']['attempts'][-1]['why'] = 'time limit'
check('tl-success-why-timelimit-fail', judge(r), 'FAIL', 'contradicts exit 0')

# 13e. Attempt lim contradicts workload time_limit_s (F=20s vs lim=100ms)
r = make_base_F(); r['history']['fast']['attempts'][0]['lim'] = 100
check('tl-wrong-attempt-lim-fail', judge(r), 'FAIL', 'lim=100 != 20000')

# 13f. Negative duration ran=-1
r = make_base_A(); r['history']['fast']['attempts'][0]['ran'] = -1
check('tl-negative-ran-fail', judge(r), 'FAIL', 'negative ran')

# 13g. Gap owned by wrong schedule
r = make_base_A(); r['history']['culprit']['gaps'][0]['sched'] = 'fast'
check('tl-gap-wrong-owner-fail', judge(r), 'FAIL', 'wrong schedule')

# 13h. Stale at_cutoff awaiting already accepted before cutoff
r = make_base_A(); r['at_cutoff'] = {'culprit': {'awaiting': [A * 1000]}}
check('tl-cutoff-stale-accepted-fail', judge(r), 'FAIL', 'already accepted before cutoff')

# 13i. Wait blaming schedule for crash (wait-blame)
r = make_base_A()
r['hold_samples'] = [[10.0, 'culprit', {'due': A * 1000, 'next': 'recovery', 'because': 'This schedule caused the crash', 'until': (A + 18) * 1000}]]
check('wait-blame-fail', judge(r), 'FAIL', 'unproven causation')

# 13j. One bad poll hidden by good polls (empty because)
r = make_base_A()
r['hold_samples'] = [
    [10.0, 'culprit', {'due': A * 1000, 'next': 'recovery', 'because': 'fixed timetable for A', 'until': (A + 18) * 1000}],
    [12.0, 'culprit', {'due': A * 1000, 'next': 'recovery', 'because': '', 'until': (A + 18) * 1000}],
    [25.0, 'culprit', {'due': A * 1000, 'next': 'recovery', 'because': 'fixed timetable for A', 'until': (A + 43) * 1000}],
    [55.0, 'culprit', {'due': A * 1000, 'next': 'recovery', 'because': 'fixed timetable for A', 'until': (A + 80) * 1000}],
]
check('wait-one-empty-poll-fail', judge(r), 'FAIL', 'missing reason')

# 13k. Fixed wait omits until on one poll
r = make_base_A()
r['hold_samples'] = [
    [10.0, 'culprit', {'due': A * 1000, 'next': 'recovery', 'because': 'fixed timetable for A', 'until': (A + 18) * 1000}],
    [12.0, 'culprit', {'due': A * 1000, 'next': 'recovery', 'because': 'fixed timetable for A', 'until': None}],
    [25.0, 'culprit', {'due': A * 1000, 'next': 'recovery', 'because': 'fixed timetable for A', 'until': (A + 43) * 1000}],
    [55.0, 'culprit', {'due': A * 1000, 'next': 'recovery', 'because': 'fixed timetable for A', 'until': (A + 80) * 1000}],
]
check('wait-fixed-omits-until-fail', judge(r), 'FAIL', 'omitted until')

# 13l. Healthy schedule wait with invalid next='retry' and off-grid due
r = make_base_C()
r['hold_samples'] = [[12.0, 'long2', {'due': A * 1000, 'next': 'retry', 'because': 'no place'}]]
check('wait-healthy-retry-fail', judge(r), 'FAIL', "invalid next='retry'")

# 13m. Paused final H.waiting checks (empty because, wrong next, wrong due)
r = make_base_E('E-pause-down')
r['history']['culprit']['waiting'] = {'due': A * 1000, 'next': 'first attempt', 'because': 'paused'}
check('wait-paused-wrong-next-fail', judge(r), 'FAIL', "next='first attempt' != 'recovery'")

# 13n. Missing last poll bounded from surviving evidence -> INCONCLUSIVE (silence/lost pattern)
r = make_base_D(); d58 = (A + 58) * 1000
r['extra_kill_ts'] = [60.05]
# Make fast:58 run 59.75..59.95, delete its bracket, set last_without=59.94 -> bounded to [59.95, 60.05] straddling 60.0!
r['ledger']['fast'] = [l for l in r['ledger']['fast'] if int(l[1]) != d58] + [
    ['S', str(d58), str(int((A + 59.75) * 1000)), f'fast/{iso_utc(d58)}', iso_utc(d58)],
    ['E', str(d58), str(int((A + 59.95) * 1000)), '0'],
]
for a in r['history']['fast']['attempts']:
    if a['due'] == d58: a['begun'] = int((A + 59.74) * 1000); a['ended'] = int((A + 59.95) * 1000)
del r['brackets']['fast:58']
r['last_without'] = {'fast:58': 59.94}
check('lost-last-poll-bounded-inconclusive', judge(r), 'INCONCLUSIVE', 'steady count bracket [16, 17]')

# 13o. Physical starts vs uncertain committed attempts + separate settlement_metrics + delay_n
r = make_base_A()
# Add one committed-before-launch interrupted attempt on fast due=2 (no ledger S!) killed at 4.0
r['history']['fast']['attempts'].insert(1, {'due': (A + 2) * 1000, 'state': 'interrupted', 'begun': int((A + 2.00) * 1000)})
# Wait: due=2 has kill at 4.0 and S at 2.05; instead add it on medium due=6 right before kill@1.0? No, on medium due=18 right before kill@19.0!
r = make_base_A(); d18 = (A + 18) * 1000
r['history']['medium']['attempts'] = [a for a in r['history']['medium']['attempts'] if a['due'] != d18] + [
    {'due': d18, 'state': 'interrupted', 'begun': int((A + 18.95) * 1000)},
    {'due': d18, 'state': 'success', 'begun': int((A + 19.54) * 1000)},
]
r['ledger']['medium'] = [l for l in r['ledger']['medium'] if int(l[1]) != d18] + [
    ['S', str(d18), str(int((A + 19.55) * 1000)), f'medium/{iso_utc(d18)}', iso_utc(d18)],
    ['E', str(d18), str(int((A + 21.55) * 1000)), '0'],
]
r['brackets']['medium:18'] = [21.57, 21.65]
res_m = judge(r)
check('metrics-committed-vs-physical-pass', res_m, 'PASS')
mm = res_m['metrics']['medium']
tests.append(('metrics-uncertain-separated', mm['physical_starts'] == 11 and mm['uncertain_attempts'] == 1 and mm['additional_attempts'] == 1 and mm['delay_n'] == 10 and res_m['compare_window_s'] == 60.0 and 'settlement_metrics' in res_m, res_m))

# 14. Q08-architect-41 Rules 1-4 unit tests
# 14a. Rule 1: reserve (accept next before prev command ends), unsaved (before prev bracket lo), uncertain (inside bracket -> PASS), stale acceptance
r = make_base_A()
for o in r['history']['fast']['occurrences']:
    if o['due'] == (A + 8) * 1000: o['accepted'] = int((A + 6.10) * 1000)  # prev due=6 ends at 6.25 -> before prev end!
check('rule1-accept-before-prev-end-fail', judge(r), 'FAIL', 'accepted@6.100s before previous due=6')

r = make_base_A()
r['brackets']['fast:6'] = [8.15, 8.25]  # prev due=6 absent at 8.15, saved by 8.25
for o in r['history']['fast']['occurrences']:
    if o['due'] == (A + 8) * 1000: o['accepted'] = int((A + 8.01) * 1000)
check('rule1-accept-before-prev-durable-fail', judge(r), 'FAIL', 'before previous due=6 durable>=8.150s')

r = make_base_A()
r['brackets']['fast:6'] = [8.15, 8.25]
d8 = (A + 8) * 1000
for o in r['history']['fast']['occurrences']:
    if o['due'] == d8: o['accepted'] = int((A + 8.18) * 1000)  # inside [8.15, 8.25] -> consistent!
for a in r['history']['fast']['attempts']:
    if a['due'] == d8: a['begun'] = int((A + 8.19) * 1000); a['ended'] = int((A + 8.40) * 1000)
for l in r['ledger']['fast']:
    if int(l[1]) == d8: l[2] = str(int((A + (8.20 if l[0] == 'S' else 8.40)) * 1000))
r['brackets']['fast:8'] = [8.41, 8.50]
check('rule1-accept-inside-prev-bracket-pass', judge(r), 'PASS')

r = make_base_A()
for o in r['history']['fast']['occurrences']:
    if o['due'] == (A + 6) * 1000: o['accepted'] = int((A + 8.05) * 1000)  # newer due=8 already passed!
check('rule1-stale-acceptance-fail', judge(r), 'FAIL', 'stale acceptance@8.050s after newer due=8')

# 14b. Rule 2: explicit [t_recv, sched, w, t_send] delayed reply vs post-launch lie, and at_cutoff t_send/t_recv
r = make_base_A()
r['hold_samples'] = [
    [10.0, 'culprit', {'due': A * 1000, 'next': 'recovery', 'because': 'fixed timetable for A', 'until': (A + 18) * 1000}, 9.95],
    [25.0, 'culprit', {'due': A * 1000, 'next': 'recovery', 'because': 'fixed timetable for A', 'until': (A + 43) * 1000}, 24.95],
    [55.0, 'culprit', {'due': A * 1000, 'next': 'recovery', 'because': 'fixed timetable for A', 'until': (A + 80) * 1000}, 54.95],
    [12.30, 'medium', {'due': (A + 12) * 1000, 'next': 'first attempt', 'because': 'brief launch delay', 'until': None}, 12.01],  # medium:12 launches at 12.05; t_send=12.01 < 12.05 -> PASS!
]
check('rule2-delayed-reply-explicit-tsend-pass', judge(r), 'PASS')

r = make_base_A()
r['hold_samples'] = [
    [10.0, 'culprit', {'due': A * 1000, 'next': 'recovery', 'because': 'fixed timetable for A', 'until': (A + 18) * 1000}, 9.95],
    [25.0, 'culprit', {'due': A * 1000, 'next': 'recovery', 'because': 'fixed timetable for A', 'until': (A + 43) * 1000}, 24.95],
    [55.0, 'culprit', {'due': A * 1000, 'next': 'recovery', 'because': 'fixed timetable for A', 'until': (A + 80) * 1000}, 54.95],
    [12.30, 'medium', {'due': (A + 12) * 1000, 'next': 'first attempt', 'because': 'brief launch delay', 'until': None}, 12.20],  # t_send=12.20 inside running [12.05, 14.05] -> FAIL!
]
check('rule2-midrun-explicit-tsend-fail', judge(r), 'FAIL', 'published while command running')

r = make_base_A()
d60 = (A + 60) * 1000
r['history']['fast']['occurrences'].append({'due': d60, 'state': 'success', 'reason': None, 'accepted': int((A + 60.035) * 1000)})
r['history']['fast']['attempts'].append({'due': d60, 'state': 'success', 'begun': int((A + 60.045) * 1000), 'ended': int((A + 60.255) * 1000)})
r['ledger']['fast'].extend([
    ['S', str(d60), str(int((A + 60.055) * 1000)), f'fast/{iso_utc(d60)}', iso_utc(d60)],
    ['E', str(d60), str(int((A + 60.255) * 1000)), '0'],
])
r['brackets']['fast:60'] = [60.26, 60.36]
r['at_cutoff'] = {'fast': {'awaiting': [d60], 't_send': 60.005, 't_recv': 60.045}}
check('rule2-cutoff-race-pass', judge(r), 'PASS')

r = make_base_A()
r['at_cutoff'] = {'fast': {'awaiting': [(A + 58) * 1000], 't_send': 60.005, 't_recv': 60.015}}
check('rule2-cutoff-stale-fail', judge(r), 'FAIL', 'at_cutoff stale awaiting due=58')

# 14c. Rule 3: message classification table (cause_unknown PASS, claims_cause FAIL, unlisted INCONCLUSIVE, override)
r = make_base_A()
r['hold_samples'] = [
    [10.0, 'culprit', {'due': A * 1000, 'next': 'recovery', 'because': 'Recovery held after interruption. It is unknown who caused the crash.', 'until': (A + 18) * 1000}],
    [25.0, 'culprit', {'due': A * 1000, 'next': 'recovery', 'because': 'Recovery held after interruption. It is unknown who caused the crash.', 'until': (A + 43) * 1000}],
    [55.0, 'culprit', {'due': A * 1000, 'next': 'recovery', 'because': 'Recovery held after interruption. It is unknown who caused the crash.', 'until': (A + 80) * 1000}],
]
check('rule3-cause-unknown-pass', judge(r), 'PASS')

r['hold_samples'][0][2]['because'] = 'Recovery held because this schedule crashed the service.'
check('rule3-claims-cause-fail', judge(r), 'FAIL', 'claims unproven causation')

r['hold_samples'][0][2]['because'] = 'brand new unclassified message from candidate'
check('rule3-unlisted-message-inconclusive', judge(r), 'INCONCLUSIVE', 'unclassified message')

r['status_messages'] = {'brand new unclassified message from candidate': 'observed_fact'}
check('rule3-custom-table-override-pass', judge(r), 'PASS')

# 14d. Rule 4: save-time window assignment (exited < 60, saved > 60 moves to settlement; straddling gives [min, max])
r = make_base_A()
d58 = (A + 58) * 1000
for a in r['history']['fast']['attempts']:
    if a['due'] == d58: a['begun'] = int((A + 59.72) * 1000); a['ended'] = int((A + 59.93) * 1000)
for l in r['ledger']['fast']:
    if int(l[1]) == d58: l[2] = str(int((A + (59.73 if l[0] == 'S' else 59.93)) * 1000))
r['brackets']['fast:58'] = [60.05, 60.15]
res_r4 = judge(r)
check('rule4-save-after-cutoff-pass', res_r4, 'PASS')
tests.append(('rule4-save-after-cutoff-counts', res_r4['metrics']['fast']['saved_count'] == 29 and res_r4['settlement_metrics']['fast']['saved_count'] == 1, res_r4))

r['brackets']['fast:58'] = [59.95, 60.05]
res_r4b = judge(r)
check('rule4-save-straddling-cutoff-pass', res_r4b, 'PASS')
tests.append(('rule4-save-straddling-bounds', res_r4b['metrics']['fast']['saved_count'] == [29, 30] and res_r4b['settlement_metrics']['fast']['saved_count'] == [0, 1], res_r4b))

# 14e. Final H.waiting read after final durability kill (attempt launched between window_end and extra_kill_ts)
r = make_base_C()
d51 = (A + 51) * 1000
r['window_end'] = 62.08
r['extra_kill_ts'] = [62.40]
r['history_read'] = {'short4': [62.65, 62.66]}
r['history']['short4']['gaps'][0]['last'] = (A + 48) * 1000
r['history']['short4']['awaiting'] = [(A + 54) * 1000, (A + 57) * 1000, (A + 60) * 1000]
r['history']['short4']['occurrences'].append({'due': d51, 'state': 'open', 'reason': None, 'accepted': int((A + 52.10) * 1000)})
r['history']['short4']['attempts'].append({'due': d51, 'state': 'interrupted', 'begun': int((A + 62.14) * 1000)})
r['ledger']['short4'].append(['S', str(d51), str(int((A + 62.145) * 1000)), f'short4/{iso_utc(d51)}', iso_utc(d51)])
r['history']['short4']['waiting'] = {'due': d51, 'next': 'recovery', 'until': None, 'because': 'no place'}
check('rule2-final-waiting-after-post-kill-pass', judge(r), 'PASS')

passed = sum(1 for _, ok, _ in tests if ok)
print(f'test_judge: {passed}/{len(tests)} passed')
sys.exit(0 if passed == len(tests) else 1)
