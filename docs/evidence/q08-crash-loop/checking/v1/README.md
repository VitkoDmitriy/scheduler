# How to judge the runs: patch the program, or make it simpler?

**Status: proposal v1 of `architect`, not approved.** It changes how a saved result is dated. No limit of criterion v7.1 changes.

## Why this question came up

The checking program works from outside: it asks the service every 0.1 s and derives from the answers when something was saved. After four correction rounds, `architect-review` still found six serious mistakes ([list](#what-each-way-notices)). All real runs were judged correctly. The lead engineer had decided that this was the last round.

**The common cause:** the order of two events a few milliseconds apart is derived from answers that are about 110 ms apart. Every rule needs its own treatment of that gap, and each one was a source of mistakes.

## The three ways

| | A. Patch again | B. Only the outside view (`architect-audit`) | C. The database keeps a record (`architect`) |
|---|---|---|---|
| Sources | Commands' lines, answers every 0.1 s, history after the restart | Commands' lines, kills, history after the last restart | Commands' lines, **a record of every change that the database writes itself**, history after the last restart, container ends |
| When was a result saved? | Within about 110 ms | Within about 110 ms | Within a few ms |
| Order of saving and accepting | Derived | Not checked | Read directly |
| Status messages | In the program | Not checked | All different messages are listed, and a reviewer reads them |
| Size | 969 lines and 1,152 lines of tests | About half (estimate of `architect-audit`) | **Estimate: up to 300 lines.** The part for the order has 39 |
| Works for a foreign engine | Partly | Yes | The outside part only |

## How C works

A trigger in the test database writes one row for each change of a schedule, an occurrence, an attempt or a gap, with a running number and the time. The service does not know about it. A change that is not committed leaves no row. Changes of one schedule are always one after the other, because each transaction locks the schedule.

**The program checks:**
1. *Order, per schedule:* the next due time is accepted only after the last occurrence is over, it is the latest that has passed, and there is never a second attempt at the same time.
2. *Against the lines of the commands, for the whole recording:* every start has a saved attempt and the right key, no two runs overlap, no result is saved before its command has ended, and the stated duration fits.
3. *Against the history after the last restart:* every saved result is still there.
4. *The numbers of v7.1,* unchanged: deadlines, counts, waits of the culprit, restarts, pause and deletion.

**One rule for uncertainty:** an event closer than 50 ms to a limit that decides the verdict makes the run inconclusive.

**A reviewer who did not write the candidate reads** the list of all different status messages and reasons, with the state of the schedule at that moment.

## Tested

One live run of workload C, by `architect`, three services at the same time (Docker 29.6.2, Node 24, PostgreSQL 17). Files: [store.patch](store.patch), [order.py](order.py), [result.txt](result.txt).

| Service | Record: violations of the order | Program so far |
|---|---|---|
| Approved order, no protection | 0 | Passed |
| Started work first (rejected in Q07), counts are 0 | 0, the order within a schedule is correct | Failed, as it must |
| **Deliberate defect: accepts the next due time after the command has ended and before the result is saved** | **58 found** | 2 found |

From the end of a command to the saved result: 9 to 16 ms in the median, 23 ms at most. The answers over HTTP were 108 ms apart. The counts of both ways agree.

**Not tested:** the other workloads, the numbers of v7.1, more than one run, a reproduction.

## What each way notices

| Mistake found by `architect-review` | B | C |
|---|---|---|
| 1. Next due time accepted up to 4 ms too early | No | Yes, by the order |
| 2. Saved time assumed too early | Partly | Yes, it is recorded |
| 3. Status shows waiting work before it is saved | No | **No.** The reviewer sees only the messages |
| 4. Wrong key after the measured window | If all lines are read | If all lines are read |
| 5. Wrong reason for a skipped due time | No | The state is recorded, the reviewer reads the reason |
| 6. Wrong duration | No | Compared with the lines of the command |

## Weaknesses of C

- **It looks inside.** That is allowed for experiments, but not for the product tests. The kill test (Q13) keeps to the public interface.
- It only works for candidates on our own tables. For an engine, only the outside part would remain.
- The time is taken just before the commit, not at it.
- It adds one write for each change, which can move the timing slightly.
- The recordings so far have no such record. Bad and good services have to run again, and the 64 kept histories cannot be used as they are.
