# Retries and backoff (Q04)

The short forms of this decision are [ADR 0003](../adr/0003-schedule-stays-busy-while-a-retry-waits.md) and [ADR 0004](../adr/0004-lock-the-schedule-first.md).

## What was proposed

- **How many retries:** none, a switch with always 2, or a number per schedule (chosen).
- **How long to wait:** the same wait every time, waits set per schedule, or one fixed formula that doubles (chosen).
- **What a waiting retry does to its schedule:** the schedule stays busy (chosen), or a newer due time ends the wait and drops the retry. Running both side by side would break the Q03 rule.

| Case | Schedule stays busy (chosen) | A newer due time ends the wait |
|---|---|---|
| Hourly report fails 5 s before the next one is due | Retry after 10 s, the next one starts late | The retry is lost |
| Service down for 2 hours during the wait | Retry first, then the latest report | The retry is lost |
| Due every 5 s, always fails, 2 retries | 3 attempts, due times in between are skipped | Never a retry |

## What we will do

**A caller can ask for 0 to 5 retries per schedule. The default is 0. The first retry is due 10 s after the failed command ended, and the wait doubles after each further failure.** The formula is fixed and has no random part.

| Retries | Waits | Total |
|---|---|---|
| 1 | 10 s | 10 s |
| 3 | 10, 20, 40 s | 1 min 10 s |
| 5 | 10, 20, 40, 80, 160 s | 5 min 10 s |

