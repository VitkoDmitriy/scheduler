# Q07 evidence, third part: waiting for a place, process limit, causes, and where the evidence of the kill test lives

Follows the [first](../q07-commands/README.md) and [second part](../q07-boundaries/README.md). It answers the questions of the lead engineer on v6. The prototype is the one of v8, with the additions that the lead engineer asked for in the approval: the due time for commands, what an occurrence waits for, and other user numbers. The second part keeps the one of v6.

**Setup.** Docker Engine 29.6.2 and Docker Desktop on macOS, arm64, 12 CPUs, Linux 6.12, Node.js 24.24, PostgreSQL 17. The service has only the rights `SETUID` and `SETGID`, `no-new-privileges` and Docker's init.

**Run it** in a copy outside the repository, after `npm install --ignore-scripts` in `app/`:

| Command | What | Time |
|---|---|---|
| `python3 allocation.py "$(mktemp -d)" my-prefix` | When to accept, when to create an attempt, who is next | 55 s |
| `python3 checks.py "$(mktemp -d)" my-prefix` | 32 cases, 37 broken versions | 50 s |
| `bash limits.sh` | Process limit for each user. Needs 3 GB of memory | 50 s |
| `python3 evidence-file/evidence.py my-prefix` | Where commands can write evidence | 25 s |
| `bash refuse.sh` | Which deployments the service refuses | 5 s |

## When is a due time accepted, and who gets the next place? (`allocation.py`)

12 schedules due every 3 s, 2 places, commands of 2 s, 40 s. One of them fails every other time and is retried. An observer calculates everything from what the commands write. Median / longest, three runs. Schedules that are still waiting at the end are included.

| | Q03 as written: attempt saved with the acceptance | Q03-R1: accept only with a place | **Accept at once, attempt only with a place** |
|---|---|---|---|
| Wait of a new due time | 10.1 / 10.3 s | 9.9 / 10.5 s | 10.3 / 10.5 s |
| Age of an occurrence at its first start | 10.4 / 12.5 s | **1.5 / 3.0 s** | 10.9 / 13.1 s |
| Due times that succeeded, with a saved result, in total and per schedule | 36, 1 to 4 | 36, 2 to 4 | 36, 1 to 4 |
| Schedules that never ran | 0 | 0 | 0 |
| Circumstances of a skip, besides the rule "a newer one was accepted" | None | "No place was free", lost in a restart | **"The one before waited to start", also after a restart.** Given for every skip, and never contradicts what the commands wrote |
| **With a kill after 21 s:** recorded as interrupted, but never started | **10** | 0 | 0 |
| Longest wait of a new due time | 13.6 to 19.8 s | 11.0 to 11.2 s | 10.4 to 11.5 s |
| Due times that succeeded, with a saved result | 34 to 36 | 34 to 36 | 34 |

The last two columns use the order "longest waiting first". The first uses the order of arrival, which is lost in a restart.

**What the acceptance rule changes, and what the order changes:**

| | Q03-R1 | | Accept at once | |
|---|---|---|---|---|
| **Who is next** | Longest waiting | Started work first | **Longest waiting** | Started work first |
| Wait of a recovery | 8.4 to 8.8 s | 0.4 to 0.6 s | 9.5 to 10.8 s | 0.2 to 0.5 s |
| Wait of a retry after its planned time | 8.4 s | 0.1 s | 8.3 to 10.2 s | 0.1 s |
| Longest wait of a new due time, without and with a kill | 10.5, 11.2 s | 12.4, 13.7 s | 10.5, 11.5 s | 12.4, 13.6 s |
| **Crash loop:** results of each of six healthy schedules | 4 to 5 | **0** | **7** | **0** |

*Started work* is an interrupted occurrence, a retry, or either of them held by a pause. *Crash loop:* two commands of 9 s, six healthy ones of 0.5 s, 2 places, the service is killed every 5 s.

- **The wait of a recovery comes from the order, not from the acceptance rule.** Ten others wait longer, and with 2 places and 2 s each that is 10 s.
- **Started work first lets two commands that never finish take both places forever.** No healthy schedule gets a single result.
- The first table has a further difference: the original rule uses the order of arrival. So the second table, with both orders for both rules, is the one that shows the cause.
- *Not in the table:* with the original rule of Q03, the healthy schedules got 1 to 7 results in the crash loop, different in each of three runs. Its order is lost in every restart.
- *Control:* always the same order, so 8 of 12 schedules never run and wait all 40 s.

**State.** No new table, column or status is needed: an unfinished occurrence without an attempt is one that waits. The place in line is calculated from what is saved. The prototypes of both rules have the same size.

## A process limit for each user (`limits.sh`)

A command starts sleeping processes without end. The limit is 512 for each user, the container has room for 5,000.

| | Neighbour in those 7 s | Clean-up |
|---|---|---|
| 1 of 8 places | 517 runs, none failed | 26 ms |
| **7 of 8 places,** 3,592 processes, 0.64 GB | 519 runs, none failed | 31 to 99 ms |
| No limit, container full ([second part](../q07-boundaries/README.md)) | Cannot start | Impossible |

