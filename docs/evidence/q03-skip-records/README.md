# Q03 evidence: how to record skipped due times

**Question.** One history entry per skipped due time, or one per gap with range, count and reason? What does a long outage cost in each case?

**Setup.** Docker Engine 29.6.2 on arm64, Node.js 24.24.0, PostgreSQL 17.12, `pg` 8.23.1, `cron-parser` 5.11.0, `croner` 9.1.0. A schedule due every second, seven days of downtime written directly into the test database, then the choice of one due time and the skips saved in one transaction. History is read newest first in pages of 50.

**Run it** (about 50 seconds, alone on the machine): `python3 docs/evidence/q03-skip-records/run.py "$(mktemp -d)" my-prefix`

| 604,799 skipped due times | Saved in | Table and index | Write-ahead log | Pages back to the last real run |
|---|---|---|---|---|
| One entry each, list sent by the service | 1.1 s | 58 MB | 99 MB | **12,097** |
| One entry each, generated in the database | 0.5 s | 58 MB | 99 MB | **12,097** |
| **One entry per gap** | 0.4 ms | 0.03 MB | 0.01 MB | **1** |

Generating the list in the database works for intervals only. Cron due times must come from the cron library.

**Counting cron due times one by one, Europe/Berlin**

| Schedule | Outage | Due times | `cron-parser` | `croner` | Only the latest one |
|---|---|---|---|---|---|
| Every minute | 7 days | 10,079 | 0.3 to 0.6 s | 0.9 to 1.2 s | < 1 ms |
| Every minute | 1 year | 525,599 | 14 s | 52 s, and 60 fewer due times | < 1 ms |
| Every 5 minutes | 7 days | 2,015 | 0.1 to 0.5 s | 0.2 s | < 1 ms |
| Every hour, across the start of summer time | 7 days | 167 | 9 ms | 15 ms | < 1 ms |
| Every hour, across the end of summer time | 7 days | 167 | 8 ms | 15 ms, and one fewer | < 1 ms |
| Every second, if the dialect allows it | 7 days | 604,799 | 6 s | 61 s | < 1 ms |

The three values above 50 s or with 60 fewer due times come from one longer run by `architect`; the script skips `croner` for more than 20,000 due times.

Counted in slices of 50 due times, the year takes the same 14 s, but the longest time between two pauses is 32 ms, including the wait to be scheduled again.

**Conclusion.** One entry per gap keeps the information and costs almost nothing. Finding the latest due time is fast, but counting is not, and it blocks Node.js unless it is done in slices. So a start must not wait for the count. For an interval the count is simple arithmetic.

The libraries disagree when summer time ends. The count must therefore come from the same library that decides when the schedule is due. If the library or its time zone data is updated later, listing the due times of an old gap can give a different result than at the time.

**Limitations.** Counting was measured one due time at a time. For simple cron expressions a faster calculation may exist; we did not look for one. The outage is simulated in the data. One schedule, small rows, a fast local disk. Many schedules at once would add up; not measured.

**Impact.** The way Q03 records skips. Input for Q09 (cron library and dialect) and Q10 (history).

**Ran by:** `architect`. **Reproduced by:** `architect-audit`, same results. `architect-review` confirmed the difference between the libraries at the end of summer time. Counting in slices was reproduced too.
