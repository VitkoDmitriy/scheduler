# Development tickets

Written and updated only by `architect`. Rules for working on them: [developer.md](../agents/developer.md). Approved behavior: [docs/decisions/](../decisions), with [DESIGN.md](../../DESIGN.md) as the overview. Checks that the finished service must pass: [mandatory-checks.md](mandatory-checks.md).

**Statuses:** READY (no open decision can invalidate it, its dependencies still have to be done first), IN_PROGRESS, BLOCKED, DONE. The status here can lag behind the log of `developer`.

| ID | Ticket | Needs | Status |
|---|---|---|---|
| [T001](T001-project.md) | TypeScript project with HTTP service and tests | – | DONE |
| [T002](T002-compose-postgres.md) | Docker Compose, PostgreSQL and migrations | T001 | DONE |
| [T003](T003-schedules.md) | Create, read and list interval schedules | T002 | DONE |
| [T004](T004-run-and-record.md) | Run due commands and record the result | T003 | DONE |
| [T005](T005-process-boundary.md) | Own user, clean-up and check at the start | T004 | DONE |
| [T006](T006-recovery-kill-test.md) | Recovery after a kill, and the kill test | T005 | DONE |
| [T007](T007-launch-failures.md) | Commands that cannot be started | T006 | DONE |
| [T008](T008-skipped-due-times.md) | Skipped and awaiting due times, explained | T006 | DONE |
| [T009](T009-places-time-limit.md) | Places, order and time limit | T006 | DONE |
| [T010](T010-retries.md) | Retries with backoff | T007, T009 | DONE |
| [T011](T011-pause-resume.md) | Pause and resume | T010 | DONE |
| [T012](T012-delete.md) | Delete | T011 | DONE |
| [T021](T021-ci.md) | One command for all tests, and CI. **Part 1 comes first,** right after the corrections of T008 and T009. Corrected after the [first run on GitHub](../evidence/q13-failure-checks/ci/README.md) | part 2: T026, T020 | DONE |
| [T013](T013-cron.md) | Cron expressions and time zones | T008 | DONE |
| [T014](T014-output.md) | Output of commands | T010 | DONE |
| [T015](T015-export-import.md) | Export and import | T012, T013, T016 | DONE |
| [T025](T025-memory-score.md) | Linux ends a command before the service when memory runs out | T010 | DONE |
| [T017](T017-crash-loop.md) | Crash loops: healthy schedules go on | T011, T012, T025 | DONE |
| [T016](T016-http-contract.md) | Request keys and the final form of answers | T003, better after T012 | DONE |
| [T018](T018-ownership-outage.md) | One owner, and a database that is away | T012 | DONE |
| [T019](T019-finding-work.md) | Finding due work: prompt, and no busy loop | T018 | DONE |
| [T023](T023-health-metrics.md) | Health and metrics | T011 | DONE |
| [T024](T024-shutdown.md) | Stopping in order | T014, T018 | DONE |
| [T027](T027-development-databases.md) | Refuse the database of a development version | T013 to T019, T023 to T025 | DONE |
| [T026](T026-fixed-failures.md) | Fixed failures and the full Compose restart | T011, T012, T014, T018, T024 | DONE |
| [T020](T020-chaos.md) | Chaos mode | T012, T014, T018, T026 | DONE |

**Without a ticket of its own:** written by `architect`, and followed step by step by `qa` in a fresh clone (entry 1246).

| ID | Work | Still open |
|---|---|---|
| T022 | [README](../../README.md): run, test, API, "What I did not finish" | The line on time spent, written by the lead engineer |

**Order** (entries 668 and 741): the points about the history (T012-architect-01, -02, T008-architect-04), T025, T017, T016, T015, T014, T018, T024, T019, T023, T027, T026, T020 with part 2 of T021. If something is blocked, the next one that isn't.

**First milestone:** T002 to T004. `docker compose up` starts, a schedule can be created, its command runs, and the saved result can be read. From then on, an independent QA agent can start.

## Requirements of the assignment

| Requirement | Tickets | Verified by |
|---|---|---|
| `docker compose up` starts everything | T002 | T002, clean environment at the end |
| Create, list, read, pause, resume, delete | T003, T011, T012, T016 | Their tests, QA |
| Cron or interval, command, time zone, environment, working directory | T003, T004, T013 | Their tests, QA |
| Run when due, save due time, start, duration, exit code, outcome | T004 | T004, QA |
| History per schedule, paginated, newest first | T004, T008 | T004, T008, QA |
| Export and import as JSON | T015 | Its tests, QA |
| Survive a restart, nothing lost, no silent repetition | T006, T010 to T012, T018 | Kill test, V1 to V4 |
| At least once, and the code matches | T004 to T012 | Kill test, code review |
| Kill test | T006 | Its deliberate defects, repeated independently |
| Retries with an explainable backoff | T010 | Its tests |
| Captured output | T014 | Its tests |
| `/healthz`, `/metrics` | T002, T023 | Their tests, QA |
| Chaos mode | T020 | Ten runs, bugs found |
| One command for the tests, CI on push | T001, T021 | Clean environment |
| README, DESIGN.md, prompt log | T022, `architect` | Q14 |
| Healthy schedules survive a crash loop (own requirement, Q02) | T017, T025 | Their tests, measurements of Q08 |
| Full Compose restart (bonus) | T026 | F4 |
| [T028](T028-start-with-many-schedules.md) | The start copes with every possible number of schedules | T013, T017, T018 | IN_PROGRESS |
# Development tickets

