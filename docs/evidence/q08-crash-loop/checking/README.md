# How to judge the runs: patch the program, or make it simpler?

**Status: finished, not accepted as a checker.** The lead engineer approved way C (entry 394). The program that came out of it has 941 lines and [failed its final evaluation](fallback-assessment.md). Since entry 488 it only supplies figures. This page is the proposal as it was approved, with the estimates of that time.

| Where | What |
|---|---|
| [Final program and its 116 recordings](../research/db-log-program/4-final) | `check.py`, `harness.py`, SQL |
| [Final evaluation](../research/final-evaluation/README.md) by `architect-review` | Do not freeze. All 24 sealed cases with their results |
| [Assessment](fallback-assessment.md) | What failed, what the figures can show, the options |
| [Method](method.md) | How the moment of saving is measured |
| [Manual review](manual-review/final) of all status texts | By `architect` |

It changed how the moment of saving is measured. No limit of criterion v7.1 changed. [Version 1](v1/README.md) used the time of the change instead of the commit. Version 2 claimed too much about starts, see point 2 below.

## Why this question came up

The checking program works from outside: it asks the service every 0.1 s and derives from the answers when something was saved. After several correction rounds, `architect-review` still found six serious mistakes ([list](#what-each-way-notices)). **All real runs were judged correctly,** and all 936 rows of figures were right. The lead engineer had decided that this was the last round.

**The common cause:** the order of two events a few milliseconds apart is derived from answers about 110 ms apart. Every rule needs its own treatment of that gap.

## The three ways

| | A. Patch again | B. Only from outside (`architect-audit`) | **C. The database keeps a record** (`architect`) |
|---|---|---|---|
| Sources | Commands' lines, answers every 0.1 s, history after the restart | Commands' lines, kills, history after the last restart | Commands' lines, **a record of every change with its commit time**, kills, history after the last restart, one answer per second |
| When was a result saved? | Within about 110 ms | The same, if the answers are kept | At its commit |
| Order of saving, accepting and starting | Derived | Not checked | Read |
| Size | 969 lines, 1,152 lines of tests | About half (estimate) | **350 to 400 lines (estimate).** The part for order, starts and keys exists and has 44 |
| Verification | Open-ended: new mistakes in every round so far | Smaller, but the order stays unchecked | [Fixed in advance](#verification-with-a-fixed-end) |
| Foreign engine | Partly | Yes | Only the outside part |

Both reviewers prefer C, then B, then A.

## How C works

A trigger in the test database writes one row for each change of a schedule, an occurrence, an attempt or a gap. PostgreSQL adds the commit time (`track_commit_timestamp`). The service does not take part. A change that is rolled back leaves no row. The changes of one schedule never overlap, because each transaction locks the schedule first.

**The program checks:**
1. *Order, per schedule:* a due time is accepted only after the last occurrence is over, and it is the latest that had passed when the service decided.
2. *Starts, for the whole recording:* every start belongs to exactly one attempt whose commit time is not later than the start, in the same container life. **This does not prove that the service waited for the answer to its COMMIT.** A service that sends COMMIT and starts at once can look the same. Q04 has its own test for that: it holds the answer back and checks that nothing starts until the outcome is known. That test stays. The key is right, and no two commands of a schedule overlap.
3. *Results:* none is saved before its command has ended, the stated duration fits, and all are still there after the last restart.
4. *Status:* once a second, one answer is recorded. A wait of more than 2 s has a reason, and no answer contradicts itself, for example by showing the next due time as waiting while the last one is open.
5. *The numbers of v7.1,* unchanged.

**A reviewer who did not write the candidate reads** all different status messages and reasons, each with the state of its schedule. That covers claims about the cause.

**Uncertainty:** a run is inconclusive if an event lies within 50 ms of a limit *and* that decides the verdict.

## Tested

Two live runs of workload C by `architect` (Docker 29.6.2, Node 24, PostgreSQL 17). `architect-audit` reproduced the first, and built the defect with the early start. `architect-review` reproduced the second: 0, 0, 61 of 61 and 76 of 76. `architect-audit` came to the same figures as below from the raw data, without `order.py`. Files: [experiment.patch](experiment.patch), [order.py](order.py), [result.txt](result.txt).

| Service, second run | Violations found | Program so far |
|---|---|---|
| Approved order, no protection | 0 | Passed |
| **Correct, but every commit of a result takes 0.3 s longer** | **0,** and the results are dated 0.3 s later | Passed |
| Defect: accepts the next due time before the result is saved | 58 of 58 | Failed (2 of 58 found in the first run) |
| Defect: starts the command before the attempt is committed (`architect-audit`) | 76 of 76 | **Passed, wrongly** |

From the end of a command to the commit: 10 ms in the median, 14 ms at most without a defect.

**My check had three mistakes of its own on the way:** version 1 missed the early starts, the next one rejected every correct service, and the one after it missed 14 of the 76. Live services with one known defect showed the last two at once.

**Not tested:** the other workloads, the status check, the numbers of v7.1.

## Verification with a fixed end

1. **Before the program is written,** `architect-review` fixes a table, without assuming that a service locks correctly: for each rule one live service that breaks exactly this rule, one correct service for each workload, and about 12 difficult cases (limits, rollback, crash during a transaction, slow commit, lost answer to a commit). Each kind of mistake from the 64 kept histories and the six new ones gets a case.
2. `architect-audit` writes the program. **If it needs more than 400 lines, it comes back to the lead engineer.**
3. `architect-review` runs the whole table live. **At most one correction,** then the whole table once more.
4. All cases right: frozen. **One serious mistake left: no further correction,** back to the lead engineer.

The 64 histories stay in the evidence with their verdicts and reasons. They have no record of the database, so the new program cannot read them as they are.

## What each way notices

| Mistake found by `architect-review` | B | C |
|---|---|---|
| 1. Next due time accepted a few ms too early | No | Yes |
| 2. Saved time assumed too early | Partly | Yes |
| 3. Status shows waiting work before it is saved | No | Only if an answer contradicts itself |
| 4. Wrong key after the measured window | Yes, if all lines are read | Yes |
| 5. Wrong reason for a skipped due time | No | The reviewer reads it next to the state |
| 6. Wrong duration | No | Yes |

## Weaknesses of C

- **It looks inside.** That is allowed for experiments, not for the product tests. The kill test (Q13) keeps to the public interface and works for any engine.
- It works only for candidates on our own tables.
- **It can move the timing.** Each change means one more write. So each workload also runs once without the record, and the counts are compared.
- It shows no start before the commit, but not whether the service waited for the answer (point 2).
- PostgreSQL takes the commit time just before the change is on disk. If the disk stalls at that moment, the time is too early.
- A short wrong status between two recorded answers is not noticed.
