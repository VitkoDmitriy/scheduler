# Q15: what does it cost to look for due work every 200 ms?

**Conclusion:** about 1.2 % of a core for PostgreSQL and as much for the service, with 1,000 schedules that aren't due. A history of 200,000 runs hardly changes that. A start comes 0.1 s after its due time, 0.23 s at most.

By `architect-audit`, 25 December 2026, on the real service (commit `3874536`), 30 s per run, one run each: [report](audit/report-q15.md), [script](audit/bench.py), [the change that was tried](audit/q15-production.patch), [position written before](audit/position-before-reading.md), raw results in [audit/](audit/).

| | Every 200 ms, as it is | Until the next known moment, 5 s at most |
|---|---|---|
| CPU at rest, 1,000 schedules: PostgreSQL / service | 1.18 % / 1.35 % | **0.29 % / 0.36 %** |
| Queries per second at rest | 4.9 | **0.4** |
| CPU with 20 starts per second | **6.3 % / 12.1 %** | 8.1 % / 15.8 % |
| Start after the due time, median / longest, 20 per second | 116 / 226 ms | **9 / 21 ms** |
| Additional code | **None** | About 75 lines |
| Longest delay if a wake-up is forgotten | **None can be forgotten** | 5 s |

For comparison, 1,000 schedules at rest: every 50 ms 3.9 % for PostgreSQL, every second 0.4 %. The 47 to 61 % of the prototype in Q06 came from a new connection for each question.

**Checked by `architect`** with an own script and the unchanged Compose file of commit `6596052`: [script](cost.sh), [output](cost.txt). PostgreSQL needs 1.14 %, and 1.31 % with a history of 200,000 finished runs. PostgreSQL finds unfinished work through its own small index and never reads the history.

**Not measured:** more than 1,000 schedules, and a slower machine. Everything ran on Docker Desktop.
