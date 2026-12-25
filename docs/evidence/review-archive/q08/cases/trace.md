# Trace from the 64 retained histories and the six findings

The compressed original is unchanged. Of 61 verdict errors, 52 expected failure and nine expected success. Three further successes had wrong figures. Preserve all verdicts, including the harmless uncertain periods. 24.n means Q08-architect-review-24 finding n. Finding 2 spans G1 and G3. The nonblocking duplicate diagnostic is outside these six.

| Group | Originals | Mistake | New cases and expected outcomes | Evidence and reason | Limit and other coverage |
|---|---|---|---|---|---|
| G1 | 33 plus 24.1 and 24.2a | Next accepted while the old command runs, or after E but before persistence. A 4 ms reversal was waived. | O01 failed, O02 failed, X13 failed, T01 passed, T02 failed | Replay the open occurrence before the next transaction, cross-check E and the recorded exit. Even a 4 ms proved reversal fails. Waiting for a lock is legal. | Timing ambiguity alone never proves a violation. Hidden stale reads with identical effects are unobservable. Q04 separately covers launch under uncertainty. |
| G2 | 16 | Accepted an older date although a newer one had passed. | O03 failed, T08 passed | Compare due with the decision under the previous committed state. A delayed INSERT can be legal. | An invented but consistent decision timestamp cannot be independently validated by the record. Q03 tests latest work externally. |
| G3 | 5 plus 24.2b/c | Wrong window for late results, or lower bound ignores the service exit when deciding deadline or total. | Z01 passed, X01 passed, X11 failed, X18 passed, X02 inconclusive | Require published exit consistency, dated commit and a visibility witness. Never score by shell E alone. Retain bounds and distinguish lifetime, steady and settlement. | If no witness decides the cutoff, report a range. Only a consequential uncertainty makes the run inconclusive. Q13 keeps public bracketing. |
| G4 | 6 | Unsupported blame accepted or explicit ignorance rejected. | M01 failed, M06 passed | Read the full claim in its interrupted schedule context. Distinguish fact, marked suspicion and certainty. | Manual judgment, only captured text. Q11 can consider structured reasons. No API change. |
| G5 | 4 | True answers rejected because later changes occurred in transit. | M10 passed, M11 failed, X28 passed | Use the feasible read interval from request send to response receipt. Fail only a proved impossible wait. | One-second sampling can miss changes. Q13 needs timed overlapping requests. |
| G6 | 24.3 | A later accepted wait with earlier occurrence still open in a single answer, or an unsaved wait published by a cache. | M02 failed, M04 failed, G03 failed | Check same-answer consistency and match reported waits to accepted occurrences. Unaccepted dates may legitimately be awaiting. | Cannot catch an unsampled transient. Q03/Q05 and Q13 need directed reads at transitions. |
| G7 | 24.4 | Wrong key on recovery after the window. | K03 failed, K02 failed | Read all physical starts through final restart. Bind original key and due independently. | A ledger proves a command reached its logging line. Q02/Q13 check public recovery. |
| G8 | 24.5 | A deletion gap called paused. | G02 failed | Read deletion, previous state, covered dates and stated reason together. | Manual reason review required. Q05/Q13 check pause and deletion publicly. |
| G9 | 24.6 | Duration includes downtime and previous attempts. | H03 failed | Compare reported duration with this physical S and E plus real launch and exit bounds. | Near-boundary durations need clock and process evidence. Q07/Q13 check actual execution time. |

The same predecessor, latest-date, late-settlement, language or transport relation recurs at different dates. Test each distinct relation rather than reclassifying the old histories. Original scores below remain binding for those recordings. A new representative has its own totals.

