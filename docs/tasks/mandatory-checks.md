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

## Showing that a test works

Where practical, the defect is built in on purpose, once, and the test must fail. The output goes into the report of the ticket. `architect-review`, `architect-audit` or QA repeats V1 to V4 on their own. A corrected defect names its ticket and commit.
