# Proposal Q07 v6

v6 is v5 with the findings of `architect-review` and `architect-audit`. Both approved v5 with changes. **Parts marked [new] were built after that review. Nobody but `architect` has checked them.**

Evidence: [`q07-commands`](../q07-commands/README.md) (first part) and [`q07-boundaries`](README.md) (second part). **[M]** = measured or observed, **[J]** = engineering judgment.

**Correction to v4.** v4 said that "a place first" starts work earlier. That is wrong. It only chooses a newer due time. The wait is the same [M].

## 1. Identity: one number per schedule

- A number, not an account: 10000 to 59999, from a database sequence, saved with the schedule, never used again. Thousands of schedules cost one integer each. When the numbers are used up, creating a schedule is refused.
- **Deletion:** the number stays with the history. **New container:** numbers come from the database, so files on volumes still fit. **Import:** always a new number, so private files of the old schedule stay closed. **Database reset or an older backup restored, data volume kept:** numbers are used again, and old files get a new owner. Then the data volume has to be reset too.
- **Process numbers** can be reused by Linux. That cannot hit a wrong process here, because we end everything of a user, not single process numbers.

| Alternative | Why not |
|---|---|
| **Pool of numbers** | No saved state, but a job loses access to its own files when it gets another number: private files, `chmod`, git [M]. It depends on what else runs |
| **cgroup for each run, one user** | Cleans up as well, no saved state, files are simpler [M]. Needs Docker Engine 28, and a command can kill commands of others [M] |
| Process limit for each user, in addition | One command could not stop others from starting [M]. Linux counts it over all containers of the machine, so healthy commands failed [M] |
| Process group, marker, native helper | Miss processes, or need the own user as well [M] |

*The cgroup is the closest alternative.* We prefer the number because `docker compose up` then works with older engines and because one careless `pkill` cannot hit other schedules [J].

## 2. Rights and boundary

- The service starts as root with only `SETUID` and `SETGID`, `no-new-privileges`, Docker's init. In the tested setup as a normal user, it handed these rights on to every command [M].
- A command has its own user, one shared group, no rights, a minimal environment, and cannot read the password of the service [M].
- **Trust boundary:** callers are trusted colleagues. We protect against mistakes: leftovers, a `pkill`, a full process table, a leaked variable. Not against hostile code: network, memory, disk and shared files are open.
- **Check at the start (Q02), extended:** the service is process 1 or directly under Docker's init, and nothing else runs. New: a trial command must really have its own user and no rights. Otherwise the service refuses to run [M]. The kill of the service process was repeated in this deployment, in both positions, with hidden helpers: no overlap [M].
- **Folders on Linux** must belong to group 20000 and be writable for it, or be writable for everyone. A file that already exists needs the same. Docker Desktop does not enforce this [M]. A real Linux host is not tested.

## 3. From the end of a command to the next start

1. `exit` of the command, not `close`: a helper can hold the output open forever [M].
2. Two things start at once and do not wait for each other: saving the result, and cleaning up (kill as this user, then an empty list).
   **[new]** The process that kills is prepared *before* the command starts. Otherwise a command that fills the process table could never be ended, not even at its limit [M]. Until the limit, no other command can start in that case [M].
3. The **place** is free when the command has ended and nothing is left.
4. The **schedule** is free when, in addition, the result is saved.

| Problem | What happens |
|---|---|
| Database gone | Clean-up goes on. The result is saved when it is back, and the command is not repeated [M] |
| Crash after saving, before the clean-up | The container ends, so nothing is left. The result stands. Only a configured retry follows [M] |
| Command can never be launched, and that cannot be saved | The place is free at once, only the saving goes on [M] **[new]** |
| Clean-up not confirmed | Shown as blocked, with the reason. **It keeps its place,** also if the schedule is paused or deleted (changed from v4: simpler, and the limit stays true). Others use the remaining places. **If all places are blocked, nothing runs any more** until the operator restarts the container. The service shows this. It continues by itself, otherwise after a restart. The state is only in memory, because a restart ends it |

## 4. Time limit

- **Per attempt, from the launch.** A retry or a recovery gets the full time again. The time is not saved.
- **At the limit: SIGKILL at once.** Failure with the reason "time limit" next to the real signal, and a configured retry follows. If the command ended with exit 0 just before, that success counts. A crash of the service is an interruption instead, and never uses up a retry.
- **Default 1 hour, 1 second to 24 hours, set per schedule** [J]. No setting for the whole service.

| | 30 min | **1 h** | 6 h |
|---|---|---|---|
| Hanging 5-minute check, skipped due times | 5 | 11 | 71 |
| Hanging, 5 retries: schedule busy for | 3 h 5 min 10 s | 6 h 5 min 10 s | 36 h 5 min 10 s |
| The same: place used for | 3 h | 6 h | 36 h |
| Hourly report that hangs, skipped due times | 0 | 0 | 5 |
| Nightly suite of 3 h without its own limit | Ended, visible after the first night | The same | Works |

