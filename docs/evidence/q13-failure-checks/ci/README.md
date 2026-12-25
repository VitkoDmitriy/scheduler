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

| Failed | What the logs show | State |
|---|---|---|
| A `cron.test.ts:67`, one attempt instead of two | Due 21:40:00, the command takes 3 s. The next life began at 21:40:11 and found no interrupted attempt. So the command had ended and was saved before the kill, and nothing was lost | Read by `architect`, check open |
| B `cron.test.ts:141`, count of a year not done after 120 s | Slow or stuck: not known yet | Open |
| C `delete.test.ts:113`, a planned retry in the history | The failure was saved at 21:39:05.309, about 0.19 s before the deletion came. The retry had been planned rightly at that moment | Read by `architect`. Open: proof that it never started |
| D `late-commit.test.ts:47`, "inconclusive: the restart took too long" | The proxy held the COMMIT only for a limited time | Open |
| E `launch.test.ts:246`, "inconclusive: no kill has cut off a command" | Not known yet | Open |
| F `pause.test.ts:56`, `succeeded` instead of `running` | The command had ended about 0.2 s before the pause | Read by `architect`, check open |

**All six block the delivery** until they are resolved. `developer` looks for the causes on its own and corrects, `architect-review` checks.
