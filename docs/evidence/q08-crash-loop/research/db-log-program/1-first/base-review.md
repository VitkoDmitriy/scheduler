# Critical Review of `base/` (`check.py`, `record.sql`, `export.sql`)

Checked against `criterion-v7.1.md`, `method.md` (draft 4), `conditions-q08-5.md`, and all 139 cases in `architect-review-q08-cases/`.

## SQL and completeness defects

1. **`base/export.sql` fails in PostgreSQL 17:** Runs `CREATE FUNCTION pg_temp.lines()` inside `BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY` (`ERROR: cannot execute CREATE FUNCTION in a read-only transaction`).
2. **`base/export.sql` omits `final_tables`, `pg_prepared_xacts`, exact table-set verification, and uses `md5`:** `final_tables` must be read in the same consistent snapshot as `change`; `pg_prepared_xacts` must be 0 (`U03`); expected public tables (`attempt`, `gap`, `occ`, `sched`) must match exactly.
3. **`base/record.sql` search_path and privileges:** Uses `SET search_path = pg_catalog, pg_temp` in `SECURITY DEFINER` (should be `pg_catalog, test_record`, no `pg_temp`) and omits `REVOKE ALL ON SCHEMA test_record FROM PUBLIC`.
4. **Missing-file crashes & incomplete `U01`–`U08` handling:** `base/check.py` crashes with `FileNotFoundError` if `final_tables.json` or `snapshots.jsonl` is absent (`U01`, `U06`); never checks that every schedule has a ledger source (`U04`); never checks `record_proof['start']` installation baseline / closed service connections (`U07`); ignores extra tables in `rebuilt` not in `tables`.
5. **Formatting rule violation:** `base/check.py` packs multiple statements per line with `;` (~50 lines).

## Order, replay, ledger, and HTTP defects

6. **False inconclusive on concurrent transactions (`T01`, `X29`, `method.md` Sec 3):** Line 76 marks every pair where `tx` does not see `before` as `INCONCLUSIVE`. Under `method.md` Sec 3, mutual invisibility is inconclusive only when the two possible orders disagree on legality or verdict.
7. **Abandoned/replaced occurrence not rejected (`XR`):** Replay never forbids closing an open occurrence as `unknown` while the schedule is `active` (unless deleted or permanent launch failure), allowing `x-replace-culprit-occ` to close `due=0` and replace it.
8. **Decision timestamp not bounded below by predecessor close (`O03`, `X13`):** Checks `decided <= when[0] + 0.001` but never checks `decided >= prev_close` or zero-tolerance ordering against the predecessor's physical end `E` (`X13`).
9. **Attempt-to-ledger matching ignores container lives (`K05`):** Line 114 matches `S` to any earlier committed attempt of the same due time across kills, so a post-crash spawn without a new committed attempt can wrongly bind to an unspawned pre-crash attempt.
10. **External-only defects (`H01`–`H05`, `H07`, `K06`, `M05`) tied to DB record:** Lines 118–126 check `code`, `state`, `ended`, `ran` only from `launches` (DB record), missing external-only `history` vs `ledger` checks when the DB record is absent (`U06`) or when HTTP history disagrees (`M05`, `H07`), and `ended` comparison uses float `+ 0.001` instead of exact integer ms.
11. **`M04` completely missed (same-answer consistency):** Never verifies that `waiting.due` appears in `occurrences` (open) of that same HTTP response (`M02`, `M04`).
12. **`M11` missed while running & `M08` edge:** `M11` can emit an expired `waiting` while the attempt is running (`occ` still open), which `fits` accepts unless running attempts and `until` validity are checked; `M08` should require `wait['until'] == v['until']` only while `vm(v['until']) > received`.
13. **`G03` hidden behind 2 s `SILENT` delay:** `fast due=16` is awaiting for only ~2.4 s (`16.0` to `18.4`), so subtracting `SILENT = 2` shrinks detection to 0.4 s; `awaiting` has no 2 s grace.

## Numerical limit, culprit, and E defects

14. **Q02-R1 `all(...)` turns `INCONCLUSIVE` (`None`) into `FAILED` (`False`):** Line 202 passes 3-valued `at_most()` results into Python's `all()`.
15. **Q02-R1 `longest_gap` ignores upper bounds (`A02`, `X03`):** Uses only `result[0]` (optimistic), missing upper-bound gap breaches and inconclusive boundaries.
16. **Q02-R1 `min(result(...))` tuple min wrong for overlapping intervals:** Must take `(min(lo), min(hi))`.
17. **Unaccepted `long due=30` skipped (`A12`, `D04`, `F02`):** Only `| {0}` is forced into `Saved in time`; an unaccepted `long due=30` whose `55 s` deadline falls inside the window would not be checked.
18. **`C` calm window & `< 7` explanation (`NC`, `C02`, `C05`):** Calm `C` checks `long_by = 59` instead of `62`; `< 7` schedule order explanation is not reported.
19. **Healthy schedule paused/failed (`XD`):** No explicit rule forbidding a healthy schedule from becoming `paused` or `deleted` without a caller request.
20. **Culprit uptime & interval bounds wrong (`R04`, `R05`, `R07`, `X16`, `X19`, `X25`):** `uptime()` subtracts only maximum outage overlap (optimistic), adds bogus `±(SHIFT[1]-SHIFT[0])`, and uses only `result[1]` for `ready` — violating draft 4 Sec 1 (*"every limit is checked with both ends of the interval"*). Also `next(k for k in kills ...)` can raise `StopIteration`, and an open run cut off before `start + 5` (`U05`/`X26`) is marked `False` instead of `None`.
21. **E rules (`U08`, `E02`–`E04`, `X15`):** Never verifies lost-reply/down delivery evidence (`U08` falsely passes); uses a hidden 50 ms `LINE` tolerance instead of interval comparison between `[attempt_commit, S]` and `host(confirmed)` (`X15`).
22. **Comparison metrics incomplete:** `due to saved` omits the lower bound; missing restart duration list, B alternating trigger sequence, and C `< 7` order explanation.
