# Scheduler

Register a command and when it should run. The service runs it and keeps a record of every run.

**Status:** design phase, there is no code yet. This file describes what callers can rely on, as far as it is decided. The reasons are in [DESIGN.md](DESIGN.md), the terms in [GLOSSARY.md](GLOSSARY.md).

## Pause, resume and delete

| Request | Once it is confirmed |
|---|---|
| Pause | No command of this schedule starts until someone resumes it. A running command may continue |
| Resume | Unfinished work continues first, then the next due time of the original rhythm |
| Delete | No command of this schedule ever starts again. A running command may continue. The history stays readable |

- **Held work can start right after a resume,** even after a pause of several days. That is a run that was interrupted, or a retry whose time has passed. If you do not want it any more, delete the schedule.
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
