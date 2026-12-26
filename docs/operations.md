# Operations

For whoever runs the service. How to start it is in the [README](../README.md#quick-start), what a client needs is in the [API reference](api.md).

- [When the service keeps crashing](#when-the-service-keeps-crashing)
- [Stopping, updates and outages](#stopping-updates-and-outages)
- [Export and import](#export-and-import)
- [Access, health and metrics](#access-health-and-metrics)
- [History and output](#history-and-output)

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

The details and the figures are in [DESIGN.md](../DESIGN.md#crash-loops-q08).

## Stopping, updates and outages

- **The first installation needs an empty database,** which `docker compose up` creates by itself. A database made by a development version from before the first delivery isn't supported, because its history can be incomplete. The service refuses it with a message, changes nothing in it, and never deletes or resets data by itself. If you have such a database and still need its content, keep its volume and start the delivered version with a new one.
- **This is only about development versions.** Restarts, `docker compose down` followed by `up`, and a restart of the machine keep the volume with all schedules, the history and owed work. **Only `docker compose down --volumes` deletes them.**
- **`docker compose stop`, `restart` and `down`** give running commands 8 seconds to finish. Whatever takes longer is cut off. Every run without a saved result starts again after the next start, with the same `SCHEDULER_IDEMPOTENCY_KEY`, that of a paused schedule only after its resume, and that of a deleted one never. That isn't a failure and uses up no retry.
- **Before planned maintenance with long commands:** pause their schedules, wait until no run in the history has the state `running` or `ended_not_saved`, stop the service, start it again and resume. Due times during the pause are skipped.
- **When the database is unavailable,** the service stays alive, lets running commands finish and starts nothing new once it has noticed that its connection is lost. It saves the results as soon as the database is back. **If the service dies in that time, or right afterwards before a result is saved, that result is lost,** and the command runs again with the same key although it had finished. Each schedule goes on as soon as its own result is saved, not only when all are.
- **To replace an instance,** for example with a new version or on another machine: stop the old one, check with `docker compose ps --all` that its container has ended, and only then start the new one, after a change of the code with `docker compose up --build`. **Never the other way round.** If the old container can't be reached, end it or its machine first, because its commands may still be running.
- **Run only one instance per database.** A second one started by mistake waits 10 seconds and ends with a message. **Then stop it with `docker compose stop`,** because Docker starts it again and again, and it would take over as soon as the first one is gone. This is a protection against mistakes, not support for several instances: while the database restarts or a connection breaks, both can run commands at the same time. If the first one can't reach the database but the second one can, that lasts until its commands are finished.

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

## Access, health and metrics

- **Anyone who can reach the port can run commands in the container.** Authentication is not implemented. The port is therefore only open on the machine itself (`127.0.0.1`, port 3000 or the one in `SCHEDULER_PORT`). **Commands run in the same container, so they can always reach it.** Run only commands you trust.
- **Requests with a foreign `Host` or `Origin` are refused** ([rules](api.md#which-requests-are-accepted)). That is neither authentication nor complete protection in the browser. If a client of yours gets 403 with `host_not_allowed`, use an IP address or `localhost`, and from another container of the same Compose project `scheduler`. **A reverse proxy that replaces `Host` takes this protection away,** unless it checks its own public `Host` and `Origin` first. Replacing `Host` alone also doesn't make a public `Origin` match.
- **Commands can reach the database** and can log in with the credentials in `compose.yaml`, with all rights. So a command could change the history on purpose. All guarantees assume that none does.
- **`/healthz`** says whether the service and its database work. It says nothing about your commands.
- **`/metrics`** has totals for Prometheus, for example how many attempts failed, how many runs wait for a place, and how old the oldest interrupted run is. A failed attempt can still succeed as a retry, and one that reached its time limit has a number of its own. The counters start at 0 with each start of the service and can miss a rare event. **The history is exact,** apart from [the number of skipped due times](#history-and-output) in one rare case. Which schedule is blocked, and why, is in `GET /schedules`.

## History and output

- **Skipped due times** are shown as a range with the first and the last one, the reason and their number, `dueTimes`. **`null` means "not known", not zero.** Usually the number follows soon, because long gaps are counted in the background. In a rare case it stays null for good, so don't wait for it: when the service is stopped while it counts a long gap and comes back with new time zone data. Then the number can also be wrong, by an amount without a fixed limit. The range and the reason are right in any case. `scheduler_skipped_due_times_total` contains only gaps that were counted.
- **The history is never deleted.** An hourly schedule needs roughly 3 MiB a year, one that runs every second roughly 9 GiB, plus the overhead and backups of PostgreSQL. **Watch the disk.** When it is full, nothing new starts until there is space again.
- **Output:** the last 8 KiB each of stdout and stderr, for the latest 100 completed attempts of a schedule, successful or not. The service says whether output was cut off, may be incomplete, is no longer kept or is unavailable, for example after a crash.
- **Don't print secrets.** Whoever can use the API can read the output.
