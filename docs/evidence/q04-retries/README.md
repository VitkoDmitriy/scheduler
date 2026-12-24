# Q04 evidence: retries after a failed command

**Question.** What happens to a planned retry when the service is killed or the next due time passes, and can an outside observer tell a correct service from a broken one?

**Setup.** Docker Engine 29.6.2 on arm64, Node.js 24.24.0, PostgreSQL 17.12, `pg` 8.23.1. A throwaway scheduler with one schedule per container. Waits are scaled down: 2, 4 or 6 s, doubling. One situation uses the real 10 s. The command takes 0.3 s unless noted and writes the due time from its key to a ledger. The test calculates due times, keys and waits itself, compares keys exactly, and reads the history and the planned retry over HTTP.

**Run it** (about 35 seconds, 37 cases in parallel, alone on the machine): `python3 docs/evidence/q04-retries/run.py "$(mktemp -d)" my-prefix`

Two rules. *Hold*: a waiting retry keeps the schedule busy. *Cancel*: a newer due time ends the waiting and drops the remaining retries. Numbers are due times, so 0, 0, 1 means that due time 0 ran twice and then due time 1.

| Situation | *Hold* | *Cancel* |
|---|---|---|
| Fails with 127, then by a signal, then works | 0, 0, 0 after 2 s and 4 s | The same |
| Always fails, 2 retries, killed in the second wait | 0, 0, 0, then 1 on time | The same |
| Retries off | 0, then 1 on time | The same |
| Killed while waiting, back before the planned time | 0, then 0 at the original time | The same |
| Killed while waiting, back after it. Due times 1 and 2 have passed | 0, **0**, 2, 3 | 0, 2, 3, **retry dropped** |
| Killed during a retry | 0, 0 interrupted, 0 at once and it fails, 0 after 4 s and it works | The same |
| **One retry, killed during it, real wait of 10 s, all fail** | 0, 0 after 10 s and interrupted, 0 at once and it fails, **no further start**. Then 1 on time. Three starts, three attempts, one key | The same |
| Always fails, waits of 4 s and 8 s, due every 3 s | 0, 0, 0, then 4. Due times **1, 2 and 3 skipped** | 0, 1, 2, 3, 4, **never a retry** |
| Fails 0.5 s before the next due time | 0, **0**, 1, 2 | 0, 1, 2, **retry dropped** |
| The retry cannot be launched | 0, retry "not started", so 0 ends as failed. Then 1 on time | The same |
| Interrupted, and the recovery cannot be launched | 0 interrupted, recovery "not started", so the result of 0 is unknown. Then 1 on time | The same |

**Broken versions of *hold*, all caught:** a new key per retry, the same wait every time, 127 treated as final, a planned retry that is not shown, the count of failures starting again after a restart, retries although they are off, the wait starting again after a restart, the retry lost after a restart, no wait after a restart, an interruption using up a retry, the next due time running beside the waiting retry, "not started" being retried, and an occurrence shown as "not started" although its first attempt ran and failed, or was interrupted and may have run.

**Conclusion.** *Hold* keeps every retry the caller asked for. *Cancel* loses them when a failure happens shortly before the next due time, and always when the wait is longer than the period. In return it runs newer due times on time. Neither rule needs a saved timer: the time of the failure and the number of failures are enough to calculate the next attempt.

**Limitations.** One run per case, scaled-down waits, intervals only. The history is read from the prototype's own format. Processes left over from a failed attempt are not covered (Q07).

**Impact.** The rule in Q04.

**Ran by:** `architect`. **Reproduced by:** `architect-audit`, all 37 cases with the same outcomes. `architect-review` ran an earlier version with 30 cases twice, also without a difference.
