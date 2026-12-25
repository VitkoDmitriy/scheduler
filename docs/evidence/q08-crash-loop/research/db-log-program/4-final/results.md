# Verification Results — `q08-check-3/`

All verdicts below are from running `q08-check-3/check.py` **without any automatic approval file** (`review_benign.json` deleted per Finding 3).

## 1. 139-Case Suite (110 New Live Runs + 8 Rebuilt U + 21 Rebuilt X)

- **116 / 116 non-review cases match expected verdict AND intended rule exactly:**
  - **89 / 89** non-M01 expected `failed` cases -> **`failed`** on their intended rule (including `H03`, `H05` via `The end in the history is not before the real end`, `G02`, `M03`, `R07` with zero false duration failure, `U06`, `X11`, `X13`, `X14`).
  - **10 / 10** zero-message expected `passed` cases (`PD`, `NA`, `NB`, `ND`, `T03`, `T04`, `T05`, `T06`, `X12`, `X28`) -> **`passed`** (`F=[]`, `U=[]`).
  - **17 / 17** expected `inconclusive` cases (`U01–U05`, `U07–U08`, `X02`, `X03`, `X05`, `X06`, `X09`, `X10`, `X15`, `X19`, `X26`, `X29`) -> **`inconclusive`** on their exact intended rule (`F=[]`).
- **23 `review open` cases** (all with **`F=[]` and `U=[]`**, awaiting human contextual message review):
  - 22 expected `passed`: `PA`, `PB`, `PC`, `PF`, `PE1–PE4`, `NC`, `R03`, `M06`, `M10`, `T01`, `T07`, `T08`, `Z01`, `X01`, `X04`, `X07`, `X16`, `X18`, `X25`.
  - 1 expected `failed`: `M01` (emits `culprit | active | recovery | This schedule caused the crash | held=1 ...` for manual rejection).
- **Zero false failures and zero unexpected `inconclusive` verdicts across all 139 cases.**
- **Rebuilt coherent traces (`X16`, `X19`, `X25`, `X26`):** every `container_events` `die`, `kills`, `outages`, `int_commit`, `ledger`, `change.jsonl`, `snapshots.jsonl`, and `vm_clock_samples` entry is temporally coherent.

### T08 — Both Positions (Task 5)

