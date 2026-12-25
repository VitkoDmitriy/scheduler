# Design

A scheduling service: callers register commands over HTTP, the service runs them when they are due and keeps a record of every run. This document is for the engineer who picks it up next.

**Status:** Q01 to Q13 and Q15 are decided, and the service is being built ([tickets](docs/tasks/README.md)). Open: Q14, the final review. The decision index is [llm-log/commits.md](llm-log/commits.md). Where a later decision changed an earlier one, the text says so and names it, for example Q03-R2.

"The brief" is the company's take-home brief, version 6. The company also answered three questions in writing, cited here as clarifications 1-3:

1. The six hours are human working time. Agent run time and parallel agents do not count.
2. An existing engine is allowed if this document says why. Only the cron parser must not be our own.
3. Killing and restarting the application process is enough. A full Compose restart is a bonus.

## Scope (Q01)

### What was proposed

- **Full scope:** every must-have and nice-to-have, plus a full Compose restart check. More to review and explain within the time limit.
- **Must-haves only:** cheaper to review and closest to the brief's warning against extra features. The lead engineer had already set the full scope.
- **Order of decisions:** choose the engine right after the guarantee, or agree on behavior first and measure engines against it.

### What we will do

In scope:

- All must-haves and deliverables in the brief, and its process rules: unedited prompts linked to commits, small commits, no rewritten history.
- All nice-to-haves: retries with an explainable backoff, captured output readable through the API, `/healthz` and basic `/metrics`, and a chaos mode that restarts the service and makes commands fail at random.
- A full Docker Compose restart with persistent data, as an additional check.

Out of scope:

- UI, several scheduler machines, our own cron parser and hosting. The brief excludes these.
- Editing a schedule over HTTP.
- Recovery from destroyed storage.

A nice-to-have must not weaken the execution guarantee or the kill test. The scope is reduced only with the lead engineer's explicit approval.

Behavior is decided before the engine. Before an engine is chosen, any later assumption that could rule out a candidate is raised first.

### Why

The lead engineer's reasons:

- The brief lists create, list, read, pause, resume and delete, but no editing.
- The brief says "a machine disappearing mid-run" and "Assume one instance". Together with clarification 3, this means losing the process, not the data.
- Defining behavior first gives independent criteria for comparing existing engines with a custom solution.

The team's analysis: an engine chosen early would let its defaults decide our behavior. The cost of our order is learning later what an engine would provide for free. All three agents named the same main risk: the full scope takes human review time away from the guarantee. The lead engineer accepted this and manages that time budget.

## Execution guarantee (Q02)

Terms are defined in [GLOSSARY.md](GLOSSARY.md). The short form of this decision is [ADR 0001](docs/adr/0001-at-least-once-execution.md).

### What was proposed

- **At most once:** never start an occurrence again after a crash. Simple, and the history can show the interruption, but the work of a nightly run may be lost.
- **At least once** (chosen): start it again when the outcome is unknown. A command can run twice, so it needs a way to recognize a repeat.
- **Exactly once:** not offered. The service cannot save its record and cause the command's effect in one step, so a crash between the two always leaves a doubt.

