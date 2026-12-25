#!/usr/bin/env python3
"""
Verify all 64 permanent regression cases from architect-review-q08-final3
(61 incorrect verdicts + 3 wrong save-period figures).
Usage: python3 check_regressions.py
"""
import gzip, json, os, sys
from judge import judge

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, 'regression_final3.jsonl.gz')

total = 0
bad = 0
with gzip.open(PATH, 'rt') as f:
    for line in f:
        item = json.loads(line)
        total += 1
        res = judge(item['record'])
        got = res['status']
        ok = (got == item['expected'])
        fig_note = ''
        if ok and 'expected_figures' in item:
            ef = item['expected_figures']
            nm = ef['schedule']
            got_c = res['metrics'][nm]['saved_count']
            got_s = (res.get('settlement_metrics') or {}).get(nm, {}).get('saved_count')
            if got_c != ef['common_saved'] or got_s != ef['settle_saved']:
                ok = False
                fig_note = f' [FIG MISMATCH: want ({ef["common_saved"]},{ef["settle_saved"]}) got ({got_c},{got_s})]'
            else:
                fig_note = f' [saved=({got_c},{got_s})]'
        mark = 'OK' if ok else 'DIFF'
        if not ok:
            bad += 1
        print(f'{item["key"]:24s} expected={item["expected"]:12s} got={got:12s}{fig_note} [{mark}]')
        if not ok:
            print('   reason:', item['reason'])
            print('   details:', {k: res[k] for k in ('restart_failures', 'healthy_failures', 'culprit_spacing_failures', 'culprit_identity_failures', 'e_failures', 'inconclusive') if res[k]})

print(f'regression_final3: {total} cases, {bad} discrepancies')
sys.exit(0 if bad == 0 else 1)
