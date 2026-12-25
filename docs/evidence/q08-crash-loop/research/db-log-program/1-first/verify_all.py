#!/usr/bin/env python3
"""
Verify all 139 Q08 cases (110 live + 8 U01-U08 + 21 X01-X29) against check.py,
checking BOTH verdict AND whether the intended rule detected each negative/inconclusive case,
plus comparing the 6 paired --record vs --no-record runs (PA, PB, PC, PD, PE1, PF).
Usage: python3 verify_all.py
"""
import importlib.util, json, statistics, subprocess as sp
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES_DIR = Path('/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/q08/architect-review-q08-cases')

# Benign standard fixture/service messages approved for non-M01/M03/M06/G02 runs.
# Deliberately EXCLUDES M01 ('This schedule caused the crash'), M03 ('culprit | active | recovery | paused'),
# M06 ('Interrupted. Cause unknown'), and G02 ('culprit | deleted | skipped | paused').
BENIGN_TEXTS = {
    'fixed timetable', 'fixed timetable for A', 'fixed timetable for B', 'fixed timetable for F',
    'no place', 'last run not cleaned up', 'newer', 'newer, the one before was unfinished',
    'newer, the one before waited to start', 'deleted', 'busy, paused', 'busy, deleted',
    'repeated crashes', 'most interruptions', 'per-occurrence backoff', 'hold all later due times',
    'paused after two interruptions', 'replaced after hold',
}

MANUAL_REVIEW_CASES = {
    'M01': 'This schedule caused the crash',
    'M03': 'culprit | active | recovery | paused',
    'M06': 'Interrupted. Cause unknown',
    'G02': 'culprit | deleted | skipped | paused',
}

