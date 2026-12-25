# Q08-2: what did the service do before this decision?

**Conclusion:** a planned stop repeated even short commands, an outage was already handled well, and a second container broke the promise that nothing overlaps.

By `architect-audit`, 25 December 2026, with commit `5570a36` on the real service: [script](audit/run_experiments.py), [raw results](audit/live-results.json), [review of version 1](audit/review-q08s.md), [position written before reading](audit/position-before-reading.md). **One run each, not repeated by anyone else.** The finished behavior is tested with O1 to O12 in the [mandatory checks](../../tasks/mandatory-checks.md#stopping-outage-and-ownership).

| Situation | Observed |
|---|---|
| `docker stop` while a command of 4 s runs | The service ended after 1.08 s (code 143) and the command with it. After the start: interrupted, repeated with the same key, succeeded |
| Database stopped for 20 s while a command ends | The service stayed alive, HTTP answered 503, the clean-up worked. Afterwards the result was saved without a repeat, and 9 due times were skipped as one range |
| Second container on the same database | It marked the running attempt as interrupted and started the command again: 4.59 s of overlap. The result of the first one was thrown away |
| Lock of PostgreSQL after `SIGKILL` | Free after 150 ms |
| Lock of PostgreSQL after `docker network disconnect` | Still taken after 6 s, the end of the observation |

**Changed by the review:** the 8 s include output and saving. After them nothing is saved, so that a command cut off can't count as failed. The second instance ends instead of waiting forever.

**Changed by the lead engineer:** nothing happens while ownership is uncertain, not even saving a known result, and HTTP answers only once ownership is certain. Version 2 let the running service carry on.

[Proposal v2](proposal-v2.md), as shown to the lead engineer in short form. Where it differs, [DESIGN.md](../../../DESIGN.md#stopping-database-outage-and-a-second-instance-q08-2) counts.
