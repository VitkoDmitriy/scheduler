# Q09 Preliminary Research: Cron Dialect, Intervals, Timezones and DST

**Status:** Preliminary research (Level 2, with a Level-1 escalation on DST/key/backward-lookup correctness below). Nothing is decided.
**Assumption:** Q08 is open. This report assumes no Q08 protection mechanism or crash-recovery change. One interaction to preserve when Q08 closes: async gap-count slicing (Q03) must stay within Q08's restart/save latency budgets (32 ms slices measured in Q03).
**Environment:** Node.js v24.19.0, npm 11.17.0, packages installed in `q09-pre/pkg/`.

## 1. Candidate Comparison (Primary Docs & Installed Source)

| Library & Version | Deps | TS | Dialect | Timezones | Backward lookup (`prev`) | Nonexistent (spring) / Repeated (fall) DST | Maintenance / Issues found |
|---|---|---|---|---|---|---|---|
| **`croner` 11.2.1** ([repo](https://github.com/Hexagon/croner)) | **0** | Native `.d.ts` | 5/6/7-part (`mode: '5-part'`), `L`, `LW`, `W`, `#`, `@daily`, `domAndDow`, `Cron.validate()` with `{field, value}` | IANA via `Intl` | `previousRuns(1, ref)` (**1.37 ms** cold, **0.14–0.31 ms** warm) | Configurable `fixedTimeRule`: `'no-wildcard'` gives Vixie `cron(8)` semantics (fixed runs after gap & once on fall; wildcard/step skips gap & runs twice on fall). **0 anomalies / 0 `next`≠`prev` in Exp 1.** | Active; 11.x fixed Q03's 9.1.0 60-fewer-due-times bug. Accepts `0 0 31 2 *` at validate time (`nextRun()` returns `null` in 3 ms). |
| **`cron-parser` 5.12.0** ([repo](https://github.com/harrisiirak/cron-parser)) | `luxon ^3.7.2` | Native `.d.ts` | 5/6-part, `L`, `LW`, `#`, `H`, `strict` (6-part only); rejects `15W` & `31 Feb` | IANA via Luxon | `prev()` (0.2–13 ms) — **BROKEN on DST!** | Shifts spring gap by +1h via Luxon (`02:30->03:30`); **collapses `30 2,3 * * *` to 1 run**; **`prev()` skips today's shifted run completely!** Crashes on `Australia/Lord_Howe`. | Active, but **15/72 anomalies in Exp 1** violating Q03/Q02 (Level 1). |
| **`cron-schedule` 8.0.1** ([repo](https://github.com/P4sca1/cron-schedule)) | **0** | Native `.d.ts` | 5/6-part (no 5-part-only mode), nicknames; **NO `L`/`W`/`#`** | IANA via `Intl` | `getPrevDate(ref)` (**0.09–1.15 ms**); fastest 1-yr count (**6.07 s**) | Checks `matchesEveryHour` (all 24h): `0 */2 * * *` treated as fixed-time. **0 anomalies / 0 `next`≠`prev` in Exp 1.** | Active, **but parser silently accepts trailing garbage** (`0 0 * * 1foo` -> Mondays; `15W` -> `15`; `1#1` -> every Mon) via `parseInt`. Needs external validator. |
| **`cron` 5.0.1** ([repo](https://github.com/kelektiv/node-cron)) | `luxon`, `@types/luxon` | Native `.d.ts` | 5/6-part, Luxon-based | IANA via Luxon | **None** (`sendAt`/`getNextDateFrom` only) | Forward only | Active; **disqualified** by Q03's cheap latest-due-time requirement after long outages. |

## 2. Targeted Experiments

### Experiment 1: DST transitions, UTC key uniqueness, and `next` vs `prev` agreement (`exp1_dst.mjs`, `exp1_dst.json`)
- **Question:** Across `cron-parser` 5.12.0, `croner` 11.2.1 (`single-value` and `no-wildcard`), and `cron-schedule` 8.0.1, what exact UTC due times and keys are emitted across spring-forward and fall-back in standard zones (`Europe/Berlin`, `America/New_York`) and unusual zones (`Australia/Lord_Howe` 30-min shift, `America/Havana` midnight `00:00` shift), and can any library emit duplicate UTC keys, crash, or disagree between `next()` and `prev()`?
- **How it could change the recommendation:** Any candidate that produces duplicate UTC keys (Q02 promise 4), drops/invents due times, crashes, or disagrees between `next()` and `prev()` (Q03 latest-due acceptance vs forward execution/gap count) must be marked **Level 1** and ruled out or constrained.
- **Result (288 checks = 8 windows × 9 expressions × 4 adapters):**
  - **`croner` 11.2.1 (`single-value` & `no-wildcard`) and `cron-schedule` 8.0.1:** **0** duplicate UTC keys, **0** non-monotonic outputs, **0** `next` vs `prev` mismatches, **0** errors across all 8 windows.
  - **`cron-parser` 5.12.0: 15 anomalies (all 15 of 15 total anomalies!).**
    - Spring-forward `next` ≠ `prev` in `Europe/Berlin`, `America/New_York`, `America/Havana` on `30 2 * * *`, `15 2 * * *`, `15,45 2 * * *`, `30 0 * * *`, `0 */2 * * *`: `next()` shifts nonexistent `02:30` to `03:30` (`01:30Z` Berlin / `07:30Z` NY), while `prev()` called at `01:30:01Z` and `04:00:01Z` skips today and returns yesterday (`2026-03-28T01:30Z`)!
    - `30 2,3 * * *` on spring-forward: `cron-parser` shifts `02:30` onto `03:30` and collapses two due times into 1 (`01:30Z`); `croner-nowild` & `cron-schedule` emit 2 distinct UTC keys (`01:00Z, 01:30Z`).
    - `Australia/Lord_Howe` (30-min DST): `cron-parser` crashes with `Error: Invalid expression, loop limit exceeded` in `CronExpression.js:514` on `0 * * * *`, `0 */2 * * *`, `15 2 * * *`, `15,45 2 * * *` (fall-back) and on `prev()` for `15 2 * * *` (spring-forward), and silently drops 2 due times on `*/15 * * * *`.
  - **DST policy comparison (`croner` `no-wildcard` vs `single-value` vs `cron-schedule`):**
    - `15,45 2 * * *` on Berlin spring-forward: `croner-nowild` & `cron-schedule` collapse both into **1** run at `03:00` (`01:00Z`, unique UTC key); `croner-single` skips both (`0` runs). On fall-back, `croner-nowild` & `cron-schedule` run once (`00:15Z, 00:45Z`), while `croner-single` runs 4 times.
    - `0 */2 * * *` on Berlin spring/fall: `croner` treats step `*/2` as interval (skips gap, runs both fall-back `02:00`s); `cron-schedule` checks `hours.length === 24` so treats `0 */2 * * *` as fixed-time (shifts spring to `03:00` -> 1 h apart from `04:00`; runs once on fall-back -> 3 h apart).

### Experiment 2: 1-year outage `prev()` speed and annual count agreement (`exp2_perf.mjs`, `exp2_perf.json`)
- **Question:** Over full year 2026 in `Europe/Berlin` (`* * * * *`, `*/5 * * * *`, `0 * * * *`, `30 2 * * *`, `0 */2 * * *`), how fast is `prev()` for immediate latest-due acceptance, how fast is full-year gap counting, and did `croner` 11.2.1 fix the 60-fewer-due-times discrepancy observed on `croner` 9.1.0 in Q03?
- **How it could change the recommendation:** If `croner` 11.2.1 still dropped 60 minutes on fall-back or had slow `prev()`, that would disqualify it; if fixed, its zero-anomaly DST + strict validation makes it the front-runner.
- **Result (2026-01-01T00:00Z to 2027-01-01T00:00Z, `Europe/Berlin`):**

| Expression | Annual count (all 3 agree!) | `cron-parser` 5.12 (`prev` / 1-yr count) | `croner` 11.2.1 (`prev` / 1-yr count) | `cron-schedule` 8.0.1 (`prev` / 1-yr count) |
|---|---:|---:|---:|---:|
| `* * * * *` | **525,600** | 12.99 ms / 14.77 s | **1.37 ms / 15.58 s** | **1.15 ms / 6.07 s** |
| `*/5 * * * *` | **105,120** | 0.33 ms / 3.75 s | 0.31 ms / 3.10 s | 0.15 ms / 0.93 s |
| `0 * * * *` | **8,760** | 0.23 ms / 386 ms | 0.14 ms / 261 ms | 0.12 ms / 39.8 ms |
| `30 2 * * *` | **365** | 0.80 ms / 45.8 ms | 0.23 ms / 7.37 ms | 0.09 ms / 2.97 ms |
| `0 */2 * * *` | **4,380** | 0.20 ms / 254 ms | 0.16 ms / 134 ms | 0.16 ms / 24.0 ms |

- `croner` 11.2.1 **fixed** Q03's 9.1.0 bug completely (525,600/525,600 and 8,760/8,760; 3.3x faster than 9.1.0's 52 s).

## 3. Level-1 Findings (Guaranteed Q02 / Q03 Impact)

1. **`cron-parser` 5.12.0 breaks Q03 and Q02 under DST (Level 1):** Its `next()` and `prev()` disagree on every standard spring-forward gap (`Europe/Berlin`, `America/New_York`, `America/Havana`), so after an outage across spring-forward a `prev()`-based scheduler silently drops today's job while forward iteration executes it. It also crashes (`loop limit exceeded`) on valid hourly/2h/fixed schedules in `Australia/Lord_Howe` and silently drops `*/15` due times there. **Recommendation: reject `cron-parser` 5.12.0.**
2. **`cron-schedule` 8.0.1 silent parse corruption (Level 1 if used unvalidated):** Silently parses `0 0 * * 1foo` as Mondays and `0 0 * * 1#1` as every Monday instead of 1st Monday, causing silent wrong due times / wrong keys unless paired with a strict validator.

## 4. Preferred Approach, Weakness, Simplest Alternative, and Reversal Criteria

- **Preferred approach:**
  - **Library & dialect:** **`croner` 11.2.1** (`0` dependencies, native TS), fixed to **`mode: '5-part'`** (standard 5-field Vixie cron: minute, hour, DOM, month, DOW `0–7`, `SUN–SAT`, `JAN–DEC`, nicknames `@daily`/`@hourly`/etc., `L`/`LW`/`W`/`#`, standard Vixie DOM-OR-DOW `domAndDow: false`), **`fixedTimeRule: 'no-wildcard'`** (Vixie `cron(8)` DST semantics, 0 duplicate UTC keys, 0 `next`≠`prev` mismatches). Reject 6-field cron (sub-minute work uses interval schedules). Validate at creation with `Cron.validate(expr, { mode: '5-part', timezone })` **plus** `new Cron(expr, opts).nextRun(now) !== null` (rejects impossible dates like `0 0 31 2 *` in 3 ms).
  - **Timezones:** Optional per-schedule IANA string on cron schedules, **default `'UTC'`**. Accept only `tz === 'UTC' || Intl.supportedValuesOf('timeZone').includes(tz)` (rejects ambiguous abbreviations like `EST` that `Intl` otherwise accepts). All persisted due times and idempotency keys remain UTC ISO-8601 (`<id>/<UTC ISO>`). Keep stored `(first, last, count)` as authoritative history if Node/ICU tzdata or `croner` updates later.
  - **Interval schedules:** Positive integer `interval_ms` (`1000 <= interval_ms <= 31_536_000_000`, i.e. 1 s to 365 d; exact integer ms, no float drift) anchored at UTC `anchor_at = created_at` (optional explicit UTC `start_at` can be decided in Q11; simplest default is `created_at` with first due time `anchor_at + interval_ms`). Reject `timezone` on interval schedules. Due time `k = anchor_at + k * interval_ms` gives `O(1)` latest due time and `O(1)` skipped gap count, immune to DST, and pause never moves the rhythm (Q05).
- **Main weakness:**
  - `croner` 11.2.1's 1-year per-minute gap count takes ~15.6 s (still requires Q03's async sliced counting, though `prev()` takes 1.37 ms so starts are never delayed); also `croner` 11.x is a recent major rewrite, so we should pin the version and keep our DST `next`==`prev` test in CI.
  - Under `fixedTimeRule: 'no-wildcard'`, `15,45 2 * * *` on spring-forward collapses to one `03:00` run (documented behavior, unique UTC key).
- **Simplest alternative:** **`cron-schedule` 8.0.1 + a strict 5-field validator** (e.g., `cron-validate` or rejecting non-Vixie tokens): zero runtime deps if validator is small, 2.5x–6.5x faster gap counting (6.1 s for 1 year per minute), 0 DST `next`≠`prev` anomalies, but lacks `L`/`LW`/`W`/`#`, has no built-in 5-part-only guard, and treats `0 */2 * * *` as fixed-time across DST.
- **What would change my mind:**
  1. A reproducible `next`≠`prev`, duplicate-UTC-key, or crash bug found in `croner` 11.2.1 on any valid IANA zone or 5-part expression (including `L`/`W`/`#` across month/DST boundaries).
  2. A requirement for 6-field sub-minute cron expressions (where `croner`'s `mode: '5-or-6-parts'` still works, though intervals already cover sub-minute needs more cleanly).
  3. Evidence that 15.6 s sliced async gap counting on multi-year per-minute outages causes unacceptable CPU contention (favoring `cron-schedule` + strict validator or exact arithmetic for simple periodic cron expressions).
