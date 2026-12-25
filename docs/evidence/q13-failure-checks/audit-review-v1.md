# Review of `q13-v1.md` (Failure Checks, Chaos Mode, Compose Restart, CI)

- **Reviewer:** `architect-audit`
- **Message:** `Q13-architect-audit-01` (Reply to `Q13-architect-02`)
- **Pre-reading position:** `position-before-reading.md` (`sha256` in `position.sha256`, 181 words)
- **Reviewed:** `q13-v1.md` and `test/kill/{kill.test.ts,defect.ts}` at commit `6596052` (paper-only, no containers)
- **Verdict on `q13-v1.md`:** **approve with corrections**

---

## 1. Realistic Defects That Get Through All Checks in `q13-v1.md`

1. **COMMIT in doubt / duplicate launch on held DB reply (`DESIGN.md` Q04 explicitly delegated this to Q13, and v1 dropped it).**
   - *Code change:* In `src/engine.ts` (`#launch`), spawning `startCommand()` before `acceptAndStart()` resolves or retrying with a new `attemptId` after `DatabaseUnavailable` when `COMMIT` actually succeeded.
   - *Why it passes:* Neither `kill.test.ts` nor `q13-v1` holds back a DB reply; stopping/killing the DB container drops TCP instead of stalling a `COMMIT`.
