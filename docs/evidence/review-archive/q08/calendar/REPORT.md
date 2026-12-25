# Q08 corrected v7, independent calculation and frozen F inputs

Architect-review, before access to the F checker. No candidate or checker was run. The calculation uses a wall-time event calendar, separate from the architect's uptime simulation. No Docker. One invocation of python3 -B calendar.py > calendar.txt exited 0. It covers one week with one recurring source and with 200 two-source phase draws from the same seed, skipping the 600 previous draws. The measurement rules exempt offline calculations from the Docker measurement lock.

The published convention uses offset starts, initial due 0 for both, one second to crash and restart, and two seconds for a successful recovery. On each restart I advance future wall times by one second, cancel concurrent work and compute the affected schedules' budgets using the number of preceding outages. The wall-grid variant leaves future calendar releases at their absolute dates. The latest variant also associates an offset first start with the latest elapsed date on the common grid. No checker or scheduling policy is invoked.

| Sources | Highest crashes day 1 / 7 | Highest time to save 600 s | Highest time to save 3,595 s |
|---|---|---|---|
| 1 | 29 / 24 | 1,330.2 s | 9,424.2 s |
| 2 | 37 / 23 | 3,522.2 s | 18,826.516 s |

The table in v7 rounds correctly. The published convention shifts pending wall releases along with protective timers. A restart during a wait for a future date shifts the launch by one second even when the service returns before that date. Keeping wall releases fixed changes 10 of 200 two-source traces but none of these rounded maxima. Treating the random offset as a later join on the existing grid changes 166 traces, also without changing rounded maxima. The arbitrary offsets are assumptions about the start of the example, not measured execution delays. At offset 200 the first attempt of source two starts at wall second 202. If its due time was 0 then recovery at 229–231 is followed by a catch-up crash at 232. If it was already for due 180 the next due is 360. This matters when reproducing the traces.

## Frozen F histories

One use of python3 -B write_f.py materialized nine JSON files in a fresh f-histories directory. This writes records and predeclared expectations only. The set was prepared independently, without looking at the other reviewer's F code. No verdict was evaluated. f.sha256 freezes these inputs for the next assignment. Verify the files with shasum -a 256 -c f.sha256. Recreate them only in a fresh directory. Each file contains expected, reason and record. The public events use integer epoch milliseconds for due times and ledger timestamps and relative seconds for observed outages and result brackets. The last observations may include work in progress. The first release after an interruption uses the first ready time with spare places. The recovery clock excludes the restart. All command limits are 20 s.

| Expected | Record | Discriminating observation |
|---|---|---|
| PASS | good-first-grace-and-cap | Long 0 is visible at 25.62, allowed until 35. Recovery waits 34 counted seconds and completes in the extension. |
| PASS | good-age-crosses-occurrences | Second recovery waits 26 seconds. Trouble age is 27, even though the first recovery succeeded. |
| FAIL | bad-single-interruption | Exactly one disrupted due despite two individually legal waits and a restart below 15 s. |
| FAIL | bad-first-start | Due 4 first starts after a 25.6 s wait when 25 is allowed. |
| FAIL | bad-counted-clock | The delay of 27.2 exceeds 27 counted seconds but fits the elapsed wall time of 27.375. |
| FAIL | bad-recovery-cap | 36 seconds exceeds the cap of 35 while still below accumulated trouble. |
| FAIL | bad-first-after-window | Due 40 can start at 43.04. It still has not launched by 78.04 even though recovery already succeeded. |
| FAIL | bad-long-first | Long 0 ends beyond 35, with 30 on time. |
| FAIL | bad-long-second | Long 30 ends beyond 55 but before 65. |

No candidate thresholds were measured. Timing examples are synthetic. These files are for independent evaluation in the next step.
