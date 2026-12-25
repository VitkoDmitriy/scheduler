# Q08-architect-66 — Paper & Calculation Comparison (`architect-audit`)

**Method:** Pure-Python discrete-event simulation (`compare_all.py`, raw output in `compare_all.txt` and `compare_extra.txt`). **Zero containers ran.** All numbers are `[C]` calculated examples unless marked `[M]` (prior recorded measurements) or `[W]` (worst-case bound).

---

## 1. Head-to-Head Simulation Results (Same Conditions as `R3c`)

Candidates simulated:
- **`AR`** (`architect-review`, `docs/evidence/review-archive/q08/paper/candidate.md`): common release origin, `0.30 s` control reserve, cadence tie-breaker + 50 s fallback, conservative uptime credit `C` (`boot_rel_s - 15`), `W = max(20, min(T+12, C-3))`, Rule 5 no-second-charge release boot, Rule 6 alternating 1-UID rotating exception.
- **`S1`**: growing wait (`0,0,5,10,20...`, cap `T+10`) + only 1 schedule at a time with `strikes >= 2`, pure Q07 `wait_since` order, no cohort snap, no post-recovery hold, no deadline yield.
- **`S1-dl`**: same as `S1`, adding only v7.1 deadline yield on probation so it stops breaching v7.1 deadlines.
- **`R3c`**: `architect-audit` paper candidate (`Q08-architect-audit-28`).
- **`R3c-p1`**: `R3c` + 1-line fix (enter probation at `strikes == 1` when `last_saved IS NULL`).
- **`R3c-top`**: `R3c` + 1-line test (probation gates only schedules at `strikes >= max_active_strikes`).

### 1A. Workloads A–F + `A-swap` (`A-swap` = A with culprit `p = 30 s`, slower than `medium p = 6 s`) `[C]`

| Candidate | Restarts | A | B | C (new rule) | D | F | A-swap |
|---|---|---|---|---|---|---|---|
| **`AR`** | `0.3 s` (all perms) | `4/4` (4 cr) | `5/5` (5 cr) | **`4/8`** (`[5,5,4,4,4,4]`) | `3/3` (3 cr) | `4/4` (4 cr) | **`0/4`** (36 cr, med/long 0) |
| **`AR`** | `0.5–1.2 s` (20) | **`20/20`** (4 cr) | **`20/20`** (5 cr) | **`8/20`** (`[5,5,4,4,4,4]`) | `20/20` (3 cr) | `20/20` (4 cr) | **`0/20`** (26–28 cr) |
| **`S1`** | `0.3 s` (all perms) | `4/4` (5–6 cr) | **`2/5`** (`48.1>48.0`, `med 4<5`) | `8/8` | `3/3` | `4/4` | `4/4` |
| **`S1`** | `0.5–1.2 s` (20) | `14/20` (`med0=17.7`) | **`7/20`** (`med 4<5, row=2`) | `20/20` | `20/20` | `20/20` | `14/20` |
| **`S1-dl`** | `0.3 s` / `0.5–1.2 s` | `4/4` / `14/20` | **`3/5` / `7/20`** (`med 4<5`) | `8/8` / `20/20` | `3/3` / `20/20` | `4/4` / `20/20` | `4/4` / `14/20` |
| **`R3c`** | `0.3 s` (all perms) | `4/4` (5–6 cr) | `5/5` (10–11 cr) | **`8/8`** (`8–13` shorts) | `3/3` | `4/4` (5 cr) | `4/4` |
| **`R3c`** | `0.5–1.2 s` (20) | **`15/20`** (`med0=17.7`) | `20/20` (10 cr) | **`20/20`** | `20/20` | `20/20` | `15/20` |
| **`R3c-p1`** | `0.3 s` / `0.5–1.2 s` | **`4/4` / `20/20`** (5 cr) | `5/5` / `20/20` | `8/8` / **`10/20`** (`long2=59.2`) | `3/3` / `20/20` | `4/4` / `20/20` | `4/4` / `20/20` |
| **`R3c-top`** | `0.3 s` / `0.5–1.2 s` | `3/4` / `10/20` | **`0/5` / `0/20`** | `8/8` / `20/20` | `3/3` / `20/20` | `4/4` / `20/20` | `3/4` / `10/20` |

