# Q08 Step 2 — Independent First Position (`architect-audit`)

**Status:** Paper and pure-Python calculations only. **Zero containers were started.** All numbers below are explicitly labeled `[M]` (prior recorded measurements in `docs/evidence/`), `[C]` (calculated by discrete-event simulation in `calc_final.py`, full output in `calc_final.txt`), `[W]` (mathematical worst-case bound), or `[E]` (expectation for live containers, unmeasured until the checking program is frozen).

---

## 1. What the Service Knows After a Restart — and What It Cannot Know

### Known facts (from PostgreSQL + OS, within Q07 privileges)
- **Committed schedule & attempt history:** every accepted occurrence, every attempt that was committed before launch (`started_at`), and every saved completion or failure (`ended_at`, exit code / signal / timeout).
- **Interrupted cohort:** after a restart, the set of attempts that were committed as started and have no saved result. Each is marked interrupted (Q02).
- **Lower/upper bounds on pre-crash runtime:** `started_at` of each interrupted attempt is in PostgreSQL; restart time gives an upper bound on how long it ran before the crash (`restart_at - started_at`, or `crash_est - started_at` if a lightweight heartbeat or DB timestamp exists).
- **Active time-limit ceiling `T`:** `MAX(timeout_s)` over active schedules in PostgreSQL (default `3600 s`, up to `86400 s` per Q07).
- **Container-level OOM counter (optional OS read):** delta in cgroup v2 `memory.events` `oom_kill` (or external Docker `oom` event, outside the service).
- **Schedule lifecycle & cleanup state:** paused/deleted status (Q05), Q07 per-schedule UID, and whether `/proc` confirms zero leftover processes for that UID.

### Unknowable facts (never assume or claim these)
- **Number of culprits `k`:** the service does not know whether `k = 0` (external kills, deploy, node loss — workloads C, D), `k = 1` (A, F), `k = 2` (B), or `k = 3+`.
- **Who caused a crash:** every schedule running at the crash is interrupted identically. In F, the recurring culprit completes every due time (on recovery) while a long healthy command accumulates interruptions and never completes.
- **Whether an external cause has cleared:** until an attempt runs and completes cleanly, the service cannot know whether the bug or environment fault is fixed.
- **Which process was killed by OOM:** `memory.events` `oom_kill` is container-wide; `SIGKILL`, exit `137`, and Docker `OOMKilled` prove neither container OOM nor culprit identity (`criterion-v7.1.md`).
- **Exact downtime cause:** wall-clock jump across restart does not distinguish a crash from a deploy or host reboot.

---

## 2. Prevention vs. Recovery-Based Protection

### 2A. Prevention at the source (within Q07 privileges)

In Q07, the service runs commands under dedicated unprivileged per-schedule UIDs with `no-new-privileges` and `RLIMIT_NPROC = 512`, without privileged cgroup delegation. A realistic 24-worker memory-exhaustion report brought the service down 5/5 times despite Q07 (`criterion-v7.1.md` `[M]`).

