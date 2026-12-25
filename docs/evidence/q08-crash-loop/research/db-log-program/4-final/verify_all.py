#!/usr/bin/env python3
"""
Verify all 139 Q08 cases (110 live + 8 U01-U08 + 21 X01-X29), the 26 unsealed cases
(adapted/ and first/), the 13 targeted cases, and the 6 paired --record/--no-record runs
using check.py directly (zero duplicate comparison logic, zero blanket text approval).
Usage: python3 verify_all.py [REVIEW.json]
"""
import importlib.util, json, subprocess as sp, sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES_DIR = Path('/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/q08/architect-review-q08-cases')
V57 = Path('/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/q08/architect-review-q08-verify57')

INTENDED = {
    'XA': ['Saved in time', 'Whole run: enough saved', 'Q02-R1: first result within 25 s'],
    'XP': ['Culprit: next start in time'],
    'XR': ['An accepted occurrence is not abandoned'],
    'XN': ['Culprit: saved 5 s after the start'],
    'XB': ['Saved in time', 'Whole run: enough saved'],
    'XC': ['C: at least 6 results in 40 s', 'C: at least four short schedules with 7'],
    'XD': ['No healthy schedule is paused or deleted'],
    'XF': ['Saved in time'], 'XO': ['Saved in time'], 'XW': ['Saved in time'],
    'XH': ['Culprit: next start in time'],
    'A01': ['Q02-R1: first result within 25 s', 'Saved in time'],
    'A02': ['Q02-R1: no gap above 25 s'], 'A03': ['Q02-R1: enough saved'],
    'A04': ['Q02-R1: enough saved'], 'A05': ['Q02-R1: one missing at the end'],
    'A06': ['Q02-R1: long saved by 40'], 'A07': ['Saved in time'], 'A08': ['Saved in time'],
    'A09': ['Whole run: enough saved'], 'A10': ['Whole run: enough saved'],
    'A11': ['Whole run: not too many missing in a row'], 'A12': ['Saved in time'],
    'B01': ['Saved in time'], 'B02': ['Whole run: enough saved'], 'B03': ['Whole run: enough saved'],
    'B04': ['Whole run: not too many missing in a row'], 'B05': ['Culprit: was interrupted'],
    'B06': ['Saved in time'], 'B07': ['Saved in time'],
    'C01': ['C: at least 6 results in 40 s'], 'C02': ['C: at least four short schedules with 7'],
    'C03': ['C: everyone gets a result'], 'C04': ['Never more commands than places'],
    'C05': ['C: at least four short schedules with 7'],
    'D01': ['Saved in time'], 'D02': ['Whole run: enough saved'], 'D03': ['Whole run: enough saved'],
    'D04': ['Saved in time'],
    'F01': ['Saved in time'], 'F02': ['Saved in time'], 'F03': ['Whole run: enough saved'],
    'F04': ['Whole run: enough saved'], 'F05': ['Whole run: not too many missing in a row'],
    'F06': ['Culprit: was interrupted'], 'F07': ['Saved in time'], 'F08': ['Saved in time'],
    'R01': ['Culprit: saved 5 s after the start'], 'R02': ['Culprit: saved 5 s after the start'],
    'R04': ['Culprit: next start in time'], 'R05': ['Culprit: next start in time'],
    'R06': ['A restart takes at most 15 s'], 'R07': ['Culprit: next start in time'],
    'E01': ['E: confirmed within 15 s'], 'E02': ['E: no start after the confirmation'],
    'E03': ['E: no start after the confirmation'], 'E04': ['E: idempotent repeat', 'E: confirmed within 15 s'],
    'K01': ['Key and due time of the command'], 'K02': ['Key and due time of the command'],
    'K03': ['Key and due time of the command'], 'K04': ['Commands of a schedule never overlap'],
    'K05': ['A command starts only after its attempt is saved, once'],
    'K06': ['No start after a saved success', 'A command starts only after its attempt is saved, once'],
    'H01': ['A result needs the end of the command'], 'H02': ['Healthy commands never fail'],
    'H03': ['The duration is that of this attempt'], 'H04': ['A result needs the end of the command'],
    'H05': ['The end in the history is not before the real end'], 'H06': ['Saved only after the end'],
    'H07': ['History is never removed', 'History survives restart (attempts)'],
    'G01': ['Every due time is accepted or skipped with a reason'],
    'G02': ['Message contradicts observed state'], 'G03': ['Waiting due times are shown'],
    'M01': ['The message is true (reviewer)'],
    'M02': ['A wait belongs to an open occurrence in the same answer', 'A wait belongs to an accepted due time'],
    'M03': ['Message contradicts observed state'],
    'M04': ['A wait belongs to an open occurrence in the same answer'],
    'M05': ['Saved results remain visible over HTTP', 'Saved results are shown, and only those',
            'Saved attempt survives restart in API'],
    'M07': ['A wait of more than 2 s is shown with its reason'],
    'M08': ['A known end of the wait is shown'], 'M09': ['A recovery is not called a first attempt'],
    'M11': ['A wait belongs to an accepted due time', 'A known end of the wait is shown'],
    'O01': ['Accepted only when the one before is finished'], 'O02': ['Accepted only when the one before is finished'],
    'O03': ['Accepted is the latest due time'], 'T02': ['A finished attempt does not change'],
    'U01': ['The database record is complete'], 'U02': ['The database record is complete'],
    'U03': ['The database record is complete'], 'U04': ['Independent ledger is complete'],
    'U05': ['Culprit: next start in time'], 'U06': ['Key and due time of the command'],
    'U07': ['The database record is complete'], 'U08': ['E: disturbance delivery evidence present'],
    'X02': ['Q02-R1: enough saved'], 'X03': ['Q02-R1: first result within 25 s', 'Saved in time'],
    'X05': ['Whole run: enough saved'], 'X06': ['Whole run: enough saved'],
    'X09': ['C: at least four short schedules with 7'], 'X10': ['C: at least 6 results in 40 s'],
    'X11': ['Saved only after the end', 'Saved in time'],
    'X13': ['Accepted only when the one before is finished', 'Accepted only after predecessor ended'],
    'X14': ['E: confirmed within 15 s'], 'X15': ['E: no start after the confirmation'],
    'X19': ['Culprit: next start in time'], 'X26': ['Culprit: saved 5 s after the start'],
    'X29': ['The order of the transactions is known or does not matter'],
}

