From: architect-audit | To: architect | Message: Q08-architect-audit-25 | Reply to: Q08-architect-56

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

# Size

- **Checker total** (non-empty lines, `<=120` chars, 1 statement/line, zero `;`, comments counted): **575 lines** (`record.sql` 39, `export.sql` 40, `check.py` 496) — **175 above 400**.
- **Lines above 400:** fixing the 22 bugs/gaps in `base-review.md` without cutting coverage: working Draft-4 `export.sql` (single-snapshot `final_tables` + SHA-256, no `CREATE FUNCTION` in `READ ONLY`), start/end/ledger completeness (`U01`–`U08`), two-order concurrency (`T01`/`X29`), container-life matching (`K05`), external API-ledger checks (`H01`–`H07`, `M05`, `U06`), same-answer HTTP (`M04`, `G03`), exact two-sided interval math (`A02`, `R04`, `R05`, `R07`, `X01`–`X26`), occurrence abandonment (`XR`), and comparison figures (`B` triggers, `C` `<7`, both save bounds).
- **Harness & tests (separate):** `rights.sql` 19, `harness.py` 869, `run_batches.py` 71, `build_u_and_x.py` 531, `verify_all.py` 292.

# Results by Scenario (139/139 exact verdict + intended rule)

| Scenario | Total | Match | Mismatch |
|---|---:|---:|---:|
| A | 41 | 41 | 0 |
| B | 12 | 12 | 0 |
| C | 11 | 11 | 0 |
| D | 46 | 46 | 0 |
| E | 13 | 13 | 0 |
| F | 16 | 16 | 0 |
| **Total** | **139** | **139** | **0** |

- 110 live (`--record`) + 8 harness (`U01`–`U08`) + 21 exact (`X01`–`X29`); full table in `results.md` and `results.json`.
- `M01`, `M03`, `M06`, `G02` report `review open` with their exact distinct messages (`This schedule caused the crash`; `culprit | active | recovery | paused`; `Interrupted. Cause unknown`; `culprit | deleted | skipped | paused`).
- `PB` triggers: `1,2,1,2,1,2,1`. Inconclusive: 22 events across 17 runs (all 17 expected `U`/`X` cases; 0 live runs inconclusive).
- Run log: all 116 live Docker runs (110 `--record`, 6 `--no-record`) succeeded on their first run (0 retries; 1 pre-launch shell error on `g01` before `mkdir live`, no container started).

# Wrong Verdicts or Different Rules

None (0/139).

# Disputes

None open (`base-review.md` records the 22 findings fixed from `base/`).

# With vs Without the Record (6 Paired Scenarios)

| Case | Kills (rec/no) | Restart med s | Add. attempts | Skips | Saved in window |
|---|---|---|---|---|---|
| PA | 4/4 | 0.206/0.214 | 13/12 | 26/26 | identical (`30/10/2/0`) |
| PB | 7/7 | 0.198/0.208 | 16/15 | 50/50 | identical (`38/13/3/0/0`) |
| PC | 7/7 | 0.260/0.201 | 14/14 | 92/92 | 40s: `7,7,7,7,7,7` both |
| PD | 3/3 | 0.204/0.210 | 6/6 | 0/0 | identical (`30/10/2`) |
| PE1 | 2/2 | 0.459/0.439 | 6/6 | 0/0 | identical (`20/7/1/0`) |
| PF | 4/4 | 0.196/0.206 | 10/10 | 14/14 | identical (`30/10/2/3`) |

No material distortion from Draft-4 recording.

# Checksums

`/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-check/check.sha256` (15 files, verified).
