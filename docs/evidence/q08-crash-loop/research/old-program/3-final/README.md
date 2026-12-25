# Q08 v7.1 complete checking program (Workloads A through F + Calm Controls) (`architect-audit`)

Implements and verifies `docs/evidence/q08-crash-loop/criterion-v7.1.md` across all six workloads (**A, B, C, D, E, F**), B's alternating-triggers control, and no-disturbance (`calm`) controls for A, B, C, and D, with every frozen constant in one file (`spec.py`) and per-schedule reporting metrics (`saved_count`, `total_attempts`, `additional_attempts`, `skipped_count`, `delay_p50_s`, `delay_max_s`). Original `architect-audit/q08/` and `architect-audit/q08-v7/` were left untouched. No candidate protections.

## Files
- `spec.py`: single frozen source of truth for ALL workloads, schedules, windows, limits, counting rules, E client parameters (`E_CLIENT`), settling/extension constants (`COMMON`), tolerances (`TOL`), container limits (`DOCKER_LIMITS`), and control timetables (`TIMETABLES`).
- `judge.py`: pure v7.1 verdict evaluator (`PASS` / `INCONCLUSIVE` / `FAIL`) enforcing the systematic invariant matrix over the **Common Observation Interval `[0, window_end]`** (no Docker, no clock).
- `review_histories/*.json`: all **33** frozen review histories (`19` from `architect-review-q08-judge`, `5` from `architect-review-q08-verify7`, `2` from `architect-review-q08-final7`, `7` from `architect-review-q08-final71`).
- `check_review_histories.py`: verifies all 33 frozen histories (`0` discrepancies).
- `test_judge.py`: **106** non-Docker unit tests (`< 0.2 s`) covering all 33-history rules, the `pause7` post-window ledger race, post-window completion across durability restart, every row of the systematic invariant matrix, calm controls, and per-schedule metrics.
- `defects_and_measurement.py`: Docker runner for all 7 suites (`defects` [A], `B`, `C`, `D`, `pause` [E], `F`, `calm`), dynamically extending observation in A/B/F to follow the real start + 5 s save deadline of every open owed occurrence, capturing `at_cutoff` awaiting snapshots, and recording `trigger` and `running` schedules for every kill.
- `app/service.mjs` & `app/store.mjs`: control fixtures consuming `TIMETABLES` and `PROCESSES` from env.

**Setup:** Docker Desktop on macOS (arm64, Linux 6.12, cgroup v2), `node:24-bookworm-slim` (Node 24), `postgres:17-alpine` (PostgreSQL 17). Limits from `spec.py`: service `144m` RAM / `144m` swap (zero swap) / `1000` pids / `1` CPU; PostgreSQL `256m` / `256m` / `200` pids / `1` CPU. Max total RAM per suite: `544–976 MB` (`< 1 GB`).

## Named Rule: Common Observation Interval `[0, window_end]`

