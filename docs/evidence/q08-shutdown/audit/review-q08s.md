# Review of `q08s-v1.md` (Shutdown, Database Outage, Time Limits, Second Instance)

- **Reviewer:** `architect-audit`
- **Message:** `Q08-architect-audit-31` (Reply to `Q08-architect-71`)
- **Pre-reading position:** `position-before-reading.md` (`sha256` in `position.sha256`, written before opening `q08s-v1.md`)
- **Tested commit:** `5570a36` (branch `implementation`, exported to `src-5570a36/`)
- **Live results:** `live-results.json` (run via `turn.py shared`, 2 runs total: `architect-audit-sd-build` + `architect-audit-sd-live`)
- **Verdict on `q08s-v1.md`:** **approve with corrections**

---

## 1. Failure Sequences (Loss, Duplicate Start, or False Status)

### 1.1 The 8 s shutdown wait (`q08s-v1` #1)
1. **"When nothing runs any more, the service ends at once" repeats finished work.** When the last running command fires `exit`, nothing is running, yet Q10's output drain (up to `100 ms`) and `saveResult` have not finished. Exiting as soon as no command runs drops the unsaved result in memory; the next start marks the completed attempt `interrupted` and starts it a second time. **Correction:** Wait until no command is running **and** all known results have been saved (or the shutdown deadline expires).
2. **8 s for commands + saving/closing exceeds Compose's 10 s `stop_grace_period`.** If a command exits at `t = 7.5 s` and `saveResult` encounters a slow DB (`transaction_timeout = 5 s`, client `query_timeout = 10 s`), `7.5 s + 5 s > 10 s` and Docker sends `SIGKILL` before clean exit. **Correction:** Define `8 s` as the **total** shutdown ceiling (covering command exit, output drain, saving results, and closing), leaving 2 s margin before Docker's 10 s `SIGKILL` (or raise `stop_grace_period` to 15 s).
3. **False `failed` / consumed retry if shutdown ends commands while the result handler is still active.** At `t = 8 s`, the service must exit immediately (e.g. `process.exit(0)`) without killing commands itself and without saving any further exits, so PID-namespace teardown kills remaining commands atomically. Otherwise a killed command's `exit` handler could race and save `result = 'failed'`, consuming a Q04 retry.
4. **Launch between `acceptAndStart` commit and `startCommand` spawn (`engine.ts:127-130`).** If `SIGTERM` arrives after `acceptAndStart` commits but before `startCommand` spawns, failing to check the shutdown flag right before `startCommand` launches a new command *after* `SIGTERM`. Checking it before `startCommand` prevents the launch (the committed attempt is recovered as `interrupted` on restart, which is valid under Q02).

### 1.2 A result in memory during a database outage (`q08s-v1` #2)
- While a single instance stays alive, holding `{ end }` in memory (`engine.ts:105`, `#saveUntilItWorks`) and cleaning up independently (`engine.ts:107`) works as designed (verified live in Exp 2).
- **Clarify HTTP behavior:** `q08s-v1` #2 says "Requests get 503." That covers both reads (`GET /schedules`, `/history`) and writes, plus `/healthz` (503). Clarify that `/metrics` still answers (reporting DB unreachable per Q11).
- **Fatal interaction with #4 (see 1.4):** If a second instance acquires the advisory lock when PostgreSQL returns before instance 1 reconnects, instance 2's `recordInterruptions()` marks instance 1's finished-in-memory attempt as `interrupted` and starts a **duplicate execution of a known result** (violating Q04), while instance 1's `saveResult` (`where result is null`) silently discards the real result.

### 1.3 A pause or deletion whose answer is lost (`q08s-v1` #1, #2, #3 + Q05)
- **False "nothing changed" on `SIGTERM`:** `q08s-v1` #1 says *"From this moment nothing new is accepted, started or changed, requests for changes get 503."* If a `POST /pause` or `DELETE` already started its PostgreSQL transaction before `SIGTERM` arrived, answering `503` with a "shutting down, nothing changed" message would **lie**: the transaction may commit. Only requests rejected *before* touching PostgreSQL may claim nothing changed; in-flight mutations must either complete or answer "unknown whether it was saved" (as `src/http/errors.ts:43-44` does for `DatabaseUnavailable`).
- **Pause/delete lost answer during DB timeout:** Lock-first (`runs.ts` + `lockSchedule`) prevents a launch while the transaction holds the row lock (`500 ms` `lock_timeout` -> retry, never launches on timeout) and after commit sees `paused`/`deleted`. In `5570a36`, `schedule-routes.ts:183` already shows `start_not_confirmed` whenever `launchedAt === null` (even during a normal 2 ms transaction) and has **no** "waiting for the outcome of an earlier change" status after 1 s as required by `q08s-v1` #3 / Q04.

