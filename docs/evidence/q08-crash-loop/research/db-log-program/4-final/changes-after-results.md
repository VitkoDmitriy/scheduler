# Changes Made After Observing Results in Round 1 (`q08-check/`)

Every change to verdict-bearing code in `q08-check/check.py` (and `q08-check/harness.py`) made after seeing live run outputs during Round 1 (`Q08-architect-56`). `g01` (`PD`, `PE1`, `PE3`) and `g02` (`PA`, `PB`, `PF`) remain historical records only and do not count as validation of the corrected program.

1. **`check.py` `step_tx` final-attempt fallthrough (`elif was['state'] in FINAL:`)**
   - **Before:** `elif was['state'] in FINAL and row != was: ... elif row['state'] == 'success': new_success[due] = when` overwrote earlier `success` timestamps on every subsequent transaction.
   - **After:** Nested `if row != was:` inside `elif was['state'] in FINAL:` so unchanged finished attempts do not fall through.
   - **Triggered by:** Running `check.py` on existing Draft-3 `runs-A-draft3/{0-unprotected-A,1-timetable-A}` (all healthy dues reported saved at `84 s`).
   - **Earlier statements affected:** None (fixed before any live Draft-4 batch or report).

2. **`check.py` `start_ok` dropped `svc_conns == 0` requirement + `harness.py` added `REVOKE/GRANT CONNECT`**
   - **Before:** `start_ok` required `p_start.get('svc_conns') == 0 and p_start.get('extra_objects') == 0`; `harness.py` ran `rights.sql` without revoking `CONNECT`.
   - **After:** `check.py` dropped `svc_conns == 0` (kept only `extra_objects == 0`); `harness.py` added `REVOKE CONNECT ON DATABASE ... FROM svc_app` (missing `PUBLIC`, so `svc_conns` remained `1` in all 110 runs!).
   - **Triggered by:** `g01` (`PD`, `PE1`, `PE3`) reporting `UNCLEAR | The database record is complete | start=False` because `svc_conns == 1`.
   - **Earlier statements affected:** Invalidated the Round-1 claim that `g03`–`nr41` proved an uninterrupted Draft-4 handover barrier (Finding 11).

3. **`check.py` `History survives restart (attempts)` added `- 0.05` cutoff + `harness.py` moved E 1.5 s wait before `H`**
   - **Before:** `check.py` compared `len(h_atts) >= len(starts[s])`; `harness.py` slept 1.5 s after reading `H` in `E-*`.
   - **After:** `check.py` counted only starts with `t <= vm(hr[0]) + SHIFT[0] - 0.05`; `harness.py` moved the 1.5 s sleep before reading `H` (from `g03` onward).
   - **Triggered by:** `g01` `PE1` and `PE3` failing `History survives restart (attempts)` (`22 vs 23`, `9 vs 10`) due to launches during the post-`H` sleep.
   - **Earlier statements affected:** Introduced an unjustified 50 ms deduction (Finding 7) that could hide a missing attempt near `history_read`.

4. **`check.py` duration lower slack widened from `- 2` ms to `- 100` ms**
   - **Before:** `(st['end_ms'] - st['t_ms'] - 2) <= row['ran'] <= (row['ended'] - a['commit_ms'] + 2)`.
   - **After:** `(st['end_ms'] - st['t_ms'] - 100) <= row['ran'] <= (row['ended'] - a['commit_ms'] + 2)`.
   - **Triggered by:** `g01` `PD` (`medium` `ran=2002` vs `E-S=2018`, `long` `ran=10007` vs `E-S=10021`), `PE1`, and `PE3` failing by 14–16 ms.
   - **Earlier statements affected:** Created an unjustified 100 ms deduction that allowed `ShortTimer` (-85 ms) to pass (Finding 7).

