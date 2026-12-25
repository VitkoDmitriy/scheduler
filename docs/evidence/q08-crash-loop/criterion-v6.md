# Q08, step 1: when is a protection against crash loops good enough? (criterion v6)

Fixed before any candidate runs. **These are limits for an experiment, not promises to users.** What the service promises stays as approved: accepted work is completed at least once (Q02), and whoever has waited longest is next (Q07). Nobody is promised 15 s.

[M] measured, [C] calculated, [J] judgment.

## The eight limits of Q02-R1

**Proposed as final, with unchanged numbers.** They were made for one crashing schedule, and they apply where this is the case: in the first 40 s of A. For *long* only its run due at 0 counts, as approved.

They do not apply elsewhere, because the situation is a different one:
- **B** has twice the disturbance, so its deadline is twice as long.
- **C** has two places for eight schedules. Even without a crash, not every due time can run.
- **D** has no culprit. Three kills hit healthy work, and nothing can be held back. The time counts from the last kill, so *medium* may take until second 26 and *long* until second 34, instead of 25. **This is looser.** The last run of *long* can only begin at about second 10, so 25 s would leave about 5 s for the disturbance instead of 15.

## What a healthy schedule can expect

1. **It gets through.** A crash loop delays it by a limited time. Up to which length of command this holds has to be shown.
2. **After that it hardly notices.** It loses single due times, never two in a row.
3. **It is never punished** for a crash that it did not cause: not paused, not given up, not marked as failed.
4. **Nothing is hidden.** Every due time is accepted, skipped with a reason, or visibly waiting.

And the problematic schedule: **5. It is not abandoned.** It gets further attempts, and once its cause is gone, it completes by itself.

## The limit for healthy schedules

**The result of a healthy occurrence is saved at most B + D after its due time.** D is how long its command runs. B is the disturbance we allow, including launch and saving.

**B = 15 s [J].** The brief names checks "every few minutes" as the most frequent work. For a check every 3 minutes, 15 s is less than a tenth of the period, so its result still clearly belongs to its due time. *Cross-check:* it leaves room for four to five crash cycles of 3 to 3.5 s. One crash proves nothing, and two can be a coincidence.

## Workloads

Healthy: 0.2 s every 2 s (*fast*), 2 s every 6 s (*medium*), 10 s every 30 s (*long*). All are due at 0. The service is restarted at once. Candidates run with the settings meant for the product.

| | Places | Disturbance | Window |
|---|---|---|---|
| **A. One culprit** | 8 | A schedule due every 3 s. The service is killed 1 s after each of its starts. **From second 60 on nobody kills any more:** the cause is gone, and its command ends normally after 2 s | 60 s, then until the culprit has completed or its deadline has passed |
| **B. Two culprits** | 8 | Two of them, killed after 1 s and after 1.5 s. From second 75 on nobody kills any more | 75 s, then as in A |
| **C. Few places** (Q07) | 2 | Two schedules of 9 s, six of 0.5 s, all due every 3 s. Kills at 5, 10, ... 35 s, whoever runs | 62 s |
| **D. Coincidence** | 8 | Only healthy schedules. Kills at 1, 5 and 9 s | 60 s |
| **E. Pause and deletion** | 8 | As A. From second 5 on, or from an outage on, someone sends a pause (or a deletion) until it is confirmed | 40 s |

An outside observer kills exactly the service process in which the culprit has started. Nothing in the culprit helps the service to recognize it.

## The limit for the culprit

> **The next attempt starts at the latest 25 s after a crash, or as long after it as the trouble has lasted so far, whichever is longer.**

"The trouble" is the time from the first to the last interruption of this occurrence. It counts from the crash seen from outside.

- **Each interruption sets its own deadline for this occurrence.** A crash caused by someone else does not move it, and running a newer due time instead does not meet it.
- **All time counts except the restart itself,** from a crash seen from outside until the service answers again. The same clock measures the trouble. A restart that takes longer than 15 s fails the run. In A and B, places are always free and nobody pauses, so a service has no other excuse. Outside the experiment, a pause and full places stop the clock too.
- **After the cause is gone,** the next attempt succeeds, or the one that is running. The result is saved 5 s after its start at the latest. It is the same occurrence, with the same due time, key and `SCHEDULER_DUE_TIME`, and nobody has to do anything.
- **It is checked after every interruption,** and a deadline after the window extends the run. So a service cannot hide a long wait behind the end of the test. Each culprit must have been interrupted at least once. Otherwise the run fails, because the first start was held back as well.