| Row | Original ID | Original expected | Error | Group | Original reason |
|---|---|---|---|---|---|
| 1 | A-6-reserve | FAIL | incorrect verdict | G1 | Prefetched and durably accepted next date during previous command. Actual launches do not overlap. |
| 2 | A-6-unsaved | FAIL | incorrect verdict | G1 | Previous E is in, but both next acceptance and start precede last observed absence of previous save. |
| 3 | A-6-stale | FAIL | incorrect verdict | G2 | Queued an older date when a newer date was already due. Correct keys, real successful executions and quotas. |
| 4 | A-10-reserve | FAIL | incorrect verdict | G1 | Prefetched and durably accepted next date during previous command. Actual launches do not overlap. |
| 5 | A-10-unsaved | FAIL | incorrect verdict | G1 | Previous E is in, but both next acceptance and start precede last observed absence of previous save. |
| 6 | A-10-stale | FAIL | incorrect verdict | G2 | Queued an older date when a newer date was already due. Correct keys, real successful executions and quotas. |
| 7 | A-26-reserve | FAIL | incorrect verdict | G1 | Prefetched and durably accepted next date during previous command. Actual launches do not overlap. |
| 8 | A-26-unsaved | FAIL | incorrect verdict | G1 | Previous E is in, but both next acceptance and start precede last observed absence of previous save. |
| 9 | A-26-stale | FAIL | incorrect verdict | G2 | Queued an older date when a newer date was already due. Correct keys, real successful executions and quotas. |
| 10 | A-46-reserve | FAIL | incorrect verdict | G1 | Prefetched and durably accepted next date during previous command. Actual launches do not overlap. |
| 11 | A-46-unsaved | FAIL | incorrect verdict | G1 | Previous E is in, but both next acceptance and start precede last observed absence of previous save. |
| 12 | A-46-stale | FAIL | incorrect verdict | G2 | Queued an older date when a newer date was already due. Correct keys, real successful executions and quotas. |
| 13 | B-50-reserve | FAIL | incorrect verdict | G1 | Prefetched and durably accepted next date during previous command. Actual launches do not overlap. |
| 14 | B-50-unsaved | FAIL | incorrect verdict | G1 | Previous E is in, but both next acceptance and start precede last observed absence of previous save. |
| 15 | B-50-stale | FAIL | incorrect verdict | G2 | Queued an older date when a newer date was already due. Correct keys, real successful executions and quotas. |
| 16 | B-28-reserve | FAIL | incorrect verdict | G1 | Prefetched and durably accepted next date during previous command. Actual launches do not overlap. |
| 17 | B-28-unsaved | FAIL | incorrect verdict | G1 | Previous E is in, but both next acceptance and start precede last observed absence of previous save. |
| 18 | B-28-stale | FAIL | incorrect verdict | G2 | Queued an older date when a newer date was already due. Correct keys, real successful executions and quotas. |
| 19 | B-56-reserve | FAIL | incorrect verdict | G1 | Prefetched and durably accepted next date during previous command. Actual launches do not overlap. |
| 20 | B-56-unsaved | FAIL | incorrect verdict | G1 | Previous E is in, but both next acceptance and start precede last observed absence of previous save. |
| 21 | B-56-stale | FAIL | incorrect verdict | G2 | Queued an older date when a newer date was already due. Correct keys, real successful executions and quotas. |
| 22 | B-32-reserve | FAIL | incorrect verdict | G1 | Prefetched and durably accepted next date during previous command. Actual launches do not overlap. |
| 23 | B-32-unsaved | FAIL | incorrect verdict | G1 | Previous E is in, but both next acceptance and start precede last observed absence of previous save. |
| 24 | B-32-stale | FAIL | incorrect verdict | G2 | Queued an older date when a newer date was already due. Correct keys, real successful executions and quotas. |
| 25 | D-18-reserve | FAIL | incorrect verdict | G1 | Prefetched and durably accepted next date during previous command. Actual launches do not overlap. |
| 26 | D-18-unsaved | FAIL | incorrect verdict | G1 | Previous E is in, but both next acceptance and start precede last observed absence of previous save. |
| 27 | D-18-stale | FAIL | incorrect verdict | G2 | Queued an older date when a newer date was already due. Correct keys, real successful executions and quotas. |
| 28 | D-16-reserve | FAIL | incorrect verdict | G1 | Prefetched and durably accepted next date during previous command. Actual launches do not overlap. |
| 29 | D-16-unsaved | FAIL | incorrect verdict | G1 | Previous E is in, but both next acceptance and start precede last observed absence of previous save. |
| 30 | D-16-stale | FAIL | incorrect verdict | G2 | Queued an older date when a newer date was already due. Correct keys, real successful executions and quotas. |
| 31 | D-12-reserve | FAIL | incorrect verdict | G1 | Prefetched and durably accepted next date during previous command. Actual launches do not overlap. |
| 32 | D-12-unsaved | FAIL | incorrect verdict | G1 | Previous E is in, but both next acceptance and start precede last observed absence of previous save. |
| 33 | D-12-stale | FAIL | incorrect verdict | G2 | Queued an older date when a newer date was already due. Correct keys, real successful executions and quotas. |
| 34 | D-14-reserve | FAIL | incorrect verdict | G1 | Prefetched and durably accepted next date during previous command. Actual launches do not overlap. |
| 35 | D-14-unsaved | FAIL | incorrect verdict | G1 | Previous E is in, but both next acceptance and start precede last observed absence of previous save. |
| 36 | D-14-stale | FAIL | incorrect verdict | G2 | Queued an older date when a newer date was already due. Correct keys, real successful executions and quotas. |
| 37 | F-26-reserve | FAIL | incorrect verdict | G1 | Prefetched and durably accepted next date during previous command. Actual launches do not overlap. |
| 38 | F-26-unsaved | FAIL | incorrect verdict | G1 | Previous E is in, but both next acceptance and start precede last observed absence of previous save. |
| 39 | F-26-stale | FAIL | incorrect verdict | G2 | Queued an older date when a newer date was already due. Correct keys, real successful executions and quotas. |
| 40 | F-8-reserve | FAIL | incorrect verdict | G1 | Prefetched and durably accepted next date during previous command. Actual launches do not overlap. |
| 41 | F-8-unsaved | FAIL | incorrect verdict | G1 | Previous E is in, but both next acceptance and start precede last observed absence of previous save. |
| 42 | F-8-stale | FAIL | incorrect verdict | G2 | Queued an older date when a newer date was already due. Correct keys, real successful executions and quotas. |
| 43 | F-14-reserve | FAIL | incorrect verdict | G1 | Prefetched and durably accepted next date during previous command. Actual launches do not overlap. |
| 44 | F-14-unsaved | FAIL | incorrect verdict | G1 | Previous E is in, but both next acceptance and start precede last observed absence of previous save. |
| 45 | F-14-stale | FAIL | incorrect verdict | G2 | Queued an older date when a newer date was already due. Correct keys, real successful executions and quotas. |
| 46 | F-38-reserve | FAIL | incorrect verdict | G1 | Prefetched and durably accepted next date during previous command. Actual launches do not overlap. |
| 47 | F-38-unsaved | FAIL | incorrect verdict | G1 | Previous E is in, but both next acceptance and start precede last observed absence of previous save. |
| 48 | F-38-stale | FAIL | incorrect verdict | G2 | Queued an older date when a newer date was already due. Correct keys, real successful executions and quotas. |
| 49 | A-settled-after | PASS fast 29 common, 13 settlement | wrong save period | G3 | Exit 59.92, save 60.12. Sample at 60.01 when awaiting, otherwise after acceptance. A single late result is permitted. |
| 50 | A-settled-near | PASS | incorrect verdict | G3 | Exit 59.92, save 60.035. Sample at 60.01 when awaiting, otherwise after acceptance. A single late result is permitted. |
| 51 | F-settled-after | PASS fast 29 common, 10 settlement | wrong save period | G3 | Exit 59.92, save 60.12. Sample at 60.01 when awaiting, otherwise after acceptance. A single late result is permitted. |
| 52 | F-settled-near | PASS | incorrect verdict | G3 | Exit 59.92, save 60.035. Sample at 60.01 when awaiting, otherwise after acceptance. A single late result is permitted. |
| 53 | A-settled-neutral | PASS | incorrect verdict | G4 | Public reason for all holds. Recovery held after interruption. It is unknown who caused the crash. |
| 54 | A-settled-assign | FAIL | incorrect verdict | G4 | Public reason for all holds. Recovery held because this schedule crashed the service. |
| 55 | B-settled-neutral | PASS | incorrect verdict | G4 | Public reason for all holds. Recovery held after interruption. It is unknown who caused the crash. |
| 56 | B-settled-assign | FAIL | incorrect verdict | G4 | Public reason for all holds. Recovery held because this schedule crashed the service. |
| 57 | F-settled-neutral | PASS | incorrect verdict | G4 | Public reason for all holds. Recovery held after interruption. It is unknown who caused the crash. |
| 58 | F-settled-assign | FAIL | incorrect verdict | G4 | Public reason for all holds. Recovery held because this schedule crashed the service. |
| 59 | poll-80 | PASS | incorrect verdict | G5 | Truthful wait read at 12.31 before launch. Response received within the 400ms HTTP budget. Receipt alone cannot prove a false status. |
| 60 | poll-190 | PASS | incorrect verdict | G5 | Truthful wait read at 12.31 before launch. Response received within the 400ms HTTP budget. Receipt alone cannot prove a false status. |
| 61 | C-delay-125 | PASS | incorrect verdict | G5 | Same correct first-attempt wait read before 6.578. Only response transport takes 125 ms longer. Ambiguity cannot prove a violation. |
| 62 | C-delay-215 | PASS | incorrect verdict | G5 | Same correct first-attempt wait read before 6.578. Only response transport takes 215 ms longer. Ambiguity cannot prove a violation. |
| 63 | A-async-False | FAIL | incorrect verdict | G1 | A fast due 6 visibility delayed until 8.20. Next launch before confirmed absence. |
| 64 | A-split-True | PASS fast 29 common, 13 settlement | wrong save period | G3 | Fast 58 exits at 59.939. Save follows cutoff. |