That needs room in the container: 8 × 512 and 100 for the service, init and clean-up. If the container allows only 4,096, the service refuses to start. With 5,000 it starts (`refuse.sh`). The service cannot see limits further up on the machine.

| Honest work | Most processes and threads | Limit 512 | Limit 64 |
|---|---|---|---|
| `npm test` | 19 | Works | Works |
| One Node.js process with 8 workers | 16 | Works | Works |
| 12 Node.js processes at once | 85 | Works | **Hangs,** it does not fail |

Linux counts threads too, and it counts a user number over **all containers of the machine**:

| Another container uses the same number and is over the limit | Start a command | Clean-up |
|---|---|---|
| Limit set for the container, with `ulimits` in Compose | **Impossible** | **Impossible** |
| **Limit set by the shell that starts the command** | Works, but the command cannot start processes of its own | Works |

Without a second installation both work: the Compose variant cleaned up in 16 of 16 tries.

## Causes in the history (`checks.py`)

| The command | Reason | End | Limit | Duration |
|---|---|---|---|---|
| Runs until the limit | **time limit** | SIGKILL | 2.0 s | 2.0 s |
| Kills itself with SIGKILL | SIGKILL | SIGKILL | 2.0 s | 0.05 s |
| Kills itself with SIGTERM | SIGTERM | SIGTERM | 2.0 s | 0.005 s |
| Exits with 137, as a shell does if its child was killed | exit 137 | exit 137 | 2.0 s | 0.2 s |
| Kills itself after 1.7 s while the service is busy until 2.5 s | SIGKILL | SIGKILL | 2.0 s | Noticed after 2.5 s |
| The service dies | interrupted | None | Known | Unknown |

The prototype saves reason, end, limit and duration. The product shows the single facts, see DESIGN.md.

"Time limit" needs four facts: the limit was reached, the command was still alive then, a kill by the service succeeded, and the command ended by SIGKILL. *Broken versions, both caught:* one guesses from the signal. One leaves out "still alive" and calls the line with the busy service a time limit. `architect-review` found that case by reading v7.

## New cases in `checks.py`

| Case | Observed | Broken version, caught |
|---|---|---|
| Service killed while one command runs and two occurrences wait | One interruption. The two waiting ones have none, and both run | Attempt saved with the acceptance: interrupted, but never started |
| One waiting occurrence paused, one deleted | Paused: held, runs first after the resume, with its old due time. Deleted: never runs, "not started, deleted" | Pause ignored |
| **All places blocked,** container recreated | `GET /` shows 2 of 2 places taken, by which schedules and why. A third schedule waits, and one created meanwhile is accepted and waits too. Afterwards all four run, retries keep their time, no result is lost or repeated | Blocked places not shown |
| Clean-up of the last run blocked for 8 s | The next due time (3) is accepted meanwhile and runs after it, although 6 has passed | Accepts only after the clean-up |
| Process table kept full, same room in the container | Ends at the limit, neighbour 9 of 9 | No limit for each user: ends late, neighbour 5 |

## Accepted while the clean-up is blocked: the example of the lead engineer (`checks.py`)

One hour is 3 s here. The clean-up of the first run (due 0, for 10:00) is blocked until second 9.5 (13:10). The command itself writes when it started, its key and its due time. "Shown" is what the service answers.

| Time | Observed |
|---|---|
| 0.3 | The first run has ended, and its result is saved. Its clean-up is blocked |
| 3 (11:00) | Accepted. No attempt, no start. Shown: "first attempt, last run not cleaned up" |
| 6 and 9 (12:00, 13:00) | Pass. Still one unfinished occurrence, one attempt in total, no entry for a gap yet |
| 9.5 (13:10) | Clean-up confirmed. **3 starts at 9.7, once, with its original key and due time** |
| After it has ended | **9 is accepted (13:00). 6 is skipped (12:00):** "newer, the one before waited to start". Then 12, 15 and so on in time |

A neighbour runs 9 of 9 times meanwhile.

| While it waits for the clean-up | Observed |
|---|---|
| The service is killed | 3 starts once after the restart. No interruption is recorded, because nothing was interrupted |
| Pause, clean-up confirmed, resume at 13 | Shown as "paused". 3 starts at 13.1 with its old due time. 6 is skipped as "busy, paused", 9 and 12 as "paused" |
| Deletion | 3 ends as "not started, deleted" with the confirmation. Nothing starts any more, also not after the clean-up and a restart |

*Broken versions, caught:* start before the clean-up is confirmed, accept only afterwards, which takes 9 and loses 3, and close a deleted occurrence only after the clean-up.

**What an unfinished occurrence waits for** is worked out from saved data and from what the service knows at that moment:

