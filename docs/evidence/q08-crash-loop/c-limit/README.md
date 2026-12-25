# The limit for workload C

**Question:** how many saved results must each of the six short schedules have after 40 s, so that a correct service passes and a service that slows healthy schedules down fails?

v7 asked for 7 each. One of 12 live runs of the approved order, without any protection, gave 7, 7, 7, 7, 6, 6. That service was correct: two long recoveries had waited a few milliseconds longer and went first (Q07).

**The lead engineer lowered the individual minimum to 6** and proposed a second condition, to be used if a correct service is rejected in at most 0.5 % of runs. This was proposed **after** the first measurements were known.

| Rule | |
|---|---|
| Individual minimum | Each short schedule has at least 6 |
| **Combined rule** | The same, and at least four of the six have at least 7 |

## Calculated: how often is a correct service rejected?

[c-rules.py](c-rules.py) uses the model of [c-floor.py](c-floor.py). All results: [c-rules.txt](c-rules.txt). Ten runs are five required ones and five for the reproduction.

| Restart takes | Runs | Minimum of 6: 1 / 5 / 10 runs | Combined: 1 / 5 / 10 runs |
|---|---|---|---|
| **0.15-0.25 s, as observed** | 200,000 | 0 / 0 / 0 % | 0 / 0 / 0 % |
| 0.15-0.5 s | 12,000 | 0 / 0 / 0 % | 0 / 0 / 0 % |
| 0.4-0.6 s | 12,000 | 0 / 0 / 0 % | 0 / 0 / 0 % |
| 0.15-1 s | 12,000 | 0 / 0 / 0 % | 0.01 / 0.04 / 0.08 % |
| 0.9-1.1 s | 12,000 | 0.18 / 0.9 / 1.7 % | 0.39 / 1.9 / 3.9 % |
| 1.4-1.6 s | 12,000 | 4.4 / 20 / 36 % | 8.1 / 35 / 57 % |
| 0.15-2 s | 12,000 | 8.8 / 37 / 60 % | 12 / 48 / 73 % |
| 1.9-2.1 s | 12,000 | 51 / 97 / 100 % | 62 / 99 / 100 % |

"0 %" means that no calculated run was rejected. With 12,000 runs the true value in the model is below 0.025 % (95 % bound).

**Both rules need restarts well below 1 s.** There is no exact limit. `architect-review` calculated 0.47 % (minimum of 6) and 0.80 % (combined) for 0.95-1.15 s, and more than 0.5 % for both at 1.0-1.2 s. All restarts in the live runs took 0.15 to 0.27 s. On a slow machine both rules reject correct services, so every run is reported with its restart times. A failure stays a failure, also with slow restarts.

## Assumptions and limits

