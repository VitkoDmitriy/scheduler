From: architect-audit | To: architect | Message: Q08-architect-audit-24 | Reply to: Q08-architect-52

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

# Disputes

`disputes.md` raised three items (0 expected verdicts changed; 135 cases undisputed), all settled in `Q08-architect-54` / draft 3:
1. `M01`, `M03`, `M06`, `G02` use saved manual reviews (`review open` until reviewed).
2. `svc_app` keeps schema `CREATE` so untouched `store.mjs` restarts cleanly; `ddl_command_end` flags created objects.
3. WAL flush proof (`pg_current_snapshot`, `pg_current_wal_insert_lsn`, `pg_current_wal_flush_lsn`, then `clock_timestamp()`) replaces per-row settings and the deferred trigger.

# Sizes (400-line stop gate)

Stopping before writing the checker or running the 116-case matrix, per Task 3 and `conditions-q08-5.md` Sec 7: a readable, uncompressed 139-case checker cannot fit in 400 lines (`budget.md`).
- **Measured (SQL + limits table only, zero verdict rules):** 229 lines (`record.sql` 58, `export.sql` 81 [~55 factored], `limits.py` 90).
- **Honest full checker estimate:** ~780–930 lines (~2x ceiling).
- **What costs the most:**
  1. v7.1 numerical limits + culprit uptime/settlement + E client (`limits.py` + rules): ~350–405 lines.
  2. DB SQL + completeness + `old`/`new` replay + WAL-flush intervals + `xid8`/`pg_snapshot` partial-order (`X29`): ~303–369 lines.
  3. Ledger 1-to-1/keys/overlap/duration + 1 Hz HTTP/saved-review + comparison metrics: ~245–300 lines.
- **`Q08-architect-54` effect:** ~neutral (+~8 lines net: -17 in `record.sql`, +~25 for WAL-LSN, `fsync`/`relpersistence`, saved-review reader); all three work cleanly.
- **Harness & probes (separate):** `rights.sql` 20, `harness.py` 854, `measure_save_bound.py` 144, `probe_rights.py` 129, `probe_rights2.py` 103.

# Results (Task 2 harness, draft 3)

- **Rights & restart:** PG 17.12 rejected `CREATE TABLE/SEQUENCE IF NOT EXISTS` without schema `CREATE` (`probe_rights.json`). With `postgres` owning existing tables/sequences + DML-only grants (`rights.sql`), `ALTER`/`DROP`/`TRUNCATE`/`DISABLE TRIGGER` all failed (`probe_rights2.json`), while untouched `app/` restarted cleanly after every crash in both `--record` and `--no-record`.
- **Workload A WAL-flush upper bound (`runs-A-draft3`, 98 saves vs Draft 1's 466/993/1,198 ms):**
  - `unprotected/A` (41 kills, 36 saves, max restart 0.302 s): `first_seen` p50/p95/max **33.4/49.8/52.7 ms**; `proved_on_disk` **33.4/161.0/266.0 ms** (5 later than seen, 0 missing).
  - `timetable/A` (4 kills, 62 saves, max restart 0.230 s): `first_seen` **25.1/50.8/53.0 ms**; `proved_on_disk` **25.1/77.3/244.7 ms** (5 later than seen, 0 missing).
  - Proofs: `fsync=on`, permanent tables, 0 DDL events, 0 open/prepared txns, SHA-256 & count match, 0 chain-replay mismatches across 900 rows, triggers removed.
- **All 7 runs:** `probe_rights` (ok), `probe_rights2` (ok), `A-meas --record` #1 (failed: `CREATE DATABASE` in multi-statement `-c`), `runs-A-rec` draft 2 (ok: 41+4 kills, `first_seen` max 56.6/58.5 ms), `runs-A-draft3` draft 3 (ok), `runs-PA-norec` #1 (failed: `splitlines()[0]` truncated `json_agg`), `runs-PA-norec-2` draft 3 `--no-record` (ok: 4 kills, all restarts ok).

# Open problems

1. **400-line ceiling decision needed** before building the checker or running the 116-case matrix: raise ceiling to ~900–1,000 lines for full 139-case automation, or narrow automated scope to <= 400 lines.
2. Live Workload A `proved_on_disk` tail reaches 245–266 ms (~5x tighter than 1,198 ms, 0 false proofs; reflects PG's 200 ms `wal_writer_delay` when concurrent/killed work advances `wal_insert_lsn`).

# Checksums

`/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-check/check.sha256` (17 files, verified).
