# Q08, which protection? The three alternatives compared

**Decided on 2026-12-25: C,** with all exceptions listed here (`llm-log/architect.md`, entry 741). The text below is the comparison as it was before the decision.

Set by the lead engineer (`llm-log/architect.md`, entry 668): only existing proposals, one hour at most, no new design, prototype or measurement. **[M]** measured, **[C]** calculated, **[P]** proven on paper under the stated assumptions, **[E]** estimated, **[?]** unknown.

In all three, commands get a score that makes Linux choose them before the service when memory runs out (T025). **That makes one kind of crash rarer. It guarantees and isolates nothing:** a command can lower its own score, and a healthy command or even the service can still be hit.

## The alternatives

- **A. AR.** After repeated interruptions, the marked schedules wait together after a restart. After 50 s of trouble, every second protected restart lets one schedule in turn go on at once. [Proposal](../starvation/ar/candidate.md).
- **B. "Cap solo at two".** **This is not a protection of its own.** The remark of `architect-review` was about R3e, the version we dropped: its counter "crashed while it was the only suspect" can stop at two, which saves state and changes no decision. R3d has no such counter. So B means R3e with a smaller counter.
- **C. R3d,** with the limitation documented, shown in the status, and a procedure for the operator.

## The comparison

| | A. AR | B. R3e, counter capped | C. R3d |
|---|---|---|---|
| **Case 1** (600 s and 5 s, command 3,300 s) | Cycle broken: result after 4.1 h [C] | Cycle broken: result after 3.5 h [C] | **Never** [P] |
| **Case 4** (one culprit, long neighbours) | Cycle broken: 7.1 h [C] | **Never** [P] | **Never** [P] |
| Any healthy command finishes at some point | Yes [P], but only under assumptions: starts take at most 3 s, no crash before all waiting starts are done, places are free, the schedules stay the same, at most three culprits. 0 of 51 patterns starved [C] | **No** | **No** |
| Longest wait of a culprit | Kept [C] | **Broken:** for example 24 days too long at a limit of 24 h [C] | Kept [C], [M] in all short workloads |
| Workload C (2 places) | **Fails in 4 of 8 orders,** 12 of 20 with slow restarts: at least one short schedule gets only 4 or 5 results instead of 6 [C]. The unprotected service fails the same orders by calculation, but passed all 5 measured runs. So whether AR would fail when measured is open [?] | Passes [C] | Passes 5 of 5 [M] |
| Workload A | Passes [C]. **With a culprit that runs less often than its neighbours, the medium and the long command got nothing in 60 s** (not part of the criterion) [C] | Like C [C] | Passes 5 of 5 [M] |
| Repeated starts of healthy work | 2 to 4 times those of R3c, a close relative of R3d [C] | Not compared | Not compared with AR directly |
| Crashes in 30 days, case 1 | 1,400 [C] | 741 [C] | 1,448 [C] |
| Measured on a service | **Never** | Trial runs only | 45 valid runs, numbers only [M], and 45 more by `architect-review`, all within the limits [M] |
| State | One transaction over all interrupted schedules and a shared position in the rotation. **Reopens Q06** | Two more columns per schedule | Columns of the schedule, and the times of the last restarts |
| Approved rules that change | Q02, Q03-R2, Q07 | Q02, Q03-R2, Q07 | Q02, Q03-R2, Q07 |

## Cost and deadline [E]

Basis: R3d took about 30 minutes to build for the test service, its series 2.5 hours, the repetition about 2 hours, each next to other work.

| | A | B | C |
|---|---|---|---|
| Implementation with tests | 2 to 3 h | 2 h | 1.5 to 2.5 h, already planned (T017) |
| Review and corrections | 1 to 2 h | 1 h | 0.5 to 1 h |
| Measurements and independent repetition | 3 to 4.5 h | 3 to 4.5 h | Done, except for the end of the repetition |
| Status and procedure | 0.5 h | 0.5 h | 0.5 h |
| **Together** | **6.5 to 10 h** | **6.5 to 8 h** | **2.5 to 4 h** |
| Effect | Done between about 02:30 and 06:00 UTC at best. If it fails workload C when measured, it needs an exception too, or a new design. **It takes the machine and the reviewers away from the rest for hours** | Same time, for a version that still starves | None on the forecast |

## If C is chosen

### Exceptions it needs

