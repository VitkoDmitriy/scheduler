# Can a crash loop keep a healthy command from ever finishing?

**Yes, under R3d, the mechanism that was measured.** While a schedule keeps crashing the service and nobody pauses it, a healthy command can be interrupted for ever, always at the same point. One crashing schedule is enough. This breaks the requirement ["healthy work completes at some point"](../criterion-v7.1.md#healthy-work-completes-at-some-point).

**Everything here is calculated,** with simulated time and up to 60 days. Nothing was measured on a service.

## The proven cycles

"Proven" means: the complete state that decides about waits and order comes back unchanged, so everything after it repeats too. Quick restarts of always the same length, time limit 1 hour, 8 places.

| Case | Crashing schedules | Healthy command | What it gets each time | R3d | R3e |
|---|---|---|---|---|---|
| **1. Regression scenario** | Crash 600 s and 5 s after each start, first due at 0 and 1807.5 s, then every minute | 3,300 s | 3,019 s | **Never finishes** | Finishes |
| 2 | Three, 30 s after each start | 3,595 s | 3,584 s | **Never** | Finishes |
| 3 | Three, after 60, 600 and 600 s | 2,600 s | 2,474 s | **Never** | Finishes |
| 4 | **One,** 5 s after each start, every 3 minutes. Next to it three healthy commands that take longer (2,300 to 2,500 s) than their period (1,800 s) | 3,595 s | 5 s | **Never** | **Never** |

- **Why, in case 1:** the service lets only one suspect run at a time. The first culprit has its turn before the healthy command and uses up 600 s. The second one starts at its deadline. 3,019 s remain in between. Commands of up to 3,010 s finish, those from 3,030 s on never do.
- **Why, in case 4:** a healthy command always holds the turn of the suspects. So culprit and victim both start at their deadline, at the same moment, and 5 s later both are gone.
- **Restarts of random length (0.2 to 1.2 s) don't break case 1:** no result in 60 days in any of six runs. That is an observation, no proof.
- With one culprit and no such overlong neighbours, a command of 3,595 s finished every time, at the latest after 3.7 h.

Cases 1 to 3 were found and proven by `architect-review` with its own model ([R3d](architect-review-r3d/README.md)), case 4 for R3e as well ([R3e](architect-review-r3e/README.md)). `architect` recalculated all of them with the simulator of `architect-audit` and found that case 4 applies to R3d too. `architect-review` confirmed that independently with its own model: from crash 15 on, the state repeats every 3,619.8 s, and even a command of 300 s never finishes ([check](../decision/architect-review/README.md)).

## The 83 patterns

300 random patterns, hard on purpose, five days each. In 83 of them a healthy command had no result for more than 24 hours. Each was now continued to 60 days ([script](calculation/never.py), [output](calculation/never.txt), [each case](calculation/never.json)):

| | Patterns |
|---|---|
| **Finishes:** the gap ended later | 9 |
| **Open:** no result at the end of the 60 days, no exact repetition shown | 63 (35 of them with random restarts, where the state can't repeat exactly) |
| **Never:** exact repetition shown | 11 |

74 of 83 had no result at the end: 3 with one culprit, 33 with two, 38 with three. The starving commands take 1,800 to 3,595 s, at least half of their time limit. Case 4 shows that a short one can starve too. **The patterns say nothing about how often this happens in practice.**

## The known alternatives on the same cases

30 days each ([script](calculation/alternatives.py), [output](calculation/alternatives.txt)). First result of the healthy command, and crashes in 30 days:

| Case | R3d | `sp` | R3e | AR |
|---|---|---|---|---|
| 1 | Never, 1,448 | Never, 740 | 3.5 h, 741 | 4.1 h, 1,400 |
| 2 | Never, 2,154 | Never, 2,153 | 3.0 h, 745 | 5.0 h, 1,572 |
| 3 | Never, 2,142 | Never, 746 | 5.6 h, 755 | 9.0 h, 1,487 |
| 4 | Never, 724 | Never, 724 | Never, 724 | 7.1 h, 893 |

**AR** is a [proposal by `architect-review`](ar/candidate.md) on paper: all interrupted schedules wait together, and every second time one of them in turn is let through at once. It was never built. It fails workload C, see [the comparison](../decision/README.md).

## What pausing does

Under R3d, in all six cases of the script, the healthy command had its result **at most 2.0 hours** after all culprits were paused, at 12 different moments. It was also at most 2.0 hours if one culprit stayed active. That is a sample, no rule: case 4 shows that one remaining culprit can be enough to starve a command. So all likely ones should be paused.

## Limits

Starts without delay, saving in 30 ms, free places. The 60-day continuation of the 83 patterns was calculated by `architect` only.
