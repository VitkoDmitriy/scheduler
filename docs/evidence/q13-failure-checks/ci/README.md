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

**Cause** (read from the code by `architect`, reproduction by `developer` is open): the service refused to start on both systems, but for different reasons. On macOS the first check ends it, because the platform isn't Linux. On a Linux host this check passes, and the next one finds that the parent of the service isn't Docker's init. The test knew only the reason of macOS.

**So it is an assumption of the test, not a hole in the safeguard.** The message was correct, but it didn't say that the service belongs into its container. The correction is in T021.

**What this run doesn't show:** whether the service itself works on native Linux. No test with containers has run there yet.
