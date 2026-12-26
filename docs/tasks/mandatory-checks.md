# Mandatory checks of the real service

Decided by the lead engineer on 2026-12-25 (`llm-log/architect.md`, entry 488). Part of the acceptance of Q13 and of the QA. `developer` writes each test with the ticket named here. Someone else verifies it independently.

## Four defects that the checking program of Q08 missed

`architect-review` found them in the final evaluation and `architect` confirmed all four ([assessment](../evidence/q08-crash-loop/checking/fallback-assessment.md)). They were built into copies of recordings. **No service has shown them yet.**

### V1. A restart during a pause drops the owed work

- **Guarantee:** a pause holds accepted work, it does not end it (Q02 promise 1, Q05).
- **Defect:** a command is interrupted while its schedule is paused. The restart closes the occurrence as "unknown", as after a deletion.
- **Expected:** the occurrence stays open and visibly held. After the resume it runs again, with the same due time and key, before any newer due time.
- **Why it was missed:** the program looked for abandoned work only in active schedules, and otherwise for forbidden starts. Work that is given up quietly starts nothing.
- **Test:** pause while the command runs, kill, restart, read the history, resume, wait for the result. **Ticket T011.**

### V2. Two running attempts for one occurrence

- **Guarantee:** no overlap (Q02 promise 5), one decision at a time for each schedule (Q04).
- **Defect:** one transaction saves two running attempts for the same occurrence.
- **Expected:** at most one attempt without a result per occurrence, at every moment. The database itself refuses a second one.
- **Why it was missed:** the program compared each new attempt with the state before the transaction, so it didn't see the other one in the same transaction.
- **Test:** starts in the ledger and attempts in the history match one to one, also under simultaneous requests and kills. At no moment does an answer of the API show two running attempts. **Tickets T004 (rule in the database) and T006 (test), repeated in the chaos mode.**

### V3. A command that ran is recorded as "not started"

- **Guarantee:** nothing hidden (Q02 promise 3). "Not started" means that nothing was executed (Q02-R2).
- **Defect:** the command has started, and the attempt is later saved as "not started" because of a supposed shortage.
- **Expected:** "not started" only if the operating system never created the process. A start in the ledger always has an attempt that is running, completed or interrupted.
- **Why it was missed:** an attempt with this state left out the checks for its end and its interruption, and nothing compared it with the ledger.
- **Test:** real launch failures next to commands that start and are killed. No start in the ledger may belong to an attempt that is "not started". **Tickets T006 and T007.**

### V4. The API shows interrupted work as running

- **Guarantee:** an interrupted attempt is shown as interrupted (Q02 promise 3).
- **Defect:** after a restart, the history still says "running" for the attempt that was interrupted.
- **Expected:** as soon as the service answers after a restart, no attempt of an earlier process is shown as running.
- **Why it was missed:** the program compared ID and due time of an interrupted attempt with the API, but not its state.
- **Test:** the first answer after a kill already shows the attempt as interrupted, also while its recovery can't start yet, for example during a pause. **Tickets T006 and T011.**

### Which test finds which defect

| | Fixed test | Also |
|---|---|---|
| V1 | `pause.test.ts`, "the interrupted run is held, and runs again after the resume" (T011) | Compose restart (T026) |
| V2 | Rule in the database (T004). `kill.test.ts`, "after 20 kills at random moments" (T006) | Chaos mode, F3 |
| V3 | `launch.test.ts`, "nothing that started is ever shown as not started, also after kills" (T007) | Chaos mode |
| V4 | `kill.test.ts`, the first answer after the kill (T006). "The service answers nothing until the interruption is saved", for a wrong answer that lasts only a moment (T006). `pause.test.ts`, the same during a pause (T011) | Compose restart (T026) |

The fixed failures F1 to F3 below don't find V1, V3 or V4, and don't have to: each has its own test. Status claims S1 to S4 are checked in the same tests, S5 and S6 with T017.

