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

[Proposal v2](proposal-v2.md), as shown to the lead engineer in short form. Where it differs, [DESIGN.md](../../decisions/q08-2-stopping-and-outages.md) counts.

## A lock that is lost unnoticed

By `qa`, 26 December 2026, on the real service at `c6d4ed2`, partly with the normal setting and partly with one processor each for service and database. **One service at any time.** The lock was taken by a plain session of the database. Judged by the file that only the commands write, with the clock that service and database share.

| Situation | Due schedules | Launches while somebody else had the lock |
|---|---|---|
| Connection cut, service killed, or database restarted, shortly before the due time | 30, five in each of 6 interruptions | 0 |
| The same, with the start already saved and its confirmation held back | 6 | 0 |
| Service suspended, confirmation before or after the cut, woken up more than 2 s later | 4 | 0 |
| Connection cut, **the message about it held back,** confirmation delivered at once | 1 | **1, its first line 133 ms after the other session had the lock** |
| The same, confirmation delivered after 2.4 s | 1 | 0 |

In every case the work went on by itself once the lock was free, and no key started twice. In the cases with a start that was already saved, the first launch had its key. After a restart of the database, only the time counts in which the other session had the lock again.

**What it doesn't show:** a suspension exactly between the last look at the ownership and the launch, and a real second service. Nobody else has reproduced these runs. `architect` compared the time of the launch with the record of the lock.

[Scripts, notes and logs](lost-lock/). They need the product at that commit in a directory next to them and are kept as evidence, not as a tool.
