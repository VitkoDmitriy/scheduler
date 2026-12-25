# Q10: is the last line of an error message still missing when a command has ended?

**Conclusion:** often. Without waiting, the last line was missing in 0 to 83 % of the runs, depending on what the command did. With a wait for the end of both streams it was never missing, and the longest wait was 7.89 ms.

Node tells us about the end of a process (`exit`) and the end of its output (`end` of each stream) separately, and the first can come earlier.

| Command | Without waiting | With waiting, at most 100 ms | Longest wait |
|---|---|---|---|
| Fails at once with one line | 40 of 48 missing | 0 of 48 | 3.76 ms |
| 64 MiB, then one line, from a shell | 1 of 48 | 0 of 48 | 0.23 ms |
| 64 MiB, then one line, from one process | 0 of 48 | 0 of 48 | 2.60 ms |
| Leaves a process that holds the output open, ended at `exit` | 40 of 48 | 0 of 48 | 7.89 ms |

By `architect-audit`, 25 December 2026: [script](audit/exp_exit_wait.mjs), [output with the command](audit/exp_exit_wait.txt), [expectation written down before](audit/position-before-reading.md). Node 24.24.0 on Linux arm64 in Docker Desktop, 2 CPUs, 384 MiB, 8 commands at a time.

`architect` checked it with its own short script: [script](exit.mjs), [output](exit.txt). 60 runs each, the same end is examined before and after the wait.

| Command | Missing at `exit` | After the end of the streams | Longest wait |
|---|---|---|---|
| Fails at once | 0 of 60 | 0 | 3.7 ms |
| 12 ms before the last line | 5 of 60 | 0 | 5.3 ms |
| Works for 200 ms, then fails | 15 of 60 | 0 | 3.3 ms |
| Node script that throws | 1 of 60 | 0 | 1.6 ms |

The shares differ a lot between the two, also for the same kind of command. **How often a line is lost depends on timing. That it can be lost is certain.**

## The other view

`architect-review` had measured before: with a 64 MiB command, 4 and 5 of 8 last markers were missing at `exit` ([report](../review-archive/q10/output/REPORT.md)). Of 32 short commands it lost none. It recommended to save **without** a wait on purpose, and to look at it again if the last line had to be kept. It has not seen the newer measurements.

## What is not shown

- No run reached the 100 ms. That limit is a judgment: more than ten times the longest wait, and short compared with a recovery.
- A machine under heavy load, or a process that keeps the output open although the clean-up ran. The product has a test for the limit.
- On macOS nothing was missing in a trial run. Only Linux shows the problem.

## Growth of the history

Measured by `architect-review` with 100,000 occurrences in PostgreSQL 17: [report](../review-archive/q10/growth/REPORT.md). One trial, not reproduced by anyone else. The figures and their limits are in [DESIGN.md](../../decisions/q10-history-and-output.md#how-much-space-the-history-needs).

Approved wording: [proposal v2](proposal-v2.md), with the conditions in [DESIGN.md](../../decisions/q10-history-and-output.md).