For recovery after a crash we compared five rules: start again at once, give up after three interruptions, a growing delay, a growing delay with a queue, and isolation followed by suspension. The results are [below](#cost-to-healthy-schedules).

### What we will do

"At least once" means *completed* at least once, not merely started, and not necessarily successful.

1. **At least once.** Every *accepted* occurrence gets new attempts until one is completed. Interrupted attempts have no limit. After a restart a new attempt is allowed immediately, unless the schedule keeps being interrupted. Then it waits for a limited time ([Q08](#crash-loops-q08)). A permanent launch failure ends this promise, and so does the deletion of the schedule. While the schedule is paused, the promise waits (Q02-R3).
2. **No repeat after a result.** Once an attempt is completed, or saved as not started, recovery never starts that occurrence again. Only a configured retry can.
3. **Nothing hidden.** Every attempt stays in the history. An interrupted attempt is shown as interrupted, never as a success or an ordinary failure.
4. **One key per occurrence.** All attempts for an occurrence, recovery and retry alike, receive the same idempotency key. No other occurrence ever does. The key is the schedule ID plus the due time in UTC, for example `<schedule id>/2026-12-23T23:00:00.000Z`, passed as the environment variable `SCHEDULER_IDEMPOTENCY_KEY`. The due time is also passed on its own (Q07).
5. **No overlap.** A new attempt for an occurrence starts only after every process of the previous attempt in the service's container is gone. This covers recovery and configured retries. If the service cannot confirm it, it waits and shows why.

We do not promise a single execution, a single side effect or a successful result. Safe repetition depends on the command, or whatever receives its effects, using the key.

**What promise 1 covers** (made precise in Q03). Every occurrence the service has accepted. It accepts a due time in one step, before any attempt exists. *(Changed in [Q03-R2](#accepted-but-not-started-yet-q03-r2). Before, the same step saved the first attempt.)* From then on, a newer due time cannot replace it. What counts is what the database has saved, even if the service died before it learned of it.

A due time that was not accepted has no such promise. After downtime or a long run, only the latest one is accepted, and older ones are skipped with a reason ([Q03](#missed-and-overlapping-work-q03)). So the service does not promise to run every due time. It promises to complete every one it accepted, within the limits below, and to account for every other one.

**Where promise 1 ends or waits** (Q02-R3)

| | What happens to an accepted occurrence | Who causes it |
|---|---|---|
| Interruption by a crash | Still owed. A new attempt is allowed after the restart, for a suspect after a limited wait (Q08) | The service |
| Pause | **Still owed, but no attempt starts until the resume,** however long that takes. It is visible as held back | The caller |
| Deletion | **No longer owed.** No attempt starts any more. A known result is kept, otherwise the occurrence ends as unknown, failed or not started, with the deletion as the reason | The caller |
| Permanent launch failure | No longer owed | The command or its environment |

As first approved, promise 1 had only the last exception. It was silent about pause and deletion, and left them to Q05. Both make the promise weaker, and the lead engineer approved that explicitly: a command must not go on crashing the service after someone asked to stop it. Nothing else ends the obligation on purpose. Since Q08, one more thing delays it: the wait of a schedule that keeps being interrupted. The other promises stay the same: the same key, no overlap and a complete history also apply to work that continues after a pause. Details are in [Q05](#pause-resume-and-delete-q05).

Progress needs all of the following. If one does not hold, the occurrence stays open and visibly unfinished; it is never reported as done.

- The schedule is active, so neither paused nor deleted (Q05).
- Stored data survives (Q01).
- The service and database come back, and stay up long enough to finish the command and save its result.
- There are enough resources to start the command.
- The command ends. If it does not, its [time limit](#running-commands-q07) ends it.
- The processes of the previous attempt are gone (promise 5).
- The schedule gets a [place](#places) (Q07).

**"At once" means eligible at once** (made precise in Q03-R2). Wherever Q02 to Q05 let a recovery, a retry or resumed work go on at once, no further delay is added, except the [wait after repeated crashes](#crash-loops-q08). It becomes [eligible](#places) as soon as nothing else is missing, for example the clean-up of the last attempt, and it starts when it gets a place. If nothing is missing and a place is free, that is immediately.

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
| At least one saved failure | **Failed** ([Q04](#retries-and-backoff-q04)) |
| Only interrupted ones | **Unknown.** It may have run, and it could not be started again |

Example: a nightly job is interrupted, and its working directory is gone after the restart. The history shows attempt 1 as interrupted, attempt 2 as not started, and the occurrence as unknown. The promises stay the same. A permanent launch failure ends promise 1 as before, only its name in the history is now honest.

**Where "no overlap" holds.** The service must be started directly by Docker's init. Linux then ends every command when the service dies. As process 1 itself, the service would not collect ended processes, and they would use up the process limit. Under a wrapper that restarts the service, the old command keeps running next to the new attempt. The service therefore checks its position at startup, and that no other process exists in the container. Otherwise it refuses to run commands. This assumes one service container per database and commands that do their work inside the container.

### Why

The lead engineer's reasons:

- The execution guarantee should remain independent of the recovery mechanism.
- We should understand what an existing engine provides before committing to a custom recovery queue.

The team's analysis: a lost run stays lost until a person notices the interruption and repeats it, while a repeated run can be recognized by its key. Starting again at once is the only rule we tested that never gives up on work and needs no extra state. Both reviewers preferred it to a queue in Q02. `architect-audit` wanted promise 5 to cover crash recovery only, because a leftover helper process could block a retry forever. The lead engineer kept it for both and made process cleanup a requirement for [Q07](#running-commands-q07).

### Cost to healthy schedules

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

**Main weakness we accepted at this point:** if a command crashes the service every time, healthy commands that need longer than the time between crashes never complete, and side effects they had already caused can be repeated after each restart. This lasts until someone pauses or deletes the schedule. [Q08](#crash-loops-q08) has closed most of this gap, with a known exception.

**Limits of the experiment:** one crash signal we made up, one machine, and delays scaled down to 1-4 s. The numbers are from one run by `architect`. Both reviewers repeated it with the same outcomes; most counts and delays differed by one or two. Isolation also suspended a healthy job after three unrelated kills. How often a real command takes the service down was not measured. Two causes we did test, exhausted memory and a command that kills the service, could be prevented in all five runs each, which is a mitigation and not a guarantee.

Evidence: [kill moments](docs/evidence/q02-kill-moments/README.md), [overlap boundaries](docs/evidence/q02-overlap-boundaries/README.md), [recovery rules](docs/evidence/q02-recovery-limits/README.md), [crash prevention](docs/evidence/q02-crash-prevention/README.md), [launch failures](docs/evidence/q02-launch-failures/README.md).

### How it will be checked

The kill test trusts its own clock, the schedule it created and a ledger that only the command writes to. A name in the command identifies the occurrence, never the key.

1. Kill the service while a command runs, or after its work is done but before it exits. Restart.
2. When the result is visible, kill and restart again.
3. Watch until the schedule's next due time has completed.

It fails if no new attempt completes, if anything of an earlier attempt is alive when a new one starts, if the history does not show the interruption, if starts and recorded attempts differ (except for an attempt interrupted before its command started), if the occurrence runs again after its result, if keys are wrong, or if the next due time does not complete. It must catch this deliberate defect: recovery reports the interrupted attempt as a success without running it again. The same test works for our own code and for an engine; only the adapter that creates schedules, kills, and reads the history differs.

A prototype of this check accepted 13 correct services and caught 13 broken ones. A kill between saving an attempt and starting its command cannot be aimed from outside; repeated random kills cover it (Q13).

## Missed and overlapping work (Q03)

The short form of this decision is [ADR 0002](docs/adr/0002-latest-due-time-only.md).

### What was proposed

Due times can pass while the service is down, or while an earlier occurrence of the same schedule is unfinished. Four rules:

| Rule | 5-minute check, 8 hours down | Short restart across a nightly due time | Command longer than its period |
|---|---|---|---|
| **Run the latest** (chosen) | 1 run | Runs late | Runs back to back, always the latest |
| Skip while busy | 1 run | Runs late | Waits for the next due time |
| Run all in order | 96 runs | Runs late | Falls further and further behind |
| Skip all missed | 0 runs | **Lost** | Waits for the next due time |

*Skip while busy* also drops work when nothing runs any more: a nightly run is interrupted, the service returns 30 hours later and recovers it, and the second night is skipped although the schedule is free.

We also considered two settings per schedule: a maximum lateness, and running every missed due time.

### What we will do

**A schedule runs one occurrence at a time. When it is free, it runs the latest due time that has passed. Older ones are skipped, visibly and with a reason.**

- The same rule covers downtime, a slow restart and a command that takes longer than its period.
- A schedule is free when none of its occurrences is unfinished: running, waiting for a place or to start, waiting for a [retry](#retries-and-backoff-q04), or interrupted and still to be recovered.
- Due times keep their original rhythm. A late run does not move the next one.
- Schedules are independent: one that is not free does not hold up the others, except by the [place](#places) it takes. Since Q08, schedules that keep being interrupted also wait for each other.
- There are no settings per schedule. A maximum lateness can be added later without changing the rule.

**Accepting a due time.** The service takes responsibility for a due time by accepting it. One database transaction saves the occurrence and the skipped due times before it. The first attempt is saved later, directly before its command is launched ([Q03-R2](#accepted-but-not-started-yet-q03-r2)). If nothing stands in the way, both happen in the same transaction.

| | Before acceptance | After acceptance |
|---|---|---|
| What applies | This rule | The execution guarantee (Q02) |
| Can a newer due time take its place? | Yes. Then it is skipped | **No**, however late it is |
| If the service crashes | On return, the rule is applied again | Without an attempt, it goes on waiting for its first one. If the latest attempt has no saved result, the same occurrence is recovered with its original due time and key. If it has one, only a configured [retry](#retries-and-backoff-q04) can run it again |
| How it ends | Accepted or skipped | Completed, or without a further attempt after a permanent launch failure |

Accepting is not optional. Whenever an active schedule is free and a due time has passed, the running service accepts the latest one. Otherwise a service that accepts nothing would keep every promise.

#### Accepted, but not started yet (Q03-R2)

The first version saved the first attempt together with the acceptance. With a limit on [places](#places) that is wrong: a kill then marks attempts as interrupted that never started. **Now the acceptance saves the occurrence, and an attempt is saved only when its command is about to be launched.** An accepted occurrence can therefore exist without any attempt. No promise gets weaker.

**A finished run counts, not its clean-up.** A schedule accepts its next due time as soon as the last occurrence has ended for good and that is saved, with no recovery and no retry left. This also holds while the clean-up of that run is [blocked](#running-commands-q07). The command starts only after the clean-up is confirmed and when there is a place.

*Example:* an hourly schedule. The run for 10:00 ends, and its result is saved at 10:05. Its clean-up is blocked until 13:10.

| Time | What happens |
|---|---|
| 11:00 | Accepted. It waits, without an attempt |
| 12:00, 13:00 | Pass. The schedule already has an unfinished occurrence, so nothing is accepted |
| 13:10 | The clean-up is confirmed. 11:00 starts as soon as there is a place, with its original key and `SCHEDULER_DUE_TIME` |
| 11:00 has ended | 13:00 is accepted. 12:00 is skipped, because 13:00 was newer and 11:00 was still waiting to start |

- **At most one accepted and unfinished occurrence per schedule.** So there is no backlog, however long the wait.
- **While it waits:** a crash changes nothing, because nothing was interrupted. (Only an attempt that is already saved and waits for resources is recorded as interrupted, as in Q02.) A pause holds it. A deletion ends it as *not started*.

**What the history shows** for an unfinished occurrence that is not running:

| | Attempts so far | Shown as |
|---|---|---|
| Waits for the clean-up of the last run | None | First attempt, last run not cleaned up |
| Waits for a place | None | First attempt, no place |
| Interrupted | The last one is interrupted, also shown while all places are taken | Recovery, with what it waits for |
| Planned retry | The last one has failed | Retry, planned time |

What it waits for is worked out when someone asks. The moment of the acceptance is saved for the history only, and no decision uses it.

| 12 schedules, 2 places | Attempt saved with the acceptance (Q03) | Accept only with a place (Q03-R1, rejected) | **Accept at once, attempt with a place (Q03-R2)** |
|---|---|---|---|
| Longest wait for a start | 10.3 s | 10.5 s | 10.5 s |
| Longest age at the first start | 12.5 s | **3.0 s** | 13.1 s |
| Recorded as interrupted after a kill, but never started | 10 | 0 | 0 |
| A due time that waits survives a crash and a pause | Yes | **No** | Yes |

**Why Q03-R1 was rejected:** its commands start with a newer due time, but not sooner. In return, a due time that waits for a place has no promise yet and can be lost in a crash or a pause.

**The price is late work.** Under load or after a blocked clean-up, a command can run for a due time that is hours old. `architect-audit` therefore wanted to accept only after the clean-up. The lead engineer, `architect` and `architect-review` prefer to accept. The answer to the concern is the original due time, which every command receives: it decides itself whether late work is still useful. The service has no expiry of its own.

**Example with a crash.** An hourly report takes 10 minutes. The service accepts 02:00 and dies one second later.

| Time | What happens | Saved |
|---|---|---|
| 02:00 | 02:00 is accepted | Occurrence 02:00, attempt 1 |
| 02:00:01 | The service dies. 03:00, 04:00 and 05:00 pass | Nothing |
| 05:20 | It returns and recovers 02:00. It does not take 05:00 instead | Attempt 1 interrupted, attempt 2 with the same key |
| 05:30 | 02:00 completes. The schedule is free, and 05:00 is the latest due time that has passed | Result of 02:00. Then in one step: 05:00 accepted, 03:00 and 04:00 skipped |
| 05:40 | 05:00 completes | Result of 05:00 |
| 06:00 | 06:00 is accepted on time | |

If the service dies at 01:59 instead, 02:00 was never accepted. At 05:20 it accepts 05:00 and skips 02:00 to 04:00.

**What the history shows.** Every past due time of an active schedule is accepted, skipped, or awaiting its choice. "Awaiting" is worked out when someone asks, together with the occurrence that blocks it. **Limitation:** if the database takes long to answer such a request, a due time that passes in the meantime can be missing in this one answer. The next request shows it. Nothing that is saved or decided is affected.

Skipped due times get **one entry per gap**, not one per due time. It holds the first and last due time, their number, the due time accepted instead, and two separate explanations:

- **The rule** says why they were skipped. It is always the same: a newer due time was accepted instead.
- **The circumstances** say what the service knows about the delay. They never claim more than it can establish.

| In the example | Rule | Circumstances |
|---|---|---|
| 03:00 to 04:00, 2 due times, skipped | 05:00 was accepted instead, because it was the latest | The one before was 02:00, unfinished at least until 05:30 |
| 05:00, accepted at 05:30 | It was the latest due time that had passed | The one before was 02:00, unfinished at least until 05:30 |
| Died at 01:59: 02:00 to 04:00, 3 due times, skipped | 05:00 was accepted instead, because it was the latest | The one before was 01:00, unfinished at least until 01:10. They were decided at 05:20 |

The service cannot tell whether it was down or only slow at a given due time, so it does not say "the service was down". It also doesn't know when exactly a result was saved, only a time shortly before. So it says "at least until", and if nothing is saved about the occurrence before, it says that nothing is known, not that there was none. If the circumstances differ within a gap, for example because of a pause, there is one entry for each. We add nothing just to reconstruct the exact downtime. Q10 decides whether to show when the service last started.

Counting must not delay a start or block the service. Range and explanations are saved together with the acceptance. A count that takes long follows later. Until then the entry says that it is still being counted, and after a crash it is counted again.

### Why

The lead engineer's reasons:

- Running the latest due time avoids an unbounded backlog after downtime and preserves responsibility for occurrences already accepted.
- The long-outage experiment is a convincing justification for one entry per gap.
- No additional settings are needed for the accepted limitations.

The team's analysis:

- A licence check cannot be repeated for the past, so 96 of them after a night of downtime are worth no more than one.
- An interrupted occurrence keeps its claim, because its work may be half done. A newer one has a different key, so the receiver could not recognize the repeat.
- `architect-audit` first preferred to skip while busy, and to show skips only as a counter in the metrics. It agreed to the chosen rule during the reviews.

| Every second, 7 days down | One entry per due time | One entry per gap |
|---|---|---|
| Entries | 604,799 | 1 |
| Table and index | 58 MB | 0.03 MB |
| Time to save | 0.5 to 1.1 s | 0.4 ms |
| History pages of 50 back to the last real run | 12,097 | 1 |

Counting the due times of a cron schedule one by one took about half a second for a minute schedule over 7 days, and 14 s over a year. Finding only the latest took less than 1 ms.

**Limitations we accept**

- Work for older periods is lost, visibly. If every hourly report covers its own hour, someone has to produce the missing ones by hand.
- A heavy nightly job can start in the middle of the day.
- Accepted work can start much later than its due time, if all places are taken or a clean-up is blocked (Q03-R2).
- A command that always takes longer than its period runs without a pause.
- A stuck occurrence stops its own schedule until its [time limit](#running-commands-q07).
- The history does not list single skipped due times. Range and schedule identify them, as long as the cron library and its time zone data give the same answer later.

Evidence: [which due times run](docs/evidence/q03-missed-work/README.md), [recording skips](docs/evidence/q03-skip-records/README.md), [acceptance and attempts](docs/evidence/q07-places/README.md).

### How it will be checked

The observer is the one from Q02. It calculates the due times itself.

| Scenario | Expected | Defects it catches |
|---|---|---|
| Stop the service across three due times, start it before the fourth | One run, for the third. The fourth on time. Two skipped, explained | Nothing runs, all run, the oldest runs, the rhythm restarts, a skip without a record |
| A command runs past its next due time, then the service is killed across another | No second start before the kill. Then the interrupted occurrence with its original key, then the latest due time. The one between is skipped | Two at the same time, the accepted occurrence replaced, the newer one lost |
| A command longer than its period, next to a short one | It runs back to back with the latest due time. What waits and what blocks it is visible. The short schedule stays on time | Skipping while busy, one schedule blocking the others, waiting that nobody can see |

Circumstances and the blocking occurrence are compared exactly. In the Q02 kill test, the recovered command must end before the next due time. Otherwise starts cannot be assigned to due times, and the result is inconclusive.

## Retries and backoff (Q04)

The short forms of this decision are [ADR 0003](docs/adr/0003-schedule-stays-busy-while-a-retry-waits.md) and [ADR 0004](docs/adr/0004-lock-the-schedule-first.md).

### What was proposed

- **How many retries:** none, a switch with always 2, or a number per schedule (chosen).
- **How long to wait:** the same wait every time, waits set per schedule, or one fixed formula that doubles (chosen).
- **What a waiting retry does to its schedule:** the schedule stays busy (chosen), or a newer due time ends the wait and drops the retry. Running both side by side would break the Q03 rule.

| Case | Schedule stays busy (chosen) | A newer due time ends the wait |
|---|---|---|
| Hourly report fails 5 s before the next one is due | Retry after 10 s, the next one starts late | The retry is lost |
| Service down for 2 hours during the wait | Retry first, then the latest report | The retry is lost |
| Due every 5 s, always fails, 2 retries | 3 attempts, due times in between are skipped | Never a retry |

### What we will do

**A caller can ask for 0 to 5 retries per schedule. The default is 0. The first retry is due 10 s after the failed command ended, and the wait doubles after each further failure.** The formula is fixed and has no random part.

| Retries | Waits | Total |
|---|---|---|
| 1 | 10 s | 10 s |
| 3 | 10, 20, 40 s | 1 min 10 s |
| 5 | 10, 20, 40, 80, 160 s | 5 min 10 s |

A retry never starts early. It can start later, for example while processes of the failed attempt are still being removed (promise 5) or while it waits for a [place](#places). The total time is the waits, plus the time the attempts take, plus any such delay.

**Retry and recovery are different things.** A *retry* follows a saved failure, because the caller asked for it. A *recovery* follows an interruption, because the guarantee requires it. Recovery is [eligible at once](#execution-guarantee-q02), has no limit and never uses up a retry. Example with 1 retry:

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
| Ended by a signal while the service is alive | The same, also at the [time limit](#running-commands-q07). For a shutdown see [Q08-2](#stopping-database-outage-and-a-second-instance-q08-2) | Yes |
| Interrupted, because the service died | Recovery | No |
| Temporary launch failure (shortage) | The same attempt is tried again | No |
| Permanent launch failure | The occurrence ends, even if retries are left | No |

After a permanent launch failure, the occurrence ends as *not started* if there was no earlier attempt, and as *failed* if an earlier failure was saved. The history then names the attempt that could not be launched, and still shows interrupted ones, because those may have run. If there were only interrupted attempts, it ends as *unknown* (Q02-R2).

**The schedule stays busy** until the occurrence has ended. Then the Q03 rule applies: the latest due time that has passed is accepted, older ones are skipped. The entry for the gap also gives the saved facts about a pending retry: "02:00 was unfinished. It failed at 02:00:05. Retry 1 was planned for 02:00:15." It mentions the start of the retry only if the launch is established, and gives no reason for a delay it does not know. It stays one entry per gap and blocking occurrence.

**After a restart** the plan is the same as before, because it follows from what was saved with the failure: its time and the number of failures. No timer is saved. If the planned time has not come yet, the service waits for it. If it has passed, the retry is eligible at once, before any newer due time of this schedule.

**While a retry waits,** the caller can see which one comes next, when, and which due times are waiting behind it.

#### When a COMMIT is in doubt

The service can die or lose its connection while the database is still working on a transaction. Its outcome is then unknown. An unconfirmed COMMIT proves neither success nor rollback.

**Nothing is decided about a schedule until the outcome of its last transaction is final. Then the service reads what is saved, and only then decides.**

| What was being saved | Committed | Not committed |
|---|---|---|
| A result, and the service died | Result, count and planned time stand | The attempt is interrupted and recovered |
| A result, and the service is alive | The same | The service saves the known result again. **The command is not repeated** |
| The acceptance of a due time | The occurrence is owed | Nothing is owed. The due time is judged again (Q03) |
| The start of an attempt, and the service died | It may have been launched, so it is interrupted and recovered | Decided again |
| The start of an attempt, and the service is alive | Nothing was launched yet. The service launches it, once, **if the schedule is still active** (Q04-R1) | Decided again |

*Changed in Q04-R1:* the first version launched such a start in any case. But a pause or deletion can be saved and confirmed before the service learns that the start was saved. The command would then start after the confirmation. Both reviewers found this sequence. Now the service reads the state again under the lock: if the schedule is paused, the start is held back until the resume, and if it is deleted, it is never launched. The order of launch and confirmation is described in [Q05](#no-launch-after-the-confirmation).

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

*If a second instance runs by accident* (analysis, not tested), lock first still keeps decisions in order: both cannot accept the same due time, and neither overwrites a saved result. It does **not** protect against overlap. The second instance does not know that a command is running in the first, takes the attempt for interrupted and starts the command again. A lock guards against this since [Q08-2](#stopping-database-outage-and-a-second-instance-q08-2).

The limits and their values are in [Q08-2](#time-limits).

### Why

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

Evidence: [retries](docs/evidence/q04-retries/README.md), with the waits scaled down except for one case; [COMMIT in doubt](docs/evidence/q04-commit-in-doubt/README.md), including the runs that failed and what was changed.

### How it will be checked

The tests use the real waits of 10 and 20 s, so no setting for shorter waits is needed.

| Scenario | Expected | Defects it catches |
|---|---|---|
| Two retries, the command always fails. The service is killed during the first wait and again during the first retry. Watched until 40 s after the last failure | Four starts, one key, waits of 10 and 20 s, "failed, all used up", then the next due time on time | The wait is lost, hidden or starts again; it does not double; an interruption uses up a retry; a new key; the count starts again; a retry too many |
| One retry. The service is down past the planned time and two more due times. A neighbour without retries fails too | The retry first, then the latest due time, the rest skipped with the pending retry named. The neighbour is not repeated | The retry is dropped; a newer due time runs first or beside it; retries nobody asked for |

The basic kill test keeps retries off. A COMMIT in doubt has its own fixed test (Q13).

## Pause, resume and delete (Q05)

The short form of this decision is [ADR 0005](docs/adr/0005-pause-holds-owed-work-delete-ends-it.md).

### What was proposed

- **What a pause stops:** only new due times, or everything that has not been launched yet (chosen).
- **What happens to a waiting retry during a pause:** it is cancelled, or it is kept (chosen).
- **What a resume catches up:** the latest due time that passed, or nothing (chosen).
- **What a deletion does to work in flight:** refuse it while a command runs, end the command, or let the command continue and start nothing more (chosen).

### What we will do

- **Pause.** Once it is confirmed, no command of this schedule is launched until someone resumes it. A command that is already running may continue.
- **Resume.** Work that the pause held back continues first. Then the schedule runs again from its next due time. Nothing is caught up.
- **Delete.** Once it is confirmed, no command of this schedule is ever launched again. A running command may continue. The schedule is gone from the list, its history stays readable. A deletion cannot be undone, and the ID is never used again.

*Confirmed* means that the caller received a success answer. The change is then saved, and holds until an opposite request is saved.

| At that moment | Pause | Delete |
|---|---|---|
| The command runs and succeeds | Success is saved | Success is saved |
| The command runs and fails | The failure is saved, with the time of the next retry if one is left. The retry is held back | The failure is saved. No retry |
| The command runs and the service dies | Interrupted. Recovered after the resume | Interrupted. Not recovered |
| Accepted, no attempt yet (Q03-R2) | Held. Gets its first attempt after the resume, with its original due time | Never launched, ends as *not started* |
| Interrupted before | Eligible for recovery at once after the resume | Not recovered |
| A retry is planned | Keeps its time. If that has passed, it is eligible at once after the resume | Dropped |
| Waiting for resources, or a start that was saved but never launched | The same attempt is launched after the resume | Never launched |
| Due, but not accepted | Skipped, because of the pause | Skipped, because of the deletion |

**How an occurrence ends after a deletion.** A known result is kept. Otherwise it ends as in [Q02-R2](#execution-guarantee-q02): *failed* if a failure was saved, *unknown* if there were only interrupted attempts, *not started* if nothing was executed. The history names the deletion as the reason why nothing followed. If nothing is running, this happens in the same step as the deletion.

**Due times after a resume.** The schedule keeps its original rhythm. Every 10 minutes, with 10:00 done, paused at 10:03 and resumed at 10:26:

| | Original rhythm (chosen) | Counted from the resume |
|---|---|---|
| Next due time | 10:30 | 10:36, then 10:46 |
| Predictable | Yes, no matter how often someone pauses | Only if you know the last resume |
| Skipped | 10:10 and 10:20, one entry | The old rhythm ends in the middle, and the history has to explain two |
| Keys | `.../10:30:00.000Z`, as if there had been no pause | Different ones after each pause |
| Cron schedules | The same rule | Not possible, so two rules would be needed |

A due time belongs to what applied at its exact moment. **So a resume at exactly 10:30:00.000 skips 10:30, and 10:40 is next.** In the same way, a due time that was not accepted before a pause at the same moment is skipped. That is one comparison for all three requests, and every due time is counted exactly once.

Skipped due times are recorded as in [Q03](#missed-and-overlapping-work-q03), one entry per gap. Here the rule is "the schedule was paused from 10:03 to 10:26", instead of "a newer due time was accepted". Due times that had passed before the pause have their own entry, because their circumstances differ. A long count may follow later and does not hold up the request.

#### No launch after the confirmation

A command counts as **started** when the operating system has created its process. The service learns this from Node.js at once. If it cannot be created, nothing has started.

**The mechanism: one turn at a time per schedule, in the memory of the service.** Decisions, saved results and requests for the same schedule take turns.

1. A decision takes its turn, locks the schedule, reads that it is active, saves the start and commits. The lock is released.
2. In the same turn, it launches the command. The turn ends when the process exists or could not be created. The command then runs without a turn, a lock or a transaction.
3. A pause or deletion that arrives meanwhile waits for its turn. Then it locks the schedule, saves the change and commits. Only then is it confirmed.

So there are two cases. If the request is first, the decision finds the schedule paused or deleted and saves no start. If the decision is first, the command has already started when the request is confirmed, and the caller sees it as running. **Arriving is not enough:** until the confirmation, a launch may still happen.

*Every launch needs a fresh decision.* If the reply to a saved start is lost, or resources are missing, the turn ends without a launch. The next try takes a new turn and reads the state again. This limits the rule of Q04 that a live service launches such a start once ([below](#when-a-commit-is-in-doubt)).

*Why in memory:* the order only matters while the service lives. If it dies, no launch is left waiting, and what is saved decides. There is one instance, and decisions already have to run one at a time per schedule (Q04), so nothing is added. A last look at the state before the launch is not enough: in our test the pause was confirmed between the look and the launch. Holding the lock across the launch would work too, but breaks the rule of Q04 that no lock is held once a command starts.

#### Requests at the same moment

They take effect in the order in which they are saved, not in the order in which they were sent or answered.

| At the same moment | Result | What the callers see |
|---|---|---|
| Pause and resume | The one saved last holds. Both orders are correct | Both are confirmed. Reading the schedule shows which one holds |
| Delete and resume | Always deleted. A resume saved before it is undone by it, one that comes after it is refused | The deletion is confirmed. The resume is confirmed or refused |
| Delete, and the command ends | One start, and the real result. Never a retry | The deletion is confirmed |
| Pause or delete, and a start waits for resources | Held back or never launched, see above | Confirmed at once |

**Lost answers.** All three requests follow the rule for a [COMMIT in doubt](#when-a-commit-is-in-doubt).

- **A missing answer means unknown.** Reading the schedule does not settle it: while the earlier transaction is still running, the service can only show what was saved before.
- **Repeating the request settles it.** The repeat waits for the lock, and so for the earlier transaction. If the change was saved, the repeat finds it and changes nothing: no second entry, no new time, no due time skipped, no start.
- **If the outcome stays open too long,** the caller is told that the request is not confirmed, never that it succeeded.
- **After someone else's opposite request, a repeat is a new request.** Repeating an old resume can start a schedule that a colleague has paused since.

### Why

The lead engineer's reasons:

- A confirmed pause must prevent further launches, including recovery. Otherwise a command could go on crashing the service although someone asked to stop it.
- Keeping accepted work and pending retries during a pause preserves what the caller wanted.
- A deletion explicitly ends that responsibility, while the history stays to explain what happened.

The team's analysis:

- Whoever pauses on purpose expects the time to be left out. Catching up could start a nightly job in the middle of the day.
- Even a short pause would silently drop a retry if pauses cancelled them. `architect-audit` first preferred that, and that one saved start may still follow a confirmation. The experiment changed its mind on both.
- Refusing to delete while a command runs would leave no way to get rid of a command that hangs. Ending the command needs the rules of Q07.

**Limitations we accept**

- Held work is eligible right after the resume, even if it is days old. Only a deletion drops it.
- Due times during a pause are skipped, so a short pause at the wrong moment costs a nightly run, visibly.
- A pause does not end a command that hangs. Its [time limit](#running-commands-q07) does.
- During a crash loop, a request must be saved while the service is up. If it crashes too fast, nobody can pause or delete the schedule (Q08).

Evidence: [pause, resume and delete](docs/evidence/q05-pause-delete/README.md).

### How it will be checked

The observer trusts the ledger that the command writes and the moment at which it received a confirmation. A start in the ledger after that moment, and before the next resume is sent, is a violation. A command writes its line a moment after its launch, so a line that follows the confirmation within a fraction of a second proves nothing.

| Scenario | Expected | Defects it catches |
|---|---|---|
| Extends the Q04 check: a short pause while a retry waits. Then a long one, requested twice, with a restart and two due times in it | The retry as planned. Then no start until the resume, the retry with the same key, the next due time on time, the skipped ones explained by the pause | A pause forgotten after a restart, a lost retry, catching up, a shifted rhythm, a repeat that changes something |
| Extends the kill test: pause while the command runs, then kill. The same with a deletion. Next to it, a command that fails after the deletion | No start until the resume, then the recovery. After the deletion no start ever, "unknown" or "failed" in a readable history, and a resume is refused | Recovery or retry in spite of the request, lost history, a wrong ending, a deleted schedule that comes back |
| Random and simultaneous requests in the chaos mode (Q13) | No violation. Every due time exactly once, as accepted or skipped | Late launches, due times counted twice or not at all |

The gap between a saved start and its launch cannot be aimed at from outside. Random requests can find a violation there, but not prove that there is none.

## Build or reuse the engine (Q06)

The short form of this decision is [ADR 0006](docs/adr/0006-small-engine-on-postgresql.md).

### What was proposed

- **Build** a small scheduler on PostgreSQL (chosen).
- **A queue in the same database:** pg-boss, or BullMQ with its PostgreSQL backend.
- **Durable workflows as a library** in the same database: DBOS.
- **Durable workflows as a separate server:** Temporal.

Left out without an experiment: schedulers that live only in memory, Graphile Worker, because a killed worker keeps its job locked for four hours by default, and Dkron, a clustered service with its own storage.

### What we will do

The service runs the schedules itself. PostgreSQL holds the only truth: schedules, occurrences, attempts and skipped due times. The service finds due work there and follows the rules of Q02 to Q05. How it finds the work is described in [Finding due work](#finding-due-work-q15). A library reads cron expressions. It is chosen in Q09. Other supporting libraries stay possible.

**It stays specific to this assignment.** It is not a workflow engine, and it has no extension points for later needs. Each mechanism needs an approved requirement or a failure we have shown.

### Why

The lead engineer's reasons:

- There is one instance.
- Keeping scheduling state and execution history in our own PostgreSQL tables is simple to operate.
- Much of the behavior is specific to this application, and we must implement it either way.
- Temporal is a credible alternative. The responsibility for correct recovery is accepted in exchange for the simpler deployment and operation.

**The experiments do not name a winner.** Used as their documentation intends, none of the four engines kept all our rules. With code of ours around them, pg-boss, DBOS and Temporal passed the same twelve failure scenarios as our own prototype. Additional experiments cover rules that those did not reach. The [evidence](docs/evidence/q06-engines/README.md#results-at-a-glance) shows for each candidate what passed, failed, was not tested or does not apply.

**The mistakes we found were ours.** They sat between the saved state and the running command. Our own prototype recorded an interruption that never happened. Our DBOS adapter refused a deletion, our DBOS and Temporal adapters lost the planned time of a retry, and our Temporal adapter started a second command next to the first. All are corrected. Planted in our own engine, the mistakes of the adapters are noticed by the tests too. So an engine does not remove the mistakes at its border with our code, and building does not avoid them.

#### What each engine takes over, and what stays with us

| | Own | pg-boss | DBOS | Temporal |
|---|---|---|---|---|
| Waiting for a due time or a retry | We | Engine | Engine | Engine |
| Noticing an interrupted run | We, at the start | We, at the start | Engine, at the start | Engine, by a timeout |
| Saving the progress of a run | We | We | Both | Engine |
| Order of decisions for one schedule | We, by a lock | We, by a lock | We, by a lock, and one workflow at a time | Engine, one workflow per schedule |
| Latest due time only, reasons for skips, what a failure is, pause and delete | We | We | We | We, as workflow code |
| No launch after a confirmed pause | We | We | We | We |
| Starting commands, their output and cleanup | We | We | We | We |
| Second start while the first still runs | Cannot happen by a timeout | Cannot happen, our tables decide | Cannot happen by a timeout | We, because a timeout can be wrong and an old delivery can arrive late |

#### Temporal

- **It removes** our locks, the search for due work, the saved waiting times, the detection of interrupted runs, and the repeated saving of state and results.
- **We would keep** the rows marked "We" above, and a table for the history, because Temporal deletes finished workflows after a configurable time.
- **It adds** a server with 43 tables and its own setup and upgrades, a timeout that has to fit our commands, and rules for changing workflow code: a running workflow must replay the same way after an update.
- **Where the truth lives:** in Temporal. Our history table would be a copy that is written a moment later. In our prototype, the schedule waits until the copy is saved.
- **A missing or repeated run:** we would read the event history of the workflow in Temporal's interface and compare it with our table and the service log. With our own engine, it is the tables and the service log.

**"Temporal handles uncertain commits" means only its own state.** If the reply to a saved step is lost, Temporal finds out by itself whether the step was saved. We tested this with a held-back COMMIT in its PostgreSQL: the command was not repeated. It cannot know the outcome of anything outside:

- *A command whose result was never reported* may have finished. Temporal starts it again, as we do. The [documentation](https://docs.temporal.io/develop/python/best-practices/error-handling) calls this at-least-once, and DBOS says the same of its steps. The promise of Q02 would not get stronger, and commands would still need the key. In our first version, Temporal even repeated a command whose result the living service already knew, because its timeout had passed. Q02 allows a repeat without a saved result, but Q04 does not if the service knows it. The mistake was in our code and is corrected.
- *A transaction in our own database,* such as the one for the history table, can still have an unknown outcome. It has to be safe to repeat.

#### pg-boss and DBOS

In our versions both keep all four tables of our own engine and the rules in them.

- **pg-boss** adds its job tables. A job is only a prompt to look at our tables. Prompts for a due time or a retry are saved in the same transaction as our decision. The others are sent afterwards, and at the start every schedule gets one. A surplus prompt starts nothing twice, because our tables decide. So the two cannot disagree about a run, but a lost prompt would leave a schedule silent until the next one.
- **DBOS** adds the saved steps of its workflows. A step and our tables are saved one after the other, so after a crash a step can run again, and our code first looks up what it has already done. In our integration, a schedule once stood still because DBOS did not repeat a query after an error that is not on its list. A small wrapper solved it.

#### Why BullMQ left before the second stage

In our configuration, a newer due time started while an interrupted one was still open. That could be corrected, with our tables deciding and BullMQ only delivering. But this is the part pg-boss already plays in the comparison. pg-boss needed no such correction, and a second queue would not have told us more. This is a reason not to test it further, not a judgment that BullMQ cannot do it.

#### Measurements

Prototypes on one laptop, due every 3 s. Conditions and limits are in the [evidence](docs/evidence/q06-engines/README.md#cost-costsh).

| | Own | pg-boss | DBOS | Temporal |
|---|---|---|---|---|
| Killed 0.7 s after a start: next start, counted from the first | 2.6 to 3.3 s | 3.5 to 4.1 s | 3.4 to 3.6 s | 4.3 to 5.1 s |
| Connection cut from second 2 to 7: next start after a command of 9 s | 9.1 s, on time | 9.6 to 10.2 s | 9.1 s, on time | 11.1 to 20.9 s |
| Memory of all containers, five schedules | 78 to 136 MB | Not measured | Not measured | 416 to 473 MB |
| CPU of PostgreSQL, in % of one core | **47** (first measurement 53 to 61) | Not measured | Not measured | 4, plus 7 for the server |
| Lines of our code | 111 | 129 | 153 | 102 |

- **Polling is the price of this prototype.** It looks for work every 50 ms and opens a new connection for each schedule each time. With 500 ms, PostgreSQL needs 6 to 7 %, but commands typically start 0.2 to 0.4 s late. This is not the inherent cost of building, but it has to be solved (Q15).
- **Temporal ran in two configurations.** The failure scenarios ran on its development server, the cost was measured with PostgreSQL. The second one has now passed the twelve scenarios too.
- **Times depend on settings,** for example a timeout of 2 s for Temporal. We did not isolate why it starts late after a cut, or once stood still for 12.5 s when its server was frozen repeatedly.
- **Line counts** come from small prototypes and are only supporting information. They would grow with every option.

**Our experience may favor building.** We had written similar prototypes for three questions, and none with the other engines.

**Limitations we accept**

- Every mistake between database, process and restart is ours to find.
- **None of these four protects healthy schedules from a command that crashes the service every time.** Next to one, a healthy 2 s command never finished within 42 s, with ours, pg-boss, DBOS and Temporal alike. [Q08](#crash-loops-q08) deals with that.
- Not tested: a full Compose restart, for Temporal the COMMIT of a start in doubt and a rollback in its database, and two gaps in our DBOS adapter. None of them counts for or against a candidate.

### When we would decide again

The decision rests on the sum of what we have to build, not on each part. **From Q07 on, every decision that adds something an engine could provide ends with a look at the whole list,** at its complexity and at its measured cost, recorded in the [decision index](llm-log/commits.md#cumulative-complexity). Q06 is reopened if one of these happens:

| Finding | Question |
|---|---|
| Processes cannot be supervised or cleaned up reliably from the service, so commands need a separate worker | Q07: did not happen |
| Protection against crash loops needs a second process, or a queue with its own state and timing | Q08: did not happen |
| Pausing or deleting during a crash loop needs a coordinator outside the service | Q08: did not happen |
| The rules for locks and uncertain transactions need more than one kind of transaction, or a guard against a second instance that is a protocol of its own | Q08: did not happen |
| The state needed for history, output, export or metrics no longer fits into the same tables and transactions | Q10 to Q12 |
| The kill test or the chaos mode finds a violation whose correction needs a new coordination mechanism | Q13 |
| Several machines or schedules made of several steps become a requirement | Any |
| Finding due work costs clearly more than an engine would, at the delay we need | Q15: did not happen |
| **None of the above alone, but** an engine could now replace a substantial part of our code for coordination, recovery and waiting together, and keep the guarantee and the history | Any, from the whole list |

**After Q07** the decision stands. Q07 added two kinds of work:

| Ours with any engine | An engine could simplify it |
|---|---|
| User numbers and rights, clean-up, blocked state, process limit, the cause of an end, the check at the start | The number of places, who is next, the timer of the limit |

The right column is about 20 lines of the prototype. The left column would not get smaller, because the worker of an engine would have to run in the same container and its own timeout would have to fit our clean-up.

Two mechanisms that are reasonable alone can be too much together. That is why the whole list is looked at each time. An engine counts as an alternative only for what it really takes over. A change of engine needs the lead engineer's explicit approval.

### How it will be checked

No test of its own. The kill test and the failure tests of Q02 to Q05 see only the HTTP interface and the ledger that the commands write. They know nothing about the engine, so any alternative can be judged by the same behavior and the same guarantee.

## Running commands (Q07)

The short form of this decision is [ADR 0007](docs/adr/0007-one-user-number-per-schedule.md).

### What was proposed

- **Finding everything a command leaves behind:** by process group, by a marker, with a native helper, with a cgroup for each run, or by the user it runs as (chosen).
- **At the time limit:** ask the command to stop and kill it later, or kill it at once (chosen).
- **Who runs next:** work that had already started, or whoever has waited longest (chosen).
- **A process limit:** none, one for the whole container, or one for each command (chosen).

### What we will do

**Every schedule has its own user number.** Its commands run as this operating system user, without any special rights. One call ends every process of that user and no other, also hidden ones.

**What a command is told,** as environment variables:

| Variable | Example | |
|---|---|---|
| `SCHEDULER_IDEMPOTENCY_KEY` | `<schedule id>/2026-12-24T11:00:00.000Z` | [Q02](#execution-guarantee-q02) |
| `SCHEDULER_DUE_TIME` | `2026-12-24T11:00:00.000Z` | The original due time, always in UTC |

Both are the same for every attempt of an occurrence: first attempt, retry, recovery, and after a pause. So a late command can work on the right period, or decide that its work is no longer useful and end with exit code 0. The service itself never drops accepted work because of its age.

**From the end of a command to the next start**

1. The command ends. That is the `exit` of its process, and the duration is measured up to here.
2. Two things begin at once and do not wait for each other: **the clean-up,** and **collecting the rest of the output, for at most 100 ms, followed by saving the result.** So the clean-up works without the database and without the output. One exception, found while building: if a command ends by `SIGKILL` while the service itself is trying to kill it at its limit, the clean-up waits up to 100 ms for the report of that kill. Otherwise it would end the reporting process too, and a real time limit would be recorded as an unexplained signal.
3. The clean-up is **confirmed** when a kill has worked and no process of this user is left. Only then the place is free, and the next attempt of this schedule can start.
4. If that takes longer than a second, the schedule is shown as **blocked**, with the reason and since when. It keeps its place until the clean-up is confirmed.

*Changed in Q07-R1:* the first version saved the result at `exit` without waiting for the output. The reason for the change and its rules are in [the end of the output](#the-end-of-the-output-q07-r1).

**Time limit.** 1 hour, or 1 second to 24 hours if the schedule says so.

- It applies to each attempt from its launch. A recovery or a retry gets the full time again.
- At the limit everything is killed at once. That is a failure, so a configured retry follows. It can leave half-done work behind, for example a file written in part, and the retry repeats what was already done.
- The history shows separate facts: limit, duration, whether the limit was reached, whether the service sent a kill, and how the command ended. It says **"time limit"** only if the limit was reached, the command was still alive then, the kill of the service worked, and the command ended by SIGKILL. The signal alone proves nothing. After a crash the duration is unknown.

#### Places

**At most 8 commands run at the same time.** The operator can change that. A place is taken from the launch until the clean-up is confirmed, also if the schedule is paused or deleted meanwhile. A waiting retry or an unsaved result takes none.

**Whoever has waited longest is next, among those that are eligible.** The only exception are suspects after repeated crashes: one at a time, the shortest last run first ([Q08](#crash-loops-q08)). *Eligible* means that nothing but a place is missing: the schedule is active and has accepted work, a planned time has come, and its last run is cleaned up. **All of this together.** Everything else is left out of the choice. It can hold up others only by a place that it still occupies.

| Work | Eligible from, if nothing else is missing | Waits since |
|---|---|---|
| Newly accepted | The acceptance | Its due time, or the end of the last run if that is later |
| Interrupted | The restart, for a suspect the end of its wait (Q08) | The start of the interrupted attempt |
| Retry | Its planned time | Its planned time |
| Held by a pause | The resume | The same as without the pause, so it is usually next |
| Held up by the clean-up of the last run | The confirmed clean-up | The same as without the hold-up, so it is usually next |

*Waits since* decides the order, and it is calculated from saved data, so it survives a restart. It is not the moment of the launch. The history keeps due time, acceptance and launch apart.

**Nobody waits forever,** because this time is fixed while a schedule waits, and whoever had a turn goes behind it. That needs:

- a fixed number of schedules, and nobody who resumes held work again and again,
- places that become free, so commands that can be ended and cleaned up,
- commands that can be launched,
- a service and a database that stay up long enough. In a crash loop they do not. That is [Q08](#crash-loops-q08), with a known exception.

There is no promise of how long the wait is.

**A blocked schedule takes one place, not more.** If all places are blocked, nothing starts any more. Due times are still accepted, results saved and requests answered, and the service shows which schedules block and why. The operator removes the cause and restarts the container, which ends all processes. Saved results stay, retries keep their time, and accepted work runs. The service does not restart itself: the cause lies outside, and a restart would end healthy commands too.

#### Rights and limits

**The service** runs as root with only two rights: `SETUID` and `SETGID`, to start and end commands as another user. As a normal user it handed them on to every command. **A command** has no rights, cannot get any, and cannot see the environment of the service. Its only group is 20000, for folders that several schedules share. This protects against mistakes, not against hostile code: network, memory, disk and shared folders are open.

**At most 512 processes and threads for each schedule.** The operator can change that. The shell that starts a command sets the limit. It does not apply to the clean-up.

| | |
|---|---|
| The container needs room for | Places × limit + 100, so 4,196. Whoever raises one has to check the others |
| The 100 | Are out of reach for commands. The service, Docker's init and the clean-up use them, so watching, ending and recovering still work when every command is at its limit |
| If the container has less room | The service does not start and says why. It cannot see limits further up on the machine |
| Not reserved | Memory, CPU and disk. A command can still use them up |

**The numbers are 30000 to 59998,** given out in order and never again, not even after a deletion.

- *Why this range:* the system uses the numbers below 1000, normal users are counted up from 1000, and 60000 to 65535 are reserved. Larger ones often do not exist in a container with remapped users or in rootless Docker, which by default have 65,536 numbers.
- *Used up,* after at most 29,999 schedules, because a failed attempt to create one can use up a number too: creating one is refused with a clear error. The others carry on. The way out is a new installation.
- *At the start,* the service runs a trial command as 59999. If that number does not exist, or the command has more rights than it should, the service does not start.

**If someone else on the machine has the same number:**

| Who | Effect |
|---|---|
| A second installation of this service | Both share the process limit, because Linux counts a number over all containers. If one is at the limit, commands in the other cannot start processes. Clean-up still works |
| A user of a Linux host, for example from a company directory | The same. This user can also end these commands, and owns the files they write to a folder of the host |
| This service with a new database but old data folders | New schedules own the files of old ones. Reset both together |

**Supported:** one installation per machine, Docker in its normal mode with Docker's init, and named volumes. **Not supported, because not tested:** rootless Docker, remapped users, SELinux and folders of the host on Linux. **A native Linux host is planned, but not verified yet.** The first CI run does that ([Q13](#failure-checks-q13)).

The service checks its position at the start, as in Q02. When its process dies, Linux ends all commands, whoever they run as.

### Why

The lead engineer's reasons:

- A recovery after half a second instead of ten does not justify that healthy schedules starve completely in a crash loop.
- A command has to know its original due time, so that it can process the right period and judge whether late work is still useful.
- The numbers 1 hour, 8 and 512 are accepted as engineering judgments.

The team's analysis:

| Left behind, or done by the command | Process group | Marker | Native helper | **Own user** |
|---|---|---|---|---|
| A process in a new session | Survives | Ended | Ended | Ended |
| The same, without environment | Survives | Survives | Ended | Ended |
| Kills everything it can reach | Service dead | Service dead | Service dead | Ended |

- **A cgroup for each run** is the closest alternative. It needs Docker 28 for writable cgroups. With one common user, a careless `pkill` hits other schedules. With a user for each schedule, it adds nothing.
- **A pool of numbers** needs no saved number, but then a job loses access to its own files.

| 2 places | Longest waiting first | Started work first |
|---|---|---|
| Recovery after a kill waits | About 10 s | About 0.5 s |
| Results of each of six healthy schedules in a crash loop | **7** | **0** |

- **1 hour:** the brief names checks, hourly reports and nightly suites. Two of them fit, and a suite sets its own limit. Too short fails visibly, too long holds a place in silence.
- **Kill at once:** commands have to survive a sudden end anyway. A request first needs a second time and makes exit code 0 ambiguous.
- **8 places:** jobs that mostly wait finish twice as fast as with 4. Jobs that compute gain nothing on 4 CPUs. `architect-review` preferred 4, `architect-audit` 8.
- **512 processes:** *measured* is that seven commands at this limit did not disturb a neighbour, and that twelve Node.js processes needed 85. *Judged* is the number itself. With 64 the same work did not fail but hung. One line in Compose would be simpler, but also stops the clean-up when another container uses the same number.

**Limitations we accept**

- Under load, a recovery, a retry or resumed work waits for a place like all others. If all places are taken for an hour, it can wait an hour.
- Someone else's SIGKILL in the milliseconds before ours is recorded as "time limit".
- A nightly suite of more than an hour fails until someone raises its limit.

Evidence: [cleaning up](docs/evidence/q07-commands/README.md), [boundaries of the clean-up](docs/evidence/q07-boundaries/README.md), [places, limits and causes](docs/evidence/q07-places/README.md).

### How it will be checked

The command writes its start, key and due time to a file in a named volume. The observer reads it from its own container, not through the service or its database. **If the file is missing or cannot be read, the test fails.** That is never taken as proof that nothing was launched.

| Scenario | Expected | Defects it catches |
|---|---|---|
| Extends the kill test: the command leaves a hidden process behind that holds a lock | The lock is free when the next attempt starts. The due time is the original one | A clean-up that misses it, a new due time for a recovery |
| Extends the Q04 check: the same before a retry | The same | The same, while the service is alive |
| A command that hangs, one retry | Ended at the limit, "time limit", one retry. A command that kills itself is not called that | No limit, no retry, a guess from the signal |
| More schedules than places, with a kill | Every schedule makes progress. No attempt in the history that never started | Starvation, too many at once, false interruptions |
| A command that starts processes without end | A neighbour stays on time. The command is ended at its limit | No process limit, a clean-up that cannot start |

A blocked clean-up can be caused from outside, by a container that forbids kill signals, as in the experiment. It is a test of the product (T005).

## Stopping, database outage and a second instance (Q08-2)

The protection against crash loops is a separate decision, see [Q08](#crash-loops-q08).

### What was proposed

- **Stopping:** end at once, or give running commands a short time (chosen).
- **Database outage:** end the service, or stay alive and start nothing (chosen).
- **Second instance:** nothing, a lock in the database (chosen), or a lock on a file in a shared volume.

### What we will do

**There is one way of recovering.** Whatever has no saved result is interrupted and repeated with the same key ([Q02](#execution-guarantee-q02)). Everything here only makes that rarer, or keeps it from being started twice.

#### Stopping

From `SIGTERM` or `SIGINT` on:

1. Nothing new is accepted or started. A change over HTTP that has not begun gets 503, and one that has begun gets its true answer or "unknown whether it was saved".
2. **Running commands get 8 s in total,** from the signal, by a clock that can't jump. That includes the end of their output, the clean-up and saving the result.
3. Once nothing runs and everything is saved, the service ends immediately.
4. After 8 s it ends anyway and saves nothing more. Linux ends the remaining commands with it.

**A command that is cut off is interrupted, not failed.** It uses up no retry and is repeated after the next start. An occurrence with a saved success never runs again. Compose waits 15 s before it kills the service, so 7 s are left as a margin.

#### While the database is away

- The service stays alive, however long it takes. Nothing is accepted or started, because that has to be saved first.
- Running commands finish. Their time limit and clean-up don't need the database.
- A known result stays in memory, at most one for each schedule with its last 16 KiB of output, and is saved when the database is back. The command isn't repeated.
- This is never a failure of a command and uses up no retry.
- **If the service dies during the outage, the results in memory are lost.** The commands then run again with the same key, although they had finished.

#### Only one instance owns the installation

The owner holds one advisory lock of PostgreSQL, on a connection of its own.

| Situation | What happens |
|---|---|
| **Start** | The service waits for the database as long as needed, then up to 10 s for the lock. Before it has the lock it changes nothing, not even the schema, and answers 503 to everything. `/healthz` says why |
| **Somebody else has the lock** | It ends with a clear message and has touched nothing |
| **The connection with the lock breaks, or doesn't answer for 2 s** | The service no longer knows whether it is the owner. It starts nothing and saves nothing, and changes get 503. Commands go on, with time limit and clean-up |
| **The database is back** | It takes the lock again. Then it saves the known results and reads the state of everything that was in doubt ([Q04](#when-a-commit-is-in-doubt)). Only after that does it go on |
| **Somebody else was the owner in the meantime** | It ends immediately and saves nothing, because the other one has already taken over its work. Its commands end with it. Each new owner raises a number in the database, so this is noticed even if the other one is gone again |

**What Docker does then:** `restart: unless-stopped` starts a service that has ended again. A second one therefore keeps trying, and takes over when the first one is gone. How exactly is measured and added here.

**This protects against a second start by mistake, not more.** Several instances on purpose are not supported.

**When the owner changes, two commands of one schedule can overlap.** The new owner sees the unfinished work and repeats it, as after any crash. It can't reach the processes in the container of the old one, and a lost lock doesn't stop them. They end with the old service. How long that takes depends on what the old one can still see:

| The old service | Its commands end |
|---|---|
| Has died | With its container, before or while the new one takes over. PostgreSQL releases the lock a moment later |
| **Reaches the database again** | As soon as it reads the other number or finds the lock taken. A matter of seconds, measured with O10 |
| **Doesn't reach the database, but the new one does** | **Only when they are finished, at the latest at their time limit** (1 hour by default, 24 at most). It can't know that somebody else has taken over |

The last case needs a second instance and a broken network at the same time. We accept it: ending all commands at every outage would repeat work that is about to finish. Only both starts with the same key let the receiver of the work notice it.

**Two different promises:**

| Kept | Not kept |
|---|---|
| A second service that starts by mistake changes nothing while the first one has its lock | "Never two at the same time." That would need the old commands to stop at the moment the lock is lost, wherever they run |

**To replace an instance on purpose:** stop the old one, wait until its container is gone, then start the new one. Never start the new one first. The [README](README.md#stopping-updates-and-outages) has the steps.

#### Time limits

| Limit | Value | Ends |
|---|---|---|
| Waiting for the lock of a schedule | 500 ms | PostgreSQL |
| One transaction | 5 s | PostgreSQL 17 or newer |
| Waiting for an answer | 10 s | The service. It closes the connection |
| `/healthz` | 1 s | The service |

**A limit that expires decides nothing.** The next decision takes the lock and reads what is saved.

#### A clean-up that hangs

The API shows the schedule as blocked, with the reason and since when, one second after the clean-up began. **Time alone never allows a new start.** If the process that ends the others hangs itself, the service starts another one after 5 s. That one also ends the first, because it belongs to the same user. Only a clean-up that has worked releases the schedule. Other schedules go on.

### Why

The lead engineer approved the 8 s, staying alive during an outage and the lock in the database. Their conditions: keep the lock until the end of the shutdown, do nothing while ownership is uncertain, answer nothing before it is certain, and claim no more than protection against a start by mistake.

The team's analysis, from single runs of `architect-audit` with commit `5570a36`:

| | Before this decision |
|---|---|
| Stop | A command of 4 s was cut off and repeated |
| 20 s without a database | Result saved afterwards, nothing repeated |
| **Second container on the same database** | The same command ran twice at the same time for 4.59 s, and the real result was thrown away |

- After a kill, PostgreSQL released the lock within 150 ms. After a lost network it still held it after 6 s, so the connection needs its own short checks.
- `architect-review` preferred the lock on a file. It would also work during an outage, but needs another volume and doesn't see an instance that has its own.

**Limitations we accept:** commands of more than 8 s are repeated after every planned stop, unless the schedule is paused first. The two gaps above: results in memory, and two instances for a moment.

Evidence: [live runs and review](docs/evidence/q08-shutdown/README.md).

### How it will be checked

On the real service with the Compose file of the product, judged by the file of the commands and not by the history alone: the scenarios O1 to O13 in the [mandatory checks](docs/tasks/mandatory-checks.md#stopping-outage-and-ownership).

## Crash loops (Q08)

A command can bring the whole service down, for example by using up the memory. Q02 repeats interrupted work without a limit, so the same command can do that again and again, and every crash interrupts everyone else.

### What was proposed

First, when a protection is good enough (Q08-1, [below](#how-it-was-judged-q08-1)). Then the protection itself:

| | Idea | Result |
|---|---|---|
| None | Q02 and Q07 as they were | Healthy schedules miss the limits in workloads A, B and F [M] |
| `sp` | Waits that grow after each crash, nothing else | Simplest. Failed 5 of its 45 runs [M] |
| **R3d** | Growing waits, and only one suspect at a time | **Chosen** |
| R3e | R3d, and a schedule that crashed the service alone is told apart | Rejected |
| AR | After repeated crashes, all interrupted schedules wait together and take turns | Rejected |

**How to read the figures here:** **[M]** measured, on a test service with short commands. **[C]** calculated with simulated time. **[P]** proven on paper, under the stated assumptions. **[A]** assumed, not verified.

### What we will do

**1. Commands run out of memory before the service does.** Each command raises its own `oom_score_adj` to 1000, so Linux prefers it when memory runs out. **This is best effort. It isolates nothing and guarantees nothing.** A command can lower the value again, a healthy command can be hit instead of the hungry one, and it doesn't help if the service itself uses up the memory. All three were seen [M]. Such a command has failed by a signal, like any other, and that uses up a retry.

**2. Whoever keeps being interrupted waits longer and longer (R3d).** At the start, the service judges all schedules together that were running when it died.

- **Each interruption is a strike.** If suspects were running, only they get one. If several were, the one that started first gets none.
- **From two strikes on, a schedule is a suspect.** It waits before its next attempt: 0, 0, 5, 10, 20 s and so on. The wait is at most 25 s, or as long as its trouble has lasted if that is longer. In total it is never held back longer than k × (T + 15 s), or 25 s if that is longer. k is the number of schedules that keep crashing the service, T the longest time limit of an active schedule.
- **One suspect runs at a time,** the one with the shortest last run first. It doesn't wait for another suspect at its deadline, after a resume or for a planned retry. So two can still run together.
- **Everyone else** keeps the order "longest waiting first" ([Q07](#places)).
- **It ends** with a success at the first attempt. After a recovery that succeeded, the next due time can still wait, because the same command may crash the service again.

**A suspect is not the culprit.** It was running when the service died, more than once. A healthy schedule can be a suspect too. The service never says who caused a crash, and never pauses, gives up or fails a schedule because of one.

**3. What stays exactly as it was.** Accepted work is never dropped. Attempts never overlap. A crash uses up no retry. Nothing runs again after its result is saved. Same key, same due time, complete history. Pause and deletion work during every wait. **Once the crashes stop and the database is there, everything that is owed runs by itself, without an operator.**

**4. The status says why something waits:** a fixed code, the number of interruptions, and the end of the wait if it is known. `/metrics` has the number of schedules that wait for this reason and the age of the oldest unfinished interrupted occurrence. What to do then is in the [README](README.md#when-the-service-keeps-crashing).

#### What this changes in earlier decisions

| | Before | Now |
|---|---|---|
| [Q02](#execution-guarantee-q02), promise 1 | After a restart, a new attempt is allowed at once | A suspect may have to wait, within the limit above |
| [Q03](#missed-and-overlapping-work-q03) | Schedules are independent, except for places. Accepted work may start at once | The first start of a suspect's later due time may wait too, and suspects wait for each other |
| [Q07](#places) | Longest waiting first, for everyone | Among suspects, the shortest last run is first, one at a time |

#### The exception: a healthy command can starve

**While the crashes go on and nobody steps in, a healthy command can be interrupted forever.** Q08-1 required that every healthy command completes at some point. The lead engineer approved an exception: it applies only under a continuing crash loop. [All cases and how they were found](docs/evidence/q08-crash-loop/starvation/README.md).

| Proven cycle [P], time limit 1 h | The healthy command | Gets each time |
|---|---|---|
| Two schedules that crash the service 600 s and 5 s after their start | 3,300 s | 3,019 s, forever |
| Three, 30 s after their start | 3,595 s | 3,584 s, forever |
| Three, after 60, 600 and 600 s | 2,600 s | 2,474 s, forever |
| **One, 5 s after its start,** next to three healthy commands that take longer than their period | 3,595 s, and even one of 300 s | **5 s, forever** |

- **Why:** the healthy command has become a suspect itself. Its turn always comes late, or together with the culprit at the deadline, and the next crash comes before its end.
- **How often this happens is unknown.** Of 300 random patterns, hard on purpose, 83 had a healthy command without a result for more than a day. Continued to 60 days, 9 of them finished, 63 were still open without a proven cycle, and 11 repeat exactly, so they never finish [C].
- **The first cycle stays a regression scenario** for any improvement: crashes 600 s and 5 s after each start, a healthy command of 3,300 s.
- **A way out:** pause the likely schedules. In the calculated examples, the healthy command then had its result within 2.0 hours, with a time limit of one hour [C]. That is a sample, no promise. With a limit of 24 hours it can take about two days.

### Why

The lead engineer chose R3d because of the measured results, the complexity, the remaining risks and the time left.

The team's analysis:

- **It met every numerical limit** in 90 valid runs, 45 of them by `architect-review` [M]. In workload A, the service crashed 5 or 6 times instead of 40 or 41, and the latest result of the 2 s command came after 16.99 s instead of 61.9 s.
- **All its state belongs to one schedule,** apart from the times of the last restarts. So the engine of [Q06](#build-or-reuse-the-engine-q06) stays as it is.
- **The memory score removes the most realistic cause we found.** A report with 24 workers ended the service three times in every run without it, and never with it, in five runs each by both reviewers [M].

**Why not AR.** It is the only one that breaks all known cycles, on paper [C]. But it was never built, and by calculation it misses a limit in workload C in 4 of 8 orders. The unprotected service misses it in the same orders by calculation and passed when measured, so what AR would really do is unknown. It needs one decision over all interrupted schedules at once, so Q06 would have to be opened again. 6.5 to 10 hours of work were estimated, most of the reserve.

**Why not R3e.** It breaks the cycles with two or three culprits [C], but a single one still starves healthy work [P]. And it holds culprits back longer than allowed, in one example by 24 days with a time limit of 24 hours [C]. An idea to limit one of its counters to two would only have made its state smaller.

**When a stronger mechanism would be justified:**

- Nobody can react within hours, or the oldest interrupted work often gets old in practice. Then a fairer order such as AR is the next candidate. It would replace the rules of R3d, not extend them.
- Commands aren't trusted, or they often use up the memory. Then each one needs its own container or control group with its own limits. That needs rights that the service doesn't have today, on purpose.

**Limitations we accept**

- Starvation, as described above.
- **The margin in workload A is almost nothing:** 16.99 s against a limit of 17 s. That is a result under the tested conditions, no promise. **The limit is not always met.** An earlier version of this document said that it holds up to about 0.64 s for each restart. That was wrong, because the calculation left out one order: three crashes of the culprit, then the 10 s command, then the culprit again, and only then the 2 s command. It takes 16 s plus four restarts, so the limit can be missed from about 0.25 s for each restart on [C]. Milliseconds between the starts decide about the order. In simulations, about 7 to 11 % of the runs missed the limit with restarts up to 0.4 s, the worst with 17.9 s [C]. On the real service it was missed once in three runs, with 24.28 s, while other tests ran and restarts took up to 2.69 s [M]. No guarantee is affected: the run comes later, nothing is lost.
- **So the 17 s are a target, no guarantee.** The lead engineer kept them and decided that missing only them is a visible warning in CI. **Correctness is never a warning:** a lost, repeated or overlapping run, a wrong retry count, no recovery, protection that doesn't work, any other limit and missing evidence fail the build.
- **Two hard bounds protect against a real step backwards:** each result of the 2 s command within 25 s, and 5 to 10 crashes. 25 s are the longest wait that the rules allow for a short trouble, and were already required for the first results. By calculation, 25 s hold as long as each restart takes at most about 2 s [C]. **On a very slow machine the build can fail without a new fault.** The length of each restart is printed with every run. Without protection it was 61.9 s and 40 or 41 crashes, with it 5 or 6 crashes [M]. A deliberate defect without protection has to fail these bounds. [How the bounds were chosen](docs/evidence/q08-crash-loop/hard-bound/README.md).
- Measured were commands of 0.2 to 10 s on one Mac with Docker Desktop. For commands of hours there are only calculations.
- An outage can count as up to a second of trouble too much. If the database is slow, it can be more, because the sign of life comes late.
- If the clock of the machine is moved back, a wait can begin again, also after a resume. It still ends.
- **The measured version allowed up to 5 s too much** if one schedule caused the crashes and every active time limit was under 15 s: 30 s instead of 25 s. `architect-review` found it by calculation in the finished code [C]. All measured runs had a limit of 60 s, where the corrected formula gives the same figure, so their results stay valid. The correction is part of [T017](docs/tasks/T017-crash-loop.md).

Evidence: [comparison of the last three options](docs/evidence/q08-crash-loop/decision/README.md), [measured version and results](docs/evidence/q08-crash-loop/measured/README.md), [starvation](docs/evidence/q08-crash-loop/starvation/README.md), [everything else](docs/evidence/q08-crash-loop/README.md).

### How it was judged (Q08-1)

The limits were fixed before anything was measured: [criterion v7.1](docs/evidence/q08-crash-loop/criterion-v7.1.md). In short:

| Who | What must hold next to commands that crash the service again and again |
|---|---|
| Healthy schedules | A result is saved at most 15 s after the due time plus the running time (30 s with two crashing schedules). After the first 25 s, about 80 % of the due times are saved and never two in a row are missing |
| Long healthy commands | Every command that fits its own time limit completes at some point. **With the exception above** |
| The crashing schedule | It is never abandoned, and its wait is limited. Once the cause is gone, the same occurrence completes by itself |
| Everyone | Nobody is paused by the service, given up or failed because of a crash. The history says why something waits and does not claim to know the cause |

- **Six workloads:** one or two crashing schedules, few places, random kills, recurring crashes, and a pause or deletion during a crash loop.
- **Figures only.** The program that was meant to judge the runs [missed four realistic defects](docs/evidence/q08-crash-loop/checking/fallback-assessment.md). So its "passed" is ignored, and every "failed" was examined by hand. **Meeting all numbers doesn't show that the guarantees hold.** The real service has to show that.

### How it will be checked

On the real service, with the ledger of the commands as the independent evidence. The [list with its tests](docs/tasks/mandatory-checks.md#crash-loops) covers:

- Repeated crashes with growing waits, and recovery without help once they stop.
- Owed work is kept, nothing runs again after a saved success, no overlap, and no retry is used up.
- Healthy work finishes after the suspects are paused.
- A command that uses up the memory fails, and the service and its neighbour go on.

**On native Linux,** the first runs of CI show how it behaves. No limit is relaxed to make a test pass. If one is missed there, the lead engineer gets the figures.

## Cron, intervals and time zones (Q09)

### What was proposed

- **Library:** Croner (chosen), cron-parser, cron-schedule, or cron, which cannot search backwards.
- **Accepted expressions:** everything the library knows, or five numeric fields with a clear error for the rest (chosen).
- **When the clocks change:** follow the clock in every case, or run fixed times once a day (chosen).

### What we will do

**The library is Croner 11.2.1,** pinned to this exact version, with `mode: '5-part'` and `fixedTimeRule: 'no-wildcard'`. It reads the expressions and calculates the due times. We only refuse what we don't want to support.

**Accepted:** five fields with numbers, `*`, lists, ranges and steps. Sunday is 0 or 7. Refused when the schedule is created, with a message that says what is allowed:

- names such as `MON`, macros such as `@daily`, seconds, and `L`, `W`, `#`, `?`,
- restricting day of month **and** day of week, because cron implementations disagree on its meaning,
- an expression that never fires, such as 31 February.

**Time zone:** `UTC`, which is the default, or an IANA name of the form Area/Place that Node.js knows. `+02:00`, `EST` and `Etc/GMT+2` are refused, although Node.js accepts them. The name is stored as given.

**When the clocks change**

| Minute and hour contain | Example, Berlin | Spring, 02:00 to 03:00 is missing | Autumn, 02:00 to 03:00 comes twice |
|---|---|---|---|
| Only numbers, lists and ranges: **fixed times** | `30 2 * * *` | Runs at 03:00, the first moment after the gap | Runs once, the first time |
| | `0,30 2 * * *` | Both fall on 03:00, one run | Two runs, not four |
| `*` or a step: **follows the clock** | `*/30 2 * * *` | No run | Four runs |

- **The text decides,** so `0,30` and `*/30` behave differently. The expression is stored and evaluated exactly as given, never rewritten.
- **Known exception:** a fixed time moves only within its date. In Nuuk the gap ends at midnight, so a daily 23:15 job has no run on that one day. This due time never exists, so it isn't in the history either.

**Due times are moments in UTC.** The two 02:30 of an autumn night therefore have different keys.

**One calculation decides.** Next due time, latest due time and the count of a gap come from the same sequence of the library, also in a recovery. The latest one up to a moment is searched backwards from one millisecond after it. `match()` is never used: it says "no" to a run that was moved to 03:00.

**Counting never holds anything up.** Finding the latest due time takes about a millisecond, counting a year of a schedule that runs every minute about 15 seconds. So acceptance and start don't wait for the count. It runs afterwards in short pieces, and until then the history shows `dueTimes: null`, also across a restart.

**`dueTimes: null` means "not known", never zero and never "about".** Two cases look the same to a caller:
- **Not known yet:** the usual case. The number follows as soon as the gap is counted.
- **Never known:** the gap can't be counted any more, because new time zone data leaves no due time in it. The service tries such a gap once after each start and then leaves it alone, so it neither runs in circles nor holds up other gaps.

So a caller must not wait for the number. `scheduler_skipped_due_times_total` contains only gaps that were counted, so it can be lower than the real total.

**Intervals** are whole seconds, at least 1. The rhythm starts at the creation, and the first run comes one interval later. Pause, restart and clock changes don't move it, and a time zone has no effect.

**What is saved stays.** Accepted due times and gaps are never calculated again. New time zone data affects only what isn't decided yet. For that, the next due time is calculated again at every start. **One known limitation, accepted by the lead engineer:** if a long gap is still being counted when the service is ended, and it comes back with other time zone data, `dueTimes` of this gap is counted by the new data and can be wrong. **How far off is not bounded.** In the calculated examples it was 2,760 instead of 2,820, and in another one no due time was left at all, so the number stays unknown for good. First and last due time and the reason were saved before and stay right. The number is only shown, in the history and in the total of `/metrics`. No decision about a start, a retry or a recovery uses it.

### Why

The lead engineer approved the library, the syntax, the rules for clock changes and the anchored intervals, and asked to keep fixed times and steps apart, to decide with the calculation of the library instead of `match()`, and to keep long counts off the critical path.

The team's analysis:

| In 72 checks around clock changes | Croner | cron-parser | cron-schedule |
|---|---|---|---|
| Wrong or contradictory | **0** | 15 | 0 |
| Accepts `1foo` | No | – | Yes, as Monday |

- A fixed time is an appointment: a nightly report should come once. A step is a rhythm that should go on.
- Croner has no dependencies and its own types.

**Limitations we accept:** existing cron jobs with names have to be rewritten. Croner 11 is recent, so an update needs the tests below. `architect-audit` first preferred to accept more syntax.

Evidence: [comparison and edge cases](docs/evidence/q09-cron/README.md).

### How it will be checked

The expected times are written into the tests by hand, not calculated with Croner: spring gap, repeated hour, Lord Howe with its 30 minutes, the exact millisecond of a due time and the ones next to it, and an outage across a clock change, where forwards and backwards must agree. On the real service: what is refused, and that a long count delays no start.

## History and output (Q10)

### What was proposed

- **History:** keep everything (chosen), or a number of runs or days.
- **Output:** all of it, none, or the last part of the latest runs (chosen).
- **End of the output:** save at `exit`, wait for the end without a limit, or wait for a short time (chosen).

### What we will do

**Every occurrence, attempt and skipped range stays as long as the database exists,** also after the schedule is deleted.

**For each attempt,** each as a fact of its own: kind (first, retry, recovery), start, end, duration, exit code or signal, time limit and whether it was reached, outcome and reason. Unknown stays unknown: an interrupted attempt has no end.

**Output:** the last 8 KiB of stdout and of stderr, separately, as raw bytes. They are saved in the same transaction as the result. They are kept for the latest 100 [completed](GLOSSARY.md) attempts of a schedule, and the transaction that adds a new one clears everything beyond.

**What the API says about the output of an attempt**

| State | Meaning | For |
|---|---|---|
| Available, and possibly **empty** | Everything was read. Empty means that the command wrote nothing | Each stream |
| **Truncated** | There was more, and only the last 8 KiB are kept | Each stream |
| **Incomplete** | The end of the stream was not seen, or reading failed. Something at the end may be missing | Each stream, also together with truncated |
| **Expired** | No longer kept, because 100 newer attempts have completed | The attempt |
| **Unavailable** | The attempt still runs, was interrupted, or never started a command | The attempt, with the reason |

**Memory is bounded.** The service reads both streams all the time and keeps only the last 8 KiB of each, so a command that writes without end neither fills the memory nor hangs. A result that can't be saved yet holds at most 16 KiB. There is at most one per schedule.

#### The end of the output (Q07-R1)

A command can end before the service has read its last lines. After `exit` the service therefore waits for the end of both streams:

- **At most 100 ms for both together,** measured from `exit` with a clock that can't jump. If both have ended, it goes on immediately. There is no fixed delay.
- **The clean-up starts at `exit` and doesn't wait.** It also ends the processes that still hold a stream open.
- **No transaction and no lock is open** during the wait.
- **At the limit** the service closes its side of the streams and saves what it has, marked as incomplete.
- **What is saved is fixed at that moment,** also if saving has to be repeated.
- **Output decides nothing.** An error while reading never prevents the result from being saved and has no influence on success, failure or a retry.
- The duration ends at `exit`. The next attempt of this schedule can start only after the result is saved, so up to 100 ms later than before. Other schedules don't wait.

**What it costs: a longer moment in which a finished command is repeated.** Between the end of a command and the saved result, a crash has always meant that the attempt counts as interrupted and is repeated with the same key. That is at-least-once ([Q02](#execution-guarantee-q02)). This moment is now longer by the wait: usually a few milliseconds, at most 100. The history then shows an interrupted attempt without end or output, although the command had finished. Nothing else changes in the guarantee, the COMMIT in doubt, the clean-up or the protection from overlap.

#### How much space the history needs

| One schedule | Per year |
|---|---|
| Every hour, one retry and one recovery a day | 2.8 MiB |
| Every second, each run ends before the next | **9.3 GiB** |
| Every second, but each run takes 3 seconds | 4.7 GiB |

Output adds at most about 1.7 MiB for each schedule in total, measured with full streams that hardly compress.

These are **calculations** from one measurement: 100,000 occurrences in PostgreSQL 17, 118 bytes for an occurrence, 199 for an attempt and 158 for a gap, with their indexes. They don't contain the write-ahead log, backups, space of old row versions until PostgreSQL reuses it, longer error messages, or what Q08 may add. The measurement was not reproduced. Our final tables will differ a little.

**When the disk is full,** PostgreSQL refuses to save. Nothing new starts then, and a known result is saved once there is space again. Nothing deletes old history automatically, so whoever runs frequent schedules has to watch the disk.

### Why

The lead engineer approved the permanent history, the limits for the output and the wait, and set its rules.

The team's analysis:

- Whoever removes old runs can no longer explain a repeat or a gap. That would weaken promise 3 of Q02.
- The last line of an error message usually explains the failure. Without the wait it was missing in 0 to 83 % of the runs, depending on timing. With it, never, and the longest wait was 7.89 ms.
- 100 attempts cover 16 occurrences that used all 5 retries.
- `architect-review` recommended to save without waiting, before the newer measurements, which it hasn't seen.

**Limitations we accept:** nothing deletes old history. The output of an interrupted attempt is lost. The 100 ms are a judgment, and no experiment has reached them. Commands should not print secrets, because the output is readable through the API.

Evidence: [end of the output](docs/evidence/q10-output/README.md), [growth of the history](docs/evidence/review-archive/q10/growth/README.md).

### How it will be checked

On the real service, with commands whose last line is known:

| Scenario | Expected |
|---|---|
| Fails with a last line on stderr, many times | The line is always there |
| 64 MiB on both streams | The last 8 KiB, truncated. The memory of the service stays bounded |
| Leaves a process that holds the streams open | Result in time, the process is gone, the last line is there |
| Something outside the clean-up holds a stream open | Saved after about 100 ms, incomplete. Success and retry unchanged |
| The service is killed during the wait | Attempt interrupted, output unavailable, a new attempt with the same key |
| 101 completed attempts | The oldest is expired, all others and the whole history are there |

## HTTP contract, health and metrics (Q11)

### What was proposed

- **Repeating a creation after a lost answer:** only document the risk, let the client send a key of its own (chosen), or require one.
- **When two requests are the same:** the same meaning, or exactly the same bytes (chosen).

### What we will do

**`Idempotency-Key`** is an optional header for `POST /schedules` and `POST /import`. It protects the request. It has nothing to do with the [idempotency key](GLOSSARY.md) of an occurrence (Q02), which protects the effects of a command.

| Request with a key | Answer |
|---|---|
| New key | Creates, and saves the key, a fingerprint of the body and the answer in the same transaction |
| Same key, same bytes | **The original answer with the original IDs.** Nothing is created or changed, also after a restart, a pause or a deletion |
| Same key, other bytes | 409, nothing is created |
| Same key and bytes at the same moment | One creates, the other gets the same answer. If it had to wait too long, it gets 503 and can repeat |
| Refused, for example 400 | Nothing is saved, so the key is still free |
| Empty or malformed key | 400 |

- **The kinds of request are separate:** the same key for a creation and for an import are two keys.
- **Only the bytes of the body count.** JSON isn't compared by meaning. Other spaces, another order of the fields or another way to write a number make it a different request, so it gets 409.
- **The original answer describes the moment of the creation.** A schedule that has been paused or deleted since is shown as it is now by `GET`. A repeated answer carries the header `Idempotency-Replayed: true`.
- **The key is claimed before a user number is taken,** so a repeat uses none and works even when all are taken.
- Keys are kept as long as the database.
- **Without the header, every request creates.** After a lost answer the client can't know whether the schedule exists, and a repeat can create a second one that does all the work twice, with other keys for its runs.

**Pause, resume and delete need no key.** Repeating them changes nothing ([Q05](#pause-resume-and-delete-q05)).

**Errors** have one form: a fixed code, a sentence for people, and the field if there is one. The reason of a status has a fixed code too, for example `interrupted_cause_unknown`. **The sentence never claims more than the code.**

**Access:** the port is bound to `127.0.0.1`. There is no login. Whoever reaches the port can run commands in the container.

**`/healthz`** answers 200 if the service is ready and reached the database within a second, otherwise 503 with the reason. It doesn't look at schedules, so a failing command never makes the service unhealthy. Docker doesn't restart the service because of it.

**`/metrics`** in the Prometheus text format, without a label per schedule, so that the number of series doesn't grow with the schedules: attempts by outcome, skipped due times, recoveries, places in total and taken, waiting work and the age of the oldest, number of blocked schedules, database reachable. **Which schedule is blocked, why and since when** is in the list of schedules.

### Why

The lead engineer approved the optional key, the separate kinds of request and the comparison by bytes, and asked for one transaction, the original answer also after a restart, and a clear separation from the key of Q02.

The team's analysis:

- A second schedule by mistake repeats every effect with different keys, so nothing behind it can recognize the repeat. That undoes what Q02 promises.
- Comparing bytes needs no rule for when two JSON texts mean the same.
- **The reviewers disagreed.** `architect-review` wanted a required key, so that nobody forgets it. `architect-audit` wanted it optional, because a simple request should work.

**Limitation we accept:** a client that sends no key gets no protection and no warning.

Evidence: [analysis](docs/evidence/review-archive/q11/create/README.md), on paper. Nothing has been tested yet.

### How it will be checked

On the real service: equal requests at the same moment, an answer that is held back and then repeated, the same key with other content and with the same content in other bytes, the same key for a creation and an import, and a repeat after a restart, a pause and a deletion. For access: the port can't be reached under another address of the machine. For health: 503 while the database is away, 200 next to a failing command.

## Export and import (Q12)

### What was proposed

- **IDs:** keep the old ones, or create new ones (chosen).
- **State after the import:** as exported, active, or paused (chosen).
- **A file with a mistake:** import the rest, or nothing (chosen).

### What we will do

**`GET /export`** returns one JSON document with a format version and the definitions of all schedules that aren't deleted. It has no IDs, history, open work or user numbers.

**`POST /import`** takes this document and creates **new schedules with new random IDs, all paused.**

- **All or nothing.** One wrong entry rejects the document, and the error names the entry. An empty list is valid and creates nothing.
- **At most 1 MiB.** A larger body gets 413. Checking the largest possible import, about 17,000 cron schedules, holds up everything else in the service for about 2 s [M]. That is accepted, because an import is rare and deliberate.
- **The rhythm of an interval starts at the import,** like at any creation.
- **A repeat and a second import are different things.** With the same [`Idempotency-Key`](#http-contract-health-and-metrics-q11) and the same bytes, the original answer comes back and nothing is created. With a new key or none, the same document creates independent copies.
- **Each environment has its own identities.** The key of a run contains the ID of the schedule. With new IDs, a receiver never mistakes the work of one environment for the work of the other.

**Unfinished work stays where it is.** There is no automatic move and no handover between two running environments. The [README](README.md#export-and-import) describes how to move by hand.

### Why

The lead engineer approved new IDs, paused schedules, all or nothing, the limit of 1 MiB and leaving history and open work behind, and excluded any automatic migration.

The team's analysis:

- With the old ID, two environments would use the same key for the same due time. A receiver that recognizes repeats would then drop the work of one of them.
- Active schedules would run in both environments as soon as the import is done, before anyone has looked.

**Limitations we accept**
- Every imported schedule has to be resumed on its own.
- **If original and copy are both active, both run,** with different keys. No receiver can recognize this as a repeat.
- A definition says nothing about its surroundings: programs in the container, files in `/data`, working directories, the owner of files, time zone data, and the settings of the service. They have to be prepared at the destination.
- **The document contains environment variables in plain text,** possibly secrets.

Evidence: [analysis](docs/evidence/review-archive/q12/import/README.md), on paper. Nothing has been tested yet.

### How it will be checked

On the real service: one wrong entry among many leaves nothing behind. A lost answer to an import is repeated with the same key, and the same document is imported with another key. Imported schedules start nothing until they are resumed. Two separate environments import the same document, and the keys that their commands see never match.

## Failure checks (Q13)

### What was proposed

- **Chaos mode:** a switch inside the service, or a separate program that disturbs the real service from outside (chosen).
- **What proves the guarantees:** random runs, or fixed tests with random runs in addition (chosen).

### What we will do

**The fixed tests carry the guarantees.** They run on their own, without the chaos mode. `npm run test:all` runs everything that is required, including the kill test.

| Check | What it adds |
|---|---|
| **Kill test** (Q02) | The promise of the assignment, with evidence that the service can't influence |
| **Regression tests V1 to V4** | The four defects that the checking program of Q08 missed. [Which test finds which](docs/tasks/mandatory-checks.md#which-test-finds-which-defect) |
| **Three fixed failures** | A place becomes free after a pause or a deletion. A command ends by a signal and has to be retried. A start is saved, but the answer of the database never arrives |
| **Full Compose restart** | `down` and `up` of everything, with the volumes kept: schedules, history, owed work, planned retries and paused schedules are all still there and go on correctly |
| **Chaos mode** | Combinations that nobody thought of |

**Chaos mode** is a program of its own, `npm run chaos`. It starts the service with the Compose file of the product and disturbs it only through HTTP and Docker. The service contains nothing for it.

- It kills the service, makes commands fail, hang and leave processes behind, stops the database once, and creates, pauses, resumes and deletes schedules.
- Seed, settings and a timeline of all events are always kept. The seed repeats the choices, not the exact timing.
- At the end everything the API shows is compared with the database, by schedule, due time and attempt number, never by due time alone. **Agreement of the two proves nothing about the commands.** That comes from the file which only the commands write.

| Result | Meaning | CI |
|---|---|---|
| **PASS** | The required situations occurred, and all rules held | Green |
| **FAIL** | A rule was broken | Red |
| **INCONCLUSIVE** | A required random situation didn't occur or can't be judged, although everything worked | Green, with a visible warning, seed and reason |
| **ERROR** | The program, Docker or the evidence didn't work | Red |

A broken rule always wins over everything else, and an error over "inconclusive". Nothing is repeated until it passes.

**CI** runs on every push: installation from the lockfile, format, types, build, all tests above and 60 s of chaos, on native Linux. What a failure needs for its explanation is kept, without variables of schedules and without the output of commands.

### Why

The lead engineer approved the separate program and required the four results, the comparison by identity, and fixed tests that don't depend on chance.

The team's analysis:

- A switch in the service would put dangerous code into the product.
- 60 random seconds rarely hit a moment of a few milliseconds, so they can't prove a guarantee.
- **The first draft would have accused a correct service.** Recoveries add attempts beyond the number of retries, a pause can be saved although its answer was lost, and a command can write its first line just after a pause was confirmed.
- `architect-review` built a service that forgets the retry after a signal, and no test noticed it. **The product doesn't have this defect,** and now it has a test for it.

**Limitations we accept:** an attempt that was saved but never started looks the same from outside, whatever the reason. Chance finds rare moments only sometimes. **So far everything ran on Docker Desktop. Native Linux counts as tested once the first CI run has passed,** and that needs a push. It then covers process limits and user numbers, owners and rights of files, the clean-up of detached processes, and the kill test.

### How it will be checked

Each fixed test has to fail once with its defect built in. For the chaos mode, two defective services have to give FAIL, a missing evidence file ERROR, and a run without a required event INCONCLUSIVE.

## Finding due work (Q15)

### What was proposed

- **Ask every 200 ms,** and at once after a change made by the service itself (chosen).
- **Sleep until the next known moment,** 5 s at most, and wake up at every change.

### What we will do

One loop asks PostgreSQL which schedules are due and which occurrences may start. It asks again after 200 ms, or at once when something has changed that can allow a start: a due time was accepted, a result was saved, a place became free, or a schedule was resumed.

- **There is one loop, and it does one pass at a time.** Any number of wake-ups during a pass lead to one more pass. A change during a pass is never lost.
- **Work that is due but can't start causes no extra passes.** It waits for a change or for the next 200 ms.
- **Finished runs are not read.** Unfinished work has its own small index.
- While the database is away or ownership is uncertain, nothing is accepted or started. Once the service begins to stop, the loop ends (Q08-2).
- **200 ms is how often the service asks. It is no promise about when a command starts.**

Rules about accepting, order, skipping, retries, recovery and overlap stay as they are. The loop only decides when to look, and every decision is made again in the database.

### Why

The lead engineer approved the simple loop and required that wake-ups are neither lost nor turned into a busy loop.

The team's analysis:

| | Every 200 ms | Until the next known moment |
|---|---|---|
| CPU at rest, 1,000 schedules: PostgreSQL / service | 1.18 % / 1.35 % of a core | **0.29 % / 0.36 %** |
| CPU with 20 starts per second | **6.3 % / 12.1 %** | 8.1 % / 15.8 % |
| Start after the due time, median / longest | 116 / 226 ms | **9 / 21 ms** |
| If a wake-up is forgotten in the code | **Up to 200 ms late** | Up to 5 s late |

- The second option saves about 1 % of a core at rest, and costs about 75 more lines and a kind of mistake that is hard to notice.
- 200,000 finished runs raise the load of PostgreSQL from 1.14 to 1.31 %.
- The 47 % of the prototype in Q06 came from asking every 50 ms with a new connection each time.

Details: [evidence](docs/evidence/q15-finding-work/README.md).

**Limitations we accept:** a start is typically 0.1 s late. Measured with up to 1,000 schedules, on one machine with Docker Desktop.

### How it will be checked

| Check | Defect it must catch |
|---|---|
| All places are taken and more work is due. The number of transactions in PostgreSQL stays near that of an idle service | A loop that asks again at once as long as something is due |
| A place becomes free while others wait. The next command starts clearly before the next regular look, again and again | A forgotten wake-up |

## Project constraints

Set by the lead engineer, not by the brief: strict TypeScript, Node.js, Fastify, PostgreSQL and Docker Compose, as one local application instance. An existing engine may add its own services; their operating cost then counts in the comparison.

## Assumptions

Things the brief does not say, and how we read them.

| Assumption | Decision |
|---|---|
| The service supports both cron and interval schedules. Each schedule has exactly one of them. | Q01 |
| Persistent storage survives any crash we design for. | Q01 |
| Callers do not need to edit a schedule. | Q01 |
| A command, or whatever receives its effects, can recognize a repeat by its key or tolerate it. | Q02 |
| Commands do their work inside the service's container. | Q02 |
| One service container uses the database. A second one started by mistake is noticed, see Q08-2. | Q02 |
| Callers accept that only the latest missed due time runs, possibly late. | Q03 |
| A caller who asks for retries accepts that the schedule skips due times while it waits. | Q04 |
| Whoever pauses a schedule wants the time of the pause to be left out, and unfinished work to be kept. | Q05 |
| Callers are trusted. Commands are protected from each other's mistakes, not from attacks. | Q07 |
| One installation runs on a machine, and nobody else there uses the numbers 30000 to 59999. | Q07 |
| Callers can write cron expressions with numbers instead of names. | Q09 |
| Whoever operates the service watches the disk, because the history only grows. | Q10 |
| Whoever can reach the port may run commands. | Q11 |
| A client that may lose an answer sends an `Idempotency-Key` and repeats the same bytes. | Q11 |
| Whoever imports schedules prepares the surroundings and decides when each one starts. | Q12 |