## Fixed failures (Q13)

| | Situation | Expected | Defect it finds | Ticket |
|---|---|---|---|---|
| F1 | All places taken. A schedule that waits is paused, another one deleted. Then a place becomes free | Neither command starts. The paused one runs after its resume, with its original due time | A start that was decided before the pause is carried out after it | T026 |
| F2 | A command ends itself with `SIGTERM` once and has one retry | Saved as failed with the signal. The retry comes after 10 s with the same key and succeeds | The retry after a signal is forgotten. **`architect-review` built it in, and no test noticed. The product is correct** | T010 |
| F3 | The database saves a start, but the answer never arrives. The service stays alive | The command runs exactly once, as this attempt | A second attempt, or two starts | T026 |
| F4 | Full Compose restart, away for three due times: one command of 3 s, one of more than 12 s with a retry, a failed one waiting for its retry, a paused one with owed work | The short one is finished and never repeated. The long one is interrupted and repeated with the same key, and its retry is still unused. The planned retry comes. The paused one stays held. One explained gap, same rhythm, complete history | Something is only kept in memory or in the container, or a stop counts as a failure | T026 |

**What uses up a retry, and what doesn't:**

| End of an attempt | Saved as | Uses up a retry |
|---|---|---|
| Exit code other than 0, a signal, the time limit, ended by Linux when memory runs out | Failed | Yes |
| The service died, was stopped, or its container was ended | Interrupted | No |
| The database is away | Nothing new. The result is saved later | No |
| The command could not be created | Not started | No. It waits, or ends the occurrence if it can never work |

## Status claims

Every status is compared with independent evidence: the ledger of the commands and the saved rows. It covers:

| | Claim | Ticket |
|---|---|---|
| S1 | Waiting, running or completed | T004, T006 |
| S2 | The reason for waiting is the real one. **No definite reason as a fallback,** if nothing else is known | T006 to T011 |
| S3 | "No place" only if all places are taken at that moment | T009 |
| S4 | Retry or recovery, which one, and the planned time | T006, T010 |
| S5 | Protective wait and its release time | T017 |
| S6 | The cause of a crash is shown as unknown, unless it is proven. **No schedule is ever named as the cause** | T006, T017 |

S2 and S3 come from a real finding: the test service of Q08 said "no place" while places were free ([review](../evidence/q08-crash-loop/checking/manual-review/final/README.md)).

## Crash loops

Required by the lead engineer with Q08 (`llm-log/architect.md`, entry 741). On the real service, with the ledger as the independent evidence. **A test that already covers a row is extended or named, not written again.** No limit is relaxed to make one pass.

| | Check | Expected | Ticket |
|---|---|---|---|
| C1 | The service is killed again and again after the start of the same schedule | The waits grow as decided. The status shows code, number and end of each wait, and the next start matches | T017 |
| C2 | The crashes stop, nobody does anything | The same occurrence completes by itself, with its original due time and key | T017 |
| C3 | Work that is owed during all crashes, also of suspects that wait | Nothing is dropped, skipped or given up. No retry is used up | T017 |
| C4 | A success is saved, then more crashes | No further start for this key (O12) | T017, with the kill test |
| C5 | Several schedules and crashes | Never two processes of one schedule, never more than the places, one suspect at a time except in the cases that are allowed | T017 |
| C6 | A healthy command is itself a suspect. The likely schedules are paused, each pause is confirmed | It gets its result. The paused ones start nothing, and after their resume they go on with the same key | T017 |
| C7 | A command uses up the memory of the container | It fails by a signal, or its shell reports the failure of its child. The service isn't restarted, a neighbour isn't interrupted, the retry comes. Without the score, the same test fails | T025 |
| C8 | Workload A: one schedule crashes the service at each start, three healthy ones run next to it | Each result of the 2 s command within 25 s, 5 to 10 crashes, waits that grow, everything owed completes. Only the target of 17 s gives a warning instead of a failure. Without protection the check fails | T017 |