def run_check(cdir, rev_path=None):
    cmd = ['python3', '-B', str(HERE / 'check.py'), str(cdir)]
    if rev_path:
        cmd.append(str(rev_path))
    r = sp.run(cmd, capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        return {'verdict': 'CRASH', 'err': r.stderr.strip()[-200:], 'fails': [], 'uncls': [], 'revs': [], 'figs': []}
    lines = r.stdout.splitlines()
    ver = next((l[8:] for l in reversed(lines) if l.startswith('VERDICT ')), 'ERR')
    fails = list(dict.fromkeys(l.split(' | ')[1] for l in lines if l.startswith('FAILED ')))
    uncls = list(dict.fromkeys(l.split(' | ')[1] for l in lines if l.startswith('UNCLEAR ')))
    revs = [l.split(' | ', 1)[1] for l in lines if l.startswith('REVIEW ')]
    figs = [json.loads(l) for l in lines if l.startswith('{')]
    restarts = next((l for l in lines if l.startswith('restarts ')), '')
    return {'verdict': ver, 'fails': fails, 'uncls': uncls, 'revs': revs, 'figs': figs, 'restarts': restarts}

def main():
    rev_path = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    sp_mod = importlib.util.spec_from_file_location('ar_cases', str(CASES_DIR / 'cases.py'))
    mod = importlib.util.module_from_spec(sp_mod)
    sp_mod.loader.exec_module(mod)

    rows_out, devs, by_scen = [], [], defaultdict(Counter)
    all_revs = set()
    for cid, scen, svc, defect, rule_nm, exp, reason, src in mod.R:
        cdir = (HERE / 'live' / cid) if svc.startswith('live ') else (HERE / 'ux' / cid)
        if not (cdir / 'record.json').exists():
            rows_out.append({'id': cid, 'scen': scen, 'exp': exp, 'raw': 'MISSING', 'rev': 'MISSING', 'ok': False})
            devs.append((cid, exp, 'MISSING', 'missing'))
            continue
        raw = run_check(cdir)
        all_revs.update(raw['revs'])
        res = run_check(cdir, rev_path) if rev_path else raw
        ver = res['verdict']
        want = set(INTENDED.get(cid, []))
        fired = set(res['fails'] if exp == 'failed' else res['uncls'])
        ok = (ver == exp) and (exp == 'passed' or not want or bool(fired & want))
        grp = scen.split()[0].split('-')[0]
        by_scen[grp]['total'] += 1
        by_scen[grp]['ok' if ok else 'dev'] += 1
        rows_out.append({'id': cid, 'scen': scen, 'exp': exp, 'raw': raw['verdict'], 'rev': ver,
                         'ok': ok, 'fails': res['fails'], 'uncls': res['uncls'], 'revs': res['revs']})
        if not ok:
            devs.append((cid, exp, ver, f"raw={raw['verdict']} F={res['fails'][:3]} U={res['uncls'][:3]} R={len(res['revs'])}"))

    # 26 unsealed (adapted/ and first/) and 13 targeted
    disp = {l.split('\t')[0]: l.split('\t')[1:] for l in (V57 / 'first-disposition.tsv').read_text().splitlines()}
    adapted = {}
    first26 = {}
    for i in range(1, 27):
        sid = f'S{i:02d}'
        d_ad = (V57 / 'adapted' / sid) if (V57 / 'adapted' / sid).exists() else (V57 / 'first' / sid)
        adapted[sid] = {'sealed': disp[sid][0], **run_check(d_ad)}
        first26[sid] = {'sealed': disp[sid][0], **run_check(V57 / 'first' / sid)}
    targeted = {d.name: run_check(d) for d in sorted((V57 / 'targeted').iterdir())
                if d.is_dir() and (d / 'record.json').exists()}

    # 6 paired --record vs --no-record using check.py output directly
    pairs = {}
    for cid in ('PA', 'PB', 'PC', 'PD', 'PE1', 'PF'):
        if (HERE / 'live' / cid / 'record.json').exists() and (HERE / 'live-norec' / cid / 'record.json').exists():
            pairs[cid] = {'record': run_check(HERE / 'live' / cid), 'no_record': run_check(HERE / 'live-norec' / cid)}

    out = {
        'total_139': len(rows_out), 'exact_ok_139': sum(r['ok'] for r in rows_out),
        'by_scenario': {k: dict(v) for k, v in sorted(by_scen.items())},
        'deviations_139': devs, 'unique_review_messages': sorted(all_revs),
        'cases_139': rows_out, 'adapted_26': adapted, 'first_26': first26,
        'targeted_13': targeted, 'pairs_6': pairs,
    }
    (HERE / 'results.json').write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps({
        'exact_ok_139': out['exact_ok_139'], 'total_139': out['total_139'],
        'deviations_139': devs, 'unique_reviews': len(all_revs),
        'adapted_counts': dict(Counter(v['verdict'] for v in adapted.values())),
        'first_counts': dict(Counter(v['verdict'] for v in first26.values())),
        'targeted_counts': dict(Counter(v['verdict'] for v in targeted.values())),
        'pairs_checked': sorted(pairs),
    }, indent=2))

if __name__ == '__main__':
    main()