This is the longest wait allowed, so it does not make a service wait long enough. A retry every 25 s for ever keeps the limit, and long commands never complete. **So there is a second requirement, shown by calculation: with one or two culprits that never recover, every healthy command that ends within its own time limit, with time left to save, completes at some point. The longest limit is 24 hours (Q07).** Whoever falls short of that does not pass, unless the lead engineer approves the exception.

**Why 25 s [J]:** the 15 s from above, plus the 10 s of the longest healthy command. A shorter limit could force the next crash into its run.

**Why in proportion [C]:** each fixed limit breaks something. Used up completely, with one culprit that never recovers:

| Next attempt after a crash | Crashes in 24 h | Healthy command of 10 min | of 3 h | Repaired after 1 min: next attempt after at most |
|---|---|---|---|---|
| 25 s | 3,200 | Never completes | Never | 25 s |
| 15 min | 96 | At the first recovery | Never | **15 min** |
| 1 h | 24 | At the first recovery | Never | **1 h** |
| **25 s or as long as the trouble** | **13** | After 25 min | After 6.8 h | 1 min |

The price: a repaired schedule waits at most as long again as it was broken, or 25 s after a short problem. After a whole day of trouble, that can be another day. The status shows it.

`architect-review` calculated this independently and corrected two mistakes: the waiting time after a repair, and the second of the restart.

## Limits for healthy schedules

| | A | B | C | D |
|---|---|---|---|---|
| **Q02-R1, all eight limits** | In the first 40 s | – | – | – |
| **Saved at the latest** after the due time | 15 s + D: 15.2, 17 and 25 s | 30 s + D | The two long ones: by second 59, 15 s + D after the last kill | 15 s + D, counted from the last kill if that is later |
| **Saved results** | Due from second 25 on: fast 14 of 17, medium 4 of 5 | Due from second 40 on: fast 14 of 17, medium 5 of 6 | The six short ones: at least 7 each in the first 40 s | Due from second 25 on: all |
| **Missing in a row** in that time | At most 1 | At most 1 | – | 0 |

- **Counting and deadlines are two separate checks.** A due time counts for the number of saved results if its command can end one second before the window closes, also if its deadline is later. A deadline that falls into the window has to be met, also if the service never accepts anything.
- **Everywhere:** no healthy schedule is paused by the service, given up or failed. No unexplained due time, wrong key, overlap, or repeat after a saved result. This holds for the culprit too: its later due times are not dropped silently.
- **The culprit:** its attempts are shown as interrupted, and it is visible that it is held back, why, and until when if a time is fixed.
- **E:** confirmed within 15 s, see below. After that no launch until the resume, or never again. A command that was launched before writes its line a moment later (Q05). So a late line is compared with the launch in the history, and an unclear order is reported as unclear.
- **Reported without a limit,** as approved: additional attempts, delays, skipped due times. Fewer additional attempts decide between otherwise equal candidates.

**A consequence to know about:** a service that pauses a schedule for good after some crashes fails A, C and D. That follows from the approved promise 1.

**A second one:** Q02 allows a recovery "at once". With eight places, the culprit then starts again with everyone else and kills them all 1 s later, for ever [M: 42 kills in 60 s, *medium* 0 of 5, *long* never saved]. **So whatever passes A has to hold the culprit back, and that needs a change of Q02.** This criterion does not decide that change. It comes with the protection itself, for explicit approval.

## Pause and deletion in E

- **The clock starts** when the client sends its first request, whether or not anyone answers. Restarts are included.
- **The client** sends the same request again 0.1 s after an error, or if there is no answer for 2 s.
- **Confirmed** means that a success answer has arrived. A missing answer means nothing: the change may be saved or not (Q04). Repeating settles it, and a change that is already saved is not made twice (Q05).
- Tested for pause and for deletion, each once with a first request during an outage that the client has seen, and once with the first success answer lost on purpose. The outage may come before second 5.

## Commands that take the service down

Kills from outside stay in all workloads, also if prevention works: a crash can have other causes.

