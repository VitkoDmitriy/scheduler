# Running commands (Q07)

The short form of this decision is [ADR 0007](../adr/0007-one-user-number-per-schedule.md).

## What was proposed

- **Finding everything a command leaves behind:** by process group, by a marker, with a native helper, with a cgroup for each run, or by the user it runs as (chosen).
- **At the time limit:** ask the command to stop and kill it later, or kill it at once (chosen).
- **Who runs next:** work that had already started, or whoever has waited longest (chosen).
- **A process limit:** none, one for the whole container, or one for each command (chosen).

## What we will do

**Every schedule has its own user number.** Its commands run as this operating system user, without any special rights. One call ends every process of that user and no other, also hidden ones.

**What a command is told,** as environment variables:

| Variable | Example | |
|---|---|---|
| `SCHEDULER_IDEMPOTENCY_KEY` | `<schedule id>/2026-12-24T11:00:00.000Z` | [Q02](q02-execution-guarantee.md) |
| `SCHEDULER_DUE_TIME` | `2026-12-24T11:00:00.000Z` | The original due time, always in UTC |

Both are the same for every attempt of an occurrence: first attempt, retry, recovery, and after a pause. So a late command can work on the right period, or decide that its work is no longer useful and end with exit code 0. The service itself never drops accepted work because of its age.

**From the end of a command to the next start**

1. The command ends. That is the `exit` of its process, and the duration is measured up to here.
2. Two things begin at once and do not wait for each other: **the clean-up,** and **collecting the rest of the output, for at most 100 ms, followed by saving the result.** So the clean-up works without the database and without the output. One exception, found while building: if a command ends by `SIGKILL` while the service itself is trying to kill it at its limit, the clean-up waits up to 100 ms for the report of that kill. Otherwise it would end the reporting process too, and a real time limit would be recorded as an unexplained signal.
3. The clean-up is **confirmed** when a kill has worked and no process of this user is left. Only then the place is free, and the next attempt of this schedule can start.
4. If that takes longer than a second, the schedule is shown as **blocked**, with the reason and since when. It keeps its place until the clean-up is confirmed.

*Changed in Q07-R1:* the first version saved the result at `exit` without waiting for the output. The reason for the change and its rules are in [the end of the output](q10-history-and-output.md#the-end-of-the-output-q07-r1).

**Time limit.** 1 hour, or 1 second to 24 hours if the schedule says so.

- It applies to each attempt from its launch. A recovery or a retry gets the full time again.
- At the limit everything is killed at once. That is a failure, so a configured retry follows. It can leave half-done work behind, for example a file written in part, and the retry repeats what was already done.
- The history shows separate facts: limit, duration, whether the limit was reached, whether the service sent a kill, and how the command ended. It says **"time limit"** only if the limit was reached, the command was still alive then, the kill of the service worked, and the command ended by SIGKILL. The signal alone proves nothing. After a crash the duration is unknown.

### Places

**At most 8 commands run at the same time.** The operator can change that. A place is taken from shortly before the start is saved until the clean-up is confirmed, also if the schedule is paused or deleted meanwhile. A waiting retry or an unsaved result takes none.

**Whoever has waited longest is next, among those that are eligible.** The only exception are suspects after repeated crashes: one at a time, the shortest last run first ([Q08](q08-crash-loops.md)). *Eligible* means that nothing but a place is missing: the schedule is active and has accepted work, a planned time has come, and its last run is cleaned up. **All of this together.** Everything else is left out of the choice. It can hold up others only by a place that it still occupies.

**Whether a start works is only known after trying.** If it fails for a passing reason, for example because the database refuses to save it, the schedule goes to the end of the queue, as if it had begun to wait at that moment. So a schedule that can't start holds up nobody, however many there are. The service forgets this when a command was started, when it restarts itself, and when the schedule has nothing to start for a moment, for example because it is paused. Then its old position counts again, until the next start that fails.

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
- a service and a database that stay up long enough. In a crash loop they do not. That is [Q08](q08-crash-loops.md), with a known exception.

There is no promise of how long the wait is.

**A blocked schedule takes one place, not more.** If all places are blocked, nothing starts any more. Due times are still accepted, results saved and requests answered, and the service shows which schedules block and why. The operator removes the cause and restarts the container, which ends all processes. Saved results stay, retries keep their time, and accepted work runs. The service does not restart itself: the cause lies outside, and a restart would end healthy commands too.

### Rights and limits

**The service** runs as root with only two rights: `SETUID` and `SETGID`, to start and end commands as another user. As a normal user it handed them on to every command. **A command** has no special rights in the system, cannot get any, and cannot see the environment of the service. Its only group is 20000, for folders that several schedules share. This protects against mistakes, not against hostile code: network, memory, disk and shared folders are open. **That includes the database:** its login is in `compose.yaml`, so a command can change the history if it wants to ([Q11](q11-http-contract.md#commands-and-the-database)).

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

**Supported:** one installation per machine, Docker in its normal mode with Docker's init, and named volumes. **Not supported, because not tested:** rootless Docker, remapped users, SELinux and folders of the host on Linux. **Native Linux was tested only on the machines of GitHub,** where [every check passed](../evidence/q13-failure-checks/ci/README.md#run-4-passed) ([Q13](q13-failure-checks.md)).

The service checks its position at the start, as in Q02. When its process dies, Linux ends all commands, whoever they run as.

## Why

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

Evidence: [cleaning up](../evidence/q07-commands/README.md), [boundaries of the clean-up](../evidence/q07-boundaries/README.md), [places, limits and causes](../evidence/q07-places/README.md).

## How it will be checked

The command writes its start, key and due time to a file in a named volume. The observer reads it from its own container, not through the service or its database. **If the file is missing or cannot be read, the test fails.** That is never taken as proof that nothing was launched.

| Scenario | Expected | Defects it catches |
|---|---|---|
| Extends the kill test: the command leaves a hidden process behind that holds a lock | The lock is free when the next attempt starts. The due time is the original one | A clean-up that misses it, a new due time for a recovery |
| Extends the Q04 check: the same before a retry | The same | The same, while the service is alive |
| A command that hangs, one retry | Ended at the limit, "time limit", one retry. A command that kills itself is not called that | No limit, no retry, a guess from the signal |
| More schedules than places, with a kill | Every schedule makes progress. No attempt in the history that never started | Starvation, too many at once, false interruptions |
| A command that starts processes without end | A neighbour stays on time. The command is ended at its limit | No process limit, a clean-up that cannot start |

A blocked clean-up can be caused from outside, by a container that forbids kill signals, as in the experiment. It is a test of the product (T005).
