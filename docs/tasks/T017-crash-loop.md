# T017 Crash loops: healthy schedules go on

**Approved with [Q08](../decisions/q08-crash-loops.md)** (`llm-log/architect.md`, entry 741, conditions included). It goes to `implementation` like every other ticket. The branch `crash-loop` is no longer needed.

**Objective:** a command that brings the service down again and again doesn't keep the others from their results.

**Needs:** T011, T012, T025.

**The rules are exactly those that are measured:** `docs/evidence/q08-crash-loop/measured/app/policy.mjs` with `MODE=r3d`. All constants stay. In short:
1. **At the start,** one transaction judges all schedules together that were running when the service died. Each interruption gives a strike. If suspects were running, only they get one, and if several were, the one that started first gets none.
2. **From two strikes** a schedule is a suspect. Its waits are 0, 0, 5, 10, 20 s and so on, up to 25 s or as long as its trouble lasts, and at most the longest time limit plus 10 s. **In total, it is never held back longer than 25 s, or the longest time limit plus 15 s if that is longer.** The first version of the code allowed 30 s instead of 25 s for limits under 15 s. Waits from 10 s are aligned with those of others.
3. **One suspect at a time,** the one with the shortest last run first. At its deadline, or for a planned retry, it doesn't wait for others.
4. **A success at the first attempt** clears the strikes. After a recovery that succeeded, the next due time waits as well.

**What has to be different in the product.** Report anything else before you build it:

| Measured version | Product |
|---|---|
| One time limit for all | The longest limit of the **active** schedules, read when it is needed |
| Boot times in a file, a sign of life every 250 ms | In the database, with the check of the lock every second (T018). An outage then counts up to a second too long |
| Reasons as text | A fixed code, the end of the wait, and the number of interruptions |

**Status in the API:** a waiting suspect has a fixed code, for example `waits_after_interruptions`, the number of interruptions and `until`, the end of the wait, or null if it isn't known because another suspect is running. The sentence says that the cause is unknown. `/metrics` gets the number of schedules that wait for this reason and the age of the oldest unfinished interrupted occurrence (T023, whoever comes second adds it).

**Constraints**
- **One module with the pure rules,** no database and no clock inside, and as few places as possible that call it. It must be easy to remove or replace. No interface for other mechanisms, no setting to switch it.
- "May this run start now, and if not, why" stays in the one function that exists.
- A stop in order, an outage and the end of a pause give no strike. Pause and deletion work during every wait and are confirmed as usual.
- The status names the wait and its end, and says that the cause is unknown. **It never calls a schedule the cause** (S5, S6).

**Acceptance criteria**
1. Unit tests of the rules: the same input gives the same result as the measured version. Compare the two directly with random histories.
2. C1 to C7 in [the mandatory checks](mandatory-checks.md#crash-loops), on the real service. **Extend existing tests** where they already do most of it.
3. The healthy schedules of a short workload A get their results within the limits of `criterion-v7.1.md`. **No limit is relaxed.** If one is missed, keep the output and report the figures, the length of each restart and the machine. **Since entry 860:** if only the 17 s of `medium` are missed, the test passes with a visible warning in the log and in the summary of the job. Each result of `medium` within 25 s and 5 to 10 crashes are hard bounds ([why](../evidence/q08-crash-loop/hard-bound/README.md)). A defect without protection has to fail them.
4. The kill test, V1 to V4 and O1 to O13 still pass.
5. S5 and S6: every wait that is shown matches the next start in the ledger, and no text names a cause.
6. The section "When the service keeps crashing" in the README uses the real names of the fields, and its commands have been tried once in this order.

**Not included:** any other mechanism, another series of measurements, settings.

**Definition of Done:** as in T002. `architect-review` reviews it, `qa` tests it on its own. If something breaks a guarantee, stop and tell `architect` at once.