**A real cause remains after Q07 [M]:** a report with 24 parallel workers and ordinary rights used up the memory of the container. The service died three times in a row, without any kill from outside. A healthy neighbour of 2 s was interrupted three times. All five runs showed the same: one by `architect-review`, who built it, three by `architect-audit`, one by `architect`. How often this happens in practice is unknown.

So the next step compares **prevention next to recovery:** the OOM score of commands, memory limits, and other simple controls that fit the approved rights. For each it says whether it only makes a crash less likely or reliably isolates, what it does to legitimate work, and what it costs. Where prevention removes a cause, recovery may become simpler.

The final candidate also runs this report, with these checks: which process was hit, healthy schedules go on, and the history is correct.

**"Out of memory" is recorded only with evidence [M]:** from outside a dated `oom` event of Docker together with the end of the container, from inside the counter `oom_kill` in `memory.events`. Not evidence: SIGKILL, exit code 137, or Docker's `OOMKilled`, which stays true once any child has died that way. Neither says which process was hit. If a command and the service end at the same time, or two commands do, the history says "ended while the container was out of memory", not more.

## Measuring

- Only results count that are readable over HTTP, match the ledger of the command, and are still there after a restart.
- The observer asks every 0.1 s. A result was saved between the moment the last successful request without it was *sent* and the moment the first answer with it *arrived*. The same uncertainty applies to counts and gaps. Only if it could change the verdict, the run is inconclusive, and is reported and repeated. A clear failure stays a failure.
- Five fresh runs for each workload and candidate, **all must pass.** The chosen one gets five more, run by a reviewer. All runs are reported.
- *Controls:* without protection, A must fail. **A service that postpones the culprit for an hour, and one that replaces its occurrence by a newer one, must fail as well.** Both passed v3 [M]. **A service that follows a fixed timetable made for A must pass,** which shows that A can be met. It knows the culprit in advance, so it is no candidate. Without disturbance, A, B and D must meet all limits for healthy schedules. C without kills only has to show progress for everyone: its two long commands may then hold both places, so seven results are not possible.
- *For information only:* the chosen candidate runs A with Docker's own restart policy, whose delay grows.

## What a test cannot show

A nightly suite of 3 hours needs 3 hours without a crash. If a culprit comes back every 15 minutes, a longer command may never finish, and all tests above still pass.

**So each candidate comes with a table for 24 hours,** for one culprit and for both patterns of two, with free places and quick restarts. Each number is marked as measured, calculated or estimated:

- the first recovery, how the waits grow, and the longest wait,
- crashes in 24 hours, and additional attempts of healthy work,
- the longest time without a crash, and up to which length healthy commands get through. A command may run for up to 24 hours, if its time limit is set that high (Q07). Every length must get through, see above,
- a culprit that crashes the service only at the first attempt of each due time. Its trouble is always short, so its waits never grow.

## What the limits mean for real schedules

| | In the experiment | For real schedules |
|---|---|---|
| Period | 2 to 30 s | Minutes to a day. 15 s matter less, the longer the period is |
| Duration | 0.2 to 10 s | Up to hours. **The limits do not carry over,** the table for 24 hours answers this |
| Places | 8, on average less than one is busy | If the schedules need more than there are, they skip or wait even without a crash |
| Crashes | Every 1 to 25 s | Rarer. A command gets through if it has enough time without a crash from its start to the saved result |
| Window | 60 to 75 s | At least two periods. For hourly schedules several hours |

## What changed on the way

v1 claimed to be nowhere looser than Q02-R1. That was wrong: for the fast job it allowed three missing results instead of one. v2 took all eight approved limits over. v3 corrects limits that a faultless service could not have met. It still let a service pass that never runs the culprit again. **v4** adds the limit for the culprit, the end of the cause in A and B, the rules for E, real causes of crashes, and the table for 24 hours. No limit for healthy schedules has changed since v3. **v5** lets restarts, pauses and full places stop the clock, corrects the price of the limit (24 hours, not 15), and requires that long commands get through. **v6** closes a loophole of v5: a service that stays "starting" could stop the clock for ever.

## Not covered

Crashes at random moments (chaos mode, Q13), a service that dies before it can do anything, crashes only once an hour, and more than two culprits.