5. **`check.py` HTTP `fits` and `tried` loosened for 1 ms `shown()` commit race**
   - **Before:** `fits` required `not any(a['state'] == 'running' ...)` and `tried` checked only `a['state'] == 'interrupted'`.
   - **After:** `fits` dropped the `running` exclusion; `tried` accepted `a['state'] in ('interrupted', 'running')`.
   - **Triggered by:** `g01` `PE3` `fast due=20` failing `A wait belongs to an accepted due time` and `A recovery is not called a first attempt` during a 1 ms overlap between `save()` commit and `running.delete(id)` in `shown()`.
   - **Earlier statements affected:** Could mask a bogus `waiting` field emitted while an attempt is genuinely running (addressed properly in Round 2 via coherent version & settled-state checks).

6. **`check.py` `att['start']` non-overwrite guard and `before['due'] >= end` break**
   - **Before:** `if att is not None: att['start'] = entry` overwrote an already-matched attempt's start on a rogue launch; culprit loop checked `a is None` even when `before['due'] >= end`.
   - **After:** Added `and 'start' not in att` and `if before and before['due'] >= end: break`.
   - **Triggered by:** Canary batches `g09` (`M01` `inconclusive` after post-80 s `due=84`) and `g11` (`E02` rogue launch marked `UNCLEAR` instead of `FAILED`).
   - **Earlier statements affected:** Re-judged `g01`–`g11` cleanly after the fix; no verdict change on `g01`–`g08`, fixed `M01` and `E02`.

7. **`check.py` culprit loop filtered `a['commit'] < data['window_end_s']` and `crash < end`**
   - **Before:** Culprit loop included post-`window_end_s` verification-restart attempts and counted verification-restart kills in `n_int` (`Culprit: was interrupted`).
   - **After:** Restricted `tries` to `a['commit'] < data['window_end_s']`, `crash` to `k < end`, and `n_int` to `a['commit'] < end`.
   - **Triggered by:** `rem_part1` batches `g15` (`XN` marked `inconclusive` because final verification restart marked unsaved `80 s` attempt `interrupted`) and `g22` (`B05` missed `Culprit: was interrupted` because verification restart killed `due=78`).
   - **Earlier statements affected:** Re-judged all earlier runs cleanly; improved accuracy of `XN` and `B05` without loosening any rule.

8. **`check.py` `ha['ended'] is not None` guard**
   - **Before:** `ha['ended'] >= e_ms` raised `TypeError` when `ha['ended']` was `None`.
   - **After:** `ha['ended'] is not None and ha['ended'] >= e_ms`.
   - **Triggered by:** `rem_part2` batch `g32` (`H04` crashed with `TypeError`).
   - **Earlier statements affected:** None (`H04` was the only run with `state='failed'` and `ended=None`).

---

## 9. `q08-check-3/check.py` L330 — Argument order in `vm_step_bounds` for `H05`

- **Trigger:** Canary batch `b03` live run `H05` (2026-12-25) returned `UNCLEAR | The end in the history is not before the real end` (even though `H05` failed on duration) despite having 292 `vm_clock_samples`.
- **Before:** `b_end = vm_step_bounds(vm_samples, st['end_ms'], row['ended'])`. Whenever `row['ended'] < st['end_ms']` (the exact case where `b_end` is evaluated), `t0_ms > t1_ms`, causing `i1 < i0` in `vm_step_bounds` to always return `None` (unbounded).
- **After:** `b_end = vm_step_bounds(vm_samples, row['ended'], st['end_ms'])` (passing the smaller timestamp first so `vm_step_bounds` actually inspects the VM clock samples spanning `[row['ended'], st['end_ms']]`).
- **Reason:** Pure argument-order defect that prevented `vm_step_bounds` from ever bounding a backward wall-clock step when `row['ended'] < st['end_ms']`. Zero line-count change (`889` counted lines unchanged). Does not loosen any rule; turns an erroneously `UNCLEAR` rule into `FAILED` on `H05`.
- **Affected statements:** Only `b03` had run so far; all runs (including `b01`–`b04c`) will be re-judged together with this final `check.py` after recording completes.
