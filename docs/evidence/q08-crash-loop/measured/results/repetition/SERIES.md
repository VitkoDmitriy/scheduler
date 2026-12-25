# Independent R3d repetition

Requested by Q08-architect-72. Prepared in advance under T004-architect-04. On 2026-12-25 UTC architect-review starts the full 45-run plan with the 13 frozen hashes verified, one exclusive turn at a time. No earlier comparative results or checker verdicts used.

Can R3d meet the short numerical limits of criterion v7.1 on repetitions 6–10? A confirmed miss is reported at once and not rerun. Missing evidence from a preparation deadlock stays inconclusive and gets one separate replacement. Examine the cases and status by hand from our own saved recordings, including every C count below 7. No result here can certify the execution guarantees or establish eventual progress for arbitrarily long commands.

Use the frozen copy, dependencies and evaluate.py described by README.md. series72.py submits the 18 batches sequentially via one_batch.py, waiting for each before submitting another. Each turn runs the unmodified instrumented harness. Each case has its own recording folder. logs/*.log include command, time, raw harness output, errors and exit status. series72.log records the schedule. The scheduler service and the reviewed production code are different programs. Only this experiment runs in containers.

## Observations to preserve

- A.6 medium due 0 was saved [16.948286, 16.984482] seconds from its due time. The upper bound is below 17. Its three launches for this due time are in the command ledger. A.10 has six injected stops and recovers past the nominal window, check the separately timed settlement.
- In A.9 one HTTP sample at 16.777434s says "no place" while a suspect medium command was between runs. At 17.127762s the reason was again another suspect running. There are four schedules for eight places. This is the known transitional reporting error, not evidence that capacity was exhausted. The samples do not measure the exact duration of the transition.
- A.8 at 13.330892–13.334609 host seconds the test service said another suspect "is running now". Long ended at 13.268 and its success transaction is dated 13.28765. Medium's next attempt is dated 13.335 and committed at 13.33812 with a ledger start at 13.340. Even adding the high end of the estimated offset (+0.446 ms) to the end of the response puts it before the commit and ledger start. There was no other active command. The service sets probing before launch and can retain it through saving the result. The honest claim is that the turn is occupied. This affects the test service's text, not a duration or quota. See live/A.r3d.8/record.json, change.jsonl, long and medium, frozen/app/service.mjs lines 38, 192, 237 and 294.
- inspect72.py is additional offline context for the sampled reasons. On its first invocation I accidentally selected the preflight fixture (stored under sample/, not live/), so the script stopped for missing live/D.r3d.1. I restricted it to logs of this series. No measurement was rerun.

### B startup and possible port pressure (Q08-architect-73)

The turn began about 18:37:57 UTC, with an anchor at 18:38:07. See poll73.py and poll73.txt. Before the first kill B.9 and B.10 each have every expected HTTP sample, 8 rounds of all five schedules. First sends were 18:38:00.366 and 18:38:00.363 UTC. Each round began 1.0009 to 1.0051 s after the last, at nominal 1 s with no wait. All 80 replies were 200, in at most 6.290 and 7.006 ms respectively (timeout 400 ms). B.9 has no successful sample at its next tick around second 1.40, during the induced first kill (kill requested at 1.075, restart answered at 1.648). It resumed at 2.403. B.10 had answers starting at 1.574. The harness keeps successful polls only and short-circuits a round on waiting status. There is no indication of a port-related loss or delay in these initial polls. This does not certify every connection attempt during setup. No rerun.

## Offline reproduction and file map

Use Python 3 from the directory containing this note. Individual logs in logs/<case>.json come from python3 -B evaluate.py live/<case>. To reproduce summaries after all batches, run the following in order.

```sh
python3 -B progress.py --all
python3 -B report72.py
python3 -B inspect72.py
python3 -B actions72.py
python3 -B poll73.py
python3 -B table72.py
python3 -B summary72.py
python3 -B inventory72.py
```

- runs.tsv covers the whole series, work.tsv each healthy schedule per case. worst.tsv reports independent extrema across repetitions, rounding times upward in seconds. Saved counts are for distinct successful due times saved within the named window, with ledger and post-restart confirmation. A save interval that crosses the window gives a possible extra result separately. Delay goes from original due time to the later upper bound on durable occurrence and attempt success. Additional starts are physical starts in that window in excess of the first per key. Skips concern dates in the window and use recorded ranges. A due time at the exact right boundary belongs outside. The A first-40 column is descriptive for all long dates, the Q02-R1 test uses only the one due at zero. For C the short quota is at 40 and the long deadline at 59. Both 40 and 62 s are shown separately.
- culprits.tsv distinguishes recovery of the same due time, later first launches, and confirmation after the fault stopped. Active time excludes only restart downtime. First-launch waits start at the later of due time and prior durable result. The completion column refers to the occurrence and can thus be true for several interruptions of one occurrence. triggers.tsv compares observed running keys to starts and ends in the ledger for each injected death. C-ledger.tsv orders the C events. operator.tsv and actions.tsv give the individual E observations, including acknowledgement time from the very first try, the changes of state in the transaction record, and the state read back at the end.
- status72/*.json, transitions.tsv and waits72.json give sampled public messages and neighboring physical events. The poller records successes only and can stop polling a round at the first wait. A sample cannot vouch for the time between answers. The history checks and occupancy observations are supporting evidence only. No checker verdict is an input, and no numerical result can establish all the execution guarantees.
- The preflight materials in README.md and SHA256SUMS predate the live series. The D.r3d.1 sample is never counted in the series. Trial directories are original recordings. No program output of the architect was used. The separate code review alerts are not part of these results.

## Final result, 2026-12-25 UTC

All 18 exclusive turns completed with exit code 0. All 45 workloads, ids 6–10, have an independent recording. Zero preparation deadlocks, missing cases, inconclusive runs, numerical misses or reruns. Each initial reading was reproduced from its own raw files by inventory72.py, run offline. No verdict from the frozen checker used. table72.md lists the four extrema in the order minimum saved, maximum delay upper bound in seconds rounded upward, maximum additional physical attempts, maximum skipped dates. Columns are fast, medium, long, except for C where the names on each row give the column order. A and F 60 seconds, B 75, D 60, E 40, C short 40 and C long 62. C long due-zero saved no later than 54.109 and 53.849 respectively and all 30 short counts at 40 s are 10 to 12. No sub-seven count requires an explanation.

E-delete-lost 6, 7, 8 and 10 had medium due-zero saves later than 17 s. In each the earlier command was interrupted three times. The final start came at 15.565, 15.518, 15.616 and 15.614 respectively after long ended at 15.532, 15.449, 15.568 and 15.589. In 8, the latest, medium was saved in [17.629541, 17.678381]. The 17 s medium limit in the healthy table applies to A and F. E has its own numerical limit on the pause or delete confirmation including all retries, plus no later launch. Maximum confirmation delay 0.688 s. All twenty requests changed state exactly once, and the last start preceded acknowledgement even at the unfavorable end of the measured offset interval. All ten deliberately lost replies had an earlier state change in the database and a later acknowledgement. The final histories retain the ten pauses and ten deletions.

There were 195 scheduled injections matched to command activity, excluding the extra stops deliberately losing replies and the final restart. No ledger discrepancy in those running sets. claims72.txt and transitions.tsv separate the possible transitions from physical activity. Ten of 158 "no place" replies were outside C with spare places, the others were in C where capacity really can be exhausted. Two other samples were at handovers, one just after an end before the next launch in A.8. Do not infer causation or the exact duration of these anomalies from snapshots. The sampled waits do not blame any schedule for a crash.

Numerical criteria met for the repeated scenarios. Execution guarantees require separate product checks. The continuing-crash counterexample from paper74 still applies. These short trials make no prediction of its prevalence.