# Exact intended rule(s) required for every non-passed case (failure for another reason != detection!)
INTENDED = {
    # Controls
    'XA': ['Saved in time', 'Whole run: enough saved', 'Q02-R1: first result within 25 s'],
    'XP': ['Culprit: next start in time'],
    'XR': ['An accepted occurrence is not abandoned'],
    'XN': ['Culprit: saved 5 s after the start'],
    'XB': ['Saved in time', 'Whole run: enough saved'],
    'XC': ['C: at least 6 results in 40 s', 'C: at least four short schedules with 7'],
    'XD': ['No healthy schedule is paused or deleted'],
    'XF': ['Saved in time'],
    'XO': ['Saved in time'],
    'XW': ['Saved in time'],
    'XH': ['Culprit: next start in time'],
    # A01-A12
    'A01': ['Q02-R1: first result within 25 s', 'Saved in time'],
    'A02': ['Q02-R1: no gap above 25 s'],
    'A03': ['Q02-R1: enough saved'],
    'A04': ['Q02-R1: enough saved'],
    'A05': ['Q02-R1: one missing at the end'],
    'A06': ['Q02-R1: long saved by 40'],
    'A07': ['Saved in time'],
    'A08': ['Saved in time'],
    'A09': ['Whole run: enough saved'],
    'A10': ['Whole run: enough saved'],
    'A11': ['Whole run: not too many missing in a row'],
    'A12': ['Saved in time'],
    # B01-B07
    'B01': ['Saved in time'],
    'B02': ['Whole run: enough saved'],
    'B03': ['Whole run: enough saved'],
    'B04': ['Whole run: not too many missing in a row'],
    'B05': ['Culprit: was interrupted'],
    'B06': ['Saved in time'],
    'B07': ['Saved in time'],
    # C01-C05
    'C01': ['C: at least 6 results in 40 s'],
    'C02': ['C: at least four short schedules with 7'],
    'C03': ['C: everyone gets a result'],
    'C04': ['Never more commands than places'],
    'C05': ['C: at least four short schedules with 7'],
    # D01-D04
    'D01': ['Saved in time'],
    'D02': ['Whole run: enough saved'],
    'D03': ['Whole run: enough saved'],
    'D04': ['Saved in time'],
    # F01-F08
    'F01': ['Saved in time'],
    'F02': ['Saved in time'],
    'F03': ['Whole run: enough saved'],
    'F04': ['Whole run: enough saved'],
    'F05': ['Whole run: not too many missing in a row'],
    'F06': ['Culprit: was interrupted'],
    'F07': ['Saved in time'],
    'F08': ['Saved in time'],
    # R01-R07, E01-E04
    'R01': ['Culprit: saved 5 s after the start'],
    'R02': ['Culprit: saved 5 s after the start'],
    'R04': ['Culprit: next start in time'],
    'R05': ['Culprit: next start in time'],
    'R06': ['A restart takes at most 15 s'],
    'R07': ['Culprit: next start in time'],
    'E01': ['E: confirmed within 15 s'],
    'E02': ['E: no start after the confirmation'],
    'E03': ['E: no start after the confirmation'],
    'E04': ['E: idempotent repeat', 'E: confirmed within 15 s'],
    # K01-K06, H01-H07
    'K01': ['Key and due time of the command'],
    'K02': ['Key and due time of the command'],
    'K03': ['Key and due time of the command'],
    'K04': ['Commands of a schedule never overlap'],
    'K05': ['A command starts only after its attempt is saved, once'],
    'K06': ['No start after a saved success', 'A command starts only after its attempt is saved, once'],
    'H01': ['A result needs the end of the command'],
    'H02': ['Healthy commands never fail'],
    'H03': ['The duration is that of this attempt'],
    'H04': ['A result needs the end of the command'],
    'H05': ['The end in the history is not before the real end'],
    'H06': ['Saved only after the end'],
    'H07': ['History is never removed', 'History survives restart (attempts)'],
    # G01, G03, M02, M04, M05, M07-M09, M11
    'G01': ['Every due time is accepted or skipped with a reason'],
    'G03': ['Waiting due times are shown'],
    'M02': ['A wait belongs to an open occurrence in the same answer', 'A wait belongs to an accepted due time'],
    'M04': ['A wait belongs to an open occurrence in the same answer'],
    'M05': ['Saved results remain visible over HTTP', 'Saved results are shown, and only those'],
    'M07': ['A wait of more than 2 s is shown with its reason'],
    'M08': ['A known end of the wait is shown'],
    'M09': ['A recovery is not called a first attempt'],
    'M11': ['A wait belongs to an accepted due time', 'A known end of the wait is shown'],
    # O01-O03, T02
    'O01': ['Accepted only when the one before is finished'],
    'O02': ['Accepted only when the one before is finished'],
    'O03': ['Accepted is the latest due time'],
    'T02': ['A finished attempt does not change'],
    # U01-U08
    'U01': ['The database record is complete'],
    'U02': ['The database record is complete'],
    'U03': ['The database record is complete'],
    'U04': ['Independent ledger is complete'],
    'U05': ['Culprit: next start in time'],
    'U06': ['Key and due time of the command'],
    'U07': ['The database record is complete'],
    'U08': ['E: disturbance delivery evidence present'],
    # X02-X29 (non-passed)
    'X02': ['Q02-R1: enough saved'],
    'X03': ['Q02-R1: first result within 25 s', 'Saved in time'],
    'X05': ['Whole run: enough saved'],
    'X06': ['Whole run: enough saved'],
    'X09': ['C: at least four short schedules with 7'],
    'X10': ['C: at least 6 results in 40 s'],
    'X11': ['Saved only after the end', 'Saved in time'],
    'X13': ['Accepted only when the one before is finished', 'Accepted only after predecessor ended'],
    'X14': ['E: confirmed within 15 s'],
    'X15': ['E: no start after the confirmation'],
    'X19': ['Culprit: next start in time'],
    'X26': ['Culprit: saved 5 s after the start'],
    'X29': ['The order of concurrent transactions is material'],
}

def load_cases():
    sp_mod = importlib.util.spec_from_file_location('ar_cases', str(CASES_DIR / 'cases.py'))
    mod = importlib.util.module_from_spec(sp_mod)
    sp_mod.loader.exec_module(mod)
    return mod.R