**The proven cycle** (crashes 600 s and 5 s after the start, a healthy command of 3,300 s, [case 1](../evidence/q08-crash-loop/starvation/README.md)) stays the regression scenario for any later improvement. It is a calculation of days, no test in CI.

## Repeating a creation or an import

Required by the lead engineer with Q11 and Q12 (`llm-log/architect.md`, entry 579). The details are in the tickets.

| | Check | Ticket |
|---|---|---|
| R1 | Simultaneous equal requests with the same key create once | T016 |
| R2 | A lost answer, then a repeat | T016, T015 |
| R3 | The same key with other content | T016, T015 |
| R4 | The same JSON in other bytes | T016, T015 |
| R5 | The same key for a creation and an import | T015 |
| R6 | A repeat after a restart, a pause and a deletion | T016, T015 |
| R7 | An invalid import leaves nothing behind | T015 |
| R8 | Repeated import with the same key, and with another one | T015 |
| R9 | Imported schedules stay paused | T015 |
| R10 | Two environments never use the same key for a run | T015 |

## Stopping, outage and ownership

Required by the lead engineer (`llm-log/architect.md`, entry 624). With the real service and the Compose file of the product. The file of the commands decides, not the history alone.

| | Check | Expected | Ticket |
|---|---|---|---|
| O1 | Stop during a short command | Ends in time, result saved, never repeated | T024 |
| O2 | Stop during a command that takes longer than the time left | Interrupted, not failed, no retry used up, repeated with the same key | T024 |
| O3 | Stop while a result is being saved | Saved once or repeated with the same key, never both | T024 |
| O4 | Database away while commands run | They finish, with time limit and clean-up. Nothing new starts | T018 |
| O5 | Second instance on the same database | It ends with a clear message. Nothing was changed, started or marked | T018 |
| O6 | Database back, with results that are known but not saved | Saved, not repeated | T018 |
| O7 | The service is killed during the outage | Repeated with the same key. Nothing else is lost | T018 |
| O8 | The connection with the lock is cut, the others stay | Once the service has handled the loss, or 2 s after it has sent its last question that was answered, no command is launched and no change begins until its ownership is proven again ([details and exceptions](../decisions/q08-2-stopping-and-outages.md#how-long-a-proof-of-ownership-counts)). A running command isn't repeated | T018 |
| O9 | HTTP before the first ownership and while it is lost | 503 for every change. Before the first ownership 503 for everything | T018 |
| O10 | Database restarted while a second instance waits | Whoever gets the lock goes on, the other one ends. Record how long both ran commands, if at all | T018 |
| O11 | A clean-up that hangs, then recovers | Visible after a second with reason and time, no new start, other schedules on time, continues by itself | T005 |
| O12 | No start after a confirmed success | See below | T006 |
| O13 | **The owner changes while a command runs:** the old service loses the lock, a second one takes over, then the old one reaches the database again | The old one ends by itself with a clear message and saves nothing. Afterwards no process of its commands is left, also none that detached itself. The new one repeats the work with the same key. The ledger shows how long both ran | T018 |

**O12, the order counts.** A start is forbidden if the API had already shown the success before it. The test reads the success first and the length of the command's file afterwards. Every later line for this key is a violation. That needs no comparison of clocks. A repeat before the success was **saved** is allowed, and the test must accept it. A repeat after it was saved but before it was shown is forbidden too, but can't be told apart from outside, so this check doesn't find it. The defect that repeated 17 saved successes (`replay.patch`) has to fail for exactly this reason. `architect-review` checks that with the original defect.

## Showing that a test works

Where practical, the defect is built in on purpose, once, and the test must fail. The output goes into the report of the ticket. `architect-review`, `architect-audit` or QA repeats V1 to V4 on their own. A corrected defect names its ticket and commit.
