# Proposal Q07 v8

v8 is v7 with the findings of both reviewers, who approved it with changes. It replaces parts of [v6](../q07-boundaries/proposal-v6.md). Everything not named here stays as in v6. **[M]** = measured or observed, **[J]** = engineering judgment, **[U]** = not verified.

## Settled in principle by the lead engineer

One user number per schedule, restricted commands, clean-up independent of the database, 1 hour per attempt (1 s to 24 h), immediate kill, 8 places, fair order, Q06 stays.

## 1. Accept at once, create the attempt when there is a place

**Q03-R1 is withdrawn. The rule of Q03 stays:** whenever an active schedule is free and a due time has passed, the service accepts the latest one. *Free* means that the occurrence before has ended and that is saved. It does not mean cleaned up (v6 said otherwise).

What changes is a detail of how Q02 and Q03 describe the saving:

| | Approved text | New (Q03-R2) |
|---|---|---|
| Acceptance saves | The occurrence, its first attempt and the skipped due times | The occurrence and the skipped due times |
| The first attempt is saved | With the acceptance | When the schedule gets a place, directly before the launch |
| An unfinished occurrence without an attempt | Cannot exist | Is accepted and waits for a place |

**No promise gets weaker.** If a place is free and the last run is cleaned up, both happen in the same step, as today.

| 12 schedules, 2 places [M] | Q03 as written | Q03-R1 | **Q03-R2** |
|---|---|---|---|
| Longest wait of a new due time | 10.3 s | 10.5 s | 10.5 s |
| Longest age at the first start | 12.5 s | **3.0 s** | 13.1 s |
| Interrupted, but never started, after a kill | 10 | 0 | 0 |
| Successful results without and with a kill | 36, 34 to 36 | 36, 34 to 36 | 36, 34 |
| Waiting due time survives crash and pause | Yes | **No** | Yes |
| Circumstances of a skip after a restart | No | No | Yes |
| New saved state | – | None, but a memory of who waited | None |

**What it costs:** under overload, a command runs for a due time that is up to 13 s old here, while newer ones are skipped. With Q03-R1 the commands started after about the same waits, but with a newer due time and key. That is a real advantage if a report covers the period of its due time, or after a long pause. We do not think it is worth a weaker promise [J]. Both reviewers choose Q03-R2.

| Waiting for a place | |
|---|---|
| Crash | Nothing is recorded, because nothing was interrupted. It waits again [M] |
| Pause | Held. After the resume it runs with its old due time [M] |
| Deletion | "Not started, deleted". Needs no place [M] |
| Clean-up of the last run is blocked | The next due time is accepted and waits [M]. It starts only after the clean-up |

**Disagreement on this last line.** `architect-audit` would accept only after the clean-up. Otherwise, after a block of hours, a due time runs that is hours old. `architect-review` wants to accept, because Q03 does not mention the clean-up. We follow Q03 as approved: the other way is again a weaker promise, and a blocked clean-up is rare and visible.

*Still possible:* a kill in the milliseconds between saving an attempt and its launch. Then the history says "interrupted" for a command that never started. Q02 has accepted that.

## 2. Who gets the next place: longest waiting first

| Work | Waits since |
|---|---|
| Accepted, no attempt yet | Its due time, or the end of the last run |
| Retry | Its planned time |
| Interrupted | The start of the interrupted attempt |
| Held by a pause | As above, so it is usually first after the resume |

- **The slow recovery comes mainly from this order, not from the acceptance** [M]. A recovery waits 9.5 to 10.5 s with Q03-R2 and 8.4 to 8.8 s with Q03-R1. With started work first it is about 0.5 s with both.
- **We still advise against started work first.** Two commands that never finish because the service keeps dying took both places forever, and six healthy schedules got **0** results. With longest waiting first, each got 7 [M]. An exception for "only the first recovery of an occurrence" could avoid that, but is a further rule for a case that enough places avoid [J]. Both reviewers agree.
- **Consequence for approved texts:** "at once" in Q02, Q04 and Q05 becomes "as soon as it gets a place". With a free place nothing changes. If all places are taken for an hour, a recovery can wait an hour. This holds for every limit on places, whatever the acceptance rule.
- **Nobody waits forever** [J, supported by M]: the place in line is fixed while a schedule waits, and whoever had a turn goes behind it. Assumptions as in v6, among them that commands can be started. With a fixed order as a control, 8 of 12 never ran.

## 3. One command cannot stop the others from starting