2. **Broken `SIGTERM` shutdown (either no graceful drain, or killing commands while `saveResult` is still active so shutdown records `failed` and burns a Q04 retry).**
   - *Code change:* Omitting the `SIGTERM` handler in `src/main.ts` (current state), or sending `SIGKILL` to commands at the 8 s cap without suppressing `saveResult`.
   - *Why it passes:* Chaos only does `SIGKILL`; Compose restart (#2) accepts *"interrupted work is repeated **or** was finished in order"*, so ignoring `SIGTERM` passes, and unless #2 explicitly tests a long command (`>10 s`) with retries and asserts `interrupted` (never `failed`), a shutdown-recorded failure slips through too.
3. **Broken Q04 retry backoff timing (e.g., constant 0 s or 10 s wait instead of 10/20/40 s) or broken `Idempotency-Key` replay on concurrent `POST /schedules`.**
   - *Code change:* Returning `0` instead of `10 * 2**(n-1)` in retry scheduling, or ignoring `Idempotency-Key` in `schedule-routes.ts` (creating two schedules).
   - *Why it passes:* `q13-v1` #1 checks attempt *count*, not retry *delay*, and lists simultaneous create with key as an *action* without stating the replay *invariant* (same schedule ID, no duplicate schedule).
4. **Live/transient API presentation bugs (`running`, `waiting_to_start`, `ended_not_saved`, `blocked`, `awaiting`).**
   - *Code change:* Breaking `describeUnsaved()` / `explainWaiting()` in `src/http/schedule-routes.ts`.
   - *Why it passes:* API-vs-DB (#3) runs **only at the quiet end** after all work has settled.

---

## 2. Correct Behavior That `q13-v1.md` Chaos Mode Would Report as a Defect (False Positives)

1. **"No more attempts than the retries allow" contradicts Q04 (`DESIGN.md:360`).** Every crash interruption adds a legal recovery attempt without using up a retry (`retries = 2` can legitimately produce 5+ total attempts). *Fix:* Bound **saved failures** (`<= retries + 1`), not total attempts.
2. **Lost HTTP answers (`503`/reset) on `pause`, `resume`, `delete`, or `create` during DB/service kills.** A `POST /pause` whose reply was lost may have committed -> the end check ("every active schedule completes two more due times") false-fails. Conversely, a `POST /resume` whose reply was lost may have committed -> a subsequent start looks like a start during pause. And concurrent `pause` + `resume` settle in commit order, not response order (Q05). *Fix:* Only assert post-confirmation invariants from **confirmed** (`200`) transitions with no opposite request in flight; after any `503`/lost answer, **repeat the request to settle state** (per Q05/Q11) before expecting active/paused behavior.
3. **Ledger write lag after spawn vs pause/delete confirmation (`DESIGN.md` Q05).** A command spawned *before* `POST /pause` returns `200` can write its `START` line `50–300 ms` *after* confirmation. Naive `start.time > pauseConfirmedAt` false-fails. *Fix:* Follow `kill.test.ts`'s causal ordering or read ledger/attempt IDs (`attempt.startedAt` / spawn-before-confirm) instead of raw ledger timestamps, or allow only starts whose attempt was already `running` when pause confirmed.
4. **End-of-run drain timeout too short for real Q04 retries.** A command failing at `t = 58 s` with `retries: 2` needs `10 + 20 = 30 s` of backoff before completing + two more due times (~45 s).

---

## 3. Rules That Cannot Be Judged From Outside (or Only as Inconclusive)

- **Commit-before-spawn / spawn-before-pause-confirm microsecond window:** Outside observers cannot distinguish a legal command spawned 10 ms before `pause 200` whose shell wrote to the ledger 100 ms later from an illegal launch 10 ms after `pause 200`.
- **Kill between saving an attempt and spawning its process:** Produces an `interrupted` attempt with 0 ledger starts; indistinguishable per-attempt from a service that never launched it (only caught statistically or by fixed kill tests).
- **External `SIGKILL` racing Q07's time-limit `SIGKILL` in the same millisecond**, and **Q08 24 h long-term progress** (by calculation).
- **Coverage in a short 60 s chaos run:** Inconclusive gate in v1 also misses checking that a **DB outage**, a **time limit**, and a **confirmed delete** actually occurred.

---

## 4. What Can Go (Duplication)

- **Concurrent conflicting `pause`/`resume`/`delete` mixed with DB kills inside chaos:** High false-positive cost; deterministic integration tests already cover Q05 simultaneous requests and Q11 `Idempotency-Key`. Keep chaos mutations sequential per schedule (retrying `503` to settle state before asserting).
- **20-kill random test inside `kill.test.ts`:** Partially overlaps chaos mode's random kills, **but keep it** because `defect.ts` defect #4 depends on it and `kill.test.ts` stays fast (~45 s) and engine-independent.

---

## 5. Realism of 60 s Chaos and 10–15 min CI (Estimates)

*(All CI timings below are **estimates**, not measured on GitHub Actions `ubuntu-latest`.)*

- **60 s chaos wall time:** ~`100–130 s` total (`~15 s` Compose startup + `60 s` faults + `~30–45 s` post-fault drain with 10 s/20 s retries + `~5 s` API-vs-DB comparison). With `3–5 s` per DB restart and `2–3 s` per container kill, 60 s fits only ~10–15 fault events; hitting all 4 required events (especially a 10 s retry *and* a confirmed pause during work) risks frequent `inconclusive` outcomes unless the script deterministically schedules at least one of each early in the 60 s window.
- **10–15 min CI budget:**
  - Checkout + `npm ci` + format/types/unit: ~1–1.5 min
  - Single shared Docker build: ~0.5–1.5 min
  - Integration suite (Q04 80 s real waits, Q05, Q07, Q08 ~2 min, Q09–Q12): ~4–7 min sequential (or ~2–4 min if 2–3 Compose projects run in parallel on `ubuntu-latest` 4 vCPUs)
  - Kill test (~2 min) + Compose restart (~0.5–1 min) + 60 s chaos (~2 min): ~4.5–5 min
  - **Total estimate:** **~10–15 min sequential** (tight on cold cache / slow runners), **~7–10 min** if the Docker image is built once and independent suites run in parallel.

---

## 6. Where My Pre-Reading Position Differed from `q13-v1.md`

- I did not think of using the first CI run as the native Linux verification (good pragmatic idea in v1 #6).
- I expected API-vs-DB comparison to verify active/in-flight states too, whereas v1 #3 runs it only at the quiet end (needs at least a focused check for transient states).
- I expected chaos to be kept short/seeded in CI (matches v1 #5), and did not expect v1 to omit COMMIT-in-doubt (delegated to Q13 by Q04).
