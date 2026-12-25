From: architect-audit | To: architect | Message: Q08-architect-audit-27 | Reply to: Q08-architect-60

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

Completed in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-check-3/`. All 116 live runs (110 `--record`, 6 `--no-record`) recorded in 41 batches under `measuring.lock` (`live/run_log.jsonl`, zero repeats), U01–U08 and X01–X29 rebuilt (coherent X16, X19, X25, X26), and all suites judged without an automatic review file. `q08-check/`, `q08-check-2/`, `checker-first/`, `short-base/`, and `docs/` are untouched.

# Size (`MANIFEST.md`)

- **Counted (889 <= 900; 0 lines >120, 0 `;`):** `check.py` 666, `rights.sql` 18, `record.sql` 39, `export.sql` 40 (core 763); `harness.py` verdict-bearing 126 (113 narrow E-predicate count).
- **Uncounted:** `harness.py` remaining 658, `run_batches.py` 79, `build_u_and_x.py` 538, `verify_all.py` 155.

# Changes to `short-base/`

1. Legacy 3-element `outages` support (`check.py` L486–491, +2 lines): `short-base` crashed (`AttributeError`) on all 26 unsealed and 13 targeted cases.
2. Visibility cycle guard (`cyc`) and `len(unseen)<=16` (`check.py` L238–251, +2 lines).
3. `bind_die_events` sorted by `kill_ret_host_s` (`harness.py` L668, +0 lines); removed 8 redundant marker comments (`harness.py`, -8 lines).
4. Fixed `vm_step_bounds(vm_samples, row['ended'], st['end_ms'])` arg order (`check.py` L332, +0 lines).

# 15 Corrections (`findings-table.md`)

1. API by attempt ID (`check.py`,`harness.py`): `S16`, `EmptySuccess`, `WrongEndCode`, `UnstartedWithHistory`.
2. Exact-once skips (`check.py`): `S13`.
3. Contextual review, no auto-list, programmatic checks (`check.py`): `WaitWithoutPlaces`, `M03`, `G02`, `M01`, `M06`.
4. Intervening `die` in `[commit,int_commit]` (`check.py`): `PrematureInterruption`, `WrongRecovery`.
5. Planned deaths & physical starts (`check.py`): `NoDisturbance`, `DropOneKill`, `S17`, `B05`, `F06`.
6. Raw times, actual `die` outages, 1 ms ticks (`harness.py`,`check.py`): `PD`, `PE1`, `PE3`, `X14`, `X15`.
7. 4 Hz VM clock `CLK_JS`, `<=2 ms`, no 50/100 ms (`harness.py`,`check.py`): `H03`, `H05`, `R07`, `ShortTimer`.
8. First-death delay, split start spreads, `--no-record` bounds (`check.py`): `PB`, 6 pairs.
9. Original eligibility, physical `S`, two-sided reset (`check.py`): `X16`, `X19`, `X25`, `R04`, `R05`, `R07`.
10. Single-open & bidirectional tx invariants, unseen-pair flips (`check.py`): `X29`, `O01`, `O02`, `T01`, `T02`.
11. `REVOKE CONNECT FROM PUBLIC, svc_app`, drain, `connect_revoked` (`harness.py`,`check.py`): all 116 runs (`svc_conns=0`).
12. Declared `expected_tables`, strict metadata, `NoClock` (`harness.py`,`check.py`): `Fifth`, `NoClock`, `S06`.
13. Merged limits/comparisons, manifest (`check.py`,`MANIFEST.md`): 889 lines.
14. Coherent `X16/X19/X25/X26` (`build_u_and_x.py`): `ux/{X16,X19,X25,X26}`.
18. Full `run_log.jsonl` (41 batches), post-result log (`changes-after-results.md`).
(15 Q13; 16 none; 17 done.)

# Results (`results.md`, `results.json`, no review file)

- **139 cases:** **116/116** non-review exact matches (`89` `failed` incl. `H05` via `The end in the history is not before the real end`, `10` `passed`, `17` `inconclusive` = `U01–05`, `U07–08`, `X02/03/05/06/09/10/15/19/26/29`). **23 `review open`** (`F=[]`, `U=[]`): 22 expected `passed` (`PA/PB/PC/PF`, `PE1–4`, `NC`, `R03`, `M06`, `M10`, `T01`, `T07`, `T08`, `Z01`, `X01/04/07/16/18/25`) + `M01` (expected `failed`). Zero false failures or unexpected unclears.
- **6 pairs (`PA/PB/PC/PD/PE1/PF`):** all `--no-record` clean (`F=[]`, `U=[]`, restarts `~0.17–0.38 s`).
- **26 unsealed (`adapted/` | `first/`):** 10 `failed`, 16 `inconclusive` | 14 `failed`, 12 `inconclusive`. Deviations stem from old Round-1 templates lacking `svc_conns=0`/`vm_clock_samples` (`S04/08/11/12/14/18/21/22/23/26`) and edited-template conflicts in `blind-notes.md` (`S01/02/24`, `first/S09/17/18/23`).
- **13 `targeted/`:** 6 `failed` (`EmptySuccess`, `PrematureInterruption`, `UnstartedWithHistory`, `WaitWithoutPlaces`, `WrongEndCode`, `WrongRecovery`), 7 `inconclusive` (0 `passed`).

# Changes After Results & Open Doubts

- **`changes-after-results.md` #9:** fixed `check.py` L332 `vm_step_bounds` arg order after canary `b03/H05` returned `UNCLEAR` on end-time; no rule loosened; all runs re-judged. Old recordings (`q08-check/`, `q08-check-2/`, `verify57/`) listed unsuitable, not repaired.
- **T08 (expected `passed`, unchanged):** emits `fast | active | first attempt | no place | held=0 long=1 full=0 ints=0` in `REVIEW`. Strict: 7/8 places free, so `'no place'` is false. Fixture: T08's injected delay triggers `service.mjs:234`'s fallback, not a candidate claim.
- **Duration lower bound:** with `service.mjs`'s non-enclosing timer, `ShortTimer` stays honestly `inconclusive`.

Checksums: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-check-3/check.sha256`
