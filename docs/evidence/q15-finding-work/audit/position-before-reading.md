# Q15 Finding Due Work — Independent Position (Before Reading `3874536`)

Written: 2026-12-25T18:05:30Z by `architect-audit`.

## Preference: Option 2 — Sleep Until Next Known Moment + In-Process Wake + Safety Ceiling

1. **Why not fixed polling (Option 1)?**
   - Fixed polling trades idle database load directly against start latency.
   - At 50 ms, even an idle system fires 20–40 queries/s continuously (Q06 already showed 47–61% of a PostgreSQL core for 5 schedules).
   - At 200 ms, idle QPS is 5–10 queries/s (non-zero constant work even when nothing is due for hours) while adding ~100 ms median / ~200+ ms worst-case latency.
   - At 1 s, idle load drops, but median latency jumps to ~500 ms and worst-case to >1 s — visibly sluggish for 1 s intervals and retries.

2. **Why Option 2 (sleep until earliest known time + in-process wake + bounded ceiling)?**
   - **One process, sole writer (Q02):** Every mutation that can create earlier due work (create schedule, resume, command completion/failure setting a retry or freeing a place, cleanup confirmed, startup recovery) happens inside this same Node.js process. A single `wake()` signal (clearing/resolving the sleep timer) handles all of them with ~0 extra infrastructure.
   - **Idle efficiency:** When 100 or 1,000 schedules are idle (e.g., hourly/nightly), PostgreSQL answers one `MIN(...)` query per safety ceiling (e.g. every **5 s** or **10 s** — 0.1–0.2 QPS instead of 10–40 QPS).
   - **Low latency:** When a single schedule is due at `T`, the timer wakes directly at `T` (target median latency ~10–30 ms instead of ~100 ms at 200 ms poll or ~500 ms at 1 s poll).
   - **Safety ceiling (`MAX_SLEEP_MS`, e.g., 5 s or 10 s):** Protects against three things at near-zero cost:
     1. A forgotten `wake()` call somewhere in the codebase (bounds worst-case extra delay to `MAX_SLEEP_MS` instead of forever).
     2. Clock jumps forward/backward: Node's `setTimeout` uses a monotonic clock, so if wall-clock (`Date.now()`) jumps forward by 60 s while sleeping for 60 s, an unbounded sleep would miss the jump for 60 s; capping sleep at e.g. `5 s` bounds wall-clock-jump lag to `<= 5 s`! (And on a backward jump, waking early just re-checks `now` and re-sleeps to the new remaining duration.)
     3. Recovery after DB outage: on `DatabaseUnavailable`, sleep a short retry pause (e.g. 250–500 ms) so recovery is prompt once PostgreSQL returns.
   - **Under heavy load (20 schedules every 1 s):** When work is constantly due, `nextKnownAt <= now` or `~50 ms` away, so Option 2 naturally stays responsive without busy-spinning (a tiny floor or batching per tick avoids 1-ms spin loops when places are full).

3. **Why NOT PostgreSQL `LISTEN`/`NOTIFY` (Option 3)?**
   - With a single service process and no external DB writers, `LISTEN`/`NOTIFY` solves a problem we do not have.
   - It requires a dedicated long-lived non-pooled connection, `NOTIFY` statements in every write path, and reconnect/resync logic — and STILL cannot replace a timer for future `next_due_at` / retry timestamps (PostgreSQL has no built-in timer notification) and STILL needs a fallback poll if the listen connection drops.

4. **Main risks to watch and verify experimentally:**
   - **Busy-loop when places are full or a schedule is blocked:** If an eligible/accepted occurrence cannot start right now (e.g., all 8 places taken, or cleanup blocked), querying `MIN(next_due_at)` or open occurrences naively returns `<= now` and causes a 0 ms tight spin loop! The query or sleep calculation **must** exclude work that is already running/busy/waiting on an in-memory obstacle (or sleep until `wake()` from a place/cleanup freeing, bounded by `MAX_SLEEP_MS`)!
   - **Forgotten `wake()` on any state change** (create, resume, import-resume, retry timer, cleanup finish, place release, DB outage recovery).
   - **Missing index** on `next_due_at` / `occurrences` causing 1,000-schedule scans to cost noticeable CPU even when few queries run.
