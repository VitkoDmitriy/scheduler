# Q08, crash loops: evidence

**Step 1 is decided:** the [acceptance criterion v7.1](criterion-v7.1.md) is approved, and the [checking program](checking/README.md) is used for figures only (entry 488). **Step 2 is decided:** R3d with the memory score, and an approved exception for starvation (entry 741). [Comparison of the last options](decision/README.md), [measured results](measured/README.md), [when a healthy command never finishes](starvation/README.md). Earlier ideas: [research/mechanism](research/mechanism/README.md).

**After the decision:** [the hard bound for workload A](hard-bound/README.md), since the target of 17 s is not always met (entry 860).

Earlier versions of the criterion: [v6](criterion-v6.md), [v7](criterion-v7.md) with [its changes](criterion-v7.md#changes-from-v6). Replaced programs and recordings: [research](research/README.md).

## What each limit rests on

| Limit | Basis | Kind |
|---|---|---|
| Eight limits of Q02-R1 | Approved, unchanged. Proposed as final for one culprit | Judgment. A real run shows that A can be met |
| Saved 15 s plus the running time after the due time | The most frequent work in the brief, checks every few minutes | Judgment |
| First long run in F: 25 s plus the running time | A culprit that always completes is harder to recognize | Judgment. A real run shows that F can be met |
| 80 %, never two missing in a row | A healthy schedule should hardly notice after the first disruption | Judgment |
| Never paused, given up or failed | Promise 1 of Q02 | Approved requirement |
| Next start after 25 s, or as long as the trouble has lasted | A fixed limit starves long commands or makes a repaired schedule wait | Calculated ([longterm.txt](longterm.txt)). The 25 s are a judgment |
| The trouble belongs to the schedule | Otherwise 480 crashes a day pass | Calculated ([longterm-v7.txt](longterm-v7.txt)), tested in F |
| Never later than k × (T + 15 s) | A repaired schedule must not wait for a week | Calculated and [proven](criterion-v7.md#why-the-upper-limit-fits-c). T + 15 s alone fails with two culprits ([bound.txt](bound.txt)) |
| Same occurrence completes after the repair | Promise 1 of Q02 | Approved requirement, tested with bad services |
| Every healthy command completes at some point | Promise 1 of Q02, time limit from Q07 | Requirement, shown by calculation |
| Pause and deletion confirmed within 15 s | Same disturbance as above. Rules of Q04 and Q05 | Judgment, tested |
| Restart within 15 s | Without it, a service could stop the clock for ever | Judgment |

## What was tested, and by whom

| Experiment | Designed and built | Reproduced in full | Result |
|---|---|---|---|
| **A normal report uses up the memory** | `architect-review`, 1 run | `architect-audit`, 3 runs. Cross-check by `architect`, 1 run | **In all five runs the service died three times by itself,** after `oom`. A neighbour was interrupted three times |
| How "out of memory" can be recognized | `architect-audit` | `architect-review` | Dated events and the counter prove it, but not which process was hit. `OOMKilled` and exit code 137 prove nothing |
| A: three bad services and one good one | `architect-audit`. The timetable is by `architect` | `architect-review`, 1 run of the final version | The bad ones fail, each for its own reason. The good one passes |
| Recurring crash, 2 places | `architect-review`, 3 services | `architect-audit` | At once: the long command completes only after the crashes stop. Wrong suspect: never. Timetable: all complete |
| F: four bad services and one good one | `architect-audit` | `architect-review`, 3 runs | The bad ones fail, the good one passes, each time |
| E: pause and deletion, during an outage and with a lost answer | `architect-audit` | `architect-review`, 1 run of the final version, 2 of the one before | Confirmed in 0.4 to 0.8 s, no launch afterwards |
| Waits over a week | `architect`, calculation | `architect-review`, own calculation | Four mistakes corrected. Now the same numbers |

No third agent could cross-check A and F: `architect` wrote the timetable for A and the rules that F tests.

## The checking program

Checking from outside only was given up after four versions, because the order of two close events had to be guessed. The second program reads a record that the database keeps. In its final evaluation by `architect-review`:

- **What held up:** all 15 services that were bad on purpose failed. The comparison figures of 12 pairs of runs were computed independently, without a difference.
- **What did not:** four realistic defects got a "passed", and `architect` reproduced that. A clock step gave one wrong "failed". The program is over its limit of 900 lines.

So it is not a checker. The four defects are now [mandatory checks V1 to V4](../../tasks/mandatory-checks.md) for the real service.

## Changes of position

- `architect-review` withdrew its approval of v6 because of the recurring crashes. It had proposed that a resume lets the rest of a wait go on, and now accepts that the resume ends it.
- `architect-audit` had proposed that the trouble ends with a saved result, and withdrew that: it brings the 480 crashes back.
- `architect` had calculated the waits without a common clock.

## Limits

One machine with Docker Desktop on arm64. Native Linux is not tested (Q13). How often commands use up the memory in practice is unknown.
