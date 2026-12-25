# T017 Crash loops: healthy schedules go on

**PROVISIONAL.** Allowed by the lead engineer before the decision on Q08 (`llm-log/architect.md`, entry 655). **R3d is not approved,** and neither are its known limits or a change of Q02. Only on the branch `crash-loop`, never on `implementation`, until the decision is recorded in DESIGN.md.

**Objective:** a command that brings the service down again and again doesn't keep the others from their results.

**Needs:** T011, T012, T025.

**The rules are exactly those that are measured:** `docs/evidence/q08-crash-loop/measured/app/policy.mjs` with `MODE=r3d`. All constants stay. In short:
1. **At the start,** one transaction judges all schedules together that were running when the service died. Each interruption gives a strike. If suspects were running, only they get one, and if several were, the one that started first gets none.
2. **From two strikes** a schedule is a suspect. Its waits are 0, 0, 5, 10, 20 s and so on, up to 25 s or as long as its trouble lasts, and at most the longest time limit plus 10 s. Waits from 10 s are aligned with those of others.
3. **One suspect at a time,** the one with the shortest last run first. At its deadline, or for a planned retry, it doesn't wait for others.
4. **A success at the first attempt** clears the strikes. After a recovery that succeeded, the next due time waits as well.

**What has to be different in the product.** Report anything else before you build it:

| Measured version | Product |
|---|---|
| One time limit for all | The longest limit of the **active** schedules, read when it is needed |
| Boot times in a file, a sign of life every 250 ms | In the database, with the check of the lock every second (T018). An outage then counts up to a second too long |
| Reasons as text | A fixed code, the end of the wait, and the number of interruptions |

**Constraints**
- **One module with the pure rules,** no database and no clock inside, and as few places as possible that call it. It must be easy to remove or replace. No interface for other mechanisms, no setting to switch it.
- "May this run start now, and if not, why" stays in the one function that exists.
- A stop in order, an outage and the end of a pause give no strike. Pause and deletion work during every wait and are confirmed as usual.
- The status names the wait and its end, and says that the cause is unknown. **It never calls a schedule the cause** (S5, S6).

**Acceptance criteria**
1. Unit tests of the rules: the same input gives the same result as the measured version. Compare the two directly with random histories.
2. On the real service, workload A of Q08 in short: one culprit that kills the service, healthy schedules with short and medium commands. The healthy ones get their results within the limits of `criterion-v7.1.md`, the culprit is never given up, and the same occurrence completes once the cause is gone.
3. The kill test, V1 to V4 and O1 to O13 still pass.
4. S5: every wait that is shown matches the next start in the ledger.

**Rules for the machine:** the measurements of Q08 go on. Use `turn.py` for every container.

**Definition of Done:** as in T002. The commit stays on `crash-loop`. `architect` merges it after the decision, or not at all.
