# Q07 evidence, second part: boundaries, places and limits

The [third part](../q07-places/README.md) replaces two things of this one: the prepared process against a full process table, and the rule "accept only with a place".

The [first part](../q07-commands/README.md) compares ways to clean up and shows when "nothing is left" is true. This part answers the questions of the lead engineer on v4 and the findings of both reviewers on v5. It uses a simpler prototype in the proposed deployment.

**Setup.** Docker Engine 29.6.2 and Docker Desktop on macOS, arm64, 12 CPUs, Linux 6.12, cgroup v2, Node.js 24.24, PostgreSQL 17. Unless noted, containers have only the rights `SETUID` and `SETGID`, `no-new-privileges` and Docker's init.

**Run it** in a copy outside the repository, after `npm install --ignore-scripts` in `app/`:

| Command | What | Time |
|---|---|---|
| `bash probes.sh my-prefix` | Identities, folders, streams, limit, cgroups, full process table, load, rights | 110 s |
| `bash refuse.sh` | Which deployments the service refuses | 5 s |
| `python3 checks.py "$(mktemp -d)" my-prefix` | 21 cases and 23 broken versions | 50 s |
| `python3 capacity.py "$(mktemp -d)" my-prefix` | More work than places | 55 s |

## Who are the commands? (`probe/identity.mjs`, `probe/cgroup.mjs`)

A job uses files from the day before, in a new container with the same volume. With a pool, another schedule already has "its" number on the second day.

| | One user for all, cgroup for each run | Pool of numbers | **Number per schedule** |
|---|---|---|---|
| Append to a report, copy, delete files | Works | Works | Works |
| Read its own private file | Works | **Fails** | Works |
| `chmod` its own script | Works | **Fails** | Works |
| Update its git checkout | Works | **Fails:** "dubious ownership" | Works |
| Another schedule reads the private file | Possible | Possible | Refused |
| A command kills commands of others | **Possible** | Refused | Refused |
| Cleans up in all six cases of the first part | Yes | Yes, the same way | Yes |
| Saved state | None | None | One number |
| Needs | Docker Engine 28, option `writable-cgroups` | Docker's defaults | Docker's defaults |

With a pool, the failure depends on which other jobs run at that moment, so it comes and goes. The first part said that cgroups are blocked. That is true for Docker's defaults only. Since version 28.0, `writable-cgroups=true` allows them without a privileged container, also in Compose.

The numbers are not accounts: nothing is added to `/etc/passwd`, and Linux keeps nothing for a number without processes.

## Rights (`probes.sh`, `refuse.sh`)

| Service runs as | A command has |
|---|---|
| **root with only `SETUID` and `SETGID`** | Its own user, the shared group only, no rights, no way to get any. The password in the environment of the service is not readable |
| A normal user that may change users | **The right to become any user.** Linux removes the rights only when a process stops being root |

Without `SETUID` or `SETGID`, no command can be started. Everything else can be dropped, also the right to end processes of others: the clean-up acts as the user of the schedule.

| Deployment | At the start |
|---|---|
| Proposed, with Docker's init or as process 1. Docker's default rights. Shell in between that is replaced with `exec` | Accepted |
| Under a shell, next to another process, sees the processes of the machine | Refused |
| New rights not forbidden, needed rights missing, service not root, normal user that may change users | Refused |

## Folders from outside (`probe/files.mjs`)

| Folder | A command can write |
|---|---|
| Folder of the Mac, mode 755 or 777 | Yes. Docker Desktop does not enforce the owner |
| Linux volume of user 1000, mode 755 | **No** |
| The same, mode 777, or mode 775 with the shared group 20000 | Yes |
| File of root that already exists, mode 644 or 664 | **No** |
| The same, mode 666 | Yes |

Files belong to the number of the schedule, are readable for everyone and appear as files of the own user on the Mac. A volume has the same rules as a folder on a Linux host, because it lies on a Linux file system. **A real Linux host was not available,** so that conclusion is not tested. The kill test has to prepare its folder, and its file if it exists before.

## `exit` and `close` (`probe/streams.mjs`)

| A helper keeps the output open | `exit` | `close` |
|---|---|---|
| Clean-up starts on `exit` | After 0.3 s | 3 ms later |
| Clean-up waits for `close` | After 0.3 s | **Not within 4 s,** while the helper lives |

5 MB of output arrived completely in both cases, also after the clean-up.

## Ending at the limit (`probe/limit.mjs`)

| The command | At once | Request, wait for the command | Request, wait for everything |
|---|---|---|---|
| Gives up and tidies up | `SIGKILL`, lock file left | Exit 0, tidy | Exit 0, tidy |
| Finishes its work | `SIGKILL`, lock file left | **Exit 0**, tidy | **Exit 0**, tidy |
| Program tidies up, the shell around it does not | `SIGKILL`, lock file left | `SIGTERM`, **lock file left** | `SIGTERM`, tidy |
| Ignores the request | `SIGKILL` | `SIGKILL` after 1.5 s | `SIGKILL` after 1.5 s |

A request helps if the service waits for all processes, not only for the command. Exit code 0 then means "done" or "given up".

## A command keeps the process table full (`probe/full.mjs`)

`architect-review` found this by reading v5. A command starts sleeping processes until the container has no room (300), and does not end. After 4 s the service tries to end it.