### 1.4 The lock on its own connection (`q08s-v1` #4)
- **Standby retry loop causes live overlap on any DB restart — worse than `q08s-v1` admits.** `q08s-v1` claims the gap exists only if *"a second instance starts exactly while the database is away."* False: because #4 keeps a second instance **alive and polling** for the advisory lock, a second container started *hours earlier* while the DB was healthy will race instance 1 on **any later `docker compose restart db` or brief connection drop**. If instance 2 wins the lock while instance 1 carries on running commands (`q08s-v1` #4: *"If the connection is lost, the running service carries on"*), instance 2 runs `recordInterruptions()` and launches **overlapping duplicate commands** (violating Q02 Promise 5) and repeats known unsaved results (violating Q04).
- **Separate lock connection provides zero fencing on pool queries.** If the idle lock connection drops (e.g., `pg_terminate_backend` or silent network glitch) while pool connections stay alive, Node's `pg` client (`keepAlive: true` without explicit `keepAliveInitialDelayMillis`) may not detect the half-open TCP socket for hours, allowing instance 1's pool to keep writing while instance 2 holds the lock.
- **Stale session after silent disconnect blocks restart for up to 2 hours.** Tested live (Exp 3b): `postgres:17-alpine` ships with `tcp_keepalives_idle=0s` (Linux default 7200 s). On local `SIGKILL` the lock clears in `150.0 ms` (kernel TCP `FIN`/`RST`), but on `docker network disconnect` (silent peer loss) the advisory lock remained granted after 6 s and until OS keepalive fires.

---

## 2. Is Number 4 (Second Instance) Worth Its Cost?

| Option | Catches | Breaks / Risks | Cost |
|---|---|---|---|
| **`q08s-v1` #4** (advisory lock + standby retry loop + carry on during outage) | Second container started while DB is healthy | **Worse than refusing once:** standby container steals lock on any DB restart/drop -> overlap + false `interrupted`; no query fencing; stale session blocks restart after silent disconnect; hardening it into leases/fencing hits Q06 reopen trigger | Medium + high failure-mode risk |
| **(a) Do nothing** | Nothing (Exp 3a confirms instant overlap + discarded real result on `5570a36`) | Nothing on crashes or outages; matches brief ("Assume one instance") and Q02/Q04 assumptions | Zero |
| **(b) Refuse startup ONCE (exit non-zero if `pg_try_advisory_lock` fails, no standby loop)** | Accidental `docker compose run scheduler` or duplicate start while DB is up — fails fast & loudly | Still has gap if second container starts *during* a DB outage; blocked on silent disconnect unless PostgreSQL `tcp_keepalives_idle` is lowered (local `SIGKILL` clears in `150 ms` per Exp 3b) | Low (~25 lines, no extra infra) |
| **(c) File lock (`flock`) in a shared volume** | Second container sharing the same volume **even during a DB outage**; instant release on `SIGKILL` | Needs a dedicated private volume commands cannot touch (extra infra); misses a second container pointed at the same DB with a different volume; fragile on macOS bind mounts (Q02) | Extra volume + misses separate-volume duplicates |

**Recommendation for #4:** **Replace #4's standby retry loop with (b) — refuse startup once (exit non-zero) if `pg_try_advisory_lock` fails**, plus short PostgreSQL TCP keepalives (`tcp_keepalives_idle=5`, `tcp_keepalives_interval=1`, `tcp_keepalives_count=3`) in `compose.yaml` and exit if re-acquiring the lock after a disconnect fails. Document it honestly as a **best-effort operator guard** (not a split-brain proof across DB outages). If even that stale-session/outage caveat is unwanted, **(a) do nothing** is strictly safer than `q08s-v1` #4's standby loop. Do **not** build a lease/fencing protocol (would reopen Q06).

---

## 3. What Can Be Left Out Without Weakening an Approved Guarantee?

1. **Part 4 (second-instance guard):** Fully optional — Q01, Q02, and Q04 already assume one instance.
2. **Part 1's 8 s graceful drain on `SIGTERM`:** Optional for guarantees — Q02 at-least-once already holds on abrupt kill (verified live on `5570a36` in Exp 1). Still worth keeping (with Section 1.1 fixes) to avoid repeating short commands on planned restarts.
3. **Cannot be left out:** Part 2 (survive DB outage, Q07 cleanup independent of DB, keep known results in memory per Q04, 503 on `/healthz` per Q11), Part 3 (DB/client timeouts, never decide on timeout, visible waiting-for-outcome status per Q04), Part 5 (wait for DB at startup in any order).

---

