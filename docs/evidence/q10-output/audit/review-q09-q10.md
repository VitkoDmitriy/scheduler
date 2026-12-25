# Q09 v1 & Q10 v1 Focused Review (`architect-audit`)

Date (UTC): 2026-12-25. Pre-reading Q10 position sealed before reading either proposal: `position-before-reading.md` (SHA-256 in `position.sha256`).

---

## Step 2 Experiment: `exit` Without Wait vs. `exit` + Max 100 ms Wait (`exp_exit_wait.mjs`)

**Environment:** `node:24-bookworm-slim` (`Node v24.24.0`, Linux arm64, 2 CPUs, 384 MiB RAM, no swap, `--network none`, `--init`), executed under `/private/tmp/claude-501/s/846267384818/scratchpad/arch/measuring.lock` (acquired before `docker run`, released immediately after; total runtime `5.67 s`).
**Setup:** 8 concurrent commands, `48` ends per kind and variant (`384` total runs), 8 KiB tail ring buffer per stream.
- `short_fail`: writes marker line to `stderr`, exits 1.
- `flood_64m_sh`: shell writes 32 MiB `stdout` + 32 MiB `stderr` (64 MiB total) + marker line on `stderr`, exits 1.
- `flood_64m_bin`: single Node process writes 32 MiB `stdout` + 32 MiB `stderr` + marker line on `stderr` via `writeSync`, calls `process.exit(1)`.
- `detached_holder`: spawns `setsid sleep 30` inheriting both pipes, writes marker line to `stderr`, exits 1; cleanup sends `SIGKILL` to holder immediately at `child.on('exit')` (as in Q07).

*(Note: an initial macOS/darwin dry run masked the race with `0/48` missing under `kqueue`; running on Linux `node:24-bookworm-slim` exposed the real `epoll`/`SIGCHLD` race.)*

| Kind | Variant | Ends | Missing last stderr line | Hit 100 ms cap | Wait ms (p50 / p95 / max) | Min bytes read |
|---|---|---:|---:|---:|---|---:|
| `short_fail` | `no_wait` | 48 | **40 / 48 (83%)** | 0 | 0.00 / 0.00 / 0.04 | 0 |
| `short_fail` | `wait_100ms` | 48 | **0 / 48** | 0 | 1.40 / 3.62 / **3.76** | 25 |
| `flood_64m_sh` | `no_wait` | 48 | **1 / 48** | 0 | 0.00 / 0.00 / 0.00 | 67,014,336 |
| `flood_64m_sh` | `wait_100ms` | 48 | **0 / 48** | 0 | 0.04 / 0.13 / **0.23** | 67,108,889 |
| `flood_64m_bin` | `no_wait` | 48 | 0 / 48 | 0 | 0.00 / 0.00 / 0.00 | 67,108,889 |
| `flood_64m_bin` | `wait_100ms` | 48 | **0 / 48** | 0 | 0.00 / 0.37 / **2.60** | 67,108,889 |
| `detached_holder` | `no_wait` | 48 | **40 / 48 (83%)** | 0 | 0.01 / 0.03 / 0.71 | 0 |
| `detached_holder` | `wait_100ms` | 48 | **0 / 48** | 0 | 3.74 / 6.98 / **7.89** | 25 |

**Result:** **Hypothesis confirmed.** Without a wait on Linux Node 24, `short_fail` and `detached_holder` lost the final stderr line in **83% (`40/48`)** of runs (and `flood_64m_sh` lost ~94 KiB including the marker in `1/48`). Waiting up to 100 ms for both streams to end reduced losses to **`0/192`** with **`0` timeouts** and a worst-case wait of **`7.89 ms`**.

---

## Step 3A. Review of Q09 v1

**Verdict: Approve with minor corrections.**

