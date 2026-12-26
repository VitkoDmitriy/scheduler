# The hard bound for workload A

**Question:** which completion time of the healthy 2 s command fails the build, if a miss of the 17 s is only a warning? Asked by the lead engineer (`llm-log/architect.md`, entry 860). Calculated by `architect`. `architect-review` checked the bound with its own calculation, keeps both limits as checks against a step backwards, and corrected two of the figures behind them.

**Answer: 25 s from the due time to the saved result, and 5 to 10 crashes.**

- The rules never hold back a schedule longer than 25 s while the trouble is that short. [Criterion v7.1](../criterion-v7.1.md) already demands 25 s for the first result and for due times up to 15 s.
- **"In time" needs an answer of the API that shows the success before the bound.** The end of a command is no proof, because its result is saved later. If the answers leave it open, the check fails as inconclusive. For the target of 17 s, that counts as missed.
- The slowest order that we know takes 16 s plus four restarts. So 25 s are kept as long as each restart takes at most about 2.2 s if everything else takes almost no time, and about 2 s with 0.8 s for launching and saving.
- Without protection it was 61.9 s with 40 or 41 crashes, with R3d 5 or 6 crashes [M]. An earlier version said 42 or 43 and 7 or 8. That came from `table-final.txt`, which also counts two stops by the test program itself at the end of each run. The crashes alone are `kills` in each `record.json`.

Simulated with the rules of the product, 700 runs for each row [C]:

| Each restart takes about | Crashes | Over 17 s | Over 25 s | Worst |
|---|---|---|---|---|
| 0.3 s | 5 to 6 | 11.3 % | 0.0 % | 17.5 s |
| 0.7 s | 5 to 6 | 32.4 % | 0.0 % | 19.2 s |
| 1 s | 5 to 6 | 33.9 % | 0.0 % | 20.5 s |
| 1.5 s | 5 to 6 | 49.9 % | 0.0 % | 22.5 s |
| 2 s | 5 to 5 | 55.6 % | 0.0 % | 24.8 s |
| 2.25 s | 5 to 5 | 53.6 % | 10.6 % | 25.8 s |
| 2.5 s | 5 to 5 | 49.4 % | 10.4 % | 26.7 s |
| 3 s | 5 to 5 | 54.4 % | 10.4 % | 28.9 s |

**Measured on the real service** [M]: 11.21, 14.20 and 24.28 s, the last one with other load and restarts of 0.63 to 2.69 s. These are the ends of the command. The results were saved a little later, and at the time the test did not measure that.

**Later runs with the corrected test,** judged by the first API answer that shows the success [M]. All ran alone, on one Mac:

| Run | Version | Crashes | Slowest result of the 2 s command |
|---|---|---|---|
| `architect-review` | `cfd772e` | 5 | 12.66 s |
| `developer` | corrections of `f0c829a` on `ff8e373` | 6 | 16.64 s |
| `developer` | `2c37772` | 6 | **18.07 to 18.13 s: target missed, a warning.** The test itself failed, by a false alarm described below |
| `developer` | `23fcbe3` | 6 | 16.63 s |
| `architect` | `95d3851` | 6 | 16.66 s |
| `architect` | `fade471` | 5 | 16.58 s |
| `architect` | `460a962` | 6 | 16.59 s |
| `architect` | `80c5466` | 5 | 15.19 s |
| **Without protection,** `architect-review` | `cfd772e`, changed copy | 40 | 62.34 s, test failed as it should |
| **Without protection,** `developer` | as above, changed copy | 39 | 61.28 s, test failed as it should |

**Checked by `architect-review` on `f0c829a`,** with recorded and invented histories instead of new runs: 17.001 s gives only the warning. 25.001 s, missing evidence and a missed quota fail. The defect counts as caught only with more than ten crashes. **So both bounds and the deliberate defect are verified.** At that time, its verdict on the test as a whole was still no, because some invented histories that break other promises were not noticed.

**The whole test was accepted at `23fcbe3`,** after 67 recorded and invented histories. Before that, it could take one correct start near the end of the test for a repeated one. This made the run on `2c37772` fail: its ledger has exactly one start for that due time. `3a9492f` corrects it.

**Restarts on GitHub:** most take 0.7 to 1.3 s, some 2 s and more, read from the logs of the kill tests in run 2. That is the time between the last line of a life and the next "Server listening", so it also contains time in which the service was silent before the kill.

**Limits:** the highest measured value, 24.28 s, is at most 0.72 s below the bound. On a machine with restarts over about 2 s, the build can fail without a new fault. The figures printed with each run show it. This is a bound for one experiment, no promise of the service.

**To repeat:** `node sim.ts 1000 700 300`, with the interval of the sign of life in ms, the number of runs and the restart in ms. It needs `src/crash-loops.ts`. The order of the starts is random, so the figures differ a little. The script was written by `developer`, and `architect` changed only what it prints.