Written and updated only by `architect`. Rules for working on them: [developer.md](../agents/developer.md). Approved behavior: [docs/decisions/](../decisions), with [DESIGN.md](../../DESIGN.md) as the overview. Checks that the finished service must pass: [mandatory-checks.md](mandatory-checks.md).

**Statuses:** READY (no open decision can invalidate it, its dependencies still have to be done first), IN_PROGRESS, BLOCKED, DONE. The status here can lag behind the log of `developer`.

| ID | Ticket | Needs | Status |
|---|---|---|---|
| [T001](T001-project.md) | TypeScript project with HTTP service and tests | – | DONE |
| [T002](T002-compose-postgres.md) | Docker Compose, PostgreSQL and migrations | T001 | DONE |
| [T003](T003-schedules.md) | Create, read and list interval schedules | T002 | DONE |
| [T004](T004-run-and-record.md) | Run due commands and record the result | T003 | DONE |
| [T005](T005-process-boundary.md) | Own user, clean-up and check at the start | T004 | DONE |
| [T006](T006-recovery-kill-test.md) | Recovery after a kill, and the kill test | T005 | DONE |
| [T007](T007-launch-failures.md) | Commands that cannot be started | T006 | DONE |
| [T008](T008-skipped-due-times.md) | Skipped and awaiting due times, explained | T006 | DONE |
| [T009](T009-places-time-limit.md) | Places, order and time limit | T006 | DONE |
| [T010](T010-retries.md) | Retries with backoff | T007, T009 | DONE |
| [T011](T011-pause-resume.md) | Pause and resume | T010 | DONE |
| [T012](T012-delete.md) | Delete | T011 | DONE |
| [T021](T021-ci.md) | One command for all tests, and CI. **Part 1 comes first,** right after the corrections of T008 and T009. Corrected after the [first run on GitHub](../evidence/q13-failure-checks/ci/README.md) | part 2: T026, T020 | DONE |
| [T013](T013-cron.md) | Cron expressions and time zones | T008 | DONE |
| [T014](T014-output.md) | Output of commands | T010 | DONE |
| [T015](T015-export-import.md) | Export and import | T012, T013, T016 | DONE |
| [T025](T025-memory-score.md) | Linux ends a command before the service when memory runs out | T010 | DONE |
| [T017](T017-crash-loop.md) | Crash loops: healthy schedules go on | T011, T012, T025 | DONE |
| [T016](T016-http-contract.md) | Request keys and the final form of answers | T003, better after T012 | DONE |
| [T018](T018-ownership-outage.md) | One owner, and a database that is away | T012 | DONE |
| [T019](T019-finding-work.md) | Finding due work: prompt, and no busy loop | T018 | DONE |
| [T023](T023-health-metrics.md) | Health and metrics | T011 | DONE |
| [T024](T024-shutdown.md) | Stopping in order | T014, T018 | DONE |
| [T027](T027-development-databases.md) | Refuse the database of a development version | T013 to T019, T023 to T025 | DONE |
| [T026](T026-fixed-failures.md) | Fixed failures and the full Compose restart | T011, T012, T014, T018, T024 | DONE |
| [T020](T020-chaos.md) | Chaos mode | T012, T014, T018, T026 | DONE |

**Without a ticket of its own:** written by `architect`, and followed step by step by `qa` in a fresh clone (entry 1246).

| ID | Work | Still open |
|---|---|---|
| T022 | [README](../../README.md): run, test, API, "What I did not finish" | The line on time spent, written by the lead engineer |

**Order** (entries 668 and 741): the points about the history (T012-architect-01, -02, T008-architect-04), T025, T017, T016, T015, T014, T018, T024, T019, T023, T027, T026, T020 with part 2 of T021. If something is blocked, the next one that isn't.

**First milestone:** T002 to T004. `docker compose up` starts, a schedule can be created, its command runs, and the saved result can be read. From then on, an independent QA agent can start.

## Requirements of the assignment

| Requirement | Tickets | Verified by |
|---|---|---|
| `docker compose up` starts everything | T002 | T002, clean environment at the end |
| Create, list, read, pause, resume, delete | T003, T011, T012, T016 | Their tests, QA |
| Cron or interval, command, time zone, environment, working directory | T003, T004, T013 | Their tests, QA |
| Run when due, save due time, start, duration, exit code, outcome | T004 | T004, QA |
| History per schedule, paginated, newest first | T004, T008 | T004, T008, QA |
| Export and import as JSON | T015 | Its tests, QA |
| Survive a restart, nothing lost, no silent repetition | T006, T010 to T012, T018 | Kill test, V1 to V4 |
| At least once, and the code matches | T004 to T012 | Kill test, code review |
| Kill test | T006 | Its deliberate defects, repeated independently |
| Retries with an explainable backoff | T010 | Its tests |
| Captured output | T014 | Its tests |
| `/healthz`, `/metrics` | T002, T023 | Their tests, QA |
| Chaos mode | T020 | Ten runs, bugs found |
| One command for the tests, CI on push | T001, T021 | Clean environment |
| README, DESIGN.md, prompt log | T022, `architect` | Q14 |
| Healthy schedules survive a crash loop (own requirement, Q02) | T017, T025 | Their tests, measurements of Q08 |
| Full Compose restart (bonus) | T026 | F4 |
