# Q08 Shutdown, Database Outage & Second Instance — Independent Position (Before Reading `q08s-v1.md`)

Written: 2026-12-25T17:35:30Z by `architect-audit`.

## 1. On `SIGTERM` (graceful shutdown / deploy / `docker compose restart`)
- Immediately stop accepting/launching new attempts and stop accepting new HTTP mutating requests (or let in-flight HTTP requests finish briefly while rejecting new launches).
- Give running commands a short bounded drain window (e.g., ~7–8 s inside Docker's default 10 s `SIGTERM` -> `SIGKILL` grace period) so short commands finish, clean up, and durably save their results cleanly.
- If any command is still running when the drain budget expires: **do NOT record it as a command failure** (Q04 explicitly requires: *"a command that the service itself ends at shutdown is not a failure of the command"*!). Instead, either exit so PID-namespace death ends all commands (and next startup marks them `interrupted` -> Q02 recovery without consuming a Q04 retry!), OR kill them via Q07 cleanup and leave/mark them `interrupted` (NOT `failed`), then close DB pool and exit `0` before Docker's 10 s `SIGKILL`.
- Flush any already-known command results in memory to PostgreSQL within the drain budget before exiting; if the DB is unreachable during shutdown, exit cleanly before Docker's `SIGKILL` — next startup treats unsaved attempts as `interrupted` (at-least-once per Q02).

## 2. While the database is away (DB outage / Compose restart)
- **At startup:** wait and retry connecting to PostgreSQL with bounded backoff instead of crashing out on startup (so `docker compose restart` where app starts before Postgres succeeds cleanly).
- **While running:**
  - `/healthz` reports `503` (DB unreachable within ~1 s) without crashing the service.
  - No new due times are accepted and no new attempts are launched (lock-first cannot confirm anything).
  - Already-running commands continue to run; when they exit, **Q07 cleanup runs immediately without waiting for PostgreSQL** (Q07), and the known result is kept in memory (at most 1 per schedule, bounded output <= 16 KiB per Q10) and retried idempotently until PostgreSQL returns (Q04: never repeat a command whose result the living service already knows!).
  - Any in-flight DB transaction obeys bounded lock/statement/transaction timeouts so no schedule stays blocked once PostgreSQL returns.
  - Once PostgreSQL returns: unsaved results commit, normal scheduling resumes (accepting latest due time and visibly recording skipped gap per Q03).

## 3. Second container on the same database
- The brief explicitly states a single scheduler instance may be assumed (Q01/Q04).
- **Options:**
  - *Doing nothing:* cheapest (zero code, zero new failure mode), relies on operator / Compose single-instance deployment; an accidental second container breaks Q04's single-instance lock-first assumption (and could launch duplicate attempts or misclassify the first container's live running attempts as `interrupted`!).
  - *Dedicated PostgreSQL session advisory lock (`pg_try_advisory_lock`) at startup:* cheap (~15 lines, 0 extra infrastructure), catches an accidental second container cleanly on the same DB. **Key risk:** if the first container is `SIGKILL`ed or its network drops abruptly, PostgreSQL may keep the dead TCP session (and its advisory lock!) open until TCP keepalives expire (potentially minutes if default Linux keepalive is 7200 s!), blocking the restarted service from starting unless short PostgreSQL/socket TCP keepalives are configured or the lock is retried/checked carefully!
  - *Volume file lock (`flock` on `/data/.lock`):* works even when DB is down and releases instantly when the container dies on the same host/volume, **but** fails to catch a second container pointing at the same DB with a *different* `/data` volume (and behaves unreliably on macOS bind mounts, as seen in Q02).
- **Preference before reading:** Either **startup-only advisory lock with explicit short TCP keepalive / retry (or refusing cleanly after a short check)** OR **explicit single-instance assumption with zero protocol complexity** if advisory-lock stale-session recovery introduces more failure modes than it solves. Never build a full leader-election / lease-renewal protocol (would hit Q06 reopen trigger!).