*Note on Workload C for `AR`:* Under `R0` (unprotected), our simulator also fails C in `4/8` UID orders (`perm 0..3`, when `long1`/`long2` beat `short1..6` at `t = 0`). Because `AR` marks no schedule in C (all periods equal `3 s`, `< 50 s`), `AR` inherits `R0`'s `4/8` vulnerability AND its `0.30 s` reserve trims `perm 1` from `[6,6,6,6,6,7]` to `[6,6,6,6,5,7]`. By contrast, `R3c`'s probation prevents `long1` and `long2` from holding both places simultaneously after 10 s, giving `8–13` completions per short in all `8/8` UID orders.

### 1B. Long-Term `T = 1 h` (7 days, `n = 51` trials incl. adversarial evenly-spaced starts) `[C]`

| Candidate | Mode | `k` | Day 1 / Day 7 crashes | `dl_bad` | `D = 10 min` (`never`, max, ext) | `D = 59.9 min` (`never`, max, ext) |
|---|---|---|---|---|---|---|
| **`AR`** | Perm | 1 | 51–88 / 31–34 | 0 | `0/51`, 39.0m, 34 | `0/51`, 6.1h, 37 |
| **`AR`** | Perm | 2 | 64–160 / 37–40 | 0 | `0/51`, 2.2h, 59 | `0/51`, 9.0h, 79 |
| **`AR`** | Perm | 3 | 105–215 / 41–48 | 0 | `0/51`, 5.1h, 92 | `0/51`, 10.9h, 109 |
| **`AR`** | Rec | 1–3 | 17–95 / 17–48 | 0 | `0/51`, 36m–4.1h, 7–42 | `0/51`, 7.5–14.9h, 13–52 |
| **`S1`** | Perm | 1–3 | 23–62 / 16–39 | **`51/51`** | `0/51` (only by breaching dl!) | `0/51` (only by breaching dl!) |
| **`S1`** | Rec | 1–3 | 17–50 / 15–39 | **`40–51/51`** | `0/51` (breaches dl!) | `0/51` (breaches dl!) |
| **`S1-dl`** | Perm | 1 | 33–34 / 23–24 | 0 | `0/51`, 37.3m, 8 | **`51/51 never`**, ext 175 |
| **`S1-dl`** | Perm | 2 | 42–70 / 24–48 | 0 | `0/51`, 2.2h, 12 | **`51/51 never`**, ext 177 |
| **`S1-dl`** | Perm | 3 | 100–105 / 70–72 | 0 | **`8/51 never`**, ext 177 | **`51/51 never`**, ext 177 |
| **`S1-dl`** | Rec | 1–3 | 17–66 / 16–40 | 0 | `0/51`, 24m–2.2h, 3–7 | `0/51`, 3.2–4.7h, 5–11 |
| **`R3c`** | Perm | 1 | 33–34 / 23–25 | 0 | `0/51`, 37.3m, 8 | `0/51`, 17.1h, 23 |
| **`R3c`** | Perm | 2 | 66–73 / 46–50 | 0 | `0/51`, 66.6m, 10 | `0/51`, 16.2h, 24 |
| **`R3c`** | Perm | 3 | 104–111 / 69–72 | 0 | `0/51`, 109.3m, 12 | `0/51`, 14.1h, 22 |
| **`R3c`** | Rec | 1–3 | 15–66 / 11–38 | 0 | `0/51`, 36–108m, 4–6 | `0/51`, 3.2–4.5h, 5–12 |

