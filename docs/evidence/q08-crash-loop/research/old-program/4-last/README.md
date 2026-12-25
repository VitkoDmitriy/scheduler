# Q08 Step 1 Checking Program (`q08-final4`)

Last correction round for `Q08-architect-41` (criterion v7.1 + lead engineer's Workload C decision).
`q08-final/` is untouched. Recording format additions are documented separately in `FORMAT.md`.

## Summary of Changes

1. **Workload C combined rule (lead engineer's decision):**
   - Each of the 6 short schedules must have **>= 6** durably saved results in the first 40 s, and **at least 4 of the 6 must have >= 7** (interval-bracketed for `PASS` / `FAIL` / `INCONCLUSIVE`).
   - `c_report` reports every individual 40 s short count, `short_ge7_count`, `restart_durations_s`, an event-based explanation (`below_7_explanations`) for every count `< 7`, and `investigate_le_5` (flagged separately by `defects_and_measurement.py` as `c_investigation_required` on unprotected C).
   - `x-started-first` rejected-Q07-order control is kept.
2. **Rule 1 — Causal chain of consecutive occurrences:**
   - Enforces `command end -> result durable -> latest due time accepted -> launch` per schedule.
   - Fails if `accepted >= due + period` (stale acceptance, Q03-R2) or if the next occurrence is accepted, has an attempt `begun`, or launches physically before the previous occurrence's lower durability bound `max(end_t, kill_t, save_bounds_lo)` (`ORDER_TOL = 0.005 s`). Acceptance inside a crossing save bracket stays `PASS`.
3. **Rule 2 — Late HTTP answers (`[t_send, t_recv]`):**
   - Wait samples (`hold_samples`, `culprit_snapshots`), `at_cutoff`, and final `H[sched].waiting` (`history_read`, fallback `max(window_end, first_post_kill)`) are checked for interval feasibility over `[t_send, t_recv]` (legacy 3-element `hold_samples` default to `[max(0, t_recv - 0.4), t_recv]`). A status is rejected only if no moment in its interval fits.
   - Replaced ad-hoc point-in-time wait checks and `kw_cut + TOL` cutoff checks.
4. **Rule 3 — Status message classification (no substring regex):**
   - Deleted `BLAME_RE` and `import re`.
   - Full `waiting.because` strings are classified via `status_messages.json` (plus optional per-record `status_messages` override) into `observed_fact`, `cause_unknown`, or `claims_cause`. `claims_cause` fails; unlisted messages produce `INCONCLUSIVE`.
5. **Rule 4 — Save-time window assignment in metrics:**
   - Deleted exit-cohort (`r.end_t`) save counting in `build_metrics`.
   - `saved_count`, `saved_count_min`, `saved_count_max`, and delay summaries assign saved results strictly from tightened save intervals `[max(br_lo, end_t), br_hi]`; boundary-straddling counts are reported as `[min, max]` bounds.

## Program Size (`judge.py`)

- Before (`q08-final/judge.py`): `811 lines`, `59,620 bytes`
- After (`q08-final4/judge.py`): see `wc -l -c judge.py` (deleted `BLAME_RE`, exit-cohort save counting, and point-in-time wait checks; added interval feasibility, causal-chain validation, save-bounds metrics, and Workload C combined rule + `< 7` explanations).

## Verification Results

### Offline suites
- `python3 check_review_histories.py judge`: `33/33` (`0` discrepancies).
- `python3 check_regressions.py`: `64/64` permanent regression cases from `architect-review-q08-final3` (`61` previously wrong verdicts + `3` wrong save-period figures: `A-settled-after` `(29,13)`, `F-settled-after` `(29,10)`, `A-split-True` `(29,13)`), `0` discrepancies.
- `python3 test_judge.py`: `145/145` passed.
- Full `architect-review-q08-final3` 254 new histories: `254/254` matched (`0` wrong).
- Full `architect-review-q08-final2` 1,662 mutations: `1,660/1,662` identical to `final3`; the only `2` changes are `edge-C/uncertain` and `edge-C/clear-late` (single short = 6, now `PASS` under the lead engineer's C rule). `33/33` bases `PASS`; `45/47` normalized originals matched (only old C=7 `C-seven-edge`/`C-seven-late` changed to `PASS`).

### Re-audit of earlier Q08 experimental recordings
- `q08-final/live_runs/` (32 records): `1` stored verdict change (`C/0-unprotected-C` `FAIL -> PASS`, already fixed in `final3` replay; `0` changes vs `final3`), `2` `settlement_metrics` save-count changes (`A/1-x-postpone-forever-A` `medium` `2 -> [1, 2]`; `E1/3-unprotected-E-delete-lost` `long` `1 -> [0, 1]`), `304` lower delay bounds tightened by `max(br_lo, end_t)`; `0` changes to `physical_starts`, `additional_attempts`, `skipped_count`, `delay_p50_s`, or `delay_max_s`.
- `architect-review-q08-final3` fresh live runs (28 records): `0` verdict changes, `2` `settlement_metrics` save-count changes (`pause4/0-unprotected-E-pause-down` `long` `1 -> [0, 1]`; `pause4/3-unprotected-E-delete-lost` `long` `1 -> [0, 1]`), `255` lower delay bounds tightened; `0` upper-delay or start/repeat/skip count changes.
- Earlier experiments with insufficient recordings (not re-run): `q08/` (v6), `q08-v7/` (v7/v7.1), first `q08-final` (`Q08-architect-29`) ran in disposable temp dirs with no raw `record.json` retained; `architect-review-q08-mutations/observations/{C,C-repeat1}` (`Q08-architect-33`) lack `record.json` (`history`/`brackets`/`hold_samples`). `oom_evidence.py` and `docs/evidence/q08-crash-loop/` calculations were not judged by `judge.py`.

### Live suites (isolated Docker containers, `< 1 GB` RAM, zero swap, under `measuring.lock`)
- `E1` (`pause`): `PPPP` (`4/4` PASS, latencies `0.454–0.665 s`).
- `E2` (`pause`): `PPPP` (`4/4` PASS, latencies `0.469–0.660 s`).
- `A` (`defects`): `FFFFP` (`unprotected` 41 kills FAIL; `x-postpone-forever`, `x-replace-culprit-occ`, `x-never-saves` FAIL; `timetable` 4 kills PASS).
- `B`: `FP` (`unprotected` 52 kills FAIL; `timetable-b` 7 alternating kills `alternating_ok=True` PASS).
- `C`: `PF` (`unprotected` PASS, shorts `7,7,7,7,7,7`, restarts `0.204–0.242 s`, `investigate_le_5=[]`; `x-started-first` FAIL, shorts `0,0,0,0,0,0`, all `< 7` explained from recorded events).
- `D`: `PF` (`unprotected` 3 kills PASS; `x-pause-after-two` FAIL).
- `F`: `FFFFP` (`unprotected`, `x-per-occurrence`, `x-most-interruptions`, `x-hold-after-first` FAIL; `timetable-f` 4 kills PASS).
- `calm` (run 1): `PPFP` — `2-unprotected-C-calm` falsely failed because `short4 due=51` launched between `window_end=62.077 s` and `extra_kill_ts=62.395 s`, and final `H['short4'].waiting` was evaluated at `[window_end, window_end]` instead of its post-restart fetch time. Fixed in `judge.py` and `defects_and_measurement.py` (`history_read` + `max(window_end, first_post_kill)` fallback); re-judging the saved `calm` C record returned `PASS`.
- `calm2` (run 2, post-fix): `PPPP` (`4/4` PASS).

## Checksums

Verify with:
```sh
shasum -a 256 -c final4.sha256
```