### Answers to the three specific points
1. **No names (`MON-FRI`), macros (`@daily`), or `L`/`W`/`#`:** Acceptable — preference only, not a blocker. Rejecting `MON-FRI` is a small migration friction for users pasting Vixie crontabs, but because creation fails loudly with an explicit error naming what is allowed (`1-5`), there is no silent wrong schedule. **Small clarification needed:** state explicitly whether day-of-week allows `0-6` only or also `7` for Sunday (`Croner 11.2.1` accepts both `0` and `7`).
2. **DOM and DOW cannot both be restricted:** **Agree.** Eliminates the classic Vixie-OR vs. AND dialect bug cleanly at creation time.
3. **No `Intl.supportedValuesOf` list:** **Agree** (`America/Nuuk` and `Europe/Kyiv` work in `Intl.DateTimeFormat`). **Required correction (verified in Node 24):** `new Intl.DateTimeFormat('en-US', { timeZone })` in Node 24 **accepts** `'+02:00'`, `'-05:00'`, `'EST'`, `'GMT'`, and `'Etc/GMT+2'`! Point 3 therefore needs an explicit syntactic rule *before* calling `Intl`: accept only `'UTC'` or an `Area/Location` name containing `/` (and excluding `Etc/GMT...`), then verify with `Intl.DateTimeFormat`.

### What could be left out
- Nothing material; Q09 v1 is already concise and minimal.

### What to test on the finished service (Q09)
- Rejections at creation: `+02:00`, `EST`, `Etc/GMT+2`, `MON-FRI`, `@daily`, `0 0 31 2 *`, and DOM+DOW both restricted (`0 9 15 * 1`).
- Acceptance of `UTC`, `America/Nuuk`, `Europe/Kyiv`.
- DST transitions: spring-forward gap (`*`/step skips missing time; fixed time shifts to first valid instant, collapsing duplicates to one) and fall-back repeated hour (`*`/step produces two distinct UTC due times/keys; fixed time runs first copy only).
- Boundary match: exact due-time millisecond (`cut-off + 1 ms` backward search includes the exact due time), plus interval rhythm invariance across pause, restart, and DST.

---

## Step 3B. Review of Q10 v1

**Verdict: Approve with minor corrections.**

### Assessment
- **Matches our pre-reading position** on separate stdout/stderr bounded tails, raw `bytea` storage (avoids PostgreSQL `TEXT` rejecting NUL bytes and split UTF-8 prefixes), preserving all Q02/Q04/Q05 run facts without automatic history deletion, keeping interrupted attempts as `"not available"` (never `"empty"`), and the `exit` + max 100 ms stream wait (strongly validated by Step 2 above: `40/48` lost -> `0/48` lost, max `7.89 ms`).
- **Required minor corrections / clarifications:**
  1. **Destroy/close pipes at 100 ms:** When the 100 ms cap expires with a stream still open (e.g., an unkillable leftover process), explicitly destroy/close the service's read ends before saving so neither memory nor file descriptors leak while cleanup continues, and mark `output_incomplete = true`.
  2. **Idempotent pruning + frozen snapshot on retry:** Freeze the 8 KiB snapshots before the first save attempt (so Q04 commit-in-doubt retries save identical bytes without growing memory), and in the result transaction clear output for *all* ended attempts beyond the newest 100 for that schedule (not strictly "the 101st row"), so repeated/concurrent saves never leave stale output behind.
  3. **Explicit Q07 approval:** Point 7 accurately flags the small Q07 wording change (up to 100 ms delay before saving when a leftover process holds streams open, while cleanup still begins at `exit`); present it explicitly for lead-engineer sign-off.

### What could be left out
- Separate `"decision to start"` and `"start"` timestamps per attempt if launch is already committed immediately before `spawn` (Q03-R2); one launch-commit timestamp plus an established-launch marker is simpler unless needed for Q10 debugging.

### What to test on the finished service (Q10)
- **Short failure + 64 MiB output + detached stream-holding process** on Linux Node 24: final stderr line is present, detached process does not delay saving past ~100 ms (and sets `output_incomplete` if intentionally kept alive > 100 ms without cleanup).
- **Binary / NUL (`\x00`) and split multi-byte UTF-8** at the 8 KiB tail boundary: saves cleanly as `bytea` and renders safely over HTTP with `truncated = true`.
- **101st ended attempt** for a schedule: oldest output becomes `"no longer kept"` (distinct from `"empty"` and interrupted `"not available"`), and history remains readable after schedule deletion (Q05).
- **Interrupted attempt & SIGKILL:** interrupted attempt shows no end/duration and `"not available"` output; external `SIGKILL` without timeout is never labeled `"time limit"`.
