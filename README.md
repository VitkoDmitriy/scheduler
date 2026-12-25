# Scheduler

Register a command and when it should run. The service runs it and keeps a record of every run.

**Status:** under construction on the branch `implementation`. This file describes what callers can rely on, as far as it is decided. Not everything exists yet. The reasons are in [DESIGN.md](DESIGN.md), the terms in [GLOSSARY.md](GLOSSARY.md).

## What a command can rely on

A command runs in a shell, as its own operating system user without special rights. It receives:

| Variable | Example |
|---|---|
| `SCHEDULER_DUE_TIME` | `2026-12-24T11:00:00.000Z` |
| `SCHEDULER_IDEMPOTENCY_KEY` | `<schedule id>/2026-12-24T11:00:00.000Z` |

- **Use the due time, not the clock.** A command can start much later than planned, after downtime, a pause or when all places are taken. The due time stays the same for every attempt, so a report for 11:00 covers the right hour even at 13:10. If the work is no longer useful, the command can end with exit code 0.
- **Time limit:** 1 hour, or 1 second to 24 hours if the schedule says so. After that the command is killed at once, without a warning. It can leave half-done work behind. This counts as a failure.
- **Background processes are ended when the command ends.** If the service cannot confirm that all are gone, it shows the schedule as blocked and does not start its next run.
- **Working directory:** `/data`, a folder that all schedules share, or an absolute path of your choice. A folder that only the user of the schedule may enter doesn't work, because the service enters it first.
- **Up to 8 commands run at the same time,** and one can have up to 512 processes and threads. The operator can change both.

## When a schedule is due

- **Interval:** whole seconds, counted from the creation. The first run comes one interval later.
- **Cron:** five fields with numbers, `*`, lists, ranges and steps, for example `*/15 8-17 * * 1-5`. Names such as `MON`, `@daily` and seconds are refused, and only one of the two day fields can be restricted. The time zone is `UTC` or a name such as `Europe/Berlin`.

**When the clocks change,** a fixed time such as `30 2 * * *` still runs once that day. If 02:30 doesn't exist, it runs at 03:00. Expressions with `*` or a step in minute or hour follow the clock: they skip the missing hour and run in both copies of a repeated one. So `0,30 2 * * *` and `*/30 2 * * *` are not the same on those days. One exception: if the missing hour ends at midnight, as in Nuuk, a fixed time in it has no run on that day.

## History and output

- **The history is never deleted.** An hourly schedule needs roughly 3 MiB a year, one that runs every second roughly 9 GiB, plus the overhead and backups of PostgreSQL. **Watch the disk.** When it is full, nothing new starts until there is space again.
- **Output:** the last 8 KiB each of stdout and stderr, for the latest 100 completed runs of a schedule. The service says whether output was cut off, may be incomplete, is no longer kept or is unavailable, for example after a crash.
- **Don't print secrets.** Whoever can use the API can read the output.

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