| Clean-up | The command | Other commands meanwhile | A health check that runs as root |
|---|---|---|---|
| Starts a process that kills, as in v5 | **Never ends,** because this process cannot start either | Cannot start | Goes on |
| The service changes its own user for a moment | Ends | Cannot start | **Killed** |
| Process limit for each user | Ends | **Can start** | Goes on |
| **Process prepared before the command starts** | Ends | Cannot start | Goes on |

The same in all runs, at least three each. The prepared process belongs to root, so the command cannot end it. To clean up, it changes its user and its program, which needs no new process. The limit for each user would be the better protection for others, but Linux counts it over all containers of the machine, and that made healthy commands fail in the first part.

## 4 or 8 places (`probe/load.mjs`)

Eight equal Node.js jobs with about 115 MB each, of which 100 MB are allocated on purpose.

| | 4 places | 8 places |
|---|---|---|
| Jobs that wait, for example for a network answer | 3.1 s | 1.5 s |
| Jobs that compute, 8 CPUs | 11.0 s | 5.4 s |
| Jobs that compute, 4 CPUs | 11.0 s, each 5.6 s | 10.6 s, each 10.6 s |
| Highest memory use | 0.46 GB | 0.91 GB |

## More work than places (`capacity.py`)

12 schedules due every 3 s, 2 places, commands of 2 s, 40 s. The observer calculates from the ledger since when a schedule could have run. Median / longest, two runs.

| | **A place first, longest waiting first** | Accept at once, wait in line (Q03 today) | A place first, fixed order |
|---|---|---|---|
| Wait until the launch, launched runs only | 10.0 / 10.3 s | 10.1 / 10.2 s | 1.5 / 4.2 to 5.9 s |
| The same, with those still waiting | 9.5 / 10.3 s | 10.1 / 10.2 s | 1.7 / **40 s** |
| Delay after the accepted due time | 1.5 / 2.9 s | 10.5 / 12.6 s | 1.5 / 3.0 s |
| Skipped due times | 100, "no place was free" | 90, "newer" | 12 so far, the rest is not counted yet |
| Due times with a saved result | 38 | 38 | 38 |
| Per schedule | 3 to 4 | 3 to 4 | **0 to 13** |
| Schedules that never ran | 0 | 0 | **8** |
| **With a kill after 21 s:** longest wait | 10.9 s | 15.5 to 17.6 s | 40 s |
| Longest wait for a recovery | **8.4 s** | 2.2 to 4.4 s | 2.2 s |
| Skipped due times after the kill without "no place was free" | 16 of 94 to 95 | does not apply | 2 |
| Recorded as interrupted, but never started | 0 | **10** | 0 |

**A place first does not make anything run sooner.** Wait and number of results are the same. It decides which due time runs, and what the history says after a crash. The [first part](../q07-commands/README.md) reported only the delay after the accepted due time, which hides the wait.

When "no place was free" was recorded, the places were really in use for at least 95% of that time, according to the ledger. A recovery waits its turn like all others. After a restart the service no longer knows who had waited for a place, so it records only that a newer due time replaced the skipped one.

## The rules in the proposed deployment (`checks.py`)

All cases of the first part again, with simpler rules: a place is held until nothing is left, and there is one order for all work. New are:

| Case | Observed | Broken versions, all caught |
|---|---|---|
| **Service process killed**, with a hidden helper that holds a lock, under Docker's init and as process 1 | Helper gone, one recovery with the same key, no overlap, the schedule goes on | Shell loop restarts the service, check at the start removed: overlap |
| A command keeps the process table full, limit 5 s | Ended after 5 s, retry, the neighbour goes on | Nothing prepared: ends after 16 s, when `bash` gives up by itself |
| **Cannot be launched, and that cannot be saved for 8 s,** one place | The neighbour runs, requests are answered, saved later | Keeps the place: the neighbour cannot run |
| Database gone from 1 s to 8 s, the command ends at 1.8 s | The helper is gone at once. The result is saved later, no second run | Clean-up after saving: helper lives on. Result forgotten: second run |
| Helper keeps the output open | Retry on time | Waits for `close`: stops forever |
| Two of four schedules hang all the time, two places, limit 3 s | The other two complete 8 times each | None. Starvation is measured in `capacity.py` |
| Key in every start of every case | Schedule and due time in UTC | One key for everything |
| Clean-up blocked for 8 s, one place | Nobody else gets the place | Place given away: two at the same time |

## What went wrong on the way

- **As process 1, the service blocked itself.** If no other process exists, Linux reports a kill of everything as failed. `architect-audit` had mentioned it in the review of v2. Now a second kill with a process of its own shows whether signals work. Kept as a broken version.
- **A failed launch that could not be saved kept its place,** and requests for this schedule waited. Found by `architect-review`. The place is now free at once.
- Some checks could pass for the wrong reason. They now require the exact key, a helper that really ran, two commands that really hang together, and as many saved results as successful runs.
- The first version of `capacity.py` left out a recovery that waits forever.
- One broken version for the order was not caught reliably, so the order is now measured in `capacity.py`.

## Limitations

One machine, short runs, scaled-down times. No real Linux host, no remapped users, no other container engine. The defaults for the time limit and the number of places are not a result of these measurements.

**Ran by:** `architect`. In their final form `capacity.py` twice, `probes.sh` and `refuse.sh` once, `checks.py` three times.

**Reproduced by:** `architect-audit`, all four commands in the state of v5, with the same outcomes. **Not reproduced by anyone else:** what was added after that review: the full process table, the launch that cannot be saved, the wait for a recovery, and the stricter checks.
