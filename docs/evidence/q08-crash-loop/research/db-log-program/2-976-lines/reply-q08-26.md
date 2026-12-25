From: architect-audit | To: architect | Message: Q08-architect-audit-26 | Reply to: Q08-architect-59

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

**Stopped at the hard 850-line limit (Task 4; `conditions-q08-7.md` §5).** After merging `limits.py`, merging `--no-record` comparisons, deleting `review_benign.json`, and deduplicating `check.py`, Findings 1–12 take **976 counted non-empty lines** (`<= 120` chars/line, zero `;`, 1 statement/line; 963 under narrower E-predicate count; 1,071 pre-dedup). Fitting under 850 requires squeezing readability or dropping checks. Work paused in `q08-check-2/` after a 3-service live canary (`PD`, `PE1`, `PE3`) and offline regression, before re-recording 116 runs or rebuilding U/X. `q08-check/`, `checker-first/`, `q09-pre/`, and `docs/` are untouched.

# Size by File (`MANIFEST.md`)

- `check.py`: **709** (unified `WORKLOADS`/`COMMON`, Findings 1–12, contextual review, unified `--record`/`--no-record` figures)
- `rights.sql` **18**, `record.sql` **39**, `export.sql` **40** (core: **806**)
- `harness.py` verdict-bearing (`sizes.txt` ranges + `CLK_JS`, `wait_svc_drained`, `connect_revoked`, `bind_die_events`, `lost-reply`): **170** (remaining: **658**, uncounted)
- **Counted total: 976** (+126 over 850).

# Findings (`q08-check-2/`)

- **1 corrected** (`check.py`, `harness.py`): API saved results matched by attempt ID, multiplicity, `due`, `state`, `code`, `ended`.
- **2 corrected** (`check.py`): exact-once due explanation; rejects duplicate skips and accepted+skipped overlap.
- **3 corrected** (`check.py`): per-use context (`held`, `long`, `full`, `ints`, `paused_ever`), no approved-text list; auto-fails `'no place'` when held/sustained with free places, `'paused'` when active/never paused, `until` mismatch.
- **4 corrected** (`check.py`): requires container `die` between attempt commit and `int_commit`.
- **5 corrected** (`check.py`): checks `kill_errors`, expected deaths (`C>=7`, `D>=3`, `A/B/F`), physical interrupted first starts.
- **6 corrected** (`harness.py`, `check.py`): raw times, actual `die` bound to outages, separate `lost-reply` outage, consistent 1 ms ticks.
- **7 corrected** (`harness.py`, `check.py`): 4 Hz VM wall-vs-monotonic sampler (`CLK_JS`), `<= 2 ms` rounding, bounded clock steps both ends, no 50/100 ms deductions.
- **8 corrected** (`check.py`): first-death recovery delay, separate start spreads, `unbounded_saves`, unified `--no-record` bounds.
- **9 corrected** (`check.py`): original eligibility (`before.due + period`), physical `S` required, two-sided `healed` reset hull.
- **10 corrected** (`check.py`): end-of-tx single-open and bidirectional success invariants; full visibility DAG (`topo` + bitmask `reach`) for non-adjacent incomparable pairs.
- **11 corrected** (`harness.py`, `rights.sql`, `check.py`): `REVOKE CONNECT FROM PUBLIC, svc_app`, `wait_svc_drained`, `connect_revoked` + `svc_conns == 0` required in both arms.
- **12 corrected** (`harness.py`, `check.py`): declared `expected_tables`, workload settings check, strict `prepared_xacts`/`ddl_events`/`snapshot`, `NoClock` -> `shift = None`.
- **13 corrected** (`check.py`, `MANIFEST.md`): single limit table, unified comparisons, manifest.
- **14 not corrected yet**: paused at 850-line stop.
- **15 Q13**; **16 no correction**; **17 done**; **18 corrected** (`changes-after-results.md`: 8 Round-1 post-result changes).

# Regression (`audit_results.json`, no review file)

- **Live canary (`method-v5`):** `PD` `passed` (0 unclear, `svc_conns=0`, `connect_revoked=True`, 292 VM samples); `PE1`, `PE3` `review open` (0 failed/unclear, 2 and 3 contextual `paused` items).
- **139 Round-1 runs:** 88/90 `failed`->`failed`, 31/32 `passed`->`inconclusive` (old `svc_conns=1`), 16/17 `inconclusive`->`inconclusive`. Deviations: `H03` (`inconclusive`, no `vm_clock_samples`), `M01` (`inconclusive`, manual review + old handover), `X19` (`failed`, Finding 14 incoherence), `T08` (`failed`, `service.mjs:234` `'no place'` during T08's deliberate sleep).
- **26 unsealed (`adapted/` | `first/`):** 10 `failed`, 16 `inconclusive` | 14 `failed`, 12 `inconclusive`. `S13`, `S16` `failed`; `S06`, `S17` `inconclusive`; zero false failures on `S04/S08/S09/S11/S14/S18/S19/S21/S23/S26`.
- **13 `targeted/`:** `EmptySuccess`, `PrematureInterruption`, `WrongRecovery`, `UnstartedWithHistory`, `WaitWithoutPlaces`, `WrongEndCode` -> `failed`; other 7 -> `inconclusive`.

# Open Doubts & Trade-Off

1. Untouched `service.mjs:234` falls back to `'no place'` during unheld delays (`PA`, `S09`, `S18`, `T08`); `T08`'s artificial sleep triggers it.
2. Under `service.mjs`'s non-enclosing timer, `ShortTimer` is honestly `inconclusive`, never `passed`.
3. Decision: raise limit to ~1,000–1,050 lines for full coverage, or switch to §6 DB+ledger-only scope.

Checksums: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-check-2/check.sha256`
