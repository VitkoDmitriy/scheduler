# Scheduler

Register a command and when it should run. The service runs it and keeps a record of every run.

**Status:** design phase, there is no code yet. This file describes what callers can rely on, as far as it is decided. The reasons are in [DESIGN.md](DESIGN.md), the terms in [GLOSSARY.md](GLOSSARY.md).

## What a command can rely on

A command runs in a shell, as its own operating system user without special rights. It receives:

| Variable | Example |
|---|---|
| `SCHEDULER_DUE_TIME` | `2026-12-24T11:00:00.000Z` |
| `SCHEDULER_IDEMPOTENCY_KEY` | `<schedule id>/2026-12-24T11:00:00.000Z` |

- **Use the due time, not the clock.** A command can start much later than planned, after downtime, a pause or when all places are taken. The due time stays the same for every attempt, so a report for 11:00 covers the right hour even at 13:10. If the work is no longer useful, the command can end with exit code 0.
- **Time limit:** 1 hour, or 1 second to 24 hours if the schedule says so. After that the command is killed at once, without a warning. It can leave half-done work behind. This counts as a failure.
- **Background processes are ended when the command ends.** If the service cannot confirm that all are gone, it shows the schedule as blocked and does not start its next run.
- **Up to 8 commands run at the same time,** and one can have up to 512 processes and threads. The operator can change both.

## Pause, resume and delete

| Request | Once it is confirmed |
|---|---|
| Pause | No command of this schedule starts until someone resumes it. A running command may continue |
| Resume | Unfinished work continues first, then the next due time of the original rhythm |
| Delete | No command of this schedule ever starts again. A running command may continue. The history stays readable |

- **Held work can start right after a resume,** even after a pause of several days. That is a run that was interrupted, a retry whose time has passed, or a run that was still waiting for its start. If you do not want it any more, delete the schedule.
- **Due times during a pause are skipped,** not caught up. If a nightly job is due at 02:00 and the schedule is paused from 01:58 to 02:08, it runs the next night. The history shows what was skipped and why.
- **No answer means that the outcome is unknown.** Send the same request again until it is confirmed. Reading the schedule is not enough, because an earlier request may still be in progress. Keep in mind that a repeated resume also undoes a pause that someone else has sent since.

## Retries

A schedule can ask for 0 to 5 retries. The default is 0, because a failed command may already have done part of its work.

A retry follows when the command ends with an exit code other than 0 or is ended by a signal. The first wait is 10 s, and each further one is twice as long: 10, 20, 40, 80, 160 s.

**Frequent schedules can skip runs while a retry waits.** The schedule stays busy until the command succeeds or the retries are used up. Due times that pass meanwhile do not start anything. Afterwards only the latest of them runs, and the others are shown as skipped. With 5 retries the waits alone add up to 310 s, plus the time the command takes each time and any further delay. A check that runs every minute should leave retries off.

**Retries are not a limit on starts.** If the service dies while a command runs, the command is started again afterwards. This is a recovery. It does not use up a retry and has no limit. For example, with 1 retry:

1. The command fails.
2. After 10 s it is retried, and the service is killed meanwhile.
3. After the restart it is started again, and it fails. There is no further retry.

That is three starts with one retry. All three have the same `SCHEDULER_IDEMPOTENCY_KEY`, so that the command, or whatever receives its effects, can recognize a repeat.

## When the service keeps crashing

A command can bring down the whole service, for example by using up the memory. The interrupted work is repeated after the restart, so this can happen again and again. The service then makes schedules that were interrupted repeatedly wait longer and longer. **Once the crashes stop, everything that is owed runs by itself.** You don't have to do anything for that.

**Step in if a run stays unfinished and is interrupted again and again.** As long as the crashes go on, even a healthy command can be interrupted forever.

