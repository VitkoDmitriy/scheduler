# Workload A with the rules in the product (T017)

[Workload A](../criterion-v7.1.md#workloads) as `test/kill/workload.test.ts`, on the real service. Measured on 2026-12-25 on an Apple M2 Pro with 12 cores, macOS 27.2.1 and Docker Desktop. **These are all runs of the test so far,** the failed one included.

| Run | Other load | Crashes at (s) | Restarts (s) | *medium*, limit 17 s | *long*, limit 25 s | Result |
|---|---|---|---|---|---|---|
| [1](run-1-alone.txt) | None | 1.2, 2.7, 18.2, 24.8, 41.0 | 0.45 to 0.58 | 11.21 s | 15.18 s | Passed |
| [2](run-2-with-other-load.txt) | Integration tests and another full run at the same time | 1.2, 4.9, 8.1, 21.6, 41.2 | 0.63 to 2.69 | **24.28 s** | 20.64 s | **Failed** |
| [3](run-3-alone.txt), the repetition of 2 | None | 1.1, 2.6, 4.1, 17.6, 29.3, 51.0 | 0.46 to 0.55 | 14.20 s | 16.63 s | Passed |

Nothing was lost, nothing overlapped, and the owed run completed in every run.

## Why run 2 missed the limit

The restarts were slow, and chance chose an unlucky order. After the third crash, *medium* and *long* were both suspects with the same last run. *long* went first and took 10 s. Then the crashing schedule had its turn again before *medium*. So *medium* came after four crashes and all of *long*: `4 × (1 s + restart) + 10 s + 2 s`. The rules leave this tie open, in the product as in the measured version.

## Calculated: how often this happens

[simulate.ts](simulate.ts) runs the product's pure rules with simulated time, 3,000 runs for each length of a restart ([output](simulated.txt)):

| Each restart takes about | *medium* over 17 s | Worst |
|---|---|---|
| 0.4 s | 11 % | 17.9 s |
| 0.7 s | 34 % | 19.2 s |
| 1.5 s | 49 % | 22.6 s |
| 2.5 s | 52 % | 27.0 s |

**A quick calculation, no measurement.** It assumes that a start takes up to 50 ms and that a restart varies by 10 %. A sign of life every 250 ms, as in the measured version, gives almost the same. It is less favorable than the figure in the decision, by which the limit holds up to about 0.64 s for each restart.

## Another test with a tight limit: the shown wait

This is not workload A. In `test/integration/crash-loop.test.ts`, the wait of 5 s after the third interruption may end at most 6,500 ms after the start of the container. The 1.5 s on top are a tolerance of the test, no approved limit.

| Run | Other load | Shown | Result |
|---|---|---|---|
| [Full run on the state of T016](crash-loop-test-6717-ms.txt), which contains T017 | Other container runs | **6,717 ms** | **Failed** |
| The same tests again | None | Not recorded | Passed |
| [Full run on the state of T024](crash-loop-test-8507-ms.txt), which contains T017 and the lock of T018 | Other container runs | **8,507 ms** | **Failed** |
| The same tests again, with the logs of the service | None | Not recorded | Passed |

**The start took 1,717 ms in the first failed run and 3,507 ms in the second.** That is calculated, not measured: the wait begins when the service saves the interruption, and for the third one of a single schedule it is exactly 5,000 ms. So the rest is the time from the start of the container to that moment. The logs of the service were not kept in the failed runs, so it can't be said which part of the start was slow.

**Without other load, the lock of T018 is not the reason.** In the last run, the service had the lock and had saved the interruption at most 56 ms after it began to listen, after each of 14 restarts that found an interruption.
