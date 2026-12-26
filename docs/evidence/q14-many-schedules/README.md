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

**Not shown:** that it never succeeds, because every measurement ends. Other machines, and other expressions than the eight time zones here.

## Files

- [evidence.md](evidence.md), [reading.md](reading.md): the notes of `qa`, with steps and method. They name more files than are kept here. Those were raw traces and snapshots of up to 13 MB.
- [cohorts.csv](cohorts.csv): every run. [split.txt](split.txt), [split-isolate.txt](split-isolate.txt): how long each part of the transaction took.
- [scripts/](scripts/): the programs of `qa`. They expect the exported project next to them.
