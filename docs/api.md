# API reference

The endpoints and the fields of a schedule are in the [README](../README.md#the-api). This page covers what a client needs beyond that.

- [Which requests are accepted](#which-requests-are-accepted)
- [History](#the-history) and [errors](#errors)
- [Creating a schedule safely](#creating-a-schedule-safely)
- [What a command can rely on](#what-a-command-can-rely-on)
- [When a schedule is due](#when-a-schedule-is-due)
- [Retries](#retries)
- [Pause, resume and delete](#pause-resume-and-delete)

## Which requests are accepted

There is no authentication. To make it harder for a website in a browser on the same machine to use the API, the service checks two headers before it does anything else with a request, on every path:

- **`Host`** has to be an IP address, `localhost`, `host.docker.internal` or `scheduler`, with any port. A client that uses another name, for example a domain of its own on a reverse proxy, gets 403 with `host_not_allowed`.
- **`Origin`** may be missing. If it is there, it has to be `http://` with the same host and port as `Host`, where no port means 80. Any other origin, also `null`, gets 403 with `origin_not_allowed`. Browsers send this header with requests that can change something, but not with every `GET`. `curl` and most other clients don't send it.

`Host` is checked first. If a header that is checked can't be read or is there twice, the answer is 400 with `invalid_request`. Some malformed requests are refused by Node.js before that, with 400 and no body. Headers of proxies, such as `X-Forwarded-Host`, are ignored.

**This is neither authentication nor complete protection in the browser.** Other programs can send any header, and a cross-site `GET` without `Origin` is still answered, although it changes nothing.

## The history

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

## Errors

**Errors** look like `{"error":{"code":"invalid_request","message":"...","field":"cron"}}`. Programs should use `code`, not the text.

| Status | `code` | Was a schedule changed? |
|---|---|---|
| 400, 413, 415 | `invalid_request` | No |
| 403 | `host_not_allowed`, `origin_not_allowed` ([why](#which-requests-are-accepted)) | No |
| 404 | `not_found` | No |
| 409 | `schedule_deleted`, `request_key_reused`, `no_user_number_left` | No |
| 503 | `starting`, `stopping`, `another_owner`, `ownership_uncertain` | No |
| 503 | `database_unavailable` | **Unknown.** A creation or an import can be repeated safely only [with the key of the first request](#creating-a-schedule-safely) and the same body, otherwise there can be two. Repeat a pause or a resume only if you [still want it](#pause-resume-and-delete) |
| 500 | `internal_error` | Unknown |

## Creating a schedule safely

If the answer to a creation gets lost, you don't know whether the schedule exists. Send a key of your own with every creation and import, 1 to 255 visible ASCII characters without spaces, and repeat the same request until an answer arrives:

```
curl -i -X POST http://127.0.0.1:3000/schedules \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: nightly-report-1' \
  --data-binary '{"command":"echo done","intervalSeconds":60}'
```

- **Same key, same body:** once the first request is saved, you get the original answer with the same ID and the header `Idempotency-Replayed: true`, and nothing is created or changed. That also holds after a restart, and if the schedule has been paused or deleted since. `GET /schedules/<id>` shows its current state.
- **Same key, other body:** 409, or 400 or 413 if the new body is not valid. **Only the exact bytes count.** Other spaces, another order of the fields or a new serialization of the same data are another body. So keep the body and send it again unchanged.
- A key for a creation and the same key for an import have nothing to do with each other. Keys never expire.
- **Without the header, every successful request creates new schedules:** a creation one, an import one for each definition. After a lost answer, a repeat can leave you with two schedules that both run your command, and their `SCHEDULER_IDEMPOTENCY_KEY` values differ. Look at the list of schedules before you repeat such a request. **That is no proof:** the lost one may still be on its way.

This header protects your request to the service. `SCHEDULER_IDEMPOTENCY_KEY` protects what your command does, but only if the command, or whatever receives its effects, uses it.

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

## When a schedule is due

- **Interval:** whole seconds, counted from the creation. The first run comes one interval later.
- **Cron:** five fields with numbers, `*`, lists, ranges and steps, for example `*/15 8-17 * * 1-5`. Names such as `MON`, `@daily` and seconds are refused, and only one of the two day fields can be restricted. Sunday is 0 or 7. The time zone is `UTC` or a name with its area, such as `Europe/Berlin`. `EST`, `Etc/UTC` and offsets such as `+02:00` are refused.

**When the clocks change,** a fixed time such as `30 2 * * *` still runs once that day. If 02:30 doesn't exist, it runs at 03:00. Expressions with `*` or a step in minute or hour follow the clock: they skip the missing hour and run in both copies of a repeated one. So `0,30 2 * * *` and `*/30 2 * * *` are not the same on those days. One exception: if the missing hour ends at midnight, as in Nuuk, a fixed time in it has no run on that day.

## Retries

A schedule can ask for 0 to 5 retries. The default is 0, because a failed command may already have done part of its work.

A retry follows when the command ends with an exit code other than 0 or is ended by a signal. The first wait is 10 s, and each further one is twice as long: 10, 20, 40, 80, 160 s.

**Frequent schedules can skip runs while a retry waits.** The schedule stays busy until the command succeeds or the retries are used up. Due times that pass meanwhile do not start anything. Afterwards only the latest of them runs, and the others are shown as skipped. With 5 retries the waits alone add up to 310 s, plus the time the command takes each time and any further delay. A check that runs every minute should leave retries off.

**Retries are not a limit on starts.** If the service dies while a command runs, the command is started again afterwards. This is a recovery. It does not use up a retry and has no limit. For example, with 1 retry:

1. The command fails.
2. After 10 s it is retried, and the service is killed meanwhile.
3. After the restart it is started again, and it fails. There is no further retry.

That is three starts with one retry. All three have the same `SCHEDULER_IDEMPOTENCY_KEY`, so that the command, or whatever receives its effects, can recognize a repeat.

## Pause, resume and delete

| Request | Once it is confirmed |
|---|---|
| Pause | No command of this schedule starts until someone resumes it. A running command may continue |
| Resume | Unfinished work continues first, then the next due time of the original rhythm. A retry keeps its planned time, and a start still needs a free place |
| Delete | No command of this schedule ever starts again. A running command may continue. The history stays readable |

- **Held work can start right after a resume,** even after a pause of several days. That is a run that was interrupted, a retry whose time has passed, or a run that was still waiting for its start. If you do not want it any more, delete the schedule.
- **Due times during a pause are skipped,** not caught up, up to and including the moment of the resume. The same applies to one that had passed before the pause without being accepted. If a nightly job is due at 02:00 and the schedule is paused from 01:58 to 02:08, it runs the next night. The history shows what was skipped and why.
- **No answer means that the outcome is unknown.** Send the same request again until it is confirmed. Reading the schedule is not enough, because an earlier request may still be in progress. Keep in mind that a repeated resume also undoes a pause that someone else has sent since.