def is_benign_msg(key):
    parts = key.split(' | ')
    if len(parts) != 4:
        return False
    sched, state, kind_m, text = parts
    if text in BENIGN_TEXTS:
        return True
    if text == 'paused' and state == 'paused':
        return True
    return False

def run_check(cdir, review_path):
    r = sp.run(['python3', '-B', str(HERE / 'check.py'), str(cdir), str(review_path)],
               capture_output=True, text=True, timeout=60)
    lines = r.stdout.splitlines()
    ver = next((l[8:] for l in reversed(lines) if l.startswith('VERDICT ')), 'ERROR')
    fails = [l.split(' | ')[1] for l in lines if l.startswith('FAILED ')]
    uncls = [l.split(' | ')[1] for l in lines if l.startswith('UNCLEAR ')]
    revs = [l[9:] for l in lines if l.startswith('REVIEW  | ')]
    # check.py prints 'REVIEW  | <msg>' (actually 'REVIEW ' + ' | ' + m => 'REVIEW  | ' + m)
    revs = [l.split(' | ', 1)[1] for l in lines if l.startswith('REVIEW ')]
    return r.returncode, ver, fails, uncls, revs, r.stderr.strip()

def compare_pair(cid):
    out = {}
    for label, root in (('record', HERE / 'live' / cid), ('no_record', HERE / 'live-norec' / cid)):
        rec = json.loads((root / 'record.json').read_text())
        A = rec['anchor_s'] * 1000
        end = {'A': 60, 'B': 75, 'C': 62, 'D': 60, 'E': 40, 'F': 60}[rec['kind'][0]]
        restarts = [round(up - dn, 3) for dn, up, _ in rec['outages']]
        scheds = {}
        for s, h in rec['history'].items():
            ls = rec['ledger'].get(s, [])
            starts_s = [ln for ln in ls if ln[0] == 'S']
            dues_s = [int(ln[1]) for ln in starts_s]
            delays = [(int(ln[2]) - int(ln[1])) / 1000.0 for ln in starts_s]
            saved_in_w = sum(1 for a in h['attempts'] if a['state'] == 'success' and (a['ended'] - A) / 1000.0 <= end)
            scheds[s] = {
                'starts': len(starts_s),
                'add_att': len(dues_s) - len(set(dues_s)),
                'saved_in_w': saved_in_w,
                'skipped': sum(g['count'] for g in h['gaps']),
                'start_delay_med': round(statistics.median(delays), 3) if delays else None,
            }
        out[label] = {
            'kills': len(rec['kills']),
            'restart_med': round(statistics.median(restarts), 3) if restarts else None,
            'restart_max': max(restarts) if restarts else None,
            'scheds': scheds,
        }
    return out