**At most 512 processes and threads for each schedule, set by the shell that starts the command.** One setting for the operator. This replaces the prepared process of v6.

- With 7 of 8 places filled by such commands, a neighbour ran 519 times without a failure, and all were cleaned up in 0.1 s [M].
- **Why 512** [J]: 12 Node.js processes at once needed 85 [M]. Threads count too, so work with many hundreds of threads needs a higher value. Too low is dangerous: with 64 the same work did not fail, it **hung** [M]. Then the time limit ends it.
- *Simpler, and rejected:* one line in Compose. It also limits the clean-up, which was refused when another container used the same number [M].
- **Accepted limitation:** Linux counts a number over all containers of a machine. A second installation of the scheduler shares the limit. Clean-up works anyway [M].
- Memory, disk and CPU are not limited per command.
- **When has a command started?** When its shell runs, as Q05 says. That shell sets the limit and then becomes the command. The service tries this at the start. If it should fail later, the command does not run, and the attempt counts as failed with the exit code of the shell, so a configured retry follows.
- **The container needs room** for places × the limit, and 100 more. Our Compose file sets no limit. If the container has a lower one, the service refuses to start [M]. It cannot see limits further up on the machine.

## 4. Rights

| The service keeps | Why |
|---|---|
| `SETUID` | Start a command, and end its processes, as the user of the schedule |
| `SETGID` | Set the shared group and remove all others |
| root without any other right | A normal user with these two rights handed them on to every command [M] |

It does not need `KILL`, `CHOWN` or `DAC_OVERRIDE`. A command has none of these rights, cannot get any, and has only group 20000, also when the service has further groups [M]. The service checks its own trial command at the start [M].

**cgroups, more precisely.** Docker supports cgroup v2 since 20.10. Only the option that lets a container *create its own groups* without being privileged needs 28.0. That commands could kill each other was not caused by cgroups, but by the one common user in that test. With a number per schedule it would not happen, but then the number already does the cleaning, and the group adds nothing [J].

## 5. All places blocked

- **Visible from outside:** places in total and taken, and for each blocked schedule the reason and since when [M]. Q11 decides on the format and whether the health check reports it.
- **Meanwhile** due times are still accepted, results saved, requests answered. Nothing starts.
- **The operator** removes the cause and restarts the container. It ends all processes.

| After that [M] | |
|---|---|
| Saved results | Stay, nothing is repeated |
| Pending retries | Run with their saved time |
| Accepted, waiting | Run, without a false interruption |

No automatic restart: the cause is outside, and a restart ends healthy commands too.

## 6. Time limit

- **For each physical attempt.** An interrupted attempt does not use up a retry, and the recovery gets the full time. So a command can run longer in total than its limit.
- **Killing at once can leave half-done work:** a file half written, a mail sent but not noted, a lock left behind. A configured retry repeats what was already done. Commands need the key or must be repeatable, as Q02 already says.
- **"Time limit" is recorded only if** the limit was reached, the command was still alive then, the service's kill succeeded, and the command ended by SIGKILL. Otherwise the history shows only what is known: the signal or the exit code. Limit and duration are saved with it [M]. After a crash the duration is unknown.
- *Cannot be told apart:* someone else's SIGKILL between the look at the command and our own kill, normally milliseconds. So the history shows the facts one by one and claims no sole cause: limit reached, kill sent by the service, ended by SIGKILL.

## 7. Kill test

- **Evidence in a named volume** that takes over group and mode from the image. No folder of the host, no user of the host [M].
- Three commands with different users wrote to it. It survived a kill, `compose restart`, and `down` and `up` [M].
- **A missing, empty or unreadable file fails the test** [M]. Before the kill, the test must already have read a line of the command.
- The observer reads the volume from its own container, not through service or database.

## 8. Not verified

| | Goes to |
|---|---|
| Native Linux host: kill test, process limit, clean-up [U] | Q13, CI on Linux |
| Folders of the host on Linux, remapped users, SELinux [U] | Documentation. We do not need them for our own tests |
| Blocked places in health and metrics | Q11 |
| Service starts before the database (the prototype gave up) | Q08 |

## 9. Complexity and Q06

| Against v6 | |
|---|---|
| Gone | Prepared process, memory of who waited, a weaker promise |
| New | Process limit in the start command, room in the container checked at the start, four facts for "time limit" |
| Columns | User number and limit of a schedule, limit and duration of an attempt |

All of it is needed with any engine, except the order and the number of places, about 20 lines. **Q06 stands** [J].
