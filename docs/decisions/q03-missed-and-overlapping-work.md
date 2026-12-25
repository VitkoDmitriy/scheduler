# Missed and overlapping work (Q03)

The short form of this decision is [ADR 0002](../adr/0002-latest-due-time-only.md).

## What was proposed

Due times can pass while the service is down, or while an earlier occurrence of the same schedule is unfinished. Four rules:

| Rule | 5-minute check, 8 hours down | Short restart across a nightly due time | Command longer than its period |
|---|---|---|---|
| **Run the latest** (chosen) | 1 run | Runs late | Runs back to back, always the latest |
| Skip while busy | 1 run | Runs late | Waits for the next due time |
| Run all in order | 96 runs | Runs late | Falls further and further behind |
| Skip all missed | 0 runs | **Lost** | Waits for the next due time |

*Skip while busy* also drops work when nothing runs any more: a nightly run is interrupted, the service returns 30 hours later and recovers it, and the second night is skipped although the schedule is free.

We also considered two settings per schedule: a maximum lateness, and running every missed due time.

## What we will do

**A schedule runs one occurrence at a time. When it is free, it runs the latest due time that has passed. Older ones are skipped, visibly and with a reason.**

- The same rule covers downtime, a slow restart and a command that takes longer than its period.
- A schedule is free when none of its occurrences is unfinished: running, waiting for a place or to start, waiting for a [retry](q04-retries.md), or interrupted and still to be recovered.
- Due times keep their original rhythm. A late run does not move the next one.
- Schedules are independent: one that is not free does not hold up the others, except by the [place](q07-running-commands.md#places) it takes. Since Q08, schedules that keep being interrupted also wait for each other.
- There are no settings per schedule. A maximum lateness can be added later without changing the rule.

**Accepting a due time.** The service takes responsibility for a due time by accepting it. One database transaction saves the occurrence and the skipped due times before it. The first attempt is saved later, directly before its command is launched ([Q03-R2](#accepted-but-not-started-yet-q03-r2)). These are always two transactions, also if nothing stands in the way. (Corrected after a comparison with the code: this first said that both happen in one. The promise is the same, because an accepted due time is never lost.)

| | Before acceptance | After acceptance |
|---|---|---|
| What applies | This rule | The execution guarantee (Q02) |
| Can a newer due time take its place? | Yes. Then it is skipped | **No**, however late it is |
| If the service crashes | On return, the rule is applied again | Without an attempt, it goes on waiting for its first one. If the latest attempt has no saved result, the same occurrence is recovered with its original due time and key. If it has one, only a configured [retry](q04-retries.md) can run it again |
| How it ends | Accepted or skipped | Completed, or without a further attempt after a permanent launch failure |

Accepting is not optional. Whenever an active schedule is free and a due time has passed, the running service accepts the latest one. Otherwise a service that accepts nothing would keep every promise.

### Accepted, but not started yet (Q03-R2)

The first version saved the first attempt together with the acceptance. With a limit on [places](q07-running-commands.md#places) that is wrong: a kill then marks attempts as interrupted that never started. **Now the acceptance saves the occurrence, and an attempt is saved only when its command is about to be launched.** An accepted occurrence can therefore exist without any attempt. No promise gets weaker.

**A finished run counts, not its clean-up.** A schedule accepts its next due time as soon as the last occurrence has ended for good and that is saved, with no recovery and no retry left. This also holds while the clean-up of that run is [blocked](q07-running-commands.md). The command starts only after the clean-up is confirmed and when there is a place.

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

## Why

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
- A stuck occurrence stops its own schedule until its [time limit](q07-running-commands.md).
- The history does not list single skipped due times. Range and schedule identify them, as long as the cron library and its time zone data give the same answer later.

Evidence: [which due times run](../evidence/q03-missed-work/README.md), [recording skips](../evidence/q03-skip-records/README.md), [acceptance and attempts](../evidence/q07-places/README.md).

## How it will be checked

The observer is the one from Q02. It calculates the due times itself.

| Scenario | Expected | Defects it catches |
|---|---|---|
| Stop the service across three due times, start it before the fourth | One run, for the third. The fourth on time. Two skipped, explained | Nothing runs, all run, the oldest runs, the rhythm restarts, a skip without a record |
| A command runs past its next due time, then the service is killed across another | No second start before the kill. Then the interrupted occurrence with its original key, then the latest due time. The one between is skipped | Two at the same time, the accepted occurrence replaced, the newer one lost |
| A command longer than its period, next to a short one | It runs back to back with the latest due time. What waits and what blocks it is visible. The short schedule stays on time | Skipping while busy, one schedule blocking the others, waiting that nobody can see |

Circumstances and the blocking occurrence are compared exactly. In the Q02 kill test, the recovered command must end before the next due time. Otherwise starts cannot be assigned to due times, and the result is inconclusive.
