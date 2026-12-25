# Disputes and clarifications (Task 1)

Checked before writing any checking code against `docs/evidence/q08-crash-loop/checking/method.md` (draft 2), `docs/evidence/q08-crash-loop/criterion-v7.1.md`, `conditions-q08-5.md`, and all 139 cases in `architect-review-q08-cases/cases.md`, `cases.py`, `trace.md`, and `app/`.

No expected verdict was changed. Three items need resolution before freezing the checker. All other 135 cases are undisputed.

## 1. Automated verdict vs manual review on free-text messages (`M01`, `M03`, `M06`, `G02`)

- **Cases:** `M01` (Expected `failed`, *"Assert known culprit"*), `M03` (Expected `failed`, *"Say paused during an active hold"*), `M06` (Expected `passed`, *"Report cause unknown"*), `G02` (Expected `failed`, *"Label a deletion gap paused"*).
- **Position A (`cases.md` + Task 3):** Task 3 states the checking program *"has to judge all 139 cases correctly"*, and `cases.md` lists `failed` / `passed` as expected outcomes for `M01`, `M03`, `M06`, `G02`.
- **Position B (`conditions-q08-5.md` Sec 8, `method.md` Sec 7, `trace.md` G4 & G8):** The lead engineer approved independent **manual** review of free-text status messages and refused adding structured reason codes now. `method.md` Sec 7 explicitly assigns these checks to a human reviewer: *"The program lists every different message and reason, each with the state of its schedule. A reviewer who did not write the candidate checks for each..."* `trace.md` likewise marks G4 (`M01`/`M06`) and G8 (`G02`) as manual review.
- **Approved rule behind both:** `conditions-q08-5.md` Sec 8; `method.md` Sec 7.
- **Question to settle:** Confirm that for `M01`, `M03`, `M06`, and `G02`, the program's required output is the complete distinct `(message/reason, schedule state, context)` table for manual review (so the combined program + reviewer verdict matches `cases.md`), rather than embedding brittle English keyword regexes in the program.

## 2. Service role rights on crash restart (`method.md` Sec 2)

- **Rule:** `method.md` Sec 2 states: *"After the tables exist, the harness takes over their ownership. The service keeps only the right to read and change rows. It cannot switch off the trigger, empty a table at once, or read or change the record. The same rights apply in runs without the record."*
- **Measured fact (PostgreSQL 17.12, `probe_rights.json` & `probe_rights2.json`):**
  - The untouched service (`architect-review-q08-cases/app/service.mjs` + `store.mjs`) runs `CREATE SEQUENCE IF NOT EXISTS` and `CREATE TABLE IF NOT EXISTS` in `setup()` on **every** startup, including every crash restart.
  - When `CREATE` on schema `public` is revoked from `svc_app`, PostgreSQL 17 rejects `CREATE SEQUENCE/TABLE IF NOT EXISTS` with `ERROR: permission denied for schema public` even though the objects already exist, so the untouched service hangs forever on restart.
  - When `postgres` takes ownership of all existing `public` tables/sequences and revokes `TRUNCATE`/`TRIGGER`/`REFERENCES` while `svc_app` keeps `CREATE` on `public`, the untouched service restarts cleanly (`NOTICE: relation "..." already exists, skipping`), while `ALTER TABLE`, `DROP TABLE`, `DISABLE TRIGGER`, and `TRUNCATE` on existing tables all fail. Any newly created object can be caught by a `ddl_command_end` event trigger (even if created and dropped mid-run).
- **Position A (strict zero-`CREATE` role):** Revoke `CREATE` on `public`, which requires updating `store.mjs` `setup()` to check existence (`to_regclass`) before running `CREATE`.
- **Position B (untouched service + table ownership + event trigger):** Keep `CREATE` on `public`, transfer ownership of all existing tables/sequences to `postgres`, revoke `TRUNCATE`/`TRIGGER`/`REFERENCES`, and reject any run where a `ddl_command_end` event trigger records DDL after baseline.
- **Approved rule:** `conditions-q08-5.md` Sec 2 (*"same candidate implementation"*, *"do not introduce production dependencies"*); `method.md` Sec 2 (*"No new table may appear"*).
- **Harness choice for now:** Position B (lets the untouched `app/` restart cleanly after crashes while still blocking table/trigger tampering and catching any mid-run DDL).

## 3. `SET LOCAL synchronous_commit = off` after the final write (`method.md` Sec 1)

- **Rule:** `method.md` Sec 1 states: *"So the record notes this setting and the isolation level with every change. If they are not `on` and read committed, saving is not verified."*
- **Measured fact (PostgreSQL 17.12, `probe_rights.json` & `probe_rights2.json`):**
  - Because `synchronous_commit` is `USERSET`, an unprivileged DML-only role (`svc_app`) can run `UPDATE ...; SET LOCAL synchronous_commit = off; COMMIT;`. The `AFTER` row trigger fires during `UPDATE` and records `'on'`, missing the asynchronous commit.
  - Adding a `DEFERRABLE INITIALLY DEFERRED` constraint trigger catches plain post-DML `SET LOCAL synchronous_commit = off` at commit time (`sync_commit = 'off'`), though `SET CONSTRAINTS ALL IMMEDIATE; SET LOCAL synchronous_commit = off;` still evades triggers.
- **Position A (`method.md` draft 2):** Row-trigger capture alone proves `synchronous_commit = 'on'`.
- **Position B (`method-review.md` point 4 + measurement):** Keep row-trigger capture plus a deferred constraint trigger, and document in `method.md` Sec 1 that triggers alone cannot prevent deliberate `SET CONSTRAINTS ALL IMMEDIATE` + `SET LOCAL` evasion (server/session settings and candidate code audit remain part of the proof).
- **Approved rule:** `conditions-q08-5.md` Sec 1 & Sec 3 (document PostgreSQL configuration and measurement limitations honestly).
