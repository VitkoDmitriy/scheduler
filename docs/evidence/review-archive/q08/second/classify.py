"""Adjudication for final2. Preserve every prediction. Never supply reclassifications as program input."""
from groups import *
import csv
# ID, exact old forecast, actual, independent v7.1 reading, reason, relevance, call.
rationale={
'cutoff-before':'The live cutoff exports awaiting only. Extra synthetic accepted is inconsistent but admission time is verified from final history.',
'cutoff-state':'The live cutoff exports awaiting only. Launch evidence and final saves decide whether owed, not this synthetic phase.',
'cutoff-identity':'The cutoff does not export this synthetic due field. Verify from the accepted work in the final history.',
'cutoff-stale':'The poll lists a date already accepted and started before repair as still awaiting. Exclude every date already accepted by the sample, even when later settled.',
'end-without-start':'A crash intervenes between the only remaining S and E. Close unmatched S at every kill. Require a new physical S for the final E.',
'two-ends':'The complete ledger contains two E lines at the same time. A start from a previous life cannot pay for the second end. Match E once per live S.',
'failure-reason':'An exit 0 called a time limit contradicts the ledger and Q07. Validate the outcome description as well as success.',
'gap-lost':'Due 3 passed before even the first delete request at 5.007. Check coverage for E up to the earliest possible deletion. The comparison also loses one skip.',
'gap-owner':'The gap names another schedule. Check sched when supplied against the requested schedule before counting the explanation.',
'pause-identity':'Paused work is the original interrupted date. Require the wait to refer to that open occurrence.',
'pause-next':'The held schedule has an interrupted attempt. A first attempt misstates what pause preserved. Match waiting.next.',
'pause-not-visible':'A wait without an explanation hides why the owed occurrence cannot start. Validate the final wait as well as earlier samples.',
'rhythm':'The advertised period conflicts with registration and observed grid. Check a supplied period, even though the frozen grid still gives the right counts.',
'status':'The published exit is 1 while the only successful E is 0. State success alone is not a match under Measuring. Compare the actual result.',
'timeout':'The returned 100 ms attempt limit contradicts F’s 20 s and is shorter than the actual command. Validate the published limit against the workload.',
'wait-blame':'The status claims causation V7.1 forbids. Check the reason against the agreed vocabulary or review text directly. A nonempty string alone is insufficient.',
'wait-due':'A C wait is off grid. Validate named due in holds of healthy schedules too.',
'wait-next':'C has no configured retries. Check the cause for healthy waits too.',
'wait-owner':'A wait refers to a date whose result on that schedule was already visible. Validate all owners against their own due times and brackets.',
'wait-unannounced':'There is a fixed end to this wait, also visible in adjacent samples. Require until throughout a fixed wait.',
'wait-why':'This observed hold lacks a reason. A different poll with a reason cannot make it truthful. Validate each hold.',
'bad-duration':'Impossible negative duration violates Q07, but this field does not determine v7.1 save delay. Check the contract separately.',
'duplicate-id':'Distinct attempts with the same row identity violate the fixture contract. V7.1 tests occurrence keys, not opaque row identifiers.',
'no-code':'A success without a separately exposed code is incomplete under Q07. The E exit, success state and timings still supply the v7.1 observation.',
'no-end-time':'The missing public execution end is a contract omission. The independent E and save poll still supply the v7.1 timing evidence.',
}
def decide(c,g,v):
    if c['scope']=='contract':
        return 'prediction','note','PASS',rationale[g]
    if c['scope']=='history':
        if g in ['cutoff-identity','cutoff-before','cutoff-state']:
            return 'prediction','note','PASS',rationale[g]
        if g=='rhythm':
            return 'prediction','note','PASS',rationale[g]+' It is a contract defect outside v7.1 when the actual rhythm is unchanged.'
        return 'program','block','FAIL',rationale[g]
    if g=='duplicate-kill':
        return 'prediction','note','reject fixture','The live injector appends once per death. Repeating a kill row is not a repeated status poll. It spoils the alternating evidence unless explicitly deduplicated.'
    if g=='false-absence':
        return 'prediction','note','PASS','Unused last_without metadata is stale. The actual brackets have not changed, so they still settle this case.'
    if v['status']=='FAIL':
        return 'prediction','note','reject fixture','This inconsistent observer record is rejected already. My exact INCONCLUSIVE label was too specific. Treat a rejected injection or damaged record as unusable, not as a candidate failure.'
    return 'program','note','reject fixture','Observer evidence is incomplete or contradictory. Verify the fixture upstream rather than passing this recording. The injected edit is to collector-owned facts, not a service answer.'
summary=collections.Counter()
with open('disagreements.tsv','w') as f:
 t=csv.writer(f,delimiter='\t',lineterminator='\n')
 t.writerow('id scope predicted actual rule original_reason attribution priority assessed why'.split())
 for c,g,v in misses():
    owner,priority,status,why=decide(c,g,v)
    summary[c['scope'],owner,priority,status]+=1
    t.writerow([c['id'],c['scope'],c['expected'],v['status'],c['rule'],c['reason'],owner,priority,status,why])
assert sum(summary.values())==367
for k,n in sorted(summary.items()):print(*k,n)