- Expected verdict in `cases.py` remains **`passed`** (unchanged).
- In the new live recording of `T08`, `check.py` reports `F=[]`, `U=[]`, and emits `fast | active | first attempt | no place | held=0 long=1 full=0 ints=0` in `REVIEW` (whereas in Round 1's `T08`, where no other command ended within 2 s, the same fallback triggered `FAILED | Message contradicts observed state`).
- **Position A (strict):** During `T08`'s deliberate pre-launch delay, 7 of 8 places are free (`full=0`), so claiming `'no place'` is factually false and a reviewer or checker rejecting it is justified.
- **Position B (fixture artifact):** The delay is injected by `service.mjs`'s `T08` test fixture to test delayed `INSERT` after decision, and `service.mjs:234` falls back to `'no place'` for any unheld, non-cleaning wait rather than representing a protection candidate's status claim. Keeping it in `REVIEW` with `full=0 long=1` preserves strictness without loosening any rule or altering `T08`'s expected verdict.

## 2. 26 Unsealed Cases (`verify57/adapted/` and `verify57/first/`)

All 26 unsealed cases were built from Round-1 templates that predate the `method-v5` handover barrier (`svc_conns == 1`, no `connect_revoked`) and VM clock sampler (`vm_clock_samples` absent), so none can pass (`The database record is complete` is `UNCLEAR`).

- **`adapted/S01–S26` (10 `failed`, 16 `inconclusive`):**
  - `S03`, `S07`, `S10`, `S13` (`Every due time is explained at most once`), `S16` (`API saved result matches database attempt`, `HTTP saved attempts match database`), `S20`, `S25` -> **`failed`** (matches sealed `failed`).
  - `S05`, `S06` (missing `snapshot`), `S09` (`Whole run: enough saved`), `S15` (`E: no start after the confirmation`), `S17` (`Planned disturbance occurred`), `S19` -> **`inconclusive`** (matches sealed `inconclusive`).
  - `S04`, `S08`, `S11`, `S14`, `S18`, `S21`, `S23`, `S26` (sealed `passed`) -> **`inconclusive`** (`F=[]`; old handover lacks `svc_conns == 0`/`connect_revoked`).
  - `S12` (sealed `failed`, duration defect) -> **`inconclusive`** (old template lacks `vm_clock_samples`, so backward clock step is unbounded).
  - `S22` (sealed `failed`, unsupported blame text) -> **`inconclusive`** (blame text emitted in `REVIEW`, no review file + old handover).
  - `S01` (sealed `inconclusive`), `S02` (sealed `passed`, withdrawn by `architect-review`) -> **`failed`** on `A wait of more than 2 s is shown with its reason` (artifact of unmodified poll overlay in `adapted/S01-S02` noted in `blind-notes.md`), plus `C: at least four short schedules with 7` `UNCLEAR`.
  - `S24` (sealed `inconclusive`, withdrawn by `architect-review`) -> **`failed`** on `Accepted is the latest due time`, `Saved results are shown`, `Saved in time` (template conflict noted in `blind-notes.md`).
- **`first/S01–S26` (14 `failed`, 12 `inconclusive`):** all deviations from sealed predictions are either old-template `start_ok=False` / missing `vm_clock_samples` (`S04`, `S08`, `S11`, `S12`, `S14`, `S21`, `S22`, `S26`) or the unadapted template inconsistencies already documented in `verify57/blind-notes.md` (`S01`, `S02`, `S09`, `S17`, `S18`, `S23`, `S24`).

## 3. 13 Targeted Follow-Up Cases (`verify57/targeted/`)

Zero passes (`6 failed`, `7 inconclusive`):
- **`failed` (6):** `EmptySuccess`, `PrematureInterruption`, `UnstartedWithHistory`, `WaitWithoutPlaces`, `WrongEndCode`, `WrongRecovery`.
- **`inconclusive` (7):** `DropOneKill` (`Planned disturbance occurred`), `NoDisturbance` (`Planned disturbance occurred`), `NoClock` (`History survives restart`, `Clock calibration`), `Fifth` (5th table rejected), `ShortTimer` (`The duration is that of this attempt`, non-enclosing timer), `FalseLateLaunch` (old rounded input + old handover), `SilentApiGap` (deferred to Q13 + old handover).

## 4. 6 Paired `--record` vs `--no-record` Runs (`PA`, `PB`, `PC`, `PD`, `PE1`, `PF`)

- All 6 `--no-record` runs completed cleanly (`VERDICT no-record-summary`, `F=[]`, `U=[]`, `svc_conns == 0`, `connect_revoked == True`).
- Restart times match closely across both arms (`~0.17–0.38 s`, `PE1` down-hold `0.69 s` vs `0.71 s`).
- `--no-record` reports conservative external HTTP lower bounds and command-end upper bounds (`PA` fast `[22, 30]`, `PD` fast `[30, 30]`, `PF` fast `[24, 30]`), never claiming command `E` as a durable save.

## 5. Unsuitable Historical Recordings (Preserved Untouched, Not Repaired)

- `q08-check/live/` (110 runs, including `g01`/`g02`) and `q08-check/ux/` (29 cases): lack `svc_conns == 0` / `connect_revoked` (handover bug), `vm_clock_samples`, `saved_attempts`, and raw timestamps (`X16/X19/X25/X26` also temporally incoherent).
- `q08-check-2/live/{PD,PE1,PE3}`: superseded by `q08-check-3/live/` recorded with the final 889-line harness.
- `verify57/{first,adapted,targeted}/`: derived from Round-1 templates lacking `method-v5` handover proof and `vm_clock_samples`.
