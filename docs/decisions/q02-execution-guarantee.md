# Execution guarantee (Q02)

Terms are defined in [GLOSSARY.md](../../GLOSSARY.md). The short form of this decision is [ADR 0001](../adr/0001-at-least-once-execution.md).

## What was proposed

- **At most once:** never start an occurrence again after a crash. Simple, and the history can show the interruption, but the work of a nightly run may be lost.
- **At least once** (chosen): start it again when the outcome is unknown. A command can run twice, so it needs a way to recognize a repeat.
- **Exactly once:** not offered. The service cannot save its record and cause the command's effect in one step, so a crash between the two always leaves a doubt.

For recovery after a crash we compared five rules: start again at once, give up after three interruptions, a growing delay, a growing delay with a queue, and isolation followed by suspension. The results are [below](#cost-to-healthy-schedules).

## What we will do

"At least once" means *completed* at least once, not merely started, and not necessarily successful.

1. **At least once.** Every *accepted* occurrence gets new attempts until one is completed. Interrupted attempts have no limit. After a restart a new attempt is allowed immediately, unless the schedule keeps being interrupted. Then it waits for a limited time ([Q08](q08-crash-loops.md)). A permanent launch failure ends this promise, and so does the deletion of the schedule. While the schedule is paused, the promise waits (Q02-R3).
2. **No repeat after a result.** Once an attempt is completed, or saved as not started, recovery never repeats it. Only a configured retry can run that occurrence again. If such a retry is interrupted, it is recovered like any other attempt.
3. **Nothing hidden.** Every attempt stays in the history. An interrupted attempt is shown as interrupted, never as a success or an ordinary failure.
4. **One key per occurrence.** All attempts for an occurrence, recovery and retry alike, receive the same idempotency key. No other occurrence ever does. The key is the schedule ID plus the due time in UTC, for example `<schedule id>/2026-12-23T23:00:00.000Z`, passed as the environment variable `SCHEDULER_IDEMPOTENCY_KEY`. The due time is also passed on its own (Q07).
5. **No overlap.** A new attempt for an occurrence starts only after every process of the previous attempt in the service's container is gone. This covers recovery and configured retries. If the service cannot confirm it, it waits and shows why.

We do not promise a single execution, a single side effect or a successful result. Safe repetition depends on the command, or whatever receives its effects, using the key.

**What promise 1 covers** (made precise in Q03). Every occurrence the service has accepted. It accepts a due time in one step, before any attempt exists. *(Changed in [Q03-R2](q03-missed-and-overlapping-work.md#accepted-but-not-started-yet-q03-r2). Before, the same step saved the first attempt.)* From then on, a newer due time cannot replace it. What counts is what the database has saved, even if the service died before it learned of it.

A due time that was not accepted has no such promise. After downtime or a long run, only the latest one is accepted, and older ones are skipped with a reason ([Q03](q03-missed-and-overlapping-work.md)). So the service does not promise to run every due time. It promises to complete every one it accepted, within the limits below, and to account for every other one.

**Where promise 1 ends or waits** (Q02-R3)

| | What happens to an accepted occurrence | Who causes it |
|---|---|---|
| Interruption by a crash | Still owed. A new attempt is allowed after the restart, for a suspect after a limited wait (Q08) | The service |
| Pause | **Still owed, but no attempt starts until the resume,** however long that takes. It is visible as held back | The caller |
| Deletion | **No longer owed.** No attempt starts any more. A known result is kept, otherwise the occurrence ends as unknown, failed or not started, with the deletion as the reason | The caller |
| Permanent launch failure | No longer owed | The command or its environment |

As first approved, promise 1 had only the last exception. It was silent about pause and deletion, and left them to Q05. Both make the promise weaker, and the lead engineer approved that explicitly: a command must not go on crashing the service after someone asked to stop it. Nothing else ends the obligation on purpose. Since Q08, one more thing delays it: the wait of a schedule that keeps being interrupted. The other promises stay the same: the same key, no overlap and a complete history also apply to work that continues after a pause. Details are in [Q05](q05-pause-resume-delete.md).

Progress needs all of the following. If one does not hold, the occurrence stays open and visibly unfinished; it is never reported as done.

- The schedule is active, so neither paused nor deleted (Q05).
- Stored data survives (Q01).
- The service and database come back, and stay up long enough to finish the command and save its result.
- There are enough resources to start the command.
- The command ends. If it does not, its [time limit](q07-running-commands.md) ends it.
- The processes of the previous attempt are gone (promise 5).
- The schedule gets a [place](q07-running-commands.md#places) (Q07).

**"At once" means eligible at once** (made precise in Q03-R2). Wherever Q02 to Q05 let a recovery, a retry or resumed work go on at once, no further delay is added, except the [wait after repeated crashes](q08-crash-loops.md). It becomes [eligible](q07-running-commands.md#places) as soon as nothing else is missing, for example the clean-up of the last attempt, and it starts when it gets a place. If nothing is missing and a place is free, that is immediately.

**When a command cannot be started**

| What happens | Executed? | Recorded as |
|---|---|---|
| The shell starts, the program is missing (exit 127) or not executable (126) | Yes, the shell ran | Completed, failure |
| The shell starts but cannot create more processes (exit 2) | Yes, looks like any other failure | Completed, failure |
| Permanent: working directory or shell missing, no permission, arguments too large | No | **Not started**, with the reason. Ends the obligation. How the occurrence ends depends on earlier attempts, see below |
| Shortage of processes, memory or open files, or an unknown reason | No | **Waiting to start**, with the reason. The same attempt is tried again |

"Permanent" is a policy: a missing directory could appear later, but waiting forever would hide a configuration error. "Not started" is a state of its own, so it cannot be confused with a command that ran and failed.

**When earlier attempts were interrupted** (Q02-R2). "Not started" describes one attempt. The first version of this decision also used it for the whole occurrence. That is wrong if an earlier attempt was interrupted: its command may have run, fully or in part, and nobody saved the result. "Not started" would tell the caller that nothing happened, and that repeating the work by hand is safe. So the occurrence now ends according to what is known:

| Earlier attempts | The occurrence ends as |
|---|---|
| None, or there was no attempt at all | **Not started.** Nothing was executed |
| At least one saved failure | **Failed** ([Q04](q04-retries.md)) |
| Only interrupted ones | **Unknown.** It may have run, and it could not be started again |

Example: a nightly job is interrupted, and its working directory is gone after the restart. The history shows attempt 1 as interrupted, attempt 2 as not started, and the occurrence as unknown. The promises stay the same. A permanent launch failure ends promise 1 as before, only its name in the history is now honest.

**Where "no overlap" holds.** The service must be started directly by Docker's init. Linux then ends every command when the service dies. As process 1 itself, the service would not collect ended processes, and they would use up the process limit. Under a wrapper that restarts the service, the old command keeps running next to the new attempt. The service therefore checks its position at startup, and that no other process exists in the container. Otherwise it refuses to run commands. This assumes one service container per database and commands that do their work inside the container.

## Why

The lead engineer's reasons:

- The execution guarantee should remain independent of the recovery mechanism.
- We should understand what an existing engine provides before committing to a custom recovery queue.

The team's analysis: a lost run stays lost until a person notices the interruption and repeats it, while a repeated run can be recognized by its key. Starting again at once is the only rule we tested that never gives up on work and needs no extra state. Both reviewers preferred it to a queue in Q02. `architect-audit` wanted promise 5 to cover crash recovery only, because a leftover helper process could block a retry forever. The lead engineer kept it for both and made process cleanup a requirement for [Q07](q07-running-commands.md).

## Cost to healthy schedules

One command crashes the service every time it runs, 1 s after it starts. Observed for 40 s next to healthy schedules. "Extra" counts additional attempts, "late" is the longest delay. A job counts as completed here when the command itself wrote that it was done within the 40 s; the saved result was not checked in this experiment.

| Rule | Crashes | 0.2 s job, every 2 s | 2 s job, every 6 s | 10 s job, once |
|---|---|---|---|---|
| No crashing command | 0 | 19/19 | 6/6 | 1/1 |
| **Start again at once (chosen)** | 23 | 19/19, 3 extra | **0/6** | **0/1**, 24 starts |
| The same, restarted by Docker's policy | 8 | 19/19, 13 s late | **0/6** | **0/1**, 9 starts |
| Give up after 3 | 3 | 19/19 | 5/6 | 0/1, given up |
| Growing delay | 9 | 19/19 | 5/6 | 0/1 |
| Growing delay and queue | 7 | 19/19 | 6/6, 3 extra, 18 s late | 1/1, 2 extra, 8 s late |
| Isolation, then suspension | 3 | 19/19, 15 s late | 6/6, 2 extra, 17 s late | 1/1, 2 extra, 7 s late |

**Main weakness we accepted at this point:** if a command crashes the service every time, healthy commands that need longer than the time between crashes never complete, and side effects they had already caused can be repeated after each restart. This lasts until someone pauses or deletes the schedule. [Q08](q08-crash-loops.md) has closed most of this gap, with a known exception.

**Limits of the experiment:** one crash signal we made up, one machine, and delays scaled down to 1-4 s. The numbers are from one run by `architect`. Both reviewers repeated it with the same outcomes; most counts and delays differed by one or two. Isolation also suspended a healthy job after three unrelated kills. How often a real command takes the service down was not measured. Two causes we did test, exhausted memory and a command that kills the service, could be prevented in all five runs each, which is a mitigation and not a guarantee.

Evidence: [kill moments](../evidence/q02-kill-moments/README.md), [overlap boundaries](../evidence/q02-overlap-boundaries/README.md), [recovery rules](../evidence/q02-recovery-limits/README.md), [crash prevention](../evidence/q02-crash-prevention/README.md), [launch failures](../evidence/q02-launch-failures/README.md).

## How it will be checked

The kill test trusts its own clock, the schedule it created and a ledger that only the command writes to. A name in the command identifies the schedule, and each start writes its own line. **To tell the due times apart, the test reads the key that the command received,** and checks it against the due times it calculated itself.

1. Kill the service while a command runs, or after its work is done but before it exits. Restart.
2. When the result is visible, kill and restart again.
3. Watch until the schedule's next due time has completed.

It fails if no new attempt completes, if anything of an earlier attempt is alive when a new one starts, if the history does not show the interruption, if starts and recorded attempts differ (except for an attempt interrupted before its command started), if the occurrence runs again after its result, if keys are wrong, or if the next due time does not complete. It must catch this deliberate defect: recovery reports the interrupted attempt as a success without running it again. The same test works for our own code and for an engine; only the adapter that creates schedules, kills, and reads the history differs.

A prototype of this check accepted 13 correct services and caught 13 broken ones. A kill between saving an attempt and starting its command cannot be aimed from outside; repeated random kills cover it (Q13).