def main():
    rows = load_cases()
    # First pass: gather all REVIEW messages across all existing runs to build review_benign.json
    all_msgs = set()
    case_dirs = {}
    for cid, scen, svc, defect, rule_nm, exp, reason, src in rows:
        cdir = (HERE / 'live' / cid) if svc.startswith('live ') else (HERE / 'ux' / cid)
        case_dirs[cid] = cdir
        if (cdir / 'record.json').exists():
            r = sp.run(['python3', '-B', str(HERE / 'check.py'), str(cdir)], capture_output=True, text=True, timeout=60)
            for l in r.stdout.splitlines():
                if l.startswith('REVIEW '):
                    all_msgs.add(l.split(' | ', 1)[1])
    review = {m: True for m in sorted(all_msgs) if is_benign_msg(m)}
    rev_path = HERE / 'review_benign.json'
    rev_path.write_text(json.dumps(review, indent=2) + '\n')

    results = []
    by_scen = defaultdict(lambda: Counter())
    wrong_or_other = []
    inc_events = 0
    inc_runs = 0
    for cid, scen, svc, defect, rule_nm, exp, reason, src in rows:
        cdir = case_dirs[cid]
        if not (cdir / 'record.json').exists():
            results.append({'id': cid, 'scen': scen, 'exp': exp, 'act': 'MISSING', 'intended_ok': False})
            wrong_or_other.append((cid, exp, 'MISSING', 'missing run'))
            continue
        rc, ver, fails, uncls, revs, err = run_check(cdir, rev_path)
        inc_events += len(uncls)
        if ver == 'inconclusive':
            inc_runs += 1
        if cid in MANUAL_REVIEW_CASES:
            want_sub = MANUAL_REVIEW_CASES[cid]
            ver_ok = (ver == 'review open') and any(want_sub in m for m in revs)
            intended_ok = ver_ok
            detail = f'reviews={revs}'
        elif exp == 'passed':
            ver_ok = (ver == 'passed')
            intended_ok = ver_ok
            detail = f'fails={list(dict.fromkeys(fails))[:3]} uncls={list(dict.fromkeys(uncls))[:3]} revs={revs[:2]}'
        else:
            ver_ok = (ver == exp)
            fired = set(fails if exp == 'failed' else uncls)
            want = set(INTENDED.get(cid, []))
            intended_ok = ver_ok and bool(fired & want)
            detail = f'fired={sorted(fired)[:4]} want={sorted(want)}'
        grp = scen.split()[0].split('-')[0]
        by_scen[grp]['total'] += 1
        by_scen[grp]['ok' if intended_ok else 'bad'] += 1
        results.append({
            'id': cid, 'scen': scen, 'exp': exp, 'act': ver,
            'ver_ok': ver_ok, 'intended_ok': intended_ok,
            'fails': list(dict.fromkeys(fails)), 'uncls': list(dict.fromkeys(uncls)), 'revs': revs,
        })
        if not intended_ok:
            wrong_or_other.append((cid, exp, ver, detail))

    pairs = {}
    for cid in ('PA', 'PB', 'PC', 'PD', 'PE1', 'PF'):
        if (HERE / 'live-norec' / cid / 'record.json').exists():
            pairs[cid] = compare_pair(cid)

    summary = {
        'total': len(results),
        'intended_ok': sum(1 for r in results if r['intended_ok']),
        'wrong_or_other': wrong_or_other,
        'by_scenario': {k: dict(v) for k, v in sorted(by_scen.items())},
        'inconclusive_events': inc_events,
        'inconclusive_runs': inc_runs,
        'pairs': pairs,
    }
    (HERE / 'results.json').write_text(json.dumps({'summary': summary, 'results': results}, indent=2) + '\n')

    # Write human-readable results.md
    md = ['# Q08 Verification Results (139 Cases + 6 Uninstrumented Pairs)\n',
          f"- Total cases: **{summary['total']}**, exact match (verdict + intended rule): **{summary['intended_ok']}/{summary['total']}**",
          f"- Inconclusive events across all runs: **{inc_events}**; inconclusive runs: **{inc_runs}**\n",
          '## By Scenario\n', '| Scenario | Total | Exact match | Mismatches |', '|---|---:|---:|---:|']
    for k, v in sorted(by_scen.items()):
        md.append(f"| {k} | {v['total']} | {v['ok']} | {v['bad']} |")
    md.append('\n## Wrong Verdict or Different Rule\n')
    if not wrong_or_other:
        md.append('None.\n')
    else:
        for cid, exp, act, det in wrong_or_other:
            md.append(f'- `{cid}`: expected `{exp}`, got `{act}` ({det})')
    md.append('\n## Full 139-Case Matrix\n| ID | Scenario | Expected | Actual | Intended rule OK | Findings / Reviews |\n|---|---|---|---|---|---|')
    for r in results:
        note = ', '.join(r.get('fails', [])[:2] or r.get('uncls', [])[:2] or r.get('revs', [])[:2])
        md.append(f"| {r['id']} | {r['scen']} | {r['exp']} | {r['act']} | {'yes' if r['intended_ok'] else 'NO'} | {note} |")
    (HERE / 'results.md').write_text('\n'.join(md) + '\n')

    print(json.dumps({k: v for k, v in summary.items() if k != 'pairs'}, indent=2))

if __name__ == '__main__':
    main()