### 1C. Targeted Stress Tests `[C]`
- **600 s healthy job + 1 s culprit (`T = 1 h`):** `AR` finishes in `1743 s` (19 starts, 0 dl_bad); `R3c` finishes in `1659 s` (10 starts, 0 dl_bad); `S1` holds culprit **`600.0 s > 25.0 s`** (fails v7.1 deadline).
- **Slow-crashing culprit (`fault = 6 s`) + `D = 3595 s` (`T = 1 h`, 7 d):** **`AR` finishes in `4.1 h` (0 dl_bad, 62 cr/d1)** — **`R3c` starves it (`None` in 7 d, 175 starts)** because `6 s > 5 s` probe headroom.
- **Scaling to `N = 20` active schedules** (`18` short 0.2 s healthy checks + 1 culprit + 1 `3595 s` victim): `AR`'s `2N`-boot rotation takes **`29.2 h` (`44` extra starts)** vs `R3c`'s **`6.0 h` (`13` extra starts)**.

---

## 2. What the Simpler Version (`S1` / `S1-dl`) Fails and By How Much

- **Without deadline yield (`S1`):** Fails **v7.1 culprit deadlines in `51/51` (100%)** of permanent 1 h trials (holding culprits up to `3595 s` instead of `25 s`, and `600 s` instead of `25 s` in the 600 s test). Fails **B (`2/5` at `0.3 s`, `7/20` at `0.5–1.2 s`)** by `0.1 s` on culprit deadline (`48.1 > 48.0`) and by 1–2 missing results on `medium` (`4 < 5`, `row = 2`). Fails **A (`14/20` at `0.5–1.2 s`)** by `0.7 s` (`medium0 = 17.7 s > 17.0 s`).
- **With deadline yield (`S1-dl`, still no cohort snap, no post-recovery hold, pure Q07 order):** Fixes deadline breaches (`0`), **but fails permanent `D = 59.9m` in `51/51` (100%)** for `k = 1, 2, 3` (`0` completions in 7 days, `175–177` wasted starts), fails `D = 10m` in `8/51` for `k = 3`, fails **B (`3/5` at `0.3 s`, `7/20` at `0.5–1.2 s`, `medium 4 < 5`)**, and fails **A (`14/20` at `0.5–1.2 s`, `medium0 = 17.7 s`)**.

---

## 3. Compliance Audit of `architect-review` (`AR`) Against Q02–Q07 and Criterion v7.1