1. **"Healthy work completes at some point"** ([criterion v7.1](../criterion-v7.1.md#healthy-work-completes-at-some-point), and "protecting healthy schedules from starvation is a requirement" in DESIGN.md). It would hold only once nobody keeps crashing the service, or the culprits are paused.

And the changes that every alternative needs:

2. **Q02, promise 1:** after a restart, a new attempt may wait instead of being allowed at once. At most 25 s, or as long as its trouble has lasted if that is longer, and never more than the longest time limit of an active schedule plus 15 s, for each culprit.
3. **Q03 and Q03-R2:** schedules are no longer independent of each other. The first start of a later due time may wait too, while the trouble lasts, and the longest time limit of any active schedule counts for all waits.
4. **Q07:** among suspects, the one with the shortest last run is next, and only one of them runs at a time, except at its deadline, after a resume and for a planned retry. Everyone else keeps "longest waiting first".

**Unchanged:** new attempts without a limit until one is completed, no overlap, same key and due time, nobody is given up, paused or failed by the service, pause and deletion at any time.

### How an operator recognizes it

The signs are visible without knowing the cause:

- An occurrence of a healthy schedule collects interrupted attempts, and its due time gets older and older.
- The status says "waits after interruptions, cause unknown", with the number of interruptions and the end of the wait.
- `/metrics`: recoveries and interrupted attempts keep growing, and the age of the oldest unfinished interrupted occurrence exceeds twice the longest time limit. **This one value is new,** the rest is planned.

### How to restore progress

1. **Compare the attempts that were interrupted at the same moments.** The history shows who was running each time the service ended. A schedule that is there almost every time *may* be the cause. **It can just as well be a victim:** in case 1, the healthy command is there every second time.
2. **Look for evidence outside:** the log of the service, memory and `oom` events of the container, other reasons to restart it.
3. **Pause all likely ones,** wait for each confirmation, and leave the healthy command active. **Pausing only some of them may not be enough,** case 4 needs just one. A pause doesn't end a running command, keeps the owed run, and works during a crash loop too (confirmed within 0.8 s in all measured runs [M], as long as the service is up long enough to save it).
4. **Wait for the result.** In the calculated cases it came at most 2.0 h after the pause, with a time limit of 1 h [C]. That is a sample, no promise. **With a limit of 24 h, it can take up to two days.** If crashes go on, pause the next one. A victim that is paused by mistake keeps its owed run and skips the due times of the pause.
5. **Repair, check that a repeat is harmless, then resume one at a time, when no long healthy command is running.** A resumed run starts at once, and if it isn't repaired, it takes every running command down with it. If the service ends again each time only this one runs, that is a strong sign, but no proof.

Every run that is owed keeps its key and due time. Due times during a pause are skipped, as always (Q05).

## The 17.7 s next to the limit of 17.0 s

> **Corrected on 2026-12-25, after the decision.** The bound of 0.64 s below is wrong. `developer` found an order that the calculation had left out, and `architect-review` confirmed it with a calculation of its own (`llm-log/architect.md`, entries 811 and 818): crash, crash, crash, `long`, crash, `medium`. It takes 16 s plus four restarts, so the limit can be missed from about 0.25 s for each restart on. This is about 7 to 11 % of the simulated runs [C]. The text below stays as the lead engineer read it.

If a restart takes 0.5 to 1.2 s, one of the healthy schedules in A gets its first result after up to 17.7 s, in 5 of 20 calculated orders. The limit holds as long as each restart takes at most about 0.64 s [C]. In the measured runs of R3d the longest restart in A took 0.36 s, and the latest result of this schedule came after 16.85 s, in the repetition after 16.99 s [M]. **So the margin is small.** 17.7 s is the highest of those samples, with 1.2 s each it can be 18.7 s [C]. **In practice** one result of a 2-second command comes one or two seconds later, and nothing is lost. On a slower machine this limit would be missed. It is a limit for the experiment, not a promise of the service, but C accepts this too. R3e has the same problem, AR doesn't [C].

## Did the change of the queue affect the measurements?

No, only when a group of runs started. Every group kept running alone (`turn.py alone`), before and after the change, and the three candidates of a group always ran side by side. `architect-review` checked the group that ran while a test of `developer` may have used up the ports around 18:35 UTC. All 80 polls before the first kill were answered within 8 ms.

## Recommendation of `architect`

**C.** It is the only one with complete measurements, it kept every numerical limit in them, and it costs the delivery nothing.

- AR is the only one that solves the problem on paper. But it has never been built, may fail a workload that has to pass, treats healthy schedules much worse if the culprit runs less often than they do, and would be the first thing in the service that has to coordinate all schedules.
- B still starves healthy work next to a single culprit, and breaks a second limit.

**Both reviewers would choose C as well,** `architect-review` only with the exceptions stated openly. Checked by [`architect-audit`](architect-audit.md) and [`architect-review`](architect-review/README.md), with corrections that are included here.

**Main weakness of C:** if nobody looks, a healthy command can wait for ever, even next to a single crashing schedule. The service shows it but doesn't solve it. In the random patterns it hit commands that need at least half of their time limit, but in case 4 even one of 5 minutes.

**Can AR be added later?** [?] It would replace R3d's rules rather than build on them, because both decide who waits after a restart. What stays usable: the module boundary, the status, the pause, the tests.

**What would change this recommendation:** a limit of R3d that the repetition misses, or an installation where nobody can react within hours.