## 4. Consistency of Limits (`500 ms`, `5 s`, `10 s`, `1.5 s`, `8 s`) and Code (`5570a36`)

- **`500 ms` (`lock_timeout`) < `5 s` (`transaction_timeout`) < `10 s` (`query_timeout`):** Internally well-ordered and matches `src/db/database.ts:7-9` (`lock_timeout: 500`, `transaction_timeout: 5_000`, `ANSWER_LIMIT_MS = 10_000`). Note: `transaction_timeout` is PostgreSQL 17+ only (matches `postgres:17-alpine`, covers idle-in-transaction too; document this PG 17 requirement). `recordInterruptions()` (`runs.ts:99`) uses the same `500 ms` lock timeout and retries every `200 ms` (`engine.ts:55`), so it waits out an old `<= 5 s` transaction cleanly.
- **`1.5 s` mismatch:** `1.5 s` appears in `Q08-architect-71`, **nowhere** in `q08s-v1.md` (which says *"longer than a second"* = `1 s` for waiting-for-outcome) and **nowhere** in `5570a36`. Meanwhile:
  - `src/db/database.ts:10` sets `HEALTH_QUERY.query_timeout = 2_000` (**2 s**), contradicting approved **Q11 (`1 s`)**!
  - Worse, `isReachable()` uses `this.#pool.query(HEALTH_QUERY)` where `CONNECT_LIMIT_MS = 5_000` (`database.ts:5`), so on a blackholed DB `/healthz` can block **up to 5 s** before `query_timeout` even starts!
  - Even for `1 s` waiting-for-outcome status, a single `lock_timeout` is `500 ms` + `200 ms` loop (`700 ms`), so clarify that the `1 s` threshold is measured from the first failed lock/commit attempt (and note `engine.ts` does not track or expose this status yet).
- **`8 s` vs `10 s` (`stop_grace_period` / `query_timeout`) / `5 s` (`transaction_timeout`):** `compose.yaml` sets **no** `stop_grace_period` (relies on Docker's 10 s default), and `main.ts` has **no `SIGTERM` handler**. With `8 s` for commands + up to `100 ms` output wait + `5 s` `transaction_timeout` (or `10 s` `query_timeout`), shutdown can exceed `10 s` and hit `SIGKILL`. Make `8 s` the **total** shutdown cap (or raise `stop_grace_period` to `15 s`).
- **`CONNECT_LIMIT_MS = 5_000` + `ANSWER_LIMIT_MS = 10_000`:** One `pool.connect()` + query on a hanging DB can take up to **15 s** (not 10 s); bound total call time or note `5 s` connect + `10 s` query explicitly.

---

## 5. Live Observations on Today's Service (`5570a36`)

All runs executed via `turn.py shared` (`live-results.json`, 2 runs total: build + live suite; all temporary containers/networks/volumes removed):

1. **`SIGTERM` (Exp 1):** `docker stop -t 10` terminated the container in **`1084.2 ms`** with exit code **`143`** (`SIGTERM` default; `main.ts` has no handler). The running 4 s command was killed immediately (no `END` line written). After `docker start`, `recover()` marked attempt 1 `interrupted` (not `failed`), re-ran attempt 2 with the same key (`4006 ms`, `succeeded`), skipped 2 due times, and ran the latest.
2. **20 s DB outage (Exp 2):** Stopped `db` for **`20.01 s`** while a 2.5 s command (spawning a `sleep 45 &` helper) ran. Service stayed alive (same PID `32640`). The command finished mid-outage, **Q07 cleanup cleared all processes of its UID during the outage (`0` left)**, and `/healthz`, `GET /schedules`, and `POST /schedules` all returned **`503`** (`14.3 ms`, `11.6 ms`, `8.9 ms`). When `db` returned, `/healthz` returned `200` (`1.8 ms`), the in-memory result saved cleanly **without repeating** the command, the 9 missed due times became one skipped range, and the latest due time ran next.
3. **Second container on same DB (Exp 3a):** Launching a second `5570a36` container 0.4 s after container 1 started a 5 s command immediately ran `recover()`, falsely marked container 1's **live running attempt** as `interrupted`, and launched an **overlapping** attempt 2 (`START` 1 at `.944`, `START` 2 at `.359`, `END` 1 at `970.947`, `END` 2 at `971.360` — **4.59 s concurrent overlap**). Container 1's finished result was silently discarded (`where result is null` matched 0 rows).
4. **PostgreSQL advisory lock release (Exp 3b):** `postgres:17-alpine` defaults `tcp_keepalives_idle=0s` (Linux 7200 s). On `docker kill -s SIGKILL`, the lock released in **`150.0 ms`**. On `docker network disconnect` (silent peer loss), the lock stayed **held (`1` granted lock)** across all 6 s of probing.
