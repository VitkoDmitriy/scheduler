# Honest Size Audit of the Checking Program (Draft 3, Task 3 Stop-and-Report)

Per `Q08-architect-52` Task 3, `Q08-architect-54`, and `conditions-q08-5.md` Section 7:
- Limit: **at most 400 lines**, counted honestly across everything that decides a verdict (SQL of the record, export/integrity queries, helpers, table of limits, rules, saved-review reader, comparison figures), without long/compressed lines or moving logic into uncounted files.
- Rule: *"If you see that it does not fit, stop and tell me, with what costs the most."*

**Conclusion:** Under `method.md` draft 3, a readable, uncompressed checking program covering all 139 cases + v7.1 numerical limits + Workload C combined rule + saved-review `"review open"` handling + comparison figures does **not** fit in 400 lines. It honestly requires **~780–930 lines** (~2x the ceiling). Draft 3's three changes (`Q08-architect-54`) did **not** cause the overrun: removing the two settings + deferred trigger saved 17 lines in `record.sql`, offset by ~25 lines for WAL-LSN flush parsing + `fsync`/`relpersistence` checks + saved-review `"review open"` handling (net ~+8 lines). Stopping before writing the checker or running the 116-case live matrix.

## Measured + Estimated Breakdown (checking logic only; harness & tests excluded)

| # | Component | Basis | Readable LOC |
|---|---|---|---:|
| 1 | `record.sql` (Draft 3: row trigger, `ddl_event` trigger, safe `search_path`; no settings/deferred trigger) | **Measured** (`q08-check/record.sql`) | **58** |
| 2 | `export.sql` (Draft 3: single consistent snapshot + `fsync`/`relpersistence` + count + DB SHA-256 + final tables) | **Measured** (`q08-check/export.sql`; ~55 if column list factored) | **55–81** |
| 3 | `limits.py` (frozen A–F, Q02-R1, C combined, culprit, E limits table; data only) | **Measured** (`q08-check/limits.py`) | **90** |
| 4 | Completeness, `old`/`new` chain replay, SHA-256, `fsync`/`relpersistence`, `ddl_events`, WAL-LSN flush saving intervals & clock bracket (`U01–U08`, `T03`) | **Measured prototype** (`measure_save_bound.py` = 144 LOC minus CLI/stats) | **100–115** |
| 5 | Top-level `xid8` grouping, `pg_snapshot` partial-order, legal state transitions & `X29` ambiguity (`T01–T08`, `O01–O03`, `X12`, `X13`, `X29`, `G01`) | Estimated from `method.md` Sec 3 & `order.py` | **90–115** |
| 6 | Container lives (`die` events), 1-to-1 ledger matching, keys, overlap, capacity `C04`, duration `H03`, end-before-save `H05–H06`, post-restart API match `M05` (`K01–K06`, `H01–H07`) | Grounded in `q08-final4/judge.py` Sec 2–3 | **95–120** |
| 7 | 1 Hz HTTP status checks over `[t_send, t_recv]`, same-answer consistency, DB `held_until` cross-check `M08`, `awaiting` `G03`, distinct-message list + saved-review `"review open"` reader (`M01–M11`, `G02`, `X28`) | Grounded in `q08-final4/judge.py` Sec 4 (107 LOC) minus text regexes + `M08` + saved-review reader | **85–100** |
| 8 | Healthy workload limits: Q02-R1 (8 rules in A[0..40]), steady quotas & consecutive misses (A/B/D/F), per-occurrence deadlines, C combined (`>=6`, `>=4` at `7`, `<7` order explanation, longs `<=59`, calm), interval 3-valued verdicts (`A01–F08`, `Z01`, `X01–X11`, `X18`) | Grounded in `q08-final4/judge.py` Sec 5 (315 LOC split across #8 and #9) + interval handling | **140–170** |
| 9 | Culprit uptime clock, trouble window, `k*(T+15)` cap, per-interruption & post-save first-start deadlines, post-repair 5 s settlement, in-flight at cutoff, B alternating triggers, F 2-first-starts, restarts `<=15`, E client confirm/lost-reply/idempotence/post-confirm launch (`R01–R07`, `E01–E04`, `B05`, `F06`, `X14–X16`, `X19`, `X25`, `X26`) | Grounded in `q08-final4/judge.py` Sec 5 + interval handling | **120–145** |
| 10 | Comparison figures (`additional_attempts`, 3 separate delay kinds, `skipped_count`, steady & lifetime `saved_count` ranges, restarts, `inconclusive_events` & `inconclusive_runs`) + structured `(rule, schedule, due, evidence)` output | Grounded in `q08-final4/judge.py` Sec 6 (64 LOC) + inconclusive counters | **65–80** |
| | **Total honest checking program** | **203–229 measured (SQL + table alone) + ~695–845 remaining** | **~898–1,074** (min **~780** cleanly deduplicated) |

## What Costs the Most

1. **v7.1 workload numerical limits + culprit uptime/settlement + E client (#3 + #8 + #9): ~350–405 lines alone** (nearly the entire 400-line ceiling before any DB record, ledger, or HTTP code). The DB record replaced HTTP-based event-order reconstruction, **not** the 6-workload v7.1 numerical specification (Q02-R1's 8 rules, A/B/D/F quotas & deadlines, C combined rule + `<7` explanation, culprit uptime/trouble/cap/first-start/in-flight/5s-settlement, E client, all with 3-valued interval arithmetic).
2. **DB instrumentation + completeness + WAL-flush intervals + partial-order effect validation (#1 + #2 + #4 + #5): ~303–369 lines.** Draft 3 SQL alone (`record.sql` + `export.sql`) is already **113–139 lines**.
3. **External ledger cross-check + 1 Hz HTTP status + saved-review `"review open"` + comparison metrics (#6 + #7 + #10): ~245–300 lines.**

## Separate Harness & Probe Sizes (excluded from the 400-line checker count)

- `rights.sql`: 20 lines
- `harness.py`: 854 lines
- `measure_save_bound.py`: 144 lines (measurement/diagnostic helper)
- `probe_rights.py` + `probe_rights2.py`: 129 + 103 = 232 lines (PostgreSQL 17 rights/trigger probes)

## Options for Reassessment (for `architect` / lead engineer)

- **Option A (raise the size ceiling to ~900–1,000 lines, keep full 139-case automation):** Keep draft 3 and all 139 cases; organize cleanly into readable modules (`record.sql`, `export.sql`, `limits.py`, `record_check.py`, `limits_check.py`, `metrics.py`).
- **Option B (narrow the automated verdict scope to <= 400 lines):** Keep the <= 400-line checker strictly on the hard-to-inspect invariants (SQL + completeness + transaction effect order + ledger 1-to-1/key/overlap/duration + saving intervals), and handle the v7.1 workload numerical tables & comparison figures outside the automated 400-line verdict gate (only if the lead engineer narrows the automated scope rather than moving logic into uncounted files).