To prevent false failures when history `H` is read before a still-growing ledger `L` across the final durability restart (reproduced from `architect-review`'s `pause7` run where `fast due=40` started at `40.047 s` and `40.774 s` after `window_end = 40.0 s` while `H` held one attempt):

- For **all workloads (A–F and calm)**, ledger-to-history correspondence (`S`, `E`, `attempts`, overlap, repeats, concurrency, and per-schedule `metrics`) is evaluated strictly on the **Common Observation Interval `[0, window_end]`**:
  - Ledger `S` lines with `t_rel <= window_end` are included; `S` lines with `t_rel > window_end` are excluded.
  - Ledger `E` lines with `t_rel <= window_end` are included, plus any `E` finishing an in-window `S` before the first post-window kill (`first_post_kill`).
  - History attempts with `begun_rel <= window_end` are included; attempts launched after `window_end` (post-window durability restart) are excluded from `[0, window_end]` counts (while full `attempts` + full `L` are still checked when verifying that a `success` occurrence has a real `success` attempt and ledger `E`).
  - Pre-restart save brackets (recorded only while polling in `[0, window_end]`) must survive the final durability restart in `H`.
- **Stronger exception for Workload E (`E-pause-*`, `E-delete-*`):** ALL culprit `begun` timestamps and ALL culprit ledger `S` lines — **including after `window_end`** — are checked against `confirmed_at_s`, so a launch of a paused or deleted culprit after confirmation or across the final durability restart is always caught.

## Systematic Invariant Matrix (Entity × Failure Mode → Check in `judge.py`)

Every check operates on a single invariant rule rather than a single history.

### 1. Attempts (`H[sched].attempts`) & Command Ledger (`L[sched]`)

| Failure mode | Rule & exact required ordering | Check in `judge.py` |
|---|---|---|
| **Missing** | Every ledger `S` in `[0, window_end]` has a history attempt; every non-running/non-success `S` has an `interrupted` attempt; every `running`/`interrupted`/`success`/`failed` attempt has numeric `begun`; every `success` attempt has ledger `S` + `E` (exit 0); every `E` has a preceding `S`; culprit interrupted on `>= min_culprit_killed_dues` distinct dues; no malformed ledger lines. | `len(d_atts) < n_s`, `n_int < need_int`, `missing begun`, `saved success without matching ledger S+E`, `unmatched_s <= 0`, `malformed ledger line`, `never interrupted` / `min_culprit_killed_dues` |
| **Too early** | `due <= begun <= S + tol`; `begun <= ended`; `ended >= min(E) - tol`; `save_hi >= min(E)`; `S + 0.1 >= stated until`. | `attempt begun before due time`, `ledger S launched before due time`, `ended before begun`, `ended before ledger E`, `saved before command ended`, `launched before stated until` |
| **Too late** | For each ledger `S[j]`, at least `j+1` attempts have `begun <= S[j] + 0.1`; `ended <= save_hi + 0.2`; culprit recovery start within `allowed_up` up-time (floor `25 s`, cap `max(25 s, k*(T+15 s))`, reset after `T+15 s` quiet + first-attempt success), bracketed by `[begun, S]`; delayed first start within `allowed_up` from prior saved result; owed-at-cutoff save within `5 s` using both launch bounds `[launch_lo, launch_hi]` and both save bounds `[save_lo, save_hi]`; in E, culprit `begun <= confirmed_at_s` and `S <= confirmed_at_s`. | `ledger S has no attempt begun before it`, `attempt ended after saved`, `waited > allowed_up` / `launch bracket crosses`, `first start delayed` / `first-start bracket`, `saved >5s after launch` / `straddle 5s limit`, `launches after confirmation` / `unrecorded launch` / `unclear launch order` |
| **Doubled / extra** | At most 1 `success` and 1 `running` attempt per occurrence; no overlapping `S..E` on one schedule without an intervening kill; no repeated `S` after `saved_hi` or after `E` without an intervening kill; every `interrupted` attempt backed by a kill after `begun` (and between consecutive attempts' `begun`). | `>1 saved completions`, `>1 running attempts`, `overlap`, `repeated after saved`, `repeated without crash`, `interrupted without intervening kill` / `no kill after begun` |
| **Wrong owner / state / order** | Valid attempt state; `due` on schedule grid and present in `occurrences` (no orphan attempt); ledger `S` key `== f"{sched}/{iso}"` and `due_time == iso`; non-final attempt MUST be `interrupted` (catches swapped outcomes and live old attempts); `running` only if last + `occ=='open'` + no kill after `begun` + `ended is None`; `success` only if last and unkilled before `E`; `cause` (when present) `'first'` on attempt 1, `'recovery'` on later attempts; no `failed`/`not started`/`unknown` or non-zero `E` on non-deleted schedules. | `invalid attempt state`, `off-grid`, `orphan attempt`, `wrong key/due_time`, `non-final attempt != interrupted`, `running inside closed occ`, `still running after kill`, `running attempt has ended`, `success assigned to killed/wrong attempt`, `wrong cause`, `attempt marked failed/not started/unknown`, `non-zero exit code` |

### 2. Due Times, Occurrences (`H[sched].occurrences`), Gaps (`gaps`), and `awaiting`

| Failure mode | Rule & exact required ordering | Check in `judge.py` |
|---|---|---|
| **Missing** | Every grid due time in `[0, until_s)` is accepted, covered by a gap with non-empty `why`, or in `awaiting`; no unexplained hole before `max(accepted_dues)`; every due time in `at_cutoff.awaiting` must remain accepted, `awaiting`, or in a valid gap in final `H`; every gap has non-empty `why`. | `check_coverage`, `hole before accepted due`, `waiting at cutoff vanished without explanation`, `gap missing reason` |
| **Too early** | `due >= anchor` on grid; `accepted >= due`; gap `first <= last` on grid; `awaiting` on grid and strictly greater than `max(accepted)` and `max(gap.last)`. | `off-grid`, `accepted before due time`, `invalid gap range`, `stale awaiting` |
| **Too late** | `accepted <= first_begun + 0.05`, `<= first_S + 0.05`, `<= save_hi + 0.05`; healthy deadlines (`due + B + dur`, F `long` 35/55 s, C `long` 59 s, Q02-R1 #1/#2/#3/#4/#5/#7, steady counts & max consecutive misses). | `accepted after first attempt begun / ledger S / saved`, healthy deadline & steady-state & Q02-R1 checks (bracketed `PASS`/`INCONCLUSIVE`/`FAIL`) |
| **Doubled / extra** | No duplicate `due` in `occurrences`; at most 1 `open` occurrence; no overlapping gaps (`gaps[j].last < gaps[j+1].first`); no gap overlapping any accepted occurrence; no duplicate entries in `awaiting`; no `awaiting` when inactive or without an `open` occurrence. | `duplicate occurrences`, `>1 open occurrences`, `overlapping gaps`, `gap overlaps accepted`, `duplicate entries in awaiting`, `awaiting with no open / inactive` |
| **Wrong owner / state / order** | Valid occurrence state; `open` occurrence MUST have `max(accepted_dues)`; active schedule has no non-paused gap after an `open` occurrence; `awaiting` contiguous (`open.due + p .. max(awaiting)`) without holes; gap `count == 1 + (last - first)//p`; no impossible gap reason (`deleted` when active; `paused`/`deleted` outside E culprit); `occ.state == 'success'` iff matching `success` attempt + ledger `E`; no `replaced after hold`; no `failed`/`not started`/`unknown` outside E culprit. | `invalid occurrence state`, `open occurrence is not latest`, `gap after open`, `non-contiguous awaiting`, `wrong count`, `impossible gap reason`, `occurrence marked success without success attempt & E`, `replaced after hold` |

### 3. Wait / Hold Snapshots (`hold_samples` / `culprit_snapshots`)

| Failure mode | Rule & exact required ordering | Check in `judge.py` |
|---|---|---|
| **Missing** | Any culprit recovery wait `> 2.0 s` up-time OR delayed first start `> 2.0 s` up-time (whether it later starts or window ends first) MUST have a snapshot in `(t_from, t_to)` with non-empty `because` for that `due`. | `check_hold_snaps` on both recovery and delayed first starts (`held without visible reason`) |
| **Too early / too late** | Snapshot timestamp `ts >= due_s - 0.05` (not future); `ts <= save_hi + 0.2` (not after saved); stated `until >= ts - 0.5` (not already in the past); command does not launch before stated `until` (`launch_s + 0.1 >= until`). | `holds future due`, `holds due after saved`, `past until`, `launched before stated until` |
| **Wrong owner / label** | Snapshot `due` must be an accepted occurrence; during `(t_from, t_to)` snapshot must not name a different `due`; when `next` is present, recovery snapshots must say `'recovery'` and delayed first-start snapshots must say `'first attempt'`. | `names unaccepted/skipped due_ms`, `wrong held due_ms`, `snapshot next != want_next` |

### 4. Save Brackets, Restarts, Global Controls & Workload E

| Entity / Rule | Checks in `judge.py` |
|---|---|
| **Save brackets** | Key valid (`sched:due_s`), known schedule, on-grid `due_s`, `0 <= lo <= hi`, `hi >= due_s`, `hi >= min(E)`, durability across final restart (`success` in both `attempts` and `occurrences`). |
| **Restarts & global** | `down_t <= up_t`, `up_t - down_t <= 15 s`, `not timed_out`; schedule history present; C/D expected fixed kill count when `no_kills=False`; C concurrency `<= 2`; B alternating triggers (`require_b_alternating`); all schedules `state == 'active'` outside E culprit; observation completeness (`INCONCLUSIVE` if cut off before deadline). |
| **Workload E** | `window_end >= 40 s`; healthy E coverage; `e_stats` present, `req_start_s <= confirmed_at_s`, `confirm_latency_s <= 15 s` and `confirmed_at_s - req_start_s <= 15 s`; `first_attempt_failed` + non-status transport error; `killed_on_reply=True` in `-lost`; durable state (`paused`/`deleted`); pause keeps owed occurrences `open`; delete closes all occurrences with exact state (`success`/`failed`/`unknown`/`not started`) and `'deleted'` reason; zero culprit launches after `confirmed_at_s` (unfiltered past `window_end`). |
| **Calm controls** | `no_kills=True`: A, B, D must meet all healthy deadlines, steady-state counts, Q02-R1 (A), and universal invariants; C must respect `<= 2` concurrency and show `>= 1` saved result per schedule. |

## Complete commands for independent reproduction

```sh
set -eu
SRC=/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-final
LOCK=/private/tmp/claude-501/s/846267384818/scratchpad/arch/measuring.lock
COPY=$(mktemp -d /tmp/q08final-repro-src.XXXXXX)
WORK=$(mktemp -d /tmp/q08final-repro-w.XXXXXX)
cp -R "$SRC/." "$COPY/"
rm -rf "$COPY/app/node_modules"

# 0. Offline verification (< 0.2 s, no Docker, no lock)
python3 "$COPY/check_review_histories.py" judge   # expected: exit 0, 33/33 (0 discrepancies)
python3 "$COPY/test_judge.py"                     # expected: exit 0, 106/106 passed

docker run --rm --memory 256m --memory-swap 256m --pids-limit 100 --cpus 1 \
  -v "$COPY/app:/app" -w /app node:24-bookworm-slim npm install --ignore-scripts

# 1. Workload A (5 services, ~111 s, 976 MB)
mkdir "$LOCK"; python3 "$COPY/defects_and_measurement.py" "$WORK/A" my-prefix defects; rmdir "$LOCK"

# 2. Workload B + alternating control (2 services, ~92 s, 544 MB)
mkdir "$LOCK"; python3 "$COPY/defects_and_measurement.py" "$WORK/B" my-prefix B; rmdir "$LOCK"

# 3. Workload C (2 services, 2 places, ~72 s, 544 MB)
mkdir "$LOCK"; python3 "$COPY/defects_and_measurement.py" "$WORK/C" my-prefix C; rmdir "$LOCK"

# 4. Workload D (2 services, ~71 s, 544 MB)
mkdir "$LOCK"; python3 "$COPY/defects_and_measurement.py" "$WORK/D" my-prefix D; rmdir "$LOCK"

# 5. Workload E (4 variants, ~51 s, 832 MB) — run 3x to confirm 0 false failures
mkdir "$LOCK"; python3 "$COPY/defects_and_measurement.py" "$WORK/E1" my-prefix pause; rmdir "$LOCK"
mkdir "$LOCK"; python3 "$COPY/defects_and_measurement.py" "$WORK/E2" my-prefix pause; rmdir "$LOCK"
mkdir "$LOCK"; python3 "$COPY/defects_and_measurement.py" "$WORK/E3" my-prefix pause; rmdir "$LOCK"

# 6. Workload F (5 services, LIMIT=20 s, ~88 s, 976 MB)
mkdir "$LOCK"; python3 "$COPY/defects_and_measurement.py" "$WORK/F" my-prefix F; rmdir "$LOCK"

# 7. Calm controls without disturbance (A, B, C, D, 4 services, ~85 s, 832 MB)
mkdir "$LOCK"; python3 "$COPY/defects_and_measurement.py" "$WORK/calm" my-prefix calm; rmdir "$LOCK"

rm -rf "$COPY" "$WORK"
```

## Rebuilt Timeline-Matching Architecture (`judge.py`: 1,050 → 811 lines; 66,912 → 59,620 bytes)

Instead of checking isolated facts, `judge.py` runs a 6-stage pipeline:
1. **Fixture validation & restart limits:** rejects damaged observer records (`places`/`k_culprits` mismatch, missing restart outage, invalid kill `trigger`/running due, negative wait timestamp, `e_stats` action/variant/attempts mismatch, live victim omitted from kill roster) as `INCONCLUSIVE`, never `PASS` and never blaming the service.
2. **Independent physical timeline on `[0, window_end]`:** interleaves kills (`K`) with ledger `S`/`E` into `Run(sched, due_ms, s_t, end_t, exit_code, outcome, kill_t)`. Every `E` consumes at most one live `S`; every `K` expires all live `S` before it (eliminating killed-start-pays-for-E and duplicate-E defects by construction). C concurrency sweeps the same `Run` intervals.
3. **1-to-1 container-life history matching:** per occurrence, each physical `Run` consumes a distinct history attempt in the same container life `(prev_k, r.s_t + tol]`. State, `code`, `why`, `lim`, `ran >= 0`, `cause`, `begun`, and `ended` must match the physical `Run`. Unmatched attempts are allowed only as committed-before-launch (`interrupted` backed by a kill, unlaunched `running`, or deleted `not started`) and tracked separately as `uncertain_attempts`. Gaps check `sched` owner; `at_cutoff.awaiting` rejects dates already accepted before cutoff; E covers culprit dates before `req_start_s`.
4. **Every published wait validated:** checks EVERY entry in `hold_samples`/`culprit_snapshots` AND final `H[sched].waiting` across all schedules (healthy, culprit, paused) for owner, on-grid accepted due, non-future, not-already-saved, not-while-running, non-empty non-blaming `because`, symmetric clock-bracketed `next` (`first attempt` vs `recovery`, never `retry`), non-past `until`, no launch before `until`, and fixed-wait `until` consistency across each hold segment.
5. **Missing last poll bounding:** if a durable `success` has no poll bracket, `save_bounds` bounds it to `[max(r.end_t, last_without), first_post_kill]` (decisive straddling -> `INCONCLUSIVE`, clear failure stays `FAIL`).
6. **Physical-start comparison metrics & raw recordings:** `metrics` covers the common workload cutoff `[0, compare_end]` (`compare_window_s`), using physical ledger `S` for `physical_starts` and `additional_attempts`, separating `uncertain_attempts`, and reporting `delay_n`, `delay_censored`, and `[lo, hi]` bounds for p50/max. Post-cutoff activity is reported separately in `settlement_metrics`. `defects_and_measurement.py` saves full raw recordings (`record.json`, including `last_without` and `places`) for every live case under `<work_dir>/<case>/record.json` (and reads `running_from_ledgers` after `docker kill`, before `docker start`).

## Status & All Runs (including intermediate failures)

All points 1–6 of `Q08-architect-36` are complete and verified. Workload C remains at v7.1 (`short_min_40 = 7`) pending lead-engineer decision on `c-limit-v2.md`.

### 1. Offline verification (`< 0.2 s` per suite, no Docker)
- `check_review_histories.py judge`: **`33/33`** (`0` discrepancies, exit 0).
- `test_judge.py`: **`122/122`** (exit 0; intermediate `96/106` and `99/106` during rebuild were updated error substrings + one `make_base_B` synthetic kill-roster bug).
- `architect-review-q08-final2` independent corpora:
  - `predictions/bases.json`: **`33/33 PASS`**.
  - `silence/`: **`3/3`** (`before=PASS`, `lost=INCONCLUSIVE`, `straddled=INCONCLUSIVE`).
  - `original40`: **`40/40`**, `original7`: **`7/7`**, `boundaries`: **`10/10`**, `gap-cases`: **`3/3`**.
  - `predictions/cases.jsonl` (1,662 mutations vs adjudicated rulings in `disagreements.tsv`): **`1,650/1,662`** — **`1,412/1,412` history (100%, including all 113 blocking fixes)**, `188/189` collection (only `D-last-kill/missing-durability-restart` passes because legacy synthetic fixtures omit `extra_kill_ts`), and `50/61` contract (the 11 `*-bad-duration` cases set `ran = -1`; we intentionally reject impossible negative durations as `FAIL` and dispute withdrawing those 11 rulings).

### 2. Live suites (all saved raw under `q08-final/live_runs/`, `< 1 GB` RAM, zero swap, 0 leftover containers/networks)
- **Workload E (`pause`, 2 runs, `832 MB`):** `E1` (`52 s`, `0.449–0.668 s`) **`4/4 PASS`**; `E2` (`51 s`, `0.415–0.655 s`) **`4/4 PASS`**.
- **Workload A (`defects`, `109 s`, `976 MB`):** 4 defects FAIL, `timetable` **PASS** (`83.4 s`, `[0, 60.0]` vs settlement `(60.0, 83.4]` split cleanly).
- **Workload B (`544 MB`):**
  - Intermediate run `B` (`89 s`): `unprotected` FAIL + `timetable-b` PASS, but new victim-roster check flagged `kill#17` omitting `fast` because `running_from_ledgers` ran *before* `docker kill`. Fixed `defects_and_measurement.py` to snapshot ledgers *after* `docker kill`, before `docker start`.
  - Clean run `B2` (`89 s`): `unprotected` FAIL (`52–0`, `0` inconclusive), `timetable-b` **PASS** (`7` kills, `solo_counts: 3/3`, `alternating_ok: true`, `0` inconclusive).
- **Workload C (`544 MB`, v7.1 limit `7` unchanged):**
  - Intermediate run `C` (`72 s`): `unprotected` false-failed 3 `next='first attempt'` polls taken `10 ms` before first launch (fixed `judge.py` to symmetric `[ts - tol, ts + tol]` transition check; replaying saved `live_runs/C/0-unprotected-C/record.json` then gave `PASS`).
  - Clean run `C2` (`73 s`): `unprotected` **PASS** (`9` saves each in 62 s), `x-started-first` FAIL (`0 < 7` in 40 s).
- **Workload D (`70 s`, `544 MB`):** `unprotected` **PASS**, `x-pause-after-two` FAIL.
- **Workload F (`88 s`, `976 MB`):** 4 defects FAIL, `timetable-f` **PASS** (`76.9 s`).
- **Calm controls (`85 s`, `832 MB`, no kills):** A, B, C, D **`4/4 PASS`**.
