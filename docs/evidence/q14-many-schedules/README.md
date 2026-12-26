# How many schedules can the service recover at its start?

**Before the correction, a service with very many cron schedules outside UTC could stay unavailable after a restart, if it got too little processor time.** Nothing was lost, and it came back as soon as it got more.

**Since [Q08-2-R3](../../decisions/q08-2-stopping-and-outages.md#the-start-with-many-schedules) the recovery works at the first try in all eight starts that were allowed to finish,** also with 29,999 schedules, the maximum. [Before and after](#before-and-after-the-correction).

| | |
|---|---|
| Suspected by | `reviewer-engineering` (ENG-10) and `reviewer-correctness` (R1), from reading the code. `developer` had measured only 20,000 schedules with half a processor before |
| Measured by | `qa` on 26 December 2026, finding QA-14-01 |
| Version | `a639aa572a4c0465195c8590346214884e6f8bab`, exported, with a Compose project of its own |
| Machine | A Mac with Docker Desktop, 12 processors for Docker. Partly on battery, see [power.md](power.md) |

## Result before the correction

Time until `/healthz` was first seen answering with 200, by the share of one processor that the service got. The database was not limited.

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
- **Locking alone is not the problem:** 0.6 to 1.9 s, with a tenth of a processor for the database. With a quarter of a processor for the service, about 6 s passed between reading the rows and the message about the end. That is the calculation, with the transfer of the rows and the handling of the error.
- **Saving can be one:** when all 29,999 due times had changed and the database had a tenth of a processor, the update used up what was left of the 5 s again and again for 42 s, although the service was not limited. How long it takes on its own was not measured.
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
| 29,999 | Quarter / unlimited | Over 5 s | 3 tries, a fourth was not awaited |
| 29,999, without logging of statements | Quarter / unlimited | Third try succeeded, ready after 16.4 s | 2 |

The lines from 100 attempts on were measured with logging of each statement in PostgreSQL, which costs time, except the last one.

- **Why it grows:** each interrupted schedule is saved with a statement of its own.
- **How so many can come about with 8 places:** a start that was saved, but whose command can't be launched for the moment, gives its place back. `qa` made the folder for temporary files read-only and used only the API. It reached 6,000 with 8 places, and 29,999 with 256.
- **After 8 interruptions, all of them were saved each time.**

## Before and after the correction

`qa` started both versions from the same prepared databases, with the same limits: `7768e6a` and `5562932`. Every start is listed, none was repeated. All with 29,999 schedules, on AC power except C2 before.

| Start | Service / database | Tries before | Ready before | Tries now | Ready now |
|---|---|---|---|---|---|
| A: time zones, 8 interrupted, 1,000 missed | Quarter / unlimited | 13, all timed out | Not in 90 s | 1 | 9.3 s |
| B: the same | Tenth / tenth | 3, all timed out | Not in 90 s | 1 | 51.7 s |
| C1: 29,999 interrupted attempts | Quarter / unlimited | 3, two timed out | 16.1 s | 1 | 2.9 s |
| C2: the same | Quarter / unlimited | 3, two timed out | 16.6 s | 1 | 3.1 s |
| C3: the same | Quarter / unlimited | 3, two timed out | 16.3 s | 1 | 3.3 s |
| D: the same | Unlimited | 1 | 4.7 s | 1 | 1.1 s |
| E: like A, and every due time was wrong | Quarter / unlimited | Not measured | – | 1 | 12.9 s |

How much of the 5 s is left:

| Start | Longest page of due times | Left | Transaction for the interruptions | Left | The same before |
|---|---|---|---|---|---|
| A | 0.29 s | 4.7 s | 0.03 s | 5.0 s | Timed out |
| B | 0.89 s | 4.1 s | 0.92 s | 4.1 s | Timed out |
| C1 to C3 | At most 0.01 s | 5.0 s | 1.9 to 2.1 s | 2.9 to 3.1 s | 4.4 to 4.9 s at the third try |
| D | At most 0.01 s | 5.0 s | 0.73 s | 4.3 s | 4.4 s |
| E | 0.19 s | 4.8 s | 0.08 s | 4.9 s | – |

- **The same content:** in C and D, the saved state of all 29,999 schedules was identical in both versions. Moments were compared relative to the start of the recovery.
- **The due times are right:** in A, B and E, `qa` calculated all 29,999 with another library.
- **Killed twice in the middle:** in start A, in page 68 and after page 195. Nothing was recorded by halves and no command started. The next start was ready after 13.4 s. All 1,008 owed runs succeeded, the 8 interrupted ones with a second attempt, and no success was repeated. Before the kills there was no success yet, so this start doesn't test whether an earlier one stays. The kill test does. The first command wrote its line 0.2 s after `/healthz` had answered.
- **`/healthz` was late sometimes:** the client of `qa` waits 1 s for an answer. That was too short once each in C2 and C3, and three times each in E and in the start after the two kills. PostgreSQL ended no transaction.

`reviewer-correctness` checked the change independently and found no defect:

- Old and new version saved identical rows in 46 random states, with up to 29,999 schedules.
- Its slowest page took 1.2 s, with a tenth of a processor for service and database.
- **The case closest to the limit:** schedules that are deleted while their commands run, right before a crash, are still finished one by one. With 1,000, the most that `PLACES` allows, and a tenth of a processor for both, that transaction took up to 4.1 s. If it ever takes longer than 5 s, it begins again, and the service isn't ready until it succeeds. With the default of 8 places, there are normally about 8 such schedules. More are possible while results can't be saved, because a command gives its place back before that.

## Known: `/healthz` after many missed due times

With 1,000 missed due times and a quarter of a processor, the recovery was saved after 1.0 s, but `/healthz` answered only after 4.7 s. Its query waits behind the ones that accept the missed due times. This was not changed.

**Not shown:** that the old version never succeeds, because every measurement ends. Not tested: other machines, and other expressions than the eight time zones here.

## Files

- [evidence.md](evidence.md), [reading.md](reading.md): the notes of `qa`, with steps and method. They name more files than are kept here. Those were raw traces and snapshots of up to 13 MB.
- [cohorts.csv](cohorts.csv): every run. [split.txt](split.txt), [split-isolate.txt](split-isolate.txt): how long each part of the transaction took.
- [shared-transaction/](shared-transaction/): notes, values and programs for the transaction on its own.
- [after-the-correction/](after-the-correction/): the same for the comparison. [before.csv](after-the-correction/before.csv) and [after.csv](after-the-correction/after.csv) have every start.
- [scripts/](scripts/): the programs of `qa`. They expect the exported project next to them.

The programs show how it was measured. They don't run from here alone: the prepared databases, and helpers like `monitor.py`, were not kept because of their size or because they only watch.
