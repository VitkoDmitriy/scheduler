# Q03 evidence: which due times run after downtime or a long command

**Question.** Several due times of a schedule pass while the service is down, or while an earlier occurrence is unfinished. What does each rule do, and can an outside observer tell the rules apart?

**Setup.** Docker Engine 29.6.2 on arm64, Node.js 24.24.0, PostgreSQL 17.12, `pg` 8.23.1. A throwaway scheduler, a schedule due every 3 s, one schema and container per case. The test computes the due times itself. The command writes the due time from its idempotency key to a ledger. Skipped and waiting due times are read over HTTP and compared with the exact reason and blocking occurrence.

**Run it** (about 40 seconds, 40 cases in parallel, alone on the machine): `python3 docs/evidence/q03-missed-work/run.py "$(mktemp -d)" my-prefix`

All rules run one occurrence of a schedule at a time and finish an interrupted one first. Numbers are due times: 0 is due at 0 s, 1 at 3 s, and so on.

| Situation | *Latest* | *Skip while busy* | *All in order* | *Skip all missed* |
|---|---|---|---|---|
| Down from 1.5 s to 9.3 s | 0, **3**, 4 | 0, 3, 4 | 0, 1, 2, 3, 4 | 0, 4 |
| Down from 2.5 s to 4 s | 0, **1**, 2, 3 | 0, 1, 2, 3 | 0, 1, 2, 3 | 0, 2, 3 |
| Command takes 4 s, next to a healthy schedule | 0, 1, 2, 4 | 0, 2, 4 | 0, 1, 2, 3, each later than the last | 0, 2, 4 |
| 0 is interrupted, down from 1.5 s to 7 s | 0, 0 again, **2**, 3, 4 | 0, 0 again, 3, 4 | 0, 0 again, 1, 2, 3, 4 | 0, 0 again, 3, 4 |
| 0 is chosen, the service dies before the command starts, down until 7 s | 0 as attempt 2, **2**, 3, 4 | 0, 3, 4 | 0, 1, 2, 3, 4 | 0, 3, 4 |
| 0 takes 4 s and its result is saved, the service dies before the next choice, down until 7 s | 0, **2**, 3 | 0, 2, 4 | 0, 1, 2 | 0, 3 |
| 0 runs past due time 1, is interrupted, down from 4.5 s to 10 s | 0, 0 again, **3**, 4, 5 | 0, 0 again, 4, 5 | 0, 0 again, 1, 2, 3, 4, 5 | 0, 0 again, 4, 5 |

In every case the healthy schedule stayed on time.

*Latest*: when the schedule is free, run the latest due time that has passed. *Skip while busy*: the same after downtime, but drop every due time that passed while an earlier occurrence was unfinished.

**Broken versions of *latest*, all caught:** running the oldest missed due time, restarting the rhythm at the restart time, skipping without a record, reporting the restart time as the due time, running two at the same time, dropping the interrupted occurrence, reporting the wrong reason, naming a blocking occurrence that is one second off, not showing what is waiting, blocking the healthy schedule, and skipping while busy but only without a restart.

**Conclusion.** *Latest* needs one saved value per schedule: the time up to which every due time has been decided. The choice with its first attempt, the skipped range and that value are saved in one step. The reason for a skip follows from whether an earlier occurrence was unfinished at that due time. Otherwise the service only knows that it did not get to it in time, not why.

**Limitations.** One run per case, intervals only, short periods. Cron and daylight saving belong to Q09.

**Impact.** The rule in Q03. The prototype writes one text for each skip, which describes the circumstances only. [DESIGN.md](../../../DESIGN.md#missed-and-overlapping-work-q03) separates them from the rule that caused the skip.

**Ran by:** `architect`. **Reproduced by:** `architect-audit` ran the previous version with 30 cases and got the same results. `architect-review` showed that earlier versions accepted a wrong reason and an imprecise blocking occurrence. Both are now compared to the millisecond. `architect-audit` reproduced this version with 40 cases.
