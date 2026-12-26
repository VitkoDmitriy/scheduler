# Runs on GitHub Actions, native Linux

Reported by the lead engineer, who pushes and reads the results. No agent has looked at GitHub. For runs 2 and 3, the lead engineer gave `architect` the archive that the run had saved.

## Run 1: failed

| | |
|---|---|
| Commit | `2efbc8c08222c1493807404407f47b9a8f21691a` |
| Job | `test`, on `ubuntu-latest`, 17 seconds |
| Unit tests | 59 passed, 1 failed |
| Failed | `test/unit/start.test.ts:35`, "outside of its container the service refuses to start and says why", assertion in line 39 |
| Expected | `/The service cannot start: .*container/` |
| Got | `The service cannot start: it has to be started directly by Docker's init` |
| Not run | Integration tests, kill test and its deliberate defects, because the command ends at the first failed suite |

**Cause** (read from the code by `architect`, reproduced by `developer` in a Linux container on a Mac, where the same test fails with the same message and the other 59 pass): the service refused to start on both systems, but for different reasons. On macOS the first check ends it, because the platform isn't Linux. On a Linux host this check passes, and the next one finds that the parent of the service isn't Docker's init. The test knew only the reason of macOS.

**So it is an assumption of the test, not a hole in the safeguard.** The message was correct, but it didn't say that the service belongs into its container. The correction is `257d5d0` (T021): the message names the container, and the test also expects the exact reason of its platform. The checks themselves are unchanged. All suites now run in CI, also after one that failed.

**More places that could fail there without a fault of the service** were found by `architect-review` by reading: two tests that depend on the speed of the machine or on the moment, five builds at once, and lost logs. They are corrected in `2d95b0e`, without relaxing a check or a limit. Nobody knows yet whether that is enough.

**What this run doesn't show:** whether the service itself works on native Linux. No test with containers has run there yet.

## Run 2: failed

| | |
|---|---|
| Commit | `83dcc3c043a5b3d3b4c66c321d10a537de30b1fe` |
| Evidence | The archive of GitHub, 53 files, SHA-256 `a7be053759d9f23264121c85b2b6e2f41f261867428cf7266250c92b87c741ec`, given to `architect` by the lead engineer |
| Unit tests | 60 passed |
| Integration tests | **78 of 84 passed** |
| Kill test | 2 passed |
| Deliberate defects | All 5 caught |

**This was the first time that the service itself ran on native Linux with x86.** The promises of the kill test held there.

`developer`, `architect` and `architect-review` read the logs separately: **no fault of the service was found.** On this slower machine, looking into a container took a second or more, so commands of fixed length were over before the pause, the deletion or the kill.

| Failed | Cause | Cause proven? | Reproduced before the correction | Corrected test under the same delay |
|---|---|---|---|---|
| A `cron.test.ts:67`, one attempt instead of two | The command had ended, and its result was saved when the service came back. Nothing was lost | Likely | Yes | Passed |
| B `cron.test.ts:141`, the count of a year not done after 120 s | Slow, not stuck. With 0.2 processors, the old test ended with the right number after 184.5 s, and other work went on meanwhile | Likely | Only the slowness | Passed |
| C `delete.test.ts:113`, a planned retry in the history | The failure was saved 0.185 s before the deletion. The retry had been planned rightly at that moment. That it never started is not shown by this run, another test covers it and passed | Yes | Yes | Passed |
| D `late-commit.test.ts:47`, "the restart took too long" | The database ends an open transaction after 5 s, and the kill took about 13 s | Yes | Yes | Passed |
| E `launch.test.ts:246`, "no kill has cut off a command" | The second and the third kill each interrupted two attempts. The old test counted only occurrences that had already ended, so it didn't see them. Corrected on 25 December 2026: this table first said that no kill had hit a running command | Yes | No | Passed |
| F `pause.test.ts:56`, `succeeded` instead of `running` | The command had ended by itself before the history was read | Likely | Yes | Passed |

