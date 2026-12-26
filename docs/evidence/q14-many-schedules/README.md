# How many schedules can the service recover at its start?

**A service with very many cron schedules outside UTC can stay unavailable after a restart, if it gets too little processor time.** Nothing is lost, and it comes back as soon as it gets more.

| | |
|---|---|
| Suspected by | `reviewer-engineering` (ENG-10) and `reviewer-correctness` (R1), from reading the code. `developer` had measured only 20,000 schedules with half a processor before |
| Measured by | `qa` on 26 December 2026, finding QA-14-01 |
| Version | `a639aa572a4c0465195c8590346214884e6f8bab`, exported, with a Compose project of its own |
| Machine | A Mac with Docker Desktop, 12 processors for Docker. Partly on battery, see [power.md](power.md) |

## Result

Time until `/healthz` answered with 200, by the share of one processor that the service got. The database was not limited.

| Schedules | Unlimited | Half | Quarter | Tenth |
|---|---|---|---|---|
| 1,000 | 0.42 s | – | – | – |
| 5,000 | 0.54 s | – | – | 41.6 s, after five failed tries |
| 10,000 | 0.70 s | – | 4.4 s | Not in 53 s |
| 20,000 | 1.04 s | 2.7 s | 12.0 s, after one failed try | Not in 52 s |
| 29,999, the maximum | 1.37 s | 3.4 s | Not in 60 s, and with owed work not in 182 s | Not in 181 s |

One run for each value, so these are examples and no limits.

- **Why:** at the start, one transaction locks all schedules, calculates the next due times again and records the interruptions. PostgreSQL ends it after 5 s (`src/db/database.ts`), and that includes the calculation in Node.js. The service then tries the same again from the beginning (`recover()` in `src/engine.ts`).
- **No progress between tries:** ten failed tries read all rows 20 times.
- **Locking alone is not the problem:** at most 1.2 s, with a tenth of a processor for the database. The calculation took about 6 s with a quarter of a processor.
- **Saving can be one:** when all 29,999 due times had changed and the database had a tenth of a processor, the update alone ran into the limit again and again for 42 s, although the service was not limited.
- **Nothing was lost:** 8 interrupted and 1,000 missed runs were completed after the return, with the right keys. All schedules were unchanged.

## The transaction that records the interruptions, on its own

Measured by `qa` before the correction, on `7768e6a` with the same `src/`. Schedules in UTC are not calculated again at the start, so a start with 29,999 of them runs only this part. All on AC power, one run each.

| Interrupted attempts | Service / database | Transaction | Timeouts |
|---|---|---|---|
| 8, and 1,000 missed due times | Unlimited / unlimited | 31 ms | 0 |
| The same | Quarter / unlimited | 114 ms | 0 |
| The same | Tenth / unlimited | 1,017 ms | 0 |
| The same | Quarter / tenth | 406 ms | 0 |
| The same | Tenth / tenth | 1,376 ms | 0 |
| 100 | Quarter / unlimited | 199 ms | 0 |
| 1,000 | Quarter / unlimited | 603 ms | 0 |
| 6,000 | Quarter / unlimited | 1,723 ms | 0 |
| 10,000 | Quarter / unlimited | 2,666 ms | 0 |
| 29,999 | Unlimited / unlimited | 4,957 ms | 0 |
| 29,999 | Quarter / unlimited | Over 5 s | 3 of 3 tries |
| 29,999, without logging of statements | Quarter / unlimited | Third try succeeded, ready after 16.4 s | 2 |

The lines from 100 attempts on were measured with logging of each statement in PostgreSQL, which costs time, except the last one.

- **Why it grows:** each interrupted schedule is saved with a statement of its own.
- **How so many can come about with 8 places:** a start that was saved, but whose command can't be launched for the moment, gives its place back. `qa` made the folder for temporary files read-only and used only the API. It reached 6,000 with 8 places, and 29,999 with 256.
- **After 8 interruptions, all of them were saved each time.**

**Not shown:** that it never succeeds, because every measurement ends. Other machines, and other expressions than the eight time zones here.

## Files

- [evidence.md](evidence.md), [reading.md](reading.md): the notes of `qa`, with steps and method. They name more files than are kept here. Those were raw traces and snapshots of up to 13 MB.
- [cohorts.csv](cohorts.csv): every run. [split.txt](split.txt), [split-isolate.txt](split-isolate.txt): how long each part of the transaction took.
- [scripts/](scripts/): the programs of `qa`. They expect the exported project next to them.
