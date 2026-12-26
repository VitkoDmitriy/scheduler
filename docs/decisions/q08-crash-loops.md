# Crash loops (Q08)

A command can bring the whole service down, for example by using up the memory. Q02 repeats interrupted work without a limit, so the same command can do that again and again, and every crash interrupts everyone else.

## What was proposed

First, when a protection is good enough (Q08-1, [below](#how-it-was-judged-q08-1)). Then the protection itself:

| | Idea | Result |
|---|---|---|
| None | Q02 and Q07 as they were | Healthy schedules miss the limits in workloads A, B and F [M] |
| `sp` | Waits that grow after each crash, nothing else | Simplest. Failed 5 of its 45 runs [M] |
| **R3d** | Growing waits, and only one suspect at a time | **Chosen** |
| R3e | R3d, and a schedule that crashed the service alone is told apart | Rejected |
| AR | After repeated crashes, all interrupted schedules wait together and take turns | Rejected |

**How to read the figures here:** **[M]** measured, on a test service with short commands. **[C]** calculated with simulated time. **[P]** proven on paper, under the stated assumptions. **[A]** assumed, not verified.

## What we will do

**1. Commands run out of memory before the service does.** Each command raises its own `oom_score_adj` to 1000, so Linux prefers it when memory runs out. **This is best effort. It isolates nothing and guarantees nothing.** A command can lower the value again, a healthy command can be hit instead of the hungry one, and it doesn't help if the service itself uses up the memory. All three were seen [M]. Such a command has failed by a signal, like any other, and that uses up a retry.

**2. Whoever keeps being interrupted waits longer and longer (R3d).** At the start, the service judges all schedules together that had an open attempt when it died. That doesn't prove that their commands had been launched. A planned stop that could still be recorded isn't counted.

- **Each interruption is a strike.** If suspects were running, only they get one. If several were, the one that started first gets none, as long as no other started at the same moment.
- **From two strikes on, a schedule is a suspect.** It waits before its next attempt: 0, 0, 5, 10, 20 s and so on. The wait is at most 25 s, or as long as its trouble has lasted if that is longer. The approved upper limit is k × (T + 15 s), or 25 s if that is longer. k is the number of schedules that keep crashing the service, T the longest time limit of an active schedule. **The service doesn't know k. So it counts with k = 1,** and from its restart, without the time in which it was down.
- **One suspect runs at a time,** the one with the shortest last run first. It doesn't wait for another suspect at its deadline, after a resume or for a planned retry. So two can still run together.
- **Everyone else** keeps the order "longest waiting first" ([Q07](q07-running-commands.md#places)).
- **It ends** with a success at the first attempt. After a recovery that succeeded, the next due time can still wait, because the same command may crash the service again.

**A suspect is not the culprit.** It was running when the service died, more than once. A healthy schedule can be a suspect too. The service never says who caused a crash, and never pauses, gives up or fails a schedule because of one.

**3. What stays exactly as it was.** Accepted work is never dropped. Attempts never overlap. A crash uses up no retry. Nothing runs again after its success is saved, and a saved failure is followed only by its planned retries. Same key, same due time, complete history. Pause and deletion work during every wait. **Once the crashes stop and the database is there, everything that is owed runs by itself, without an operator.**

**4. The status says why something waits:** a fixed code, the number of interruptions, and the end of the wait if it is known. `/metrics` has the number of schedules that wait for this reason and the age of the oldest unfinished interrupted occurrence. What to do then is in the [Operations](../operations.md#when-the-service-keeps-crashing).

### What this changes in earlier decisions

| | Before | Now |
|---|---|---|
| [Q02](q02-execution-guarantee.md), promise 1 | After a restart, a new attempt is allowed at once | A suspect may have to wait, within the limit above |
| [Q03](q03-missed-and-overlapping-work.md) | Schedules are independent, except for places. Accepted work may start at once | The first start of a suspect's later due time may wait too, and suspects wait for each other |
| [Q07](q07-running-commands.md#places) | Longest waiting first, for everyone | Among suspects, the shortest last run is first, one at a time |

### The exception: a healthy command can starve

**While the crashes go on and nobody steps in, a healthy command can be interrupted forever.** Q08-1 required that every healthy command completes at some point. The lead engineer approved an exception: it applies only under a continuing crash loop. [All cases and how they were found](../evidence/q08-crash-loop/starvation/README.md).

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

## Why

The lead engineer chose R3d because of the measured results, the complexity, the remaining risks and the time left.

The team's analysis:

- **It met every numerical limit** in 90 valid runs, 45 of them by `architect-review` [M]. In workload A, the service crashed 5 or 6 times instead of 40 or 41, and the latest result of the 2 s command came after 16.99 s instead of 61.9 s.
- **All its state belongs to one schedule,** apart from the times of the last restarts. So the engine of [Q06](q06-engine.md) stays as it is.
- **The memory score removes the most realistic cause we found.** A report with 24 workers ended the service three times in every run without it, and never with it, in five runs each by both reviewers [M].

**Why not AR.** It is the only one that breaks all known cycles, on paper [C]. But it was never built, and by calculation it misses a limit in workload C in 4 of 8 orders. The unprotected service misses it in the same orders by calculation and passed when measured, so what AR would really do is unknown. It needs one decision over all interrupted schedules at once, so Q06 would have to be opened again. 6.5 to 10 hours of work were estimated, most of the reserve.

**Why not R3e.** It breaks the cycles with two or three culprits [C], but a single one still starves healthy work [P]. And it holds culprits back longer than allowed, in one example by 24 days with a time limit of 24 hours [C]. An idea to limit one of its counters to two would only have made its state smaller.

**When a stronger mechanism would be justified:**

- Nobody can react within hours, or the oldest interrupted work often gets old in practice. Then a fairer order such as AR is the next candidate. It would replace the rules of R3d, not extend them.
- Commands aren't trusted, or they often use up the memory. Then each one needs its own container or control group with its own limits. That needs rights that the service doesn't have today, on purpose.

**Limitations we accept**

- Starvation, as described above.
- **The margin in workload A is almost nothing:** 16.99 s against a limit of 17 s. That is a result under the tested conditions, no promise. **The limit is not always met.** An earlier version of this document said that it holds up to about 0.64 s for each restart. That was wrong, because the calculation left out one order: three crashes of the culprit, then the 10 s command, then the culprit again, and only then the 2 s command. It takes 16 s plus four restarts, so the limit can be missed from about 0.25 s for each restart on [C]. Milliseconds between the starts decide about the order. In simulations, about 7 to 11 % of the runs missed the limit with restarts up to 0.4 s, the worst with 17.9 s [C]. On the real service it was missed once in three runs, with 24.28 s, while other tests ran and restarts took up to 2.69 s [M]. That was the end of the command, and its result was saved a little later. On a quiet machine, the unlucky order also came up once, with 18.01 s and restarts of 0.41 to 0.52 s [M] ([run 7](../evidence/q08-crash-loop/integrated/README.md)). No guarantee is affected: the run comes later, nothing is lost.
- **So the 17 s are a target, no guarantee.** The lead engineer kept them and decided that missing only them is a visible warning in CI. **Correctness is never a warning:** a lost, repeated or overlapping run, a wrong retry count, no recovery, protection that doesn't work, any other limit and missing evidence fail the build.
- **Two hard bounds protect against a real step backwards:** each result of the 2 s command within 25 s, and 5 to 10 crashes. 25 s are the longest wait that the rules allow for a short trouble, and were already required for the first results. By calculation, 25 s hold as long as each restart takes at most about 2 s [C]. **On a very slow machine the build can fail without a new fault.** The length of each restart is printed with every run. Without protection it was 61.9 s and 40 or 41 crashes, with it 5 or 6 crashes [M]. A deliberate defect without protection has to fail these bounds. [How the bounds were chosen](../evidence/q08-crash-loop/hard-bound/README.md).
- Measured were commands of 0.2 to 10 s on one Mac with Docker Desktop. For commands of hours there are only calculations.
- An outage can count as up to a second of trouble too much. If the database is slow, it can be more, because the sign of life comes late.
- If the clock of the machine is moved back, a wait can begin again, also after a resume. It still ends.
- **The measured version allowed up to 5 s too much** if one schedule caused the crashes and every active time limit was under 15 s: 30 s instead of 25 to 29 s. `architect-review` found it by calculation in the finished code [C]. The measured runs had a limit of 3,600 s, and 20 s in workload F. From 15 s on, the corrected formula gives the same figure, so their results stay valid. The correction is part of [T017](../tasks/T017-crash-loop.md).

Evidence: [comparison of the last three options](../evidence/q08-crash-loop/decision/README.md), [measured version and results](../evidence/q08-crash-loop/measured/README.md), [starvation](../evidence/q08-crash-loop/starvation/README.md), [everything else](../evidence/q08-crash-loop/README.md).

## How it was judged (Q08-1)

The limits were fixed before the candidates were measured. One limit of workload C was lowered after the first runs without protection, because a correct service had missed it: [criterion v7.1](../evidence/q08-crash-loop/criterion-v7.1.md). In short:

| Who | What must hold next to commands that crash the service again and again |
|---|---|
| Healthy schedules | A result is saved at most 15 s after the due time plus the running time (30 s with two crashing schedules). After the first 25 s (40 s with two crashing schedules), about 80 % of the due times are saved and never two in a row are missing |
| Long healthy commands | Every command that fits its own time limit completes at some point. **With the exception above** |
| The crashing schedule | It is never abandoned, and its wait is limited. Once the cause is gone, the same occurrence completes by itself |
| Everyone | Nobody is paused by the service, given up or failed because of a crash. The history says why something waits and does not claim to know the cause |

- **Six workloads:** one or two crashing schedules, few places, three kills at fixed moments among healthy schedules only, recurring crashes, and a pause or deletion during a crash loop.
- **Figures only.** The program that was meant to judge the runs [missed four realistic defects](../evidence/q08-crash-loop/checking/fallback-assessment.md). So its "passed" is ignored, and every "failed" was examined by hand. **Meeting all numbers doesn't show that the guarantees hold.** The real service has to show that.

## How it will be checked

On the real service, with the ledger of the commands as the independent evidence. The [list with its tests](../tasks/mandatory-checks.md#crash-loops) covers:

- Repeated crashes with growing waits, and recovery without help once they stop.
- Owed work is kept, nothing runs again after a saved success, no overlap, and no retry is used up.
- Healthy work finishes after the suspects are paused.
- A command that uses up the memory fails, and the service and its neighbour go on.

**On native Linux,** the first runs of CI show how it behaves. No limit is relaxed to make a test pass. If one is missed there, the lead engineer gets the figures.
