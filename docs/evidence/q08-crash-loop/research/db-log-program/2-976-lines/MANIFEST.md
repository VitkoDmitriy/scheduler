# Manifest — `q08-check-2/` (Stopped at Hard 850-Line Limit)

Count rule (`conditions-q08-7.md` §5, `Q08-architect-59` Task 4): every non-empty line (comments included, <= 120 chars/line, one statement per line, zero `;`) in any file or range that decides a verdict or a comparison figure.

## Counted Files and Ranges

| File / Range | Non-empty lines | Over 120 chars | Semicolons | Role |
|---|---:|---:|---:|---|
| `check.py` | 709 | 0 | 0 | Unified workload/limit table (replaces `limits.py`), all rule checks (Findings 1–12), contextual review output, and unified `--record`/`--no-record` comparison figures (replaces `verify_all.py` comparison code) |
| `rights.sql` | 18 | 0 | n/a (SQL) | Ownership transfer, DML-only rights, backend termination |
| `record.sql` | 39 | 0 | n/a (SQL) | Row change triggers and DDL event trigger |
| `export.sql` | 40 | 0 | n/a (SQL) | Single-snapshot REPEATABLE READ READ ONLY export + SHA-256 |
| `harness.py` L47–49 | 3 | 0 | n/a (JS string) | `CLK_JS` VM wall-vs-monotonic clock sampler |
| `harness.py` L75–80 | 6 | 0 | 0 | `up_time_between` uptime calculation |
| `harness.py` L147–150 | 4 | 0 | n/a (SQL string) | Snapshot + WAL insert/flush LSN sampling SQL |
| `harness.py` L183–238 | 54 | 0 | 0 | `wait_svc_drained`, `query_start_proof` (incl. `connect_revoked`), `wait_no_open_tx` |
| `harness.py` L340–351 | 12 | 0 | 0 | Handover barrier (`REVOKE CONNECT FROM PUBLIC, svc_app`, drain wait, `GRANT`) |
| `harness.py` L373–382 | 10 | 0 | 0 | `wait_ready` restart readiness test |
| `harness.py` L525–550 | 25 | 0 | 0 | E client confirmation, lost-reply detection, and `e_stats` predicates |
| `harness.py` L571–614 | 44 | 0 | 0 | Observation endpoint / owed-debt settlement calculation |
| `harness.py` L653–655 | 3 | 0 | 0 | Final verification restart outcome |
| `harness.py` L709–717 | 9 | 0 | 0 | `bind_die_events` attaching actual Docker container `die` times to outages |
| **Core subtotal** (`check.py` + SQL) | **806** | 0 | 0 | |
| **Harness verdict-bearing subtotal** | **170** | 0 | 0 | (157 if counting only the 12 pure predicate lines in L525–550) |
| **GRAND TOTAL COUNTED** | **976** | **0** | **0** | **+126 lines over 850 hard limit** (963 under narrower E-client count; 1,071 before deduplication) |

## Non-Counted Files and Ranges

| File / Range | Non-empty lines | Why not counted |
|---|---:|---|
| `harness.py` remaining | 658 | Docker container lifecycle, CLI, network/DB setup, HTTP/killer/event threads, file I/O; decides no verdict or comparison figure |
| `changes-after-results.md` | — | Documentation of Round-1 post-result verdict changes (Finding 18) |
| `progress.md` | — | Task checkpoint log |
| `MANIFEST.md` | — | This manifest |
| `audit_results.json` | — | Machine-readable output of size and offline/canary regression audit |
| `live/{PD,PE1,PE3}/` & `live/run_log.jsonl` | — | Single 3-service canary recording validating `method-v5` harness + handover barrier + VM clock sampler |

## Why 850 Cannot Be Met Without Squeezing or Dropping Checks

- Round 1 was already **833** counted lines (851 with `review_benign.json`).
- Merging `limits.py` (85 -> ~34 lines), merging `verify_all.py` comparison (28 -> ~12 lines), and deleting `review_benign.json` (-18 lines) saved **~85 lines**, bringing the pre-fix base to **~766 lines** (leaving only ~84 lines of headroom under 850).
- Implementing Findings 1–12 honestly added **~210 net lines** after deduplication (`check.py` +166 over Round-1 base + unified limits/comparison, `harness.py` verdict-bearing +44 for `wait_svc_drained`, `connect_revoked`, `CLK_JS`, `bind_die_events`, `lost-reply` outage), reaching **976** counted lines (`709` in `check.py` is already near the readability floor).
- Per `conditions-q08-7.md` §5 and `Q08-architect-59` Task 4 ("If it doesn't fit without losing a check or becoming hard to read, stop and report the real number. Don't squeeze it."), work stopped here before re-recording all 116 live runs or rebuilding U/X cases so the lead engineer can decide the trade-off (raise limit to ~1,000–1,050 for full coverage, or switch to the §6 simpler DB+ledger-only scope).