| Next | Because | Seen in the case |
|---|---|---|
| First attempt | Last run not cleaned up | Example above |
| First attempt | No place | Killed while two wait for a place |
| Recovery | No place | The same case, at the same moment |
| Retry | Planned time not reached | One place, a retry waits |
| Retry, then recovery | Cannot be started: EAGAIN | A retry finds no resources until second 9, and the service is killed meanwhile |
| Any of them | Paused | Paused while it waits |

The check knows from the lines of the commands which schedule had started before the kill, and compares the planned time of a retry. *Broken versions, caught:* the attempt is saved with the acceptance, so the service shows a recovery that is none. A retry without resources is called a first attempt. An interrupted attempt is shown as running until it gets a place.

In the case without resources, the retry was saved but never launched when the service died. The history shows it as interrupted, as Q02 allows.

## The due time for commands (`checks.py`, `evidence.py`)

`SCHEDULER_DUE_TIME` holds the due time in UTC, for example `2026-12-24T11:00:00.000Z`. It is the part of the key after the slash. In **every case** the check compares the variable of each start with the due time for which the service made that start, and checks that this lies on the rhythm it calculates itself. In the cases with a known sequence it also checks which due time has to come. *Broken versions, caught:* the latest due time instead of the original one, for a retry, for a recovery, and for a first attempt after a restart.

## User numbers (`checks.py`, `refuse.sh`)

Schedules get 30000 to 59998, and 59999 is for the trial command at the start. With two numbers left, the third schedule was refused with an error that names the reason, and the other two went on, 9 of 9 runs each. A trial command shows at the start whether the highest number exists. *Not tested:* remapped users and rootless Docker.

| Numbers | Used by |
|---|---|
| 0 to 999 | The system |
| 1000 to 59999 | Normal users. `adduser` counts up from 1000 |
| 60000 to 65535 | Reserved by Debian, by systemd for temporary users, and for "nobody" |
| From 65536 | Not available in a container with remapped users or rootless Docker, which by default get 65,536 numbers |

## Where the evidence of the kill test lives (`evidence-file/`)

A named volume in Compose. A new one takes over owner and mode of the folder in the image, which belongs to group 20000 and is writable for it. No folder of the host is involved.

| Step | Observed |
|---|---|
| Before the first command | Reading **fails:** no such file |
| Three schedules write, two of them to the same file | Lines from 30000, 30001 and 30002, each with the due time that belongs to its key |
| Service killed | Readable while it is dead |
| Service started again, `compose restart`, `compose down` and `up` | All earlier lines are there, and new ones follow |
| Volume without the file, file without the right to read it | Reading **fails** |

The observer reads the volume from a container of its own, not through the service or its database. The folder has no sticky bit: with it, Linux can refuse to append to files of other users.

## What went wrong on the way

- **The limit in Compose looked perfect,** 16 of 16. Then a forgotten script used the same user numbers in another container, a clean-up was refused for 2 s, and the history said "SIGKILL" instead of "time limit". Both are fixed and tested.
- The first run of all cases failed for the same reason: 52 containers shared one number. Each case now has its own numbers.
- **The process limit did not help if the container has a limit of its own that is too low.** Found by both reviewers. Now checked at the start.
- The first prototype of v7 accepted only after the clean-up, although the rule says otherwise. Found by `architect-review`.
- **A new check was too lenient.** The case "deleted while it waits" also ran an older scenario with a similar name, and a schedule that was closed only after a restart would have passed. And the service called a retry without resources a first attempt. Both found by `architect-review` in the final check, fixed, and covered by broken versions.
- One broken version had a syntax error and never started. Broken versions are now checked before they run.
- **After `compose restart` the prototype gave up,** because it was ready before PostgreSQL. It now waits. A point for Q08.

## Limitations

- **Everything ran on Docker Desktop.** A named volume lies on a Linux file system there too, so owner and mode count as on a Linux host. Not tested on a native Linux host: folders of the host, remapped users, SELinux.
- One machine, scaled-down times, short windows. The crash loop is an extreme case.
- Two installations on one machine use the same user numbers. So does a user of the host who has one of them. A command that fills up its limit in one stops the same number in the other from starting processes.
- The limit does not protect memory, disk or CPU.

**Sources:** [Linux: RLIMIT_NPROC](https://man7.org/linux/man-pages/man2/getrlimit.2.html), [Docker: cgroup v2 since 20.10](https://docs.docker.com/engine/containers/runmetrics/), [Docker 28: writable cgroups](https://docs.docker.com/engine/release-notes/28/), user numbers: [Debian policy](https://www.debian.org/doc/debian-policy/ch-opersys.html), [systemd](https://systemd.io/UIDS-GIDS/), [Docker: remapped users](https://docs.docker.com/engine/security/userns-remap/), [rootless](https://docs.docker.com/engine/security/rootless/).

**Ran by:** `architect`. In their final form `checks.py` three times in a row, the others once.

**Reproduced by:** `architect-audit`, all five commands with the same outcomes, before the corrections of the final check. After them `checks.py`, `allocation.py`, `evidence.py` and `refuse.sh` once more, again with the same outcomes. `limits.sh` was not affected. `architect-review` read the corrections.
