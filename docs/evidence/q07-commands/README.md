# Q07 evidence: running commands and cleaning up after them

This is the first part. The [second part](../q07-boundaries/README.md) has the simpler prototype of v5, the comparison with cgroups, and a fairer comparison of the two rules for places.

**Questions.** Which way of cleaning up leaves nothing behind and hits nobody else? When may the service believe that nothing is left? Do time limit, places and a blocked clean-up keep the rules of Q02 to Q05?

**Setup.** Docker Engine 29.6.2 on arm64, macOS, Linux 6.12, `node:24-bookworm-slim` with Node.js 24.24, PostgreSQL 17. Containers with Docker's default rights, `init: true` and `no-new-privileges`. Everything is judged from outside: files that the commands write, the HTTP interface, and a lock that a surviving process holds.

**Run it** outside the repository, after `npm install --ignore-scripts` in `app/`. The scripts remove only containers that carry the label of their own run.

| Command | What | Time |
|---|---|---|
| `docker run --rm -v "$PWD":/w -w /w node:24-alpine sh -c 'apk add -q gcc musl-dev linux-headers && gcc -static -O2 -o helper helper.c'` | Builds the native helper for `cleanup.py` | 10 s |
| `python3 cleanup.py "$(mktemp -d)" my-prefix` | Ways to clean up | 10 s |
| `docker run --rm --init --pids-limit 400 --memory 256m --cpus 2 --security-opt no-new-privileges -v "$PWD":/app:ro node:24-bookworm-slim node /app/race.mjs kill 500`, and the same with `scan 100` | When is "nothing left" true? | 1 min |
| `docker run --rm --init --security-opt no-new-privileges -v "$PWD":/app:ro node:24-bookworm-slim node /app/launch.mjs` | Launching as another user | 1 s |
| `docker compose -p my-prefix -f compose/compose.yaml up`, then `down -v` | Ordinary commands | 5 s |
| `python3 engine.py "$(mktemp -d)" my-prefix` | The prototype: time limit, places, blocked clean-up | 45 s |

## Ways to clean up (`cleanup.py`)

A command ends after 0.3 s and leaves a process behind.

| The command leaves behind, or does | Process group | Marker in the environment | Native helper | **Own user** | Helper and own user |
|---|---|---|---|---|---|
| A background process | Clean | Clean | Clean | Clean | Clean |
| One in a new session | **Left behind** | Clean | Clean | Clean | Clean |
| One in a new session, without environment, deaf to TERM | **Left behind** | **Left behind** | Clean | Clean | Clean |
| One that keeps forking into new sessions | **Left behind** | **Left behind** | Clean | Clean | Clean |
| Kills its parent | **Service dead** | **Service dead** | **Left behind** | Clean | Clean |
| Kills everything it can reach | **Service dead** | **Service dead** | **Service dead** | Clean | Clean |