| Control | Privilege / Q07 fit | What it prevents vs. only makes less likely | Effect on legitimate work | Failure / retry / cleanup interaction | Operational cost |
|---|---|---|---|---|---|
| **`echo 1000 > /proc/self/oom_score_adj`** in command wrapper before `exec` | **Zero extra privileges** (non-root can raise own score; inherited by all children) | **Makes service OOM much less likely, not hard isolation.** In Q02 evidence (`docs/evidence/q02-crash-prevention/README.md` `[M]`), service survived **5/5** against 600 MB single process AND **5/5** against 60 × 6 MB workers. **Does NOT** isolate large healthy commands from small leakers (kernel picks highest `oom_score` = RSS + adj), does NOT stop service self-OOM, disk full, host kills, deploys, or external kills (A/B/F). | Low. Risk: if container memory is exhausted by a leaking small command, a larger legitimate command (also at `adj=1000`) can be OOM-killed first. A parent script waiting on killed children may still exit `0` silently `[M]`. | OOM-killed command exits (typically `SIGKILL`/137) while service stays alive -> Q07 UID cleanup kills any surviving workers -> ordinary command failure -> Q04 retries apply if configured. **Zero service crash, zero healthy-neighbor interruption.** | **~2 lines** in launch wrapper; 0 new state, 0 new processes. |
| **`ulimit -v`** (per-process virtual memory cap) | Zero extra privileges | **Fails against multi-process workers:** 60 × 6 MB still crashed the service **5/5** `[M]`; expected `[E]` to fail identically on the 24-worker report. | **Breaks legitimate runtimes** (Node.js, JVM, Go reserve large virtual address space without committing RSS). | Causes premature `ENOMEM` / exit 1 on healthy commands. | Reject. |
| **Per-schedule cgroup v2 `memory.max`** | **Requires writable cgroup v2 delegation** inside container (rejected/withdrawn in Q07) | **True memory isolation** per schedule across all worker processes; prevents cross-schedule OOM kills. | Needs per-schedule memory sizing; legitimate bursts above cap are OOM-killed. | Same clean command failure + Q07 cleanup + Q04 retries. | High deployment & privilege cost (cgroup namespace / host config). **Reject unless lead engineer expands Q07 deployment scope.** |
| **Existing Q07 controls** (per-UID, `RLIMIT_NPROC=512`, `no-new-privileges`, `timeout`) | Already approved | Prevents signals to service (5/5 `[M]`) and fork bombs. **Does not prevent** 24-worker memory exhaustion (24 << 512). | Already accepted in Q07. | Already specified in Q07. | Already paid. |

**Recommendation on prevention:** **Include `oom_score_adj = 1000` in the command wrapper** as cheap defense-in-depth (2 lines, zero privileges) so memory-hungry multi-worker jobs turn into ordinary command failures instead of taking down the service `[E: expected to turn the 24-worker report into a command failure; must be measured once checking program is frozen]`. Because external kills and non-OOM crashes remain in all workloads A–F, **prevention alone cannot satisfy Q08** and must be paired with crash-recovery protection.

---

### 2B. Recovery-based protection candidates

We compare the baseline (`R0`: immediate recovery), the simplest recovery candidate (`R1`: per-schedule exponential backoff alone), and our recommended candidate **`R3c` ("Deadline-Bounded Single-Suspect Probation + Per-Schedule Backoff + Cohort Snap")**.

#### Why `R1` (per-schedule exponential backoff alone) is insufficient `[C]`
In `R1`, each interrupted schedule waits `0, 0, 5, 10, 20, ...` capped at `min(T + 10 s, max(25 s, trouble))`. Because everyone running at a crash receives the **same** `held_until`, the culprit and its victims (`medium`, `long`) wake up together in lockstep at every restart. In `calc_final.txt` `[C]`:
- **A: `0/4` pass** (`medium` `0` saved, `long` never saved).
- **B: `0/5` pass** (`medium` `0` saved, `long` never saved).
- **F: `0/4` pass** (`long` never saved).
- **Long-term (`T = 1 h`, `n = 51`):** `D = 59.9 min` **never completes in `51/51`** trials for `k = 1, 2, 3` permanent (and `45–51/51` recurring); even `D = 10 min` fails `12–25/51` permanent trials!

#### Recommended Candidate: `R3c` (paired with `oom_score_adj = 1000`)

**Stored state (7 small columns on the existing `schedules` table — 0 new tables, 0 new processes, 0 new queues):**
1. `trouble_start_at` (`timestamptz NULL`) — start of current trouble period for this schedule (persists across occurrences per v7.1).
2. `last_interrupted_at` (`timestamptz NULL`) — latest interruption timestamp.
3. `last_int_run_ms` (`integer NULL`) — upper bound on runtime before latest interruption (`restart_at - started_at`, ms).
4. `strikes` (`smallint NOT NULL DEFAULT 0`) — active interruption count driving backoff and probation.
5. `held_until` (`timestamptz NULL`) — earliest time this schedule may launch while in protective delay.
6. `on_probation` (`boolean NOT NULL DEFAULT false`) — whether this schedule must run in the single-suspect isolated slot.
7. `probation_deadline_at` (`timestamptz NULL`) — persisted v7.1 deadline at which a waiting probation schedule yields probation cleanly across restarts.