A retry never starts early. It can start later, for example while processes of the failed attempt are still being removed (promise 5) or while it waits for a [place](q07-running-commands.md#places). The total time is the waits, plus the time the attempts take, plus any such delay.

**Retry and recovery are different things.** A *retry* follows a saved failure, because the caller asked for it. A *recovery* follows an interruption, because the guarantee requires it. Recovery is [eligible at once](q02-execution-guarantee.md), except for the wait after repeated crashes ([Q08](q08-crash-loops.md)), has no limit and never uses up a retry. Example with 1 retry:

| Start | Cause | Result | Retries started | Saved failures |
|---|---|---|---|---|
| 1 | First | Failure | 0 | 1 |
| 2, after 10 s | Retry | Interrupted, the service was killed | 1 | 1 |
| 3, after the restart | Recovery | Failure | 1 | 2, so the occurrence has failed |

Three starts, three attempts in the history, one key. **So 5 retries do not mean at most 6 starts:** every interruption can add one.

**What follows each outcome**

| Outcome of an attempt | What follows | Counts as a saved failure? |
|---|---|---|
| Exit code 0 | Success, the occurrence ends | No |
| Any other exit code, including 126 and 127 | A retry if one is left. Otherwise the occurrence ends as failed | Yes |
| Ended by a signal while the service is alive | The same, also at the [time limit](q07-running-commands.md). For a shutdown see [Q08-2](q08-2-stopping-and-outages.md) | Yes |
| Interrupted, because the service died | Recovery | No |
| Temporary launch failure (shortage) | The same attempt is tried again | No |
| Permanent launch failure | The occurrence ends, even if retries are left | No |

After a permanent launch failure, the occurrence ends as *not started* if there was no earlier attempt, and as *failed* if an earlier failure was saved. The history then names the attempt that could not be launched, and still shows interrupted ones, because those may have run. If there were only interrupted attempts, it ends as *unknown* (Q02-R2).

**The schedule stays busy** until the occurrence has ended. Then the Q03 rule applies: the latest due time that has passed is accepted, older ones are skipped. The entry for the gap also gives the saved facts about a pending retry: "02:00 was unfinished. It failed at 02:00:05. Retry 1 was planned for 02:00:15." It mentions the start of the retry only if the launch is established, and gives no reason for a delay it does not know. It stays one entry per gap and blocking occurrence.

**After a restart** the plan is the same as before, because it follows from what was saved with the failure: its time and the number of failures. No timer is saved. If the planned time has not come yet, the service waits for it. If it has passed, the retry is eligible at once, before any newer due time of this schedule.

**While a retry waits,** the caller can see which one comes next, when, and which due times are waiting behind it.

### When a COMMIT is in doubt

The service can die or lose its connection while the database is still working on a transaction. Its outcome is then unknown. An unconfirmed COMMIT proves neither success nor rollback.

**Nothing is decided about a schedule until the outcome of its last transaction is final. Then the service reads what is saved, and only then decides.**

| What was being saved | Committed | Not committed |
|---|---|---|
| A result, and the service died | Result, count and planned time stand | The attempt is interrupted and recovered |
| A result, and the service is alive | The same | The service saves the known result again. **The command is not repeated** |
| The acceptance of a due time | The occurrence is owed | Nothing is owed. The due time is judged again (Q03) |
| The start of an attempt, and the service died | It may have been launched, so it is interrupted and recovered | Decided again |
| The start of an attempt, and the service is alive | Nothing was launched yet. The service launches it, once, **if the schedule is still active** (Q04-R1) | Decided again |

*Changed in Q04-R1:* the first version launched such a start in any case. But a pause or deletion can be saved and confirmed before the service learns that the start was saved. The command would then start after the confirmation. Both reviewers found this sequence. Now the service reads the state again under the lock: if the schedule is paused, the start is held back until the resume, and if it is deleted, it is never launched. The order of launch and confirmation is described in [Q05](q05-pause-resume-delete.md#no-launch-after-the-confirmation).

Required, whichever engine is used:

- **Saving a result is idempotent.** It is written only if the attempt has no result yet. Saving it again changes no count and no planned time, creates no attempt and overwrites nothing newer.
- **A command starts only after the transaction that allows it is committed** and its lock is released. No transaction and no lock is held while a command runs. So a long command does not depend on a transaction limit, and short transactions such as pause or delete stay possible meanwhile.
- **Every check has a limit,** including everything it reads. When it expires, the service shows that this schedule waits for the outcome of an earlier transaction, and since when. It checks again shortly after. **A timeout never starts a command.**
- **Other schedules carry on.** Waiting checks must not use up the connections they need.
- **The wait ends,** because the database server itself ends a transaction that takes too long. This holds as long as the database is available and works normally.

*Intended approach: lock first.* Every decision about a schedule and every result is one short transaction. It locks the schedule and waits for the confirmation. **Only then does it send anything that reads the state or changes it.** This order is the protection:

- A transaction of the old process that has begun its work holds the lock, so the next decision waits for it.
- A request of the old process that arrives late can at most be the request for the lock. Nobody is left to send the write that would follow.
- If lock and write were sent together, a late message could still accept an old due time or overwrite a newer result. We measured both.

It relies on three conditions: one service instance, one decision at a time per schedule, and a transaction that was given up is never continued.

*If a second instance runs by accident* (analysis, not tested), lock first still keeps decisions in order: both cannot accept the same due time, and neither overwrites a saved result. It does **not** protect against overlap. The second instance does not know that a command is running in the first, takes the attempt for interrupted and starts the command again. A lock guards against this since [Q08-2](q08-2-stopping-and-outages.md).

The limits and their values are in [Q08-2](q08-2-stopping-and-outages.md#time-limits).

## Why

The lead engineer's reasons:

- One number adds little complexity over a switch, and lets callers choose what suits their work.
- A newer due time must not silently cancel a retry the caller asked for.
- An uncertain outcome must not allow another execution, while unrelated schedules carry on.
- The pending retry makes the history of a skip more useful without changing the rule of one entry per gap.

The team's analysis:

- Retries are off by default because a failed command may already have done part of its work.
- If an interruption used up a retry, a crash loop caused by one command could take away the retries of another.
- `architect` first preferred that a newer due time ends the wait. Both reviewers preferred a busy schedule, and the experiment supported them.
- `architect-review` preferred a switch with 2 retries. That gives a nightly job only 30 s.
- Marking each schedule with its owning process was tested first. Lock first, proposed by `architect-review`, needs no such mark. Ending all old database sessions instead could hold up every schedule.

**Limitations we accept**

- **A frequent schedule can skip due times while a retry waits.** With 5 retries that is 310 s of waiting, plus the attempts themselves and any delay. A check that runs every minute should leave retries off.
- A nightly job is lost if the cause of the failure lasts longer than about 5 minutes.
- Every decision needs a lock, and a stuck transaction delays its own schedule until the server ends it.

Evidence: [retries](../evidence/q04-retries/README.md), with the waits scaled down except for one case; [COMMIT in doubt](../evidence/q04-commit-in-doubt/README.md), including the runs that failed and what was changed.

## How it will be checked

The tests use the real waits of 10 and 20 s, so no setting for shorter waits is needed.

| Scenario | Expected | Defects it catches |
|---|---|---|
| Two retries, the command always fails. The service is killed during the first wait and again during the first retry. Watched until 40 s after the last failure | Four starts, one key, waits of 10 and 20 s, "failed, all used up", then the next due time on time | The wait is lost, hidden or starts again; it does not double; an interruption uses up a retry; a new key; the count starts again; a retry too many |
| One retry. The service is down past the planned time and two more due times. A neighbour without retries fails too | The retry first, then the latest due time, the rest skipped with the pending retry named. The neighbour is not repeated | The retry is dropped; a newer due time runs first or beside it; retries nobody asked for |

The basic kill test keeps retries off. A COMMIT in doubt has its own fixed test (Q13).