*Why 1 hour:* the brief names checks, hourly reports and nightly suites. Two of the three fit, and the third has to say so. A limit that is too short fails visibly the first time. One that is too long holds a place silently. GitLab uses 1 hour, GitHub Actions 6, Cloud Run jobs 10 minutes, so there is no common value. *Why at most 24 hours:* a daily job that runs longer meets itself.

*Request before the kill:* it lets a command tidy up [M]. It costs a second number, waiting for all processes instead of the command, and an exit code 0 that can mean "done" or "given up" [M]. Commands must survive a sudden end anyway. We leave it out [J].

## 5. Places

- **8, one setting for the operator** [J]. Jobs that mostly wait finish twice as fast as with 4. Jobs that compute gain nothing on 4 CPUs, and each takes twice as long [M]. Eight Node.js jobs that use 100 MB each need about 0.9 GB [M].
- **The reviewers disagree.** `architect-review` prefers 4: no gain for computing jobs on 4 CPUs, half the memory. `architect-audit` prefers 8: twice as fast for jobs that wait. Our reason for 8: hanging and blocked commands use up places, and 8 leaves more for the others.
- **Order: whoever could have started earliest goes first.** One rule for due times, retries and recoveries, calculated from saved data (v4 had two rules and a memory). A schedule that just ran goes to the back. An interrupted run counts from its start, so in a crash loop the others still get their turn. Held work that is resumed counts from its old time and goes first.
- A waiting retry takes no place [M]. An unsaved result takes no place.
- **If hanging commands hold all places,** nothing else starts until the first limit. Then the others are first.

## 6. Q03-R1

New wording: "When an active schedule is free, a due time has passed **and it is its turn for a place**, the service accepts the latest one. A schedule is free only when nothing of its last run is left."

| 12 schedules, 2 places [M] | Q03 today | Q03-R1 |
|---|---|---|
| Wait for a launch, longest | 10.2 s | 10.3 s |
| Delay after the accepted due time, longest | 12.5 s | 2.9 s |
| Saved results | 38 | 38 |
| Never started, but recorded as interrupted after a kill | 10 | 0 |
| Wait for a recovery after the kill, longest | 2.2 to 4.4 s | **8.4 s** |

- **What gets weaker:**
  1. Today the promise of Q02 begins as soon as a free schedule is due. With Q03-R1 it begins when it gets a place. Until then a due time can be skipped, also by a crash or a pause. Today it would be held.
  2. Recoveries and retries wait their turn too. With enough places they start at once, as before.
- **What stays:** every accepted due time is completed at least once. Every skipped one is visible.
- **Reason of a skipped due time:** the rule, plus "no place was free" if this service saw it. That matched the places really in use [M]. After a restart the service no longer knows it and records only the rule [M].
- **Nobody waits forever.** The place in line is fixed while a schedule waits, and everyone who had a turn goes behind it. So each other schedule goes first at most once [J], and with a fixed order instead, 8 of 12 never ran [M]. *Assumptions:* a fixed set of schedules, nobody resumes held work again and again, service and database run, commands can be started, places can be cleaned up.
- **No guaranteed time.** v5 gave a formula as a bound. `architect-review` showed that it is wrong if starting or saving is slow. As an estimate it fits: 12 s expected, 10.3 s measured.
- **Pause:** waiting due times are skipped because of the pause. Accepted work is held. **Resume:** held work goes on, skipped due times are not caught up. **Deletion:** ends waiting and held work and needs no place. A running command finishes.

*Why not keep Q03 and save the first attempt later?* That also avoids the wrong interruptions. It needs a new state "accepted without an attempt", and still runs outdated due times. The advantage would be an earlier promise.

## 7. Q06 again

| Stays with us in any case | An engine could take over |
|---|---|
| User numbers, rights, check at the start, clean-up, blocked state, meaning of "time limit" | Number of places, waiting line, timer for the limit |

The right column is one counter, one sort and one timer, about 20 of the 220 lines of the prototype. Saving, recovery, polling and the coordination with the database are the costs that Q06 already counted. The left column would grow a little with an engine, because its worker has to run in the same container and its own time limit has to be matched with our clean-up. **The reasons for our own scheduler still hold [J], and both reviewers agree.** None of this needs a new table: one column for the number and one for the limit.

## 8. Compared with v4

Simpler: one order instead of two, a place is held until it is clean, fewer rights. More: the trial command at the start and the prepared process. Default 1 hour instead of 6.

**Planned checks, from outside**

| Check | Defects it catches |
|---|---|
| Kill test: the service process is killed, with a hidden helper that holds a lock and keeps the output open | Overlap after a recovery, a deployment that does not end the old command |
| Retry check: the same helper before a retry | Clean-up by process group, waiting for `close` |
| A command that hangs, one retry | No limit, a wrong one, no retry |
| More schedules than places, with a kill: progress of every schedule, reasons, attempts against starts | Starvation, too many at once, false interruptions |
| Signals forbidden from outside, then allowed | An unconfirmed clean-up that is ignored or hidden |
| A command that keeps the process table full | A clean-up that cannot start |
| Start under a shell loop | Refusal is missing |