- Every restart draws its own duration, evenly from the range. Saving, clean-up and the time of each kill vary as well. The service looks for work every 50-56 ms.
- Runs are independent of each other. On one machine that is not certain: a slow phase would affect several runs.
- The first model separates commands that belong together, see [below](#why-the-model-and-the-live-runs-differ).
- An estimate without the model: only the due times 12 s and 27 s can cost a turn, and each costs at most two schedules their turn, as `architect-review` showed for quick restarts and kills on time. In a calculation of `architect-review`, a run also lost a turn at 33 s. So the combined rule needs a loss at **both**. We saw 1 loss at 24 such moments. If the two are independent, that is 0.17 % per run. But the 95 % upper bound is 3.3 %, so **12 runs cannot show that the limit of 0.5 % is met.** Without a model, that would take about 600 runs without a rejection.

## Checked independently

**Calculation:** `architect-review` wrote its own. With restarts of 0.16-0.23 s the combined rule rejected 1 of 100,000 runs, with 0.156-0.269 s none. The minimum of 6 rejected none. With the timings of the live runs as input, it gives 0.015 % for the combined rule.

**Live runs of the approved order, without protection:**

| Runs | By | Result | Both rules |
|---|---|---|---|
| 12 first ones, known when the rule was proposed | `architect-review`, two of them were earlier controls | 11 times six 7, once 7, 7, 7, 7, 6, 6 | Pass 12 of 12 |
| **10 fresh ones, after the rule was proposed** | `architect-review` | 10 times six 7, no additional attempts of short schedules | **Pass 10 of 10** |
| 1 with the order rejected in Q07 | `architect-review` | Six times 0 | Both fail, as they must |
| 5 reproductions and 1 with the rejected order | `architect-audit`, which wrote the service and the observer | 4 times six 7, **once 7, 7, 7, 7, 6, 6.** Rejected order: six times 0 | Pass 5 of 5, both fail |

`architect-audit` also counted the ten recordings of `architect-review` again from the raw data, and got the same calculation byte for byte.

## Why the model and the live runs differ

**Two different questions.** Two schedules with six results is a legitimate outcome of a correct service and passes. The combined rule fails only if at least *three* have fewer than seven, and that needs a loss at 12 s *and* at 27 s.

| | Two schedules with six results | Combined rule failed |
|---|---|---|
| **Live, all 38 runs** of the approved order | **2 of 38** | **0 of 38.** This alone only shows less than 7.6 % (95 % bound) |
| First model | 1 of 1,400 | 0 of 200,000 |
| Model with common clean-up | 1 of 107 | 0 of 12,000 |
| `architect-review`, from the measured delays | About 1 of 20 | 0.03 % |

**All live results so far:** 36 runs with six times 7, two runs with 7, 7, 7, 7, 6, 6. So 224 schedules had seven results and 4 had six. **Never did a single schedule have six.**

**Found:** it is a mistake in the assumptions of the first model, not in the service.
1. **Commands that start together also end and are cleaned up together,** because there are two places. The first model gave each its own clean-up time. So it split the pairs: a single six in 4 % of the runs, which never happened live, and almost no pairs. With a common clean-up time, single sixes disappear completely, as in the live runs ([c-rules.txt](c-rules.txt), variant `pairs`).
2. **The timing lies right next to the critical moment** on this machine, as the next section shows. The model spreads it more widely. With common clean-up, two or more runs with sixes out of 38 still have a probability of only 5 %. The calculation from the measured delays, which keeps the real timing, comes close to the live frequency.

**Is the calculation reliable enough?** For the order of magnitude, yes: only the last calculation reproduces the live frequency, and it gives 0.03 %. **It is not validated by experiments.** No live run has ever shown a loss at both moments, so nothing confirms how often that happens.

## How close the live runs come to a second loss

A turn is lost if the second long command starts just before 12 s or 27 s and the last short schedules accept their next due time just after it. [c-moments.py](c-moments.py) reads that start from the live runs. For the first 35 (all 38 are in [c-moments.txt](c-moments.txt), the three newest started later and lost nothing):

- At 12 s it started 9 ms before to 197 ms after the due time, half of the runs within 54 ms. In 5 of 35 runs it was before, and 2 of them lost a turn.
- At 27 s, 1 of 35 was before, and none lost a turn. The second run with sixes missed the critical moment by 9 ms.
- The two moments are **not clearly independent** (correlation 0.44, partly caused by a few slow runs).

The models above miss this, because they give delays to each command separately. So `architect-review` calculated again, from the measured delays of the 35 live runs, and moved everything after a restart to an earlier or later time:

| Service is faster by | 0 ms | 25 ms | 50 ms | 75 ms | 100 ms |
|---|---|---|---|---|---|
| Combined rule rejects a correct run | **0.03 %** | 0.09 % | 0.12 % | **0.33 %** | 0.15 % |
| The same, if the largest delays always coincide | 0.09 % | 0.28 % | 0.37 % | **1.01 %** | 0.55 % |

In steps of 1 ms, the highest values are 0.42 % and 1.29 %, for a service that is 90 ms faster. The minimum of 6 is never missed in this calculation, and neither rule rejects a run if the service is up to 100 ms slower.

**What follows:** the combined rule stays below 0.5 % at the measured speed. That rests on 35 runs on one machine and on the assumption that delays combine as measured. **It is not proven, and under the worst assumption a service that is 75 to 100 ms faster can exceed the limit.** That is a deliberately pessimistic calculation, not our situation: it combines two assumptions that we have not seen. Everything after a restart would be 90 ms faster than measured, and the largest measured delays would always meet, which they did not do in any live run. If the measurement of the first candidate shows such timing, the rule goes back to the lead engineer. So the timing is checked again before the first candidate is measured.

A service that reduces every short schedule to 6 passes the minimum and fails the combined rule.

## Earlier versions

[earlier/](earlier/README.md) holds three wrong versions of the calculation.