1. **Look who waits.** `GET /schedules` shows `isSuspect: true` for schedules that were interrupted repeatedly, so that they wait and take turns. **It doesn't mean that they are the cause.** `interruptions` is the number of interrupted attempts. It goes back to 0 after a run that succeeds at its first attempt. `waitsAfterInterruptions` is `null` if the schedule doesn't wait because of them. Otherwise it is an object: its `until` is the end of the wait, or `null` while another suspect has its turn. That turn includes its start and the saving of its result, not only the time in which its command runs. The `dueAt` of an unfinished run in the history says how old it is. If that is more than twice your longest time limit, don't wait any longer.
2. **Find the likely ones.** Begin with those that have `isSuspect: true`, and compare in `GET /schedules/<id>/history` when their attempts with the state `interrupted` started. The history can't always show who ran at the same time: an interrupted attempt has no end, and its command may not even have been launched. One that was interrupted every time *may* be the cause. **It can just as well be a victim:** a healthy command that takes long is also running at every crash. Look at the log of the service, and at what Docker has noticed about its container in the last hour. The word `oom` means that the memory ran out. Docker keeps only its newest events, so look soon:

   ```sh
   docker events --since 1h --until 0s --filter "container=$(docker compose ps --all --quiet scheduler)"
   ```
3. **Pause all that are likely,** with `POST /schedules/<id>/pause`. Leave the healthy command active. **A pause counts only after the answer with status 200.** If the service crashes before that, send it again. A command that is already running goes on to its end.
4. **Let the healthy command finish.** Look in its history for the result. In our calculations, this took at most about twice the longest time limit. If the service crashes again meanwhile, pause the next likely one.
5. **Repair the cause, and resume one schedule at a time,** with `POST /schedules/<id>/resume`, best while no long command is running. A resume ends only the wait after interruptions. The run still needs a free place, and a planned retry keeps its time. If it still brings the service down, it interrupts everyone who is running. Check first that repeating its work does no harm.

If you paused a healthy schedule by mistake, nothing that was owed is lost. It goes on after the resume with the same key. Only the due times during the pause are skipped.

**What the protection can't do**

- **A healthy command can starve** while the crashes go on, even next to a single crashing schedule, and even a short one. Nobody knows how often that happens in practice.
- **The service doesn't know who caused a crash.** "Waits after interruptions" is no accusation.
- **It can take a while.** Other schedules can be late by some seconds after each crash. A schedule that was interrupted repeatedly can wait as long as its trouble has lasted, up to the longest time limit of your schedules, and longer if several keep crashing the service. A pause and a resume end the wait.
- **Out of memory:** Linux is asked to end commands before the service. That makes crashes rarer, but it is no isolation. It can hit a healthy command, a command can switch it off for itself, and it doesn't help if the service itself needs too much.
- **Tested with short commands** of up to 10 seconds, on a Mac with Docker Desktop, with a separate test service. For commands that take hours there are only calculations. In one of them, a healthy command of 2 seconds should have each result within 17 seconds. That is a target, no promise: a slower machine can miss it, and under load it once took 24 seconds. In this test, the service crashed 5 or 6 times with the protection, and 40 or 41 times without it.

The details and the figures are in [DESIGN.md](DESIGN.md#crash-loops-q08).

## Tests

They need Docker and Node.js 24 or newer.

| Command | What it does |
|---|---|
| `npm ci` | Installs what the other two need |
| `npm run check` | Format, types and build |
| `npm run test:all` | All tests: units, the real service in containers, the kill test, and a check that the kill test notices deliberate defects |

**Stop a running installation before `npm run test:all`.** The tests use their own containers, ports and volumes and change nothing of it. But Linux counts the processes of a user across all containers, so both would share these limits.

A test that says `inconclusive` has not found an error. The machine was too slow for the situation that it wanted to check. It still counts as failed, because nothing was shown.

**One limit gives a warning instead of a failure.** While a schedule keeps crashing the service, the healthy one of 2 seconds should have each result within 17 seconds. A slow machine can miss that. The figures are always printed, on GitHub also in the summary of the job. The limit of 25 seconds, everything about correctness, and all other limits still fail the test.

GitHub does the same on every push, see [ci.yml](.github/workflows/ci.yml). There, the parts run at the same time on machines of their own, and all of them run even if one fails, so that one run shows everything.
