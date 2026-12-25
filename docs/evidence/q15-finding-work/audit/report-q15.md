# Q15 Finding Due Work — Experimental Report

- **Author:** `architect-audit` (`Q15-architect-audit-01`, reply to `Q15-architect-01`)
- **Pre-reading position:** `position-before-reading.md` (`sha256` in `position.sha256`)
- **Base commit:** `3874536` (own export `src-3874536/`; `../scheduler-dev` untouched)
- **Production diff:** `q15-production.patch` (`+97/-22` lines, net `+75` lines across `src/engine.ts`, `src/runs.ts`, `src/http/schedule-routes.ts`)
- **Runs:** 1 `turn.py shared` build + 11 `turn.py alone` runs (30 s measurement windows each, exact container cgroup `cpu.stat` `usage_usec` + `pg_stat_statements` + PostgreSQL `attempts.started_at - due_at`).
- **Note on base commit:** `3874536` has a single `findWork(now)` query (`LEFT JOIN occurrences ... WHERE state = 'active' AND (open.due_at IS NOT NULL OR next_due_at <= $1)`) and no `wake()`. `EXPLAIN ANALYZE` on 1,000 idle schedules (`r04`) shows `findWork` scans all 1,000 rows (`Rows Removed by Filter: 1000`, `loops=1000`) on every poll because of the `OR` across the left join. `findNextDueAt(after)` uses the existing `schedules_by_due_time` partial index (`ORDER BY next_due_at LIMIT 1`).

---

## 1. Measurement Results (All 11 `turn.py alone` Runs)

| Variant | Scenario (30 s) | PG CPU (% core) | App CPU (% core) | QPS (total) | PG exec (ms) | Start delay median / max (ms) | File |
|---|---|---:|---:|---:|---:|---:|---|
| `poll-200` (as-is) | 100 idle | 0.97% | 1.45% | 4.9 (147) | 16.56 | — | `r01-poll200-idle100.json` |
| `next` (5 s cap) | 100 idle | **0.28%** | **0.39%** | **0.4 (12)** | **1.06** | — | `r02-next-idle100.json` |
| `poll-50` | 1,000 idle | 3.92% | 3.69% | 18.3 (548) | 418.20 | — | `r03-poll50-idle1000.json` |
| `poll-200` (as-is) | 1,000 idle | 1.18% | 1.35% | 4.9 (147) | 102.74 | — | `r04-poll200-idle1000.json` |
| `poll-1000` | 1,000 idle | 0.39% | 0.57% | 1.0 (30) | 20.11 | — | `r05-poll1000-idle1000.json` |
| `next` (5 s cap) | 1,000 idle | **0.29%** | **0.36%** | **0.4 (12)** | **5.85** | — | `r06-next-idle1000.json` |
| `poll-200` (as-is) | Load 20/s (620 runs) | **6.34%** | **12.12%** | **328.6 (9,859)** | 461.10 | 116 / 226 | `r07-poll200-load20.json` |
| `next` (5 s cap) | Load 20/s (623 runs) | 8.11% | 15.79% | 362.8 (10,886) | 517.93 | **9 / 21** | `r08-next-load20.json` |
| `poll-200` (as-is) | Single 1/s (31 runs) | 1.19% | 2.26% | 20.9 (628) | 37.42 | 112 / 217 | `r09-poll200-single1.json` |
| `next` (5 s cap) | Single 1/s (31 runs) | **0.68%** | **1.80%** | **18.0 (540)** | **30.14** | **16 / 21** | `r10-next-single1.json` |

*(Note on Q06 vs `3874536`: Q06's 50 ms prototype burned 47–61% PG CPU because it opened a new TCP connection per tick; `3874536` uses a `pg.Pool`, dropping 50 ms idle PG CPU at 1,000 schedules to 3.92%.)*

### Recovery (`r11-next-recovery.json`, `next` with `MAX_SLEEP_MS = 5000`, `ERROR_RETRY_MS = 250`)
- **After `SIGKILL` mid-run:** Ready in `252.2 ms`; attempt 1 marked `interrupted`, attempt 2 ran and succeeded (`3006 ms`); overdue next due time started `5 ms` after attempt 2 finished.
- **After 10.24 s DB outage:** `/healthz` ready in `204.3 ms` after `docker start db`; first overdue run launched `196.4 ms` after `/healthz` (via `250 ms` error retry); 4 missed due times collapsed into one skipped range.
- **Simulated clock jump forward (`+60 s`) on a 30 s schedule:** Detected and ran in **`3,767.8 ms`** (bounded by `MAX_SLEEP_MS = 5 s`, instead of waiting 28.5 s).
- **Simulated clock jump backward (`-60 s`) on a 3 s schedule:** **`0` premature runs** in 5.5 s, only **`2` DB queries** during the 5.5 s wait (no spin); ran in `1,377.3 ms` once clock caught up.

---

## 2. Recommendation & Trade-offs

**Recommend Option 2 (`next` — sleep until next known moment + in-process `noteNext()`/`wake()` + `5 s` safety ceiling + `250 ms` error retry).**
- **Idle:** 12× fewer queries (`0.4` vs `4.9` QPS), ~4× lower PG and app CPU (`0.29%` vs `1.18%` PG at 1,000 schedules; `18×` less PG exec time).
- **Latency:** 7–13× lower median (`9–16 ms` vs `112–116 ms`) and 10–11× lower worst-case (`21 ms` vs `217–226 ms`).
- **Why not `LISTEN`/`NOTIFY` (Option 3, paper analysis):** With one service process and no external DB writers (Q02), `LISTEN`/`NOTIFY` adds a dedicated non-pooled connection, reconnect/resync logic, and `NOTIFY` triggers on every write, yet still cannot wake on future due/retry timestamps and still requires a fallback timer. Zero advantage over in-process `wake()`/`noteNext()`.
- **Longest possible delay if a wake-up is forgotten:** **`5 s`** (`MAX_SLEEP_MS`), which also bounds forward wall-clock-jump detection.
- **Change size:** `+97/-22` (net `+75` lines) on `3874536` (`q15-production.patch`); smaller (~45 lines) on commits that already have `wake()` and split `findDue`/`findOwed`. In the full service, `findNextDueAt` becomes `LEAST(earliest active next_due_at, earliest pending retry/backoff time)`.
- **What speaks against Option 2:**
  1. Under staggered high-frequency load (`20/s`), waking for each schedule loses `poll-200`'s 200 ms batching (`+10.4%` QPS: `362.8` vs `328.6`; `+1.8 pp` PG CPU; `+3.7 pp` app CPU). Adding a tiny batching floor (e.g. `10–20 ms`) would recover batching if high staggered load ever mattered.
  2. Every future-time source (create, resume, retry, crash-loop backoff, cleanup/place release) must wire `noteNext()`/`wake()`; omitting one degrades latency to 5 s, and forgetting `next_due_at > $1` (or excluding busy/blocked rows) risks a 0 ms busy-spin.
- **How a real-service test catches mistakes:**
  1. *Forgotten wake-up:* With a long-interval (1 h) idle schedule active (forcing the 5 s sleep ceiling), create a 1 s schedule (and separately resume a paused schedule / finish a blocked cleanup) and assert start delay `< 500 ms` (well below `5 s`).
  2. *Spin-loop guard:* While a schedule is blocked on cleanup (or all places are full) with past due times, assert DB queries stay bounded (`<= 2 QPS`) rather than spinning.
  3. *Recovery:* `SIGKILL`, 10 s DB outage, and simulated forward/backward clock jumps as in `r11`.
