# Run 2 on GitHub: what happened in the six failures

Read by `developer` from the logs of the service in the archive of GitHub, commit `83dcc3c`. All times are UTC on 2026-12-25, as the service wrote them. Conclusions are marked. The summary is in the [README](README.md).

**In common:** one command of `docker compose` took a second or more on the runner. Finding a line in a file, or killing the service, needs several of them one after the other. The tests expected a command of a fixed length to be still running after that.

## A. `cron.test.ts:67`: one attempt instead of two

Log `scheduler-test-3c53fff1`. The command takes 3 s.

| Time | Event |
|---|---|
| 21:40:00.0 | First due time. The ledger of the test has its start |
| about 21:40:03 | The command ends *(calculated)* |
| 21:40:11.445 | The killed service listens again |
| 21:40:11.722 | Its database is ready. **The line "an earlier process was interrupted" is missing.** The service writes it whenever it finds an attempt without a result |
| 21:41:00 | Second due time, runs normally |

**Proven:** at the restart there was no attempt without a result, so the end had been saved before the kill. No recovery was due. The second due time could only run because the first was finished. Nothing was lost.

## B. `cron.test.ts:141`: the count of a year is not finished after 120 s

Log `scheduler-test-28516bc4`.

| Time | Event |
|---|---|
| 21:39:23.983 | The killed service listens again, and the count begins from the start |
| 21:39:24 to 21:41:24 | 849 questions, all answered with 200, the slowest after 163 ms. No warning that a count has failed |
| 21:41:24.2 | The test gives up |

**Known:** the service was not stuck as a whole, and the counter reported no error. **Likely:** it was only slow, see [below](#b-slow-not-stuck). A year has 525,600 due times. They need 16 s of computing time on an Apple M2 Pro. The runner needed 1.9 times as long for the unit test of the same count (2,540 instead of 1,334 ms). The counter pauses 10 ms after each 10 ms, and four test files shared two processors.

## C. `delete.test.ts:113`: a planned retry in the history

Log `scheduler-test-74ff5645`, schedule `f385021a`.

| Time | Event |
|---|---|
| 21:39:05.309 | The command fails, and its retry is planned for 21:39:15.309 (both from the message of the test) |
| 21:39:05.494 | The deletion arrives, and is answered 24 ms later |
| 21:39:05.524 | The test reads the history |

**Proven:** the failure came 185 ms before the deletion. The entry truthfully says what was planned at that moment. **Not shown by this run:** that the retry never started, because the test ended here. The next test in the same file covers exactly this case (a planned retry, then a deletion, then 12 s without a start), and passed.

## D. `late-commit.test.ts:47`: inconclusive

Log `scheduler-test-ab99705c`.

| Time | Event |
|---|---|
| 21:39:55.015 | Second life of the service. It decides on a second attempt, and the proxy holds the COMMIT back |
| about 21:40:00.5 | The database ends the transaction, because the service allows it 5 s *(calculated)*. The proxy notes "commit lost" |
| 21:40:08.475 | Third life of the service |

**Proven:** the COMMIT was lost before the service was back, so the situation of this test never existed.

## E. `launch.test.ts:246`: inconclusive

Log `scheduler-test-10c7a45c` and the message of the test. The test killed the service three times, at any moment. The command runs for 1 s and can only start after another one has made its directory, every 3 s.

| Time | Event |
|---|---|
| 21:40:46.306 and 46.317 | The two schedules of this test are created |
| 21:40:56.947 | First restart. No line about interrupted attempts |
| 21:41:14.122 | Second restart, then "an earlier process was interrupted" with 2 attempts |
| 21:41:32.379 | Third restart, then the same line with 2 attempts |

**Proven:** the second and the third kill interrupted attempts. The log doesn't say of which schedules, and not whether their commands had started. The test counted only occurrences that had already ended, and among those no command had been cut off. **So it couldn't judge what it wanted to,** and said so. Whether a kill hit a running command stays open.

*Corrected on 2026-12-25 after the review: this section named the log `scheduler-test-7eba35e6`, which belongs to another test, and said that no kill had hit a running command.*

## F. `pause.test.ts:56`: `succeeded` instead of `running`

Log `scheduler-test-33d949a0`. The command takes 3 s.

| Time | Event |
|---|---|
| 21:41:14.958 | Schedule created, due every 4 s |
| 21:41:18.96 | First due time |
| about 21:41:22.0 | The command ends *(calculated)* |
| 21:41:22.148 | The pause arrives, and is answered 26 ms later |
| 21:41:22.258 | The test reads the history: `succeeded` |

**Proven:** the history was read 3.3 s after the due time, longer than the command takes. **Likely:** it had ended about 0.2 s before the pause. The state was right in any case.

## Reproduction on a Mac

Commit `83dcc3c`, the same tests as on GitHub.

1. **Two processors for tests, services and databases, all integration tests, four files at once:** none of the six failed. The processors of the Mac are faster, and Docker itself runs outside of this limit.
2. **A fault at a fixed point:** each `docker` command of the tests starts 1.5 s late, services and databases on two processors. The old tests: the five files with the six failures. The corrected ones: these five and five more.

| | With the old tests | With the corrected tests, same delay |
|---|---|---|
| A | Failed with the message from GitHub | Passed |
| B | Passed. The delay doesn't slow down the count, see below | Passed |
| C | Failed with the message from GitHub | Passed |
| D | Failed one step earlier: the command had ended before the first kill. **With only the second restart 6 s later, without any other delay: failed with the message and the log of the proxy from GitHub** | Passed |
| E | Passed, by chance | Passed |
| F | Failed for the same reason, one step later: the command had ended before the kill | Passed |

**E needed two corrections.** With the first one, the test was still inconclusive under the delay: the history already had enough other results, so the test judged it before the run that was cut off had been repeated. Now it waits for the end of exactly this run.

**More tests had the same weakness.** The delay made these fail as well: a clean-up that hangs, two tests of an output that is held open, places with a kill, places that are only reserved, two tests of repeated creations, and a retry that is killed. None of them showed a fault of the service. They are corrected in the same way and pass with the delay.

**What this doesn't show:** whether the tests pass on GitHub. Only a run there can confirm it.

## B: slow, not stuck

The old test with its whole year, alone on the Mac, without the limit of 120 s. After the kill, the container of the service got a fifth of a processor (`docker update --cpus 0.2`).

| | |
|---|---|
| Count after the restart | 184.5 s, longer than the limit that failed on GitHub |
| Result | 525,599 due times, the right number |
| Requests answered meanwhile | 1,339, the slowest after 303 ms |
| Starts of another schedule, due every second | 184 |

So a service with too little computing time shows what GitHub showed, and it does finish. **That this was also the cause on GitHub is likely, not proven,** because that run ended before the count did.

The test now uses 150 days, 216,000 due times. That is 41 % of a year, so about 76 s under the same conditions *(calculated)*. The limit of 120 s is unchanged. The test ends as inconclusive if the count is not still running at every request, right before the kill, and after the restart.
