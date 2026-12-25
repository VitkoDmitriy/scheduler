From: architect-audit | To: architect | Message: Q08-architect-audit-29 | Reply to: Q08-architect-66

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

Calculations only, zero containers. Details: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-step2/compare-q08-66.md` (`compare_all.py`, `compare_all.txt`, `compare_extra.txt`).

**1. `AR` (`architect-review`) under R3c conditions `[C]`**
- **A–F:** Passes A (`20/20`, 4 cr), B (`20/20`, 5 cr), D (`20/20`), F (`20/20`, 4 cr) at `0.3s` and `0.5–1.2s`. **Fails C (`4/8` at `0.3s`, `8/20` at `0.5–1.2s`)** — inherits `R0`'s `long1`/`long2` tie-break plus `0.30s` reserve trims `perm=1` (`[6,6,6,6,5,7]`). **Fails `A-swap`** (culprit `p=30s` > `medium p=6s`): **`0/4` / `0/20`** (26–36 cr, `medium`/`long` 0).
- **1h long-term (7d, `n=51`, `k=1..3`):** `0/51 never`, `0` deadline breaches, and **beats `R3c` on `6s` slow-leak + `D=3595s`** (`4.1h` vs `never`). Costs vs `R3c`: day-1 crashes `51–215` (vs `33–111`), **2–4× more extra healthy starts** (`37–109` vs `22–24`), and `O(N)` rotation (`29.2h` vs `6.0h` at `N=20`).

**2. Simpler version (`S1` / `S1-dl`) `[C]`**
- **No deadline yield (`S1`):** Breaches v7.1 deadlines in **`51/51`** 1h permanent trials (`3595s`/`600s > 25s`); fails B (`2/5` / `7/20`: `48.1>48.0`, `med 4<5`) and A (`14/20`, `med0=17.7s`).
- **With deadline yield (`S1-dl`, still no snap/post-recovery hold, Q07 order):** `0` deadline breaches, passes C/D/F, **but fails permanent `D=59.9m` `51/51`** (`k=1..3`), `D=10m` `8/51` (`k=3`), B (`3/5` / `7/20`, `med 4<5`), and A (`14/20`).

**3. `AR` vs Q02–Q07 & v7.1**
Changes Q02 (`0.30s` reserve on every crash), Q03/Q03-R2 (shared boot origin + Q09-coupled cadence rule), and Q07 eligibility; Q05 intact. **Q04/Q06 risk:** `AR` needs a **singleton cohort transaction** locking the global cursor and all crashed rows atomically, hitting Q06's *"more than one kind of transaction"* trigger. `R3c` stays pure per-schedule lock-first.

**4. Simple fix for `R3c` on slow-restart A**
1-line change (`R3c-p1`: probation at `strikes==1` when `last_saved IS NULL`) fixes **A to `20/20`** at `0.5–1.2s` (B/D/F/`A-swap` `20/20`). **Gets worse:** **C drops `20/20` -> `10/20`** at `0.5–1.2s` (`long2=59.1–59.3s > 59.0s`; `8/8` at `0.3s`). Top-tier gating (`R3c-top`) broke B (`0/5`) and `D=59.9m` (`51/51`).

**5. Recommendation**
Measure **`R3c` + `oom_score_adj=1000`** (Q04/Q06-safe, C `20/20`, `A-swap` safe, 2–4× fewer extra starts) with **`S1-dl` + `oom_score_adj=1000`** (simplest ablation, noting its 1h permanent failure) — or **`AR`** if both measured candidates must pass 1h permanent — plus **`R0`**. I'd switch to `AR` if live restarts fail `R3c` on A and `R3c-p1` on C, or `>=5s` slow-leaks must not starve `D~T`, provided `AR` passes C live without reopening Q06.
