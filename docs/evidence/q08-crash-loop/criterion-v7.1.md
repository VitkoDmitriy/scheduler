# Q08, step 1: when is a protection against crash loops good enough? (criterion v7.1)

**Approved by the lead engineer** (`llm-log/architect.md`, entries 321, 366, 394, 443 and 460). Compared with v7, one limit has changed: the minimum for the short schedules in C. The rest is clarified, see [the changes from v7](#changes-from-v7). No guarantee and no mechanism is decided with this.

Fixed before any candidate runs. **These are limits for an experiment, not promises to users.** What the service promises stays as approved: accepted work is completed at least once (Q02), and whoever has waited longest is next (Q07). Nobody is promised 15 s.

[M] measured, [C] calculated, [J] judgment.

**How it is measured (decision of entry 488):** the [checking program](checking/README.md) failed its final evaluation. It only supplies figures, and its "passed" is ignored. So a candidate that meets every limit here has met the numbers. **That it keeps the guarantees is shown on the real service,** with the [mandatory checks](../../tasks/mandatory-checks.md). Where this document says that the program must judge correctly before a candidate is measured, that decision replaces it.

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
| **A. One culprit** | 8 | A schedule due every 3 s. The service is killed 1 s after each of its starts. **From second 60 on nobody kills any more:** the cause is gone, and its command ends normally after 2 s | 60 s, then [until everything owed is settled](#when-a-run-ends) |
| **B. Two culprits** | 8 | Two of them, killed after 1 s and after 1.5 s. From second 75 on nobody kills any more | 75 s, then as in A |
| **C. Few places** (Q07) | 2 | Two schedules of 9 s, six of 0.5 s, all due every 3 s. Kills at 5, 10, ... 35 s, whoever runs | 62 s |
| **D. Coincidence** | 8 | Only healthy schedules. Kills at 1, 5 and 9 s | 60 s |
| **F. Recurring crash** | 8 | A schedule due every 4 s. The service is killed 1 s after the **first** start of each of its due times. The recovery always succeeds after 1.5 s. From second 60 on nobody kills any more. Time limit of all commands: 20 s | 60 s, then as in A |
| **E. Pause and deletion** | 8 | As A. From second 5 on, or from an outage on, someone sends a pause (or a deletion) until it is confirmed | 40 s |

An outside observer kills exactly the service process in which the culprit has started. Nothing in the culprit helps the service to recognize it.

**Being interrupted does not prove that a schedule caused the crash.** The observer records for each kill which schedule triggered it and who was running. In B, both culprits start together. If they always recover at once, the first one triggers every crash, and the second never gets to its own [C: 37 to 0, [b-triggers.txt](b-triggers.txt)]. B stays as it is, because this is a real situation.

**Additional control for B, reported separately:** a service with a fixed timetable starts the two at different times. Both must bring the service down without the other one running, and their crashes must take turns: the first at about the seconds 1, 7, 23 and 48, the second at about 4.5, 20.5 and 45.5. This shows that there are two independent causes. **No candidate has to allow such crashes.** It is enough for B that each culprit was interrupted once, as before.

## When a run ends

A, B and F go on after the kills stop, until everything is settled that the culprits still owe at that moment. **Owed** is each accepted occurrence without a saved result, whether it waits, was interrupted, or is running. A due time that is still visibly waiting has to be accepted, or skipped with a reason.

For each owed occurrence, one of these ends the observation:

- **Completed:** started within its limit, ended, and its result saved at most 5 s after that start. One that was already running when the kills stopped has the same 5 s from its start. The result must still be there after the last restart.
- **Failed:** the limit for the start has passed without a start, or 5 s have passed after the start without a saved result. **A start alone is not enough.**

If a run ends earlier, it is inconclusive, never passed. The longer observation is only for this. The due times that count for all other limits stay the same.

## The limit for the culprit

> **After a crash, the next start of the schedule comes at the latest after 25 s, or after as long as its trouble has lasted, whichever is longer. But never later than k × (T + 15 s), or 25 s if that is longer.**

**T** is the longest time limit of the active schedules when the crash happens (Q07, 1 hour if nobody sets one). **k** is the number of culprits in the scenario. The observer knows it, and it does not shrink when the cause is repaired. With one culprit and the default limit, the longest wait is 1 hour and 15 s.

**The same limit holds for the first start of a later due time,** if a service holds that back during the trouble. It counts from the moment at which it could have started otherwise. That is not before the result of the run before it is saved (Q03-R2). Without this rule, a service could recover once and then hold back everything that follows.

**This is the longest wait allowed, not the wait that a service has to choose.** The mechanism is open.

- **The trouble belongs to the schedule, not to one occurrence.** It lasts from its first to its latest interruption. It ends after T + 15 s in which none of its attempts was interrupted and one of its due times succeeded at the first attempt. A recovery that succeeds does not end it.
- **Each interruption sets its own deadline.** A crash caused by someone else does not move it. Running a newer due time instead of the interrupted one does not meet it.
- **All time counts except the restart itself,** from a crash seen from outside until the service answers again. The same clock measures the trouble. A restart that takes longer than 15 s fails the run. In A, B and F, places are always free and nobody pauses, so a service has no other excuse. Outside the experiment, a pause and full places stop the clock too.
- **After the cause is gone,** the next attempt succeeds, or the one that is running. The result is saved 5 s after its start at the latest. It is the same occurrence, with the same due time, key and `SCHEDULER_DUE_TIME`, and nobody has to do anything.
- **It is checked after every interruption,** and a deadline after the window extends the run. Each culprit must have been interrupted at least once, in F at the first start of at least two due times.

**Why 25 s [J]:** the 15 s from above, plus the 10 s of the longest healthy command. A shorter limit could force the next crash into its run.

## Healthy work completes at some point

A short wait keeps the limit above, and long commands may still never complete. **So there is a second requirement, shown by calculation. Every healthy command that ends within its own time limit, with time left to save, completes at some point, next to:**

1. one, two or three culprits that never recover,
2. one, two or three culprits that crash the service again and again **across their due times**, while each recovery succeeds. Example: every 3 minutes, next to a healthy command of 10 minutes.

A maximum wait alone does not achieve this. Each candidate shows the time without a crash that is really usable, **including healthy schedules that it holds back by mistake.** Whoever falls short of that does not pass, unless the lead engineer approves the exception. **Approved for R3d** (entry 741): the requirement holds only once the crashes stop or the crashing schedules are paused.

**Assumptions:** the causes are independent and their starts may fall at any moment, restarts are quick, places are free, and nobody resumes the same schedule again and again (as in Q07).

### Why the upper limit fits [C]

T + 15 s for each schedule is enough for one culprit. **With two, it is not:** their crashes take turns, and a command of almost T never completed in 297 of 300 calculated patterns. With three or more it never completed. All three agents found this independently.

**k × (T + 15 s) is enough.** Take any crash and the time k × (T + 15 s) after it. If each schedule waits that long after its own crash, the same one does not crash again in this time, and each of the others at most once. So at most k − 1 crashes divide the time into at most k parts, and one part is at least T + 15 s long. It begins with a crash, so an interrupted command starts again there and gets through. The 15 s have to be enough for restart, launch, saving, and any delay by mistake.

Used up completely, with T = 1 hour, over a week. "Highest" is the highest value among 200 random starts, not a proven maximum:

| Rule | Culprits | Crashes on day 1 / day 7 | Healthy command of 10 min, highest | Of almost 1 h, highest | Longest wait after a week of trouble |
|---|---|---|---|---|---|
| v6, recurring crash | 1 | **480 / 480** | **Never** | **Never** | 25 s |
| **v7, recurring crash** | 1 | 29 / 24 | 22 min | 2.6 h | 1 h |
| | 2 | 37 / 23 | 59 min | 5.2 h | 2 h |
| | 3 | 46 / 24 | 76 min | 6.1 h | 3 h |
| v6, never recovers | 1 | 13 / 0 | 25 min | 2.9 h | **As long as the trouble: a week** |
| **v7, never recovers** | 1 | 31 / 24 | 25 min | 2.9 h | 1 h |
| | 2 | 42 / 24 | 49 min | 5.8 h | 2 h |
| | 3 | 51 / 24 | 86 min | 6.0 h | 3 h |

**These numbers show what the limit allows. They are no promise,** because a service may try again earlier. Each candidate brings its own.

**The price:** about 24 crashes a day for as long as the cause exists, instead of fewer and fewer. And one active schedule with a time limit of 24 hours raises the longest wait to k × (24 hours + 15 s).

## Who caused the crash?

A service cannot know this for sure. A crash interrupts everyone who is running, and the culprit may look healthier than its victim: it completes each time, while a long command collects interruptions and never completes. The two can even have the same history.

- **Nobody has to name the right culprit.** What counts is that healthy schedules get their results.
- **F catches the wrong suspect:** a service that holds back whoever has the most interruptions holds back *long*.
- The status says "interrupted by a crash" and why a schedule waits. It does not claim that this schedule was the cause.

## Limits for healthy schedules

| | A | B | C | D | F |
|---|---|---|---|---|---|
| **Q02-R1, all eight limits** | In the first 40 s | – | – | – | – |
| **Saved at the latest** after the due time | 15 s + D: 15.2, 17 and 25 s | 30 s + D | The two long ones: by second 59, 15 s + D after the last kill | 15 s + D, counted from the last kill if that is later | *Long*: 25 s + D for its first run and 15 s + D for its second, so by second 35 and 55. The others 15 s + D |
| **Saved results** | Due from second 25 on: fast 14 of 17, medium 4 of 5 | Due from second 40 on: fast 14 of 17, medium 5 of 6 | The six short ones, in the first 40 s: each at least 6, **and** at least four of them at least 7. [Why](c-limit/README.md) | Due from second 25 on: all | As in A |
| **Missing in a row** in that time | At most 1 | At most 1 | – | 0 | At most 1 |

- **Counting and deadlines are two separate checks.** A due time counts for the number of saved results if its command can end one second before the window closes, also if its deadline is later. A deadline that falls into the window has to be met, also if the service never accepts anything.
- **Why 25 s for the first run of *long* in F [J]:** the culprit succeeds every time, so each crash says less than in A. They come every 4 s, and 25 s are six of them. Its second run starts when the pattern is known.
- **C:** one schedule with more results does not make up for another one. Every count below 7 is explained. A correct service without protection that gets 5 or fewer is investigated. If a candidate fails only because fewer than four schedules reach 7, while all have at least 6, it stays a failure, and the timing goes to the lead engineer before the candidate is rejected or the rule changed.
- **Everywhere:** no healthy schedule is paused by the service, given up or failed. No unexplained due time, wrong key, overlap, or repeat after a saved result. This holds for the culprit too: its later due times are not dropped silently.
- **The culprit:** its attempts are shown as interrupted, and it is visible that it is held back, why, and until when if a time is fixed.
- **E:** confirmed within 15 s, see below. After that no launch until the resume, or never again. A command that was launched before writes its line a moment later (Q05). So a late line is compared with the launch in the history, and an unclear order is reported as unclear.
- **Reported without a limit,** as approved: additional attempts, delays, skipped due times. Fewer additional attempts decide between otherwise equal candidates.

**A consequence to know about:** a service that pauses a schedule for good after some crashes fails A, C, D and F. That follows from the approved promise 1.

## What this means for Q02

**The criterion cannot be met without a change of Q02.** Promise 1 says that a new attempt is allowed immediately after a restart. With eight places, the culprit then starts again with everyone else and kills them all 1 s later, for ever [M: 42 kills in 60 s, *medium* 0 of 5, *long* never saved].

| | Today | What a protection needs |
|---|---|---|
| Recovery after an interruption (Q02) | At once | May wait for a limited time |
| First start of the next due time (Q03-R2) | At once | Only if a mechanism wants it. For the calculation above, it is enough that the recovery waits. Then it needs the same approval |
| Accepting due times, one attempt only with a place, keys, clean-up, longest waiting first (Q03-R2, Q07) | – | No change |
| **At least once** | Interrupted work gets new attempts without a limit | **No change** |

A protective wait is not the wait for a place. It has its own reason in the status, takes no place, and the schedule joins the others by the rules of Q07 when it is over.

**v7 does not decide this change.** It comes with the chosen mechanism, for explicit approval.

## Pause and resume during a protective wait

Q05 stays as it is. It says that interrupted work is eligible at once after a resume. So whoever has repaired a command can pause and resume it, and it runs without the rest of the wait. **The trouble is not forgotten:** if that attempt crashes the service again, the next wait is as long as it would have been. A resume costs at most one crash.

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
- **Three independent sources:** the record of the database shows what was committed and when, the ledgers of the commands show real starts, ends and overlaps, and HTTP answers show what a client can see. Each is used only for what it can prove ([method](checking/method.md#4-who-proves-what)).
- **A result was saved** not before its recorded commit time, and at the latest when it was proven on disk ([method](checking/method.md#1-what-saved-means)). The commit time does not show that the service received the confirmation. A deadline is met only if the whole interval lies before it.
- **There is no general tolerance.** Rounding may cost 2 ms at most. If missing evidence or an interval decides the verdict, the run is inconclusive, never passed, and is reported and repeated. A clear failure stays a failure.
- What a client experiences is measured from outside: the restart, and the confirmation of a pause or deletion.
- Five fresh runs for each workload and candidate, **all must pass.** The chosen one gets five more, run by a reviewer. All runs are reported.
- *Controls:* without protection, A and F must fail. **A service that postpones the culprit for an hour, and one that replaces its occurrence by a newer one, must fail as well.** Both passed v3 [M]. **In F, a service must fail that counts the trouble for each occurrence, one that holds back the schedule with the most interruptions, and one that recovers once and then holds back every later due time.** **A service that follows a fixed timetable must pass A, and another one F,** which shows that both can be met. They know the culprit in advance, so they are no candidates. Without disturbance, A, B and D must meet all limits for healthy schedules. C without kills only has to show progress for everyone: its two long commands may then hold both places, so seven results are not possible.
- **The [checking program](checking/README.md) comes first, for all of A to F.** No candidate is measured before it judges correctly: all bad and good histories so far, the services that are bad on purpose, one good service for each workload, and the tests with a lost answer. An unclear history is neither passed nor failed. Someone who did not build the check verifies that, also with histories written without knowing the program. After that, criteria, workloads, windows and counting are frozen.
- *For information only:* the chosen candidate runs A with Docker's own restart policy, whose delay grows.

## What a test cannot show

A nightly suite of 3 hours needs 3 hours without a crash. If a culprit comes back every 15 minutes, a longer command may never finish, and all tests above still pass.

**So each candidate comes with a table for 24 hours,** for one, two and three culprits of both kinds, with free places and quick restarts. Each number is marked as measured, calculated or estimated:

- the first recovery, how the waits grow, and the longest wait,
- crashes in 24 hours, and additional attempts of healthy work,
- the longest time without a crash, and up to which length healthy commands get through. A command may run for up to 24 hours, if its time limit is set that high (Q07). Every length must get through, see above.

## What the limits mean for real schedules

| | In the experiment | For real schedules |
|---|---|---|
| Period | 2 to 30 s | Minutes to a day. 15 s matter less, the longer the period is |
| Duration | 0.2 to 10 s | Up to hours. **The limits do not carry over,** the table for 24 hours answers this |
| Places | 8, on average less than one is busy | If the schedules need more than there are, they skip or wait even without a crash |
| Crashes | Every 1 to 25 s | Rarer. A command gets through if it has enough time without a crash from its start to the saved result |
| Window | 60 to 75 s | At least two periods. For hourly schedules several hours |

## What changed on the way

v1 claimed to be nowhere looser than Q02-R1. That was wrong: for the fast job it allowed three missing results instead of one. v2 took all eight approved limits over. v3 corrects limits that a faultless service could not have met. It still let a service pass that never runs the culprit again. **v4** adds the limit for the culprit, the end of the cause in A and B, the rules for E, real causes of crashes, and the table for 24 hours. No limit for healthy schedules has changed since v3. **v5** lets restarts, pauses and full places stop the clock, corrects the price of the limit (24 hours, not 15), and requires that long commands get through. **v6** closes a loophole of v5: a service that stays "starting" could stop the clock for ever. The changes of **v7** are listed below.

## Changes from v7

| Change | Why |
|---|---|
| A, B and F end when everything owed is settled, with a saved result | v7 let F end with a start. A start does not show that the work completes |
| Work that is running when the kills stop is included | It was only mentioned in one sentence |
| The wait for a later due time counts from the saved result before it | This follows from Q03-R2. The checking program had counted from the end of the command |
| B: who triggered each crash, and an additional control with crashes that take turns | In B, the second culprit may never cause a crash itself |
| The checking program has to be ready for A to F, not only A, E and F | Condition of the lead engineer |

| C: each short schedule at least 6, and four of six at least 7, instead of 7 each | The only changed limit. A correct service without protection got 7, 7, 7, 7, 6, 6. **Proposed after the first measurements were known,** then checked with fresh runs ([evidence](c-limit/README.md)). The threshold of 0.5 % for rejecting a correct run is an engineering judgment of the lead engineer. The rates 0.03 %, 0.42 % and 1.29 % are calculated estimates, not measured |
| "Saved" is read from the record of the database, not from HTTP answers | The earlier way derived the order of events from answers 110 ms apart and failed independent verification repeatedly |

All other limits, counts and assumptions are those of v7.

## Accepted by the lead engineer

- About 24 crashes a day while a cause exists. This is a calculated example with the default time limit, not a measured value and no promise.
- The longest wait of k × (T + 15 s), and so k × (24 hours + 15 s) if one active schedule has a limit of 24 hours. Never less than 25 s is allowed.
- Not decided with this: a mechanism, or any change of Q02, Q03-R2, Q05 or Q07.

**What the proof shows, and what it does not:** a long enough time without a crash *can* exist under the [assumptions](#healthy-work-completes-at-some-point). Whether a service really provides it depends on its own waits. **The service knows neither k nor the culprits.** Each candidate has to show its own usable time, with one, two and three culprits of both kinds, and for commands close to the longest limit. No test of a few minutes can show that.

## Changes from v6

| Change | Why |
|---|---|
| The trouble belongs to the schedule and survives a successful recovery | 480 crashes a day passed v6 |
| Healthy work must also complete next to recurring crashes, with up to three culprits | The same |
| Upper limit for the wait: k × (T + 15 s) | A repaired schedule could have waited for a week |
| Workload F with three bad services and one good one | Recurring crashes and the wrong suspect |
| Nobody has to name the culprit, and the status does not claim it | It cannot be known |
| What has to change in Q02, and what does not | Asked for explicitly |
| Resume ends the wait, the trouble is not forgotten | Q05 already says the first part |
| The checking program is verified before the first candidate | 12 of 13 bad histories had passed |

Everything else is as in v6.

## Not covered

A general comparison of every API answer with the database (Q13), crashes at random moments (chaos mode, Q13), a service that dies before it can do anything, and more than three culprits in the calculation. **The longest wait assumes that a service holds back only schedules that really cause crashes.** Whether a service can do that well enough is open. If a good candidate cannot, that comes back to the lead engineer.
