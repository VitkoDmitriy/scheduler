# Scheduler

Register a command and when it should run. The service runs it and keeps a record of every run.

**Status:** everything described here exists and is tested. What is missing is in [What I did not finish](#what-i-did-not-finish). The reasons are in [DESIGN.md](DESIGN.md), the terms in [GLOSSARY.md](GLOSSARY.md).

## First steps

You need Docker with Compose. **Port 3000 has to be free.** If it isn't, choose another one before each command of Docker, as in `SCHEDULER_PORT=3100 docker compose up`, and use it instead of 3000 in all addresses below.

1. `docker compose up` builds and starts the service and its database, and stays in the foreground. Continue in a second terminal.
2. Wait until `curl -f http://127.0.0.1:3000/healthz` succeeds.
3. Create a schedule that runs every 10 seconds. The answer contains its `id`:

   ```
   curl -X POST http://127.0.0.1:3000/schedules \
     -H 'Content-Type: application/json' \
     --data-binary '{"command":"echo done","intervalSeconds":10}'
   ```

4. After about 11 seconds, look at its history, with that ID: `curl http://127.0.0.1:3000/schedules/<id>/history`. If `entries` is still empty, ask again a second later. `GET /schedules/<id>` shows the schedule itself.
   What the command has printed is at `/schedules/<id>/history/<dueAt>/attempts/1/output`, with the `dueAt` of the history.
5. `curl -X DELETE http://127.0.0.1:3000/schedules/<id>` ends it. The history stays.

`docker compose down` stops everything and keeps the data, `docker compose up` goes on with it. If the first terminal doesn't return by itself, press Ctrl+C there.

## The API

All requests and answers are JSON, except `/metrics`, which is text for Prometheus. All times are in UTC, with milliseconds. A body can have up to 1 MiB. **Requests without a body,** such as a pause, must not have the header `Content-Type: application/json`.

| Request | What it does |
|---|---|
| `POST /schedules` | Creates a schedule, see below. 201 |
| `GET /schedules` | All schedules that aren't deleted |
| `GET /schedules/<id>` | One schedule, also a deleted one |
| `POST /schedules/<id>/pause`, `POST /schedules/<id>/resume` | [Pause and resume](#pause-resume-and-delete) |
| `DELETE /schedules/<id>` | Deletes it for good. Its history stays |
| `GET /schedules/<id>/history` | Runs and skipped due times, newest first. `?limit=` from 1 to 100, 20 by default. For older ones, pass on `nextCursor` as `?cursor=` until it is `null` |
| `GET /schedules/<id>/history/<dueAt>/attempts/<number>/output` | The end of the output of one attempt. `dueAt` and `number` as the history shows them |
| `GET /export`, `POST /import` | [Export and import](#export-and-import) |
| `GET /healthz`, `GET /metrics` | [Health and metrics](#access-health-and-metrics) |

**A new schedule** needs `command` and exactly one of `intervalSeconds` and `cron`. Unknown fields are refused.

| Field | Value | If it is missing |
|---|---|---|
| `command` | Text for `/bin/sh`, not blank | Required |
| `intervalSeconds` | 1 to 1,000,000,000 | |
| `cron` | [Five fields](#when-a-schedule-is-due) | |
| `timezone` | `UTC` or a name such as `Europe/Berlin`, for `cron`. An interval accepts it too, but it has no effect | `UTC` |
| `name` | Any text without NUL characters, only to be shown | None |
| `env` | Variables for the command, for example `{"REGION":"eu"}`. The values are text. Names have ASCII letters, digits and `_`, and don't begin with a digit. Those that begin with `SCHEDULER_` belong to the service | `{}` |
| `workingDirectory` | An absolute path in the container | `null`. The command then runs in `/data` |
| `retries` | 0 to 5 | 0 |
| `timeLimitSeconds` | 1 to 86,400 | 3,600 |

**The history** is in `entries`, and has two kinds of them. Next to it, `awaiting` shows due times that have passed and are not accepted yet, usually for a fraction of a second. `occurrence` is one due time with all its attempts. `skipped` is a range of due times that did not run, with the reason. The most important field of an occurrence is `state`:

| `state` | Meaning |
|---|---|
| `succeeded` | An attempt ended with exit code 0 |
| `failed` | At least one attempt failed, and no other one follows |
| `unknown` | At least one attempt was interrupted, none is known to have succeeded or failed, and no other one follows. The command may have run |
| `not_started` | The command never ran, for example because its working directory is missing |
| `running`, `ended_not_saved` | The command runs, or its result is just being saved. In rare cases it is `outdated`: the answer was overtaken while it was read, so ask again |
| `waiting` | Not finished. `waiting` says what comes next (a first attempt, a retry or a recovery) and what it waits for |

Each attempt has its own `state`, and `kind` says why it exists: `first`, `retry` after a failure, or `recovery` after an interruption.

If the service is killed while a command starts, the `startedAt` of that attempt can later move by some milliseconds.

**Errors** look like `{"error":{"code":"invalid_request","message":"...","field":"cron"}}`. Programs should use `code`, not the text.

| Status | `code` | Was a schedule changed? |
|---|---|---|
| 400, 413, 415 | `invalid_request` | No |
| 404 | `not_found` | No |
| 409 | `schedule_deleted`, `request_key_reused`, `no_user_number_left` | No |
| 503 | `starting`, `stopping`, `another_owner`, `ownership_uncertain` | No |
| 503 | `database_unavailable` | **Unknown.** Repeat the request. A creation or an import only [with the same key](#creating-a-schedule-safely) and the same body, otherwise there can be two |
| 500 | `internal_error` | Unknown |

## What a command can rely on

A command runs in a shell, as its own operating system user without special rights. It receives:

| Variable | Example |
|---|---|
| `SCHEDULER_DUE_TIME` | `2026-12-24T11:00:00.000Z` |
| `SCHEDULER_IDEMPOTENCY_KEY` | `<schedule id>/2026-12-24T11:00:00.000Z` |

- **Use the due time, not the clock.** A command can start much later than planned, after downtime, a pause or when all places are taken. The due time stays the same for every attempt, so a report for 11:00 covers the right hour even at 13:10. If the work is no longer useful, the command can end with exit code 0.
- **Time limit:** 1 hour, or 1 second to 24 hours if the schedule says so. After that the command is killed at once, without a warning. On a very busy machine that can take some seconds longer. It can leave half-done work behind. This counts as a failure.
- **Background processes are ended when the command ends.** If the service cannot confirm that all are gone, it shows the schedule as blocked and does not start its next run.
- **Working directory:** `/data`, a folder that all schedules share, or an absolute path of your choice. The service enters it with its own rights before it switches to the user of the schedule. So a folder that only this user or the group of the commands may enter doesn't work, and the command can find itself in a folder that it may not enter on its own.
- **Up to 8 commands run at the same time,** and one can have up to 512 processes and threads. The operator can change both.

## Creating a schedule safely

If the answer to a creation gets lost, you don't know whether the schedule exists. Send a key of your own with every creation and import, 1 to 255 visible ASCII characters without spaces, and repeat the same request until an answer arrives:

```
curl -i -X POST http://127.0.0.1:3000/schedules \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: nightly-report-1' \
  --data-binary '{"command":"echo done","intervalSeconds":60}'
```

- **Same key, same body:** you get the original answer with the same ID and the header `Idempotency-Replayed: true`, and nothing is created or changed. That also holds after a restart, and if the schedule has been paused or deleted since. `GET /schedules/<id>` shows its current state.
- **Same key, other body:** 409, or 400 or 413 if the new body is not valid. **Only the exact bytes count.** Other spaces, another order of the fields or a new serialization of the same data are another body. So keep the body and send it again unchanged.
- A key for a creation and the same key for an import have nothing to do with each other. Keys never expire.
- **Without the header, every request creates a schedule.** After a lost answer, a repeat can leave you with two schedules that both run your command, and their `SCHEDULER_IDEMPOTENCY_KEY` values differ. Look at the list of schedules before you repeat such a request. **That is no proof:** the lost one may still be on its way.

This header protects your request to the service. `SCHEDULER_IDEMPOTENCY_KEY` protects what your command does, but only if the command, or whatever receives its effects, uses it.

## When the service keeps crashing

A command can bring down the whole service, for example by using up the memory. The interrupted work is repeated after the restart, so this can happen again and again. The service then makes schedules that were interrupted repeatedly wait longer and longer. **Once the crashes stop, everything that is owed runs by itself.** You don't have to do anything for that.

**Step in if a run stays unfinished and is interrupted again and again.** As long as the crashes go on, even a healthy command can be interrupted forever.

1. **Look who waits.** `GET /schedules` shows `isSuspect: true` for schedules that were interrupted repeatedly, so that they wait and take turns. **It doesn't mean that they are the cause.** `interruptions` is the number of attempts that a crash has interrupted. A planned stop doesn't count if the service could still record it, although the history shows it as `interrupted` too. The number goes back to 0 after a run that succeeds at its first attempt. `waitsAfterInterruptions` is `null` if the schedule doesn't wait because of them. Otherwise it is an object: its `until` is the end of the wait, or `null` while another suspect has its turn. That turn includes its start and the saving of its result, not only the time in which its command runs. `/metrics` has the age of the oldest unfinished run that was interrupted (`scheduler_oldest_interrupted_seconds`). If that is more than twice your longest time limit, don't wait any longer.
2. **Find the likely ones.** Begin with those that have `isSuspect: true`, and compare in `GET /schedules/<id>/history` when their attempts with the state `interrupted` started. The history can't always show who ran at the same time: an interrupted attempt has no end, and its command may not even have been launched. One that was interrupted every time *may* be the cause. **It can just as well be a victim:** a healthy command that takes long is also running at every crash. Look at the log of the service, and at what Docker has noticed about its container in the last hour. The word `oom` means that the memory ran out. Docker keeps only its newest events, so look soon:

   ```sh
   docker events --since 1h --until 0s --filter "container=$(docker compose ps --all --quiet scheduler)"
   ```
3. **Pause all that are likely,** with `POST /schedules/<id>/pause`. Leave the healthy command active. **A pause counts only after the answer with status 200.** If the service crashes before that, send it again. A command that is already running goes on to its end.
4. **Let the healthy command finish.** Look in its history for the result. In our calculations, this took at most about twice the longest time limit. If the service crashes again meanwhile, pause the next likely one.
5. **Repair the cause, and resume one schedule at a time,** with `POST /schedules/<id>/resume`, best while no long command is running. A resume ends only the wait after interruptions. The run still needs a free place, and a planned retry keeps its time. If it still brings the service down, it interrupts everyone who is running. Check first that repeating its work does no harm.

If you paused a healthy schedule by mistake, nothing that was owed is lost. It goes on after the resume with the same key. The due times during the pause are skipped, and with them all that had passed before but weren't accepted yet.

**What the protection can't do**

- **A healthy command can starve** while the crashes go on, even next to a single crashing schedule, and even a short one. Nobody knows how often that happens in practice.
- **The service doesn't know who caused a crash.** "Waits after interruptions" is no accusation.
- **It can take a while.** Other schedules can be late by some seconds after each crash. A schedule that was interrupted repeatedly can wait as long as its trouble has lasted, but after each restart at most the longest time limit of your schedules plus 15 seconds, or 25 seconds if that is longer. If several keep crashing the service, that can add up. A pause and a resume end the wait.
- **Out of memory:** Linux is asked to end commands before the service. That makes crashes rarer, but it is no isolation. It can hit a healthy command, a command can switch it off for itself, and it doesn't help if the service itself needs too much.
- **Tested with short commands** of up to 10 seconds, on a Mac with Docker Desktop: six situations with a separate test service, and one of them also with this service. For commands that take hours there are only calculations. In the one that was tested with both, a healthy command of 2 seconds should have each result within 17 seconds. That is a target, no promise: a slower machine can miss it, and under load it once took 24 seconds. In this test, the service crashed 5 or 6 times with the protection, and about 40 times without it.

The details and the figures are in [DESIGN.md](DESIGN.md#crash-loops-q08).

## Access, health and metrics

- **Anyone who can reach the port can run commands in the container.** There is no login. The port is therefore only open on the machine itself (`127.0.0.1`, port 3000 or the one in `SCHEDULER_PORT`). **Commands run in the same container, so they can always reach it.** Run only commands you trust.
- **`/healthz`** says whether the service and its database work. It says nothing about your commands.
- **`/metrics`** has totals for Prometheus, for example how many attempts failed, how many runs wait for a place, and how old the oldest interrupted run is. A failed attempt can still succeed as a retry, and one that reached its time limit has a number of its own. The counters start at 0 with each start of the service and can miss a rare event. **The history is exact,** apart from [the number of skipped due times](#when-a-schedule-is-due) in one rare case. Which schedule is blocked, and why, is in `GET /schedules`.

## When a schedule is due

- **Interval:** whole seconds, counted from the creation. The first run comes one interval later.
- **Cron:** five fields with numbers, `*`, lists, ranges and steps, for example `*/15 8-17 * * 1-5`. Names such as `MON`, `@daily` and seconds are refused, and only one of the two day fields can be restricted. Sunday is 0 or 7. The time zone is `UTC` or a name with its area, such as `Europe/Berlin`. `EST`, `Etc/UTC` and offsets such as `+02:00` are refused.

**When the clocks change,** a fixed time such as `30 2 * * *` still runs once that day. If 02:30 doesn't exist, it runs at 03:00. Expressions with `*` or a step in minute or hour follow the clock: they skip the missing hour and run in both copies of a repeated one. So `0,30 2 * * *` and `*/30 2 * * *` are not the same on those days. One exception: if the missing hour ends at midnight, as in Nuuk, a fixed time in it has no run on that day.

## History and output

- **Skipped due times** are shown as a range with the first and the last one, the reason and their number, `dueTimes`. **`null` means "not known", not zero.** Usually the number follows soon, because long gaps are counted in the background. In a rare case it stays null for good, so don't wait for it: when the service is stopped while it counts a long gap and comes back with new time zone data. Then the number can also be wrong, by an amount without a fixed limit. The range and the reason are right in any case. `scheduler_skipped_due_times_total` contains only gaps that were counted.
- **The history is never deleted.** An hourly schedule needs roughly 3 MiB a year, one that runs every second roughly 9 GiB, plus the overhead and backups of PostgreSQL. **Watch the disk.** When it is full, nothing new starts until there is space again.
- **Output:** the last 8 KiB each of stdout and stderr, for the latest 100 completed attempts of a schedule, successful or not. The service says whether output was cut off, may be incomplete, is no longer kept or is unavailable, for example after a crash.
- **Don't print secrets.** Whoever can use the API can read the output.

## Export and import

```
curl http://127.0.0.1:3000/export -o schedules.json
curl -i --fail-with-body -X POST http://127.0.0.1:3000/import \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: move-2026-12-25' \
  --data-binary @schedules.json
```

- **Check that the import succeeded.** The answer has status 201 and the new IDs in `ids`, in the order of the file. 409 with `request_key_reused` means that you have used the key for another file, and nothing was imported. Take a new key for each file, and the same one only to repeat the same file.
- **The file can contain secrets.** The environment variables of your schedules are in it in plain text. Treat it like a password.
- **An import creates new schedules with new IDs, all paused.** Nothing runs until you resume each one. One mistake in the file, and nothing is imported. The file can have up to 1 MiB. **An export has no such limit.** If yours is larger, split its list of schedules into several files, each with the same `version`, and import each with its own key. The export writes out most defaults. If a single schedule is too large because of that, leave out the fields that have their default. A schedule whose own data come close to 1 MiB can't be imported at all, because the file needs some bytes more than its creation did. Create it again with `POST /schedules`.
- **Repeat or second copy:** if the answer gets lost, send the same file with the same key, and you get the original answer. With a new key or without one, every import creates another set of schedules.
- **Don't let original and copy run at the same time,** unless you want the work done twice. Their `SCHEDULER_IDEMPOTENCY_KEY` values differ, so no receiver can tell that they belong together.
- **Only definitions are in the file.** Programs, files in `/data`, working directories and settings of the service have to exist at the destination. History and unfinished work stay behind. Intervals count from the import.

**To move schedules to another environment for good**

1. **Pause** them at the source.
2. **Wait until nothing is unfinished.** Look at the newest `occurrence` in the history of each schedule, newer `skipped` ranges don't matter. A schedule without any occurrence has never run, and nothing of it is unfinished. The run is finished only if its `state` is `succeeded`, `failed`, `unknown` or `not_started`. Anything else is still owed or not saved yet: a running command, a run that waits for its first start, a retry, or an interrupted run.
3. **A paused schedule starts nothing,** so work that still waits doesn't finish by itself. Resume the schedule until it is done, pause it again and **repeat step 2,** because new work can have been accepted meanwhile. Or give the work up: the deletion in step 5 ends it.
4. **Export,** and import at the destination, that is with its address instead of `127.0.0.1:3000`. Only definitions move. **Go on only after status 201,** and note which new ID belongs to which schedule.
5. **Delete at the source, and wait for the answer.** A deletion doesn't end a command that is already running.
6. **Look once more at the history at the source,** which stays readable. The newest run has to be finished as in step 2. **That doesn't show yet that all its processes are gone,** because the service saves a result while it still removes leftover ones. Only one thing is certain: stop the source with `docker compose stop` and check with `docker compose ps --all` that its container has ended. If it has to go on for other schedules, wait some seconds and see that `blocked` in `GET /schedules/<id>` is `null`. A service that is held up can show that too late.
7. **Only then resume at the destination.** Due times in between are skipped.

## Pause, resume and delete

| Request | Once it is confirmed |
|---|---|
| Pause | No command of this schedule starts until someone resumes it. A running command may continue |
| Resume | Unfinished work continues first, then the next due time of the original rhythm. A retry keeps its planned time, and a start still needs a free place |
| Delete | No command of this schedule ever starts again. A running command may continue. The history stays readable |

- **Held work can start right after a resume,** even after a pause of several days. That is a run that was interrupted, a retry whose time has passed, or a run that was still waiting for its start. If you do not want it any more, delete the schedule.
- **Due times during a pause are skipped,** not caught up, up to and including the moment of the resume. The same applies to one that had passed before the pause without being accepted. If a nightly job is due at 02:00 and the schedule is paused from 01:58 to 02:08, it runs the next night. The history shows what was skipped and why.
- **No answer means that the outcome is unknown.** Send the same request again until it is confirmed. Reading the schedule is not enough, because an earlier request may still be in progress. Keep in mind that a repeated resume also undoes a pause that someone else has sent since.

## Stopping, updates and outages

- **The first installation needs an empty database,** which `docker compose up` creates by itself. A database made by a development version from before the first delivery isn't supported, because its history can be incomplete. The service refuses it with a message, changes nothing in it, and never deletes or resets data by itself. If you have such a database and still need its content, keep its volume and start the delivered version with a new one.
- **This is only about development versions.** Restarts, `docker compose down` followed by `up`, and a restart of the machine keep the volume with all schedules, the history and owed work. **Only `docker compose down --volumes` deletes them.**
- **`docker compose stop`, `restart` and `down`** give running commands 8 seconds to finish. Whatever takes longer is cut off. Every run without a saved result starts again after the next start, with the same `SCHEDULER_IDEMPOTENCY_KEY`, that of a paused schedule only after its resume, and that of a deleted one never. That isn't a failure and uses up no retry.
- **Before planned maintenance with long commands:** pause their schedules, wait until no run in the history has the state `running` or `ended_not_saved`, stop the service, start it again and resume. Due times during the pause are skipped.
- **When the database is away,** the service stays alive, lets running commands finish and starts nothing new. It saves the results as soon as the database is back. **If the service dies in that time, or right afterwards before a result is saved, that result is lost,** and the command runs again with the same key although it had finished. Each schedule goes on as soon as its own result is saved, not only when all are.
- **To replace an instance,** for example with a new version or on another machine: stop the old one, check with `docker compose ps --all` that its container has ended, and only then start the new one, after a change of the code with `docker compose up --build`. **Never the other way round.** If the old container can't be reached, end it or its machine first, because its commands may still be running.
- **Run only one instance per database.** A second one started by mistake waits 10 seconds and ends with a message. **Then stop it with `docker compose stop`,** because Docker starts it again and again, and it would take over as soon as the first one is gone. This is a protection against mistakes, not support for several instances: while the database restarts or a connection breaks, both can run commands at the same time. If the first one can't reach the database but the second one can, that lasts until its commands are finished.

## Retries

A schedule can ask for 0 to 5 retries. The default is 0, because a failed command may already have done part of its work.

A retry follows when the command ends with an exit code other than 0 or is ended by a signal. The first wait is 10 s, and each further one is twice as long: 10, 20, 40, 80, 160 s.

**Frequent schedules can skip runs while a retry waits.** The schedule stays busy until the command succeeds or the retries are used up. Due times that pass meanwhile do not start anything. Afterwards only the latest of them runs, and the others are shown as skipped. With 5 retries the waits alone add up to 310 s, plus the time the command takes each time and any further delay. A check that runs every minute should leave retries off.

**Retries are not a limit on starts.** If the service dies while a command runs, the command is started again afterwards. This is a recovery. It does not use up a retry and has no limit. For example, with 1 retry:

1. The command fails.
2. After 10 s it is retried, and the service is killed meanwhile.
3. After the restart it is started again, and it fails. There is no further retry.

That is three starts with one retry. All three have the same `SCHEDULER_IDEMPOTENCY_KEY`, so that the command, or whatever receives its effects, can recognize a repeat.

## Tests

They need Docker and Node.js 24 or newer.

| Command | What it does |
|---|---|
| `npm ci` | Installs what the other commands need |
| `npm run check` | Format, types and build |
| `npm run test:all` | All tests: units, the real service in containers, the kill test, and a check that the kill test notices deliberate defects |
| `npm run chaos -- --seconds 60 --seed 123` | Looks for failures that nobody thought of. Not part of `test:all` |

**Stop a running installation before `npm run test:all`.** The tests use their own containers, ports and volumes and change nothing of it. But Linux counts the processes of a user across all containers, so both would share these limits.

A fixed test that says `inconclusive` has not found an error. The machine was too slow for the situation that it wanted to check. It still counts as failed, because nothing was shown.

**One limit gives a warning instead of a failure.** While a schedule keeps crashing the service, the healthy one of 2 seconds should have each result within 17 seconds. A slow machine can miss that. The figures are always printed, on GitHub also in the summary of the job. The limit of 25 seconds, everything about correctness, and all other limits still fail the test.

**The chaos mode** kills the service, stops the database, and creates, pauses, resumes and deletes schedules, all at random. Then it checks the promises about execution against the files that only the commands write, and compares the definitions, states, histories and outputs that the API shows with the database. The seed repeats the choices, not the exact moments. What happened is kept in `test-evidence/`.

| Result | Exit code | Meaning |
|---|---|---|
| `PASS` | 0 | All rules held |
| `FAIL` | 1 | A rule was broken |
| `ERROR` | 2 | Docker, the program or the evidence did not work |
| `INCONCLUSIVE` | 3 | No broken rule was found, but something that has to happen did not, or could not be judged. On GitHub a warning, not a failure |

GitHub does the same on every push, see [ci.yml](.github/workflows/ci.yml). There, the parts run at the same time on machines of their own, and all of them run even if one fails, so that one run shows everything.

## What I did not finish

Every function that the assignment asks for is there. These limits remain:

- **A healthy command can starve while another one keeps crashing the service.** Only an operator can end that, see [above](#when-the-service-keeps-crashing).
- **One instance only.** If a second one takes over by mistake, commands of both can overlap for a while. Until the old one notices, normally after about 2 seconds, it can even still start a command, in rare cases one that has already succeeded. With only one, losing the lock unnoticed for a moment repeats nothing.
- **Long commands were never tested in a crash loop.** The tests use commands of up to 10 seconds, for hours there are only calculations.
- **There is no login, and nothing deletes old history.** Both were left out on purpose. Both would come first before several people use it.
- **Commands share memory, processor, disk and network.** One can slow down or harm the others.
- **Tested on one Mac with Docker Desktop, and on native Linux only by the [CI](.github/workflows/ci.yml) of this repository.** Not with rootless Docker, remapped users or SELinux.

The reasons are in [DESIGN.md](DESIGN.md#known-limits).

## Work of others

Older commits contain a small program for Linux with parts of the GNU C Library, which is under the GNU Lesser General Public License. It belonged to one experiment. The current version and the service don't contain it. [Notice, license, and how to get the source](docs/evidence/q08-crash-loop/measured/results/memory/glibc-notice/README.md).
