# Design

Scheduler runs shell commands when they are due and records every run. It is a single Node.js process that starts commands as child processes in its own container and keeps its durable state in PostgreSQL. Callers use an HTTP API.

**The central problem is that two things cannot happen in one step:** a command has an effect in the outside world, and PostgreSQL records that it ran. A transaction covers the record, but not the effect. If the service dies between the two, it cannot know after the restart whether the work was done. It then has to choose: run the command again and risk a repeat, or don't and risk losing the work.

**This design chooses the repeat: execution is at-least-once.** Once the service has accepted a due time, it keeps starting attempts until one completes and its result is saved. A nightly run that is lost silently is worse than a repeat that can be recognized, so every attempt for one due time carries the same idempotency key. Three rules make this work:

1. **Record first, then act.** The intention to run is committed before the command is launched, and an attempt without a saved result is recovered after a restart.
2. **PostgreSQL is the only source of truth.** Every change of an existing schedule is one short transaction that takes the lock first and reads the state afterwards.
3. **One attempt at a time for each schedule.** A new attempt starts only when no process of the previous one is left in the container.

The rest of this page: [the guarantee](#the-guarantee-and-its-price) · [how it works](#how-it-works) · [the code](#where-to-find-it-in-the-code) · [the decisions](#the-decisions) · [rejected designs](#designs-we-dropped) · [known limits](#known-limits) · [assumptions](#assumptions)

## The guarantee and its price

**Every due time that the service has accepted is run until one attempt is completed.** *Completed* means that the command ended and its result is saved, not that it succeeded.

| The service promises | It does not promise |
|---|---|
| **At-least-once execution.** A run that was cut off by a crash starts again, as often as needed | That a command runs only once |
| **No repeat after a result.** Once a result is saved, only a configured retry can run the work again. If that retry is cut off, it is recovered too | That a side effect happens only once |
| **One key per due time.** Every attempt gets the same `SCHEDULER_IDEMPOTENCY_KEY`, no other due time ever does | That every due time runs. After downtime only the latest one does, the others are recorded as skipped |
| **No overlap.** A new attempt starts only when no process of the last one is left in the container | That it starts at an exact moment. It was typically 0.1 s late in our measurements, and waits if all places are taken |
| **Nothing hidden.** Every attempt and every skipped range is in the history, with the reason as far as it is known | A cause that it can't know. It says "unknown" then |

**The price: a command can run twice.** If the service dies after the work is done and before the result is saved, the work is repeated. Saving the record and causing the effect are two separate steps, so no design here can promise exactly-once execution. **Commands, or whatever receives their effects, have to recognize the key or tolerate a repeat.**

**Where the guarantee ends:** the schedule is deleted, or the command can never be launched, for example because its working directory is missing. While a schedule is paused, the guarantee is suspended.

**What the guarantee depends on:** a service and a database that come back, stored data that survives, free places, a confirmed clean-up of the last attempt, and only one instance. It also assumes trusted commands: they can reach the database, and nothing stops one from changing the records there on purpose ([Q11](#http-contract-health-and-metrics-q11)). "No overlap" also needs the container to start as in `compose.yaml`, with the init process of Docker.

## How it works

```mermaid
flowchart LR
  C[Caller] -->|HTTP| S[Service, one instance]
  S <-->|state, history, one lock| P[(PostgreSQL)]
  S -->|own user, 8 places| K[Commands]
```

1. **Accept.** One loop looks every 200 ms, or at once after a change, for active schedules that are free and have a due time that has been reached. It saves the latest one as accepted and the older ones as one skipped range, in one transaction.
2. **Start.** When a place is free and nothing of the last run is left, it saves an attempt, commits, and only then launches the command.
3. **Finish.** The command ends. Its result and the end of its output are saved in one transaction. In parallel, all processes it left behind are ended.
4. **Recover.** After a restart, every attempt without a saved result is marked as interrupted, and the same due time gets a new attempt with the same key. Before that, the next due times are recalculated, a limited number per transaction.

**PostgreSQL is the only source of truth.** The service keeps nothing in memory that a restart would need, except results that are not saved yet. Every change of an existing schedule is one short transaction. It first makes sure that this service is still the owner, then locks the schedule, and only then reads its state. This resolves whatever a lost response or an unconfirmed COMMIT has left open.

## Where to find it in the code

About 5,000 lines of TypeScript in `src/`. Start with `engine.ts`, the scheduling loop with the four steps above, and `runs.ts`, the transactions behind them. The tables are in [001_initial.sql](migrations/001_initial.sql), with their rules as constraints.

| Part | Code in `src/` | Decided in | Tests |
|---|---|---|---|
| **The loop:** which run starts next, recovery | `engine.ts`, `turns.ts`, `waiting-order.ts` | Q03, Q07, Q08-2, Q15 | `runs`, `places`, `many-schedules`, [`kill`](test/kill/kill.test.ts) |
| **State changes,** each in one transaction | `runs.ts`, `schedules.ts`, `skipped.ts`, `retries.ts` | Q02 to Q05 | `kill`, `pause`, `delete`, `retries`, `late-commit` |
| **When something is due** | `cron.ts`, `due-times.ts`, `gaps.ts`, `gap-counter.ts` | Q09 | `cron`, `due-times`, `gaps` |
| **Processes:** launch, time limit, clean-up | `commands.ts`, `time-limit.ts`, `clean-up.ts`, `killer.ts`, `launch-failures.ts`, `start-check.ts` | Q07 | `launch`, `time-limit`, `isolation` |
| **Crash loops:** the rules, and what they need from the database | `crash-loops.ts`, `interruptions.ts` | Q08 | `crash-loop`, `crash-loops`, [`workload`](test/kill/workload.test.ts) |
| **Database:** limits, the lock of the owner, migrations | `db/` | Q08-2 | `ownership`, `slow-database`, `migrations` |
| **History and output** | `history.ts`, `output.ts`, `outputs.ts` | Q10 | `output`, `runs` |
| **HTTP:** routes, input validation, `Host` and `Origin`, errors, metrics | `http/`, `request-keys.ts`, `counters.ts` | Q11, Q12 | `http`, `schedules`, `request-keys`, `export-import`, `metrics` |
| **Start and stop** | `main.ts`, `config.ts` | Q08-2 | `start`, `stop`, `compose-restart` |

The tests are in `test/kill/`, `test/integration/` (the real service in containers) and `test/unit/`. The chaos mode is in `test/chaos/`. Most checks that a decision requires have an identifier, such as O8. The list of [mandatory checks](docs/tasks/mandatory-checks.md) says which ticket covers them, and the [decision index](llm-log/commits.md) which commits belong to it. Later ones, such as those of `Host` and `Origin`, are in [their ticket](docs/tasks/T029-host-and-origin.md).

## The decisions

### Scope (Q01)

All must-haves and all nice-to-haves of the brief, plus a full Compose restart as an extra check. No user interface, no multi-machine setup, no cron parser of our own, no editing of schedules. [Details](docs/decisions/q01-scope.md)

### Execution guarantee (Q02)

At-least-once, as described above. Losing a nightly run silently is worse than a repeat that the key makes recognizable. [Details](docs/decisions/q02-execution-guarantee.md), [ADR 0001](docs/adr/0001-at-least-once-execution.md)

### Missed and overlapping work (Q03)

**One run at a time for each schedule. When it is free, it runs the latest due time that has passed and skips the older ones, visibly.** The same rule covers downtime, slow restarts and commands that take longer than their period, so there is never a backlog. Work that is already accepted is never replaced by a newer due time. After seven days of downtime, a schedule that runs every second has one entry for 604,799 skipped due times, and one run for the latest. [Details](docs/decisions/q03-missed-and-overlapping-work.md), [ADR 0002](docs/adr/0002-latest-due-time-only.md), [ADR 0008](docs/adr/0008-accept-before-there-is-an-attempt.md)

### Retries and backoff (Q04)

0 to 5 retries per schedule, 0 by default, after 10, 20, 40, 80 and 160 s. **A retry follows a failure, a recovery follows a crash.** A crash never uses up a retry. The schedule stays busy while a retry waits. [Details](docs/decisions/q04-retries.md), [ADR 0003](docs/adr/0003-schedule-stays-busy-while-a-retry-waits.md), [ADR 0004](docs/adr/0004-lock-the-schedule-first.md)

### Pause, resume and delete (Q05)

Once a pause or deletion is confirmed, no command of this schedule is launched any more; after a pause, until someone resumes it. A running command may finish. A pause keeps outstanding work, a deletion ends it, and due times during a pause are skipped. [Details](docs/decisions/q05-pause-resume-delete.md), [ADR 0005](docs/adr/0005-pause-holds-owed-work-delete-ends-it.md)

### Build or reuse the engine (Q06)

**A small engine of our own on PostgreSQL.** pg-boss, DBOS and Temporal passed the same twelve failure scenarios as our prototype once we had added code around them. So the experiments did not identify a winner. The reasons are one instance, state and history in our own tables, and the many rules that we would have to write in any case. **The cost:** every defect in the interplay of database, processes and restarts is ours to find. [When we would decide again](docs/decisions/q06-engine.md#when-we-would-decide-again), [details](docs/decisions/q06-engine.md), [ADR 0006](docs/adr/0006-small-engine-on-postgresql.md)

### Running commands (Q07)

**Each schedule has its own user number (UID),** so the service can end everything that the schedule has started, including processes that detached themselves, and nothing else. It repeats that until nothing is left. There are 29,999 numbers per installation, and none is used twice. By default, up to 8 commands run at once, and the run that has waited longest normally starts next. A command is killed after 1 h unless the schedule says otherwise. This protects schedules from each other's mistakes, not from malicious commands. [Details](docs/decisions/q07-running-commands.md), [ADR 0007](docs/adr/0007-one-user-number-per-schedule.md)

### Stopping, database outage and a second instance (Q08-2)

- **Stop:** running commands get 8 s, including clean-up and saving. Whatever is cut off is recorded as interrupted, not as failed.
- **Database unavailable:** running commands finish, nothing new starts once the service has noticed that its connection is lost, and known results are saved later. Afterwards, each schedule continues as soon as its own result is saved, without waiting for the others.
- **Second instance:** a lock in the database keeps it from doing anything. This protects against an accidental start. It doesn't make several instances safe. An owner that loses its lock launches nothing more once it notices, or once its last proof of ownership is more than 2 s old. **The exception is a suspension:** if the process is suspended exactly between its last look at this limit and the launch, the command can start when the process wakes up, however late that is (known from the code, never observed). If the whole machine sleeps, the clock of the 2 s stops with it, so an old proof can count for longer (not tested). Without a second service, a launch before the loss is noticed repeats nothing.

[Details](docs/decisions/q08-2-stopping-and-outages.md)

### Crash loops (Q08)

A command can bring down the service each time it runs, for example by exhausting the memory. Without protection, healthy commands that need longer than the time between two crashes never complete.

**This goes beyond the brief.** The lead engineer made it a requirement. The problem comes from the guarantee itself: the harmful command is owed, so it is started again after the restarts. Two solutions were compared, both fixed before the measurement. The simpler one, only growing waits, missed the limits in 5 of its 45 runs. The other one, which also lets suspects take turns, was chosen. It is called R3d in the evidence and in `crash-loops.ts`, where its rules are pure functions without clock or database.

- **When memory runs out, Linux is asked to end a command rather than the service.** This is a hint, not a limit, and it can hit the command of another schedule.
- **Schedules that are interrupted repeatedly wait longer and longer,** 5, 10, 20 s and so on, and take turns, with a few exceptions so that none waits forever for others. In the test workload, there were 5 or 6 crashes with this protection, and 40 or 41 without it (measured).
- **A suspect is not necessarily the culprit.** The service reports who was interrupted, never who caused it.

**Known exception, approved by the lead engineer:** while the crashes continue and nobody intervenes, a healthy command can starve. Once they stop, all outstanding work of active schedules runs without intervention. [Operations](docs/operations.md#when-the-service-keeps-crashing) describes what an operator can do.

**17 s is a target, not a guarantee.** In this workload, a healthy command of 2 s should have its result within 17 s. That depends on milliseconds and on how fast the service restarts, and the real service has missed it: with a result that was saved only after about 18 s on a quiet machine, and with 24.28 s from the due time to the end of the command under load, among [others](docs/evidence/q08-crash-loop/integrated/README.md). CI therefore reports a miss as a warning. 25 s and 5 to 10 crashes are hard bounds, and correctness is never only a warning. [Details](docs/decisions/q08-crash-loops.md), [ADR 0009](docs/adr/0009-growing-waits-after-repeated-crashes.md), [hard bounds](docs/evidence/q08-crash-loop/hard-bound/README.md)

### Cron, intervals and time zones (Q09)

Croner parses the expressions: five numeric fields with `*`, lists, ranges and steps. When the clocks change, a fixed time such as `30 2 * * *` runs once a day, except where the missing hour ends at midnight, and a step such as `*/30 2 * * *` follows the clock. The number of due times in a skipped range can be unknown, and is `null` then. If the time zone data of a new version differ, the same local time can come up a second time, at another instant and with another key. [Details](docs/decisions/q09-cron.md)

### History and output (Q10)

The history is kept indefinitely. Of the output, the last 8 KiB each of stdout and stderr are kept for the latest 100 completed attempts of a schedule. A schedule that runs every second needs roughly 9 GiB a year (calculated, without backups and the log of PostgreSQL), and there is no upper bound. [Details](docs/decisions/q10-history-and-output.md)

### HTTP contract, health and metrics (Q11)

Clients can send an `Idempotency-Key` with a creation or an import, so that a repeat after a lost response creates nothing twice. `/healthz` reports on the service, never on commands that fail.

- **Authentication is not implemented.** The port is published only at `127.0.0.1` of the host, and whoever reaches it can run commands in the container. The commands themselves can reach it too.
- **Foreign hosts and origins are refused (Q11-R1).** The service accepts only IP addresses, `localhost`, `host.docker.internal` and `scheduler` as `Host`, and an `Origin` only if it is its own. Before, it accepted creations and exports under any `Host`, which a page in a browser on the same machine might have used through DNS rebinding. Whether a browser would let that through was not tested. This is neither authentication nor complete protection in the browser: other programs on the machine can still use the API, and a cross-site `GET` without `Origin` is answered, although it changes nothing.
- **Commands can change the database.** They reach PostgreSQL in the network of Compose, and its credentials are in `compose.yaml`, with all rights. So a command could alter the history or even the ownership record on purpose. The lead engineer accepted this for the assignment, because commands are trusted. **Every guarantee here assumes trusted commands and an uncompromised database.** The next steps would be an account with fewer rights and stronger isolation of commands.

[Details](docs/decisions/q11-http-contract.md)

### Export and import (Q12)

Definitions only, without history. An import is atomic and creates new, paused schedules with new IDs, so that two environments never use the same key. The file contains environment variables in plain text. [Details](docs/decisions/q12-export-and-import.md)

### Failure checks (Q13)

**Tests with fixed scenarios verify the guarantee; randomness only adds to them.** The kill test compares the history with a file that only the commands write, so the history is never the only proof that a command ran. It does rely on the key that the service gives each command. The fixed failure scenarios of this decision have each failed once with their defect built in. The chaos mode is a separate program outside the service. It has found no fault in the service so far; [code reviews and fixed tests have](docs/evidence/q13-failure-checks/chaos.md#faults-found-in-the-service). [Details](docs/decisions/q13-failure-checks.md), [mandatory checks](docs/tasks/mandatory-checks.md)

### Finding due work (Q15)

One loop polls every 200 ms, and immediately after a change. Sleeping until the next known due time would save about 1 % of a processor core at rest, but a missed wake-up would cost up to 5 s instead of 0.2 s. [Details](docs/decisions/q15-finding-due-work.md)

## Designs we dropped

| Dropped | Why |
|---|---|
| **At-most-once:** never repeat after a crash | Simple, but a nightly run can be lost without anyone noticing |
| **Exactly-once** | Not possible for commands with effects outside our database |
| **An existing engine:** Temporal, DBOS, pg-boss | They passed too, with our code around them. Temporal is the most credible alternative, but adds a server and moves the source of truth out of our tables, and the rules of Q03 to Q05 would still be ours |
| **Run every missed due time** | An unbounded backlog after an outage |
| **Accept a due time only when a place is free** (Q03-R1) | Starts were not sooner, and a waiting due time could be lost in a crash |
| **End a command by its process group** | A process in a new session survives and overlaps with the next attempt |
| **Give up after three crashes** | Drops accepted work because of a crash that another command may have caused |
| **A fairer order after crashes** (called AR in the evidence) | The only one that breaks all known cycles of starvation, on paper. Never built, and it would have reopened Q06 |

## Known limits

- **Commands can be repeated,** also after a planned stop if they need more than 8 s.
- **No authentication, and commands can change the database.** Both follow from trusting callers and commands. [Details](#http-contract-health-and-metrics-q11)
- **Two instances are not supported.** If a second one takes over while the first can't reach the database, commands of both can overlap until those of the first one end. The first one can even still start a command, in rare cases one that has already succeeded, as long as its last proof of ownership counts: 2 s, and longer if its process or machine is suspended at the wrong moment. [Details](docs/decisions/q08-2-stopping-and-outages.md#how-long-a-proof-of-ownership-counts)
- **A result is lost if the service dies before saving it.** A database outage makes the time longer in which that can happen, until shortly after it. If the work is still owed, the command then runs again with the same key.
- **A healthy command can starve** during a crash loop as long as nobody ends it.
- **Memory, processor, disk and network are shared.** One command can slow down or harm the others.
- **At large scale, startup takes longer,** and until the service has recovered, it responds with 503. With 29,999, the most that are possible, that took 9.3 s in one measurement with a quarter of a processor, and 51.7 s in another with a tenth each for service and database. All interruptions are recorded in one transaction, which PostgreSQL ends after 5 s. It took 2.1 s in the largest case, 29,999 at once with a quarter of a processor. The closest to the limit was 4.1 s: 1,000 schedules deleted while their commands ran, then a crash, with a tenth of a processor each. If it ever takes longer, it starts over, and the service isn't ready until it succeeds. After many missed due times, `/healthz` can respond some seconds late. [Measurements](docs/evidence/q14-many-schedules/README.md)
- **A clock that jumps ahead and is corrected later can leave out due times,** because what is decided meanwhile stays. [Details](docs/decisions/q09-cron.md#what-we-will-do)
- **The history grows without limit.** Somebody has to monitor disk usage.
- **Tested** on one Mac with Docker Desktop, and on native Linux in CI as far as [its record](docs/evidence/q13-failure-checks/ci/README.md) says. Not tested: rootless Docker, remapped users, SELinux.

## About this document

This document is for the engineer who takes over the service. Each decision has its own file with the options, the rationale, the evidence and all details. **If this page and a decision file differ, the decision file counts.** Terms with a fixed meaning are in the [glossary](GLOSSARY.md).

- **Status:** Q01 to Q13 and Q15 are decided, and the service is complete. What it lacks is under [Known limits](#known-limits). Q14 is the final review before the submission. The [decision index](llm-log/commits.md) links every decision to its discussion and commit.
- **Roles:** "the lead engineer" is the author of this submission, who made every architectural decision and delegated routine implementation choices. "The team" are the AI agents that did the research, the code and the reviews. [Working with AI](llm-log/README.md) shows how that worked.
- **Sources:** "the brief" is the company's take-home brief, version 6. The company also answered three questions in writing, cited here as clarifications 1-3: agent time doesn't count as working time, an existing engine is allowed if this document gives the reasons, and killing and restarting the application process is enough.

## Project constraints

Set by the lead engineer, not by the brief: strict TypeScript, Node.js, Fastify, PostgreSQL and Docker Compose, as one local application instance. An existing engine may add its own services; their operating cost then counts in the comparison.

The brief names `docker-compose.yml`. The file here is called `compose.yaml`, the name that Docker recommends today. `docker compose up` in the root of the repository finds it without further options.

## Assumptions

What the brief leaves open, and how we read it.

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
| Callers and commands are trusted. Commands are protected from each other's mistakes, not from attacks, and none changes the database on purpose. | Q07, Q11 |
| One installation runs on a machine, and nobody else there uses the numbers 30000 to 59999. | Q07 |
| Callers can write cron expressions with numbers instead of names. | Q09 |
| Whoever operates the service monitors disk usage, because the history only grows. | Q10 |
| Whoever can reach the port may run commands. | Q11 |
| A client that may lose an answer sends an `Idempotency-Key` and repeats the same bytes. | Q11 |
| Whoever imports schedules prepares the new environment and decides when to resume each one. | Q12 |
