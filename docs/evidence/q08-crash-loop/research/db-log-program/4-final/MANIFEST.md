# Manifest — `q08-check-3/` (Final 900-Line Limit)

Count rule (`conditions-q08-8.md` §1, `Q08-architect-60` Task 7): every non-empty line (comments included, <= 120 chars/line, one statement per line, zero `;`) in any file or range that decides a verdict or a comparison figure.

## Counted Files and Ranges

| File / Range | Non-empty lines | Over 120 chars | Semicolons | Role |
|---|---:|---:|---:|---|
| `check.py` | 666 | 0 | 0 | Unified `WORKLOADS`/`COMMON`, all rule checks (Findings 1–12), visibility order + cycle guard, legacy list outage support, contextual review output, unified `--record`/`--no-record` comparison figures |
| `rights.sql` | 18 | 0 | n/a (SQL) | Ownership transfer, DML-only rights, backend termination |
| `record.sql` | 39 | 0 | n/a (SQL) | Row change triggers and DDL event trigger |
| `export.sql` | 40 | 0 | n/a (SQL) | Single-snapshot REPEATABLE READ READ ONLY export + SHA-256 |
| `harness.py` L47–49 | 3 | 0 | n/a (JS string) | `CLK_JS` 4 Hz VM wall-vs-monotonic clock sampler |
| `harness.py` L140–142 | 3 | 0 | n/a (SQL string) | Snapshot + WAL insert/flush LSN sampling SQL |
| `harness.py` L175–229 | 53 | 0 | 0 | `wait_svc_drained`, `query_start_proof` (incl. `connect_revoked`), `wait_no_open_tx` |
| `harness.py` L331–341 | 11 | 0 | 0 | Handover barrier (`REVOKE CONNECT FROM PUBLIC, svc_app`, drain wait, `GRANT`) |
| `harness.py` L363–371 | 9 | 0 | 0 | `wait_ready` restart readiness test |
| `harness.py` L514–538 | 24 | 0 | 0 | E client confirmation, lost-reply detection, and `e_stats` predicates |
| `harness.py` L559–571 | 13 | 0 | 0 | Observation endpoint (`latest` + `owes()` settlement loop) |
| `harness.py` L610–611 | 2 | 0 | 0 | Final verification restart outcome |
| `harness.py` L665–672 | 8 | 0 | 0 | `bind_die_events` attaching actual Docker container `die` times to outages |
| **Core subtotal** (`check.py` + SQL) | **763** | 0 | 0 | |
| **Harness verdict-bearing subtotal** | **126** | 0 | 0 | (113 if counting only the 11 pure predicate lines in L514–538) |
| **GRAND TOTAL COUNTED** | **889** | **0** | **0** | **11 lines under 900 final limit** |

## Non-Counted Files and Ranges

| File / Range | Non-empty lines | Why not counted |
|---|---:|---|
| `harness.py` remaining | 658 | Docker container lifecycle, CLI, network/DB setup, HTTP/killer/event threads, file I/O; decides no verdict or comparison figure |
| `run_batches.py` | 79 | Batch scheduler acquiring `measuring.lock` and logging all 41 batches (116 runs) to `live/run_log.jsonl` |
| `build_u_and_x.py` | 538 | Offline builder for U01–U08 and X01–X29 (including coherent X16, X19, X25, X26) |
| `verify_all.py` | 155 | Regression runner invoking `check.py` directly (zero verdict or comparison logic of its own) |
| `batches.json`, `changes-after-results.md`, `findings-table.md`, `progress.md`, `MANIFEST.md`, `results.md`, `results.json`, `check.sha256` | — | Batch plan, logs, documentation, results, and checksums |