**The delay:** every `docker` command of the tests started 1.5 s late, with 2 processors. On the Mac without it, none of the six failed. Corrected in `0ba7ef2`, eight more tests with the same weakness in `3291761`. [Run 3](#run-3-failed) shows them on GitHub.

**Independent checks:**
- **`architect-review`** read the logs on its own: no violation is established, but these logs alone can't exclude every one. For A and F it calls the cause likely, not proven, because the exact end of the commands isn't in the logs. It built three defects into the service. The corrected tests caught a lost recovery and a retry after a deletion, but not a pause that ends by itself. That test and the one for D were corrected again in `ff8e373`. A pause that ends by itself now fails, and the check of D passed 2 of 2 times with the file of the commands read 2.2 s late. `architect-review` confirmed both with one run each.
- **QA** repeated kill, deletion and pause on the service with programs of its own, each while the command ran and right after its end, at normal speed and with 0.2 processors each for service and database. All 12 cases held. After the deletion, no retry started.

**All six passed in run 3.**

## A slow machine, simulated before the next run

Many tests were added or changed after run 2. So `developer` ran all integration tests and `kill.test.ts` once on `d26789f` like in the simulation above: every `docker` command 1.5 s late, two processors.

**150 of 163 passed, and no fault of the service was found.** The 13 failures had eight causes, all in the tests:

| Test | Why it failed | Correction |
|---|---|---|
| `kill.test.ts`, the first kill | The command of 3 s was over before the kill. The two tests after it then met a stopped service | `8e077a4`, `9f7fd06` |
| `crash-loop.test.ts` | The kill came after the time limit of 15 s | `32e8471` |
| `ownership.test.ts`, the lock is lost | The command had ended before. The lock stayed away and let three more tests fail | `74c536f`, `a709591`, `3a54faf` |
| The same, an old answer | The pause never hit the moment with a question on its way | `8ba2a93`, `bf9eaee` |
| The same, a second service | The command of 25 s was over before its starts were counted | `c0008a7` |
| The same, the database restarts | A newer history was compared with an older ledger | `42e90ab`, `6ad4540` |
| `places.test.ts` | The planned time of the retry had passed before the reason was read | `adbcf6c` |
| `stop.test.ts` | The request was held for a fixed time, not until the stop | `eda0eb0`, `eb903a6` |

**Now commands and requests wait for a sign from the test instead of for a fixed time.** No limit of the service and no expected wait was changed. After the corrections, the five files passed with the delay, 38 of 38, and without it. Each corrected test also noticed a defect that was built into the service for it.

**The first corrections were not all right.** `architect-review` replayed them and found two tests that noticed less than before, one that a correct service could fail, and two that could disturb the next test. The table names the second corrections too. `ownership.test.ts` and `stop.test.ts` then passed again with the delay, 26 of 26.

**What the test of the crash loop can't notice:** two defects of the rule that make no difference to any of its six waits.

**Seven more places read a correct state too early,** for example "ended, not saved yet" instead of the result. `developer` noticed the first one when a test failed once with five runs side by side, and `architect-review` found two by reading. To find the others, `developer` ran all integration tests twice with a changed service: once every result was saved 1 s later, once every command was launched 1 s after its saved start. Corrected in `67c4f98`, `bfd3241` and `223490a`, the last two after `architect-review` had found that the first correction checked less in two places. The tests that measure how punctual the service is still failed there, as they should.

**This is a simulation on a Mac.** It replaces no run on GitHub.

## Run 3: failed

| | |
|---|---|
| Commit | `c6d4ed2c92bbd426a6abfe5725cd7e5e4525f445` |
| Evidence | The archive of the integration job, 64 files, SHA-256 `cddad327de10d687f0fe7617155e353d2706607c0b3e6ac904cfc25f9e6f9247`, given to `architect` by the lead engineer |
| Integration tests | **158 of 160 passed,** also the six that had failed in run 2 |

**Both failures are faults of the tests.** `developer`, `architect` and `architect-review` read the logs separately and came to the same order of events. `developer` then got both failures from the old tests on the Mac, with each `docker` command 3 s late.

**1. `ownership.test.ts:459`, "started at …".** The test wants to take the lock away between the decision to start a command and its launch. That time is 5 s. Its own preparation took about 11 s.

| UTC | Event |
|---|---|
| 06:59:22.4 | The start is saved, the launch is held back for 5 s |
| 06:59:27.416 | The command starts. The service has its lock |
| 06:59:33.270 | The lock is taken away, for the first time in this project |
| 06:59:42.849 | The same service has it again |

There was one service, no takeover and no restart. So the failure doesn't touch the [2 s after a takeover](../../../decisions/q08-2-stopping-and-outages.md#only-one-instance-owns-the-installation).

**2. `output.test.ts:214`, no retry seen within 60 s.** The test waited until a file had exactly two lines. The first command ran so long that the next due time came before its retry, and both then ran at once. In the replay, two lines existed for 16 ms between two looks, and then there were three. The logs of GitHub don't show the starts themselves, so for that run this is a conclusion.

**The machine was overloaded.** Between 06:59:30 and 07:00:00, 16 test projects ran at once, and a `docker` command took about 3.5 s.

**What has changed since:**
- The launch in the first test now waits for a sign, which comes only after the service itself has reported the loss (`f518ab6`, `7e4cca8`). Every start is compared with the moment at which the service noted that the lock was back.
- The second test recognizes the retry by its key and its place in the history, not by the number of lines, and exactly one retry may start (`fedd96c`, `7e4cca8`).
- GitHub runs the integration tests in two jobs, each with half of the files, and two files at once instead of four (`9c1cfad`). Both halves together are the same 160 tests, and 166 since [T028](../../../tasks/T028-start-with-many-schedules.md).

## Run 4: passed

| | |
|---|---|
| Commit | `a639aa572a4c0465195c8590346214884e6f8bab`, pushed at 08:08 UTC on 26 December 2026 |
| Result | **Every job passed** |
| Source | The lead engineer read the results on GitHub (`llm-log/architect.md`, entry 1474). A successful run leaves no evidence archive, so `architect` has not seen its logs |

**Crash loop on native Linux,** the longest time until a result, with 5 crashes:

| Command | Result after | Limit |
|---|---|---|
| Fast | 0.96 s | |
| Medium | 15.98 s | Target 17 s, hard limit 25 s |
| Long | 13.93 s | |

The chaos mode passed with 60 s and seed 1.

**This commit is the verified baseline.** The independent final reviews look at exactly this state.

## Run 5: passed

| | |
|---|---|
| Commit | `778e001853f17e812815748a5fd660fe05859361` |
| Result | **All six jobs passed,** in 9 minutes 24 seconds |
| Source | The lead engineer read the results on GitHub (`llm-log/architect.md`, entry 1622). A successful run leaves no evidence archive, so `architect` has not seen its logs |

This is the first run with the [start with many schedules](../../../tasks/T028-start-with-many-schedules.md) and its tests.

**Crash loop on native Linux,** the longest time until a result, with 5 crashes:

| Command | Result after | Limit |
|---|---|---|
| Fast | 0.88 s | |
| Medium | 16.91 s | Target 17 s, hard limit 25 s |
| Long | 13.34 s | |

All other limits were met, so there was no warning. The margin to the target was 0.09 s, and a later run can miss it without a change of the service. The chaos mode passed with 60 s and seed 1.
