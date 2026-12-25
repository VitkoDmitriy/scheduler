# Q10 Independent Position (Before Reading `q10-v1.md` or `review-archive/q10/`)

Written: 2026-12-25T15:48:16Z by `architect-audit`.

## 1. What is recorded about a run
- **Occurrence (accepted work, Q02/Q03-R2):** `id`, `schedule_id`, `due_time` (UTC), `idempotency_key`, `accepted_at`, `status` (`waiting`, `running`, `succeeded`, `failed`, `not_started`, `unknown`, `cancelled_by_delete`), `next_retry_at` (Q04), `completed_at`.
- **Attempt (every attempt stays visible, Q02/Q04):** `id`, `occurrence_id`, `attempt_number`, `kind` (`first`, `recovery`, `retry`), `started_at` (committed before launch), `ended_at` (null while running or after crash), `status` (`running`, `succeeded`, `failed`, `interrupted`, `not_started`), plus separate Q07 end facts: `timeout_ms`, `duration_ms` (null if interrupted), `timeout_reached`, `kill_sent`, `exit_code`, `exit_signal`, `launch_error`, `oom_observed` (only on container `memory.events` `oom_kill` delta), and captured output fields (`stdout_text`, `stderr_text`, `stdout_bytes`, `stderr_bytes`, `stdout_truncated`, `stderr_truncated`, `output_incomplete`).
- **Skipped gaps (Q03/Q04/Q05):** one entry per gap (`schedule_id`, `from_due_time`, `to_due_time`, `skipped_count` nullable while computing, `rule`, `circumstance`, `recorded_at`).
- **Deleted schedules (Q05):** soft-deleted (`deleted_at`), keeping occurrences, attempts, and skip gaps readable.
- **Transient wait states:** waiting for place, blocked cleanup (`blocked_since`), commit-in-doubt, and protective delay are reported in schedule/occurrence status without creating fake attempts.

## 2. How much output is kept
- **Capture stdout and stderr separately** so a noisy stdout cannot hide the stderr error line.
- **Fixed-size tail ring buffer per stream:** e.g., **32 KiB stdout + 32 KiB stderr (64 KiB max per attempt)**, continuously drained from the pipes so a 64 MiB command never stalls on a full pipe and never grows service heap.
- **Metadata:** record exact `stdout_bytes`, `stderr_bytes`, and `*_truncated` flags.
- **PostgreSQL safety:** strip NUL (`\x00`) bytes and replace invalid/split UTF-8 byte sequences with U+FFFD so binary output never fails result persistence.

## 3. Retention (for how long)
- **Never prune unfinished occurrences** or any of their failed/interrupted attempts (Q04).
- **Default retention:** keep completed occurrences, attempts, and skip gaps (including for soft-deleted schedules) for **30 days** (configurable), with a **per-schedule safety cap** (e.g., latest 1,000 completed occurrences, or nulling large `stdout_text`/`stderr_text` bodies earlier than metadata, e.g., after 7 days / 100 attempts) so a fast schedule cannot fill disk.
- **Pruning:** simple periodic small-batch `DELETE` inside the service, never holding schedule locks during cleanup.

## 4. Saving the result when a leftover process keeps output open (Q07)
- On `child.on('exit')`, **start Q07 UID cleanup immediately** (never wait for stream `close` before starting cleanup).
- Simultaneously wait for both `stdout` and `stderr` `end` events with a **hard 100 ms cap**.
- If both streams end within 100 ms (normal draining of kernel pipe buffer, or cleanup killing a leftover holder), save the result right away with complete output.
- If the 100 ms cap expires with a stream still open, destroy/detach the stream, **save the result immediately**, and set `output_incomplete = true` so a surviving process can never delay persistence by more than 100 ms.
