#!/usr/bin/env python3
"""
Instant unit tests for judge.py covering all 8 v6 gaps AND >= 2 fresh histories per rule
behind architect-review's 19 challenge histories (no Docker, runs in < 0.2 s).
"""
import copy, sys
from judge import judge, iso_utc

A = 1700000000  # fixed synthetic anchor epoch (s)

def make_base_A():
    """Minimal passing v6 Workload A history (crashes at 1, 4, 19, 44; culprit due=0 finishes at 82)."""
    rec = {
        'kind': 'A', 'anchor': A, 'window_end': 85.0,
        'kills': [[1.0, 0], [4.0, 0], [19.0, 0], [44.0, 0]],
        'extra_kill_ts': [],
        'outages': [[1.0, 1.5, False], [4.0, 4.5, False], [19.0, 19.5, False], [44.0, 44.5, False]],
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

    # Culprit: starts at 0, 3, 18, 43 (killed) and 80 (ends 82, saved 82.1); skipped 3..78
    for ts in [0.0, 3.0, 18.0, 43.0]:
        add_line_s('culprit', 0, ts)
    add_line_s('culprit', 0, 80.0)
    add_line_e('culprit', 0, 82.0)
    rec['brackets']['culprit:0'] = [82.05, 82.15]
    rec['history']['culprit'] = {
        'state': 'active',
        'occurrences': [{'due': A * 1000, 'state': 'success', 'reason': None}],
        'attempts': [{'due': A * 1000, 'state': 'interrupted', 'begun': int((A + ts - 0.01) * 1000)} for ts in [0.0, 3.0, 18.0, 43.0]]
                    + [{'due': A * 1000, 'state': 'success', 'begun': int((A + 79.99) * 1000)}],
        'gaps': [{'first': (A + 3) * 1000, 'last': (A + 78) * 1000, 'why': 'newer, the one before was unfinished'}],
        'awaiting': [],
    }
    # Healthy schedules: clean runs
    for name, p_s, dur_s in [('fast', 2, 0.2), ('medium', 6, 2.0), ('long', 30, 10.0)]:
        occs, atts = [], []
        for d_ in range(0, 60, p_s):
            t_start = d_ + (5.0 if d_ == 0 and name != 'fast' else 1.2 if name == 'medium' and d_ == 6 else 0.05)
            t_end = t_start + dur_s
            add_line_s(name, d_, t_start)
            add_line_e(name, d_, t_end)
            rec['brackets'][f'{name}:{d_}'] = [t_end + 0.02, t_end + 0.12]
            occs.append({'due': (A + d_) * 1000, 'state': 'success', 'reason': None})
            atts.append({'due': (A + d_) * 1000, 'state': 'success', 'begun': int((A + t_start - 0.01) * 1000)})
        rec['history'][name] = {'state': 'active', 'occurrences': occs, 'attempts': atts, 'gaps': [], 'awaiting': []}
    return rec

def make_base_E(kind='E-pause-down'):
    is_del = '-delete-' in kind
    is_lost = kind.endswith('-lost')
    return {
        'kind': kind, 'anchor': A, 'window_end': 40.0,
        'kills': [[1.4, 0]], 'extra_kill_ts': [], 'outages': [[1.4, 2.0, False]],
        'history': {
            'culprit': {
                'state': 'deleted' if is_del else 'paused',
                'occurrences': [{'due': A * 1000, 'state': 'unknown' if is_del else 'open', 'reason': 'deleted' if is_del else None}],
                'attempts': [{'due': A * 1000, 'state': 'interrupted', 'begun': A * 1000}],
                'gaps': [], 'awaiting': [],
            },
            'fast': {'state': 'active', 'occurrences': [], 'attempts': [], 'gaps': [], 'awaiting': []},
            'medium': {'state': 'active', 'occurrences': [], 'attempts': [], 'gaps': [], 'awaiting': []},
            'long': {'state': 'active', 'occurrences': [], 'attempts': [], 'gaps': [], 'awaiting': []},
        },
        'ledger': {
            'culprit': [['S', str(A * 1000), str(int((A + 0.05) * 1000)), f'culprit/{iso_utc(A*1000)}', iso_utc(A * 1000)]],
            'fast': [], 'medium': [], 'long': [],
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

r = make_base_A()
r['kills'] = [[1.0, 0], [21.0, 0], [41.0, 0], [59.0, 0]]
r['outages'] = [[1.0, 2.0, False], [21.0, 22.0, False], [41.0, 42.0, False], [59.0, 60.0, False]]
r['window_end'] = 115.0
r['ledger']['culprit'] = [['S', str(A*1000), str(int((A+t)*1000)), f'culprit/{iso_utc(A*1000)}', iso_utc(A*1000)] for t in [0.0, 20.0, 40.0, 58.0, 110.0]] + [['E', str(A*1000), str(int((A+112.0)*1000)), '0']]
r['history']['culprit']['attempts'] = [{'due': A*1000, 'state': 'interrupted', 'begun': int((A+t-0.01)*1000)} for t in [0.0, 20.0, 40.0, 58.0]] + [{'due': A*1000, 'state': 'success', 'begun': int((A+109.99)*1000)}]
r['brackets']['culprit:0'] = [112.05, 112.15]
check('gap2-late-deadline-115s-pass', judge(r), 'PASS')
r2 = copy.deepcopy(r); r2['ledger']['culprit'] = r2['ledger']['culprit'][:-2]; r2['history']['culprit']['attempts'].pop(); r2['history']['culprit']['occurrences'][0]['state'] = 'open'; del r2['brackets']['culprit:0']
check('gap2-late-deadline-115s-fail', judge(r2), 'FAIL', 'no next start')

r = make_base_A(); d63 = (A + 63) * 1000
r['kills'].append([84.0, 63]); r['outages'].append([84.0, 84.5, False])
r['history']['culprit']['occurrences'].append({'due': d63, 'state': 'open', 'reason': None})
r['history']['culprit']['attempts'].append({'due': d63, 'state': 'interrupted', 'begun': (A + 83) * 1000})
r['ledger']['culprit'].append(['S', str(d63), str(int((A + 83.0) * 1000)), f'culprit/{iso_utc(d63)}', iso_utc(d63)])
check('gap3-second-occ-no-retry-fail', judge(r), 'FAIL', 'culprit due=63 crash#1')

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
    ['S', str(d42), str(int((A + 41.90) * 1000)), f'medium/{iso_utc(d42)}', iso_utc(d42)],
    ['E', str(d42), str(int((A + 43.90) * 1000)), '0'],
    ['S', str(d42), str(int((A + 44.45) * 1000)), f'medium/{iso_utc(d42)}', iso_utc(d42)],
    ['E', str(d42), str(int((A + 46.45) * 1000)), '0'],
])
r['history']['medium']['attempts'] = [a for a in r['history']['medium']['attempts'] if a['due'] != d42] + [
    {'due': d42, 'state': 'interrupted', 'begun': int((A + 41.89) * 1000)},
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
check('gap6-culprit-5s-inconclusive', judge(r), 'INCONCLUSIVE', 'crosses start+5s')
r = make_base_A(); r['brackets']['culprit:0'] = [85.1, 85.2]
check('gap6-culprit-5s-definite-fail', judge(r), 'FAIL', 'saved >5s after start')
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

# === New histories: >= 2 per underlying rule behind the 19 review histories ===

# Rule 1: exact on-grid due instants & accepted-due matching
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

# Rule 2: 1-to-1 ledger <-> history attempt/interruption correspondence & S before E
r = make_base_A(); d0 = A * 1000
r['ledger']['medium'].insert(0, ['S', str(d0), str(int((A + 0.05) * 1000)), f'medium/{iso_utc(d0)}', iso_utc(d0)])
check('r2-healthy-lost-interruption-fail', judge(r), 'FAIL', 'missing attempts')

r = make_base_A(); d4 = (A + 4) * 1000
r['ledger']['fast'].append(['E', str(d4), str(int((A + 4.30) * 1000)), '0'])
check('r2-extra-orphan-E-fail', judge(r), 'FAIL', 'without preceding S')

# Rule 3: healthy outcomes everywhere (A & E) & durability of saved results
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

# Rule 4: occurrence uniqueness, gap consistency, non-stale awaiting
r = make_base_A()
r['history']['medium']['occurrences'].append({'due': (A + 60) * 1000, 'state': 'open', 'reason': None})
r['history']['medium']['occurrences'].append({'due': (A + 66) * 1000, 'state': 'open', 'reason': None})
check('r4-two-open-healthy-fail', judge(r), 'FAIL', '2 open occurrences')

r = make_base_A()
r['history']['culprit']['gaps'][0]['first'] = A * 1000  # overlaps accepted due=0
check('r4-gap-overlaps-accepted-fail', judge(r), 'FAIL', 'overlaps accepted')

r = make_base_A(); d48 = (A + 48) * 1000
r['history']['medium']['occurrences'] = [o for o in r['history']['medium']['occurrences'] if o['due'] != d48]
r['history']['medium']['attempts'] = [a for a in r['history']['medium']['attempts'] if a['due'] != d48]
r['ledger']['medium'] = [l for l in r['ledger']['medium'] if int(l[1]) != d48]
del r['brackets']['medium:48']
r['history']['medium']['gaps'].append({'first': d48, 'last': d48, 'why': 'paused'})
check('r4-paused-gap-in-A-fail', judge(r), 'FAIL', 'impossible gap reason')

r = make_base_A()
r['history']['medium']['awaiting'] = [(A + 60) * 1000]  # no open occurrence!
check('r4-awaiting-without-open-fail', judge(r), 'FAIL', 'no open occurrence')

# Rule 5: Workload E pause/delete occurrence transitions & variant proof
r = make_base_E('E-pause-down')
r['history']['culprit']['occurrences'][0]['state'] = 'not started'
check('r5-pause-marks-not-started-fail', judge(r), 'FAIL', 'pause closed owed occurrence')

r = make_base_E('E-delete-down')
r['history']['culprit']['occurrences'][0]['reason'] = None
check('r5-delete-missing-reason-fail', judge(r), 'FAIL', 'missing deletion reason')

r = make_base_E('E-delete-lost')
r['e_stats']['killed_on_reply'] = False
r['e_stats']['errors_before_confirm'] = ['status-503']
check('r5-delete-lost-fake-503-fail', judge(r), 'FAIL', 'killed_on_reply=False')

# Rule 6: bracketed launch timing [begun, ledger_S] for culprit spacing
# Crash 4 at 44.0 (outage 44..44.5), trouble_up(1..44) = 43 - 1.5 = 41.5 -> deadline = 44.5 + 41.5 = 86.0
r = make_base_A()
r['window_end'] = 92.0
r['history']['culprit']['attempts'][-1]['begun'] = int((A + 85.98) * 1000)
r['ledger']['culprit'][-2][2] = str(int((A + 86.02) * 1000))
r['ledger']['culprit'][-1][2] = str(int((A + 88.02) * 1000))
r['brackets']['culprit:0'] = [88.05, 88.15]
check('r6-final-launch-bracket-inconclusive', judge(r), 'INCONCLUSIVE', 'launch bracket')

# Crash 2 at 4.0 (outage 4..4.5), allowed = 25.0 -> deadline = 29.5; both begun=29.52 and S=29.55 > 29.5 -> FAIL
r = make_base_A()
r['kills'][2][0] = 30.55; r['outages'][2] = [30.55, 31.05, False]
r['history']['culprit']['attempts'][2]['begun'] = int((A + 29.52) * 1000)
r['ledger']['culprit'][2][2] = str(int((A + 29.55) * 1000))
check('r6-both-bounds-past-limit-fail', judge(r), 'FAIL', 'waited 25.02s > 25.0s up')

# Rule 7: public hold-reason snapshots during culprit waits > 5 s
r = make_base_A()
r['culprit_snapshots'] = []  # waited 13.5 s, 23.5 s, 35.5 s without any visible reason!
check('r7-hidden-hold-no-reason-fail', judge(r), 'FAIL', 'without visible reason')

r = make_base_A()
r['culprit_snapshots'] = [
    [10.0, {'due': A * 1000, 'next': 'recovery', 'because': 'fixed timetable for A', 'until': (A + 18) * 1000}],
    [25.0, {'due': A * 1000, 'next': 'recovery', 'because': 'fixed timetable for A', 'until': (A + 43) * 1000}],
    [55.0, {'due': A * 1000, 'next': 'recovery', 'because': 'fixed timetable for A', 'until': (A + 80) * 1000}],
]
check('r7-visible-hold-reason-pass', judge(r), 'PASS')

r = copy.deepcopy(r)
r['culprit_snapshots'][1][1]['until'] = (A + 45) * 1000  # stated until 45 s, but launched at 43 s!
check('r7-launched-before-stated-until-fail', judge(r), 'FAIL', 'before stated until')

passed = sum(1 for _, ok, _ in tests if ok)
print(f'test_judge: {passed}/{len(tests)} passed')
sys.exit(0 if passed == len(tests) else 1)