- **Q02:** Changes Promise 1 ("at once") for marked schedules AND adds a `0.30 s` delay to *every* interrupted recovery on every restart (even a single coincidental crash). Preserves at-least-once, unlimited recovery, keys, no-overlap.
- **Q03 & Q03-R2:** Changes both first-start immediacy (marked schedules' new due times wait during an active gate) and Q03's per-schedule independence (shared boot origin, cohort cadence tiering, global UID cursor). Also couples crash protection to **Q09** (nominal cadence is non-constant for irregular cron schedules).
- **Q04 & Q06 (material architecture issue):** `AR` requires a **singleton service-wide cohort transaction** updating the global cursor/phase and all crashed schedules atomically so a lost commit reply cannot advance the cursor twice or split the cohort. Approved Q04 (`ADR 0004`) uses per-schedule lock-first transactions only. That directly hits Q06's reopen trigger (*"locks and uncertain transactions need more than one kind of transaction"*, `DESIGN.md` — acknowledged by `AR`). By contrast, `R3c` stays purely per-schedule lock-first (Cohort Snap reads other rows' `held_until` without locking them; stale reads cannot violate `1 × (T+15s)`).
- **Q05:** Compliant (pause freezes, genuine resume overrides gate keeping streak, duplicate resume is not a new exemption, delete closes).
- **Q07:** Changes eligibility (held schedules excluded); keeps Q07 longest-waiting-first among eligible work, UIDs, cleanup, timeouts, zero places while held.
- **Criterion v7.1:** Meets wait ceiling (`W + 3 <= min(max(25, trouble), T+15)`, `dl_bad = 0`), truthful status, and eventual completion for `k = 1..3` (including `fault = 6 s`). **Weaknesses against v7.1:** (1) cadence heuristic overfits A/B/F and fails `A-swap` (`0/20`, starving healthy `medium` and `long`); (2) Workload C fails `4/8` (`0.3 s`) / `8/20` (`0.5–1.2 s`) depending on UID order, slightly worse than `R0` due to the `0.30 s` reserve; (3) high cold-day crash counts (`51–215`) and extra healthy starts (`37–109` vs `R3c`'s `22–24`, a v7.1 tie-breaker); (4) `2N`-boot rotation slows linearly with unrelated healthy schedules (`29.2 h` at `N = 20`); (5) early reset on clean first attempt fails alternating harmless/lethal sources (noted by `AR`).

---

## 4. Can `R3c` Be Fixed Simply for Slow-Restart Workload A (`17.7 s` vs `17.0 s`)?

- **Tested 1-line fix `R3c-p1`:** Enter probation at **`strikes == 1` if `last_saved IS NULL`** (instead of `strikes >= 2`).
  - **What improves:** Workload **A goes from `15/20` to `20/20`** under `0.5–1.2 s` restarts (and cuts A/F healthy extra attempts to `1–3` / `1`). B, D, F, A-swap stay `20/20`.
  - **What gets worse:** **Workload C drops from `20/20` to `10/20`** under `0.5–1.2 s` restarts (`long1`/`long2` finish at **`59.1–59.3 s > 59.0 s`** because entering probation after Kill 1 at `5 s` instead of Kill 2 at `10 s` adds 1 strike so both hit `w = 10 s` and finish sequentially `41..50..59.2 s`). At `0.3 s` restarts, `R3c-p1` passes C `8/8`.
- **Tested 1-line fix `R3c-top`** (probation gates only `strikes >= max_active_strikes`): **reject** — breaks A (`3/4`), B (`0/5`), and permanent `D = 59.9m` (`51/51 never`).
- **Conclusion:** There is no zero-cost 1-line tweak that eliminates the `17.7 s` (A) vs `59.2 s` (C) trade-off under `~1.0 s` restarts without adding cadence guessing or magic duration thresholds.

---

## 5. Recommendation: What to Measure, and What Would Change My Mind

Given `conditions-delivery.md` §7 (only **3** arms: strongest candidate, simplest credible alternative, unprotected control) and `< 1 day` left:

1. **Strongest candidate to measure: `R3c` + `oom_score_adj = 1000`.**
   - Keeps Q04's per-schedule lock-first transaction (does **not** reopen Q06), has no Q09 cadence dependency, passes `A-swap`, passes C `20/20`, causes **2–4× fewer extra healthy starts** (`22–24` vs `37–109`), half the cold-day crashes, and `O(1)` vs `O(N)` scaling (`6 h` vs `29 h` at `N = 20`).
2. **Simplest credible alternative to measure:**
   - **If both measured candidates must pass the 1 h long-term calculation:** measure **`AR` + `oom_score_adj = 1000`** alongside `R3c` (because `S1` breaches v7.1 deadlines `51/51` and `S1-dl` fails permanent `D = 59.9m` `51/51` and B `7/20`).
   - **If the second slot is specifically the stripped-down ablation (`~35 lines`):** measure **`S1-dl` + `oom_score_adj = 1000`** (explicitly noting its calculated `51/51` permanent `D = 59.9m` and `7/20` B deficits).
3. **Unprotected control:** `R0` (reusing comparable recordings per `conditions-delivery.md` §7).

**What would change my mind (preferring `AR` over `R3c`):**
1. Live Docker restarts in A consistently exceed `~0.8 s` so `R3c` fails A (`medium0 > 17 s`) AND `R3c-p1` fails C (`long2 > 59 s`); **or**
2. Slow-crashing culprits (`fault >= 5 s`, e.g., a gradual memory leak not stopped by `oom_score_adj = 1000`) are required not to starve `D ~ T` (`AR` finished `h3595 + 6 s` in `4.1 h`; `R3c` starved it for 7 d); **and**
3. `AR`'s singleton cohort transaction is verified not to reopen Q06, its cadence rule is accepted (or replaced) despite `A-swap`, and it passes C in the live harness.