- *Own user:* the command runs as its own operating system user. `kill -9 -1`, sent as this user, reaches every process of this user and no other ([kill(2)](https://man7.org/linux/man-pages/man2/kill.2.html)).
- *Native helper:* a small C program that adopts orphaned processes ([PR_SET_CHILD_SUBREAPER](https://man7.org/linux/man-pages/man2/PR_SET_CHILD_SUBREAPER.2const.html)). It is reliable only if the command cannot kill it, so it needs an own user too.
- *Not compared:* a cgroup or a process namespace for each command. Both reviewers found them blocked by Docker's defaults.

## When is "nothing left" true? (`race.mjs`)

`architect-review` found a gap in the first version, which ignored a failed kill: a process can fork and end while the service reads the process list, and then neither of the two is seen.

| The service believes it after | Reported "nothing left" | Wrong |
|---|---|---|
| An empty list alone, without a kill (100 rounds) | 8 times | **8 times** |
| **A kill that happened, then an empty list** (1,000 rounds) | 1,000 times | 0 |

The witness is independent of the list: every new process first writes a line to a file, and *wrong* means that the file grew afterwards.

The reason is in the source of Linux 6.12. [`kill(-1)`](https://github.com/torvalds/linux/blob/v6.12/kernel/signal.c#L1603) goes through all processes under a lock. A [fork](https://github.com/torvalds/linux/blob/v6.12/kernel/fork.c#L2534) adds its process under the same lock, and gives up if its parent has just been killed. So after one successful kill, no new process of this user can appear, and the list can only get shorter. A list that cannot be read, or a kill that fails, proves nothing.

This needs five conditions, because `kill(-1)` does not report processes it was not allowed to end. The number of the user belongs to this schedule alone, all its processes are visible in the container, none can get other rights (`no-new-privileges`), nothing outside the service starts processes as this user, and no security policy forbids signals between processes of the same user.

## Launching as another user (`launch.mjs`)

| Case | Node.js reports |
|---|---|
| Normal | Right user, only the shared group, no new rights possible |
| Directory or shell missing | Not started, `ENOENT` |
| Arguments too large | Not started. **Thrown at once, not reported as an event** |
| Directory exists, but is closed to this user | **Started.** The shell runs, and the command has to deal with it |
| Program missing | Started, exit code 127 |
| Program with the setuid flag (`su`) | Started, gets no other rights |

Node.js reports the start only when the shell itself runs. A program in between, such as `setpriv`, would hide that.

## Ordinary commands as an own user (`ordinary.sh`)

| Check, with a plain `docker compose up` | Observed |
|---|---|
| Needed rights | Docker's defaults. With all rights dropped, the change of user fails |
| A file from yesterday, same user | Writable |
| **A file from yesterday, another user** | **Permission denied.** A user for each place would break a nightly job |
| Two schedules that share a file | Works with a common group and `umask 002` |
| Database password in the service's environment | Not readable. As the service's own user, a command can read it |
| `npm` without a home directory | **Fails.** Works with one |
| `whoami` | Fails, the user has no name |

## The prototype (`engine.py`)

The one of Q06 with these additions. Due every 3 s, one retry after 2 s.

| Case | Observed | Broken versions, all caught |
|---|---|---|
| A helper stays behind and holds a lock, the command fails | Retry on time, the helper is gone | No kill, or only the process group: overlap |
| Hangs, deaf to TERM, limit 3 s | Last sign of life after 3.0 s, "time limit" next to the real signal, retry succeeds | No limit: stops forever. Limit too early: 0.5 s. Only claims the end: alive until 4.5 s |
| Cannot be ended at its limit, one place | Block visible, and nobody else gets the place until the command has ended | Place given back too early: two commands at the same time |
| Fork bomb until the limit, no process can be created in the container (6,400 to 8,500 refused) | Ended after 7.0 s, retry succeeds, neighbour completes 8 or 9 of 9 | None |
| Six schedules, two places | Two at once, 4 or 5 starts each, never older than 2.6 s | No places: 6 at once. Fixed order: two never run |
| The same, then the service is killed | No more attempts recorded as interrupted than starts before the kill. Every schedule ends at least two more commands | **Accepted before a place is free, first come, first served: 4 recorded attempts never ran, starts 6 to 9 s after the due time** |
| One place, a schedule waits 7 s for its retry | The neighbour completes every run | The waiting retry takes the place |
| Arguments too large, one place | Ends as not started, neighbour completes every run | Tried again forever: neighbour never runs |
| Clean-up blocked for 8 s | Result, block and reason visible, no start, neighbour goes on. Continues by itself | Ignores the block, hides it, or keeps the place |
| Process list not readable for 8 s | Block and reason visible, continues by itself | Counts as empty: not visible |
| Service killed while blocked, after the result is visible | The success is not repeated | **Result saved after the clean-up: runs again** |
| Blocked after a failure, then deleted | Ends as failed at once, no retry | The deletion waits for the clean-up: still open |
| The failure is saved, but the service never learns it. Then deleted | Ends as failed at once | Trusts its memory instead of what is saved: open forever |
| Blocked after a failure, then paused | No start until the resume, then the retry | None |
| Deleted while it runs, then killed | Ends as unknown, no start | Deleted schedules are forgotten at the start: open forever |
| **Signals forbidden from outside** by a Docker setting, then the container is created again without it | Block visible, no start. Afterwards the schedule goes on, the success is not repeated | A failed kill is ignored: overlap |

## What went wrong on the way

- **First version of the prototype:** a failed kill was ignored, a deletion during a blocked clean-up left the occurrence open forever, and a waiting retry took a place. Found by the reviewers, corrected, and kept as broken versions.
- **Second version:** the place of a command that could not be ended was given away, a permanent launch failure was tried again forever, and a deletion trusted the memory of the service. Also found by `architect-review`, corrected, and kept.
- **Third version:** a process list that could not be read was counted as empty, the opposite of what the proposal said. Found by `architect-review` by reading, corrected, and kept.
- **The checks:** the lock was never confirmed, the time until the end came only from the service, one kill came without looking at the saved result first, and the comparison of the two rules for places counted attempts that were still waiting. All corrected. In the last round, two checks failed now and then although the prototype was right: one counted runs near a border, one read a file while it was being written. After the last change, four runs in a row agreed.
- **A limit of processes per user** was tested on the suggestion of `architect-audit` and dropped. Clean-up and neighbour work without it. Linux counts it per user number across all containers of the machine, so a bomb in one test container made commands fail in the others.

## Limitations

One machine, small numbers. Corrected after a review, but not tested: a resume at the moment when the service records an interruption after a restart, and a lost connection while a permanent launch failure is being saved. Known and not corrected in the prototype: a deletion that arrives while a command turns out to be impossible to launch can be confirmed before that failure is saved. The product has to close the occurrence with the known failure first. Also not tested: a process that even Linux cannot kill, folders of the host on Linux, where a command with an own user may lack the right to write, and Docker with remapped users. Work that a command hands to something outside the container is not cleaned up. Shortage of memory was measured in [Q02](../q02-crash-prevention/README.md).

**Conclusion.** A user for each schedule cleans up completely with what the image already contains, and protects the service, its password and other schedules. Only a kill that happened, followed by an empty list, proves it. A place has to be free before a due time is accepted, and the result has to be saved without waiting for the clean-up.

**Ran by:** `architect`. `cleanup.py` nine times, `engine.py` four times in its final form. **Reproduced by:** `architect-audit`, all commands in the second version, `race.mjs` and `engine.py` also in the third, and `engine.py` in the final one. Its results matched, apart from times and counts.
