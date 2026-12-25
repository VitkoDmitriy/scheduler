# Runs on GitHub Actions, native Linux

Reported by the lead engineer, who pushes and reads the results. No agent has seen the logs on GitHub.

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

`developer` and `architect` read the logs separately and came to the same result: **no fault of the service was found.** On this slower machine, looking into a container took a second or more, so commands of fixed length were over before the pause, the deletion or the kill.

| Failed | Cause | Cause proven? | Reproduced before the correction | Corrected test under the same delay |
|---|---|---|---|---|
| A `cron.test.ts:67`, one attempt instead of two | The command had ended and was saved before the kill. Nothing was lost | Yes | Yes | Passed |
| B `cron.test.ts:141`, the count of a year not done after 120 s | Slow, not stuck. With 0.2 processors, the old test ended with the right number after 184.5 s, and other work went on meanwhile | Likely | Only the slowness | Passed |
| C `delete.test.ts:113`, a planned retry in the history | The failure was saved 0.185 s before the deletion. The retry had been planned rightly at that moment. That it never started is not shown by this run, another test covers it and passed | Yes | Yes | Passed |
| D `late-commit.test.ts:47`, "the restart took too long" | The database ends an open transaction after 5 s, and the kill took about 13 s | Yes | Yes | Passed |
| E `launch.test.ts:246`, "no kill has cut off a command" | Three kills at moments that the test didn't control, and none hit a running command | Yes | No | Passed |
| F `pause.test.ts:56`, `succeeded` instead of `running` | The command had ended by itself before the pause | Yes | Yes | Passed |

**The delay:** every `docker` command of the tests started 1.5 s late, with 2 processors. On the Mac without it, none of the six failed. Corrected in `0ba7ef2`, eight more tests with the same weakness in `3291761`. **The check by `architect-review` and a new run on GitHub are open.**

**All six block the delivery** until they are resolved. That needs a run on GitHub.
