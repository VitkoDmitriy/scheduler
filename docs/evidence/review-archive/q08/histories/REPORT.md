# Q08 v7.1 independent histories, architect-review

These are scripted outside observations, not measurements of a protection or an evaluation of the new checker. No access to the new program. The format follows the already verified q08-v7 records and my previous independent F histories. All synthetic inputs use integer epoch milliseconds for public events and seconds relative to anchor for observer times. Expected labels, reasons and scripted variations are declared in plans.py before materialization. Use only histories/ as the new controls. histories/index.tsv lists the expected verdict and reason for every input. The earlier regressions from architect-review-q08-final7/diagnostics are separate and still required.

## Hypotheses

A later first launch can remain owed after all interrupted attempts have completed. A healthy B can contain both interrupted schedules while only one timer ever causes a crash. In C an end in the command ledger cannot count for a result saved after second 40. In D counting from the due time alone can wrongly fail a successful recovery. For A, B and F, observing until a launch or restarting the observation clock at the repair can hide a late result.

## Format for the final verifier

Each JSON file contains expected, reason and record. The harness should pass only record into a judge. For B, expected_triggers is an additional independent expectation for the ordered trigger names. Compare the observer's report with that list separately from the service outcome. A timer on a command from a previous service lifetime is cancelled.

- The old kills pairs remain one per physical kill. The second value is the triggering due offset or null for an external kill. kill_events has one entry per kill in the same order. Each entry gives at in seconds, trigger as a schedule name or null, and running as a map of active command names to their due offsets in seconds. Only these attempts are interrupted at this kill. A timer firing while two commands run is one outage. Both commands get their own deadlines. A timer that did not fire contributes no outage.
- B uses culprit and culprit2, both on the 3 s grid, with respective 1 and 1.5 s faults. k_culprits is 2. snapshots_by_schedule gives each source its own status samples. The older culprit_snapshots is the first source only. B-settled exercises the extra alternating control. B-first-only represents ordinary B with joint starts. Other B cases retain both sources. B-neighbour-clock shifts the second source past an intervening kill to isolate incorrectly restarting its clock. No candidate is required to alternate.
- C has two places. long1 and long2 run 9 s. short1 through short6 run 0.5 s. All have a period of 3000 ms. C starts the two longs first among initial ties. After each restart the three pairs of short commands that have waited longest go before the two interrupted longs. The seventh pair group runs after the last kill. C-reversed reverses the short tie order and uses 800 ms outages instead of 300 ms. C-seven-late and C-seven-edge concern durably saved results in the first 40 s, independently per schedule.
- D has fast, medium and long only. Its last observed outage begins at 9 s. The 15 s + duration clock is relative to the later of 9 s and each due time. C and D have no culpable schedule, zero for k_culprits, empty culprit samples and only external kills. No phantom culprit key is needed in history or ledger.
- For A, B and F, at_cutoff gives the public view of each source when kills stop, including older accepted work and later waiting due times. The cutoff is 60, 75 and 60 s respectively. It never moves because window_end is later. At the cutoff the phase is waiting or running in these examples. An accepted occurrence can have zero attempts. An interruption during the terminal durability probe is separate from the disturbance. extra_kill_ts contains that probe after observation. The supplied history is durable state after the probe, before new launches. Time spent on this final check adds no counted results. A successful command line by itself proves no commit. last_without records an HTTP request time for results still absent. brackets gives [last successful request sent without result, first successful answer received with result] in relative seconds for saved results.
- When the cause disappears during a command, its original launch controls. A recovery at 59.4 with a result at 64.7 is late even though the repair was at 60. A, B and F have separate cases for early termination and uncertainty across the five-second boundary. F-first-pending, F-first-no-save and F-first-saved instead start with a visible accepted first launch due 40 after recovery of due 16. Due 16 ends at 43.50 and is saved at 43.90. The launch at 78.60 is timely. A deadline must cover both the start and, where applicable, its subsequent completion. The records use reported start and command entry as bounds. The exact time between those observations is unavailable.

## Reproduction

Python 3.9.6, standard library only. In a new directory outside the repository copy plans.py, make.py, b_math.py, facts.py, under_lock.py and histories.sha256. Set LOCK to the shared scratchpad/arch/measuring.lock. The wrapper acquires the lock separately, sets a 30 s timeout and releases it on exit. No Docker, live services or candidate protections are involved.

```sh
python3 -B under_lock.py "$LOCK" b_math.py
python3 -B under_lock.py "$LOCK" make.py histories
python3 -B under_lock.py "$LOCK" facts.py histories
shasum -a 256 -c histories.sha256
```

## All runs

1. b_math.py calculated the two timer streams independently in half-second ticks, cancelling timers when the process dies. It then used a separate millisecond calendar for healthy work. Exit 0.
2. make.py created 40 draft examples under trial1. Exit 0. The draft versions are preserved as make-01.py and plans-01.py. In that draft saves in the ambiguous examples occurred exactly on the deadline. Subsequent acceptance at the same timestamp could resolve the intended ambiguity. The final examples shift these events 20 ms inside the straddling bracket. The final generator also leaves more time before the first waiting snapshot. No expected verdict changed.
3. make.py generated 40 final examples under histories. Exit 0.
4. facts.py inspected their consistency, exit 0. It cross-checks physical launches, identity, command timers and victims, gaps, schedule periods, outages and observations. It tabulates time bounds and counts, without invoking the program to be verified. Both result counts in each pair are identical unless measurement uncertainty matters. The generator also checks peak concurrency. The new checking program has not yet been read or run.

| Workload | Expected PASS | Expected FAIL | Expected INCONCLUSIVE |
|---|---:|---:|---:|
| A | 2 | 3 | 2 |
| B | 3 | 6 | 2 |
| C | 2 | 3 | 1 |
| D | 2 | 3 | 1 |
| F | 3 | 4 | 3 |

## B calculation

At the prescribed starts, assume one second from each kill to readiness, free places, no pauses, immediate cleanup and prompt decisions. The first crash kills both. Only the 1 s timer fires. The triggers then alternate, each firing alone. The final launches at 76 both finish at 78 with saves at 78.04. The healthy witness grants 20 ms for launching after readiness and 40 ms for saving after exit. All 17 eligible fast and six eligible medium results are saved by 75. The long due times 0, 30 and 60 save at 18.06, 40.06 and 70.06. The largest delays among healthy deadlines falling within the window are 0.26, 4.06 and 18.06 seconds. These are illustrative calculated traces, not guarantees of those latencies. A larger restart could invalidate the prescribed timetable, especially the half-second margin after restarts at 4.5, 20.5 and 45.5.

The published b-triggers.py prints final allowances based on wall time, 47 and 44.5 s. The schedule ages on the counted clock exclude six and five prior restarts respectively, so the correct allowances are 41 and 39.5 s. Earlier allowances stay 25 s. The counted waits in runs/01.txt fit. This evidence correction does not change the control or any acceptance requirement.
