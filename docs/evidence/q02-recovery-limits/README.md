# Q02 evidence: what a crashing command costs everyone else

**Question.** If one command takes the service down every time it runs, what happens to healthy schedules under different recovery rules?

**Setup.** Docker Engine 29.6.2 on arm64, Node.js 24.24.0, PostgreSQL 17.12, `pg` 8.23.1. A throwaway scheduler, observed for 40 s. Healthy: `quick` (0.2 s, every 2 s), `medium` (2 s, every 6 s), `long` (10 s, once). Bad: crashes the service 1 s after it starts. Unless noted, the service is restarted at once after a crash. Delays are scaled down: 1 s, doubling to 4 s.

**Run it** (about 55 seconds, 19 situations in parallel): `python3 docs/evidence/q02-recovery-limits/run.py "$(mktemp -d)" my-prefix`

Rules: *immediate* starts every interrupted occurrence again after a restart. *Limit* gives up after 3 interruptions. *Delay* waits longer after each interruption from the second on. *Queue* adds that occurrences interrupted at least twice run one at a time, the longest waiting first. *Isolate* runs such an occurrence completely alone and suspends its schedule if the service crashes again.

"Extra" is the number of additional attempts, with the maximum for one due time in brackets. "Late" is the largest value of first completion written by the command, minus due time and normal duration. It does not include saving the result. "Done" means that the command wrote its own marker within the 40 s, for due times that leave room to finish.

| Situation | Rule | Crashes | `quick` | `medium` | `long` |
|---|---|---|---|---|---|
| No bad command | immediate | 0 | 19/19 | 6/6 | done |
| One bad | immediate | 23 | 19/19, 3 extra (1), 1 s late | **0/6** | **never**, 24 starts |
| One bad, Docker's `restart: always` | immediate | 8 | 19/19, 1 extra (1), 13 s late | **0/6** | **never**, 9 starts |
| One bad | limit | 3 | 19/19, 1 extra (1) | 5/6, one given up | **given up** |
| One bad | delay | 9 | 19/19, 1 extra (1) | 5/6, 9 extra (8) | **never**, 9 starts |
| One bad | queue | 7 | 19/19, 1 s late | 6/6, 3 extra (2), 18 s late | done, 2 extra, 8 s late |
| One bad | isolate | 3 | 19/19, 1 extra (1), 15 s late | 6/6, 2 extra (2), 17 s late | done, 2 extra, 7 s late |
| Three bad | queue | 12 | 19/19, 1 extra (1), 1 s late | 6/6, 7 extra (2), 21 s late | done, 2 extra, 11 s late |
| Three bad | isolate | 5 | 19/19, 1 extra (1), 19 s late | 6/6, 2 extra (2), 21 s late | done, 2 extra, 11 s late |
| Bad schedule, due every 3 s | queue | 23 | 19/19, 4 extra (1) | **0/6** | **never**, 5 starts |
| The same, later due times wait | queue | 7 | 19/19 | 6/6, 5 extra (2), 18 s late | done, 2 extra, 8 s late |
| The same, later due times wait | isolate | 3 | 19/19, 15 s late | 6/6, 2 extra (2), 17 s late | done, 2 extra, 7 s late |

Without a bad command, one job:

| Situation | immediate | limit | queue | isolate |
|---|---|---|---|---|
| 3 crashes before the command starts | done, 1 start | **0 starts, given up** | done, 1 start | **0 starts, suspended** |
| 3 unrelated kills while a healthy 10 s command runs | done, 3 extra | not run | done, 3 extra | **suspended**; done after someone resumed it |

**Conclusion**

- Immediate recovery never gives up on work, but healthy commands that need longer than the time to the next crash did not complete within the 40 s.
- A growing delay alone does not help them: they are interrupted together with the bad command and restart together with it.
- With the queue, healthy work completed in these runs, with at most two extra attempts per due time caused by bad commands. That is not a bound: ordinary runs continue beside the queue, so a newly due bad command can interrupt it. It needs the bad schedule's later due times to wait.
- Isolation ends the crashes, delays everyone else while it runs, and suspends innocent work when crashes have another cause.

**Limitations.** One run per situation and person. Saved results were not checked. A finite window cannot show that work never completes. Delays are scaled down, with an artificial crash signal. Counts vary by one or two between runs. How often a command really takes the service down is not measured; see [crash prevention](../q02-crash-prevention/README.md).

**Impact.** The cost table in Q02. Input for Q08 and a condition for Q03.

**Ran by:** `architect`. **Reproduced by:** `architect-audit` and `architect-review`, all 19 situations with the same outcomes. Most counts and delays differed by one or two. `architect-review` also recomputed the summaries of the healthy schedules from the ledgers.
