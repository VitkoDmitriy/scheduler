"""Inventory and mapping of retained evidence. No service comparisons."""
import json,gzip,collections
from pathlib import Path
from cases import R
rows=list(map(json.loads,gzip.open("regression_final3.jsonl.gz")))
old=collections.Counter((r['disposition_in_final3'],r['expected']) for r in rows)
assert old=={('incorrect verdict','FAIL'):52,('incorrect verdict','PASS'):9,('wrong save period','PASS'):3}
def group(k):
    if k.endswith(('-reserve','-unsaved')) or k=='A-async-False':return 'G1'
    if k.endswith('-stale'):return 'G2'
    if k.endswith(('-after','-near')) or k=='A-split-True':return 'G3'
    if k.endswith(('-neutral','-assign')):return 'G4'
    if k.startswith(('poll-','C-delay-')):return 'G5'
    raise ValueError(k)
groups=collections.defaultdict(list)
for o in rows: groups[group(o['key'])].append(o)
assert len({o['key'] for o in rows})==64 and list(map(len,groups.values()))==[33,16,5,6,4]
detail=[
 ('G1','33 plus 24.1 and 24.2a','Next accepted while the old command runs, or after E but before persistence. A 4 ms reversal was waived.','O01 O02 X13 T01 T02','Replay the open occurrence before the next transaction, cross-check E and the recorded exit. Even a 4 ms proved reversal fails. Waiting for a lock is legal.','Timing ambiguity alone never proves a violation. Hidden stale reads with identical effects are unobservable. Q04 separately covers launch under uncertainty.'),
 ('G2','16','Accepted an older date although a newer one had passed.','O03 T08','Compare due with the decision under the previous committed state. A delayed INSERT can be legal.','An invented but consistent decision timestamp cannot be independently validated by the record. Q03 tests latest work externally.'),
 ('G3','5 plus 24.2b/c','Wrong window for late results, or lower bound ignores the service exit when deciding deadline or total.','Z01 X01 X11 X18 X02','Require published exit consistency, dated commit and a visibility witness. Never score by shell E alone. Retain bounds and distinguish lifetime, steady and settlement.','If no witness decides the cutoff, report a range. Only a consequential uncertainty makes the run inconclusive. Q13 keeps public bracketing.'),
 ('G4','6','Unsupported blame accepted or explicit ignorance rejected.','M01 M06','Read the full claim in its interrupted schedule context. Distinguish fact, marked suspicion and certainty.','Manual judgment, only captured text. Q11 can consider structured reasons. No API change.'),
 ('G5','4','True answers rejected because later changes occurred in transit.','M10 M11 X28','Use the feasible read interval from request send to response receipt. Fail only a proved impossible wait.','One-second sampling can miss changes. Q13 needs timed overlapping requests.'),
 ('G6','24.3','A later accepted wait with earlier occurrence still open in a single answer, or an unsaved wait published by a cache.','M02 M04 G03','Check same-answer consistency and match reported waits to accepted occurrences. Unaccepted dates may legitimately be awaiting.','Cannot catch an unsampled transient. Q03/Q05 and Q13 need directed reads at transitions.'),
 ('G7','24.4','Wrong key on recovery after the window.','K03 K02','Read all physical starts through final restart. Bind original key and due independently.','A ledger proves a command reached its logging line. Q02/Q13 check public recovery.'),
 ('G8','24.5','A deletion gap called paused.','G02','Read deletion, previous state, covered dates and stated reason together.','Manual reason review required. Q05/Q13 check pause and deletion publicly.'),
 ('G9','24.6','Duration includes downtime and previous attempts.','H03','Compare reported duration with this physical S and E plus real launch and exit bounds.','Near-boundary durations need clock and process evidence. Q07/Q13 check actual execution time.')]
index={r[0]:r for r in R}
with open('trace.md','w') as f:
 print('# Trace from the 64 retained histories and the six findings\n',file=f)
 print('The compressed original is unchanged. Of 61 verdict errors, 52 expected failure and nine expected success. Three further successes had wrong figures. Preserve all verdicts, including the harmless uncertain periods. 24.n means Q08-architect-review-24 finding n. Finding 2 spans G1 and G3. The nonblocking duplicate diagnostic is outside these six.\n',file=f)
 print('| Group | Originals | Mistake | New cases and expected outcomes | Evidence and reason | Limit and other coverage |\n|---|---|---|---|---|---|',file=f)
 for id,count,d,tests,why,lim in detail:
    result=', '.join(k+' '+index[k][5] for k in tests.split())
    print('| '+' | '.join((id,count,d,result,why,lim))+' |',file=f)
 print('\nThe same predecessor, latest-date, late-settlement, language or transport relation recurs at different dates. Test each distinct relation rather than reclassifying the old histories. Original scores below remain binding for those recordings. A new representative has its own totals.\n',file=f)
 print('| Row | Original ID | Original expected | Error | Group | Original reason |\n|---|---|---|---|---|---|',file=f)
 for i,r in enumerate(rows,1):
    ef=r.get('expected_figures'); fig='' if not ef else ' fast '+str(ef['common_saved'])+' common, '+str(ef['settle_saved'])+' settlement'
    print('| '+' | '.join([str(i),r['key'],r['expected']+fig,r['disposition_in_final3'],group(r['key']),r['reason']])+' |',file=f)
print(old, len(detail),'groups')