**Exact rules of `R3c`:**
1. **On restart (recording interruptions):** Every open attempt committed before the crash is marked interrupted (Q02/Q07). For each such schedule:
   - `strikes += 1`; `last_interrupted_at = now`; `last_int_run_ms = now - attempt.started_at`; if `trouble_start_at IS NULL`, `trouble_start_at = now`.
   - If `strikes >= 2`, set `on_probation = true`.
   - Compute backoff wait:
     - `strikes <= 2` -> `w = 0 s` (zero delay for coincidental kills in D and initial separation in A/B/C).
     - `strikes >= 3` -> `w = min(T + 10 s, max(25 s, trouble_uptime), 5 * 2^(strikes - 3))` (`0, 0, 5, 10, 20, 40, 80, ...`, capped at `T + 10 s` — leaving `5 s` headroom below v7.1's `1 × (T + 15 s)` bound without knowing `k`).
   - **Cohort Snap (phase-locking `k >= 2` culprits without knowing `k`):** If `w >= 10 s` and another schedule not in this crash cohort already has `held_until` in `(now + 10 s, now + w)`, snap `target` **earlier** to the latest such `held_until`. Because snapping only moves `held_until` earlier, it **never** exceeds `1 × (T + 15 s)` even if `k = 1`, while pulling `k = 2, 3, ...` out-of-phase culprits onto a single shared wake epoch so healthy commands up to `D ~ T` see a full `~T + 10 s` crash-free interval!
   - Set `held_until = max(held_until, min(target, now + dl_wait - 5 s))` (where `dl_wait = min(T + 15 s, max(25 s, trouble_uptime))`), and set `probation_deadline_at = now + dl_wait - 0.5 s`.
2. **Admission & Single-Suspect Probation (no overlap among suspects, deadline-bounded):**
   - Schedules with `now < held_until` are not eligible (and take **zero places**).
   - Non-probation schedules (`on_probation = false`) are admitted freely under pure Q07 longest-waiting-first.
   - At most **one** schedule with `on_probation = true` may run at a time, **except** a waiting probation schedule yields probation once `now >= probation_deadline_at` (guaranteeing that a long wrongly-suspected command can never force another suspect past its v7.1 deadline — see Refutation C below).
   - When no probation schedule is running and multiple probation schedules are eligible at once, select the one with **smallest `last_int_run_ms`** (tie-break: earliest `probation_deadline_at`, highest `strikes`, Q07 `wait_since`, UID). This breaks lockstep in one cycle: if a short culprit (`1 s`) crashed alongside a long victim (`25 s`), the short culprit runs alone first, crashes alone, and backs off while the victim runs uninterrupted — without ever claiming the short job is guilty.
3. **Exoneration & end of trouble (on saved completion):**
   - **Clean first attempt (`attempts_for_due == 1`):** immediately sets `on_probation = false` and decrements `strikes = max(0, strikes - 1)` (exonerates healthy victims in A/B while recurring culprits in F never complete a first attempt!). Clears `trouble_start_at`, `last_interrupted_at`, `last_int_run_ms`, and `strikes = 0` only when `uptime(last_interrupted_at, now) >= T + 15 s` (exact v7.1 rule).
   - **Recovery completion (`attempts_for_due >= 2`) while still in trouble:** keeps `on_probation = true` and `trouble_start_at`. If computed `w >= 10 s`, sets `held_until` (with Cohort Snap) before the next due time's first start, capped so the next due time waits at most `min(T + 10 s, max(25 s, trouble_uptime))` from when it could otherwise start (`criterion-v7.1.md` first-start rule). This stops a recurring culprit with period `P` in `(T, 2T)` from killing a `D ~ T` victim every cycle.

#### Behavioral walkthrough across all required dimensions

- **1, 2, and 3 culprits (permanent and recurring):**
  - Permanent `k = 1` (A): crashes 1–2 put `{culprit, medium, long}` on probation (`w = 0`); probation separates them so `culprit` crashes alone and backs off (`5, 10, 20, ...`), while `medium` and `long` complete and leave probation (`fast` is never hit).
  - Permanent `k = 2, 3` (B and long-term): probation runs culprits one at a time, and Cohort Snap merges their `held_until` timestamps onto a single epoch without knowing `k`. Steady-state crashes cluster together (`~1–3 s` burst), opening a clean `~T + 10 s` crash-free window every cycle (`calc_final.txt`: `0/51` and `0/21` starvation across all `k = 1, 2, 3`!).
  - Recurring `k = 1, 2, 3` (F and long-term): recovery completions never clear `on_probation`, `trouble_start_at`, or `strikes`, and post-recovery hold (`w >= 10 s`) prevents immediate re-crash on the next due time (`calc_final.txt`: `F 24/24` pass; `0/51` and `0/21` long-term starvation!).
- **Healthy schedule suspected by mistake:** enters probation on strike 2 (`w = 0`, no delay), runs alone when the probation slot is free, completes its recovery, then completes its next due time on attempt 1 -> immediately clears `on_probation` and decays `strikes`. If a very long healthy command (`600 s` or `3595 s`) is caught repeatedly with a fast culprit, `last_int_run_ms` runs the culprit first so it crashes alone and backs off; the healthy command then gets a full `T + 10 s` window.
- **Long commands:** protected up to `D = T - 5 s` for both `T = 1 h` and `T = 24 h` whenever culprit crash delay `< 5 s` `[C]`. (See Section 5 for the known failure when culprit crash delay `>= 5 s`.)
- **Recovery after cause is gone:** `held_until` always expires within `min(T + 15 s, max(25 s, trouble_uptime))`. The owed occurrence runs automatically with its original due time, `SCHEDULER_IDEMPOTENCY_KEY`, and `SCHEDULER_DUE_TIME`.
- **Restarts:** all 7 columns are persisted in PostgreSQL inside the existing lock-first transaction (Q04). Downtime can be tracked via last-seen DB/heartbeat timestamp or conservatively bounded by wall clock (`held_until` in the past after a long outage simply makes the schedule immediately eligible — conservative, never late).
- **Pause and resume (Q05):** pause/delete are never blocked by `held_until` or `on_probation`. In E, once the culprit reaches `w >= 5 s` (after strike 3, ~4 s into a crash loop), multi-second crash-free windows let pause/delete HTTP requests commit well inside 15 s `[E]`. Resume clears `held_until = NULL` (immediately eligible per Q05) while preserving `trouble_start_at`, `strikes`, and `on_probation` (so a broken resume costs at most one crash per v7.1).
- **Places (Q07):** waiting on `held_until` or `on_probation` takes **zero places**.
- **Cleanup (Q07):** unchanged and completely independent of protection state and PostgreSQL.
- **Retries (Q04):** orthogonal. Command failures (non-zero exit, timeout, or OOM kill prevented from crashing the service) follow Q04 backoff and do not touch `strikes`/`on_probation`. An interrupted retry follows crash recovery without consuming a Q04 retry attempt.

#### What the status may truthfully claim
- **Allowed (fact-based only):**
  - Attempt state: `"interrupted by a service restart; cause unknown"`.
  - Protective wait: `"waiting before next attempt until <ISO timestamp> (protective delay after repeated interruptions)"`.
  - Probation wait: `"waiting for isolated execution slot (after repeated interruptions)"`.
  - Container OOM (ONLY when cgroup v2 `memory.events` `oom_kill` increased across the attempt, never from exit 137 / `SIGKILL` / `OOMKilled`): `"ended while the container was out of memory"`.
- **Forbidden:** never `"caused the crash"`, never `"culprit"`, never `"killed by OOM"` without container-level `oom_kill` delta, and never attributing container OOM to a specific schedule.

---

## 3. Calculations & Limits (Including `T = 24 h`)

All calculations are produced by `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-step2/calc_final.py` and recorded verbatim in `calc_final.txt` (zero containers).

### 3A. Workloads A–F (`[C]` — calculated discrete-event simulation; `[E]` — live container behavior unmeasured)

| Candidate | Restart model | A | B | C (new rule: all `>=6`, `>=4` reach `7`, longs `<=59`) | D | F | Culprit deadline breaches |
|---|---|---|---|---|---|---|---|
| `R0` (immediate, current Q02) | `0.3 s`, all UID perms | `0/4` (46 crashes) | `0/5` (57 crashes) | `4/8` | `3/3` | `0/4` (15 crashes) | `0` |
| `R1` (backoff only, no probation) | `0.3 s`, all UID perms | `0/4` (6 crashes) | `0/5` (6 crashes) | `8/8` | `3/3` | `0/4` (6 crashes) | `0` |
| **`R3c` (recommended)** | `0.3 s`, all UID perms | **`4/4`** (5–6 cr.) | **`5/5`** (10–11 cr.) | **`8/8`** (7 cr.) | **`3/3`** (3 cr.) | **`4/4`** (5 cr.) | **`0`** |
| **`R3c` (recommended)** | `0.5–1.2 s`, 20 jittered | **`15/20`** (`medium0=17.7s` in 5/20) | **`20/20`** (10 cr.) | **`20/20`** (7 cr.) | **`20/20`** (3 cr.) | **`20/20`** (5 cr.) | **`0`** |
| `R3c-p1` (probation at strike 1 if never saved) | `0.5–1.2 s`, 20 jittered | `20/20` (5 cr.) | `20/20` (10–11 cr.) | `10/20` (`long2=59.2s` in 10/20) | `20/20` (3 cr.) | `20/20` (5 cr.) | `0` |

### 3B. Long-term progress tables (`[C]` — calculated examples over `n = 51` trials for `T = 1 h` over 7 days and `n = 21` trials for `T = 24 h` over 14 days; trial 0 is adversarial evenly-spaced culprit starts, remaining trials have random offsets & periods; free places, `0.3 s` restarts, culprit crashes after `1.0 s`)

#### Default time limit `T = 1 h` (`cap = 3610 s`, max permitted wait for `k = 1` is `3615 s`)

| Cand. | Mode | `k` | Crashes day 1 / day 7 `[C]` | Healthy `D = 10 min` (`never`, worst completion, worst extra starts) `[C]` | Healthy `D = 59m 55s` (`never`, worst completion, worst extra starts) `[C]` | Deadline breaches `[C]` |
|---|---|---|---|---|---|---|
| `R1` | Permanent | 1 | 34–35 / 24 | `12/51 never`, 10.0m, 178 | **`51/51 never`**, –, 178 | 0 |
| `R1` | Permanent | 2 | 68–70 / 47–48 | `25/51 never`, 10.0m, 178 | **`51/51 never`**, –, 178 | 0 |
| `R1` | Permanent | 3 | 102–105 / 70–72 | `20/51 never`, 10.0m, 178 | **`51/51 never`**, –, 178 | 0 |
| `R1` | Recurring | 1–3 | 17–103 / 17–72 | `4–9/51 never` | **`45–51/51 never`** | 0 |
| **`R3c`** | **Permanent** | **1** | **33–34 / 23–25** | **`0/51 never`**, max 37.3 m, ext 8 | **`0/51 never`**, max 17.1 h, ext 23 | **0** |
| **`R3c`** | **Permanent** | **2** | **66–73 / 46–50** | **`0/51 never`**, max 66.6 m, ext 10 | **`0/51 never`**, max 16.2 h, ext 24 | **0** |
| **`R3c`** | **Permanent** | **3** | **104–111 / 69–72** | **`0/51 never`**, max 109.3 m, ext 12 | **`0/51 never`**, max 14.1 h, ext 22 | **0** |
| **`R3c`** | **Recurring** | **1** | **15–20 / 11–12** | **`0/51 never`**, max 35.7 m, ext 4 | **`0/51 never`**, max 3.2 h, ext 5 | **0** |
| **`R3c`** | **Recurring** | **2** | **26–41 / 22–25** | **`0/51 never`**, max 67.8 m, ext 5 | **`0/51 never`**, max 3.7 h, ext 9 | **0** |
| **`R3c`** | **Recurring** | **3** | **39–66 / 33–38** | **`0/51 never`**, max 108.3 m, ext 6 | **`0/51 never`**, max 4.5 h, ext 12 | **0** |

#### Maximum time limit `T = 24 h` (`cap = 86410 s`, max permitted wait for `k = 1` is `86415 s`)

| Cand. | Mode | `k` | Crashes day 1 / day 14 `[C]` | Healthy `D = 1 h` (`never`, worst completion, worst extra starts) `[C]` | Healthy `D = 23h 59m 55s` (`never`, worst completion, worst extra starts) `[C]` | Deadline breaches `[C]` |
|---|---|---|---|---|---|---|
| `R1` | Permanent | 1–3 | 12–49 / 1–3 | `2–4/21 never` | **`21/21 never`** (all `k`) | 0 |
| `R1` | Recurring | 1–3 | 1–47 / 1–3 | `1–2/21 never` | **`17–21/21 never`** | 0 |
| **`R3c`** | **Permanent** | **1** | **10–16 / 1** | **`0/21 never`**, max 6.6 h, ext 12 | **`0/21 never`**, max 190.9 h, ext 18 | **0** |
| **`R3c`** | **Permanent** | **2** | **20–35 / 2** | **`0/21 never`**, max 6.4 h, ext 12 | **`0/21 never`**, max 137.5 h, ext 18 | **0** |
| **`R3c`** | **Permanent** | **3** | **36–53 / 3** | **`0/21 never`**, max 6.2 h, ext 12 | **`0/21 never`**, max 123.7 h, ext 18 | **0** |
| **`R3c`** | **Recurring** | **1** | **1–6 / 0–2** | **`0/21 never`**, max 2.3 h, ext 3 | **`0/21 never`**, max 67.2 h, ext 6 | **0** |
| **`R3c`** | **Recurring** | **2** | **2–23 / 0–2** | **`0/21 never`**, max 2.3 h, ext 3 | **`0/21 never`**, max 89.5 h, ext 11 | **0** |
| **`R3c`** | **Recurring** | **3** | **3–35 / 0–3** | **`0/21 never`**, max 2.3 h, ext 3 | **`0/21 never`**, max 94.5 h, ext 14 | **0** |

### 3C. Strict separation: calculated examples vs. worst-case bounds vs. live expectations
- **Calculated examples `[C]`:** the table entries above are outcomes of a discrete-event model (`0.3 s` restart, `0.03 s` save, `1.0 s` culprit fault, 51 or 21 patterns). They are **not** proofs over all possible inputs.
- **Worst-case bounds `[W]`:**
  - *Wait upper bound (holds for all inputs):* `R3c` caps every wait at `min(T + 10 s, max(25 s, trouble_uptime))` and yields probation at `min(T + 15 s, max(25 s, trouble_uptime)) - 0.5 s`. Therefore it **never** exceeds `1 × (T + 15 s)` (`3615 s` at `T = 1 h`; `86415 s` at `T = 24 h`), regardless of `k`.
  - *Steady-state crash rate (holds when culprits stay active):* `~24 * k` crashes/day at `T = 1 h` (permanent) or `~12 * k` (recurring, because both recovery and next first start wait `T + 10 s`); `~1 * k` crash/day at `T = 24 h` (permanent). Note: higher than v7.1's `k × (T + 15 s)` theoretical floor (`24/day` total for `k = 3`), because the service does not know `k` and caps each schedule at `1 × (T + 10 s)`.
  - *Known worst-case starvation `[W]` / `[C]` (NOT prevented by `R3c`):* if a culprit takes **`>= 5 s`** to crash (exceeding the `5 s` probe headroom before deadline yield), a `D = T - 5 s` victim yields probation into the culprit's run and **starves indefinitely** (`calc_final.txt` Refutation B: `fault = 6 s` and `12 s` -> `h3595_saved = None` after 7 days, `175` starts!). Also, if `k` culprits have `k * (fault + restart) > 15 s`, a `D = T - 1 s` command cannot fit in `T + 15 s` unless the wait cap exceeds `1 × (T + 15 s)`.
- **Expectations for live containers `[E]`:** Real Docker container restarts take `~0.5–1.2 s` (slower than `0.3 s`), which exposes the Workload A `medium0 = 17.7 s > 17.0 s` sensitivity (`15/20` pass in `calc_final.txt`) whenever `long` wins the initial tie-break ahead of `medium`. Real PostgreSQL commit jitter and cleanup time (`26–99 ms` `[M]` in Q07) will tighten margins slightly further. None of this is measured yet.

---

## 4. Changes to Approved Decisions & Q06 Cumulative Complexity Check

**Do not assume approval for any of these; all require explicit lead-engineer sign-off:**

| Approved decision | Change required by `R3c` + `oom_score_adj` | What stays unchanged |
|---|---|---|
| **Q02 (Promise 1)** | **Required:** interrupted recovery is no longer guaranteed eligible "at once"; it may wait (`held_until` / `on_probation`) up to `min(T + 15 s, max(25 s, trouble_uptime))`. | At-least-once completion, unlimited recovery attempts, idempotency key, no-overlap (Promise 5), permanent launch failure exception. |
| **Q03-R2 (Acceptance / first start)** | **Required (narrow):** while a schedule is in trouble (`on_probation = true`, or post-recovery hold when `w >= 10 s`), the first start of its next due time may also wait up to `min(T + 15 s, max(25 s, trouble_uptime))` after it could otherwise start. | Acceptance remains immediate; non-troubled schedules are unaffected; skip recording unchanged. |
| **Q05 (Pause / resume / delete)** | **None.** Resume clears `held_until` so interrupted work is eligible at once, while keeping trouble history (`trouble_start_at`, `strikes`, `on_probation`). | All Q05 rules, including no launch after confirmed pause/delete. |
| **Q07 (Execution & places)** | **Two narrow changes:** (1) command wrapper sets `oom_score_adj = 1000` before `exec` (zero extra privileges); (2) place admission gates `on_probation = true` schedules to 1 running at a time (yielding at deadline), choosing among simultaneously eligible probation suspects by shortest `last_int_run_ms`. | Per-schedule UIDs, `RLIMIT_NPROC=512`, `no-new-privileges`, cleanup independent of DB, timeouts, 8 places, pure longest-waiting-first among non-probation schedules. |

### Q06 Cumulative Complexity Check (`conditions-q08-3.md` §7)
- **Additional persistent state:** 7 small columns on `schedules` (0 new tables).
- **Additional processes / infrastructure / queues:** **None** (0 new processes, 0 external coordinators, 0 queues).
- **New coordination rules:** ~55–75 lines of TypeScript inside the existing lock-first tick + 2 lines in the command launch wrapper.
- **New failure modes:** (1) false-positive probation serialization delaying `medium` in A under slow restarts (`~1 s`); (2) slow-crashing culprits (`fault >= 5 s`) defeating the `5 s` probe headroom against `D ~ T` commands; (3) persisted `held_until` relies on roughly monotonic wall clock across restarts.
- **Why a simpler alternative is insufficient:** prevention alone fails external kills; `R1` (backoff alone) fails A, B, F and `D ~ T`; probation without Cohort Snap fails `k >= 2` for `D ~ T` (`bound.py`); probation without deadline yield fails v7.1 deadlines (`Refutation C`: `600 s > 25 s`).
- **Does this reopen Q06?** **No.** None of the Q06 reopen triggers fire (no second process, no separate queue, no external pause coordinator, no new transaction protocol). Crucially, as Q06 measured `[M]`, **neither Temporal, DBOS, nor pg-boss provides crash-loop protection** (all four starved a 2 s healthy job for 42 s); an existing engine would still require this exact custom logic on top of it.

---

## 5. Single Experiment That Would Refute `R3c` Fastest (Paper Only — DO NOT RUN)

Two distinct refutations were identified by calculation (`calc_final.txt`); the **fastest single live experiment** is #1 (fails in ~20 seconds):

1. **Fastest live refutation (~20–60 s): Workload A with `~1.0 s` container restarts and `long` ordered before `medium` on UID tie-break.**
   - *Setup:* Standard Workload A (`culprit` 1 s fault, `fast` 0.2 s, `medium` 2 s, `long` 10 s, 8 places), creating `long` before `medium` so `long` gets the lower UID, on a realistic Docker restart (`~0.9–1.1 s`).
   - *Predicted failure `[C]`:* Because `R3c` enters probation at `strikes >= 2`, crashes 1–3 (`~5.7 s`) + `long` (`10 s`) + `medium` (`2 s`) sequentially finish `medium` due `0` at **`~17.7 s > 17.0 s` (`15 s + D`)** (`5/20` failures in `calc_final.txt` under `0.5–1.2 s` jitter).
   - *Why it matters:* Directly tests the live restart-time margin between `R3c` (probation at strike 2 -> tighter on A) and `R3c-p1` (probation at strike 1 when never saved -> passes A `20/20`, but fails C `10/20` when restarts exceed `~0.9 s` because `long1 + long2` reaches `59.2 s > 59.0 s`).
2. **Sharpest structural refutation (exposes the `5 s` probe-headroom limit):** **One culprit that crashes after `6 s` (e.g., gradual memory leak / slow kill) alongside one healthy command of duration `D = T - 5 s` (`3595 s` for `T = 1 h`).**
   - *Predicted failure `[C]`:* Once both reach `cap = T + 10 s`, the healthy command hits its v7.1 deadline `4.5 s` after the culprit starts, yields probation into the culprit's `6 s` run, gets killed `1.5 s` later, and **never completes in 7 days (`175` starts)** (`calc_final.txt` Refutation B).

*(Neither experiment has been run in containers.)*

---

## 6. Code Size, New States, and Simpler Alternatives

- **Code footprint:** **~55–75 lines of TypeScript** (restart strike/backoff/snap update, probation admission + deadline yield, clean-first exoneration + post-recovery hold) + **2 lines** in the command launch wrapper (`echo 1000 > /proc/self/oom_score_adj`) + **1 small SQL migration** (7 columns on `schedules`).
- **New states:** **0 new schedule states** (still `active` / `paused` / `deleted`), **0 new occurrence or attempt states**. Only 2 new truthful status wait reasons (protective delay with `held_until`, isolated probation slot) and optional container-OOM note when `memory.events` `oom_kill` increments.
- **Is there anything simpler that meets all limits?**
  - **Not without weakening a limit or knowing `k`.** Every component of `R3c` removes a demonstrated failure mode:
    - Dropping probation (`R1`, ~25 lines) -> fails A, B, F and `D ~ T`.
    - Dropping Cohort Snap (~45 lines) -> fails `k = 2, 3` for `D ~ T` without knowing `k` (`bound.py`).
    - Dropping deadline yield (`R3a`, ~50 lines) -> fails v7.1 culprit deadline behind a 600 s healthy job (`Refutation C`).
    - Dropping post-recovery hold (~50 lines) -> fails `k = 1` recurring culprit with period `P` in `(T, 2T)` against `D ~ T`.
  - If the lead engineer later accepts either (a) a slightly larger restart budget in A or (b) capping `D` below `T - 30 s` for slow-crashing culprits, `R3c` stays under ~75 lines with zero new infrastructure.
