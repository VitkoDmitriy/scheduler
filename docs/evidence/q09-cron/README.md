# Q09: which cron library, and what happens when the clocks change

**Conclusion:** Croner 11.2.1 with `fixedTimeRule: 'no-wildcard'` gives the same due times forwards and backwards at every change of the clocks we tried. `cron-parser` does not, and `cron-schedule` accepts nonsense as valid input.

| Experiment | Designed and run by | Checked by |
|---|---|---|
| [Four libraries, eight clock changes, nine expressions, one year of due times](../preliminary/q09-library-comparison/report.md) | `architect-audit` | `architect-review`, with expected times worked out by hand from the time zone data |
| [Expected times worked out independently](../review-archive/q09/dst/README.md) | `architect-review` | `architect-audit` agrees on library and rule |
| [Edge cases of the wording](edge.mjs), [output](edge.txt) | `architect` | The Nuuk case confirms what `architect-review` had measured. The others were not repeated |

## What decided it

| | Croner 11.2.1 | cron-parser 5.12.0 | cron-schedule 8.0.1 |
|---|---|---|---|
| Wrong, contradictory or failing in 72 checks | **0** (for the chosen setting, and 0 for the other one) | 15 | 0 |
| Accepts `1foo` as a weekday | No | Not tested here | **Yes,** as Monday |
| Latest due time after a year, every minute | 1.4 ms | 13 ms | 1.2 ms |
| Counting that year | 15.6 s | 14.8 s | 6.1 s |

- `cron-parser`: after the spring change, going forwards finds the 02:30 run of that day and going backwards doesn't. After an outage the run would be lost.
- **`match()` of Croner answers a different question.** In New York at the spring change it says "no" to 07:00 UTC, which is a due time, and at the autumn change "yes" to 06:00 UTC, which is none.

## Edge cases found while writing the decision down

Node 24.19.0, time zone data 2026b, 25 December 2026. `node edge.mjs <path to croner 11.2.1>`.

- **A missing time runs after the gap only on the same date.** In Nuuk the clocks go from 23:00 to 24:00 on 28 March 2026, so a daily 23:15 job has no run on that day. In Havana 00:30 is missing and the job runs at 01:00.
- **A step anywhere in the minute or hour follows the clock.** In Berlin `*/30 2 * * *` has no run on the spring day and four on the autumn day. `0,30 2 * * *` has one and two.
- 29 February is found over the year 2100, 31 February never fires.

## Limits

Only the clock changes named in the reports, and only one version of the time zone data for each. The tests of the product repeat the important ones on Node inside the container.

Approved wording: [proposal v2](proposal-v2.md), with the changes in [DESIGN.md](../../../DESIGN.md#cron-intervals-and-time-zones-q09).
