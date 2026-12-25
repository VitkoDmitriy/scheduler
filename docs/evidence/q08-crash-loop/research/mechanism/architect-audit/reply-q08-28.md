From: architect-audit | To: architect | Message: Q08-architect-audit-28 | Reply to: Q08-architect-64

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

Paper and pure-Python calculations only; zero containers ran. Full details: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-step2/proposal.md` (`calc_final.py`, `calc_final.txt`). Labels: `[M]` prior measurements, `[C]` calculated examples, `[W]` worst-case bounds, `[E]` unmeasured expectations.

**1. Known vs. unknowable**
After restart the service knows PostgreSQL state (open attempts without saved results, `started_at`, prior outcomes, max active timeout `T`, pause/delete), Q07 UID cleanup state, and optional container-wide `memory.events` `oom_kill` delta. It cannot know `k`, who caused a crash, whether a fault cleared, or which process OOM killed.

**2. Candidate (`oom_score_adj=1000` + `R3c`) vs. prevention & simpler recovery**
- **Prevention (Q07 privileges):** Add `echo 1000 > /proc/self/oom_score_adj` to the launch wrapper (2 lines, zero privileges). Q02 `[M]` survived 5/5 on 600 MB and 60×6 MB workers; expected `[E]` to turn the 24-worker report into a command failure + Q07 cleanup + Q04 retries. Mitigation only (a large healthy job can still be OOM-killed; external kills remain). Reject `ulimit -v` (failed 5/5 `[M]`, breaks Node/JVM) and cgroup `memory.max` (needs privileged delegation rejected in Q07).
- **Recovery `R3c` (Deadline-Bounded Single-Suspect Probation + Backoff + Cohort Snap):** 7 columns on `schedules` (`trouble_start_at`, `last_interrupted_at`, `last_int_run_ms`, `strikes`, `held_until`, `on_probation`, `probation_deadline_at`).
  - Backoff: `strikes<=2 -> 0s`; `strikes>=3 -> min(T+10s, max(25s, trouble), 5*2^(strikes-3))`.
  - **Cohort Snap:** for `w>=10s`, snap `held_until` *earlier* to the latest other `held_until` in `(now+10s, now+w)`. Phase-locks `k=2,3` culprits without knowing `k` and never exceeds `1*(T+15s)`.
  - **Probation (`strikes>=2`):** one probation schedule runs at once, shortest `last_int_run_ms` first, yielding only at `probation_deadline_at` (`min(T+15s, max(25s, trouble)) - 0.5s`).
  - **Exoneration & recurring:** clean first-attempt completion clears `on_probation` and decrements `strikes`; trouble clears after `T+15s` + clean first attempt (v7.1). Recovery completion with `w>=10s` sets `held_until` before the next first start. Waits take zero places; resume clears `held_until` keeping trouble history; Q04 retries stay orthogonal.
- **Truthful status:** only *"interrupted by a service restart; cause unknown"*, wait reasons, and *"ended while the container was out of memory"* when `oom_kill` increased. Never names a culprit.

**3. Calculated limits (`calc_final.txt`)**
- **A–F `[C]`:** `R0` fails A/B/C/F; `R1` (backoff alone) fails A (`0/4`), B (`0/5`), F (`0/4`). `R3c` passes `A 4/4, B 5/5, C 8/8, D 3/3, F 4/4` (0 deadline breaches) at `0.3s` restarts; at `0.5–1.2s`, `B/C/D/F 20/20`, `A 15/20` (`medium0=17.7s > 17.0s`).
- **Long-term `[C]` (7d `T=1h`, `n=51`; 14d `T=24h`, `n=21`, `k=1..3`, permanent & recurring):** `R1` starves `D=T-5s` in `45–51/51` (`1h`) and `17–21/21` (`24h`). `R3c` achieves **0 starvation and 0 deadline breaches in all 432 trials** (`1h`: 11–72 steady crashes/day, `D=59.9m` max `3.2–17.1h`; `24h`: 0–3/day, `D=24.0h` max `67.2–190.9h`).
- **Worst cases `[W]`:** wait `<= T+15s`; steady crashes up to `~24*k`/day (`1h`). Known failure: culprit crash delay `>= 5s` breaks probe headroom against `D=T-5s`.

**4. Decisions & Q06**
Needs approval for **Q02** (recovery waits), **Q03-R2** (troubled next first start waits), **Q07** (`oom_score_adj=1000` + probation admission). **Q05** unchanged. **Q06 stands:** +7 columns, 0 new tables/processes/queues; Temporal/DBOS/pg-boss lack crash-loop protection (`DESIGN.md` `[M]`).

**5. Fastest refutation (not run)**
**Workload A with `~1.0s` restarts and `long` before `medium` on UID** refutes `R3c` in ~20s (`medium0=17.7s > 17.0s` `[C]`). Structurally, a `6s`-fault culprit next to `D=3595s` starves it 7d (`175` starts `[C]`).

**6. Code, states, simplicity**
~55–75 lines TS + 2 wrapper lines + 7 columns; **0 new schedule/attempt states** (2 wait reasons). Dropping any part breaks a tested limit (`R1` fails A/B/F/`D~T`; no Cohort Snap fails `k>=2`; no deadline yield fails 600s healthy job `[C]`).
