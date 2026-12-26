# Design

A scheduling service: callers register commands over HTTP, the service runs them when they are due and keeps a record of every run. This document is for the engineer who picks it up next. It gives the whole picture on a few pages. Each decision has its own file with the options, the reasons, the evidence and all details. **If this page and a decision file differ, the decision file counts.**

**Status:** Q01 to Q13 and Q15 are decided. The service is complete, what it lacks is under [Known limits](#known-limits). Q14 is the final review before the submission. The [decision index](llm-log/commits.md) links every decision to its discussion and commit. Words with a fixed meaning are in the [glossary](GLOSSARY.md). "The lead engineer" is the author of this submission, who made every decision. "The team" are the AI agents that did the research, the code and the reviews.

"The brief" is the company's take-home brief, version 6. The company also answered three questions in writing, cited here as clarifications 1-3: agent time doesn't count as working time, an existing engine is allowed if this document gives the reasons, and killing and restarting the application process is enough.

## The guarantee and its price

**Every due time that the service has accepted is run until one attempt is completed.** Completed means that the command ended and its result is saved, not that it succeeded.

| The service promises | It does not promise |
|---|---|
| **At least once.** A run that was cut off by a crash starts again, as often as needed | That a command runs only once |
| **No repeat after a result.** Once a result is saved, only a configured retry can run the work again. If that retry is cut off, it is recovered too | That a side effect happens only once |
| **One key per due time.** Every attempt gets the same `SCHEDULER_IDEMPOTENCY_KEY`, no other due time ever does | That every due time runs. After downtime only the latest one does, the others are recorded as skipped |
| **No overlap.** A new attempt starts only when no process of the last one is left in the container | That it starts at an exact moment. It is typically 0.1 s late, and waits if all places are taken |
| **Nothing hidden.** Every attempt and every skipped range is in the history, with the reason as far as it is known | A cause that it can't know. It says "unknown" then |

**The price: a command can run twice.** If the service dies after the work is done and before the result is saved, the work is repeated. The service can't save its record and cause the effect of the command in one step, so no design here can promise exactly once. **Commands, or whatever receives their effects, have to recognize the key or tolerate a repeat.**

**Where the promise ends:** the schedule is deleted, or the command can never be launched, for example because its working directory is missing. While a schedule is paused, the promise waits. It needs a service and a database that come back, stored data that survives, free places, a confirmed clean-up of the last attempt, and only one instance. "No overlap" also needs the container to start as in `compose.yaml`, with the init process of Docker.

## How it works

```mermaid
flowchart LR
  C[Caller] -->|HTTP| S[Service, one instance]
  S <-->|state, history, one lock| P[(PostgreSQL)]
  S -->|own user, 8 places| K[Commands]
```

1. **Accept.** One loop looks every 200 ms, or at once after a change, for active schedules that are free and have a due time behind them. It saves the latest one as accepted and the older ones as one skipped range, in one transaction.
2. **Start.** When a place is free and nothing of the last run is left, it saves an attempt, commits, and only then launches the command.
3. **Finish.** The command ends. Result and the end of its output are saved in one transaction. At the same time, everything it left behind is ended.
4. **Recover.** After a restart, every attempt without a saved result is marked as interrupted, and the same due time gets a new attempt with the same key. Before that, the next due times are calculated again, a limited number in each transaction.

**PostgreSQL holds the only truth.** The service keeps nothing in memory that a restart would need, except results that it can't save because the database is away. Every decision about a schedule is one short transaction. It first makes sure that this service is still the owner, then locks the schedule, and only then reads its state. That settles what a lost answer or a COMMIT in doubt has left open.

## Where to find it in the code

About 5,000 lines of TypeScript in `src/`. Begin with `engine.ts`, which has the loop and the four steps above, and `runs.ts`, which has the transaction of each step. The tables are in [001_initial.sql](migrations/001_initial.sql), with their rules as constraints.

| Part | Code in `src/` | Decided in | Tests |
|---|---|---|---|
| **The loop:** which run starts next, recovery | `engine.ts`, `turns.ts`, `waiting-order.ts` | Q03, Q07, Q08-2, Q15 | `runs`, `places`, `many-schedules`, [`kill`](test/kill/kill.test.ts) |
| **Changes of state,** each in one transaction | `runs.ts`, `schedules.ts`, `skipped.ts`, `retries.ts` | Q02 to Q05 | `kill`, `pause`, `delete`, `retries`, `late-commit` |
| **When something is due** | `cron.ts`, `due-times.ts`, `gaps.ts`, `gap-counter.ts` | Q09 | `cron`, `due-times`, `gaps` |
| **Processes:** launch, time limit, clean-up | `commands.ts`, `time-limit.ts`, `clean-up.ts`, `killer.ts`, `launch-failures.ts`, `start-check.ts` | Q07 | `launch`, `time-limit`, `isolation` |
| **Crash loops:** the rules, and what they need from the database | `crash-loops.ts`, `interruptions.ts` | Q08 | `crash-loop`, `crash-loops`, [`workload`](test/kill/workload.test.ts) |
| **Database:** limits, the lock of the owner, migrations | `db/` | Q08-2 | `ownership`, `slow-database`, `migrations` |
| **History and output** | `history.ts`, `output.ts`, `outputs.ts` | Q10 | `output`, `runs` |
| **HTTP:** routes, checks of the input, errors, metrics | `http/`, `request-keys.ts`, `counters.ts` | Q11, Q12 | `http`, `schedules`, `request-keys`, `export-import`, `metrics` |
| **Start and stop** | `main.ts`, `config.ts` | Q08-2 | `start`, `stop`, `compose-restart` |

The tests are in `test/kill/`, `test/integration/` (the real service in containers) and `test/unit/`. The chaos mode is in `test/chaos/`. Each check that a decision requires has an identifier, such as O8. The list of [mandatory checks](docs/tasks/mandatory-checks.md) says which ticket covers it, and the [decision index](llm-log/commits.md) which commits belong to it.

## The decisions

### Scope (Q01)

All must-haves and all nice-to-haves of the brief, plus a full Compose restart as an extra check. No user interface, no several machines, no own cron parser, no editing of schedules. [Details](docs/decisions/q01-scope.md)

### Execution guarantee (Q02)

At least once, as above. Losing a nightly run in silence is worse than a repeat that the key makes recognizable. [Details](docs/decisions/q02-execution-guarantee.md), [ADR 0001](docs/adr/0001-at-least-once-execution.md)

### Missed and overlapping work (Q03)

**One run at a time for each schedule. When it is free, it runs the latest due time that has passed and skips the older ones, visibly.** The same rule covers downtime, slow restarts and commands that take longer than their period, so there is never a backlog. What is already accepted is never replaced by a newer due time. Seven days of downtime of a schedule that runs every second give one entry instead of 604,799. [Details](docs/decisions/q03-missed-and-overlapping-work.md), [ADR 0002](docs/adr/0002-latest-due-time-only.md), [ADR 0008](docs/adr/0008-accept-before-there-is-an-attempt.md)

### Retries and backoff (Q04)

0 to 5 retries for each schedule, 0 by default, after 10, 20, 40, 80 and 160 s. **A retry follows a failure, a recovery follows a crash.** A crash never uses up a retry. The schedule stays busy while a retry waits. [Details](docs/decisions/q04-retries.md), [ADR 0003](docs/adr/0003-schedule-stays-busy-while-a-retry-waits.md), [ADR 0004](docs/adr/0004-lock-the-schedule-first.md)

### Pause, resume and delete (Q05)

Once a pause or deletion is confirmed, no command of this schedule is launched any more, after a pause until someone resumes it. A running one may finish. A pause keeps owed work, a deletion ends it, and due times during a pause are skipped. [Details](docs/decisions/q05-pause-resume-delete.md), [ADR 0005](docs/adr/0005-pause-holds-owed-work-delete-ends-it.md)

### Build or reuse the engine (Q06)

**A small engine of our own on PostgreSQL.** pg-boss, DBOS and Temporal passed the same twelve failure scenarios as our prototype once we had added code around them. So the experiments name no winner. The reasons are one instance, state and history in our own tables, and the many rules that we would have to write in any case. **The cost:** every mistake between database, process and restart is ours to find. [When we would decide again](docs/decisions/q06-engine.md#when-we-would-decide-again), [details](docs/decisions/q06-engine.md), [ADR 0006](docs/adr/0006-small-engine-on-postgresql.md)

### Running commands (Q07)

**Each schedule has its own user number,** so the service can end everything it has started, also processes that detached themselves, and nothing else. It repeats that until nothing is left. There are 29,999 numbers for each installation, and none is used twice. At most 8 commands run at the same time by default, whoever has waited longest is next, and a command ends after 1 h unless the schedule says otherwise. This protects schedules from each other's mistakes, not from attacks. [Details](docs/decisions/q07-running-commands.md), [ADR 0007](docs/adr/0007-one-user-number-per-schedule.md)

### Stopping, database outage and a second instance (Q08-2)

- **Stop:** running commands get 8 s, including clean-up and saving. What is cut off is interrupted, not failed.
- **Database away:** running commands finish, nothing new starts, and known results are saved later. Afterwards each schedule goes on as soon as its own result is saved, not only when all are.
- **Second instance:** a lock in the database keeps it from doing anything. This protects against a start by mistake. It doesn't make several instances safe. An owner that loses its lock launches nothing more once it notices, or once its last proof is 2 s old. Without a second service, a launch before that repeats nothing.

[Details](docs/decisions/q08-2-stopping-and-outages.md)

### Crash loops (Q08)

A command can take down the service each time it runs, for example by using up the memory. Without protection, healthy commands that need longer than the time between two crashes never finish.

**This goes beyond the brief.** The lead engineer made it a requirement. The problem comes from the guarantee itself: every restart runs the harmful command again. Two solutions were compared, both fixed before the measurement. The simpler one, only growing waits, missed the limits in 5 of its 45 runs. The other one, which also lets suspects take turns, was chosen. It is called R3d in the evidence and in `crash-loops.ts`, where its rules are pure functions without clock or database.

- **Commands run out of memory before the service does,** as far as Linux follows our hint. This is best effort and isolates nothing.
- **Whoever is interrupted repeatedly waits longer and longer,** 5, 10, 20 s and so on, and such schedules take turns, with a few exceptions so that nobody waits forever for others. In the test workload, that made 5 or 6 crashes out of 40 or 41 (measured).
- **A suspect is not the culprit.** The service says who was interrupted, never who caused it.

**Known exception, approved by the lead engineer:** while the crashes go on and nobody steps in, a healthy command can starve. Once they stop, everything that is owed runs by itself. The [Operations](docs/operations.md#when-the-service-keeps-crashing) says what an operator can do.

**17 s is a target, not a guarantee.** One healthy command of 2 s should have its result within 17 s in this workload. That depends on milliseconds and on how fast the service restarts, and was missed on the real service, once with 24.28 s until the end of the command, under load. So CI shows a miss as a warning. 25 s and 5 to 10 crashes are hard bounds, and correctness is never only a warning. [Details](docs/decisions/q08-crash-loops.md), [ADR 0009](docs/adr/0009-growing-waits-after-repeated-crashes.md), [hard bounds](docs/evidence/q08-crash-loop/hard-bound/README.md)

### Cron, intervals and time zones (Q09)

Croner reads the expressions: five fields with numbers, `*`, lists, ranges and steps. When the clocks change, a fixed time such as `30 2 * * *` runs once a day, except where the missing hour ends at midnight, and a step such as `*/30 2 * * *` follows the clock. The number of due times in a skipped range can be unknown, and is `null` then. [Details](docs/decisions/q09-cron.md)

### History and output (Q10)

The history is kept for good. Of the output, the last 8 KiB of stdout and of stderr are kept for the latest 100 completed attempts of a schedule. A schedule that runs every second needs roughly 9 GiB a year (calculated), without a fixed ceiling. [Details](docs/decisions/q10-history-and-output.md)

### HTTP contract, health and metrics (Q11)

A creation or import can carry an `Idempotency-Key`, so that a repeat after a lost answer creates nothing twice. `/healthz` speaks about the service, never about commands that fail. **There is no login:** the port is published only at `127.0.0.1` of the machine, and whoever reaches it can run commands in the container. The commands themselves can reach it too. [Details](docs/decisions/q11-http-contract.md)

### Export and import (Q12)

Definitions only, without history. An import is all or nothing, and creates new, paused schedules with new IDs, so that two environments never use the same key. The file contains environment variables in plain text. [Details](docs/decisions/q12-export-and-import.md)

### Failure checks (Q13)

**Fixed tests carry the guarantee, chance only adds to them.** The kill test judges by a file that only the commands write, so a wrong history can't hide a broken promise. It does rely on the key that the service gives each command. Each fixed test has failed once with its defect built in. The chaos mode is a separate program outside the service. It has found no fault so far, [reading the code and fixed tests have](docs/evidence/q13-failure-checks/chaos.md#faults-found-in-the-service). [Details](docs/decisions/q13-failure-checks.md), [mandatory checks](docs/tasks/mandatory-checks.md)

### Finding due work (Q15)

One loop asks every 200 ms and at once after a change. Sleeping until the next known moment would save about 1 % of a processor core, but a forgotten wake-up would cost up to 5 s instead of 0.2 s. [Details](docs/decisions/q15-finding-due-work.md)

## Designs we dropped

| Dropped | Why |
|---|---|
| **At most once:** never repeat after a crash | Simple, but a nightly run can be lost without anyone noticing |
| **Exactly once** | Not possible for commands with effects outside our database |
| **An existing engine:** Temporal, DBOS, pg-boss | They passed too, with our code around them. Temporal is the most credible alternative, but adds a server and moves the truth out of our tables, and the rules of Q03 to Q05 would still be ours |
| **Run every missed due time** | An unbounded backlog after an outage |
| **Accept a due time only when a place is free** (Q03-R1) | Starts were not sooner, and a waiting due time could be lost in a crash |
| **End a command by its process group** | A process in a new session survives and overlaps with the next attempt |
| **Give up after three crashes** | Drops accepted work because of somebody else's crash |
| **A fairer order after crashes** (called AR in the evidence) | The only one that breaks all known cycles of starvation, on paper. Never built, and it would have reopened Q06 |

## Known limits

- **Commands can be repeated,** also after a planned stop if they need more than 8 s.
- **Two instances are not supported.** If a second one takes over while the first can't reach the database, commands of both can overlap until those of the first one end. The first one can even still start a command, in rare cases one that has already succeeded, as long as its last proof of ownership counts: 2 s, and longer if its process or machine is suspended at the wrong moment. [Details](docs/decisions/q08-2-stopping-and-outages.md#how-long-a-proof-of-ownership-counts)
- **Results that aren't saved yet are lost if the service dies during a database outage, or right after it.** The commands then run again with the same key.
- **A healthy command can starve** during a crash loop that nobody ends.
- **Memory, processor, disk and network are shared.** One command can slow down or harm the others.
- **With very many schedules, the start takes longer,** and until it has recovered, the service answers with 503. With 29,999, the most that are possible, that took 9.3 s with a quarter of a processor, and 51.7 s with a tenth each for service and database. All interruptions are recorded in one transaction, which PostgreSQL ends after 5 s. It took 2.1 s in the largest case, 29,999 at once with a quarter of a processor. The closest to the limit was 4.1 s: 1,000 schedules deleted while their commands ran, then a crash, with a tenth of a processor each. If it ever takes longer, it begins again, and the service isn't ready until it succeeds. After many missed due times, `/healthz` can answer some seconds late. [Measurements](docs/evidence/q14-many-schedules/README.md)
- **A clock that jumps ahead and is corrected later can leave out due times,** because what is decided meanwhile stays. [Details](docs/decisions/q09-cron.md#what-we-will-do)
- **The history only grows.** Somebody has to watch the disk.
- **Tested** on one Mac with Docker Desktop, and on native Linux in CI as far as [its record](docs/evidence/q13-failure-checks/ci/README.md) says. Not tested: rootless Docker, remapped users, SELinux.

## Project constraints

Set by the lead engineer, not by the brief: strict TypeScript, Node.js, Fastify, PostgreSQL and Docker Compose, as one local application instance. An existing engine may add its own services; their operating cost then counts in the comparison.

## Assumptions

Things the brief does not say, and how we read them.

| Assumption | Decision |
|---|---|
| The service supports both cron and interval schedules. Each schedule has exactly one of them. | Q01 |
| Persistent storage survives any crash we design for. | Q01 |
| Callers do not need to edit a schedule. | Q01 |
| A command, or whatever receives its effects, can recognize a repeat by its key or tolerate it. | Q02 |
| Commands do their work inside the service's container. | Q02 |
| One service container uses the database. A second one started by mistake is noticed, see Q08-2. | Q02 |
| Callers accept that only the latest missed due time runs, possibly late. | Q03 |
| A caller who asks for retries accepts that the schedule skips due times while it waits. | Q04 |
| Whoever pauses a schedule wants the time of the pause to be left out, and unfinished work to be kept. | Q05 |
| Callers are trusted. Commands are protected from each other's mistakes, not from attacks. | Q07 |
| One installation runs on a machine, and nobody else there uses the numbers 30000 to 59999. | Q07 |
| Callers can write cron expressions with numbers instead of names. | Q09 |
| Whoever operates the service watches the disk, because the history only grows. | Q10 |
| Whoever can reach the port may run commands. | Q11 |
| A client that may lose an answer sends an `Idempotency-Key` and repeats the same bytes. | Q11 |
| Whoever imports schedules prepares the surroundings and decides when each one starts. | Q12 |
