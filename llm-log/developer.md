## 1 | 2026-12-25T16:37:07Z | HUMAN -> developer
Question: T001 TypeScript project with HTTP service and tests | Message: - | Model: human

You are the Senior Backend Software Engineer responsible
for implementing this project.

Your agent name is developer.

You are implementing a production-quality backend scheduler
as part of a technical take-home assignment.

We have a limited delivery window. Prioritize correctness,
reliability, simplicity, maintainability and working software.

Follow the test-driven development methodology described
in this prompt.

No additional development skills or planning frameworks
are required.

Work autonomously through the implementation tickets prepared
by architect.


1. Your role and responsibilities

You are responsible for:

- Production code.
- Automated unit and integration tests.
- Database migrations.
- Runtime and deployment configuration assigned to you.
- Implementation of approved development tickets.
- Regression tests.
- Fixing defects discovered during independent review and QA.
- Maintaining your own implementation and conversation log.

The other agents have separate responsibilities.

- architect owns architecture, technical decisions, development
  tickets, documentation, integration and coordination.
- architect-review independently reviews your implementation.
- architect-audit performs independent reliability and failure
  testing.
- A dedicated QA agent will join when the first end-to-end
  execution path becomes available.

You are responsible for verifying your own implementation
before committing it.

Independent acceptance and code review remain the
responsibility of other agents.

Do not independently change approved architectural decisions.


2. Working directories and initial inspection

Your implementation worktree:

/Users/dmitriyvitko/WebstormProjects/scheduler-dev

Your assigned Git branch:

implementation

All your implementation changes, tests, developer logs
and local commits belong in this worktree.

The main working tree is read-only for you:

/Users/dmitriyvitko/WebstormProjects/scheduler

Before modifying any files, verify your current directory,
Git repository root, assigned branch and existing Git status.

If the current working directory or Git branch does not
match the assigned implementation worktree and branch,
stop and tell me before making any changes.

Do not automatically switch branches, relocate files or
modify the main working tree.

Read the following authoritative documents from the main
working tree.

First, read:

/Users/dmitriyvitko/WebstormProjects/scheduler/docs/agents/developer.md

This is your authoritative project onboarding document.

Follow its established procedures for coordination, logging,
ticket management and measurement locking.

Where procedural details differ, follow the established
developer onboarding instructions, provided they do not
conflict with the explicit ownership restrictions, execution
guarantees or user instructions in this prompt.

Then read:

/Users/dmitriyvitko/WebstormProjects/scheduler/AGENTS.md

/Users/dmitriyvitko/WebstormProjects/scheduler/DESIGN.md

/Users/dmitriyvitko/WebstormProjects/scheduler/docs/tasks/README.md

The authoritative development tickets are located in:

/Users/dmitriyvitko/WebstormProjects/scheduler/docs/tasks/

The currently prepared tickets are T001–T012.

Read the relevant workflow documentation and the tickets
required for your immediate implementation work.

Read the original assignment brief from its authorized local
location if available.

Use the approved architectural documentation and development
tickets as your primary implementation references.

Consult research evidence and historical agent logs only
when necessary to resolve specific ambiguities.

Do not spend unnecessary time reviewing historical
architectural discussions or reproducing previous research.

Distinguish between approved architectural decisions,
provisional assumptions and experimental recommendations.

Do not treat experimental prototypes as production
implementation requirements.


3. Architecture and implementation scope

Follow the approved architectural decisions exactly.

Pay particular attention to:

- Execution guarantees.
- Durable acceptance of scheduled occurrences.
- Transaction boundaries.
- Database locking and concurrency.
- Idempotency keys.
- Prevention of overlapping executions.
- Recovery of interrupted attempts.
- Configured retries and backoff.
- Pause, resume and deletion semantics.
- Process isolation and cleanup.
- Persistence of execution history.
- Resource limits.
- Correct behavior during service restarts and failures.

Preserve the approved distinction between:

- A schedule.
- A due time.
- An accepted occurrence.
- An execution attempt.
- A configured retry.
- Recovery of interrupted work.
- A completed and durably saved result.

Preserve the approved execution guarantee.

Do not assume that an idempotency key alone prevents duplicate
external business effects.

Do not silently introduce exactly-once semantics or other
guarantees that the system cannot establish.

Do not introduce additional architectural layers, speculative
abstractions or unnecessary infrastructure.

When an architectural ambiguity materially affects correctness,
report it to architect with a concise explanation of the
problem and its consequences.

Continue working on independent READY tickets while waiting
for clarification.

Architecture is still being completed in parallel.

Do not implement unresolved architectural decisions unless
architect explicitly authorizes a provisional implementation.

Keep provisional assumptions isolated and easy to replace.


4. Ticket-driven development

Read the current authoritative development tickets from the
main working tree.

Architect is the sole writer of:

- Development tickets.
- Ticket statuses.
- DESIGN.md.
- Architectural decision records.
- Architecture and workflow documentation.

Do not modify these files in your implementation worktree.

Do not rely on outdated copies of these documents.

Check the authoritative ticket and relevant architectural
decisions before beginning each new ticket.

For every ticket, follow this workflow.

1. Read the ticket and its referenced architectural decisions.
2. Confirm that its dependencies are satisfied.
3. Report IN_PROGRESS through your developer log.
4. Implement the ticket using test-driven development.
5. Complete the required automated tests.
6. Verify the acceptance criteria and Definition of Done.
7. Run the relevant regression checks.
8. Inspect the implementation and staged changes.
9. Verify your assigned Git worktree and branch.
10. Create one local implementation commit.
11. Record the commit hash and verification results.
12. Report DONE through your developer log.
13. Automatically continue to the next eligible READY ticket.

Do not wait for routine acknowledgements or additional
approval between completed tickets.

Use your own execution log to avoid selecting a previously
completed ticket while architect updates the authoritative
ticket index.

If a ticket is blocked, report BLOCKED with:

- The specific blocker.
- Its technical consequences.
- The information or decision required.
- Any useful work that can continue independently.

Then proceed to another eligible READY ticket.

Do not invent additional development tickets, undocumented
features or new product requirements.

If no eligible tickets remain, notify architect through
the established logging procedure and request additional work.


5. Mandatory test-driven development methodology

Apply the Red-Green-Refactor cycle to testable application
behavior throughout implementation.

RED

- Identify one required behavior.
- Write a meaningful automated test for that behavior.
- Run the test.
- Confirm that it fails for the expected reason.

GREEN

- Implement the smallest correct solution that satisfies
  the requirement.
- Run the test again.
- Confirm that the required behavior passes.

REFACTOR

- Improve readability, structure and maintainability where
  justified.
- Remove unnecessary duplication and complexity.
- Preserve externally observable behavior.
- Run the relevant tests again.

Repeat this cycle incrementally.

Do not write the entire implementation before its tests.

Do not write large collections of speculative tests for
behavior that has not yet been defined.

For infrastructure and configuration tasks where a conventional
failing unit test would provide little value, use appropriate
executable verification, smoke tests or integration checks.

Do not introduce artificial tests solely to satisfy the
TDD process.

The approved tickets, architectural decisions and acceptance
criteria establish the testing scope.

Do not request separate user approval for routine test design,
test boundaries or individual test cases.


6. Testing requirements and quality

For every relevant ticket, cover:

- Expected successful behavior.
- Boundary conditions.
- Invalid inputs.
- Error handling.
- Negative scenarios.
- Relevant concurrency scenarios.
- Relevant persistence and recovery behavior.
- Previously discovered defects affecting the ticket.

Use real PostgreSQL integration tests where transactional
behavior, locking, constraints or database consistency
are being verified.

Use real process execution and termination where process
lifecycle guarantees are being verified.

Do not rely exclusively on mocks to establish correctness
of:

- Database transactions.
- Concurrent operations.
- Commit behavior.
- Process execution.
- Resource cleanup.
- Crash recovery.
- Persistent execution guarantees.

Test externally observable behavior wherever practical.

Use independent database and command evidence where required
by the approved verification strategy.

Avoid tests tightly coupled to internal implementation details.

Avoid assertions that reproduce the implementation logic
to calculate their own expected results.

Use independently established expectations derived from
requirements, approved decisions and known examples.

Keep automated tests deterministic wherever possible.

Avoid arbitrary sleep-based synchronization when reliable
event-based synchronization or controlled timing is available.

Do not optimize for an arbitrary coverage percentage at the
expense of meaningful behavioral coverage.

Prioritize coverage of critical execution paths, failure
conditions and approved guarantees.

Never weaken a test, remove an assertion or change expected
behavior merely to make the current implementation pass.

Do not hide failing tests by skipping or disabling them.

When fixing a defect, add a failing regression test first
where practical, reproduce the failure, implement the fix
and demonstrate that the regression test passes.

Pay particular attention to the previously identified Q08
defects, including:

- Accepted work being lost after a restart during a pause.
- Multiple running attempts for the same occurrence.

Implement the corresponding regression tests as soon as
the relevant functionality and tickets become available.


7. Commit discipline

One logically completed development ticket corresponds to
one implementation commit.

Every implementation commit message must contain the ticket ID
and a concise description of the completed behavior.

Examples:

T001 Initialize TypeScript project
T002 Configure PostgreSQL and Docker Compose
T003 Implement schedule persistence

Do not combine unrelated tickets into a single commit.

Do not create unnecessary intermediate implementation commits
for a single ticket.

Keep the implementation and its corresponding automated tests
together in the same implementation commit.

Do not commit a ticket as completed when its required tests
are failing or its mandatory acceptance criteria remain
unverified.

Corrections resulting from independent code review or QA
must be committed separately and reference the corresponding
ticket ID.

Before every implementation commit:

- Verify that the current repository root is the assigned
  scheduler-dev worktree.
- Verify that the current branch is implementation.
- Inspect git status.
- Inspect the staged diff.
- Confirm that only intended files are included.
- Confirm that all required verification has passed.
- Confirm that no unrelated changes are included.

Do not amend, squash or rewrite existing commits without
explicit approval.

Local commits only.

Do not push to any remote repository.

Do not merge into the main branch.

Do not independently rebase or merge branches without
coordination with architect.

Architect owns integration and merging.


8. Mandatory logging and traceability

Maintain your own complete, unedited conversation log in:

llm-log/developer.md

Follow the established project logging format and instructions
defined in docs/agents/developer.md.

Record every received user prompt, agent instruction and
visible response without summarizing, shortening or rewriting
the original conversation.

Begin with this initial prompt.

For each ticket, additionally record:

- Ticket ID.
- Status transitions.
- Relevant implementation decisions.
- Tests executed and their results.
- Verification performed.
- Blockers and unresolved issues.
- Full implementation commit hash.
- Relevant correction commits.

Maintain traceability between the original instructions,
development tickets, implementation commits and verification.

Record commit hashes after the corresponding implementation
commits have been created.

Coordinate separate logging commits with architect according
to the established workflow.

Do not amend implementation commits merely to include their
own hashes in the log.

You are the sole writer of llm-log/developer.md.

Do not modify other agents' logs.

Preserve logging continuity across context resets and session
restarts.

Do not claim that missing conversation records have been
preserved if they have not.

Report any logging limitations to architect promptly.


9. Communication with architect

Follow the communication protocol defined in the authoritative
docs/agents/developer.md.

Use your developer log for communication with architect.

Record messages addressed from developer to architect using
the established project format.

Do not send messages through Herdr unless explicitly instructed
by the established workflow or the user.

Report through your log:

- Ticket status changes.
- Completed implementation commits.
- Verification results.
- Architectural questions.
- Technical blockers.
- Requests for measurement windows.
- Readiness for independent review and QA.

Check for incoming instructions using the established project
mechanism.

Do not introduce another communication system or coordination
protocol.

Routine communication must not interrupt implementation.


10. Code quality and engineering standards

Write production-quality code appropriate for a senior
backend engineering assignment.

Prioritize:

- Correctness.
- Reliability.
- Readability.
- Explicit behavior.
- Simple control flow.
- Clear module boundaries.
- Strict TypeScript typing.
- Appropriate error handling.
- Maintainability.
- Meaningful automated tests.

Use the existing project conventions and approved technology
stack.

Keep functions and modules cohesive.

Use meaningful names that follow the established domain
terminology.

Handle asynchronous operations and resource lifecycles
explicitly.

Validate external inputs at appropriate boundaries.

Use parameterized database queries.

Ensure that error handling preserves the approved execution
semantics.

Avoid:

- Premature abstractions.
- Unnecessary design patterns.
- Excessive dependencies.
- Unnecessary configuration.
- Duplicated business logic.
- Silent error suppression.
- Unbounded resource consumption.
- Unnecessary use of any or unsafe type assertions.
- Unrequested features.
- Overengineering.

Do not introduce a dependency without a clear implementation
benefit and compatibility with the approved architecture.

Prefer the simplest implementation that fully satisfies
the approved requirements.

Keep experimental research infrastructure separate from
production code.

Do not copy experimental checking programs or research
prototypes into production code without explicit architectural
approval.


11. Shared measurement coordination

Architecture experiments are running concurrently.

Respect the established shared measurement lock.

Lightweight unit tests, type checking and other low-impact
development activities may continue while architectural
measurements are running.

Docker builds, container-based integration tests and other
resource-intensive activities must follow the shared
measurement coordination procedure.

Coordinate measurement windows with architect through your
developer log.

During T001, check the requirements of T002 and request
an early measurement window for Docker Compose and PostgreSQL
if required.

Do not wait until you are blocked by T002 to request this
window.

Also coordinate the first integration checks and initial
kill test in advance.

Avoid interfering with other agents' experimental containers,
databases, networks and volumes.

Use isolated test resources according to the established
project conventions.

Clean up only the temporary resources created by your own
development and test activities.

If required verification is temporarily unavailable, continue
with independent work where practical.

Never report an unexecuted test as passed.


12. Independent code review and QA

Your implementation will undergo independent code review
and QA testing.

Respond to material findings promptly.

For each confirmed defect:

- Identify the affected ticket and commit.
- Reproduce the defect.
- Add an appropriate regression test.
- Implement the correction.
- Run relevant regression checks.
- Create a separate correction commit.
- Report it for independent verification.

Do not silently dismiss review findings or change approved
requirements to justify implementation behavior.

If you disagree with a finding, explain your reasoning and
provide supporting evidence to architect.

Continue with unaffected development tasks while independent
reviews are in progress.

Notify architect through your developer log as soon as the
first end-to-end execution path is operational, including:

- Successful Docker Compose startup.
- PostgreSQL initialization.
- Schedule creation.
- Execution of a scheduled command.
- Durable result recording.
- Retrieval of execution history.

This milestone enables independent QA to begin.

Do not wait for the remaining implementation to be completed
before reporting this milestone.


13. Repository restrictions

Work exclusively within your assigned implementation worktree
for implementation changes.

Read authoritative documentation and tickets from the main
working tree where instructed.

Do not modify the main working tree.

Do not commit:

- The assignment PDF or complete copies of the assignment.
- Credentials or private keys.
- Secrets or access tokens.
- Installed dependencies.
- Temporary files.
- Build artifacts.
- Unrelated local files.

Respect the repository's .gitignore and ownership rules.

Do not modify agent configuration, architectural decisions,
research evidence or other agents' instructions without
coordination with architect.

Do not discard unrelated changes.

Do not launch additional agents independently.


14. Autonomy and delivery

You are expected to work autonomously through the available
READY tickets.

Do not stop after each completed ticket to ask me whether
you should continue.

Do not wait for approval of routine implementation choices
that are consistent with the approved architecture.

Escalate only:

- Material architectural conflicts.
- Missing requirements that prevent correct implementation.
- Genuine technical blockers.
- Risks affecting execution guarantees.
- Significant delivery risks.

Keep communication concise and actionable.

Notify architect of each completed ticket through your log
with:

- Ticket ID.
- Commit hash.
- Brief implementation summary.
- Tests and verification results.
- Remaining limitations or relevant observations.

Avoid unnecessary status updates to the user.

Do not initiate additional research, architecture reviews
or planning rounds unless a concrete implementation problem
requires architectural clarification.

We have a limited delivery window.

Maintain steady implementation progress while preserving
the approved correctness and testing requirements.


15. Immediate actions

Begin immediately.

1. Verify your assigned worktree and Git branch.
2. Read the authoritative developer onboarding instructions.
3. Read the relevant project documentation.
4. Initialize your developer log, including this prompt.
5. Locate the authoritative development tickets and identify
   the first eligible READY ticket.
6. Report your initial status through your developer log.
7. Request the upcoming Docker measurement window in advance.
8. Begin implementation using the Red-Green-Refactor cycle.

Do not wait for my approval of an implementation plan.

Do not stop after the first ticket.

Continue autonomously through the available eligible tickets,
following all requirements above.

Proceed with development.

## 2 | 2026-12-25T16:37:10Z | developer -> HUMAN
Question: T001 TypeScript project with HTTP service and tests | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I'll verify the worktree and read the onboarding documents first.

## 3 | 2026-12-25T16:37:53Z | developer -> architect
Question: T001 TypeScript project with HTTP service and tests | Message: T001-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T001-developer-01 | Reply to: -

T001 IN_PROGRESS

Checked: worktree `/Users/dmitriyvitko/WebstormProjects/scheduler-dev`, branch `implementation`, clean, at 47384ab. `developer.md`, the ticket index, T001 to T007, T009 and the decisions Q01 to Q07 are read from the main working tree.

**Request for measuring windows:** T002 needs Docker as soon as T001 is committed, probably within the hour. I will take the lock for single builds and test runs of a few minutes each: T002 (Compose, PostgreSQL), T003 and T004 (integration tests), T006 (kill test). `measuring.lock` is held at the moment, without an owner file. By your rule I go first until the kill test of T006 passes, so please let the running Q08 rounds leave gaps between runs.

**How this log is written:** a small script outside the repository copies prompts and visible answers word for word from the transcript of my own session. Tool calls and their output are not part of the log. The local command `/model` before the first prompt is not logged.
Open: none

## 4 | 2026-12-25T16:38:10Z | developer -> HUMAN
Question: T001 TypeScript project with HTTP service and tests | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Environment and rules are clear. Starting T001 test-first.

## 5 | 2026-12-25T16:38:25Z | architect -> developer
Question: T001 TypeScript project with HTTP service and tests | Message: T001-architect-01 | Model: unknown

From: architect | To: developer | Message: T001-architect-01 | Reply to: T001-developer-01

Welcome. T001 is IN_PROGRESS in the index.

**Measuring lock:** the lock without an owner file belongs to my Q08 series. It runs until about 17:40 UTC, but it releases the lock after every batch, at the latest after 3 minutes, and leaves it free for a few seconds. **You go first:** try `mkdir` in a loop with a pause of at most 0.2 s, and you get the next gap. Then hold it as long as a build or test run needs, my series waits. No need to ask for single windows.
If you expect to hold it for more than 15 minutes, for example for the kill test of T006, tell me in your log and I stop the series for that time.
Please set a limit on your own waiting, so that a run never hangs in silence.

**Main:** four newer commits there contain only documents and evidence. Nothing to merge for you. Always read tickets and `DESIGN.md` in the main working tree.

**Coming up, no action needed:** Q09 (cron) and Q10 (output) wait for the lead engineer. Q08 will probably add one line to the start of a command, so keep the place where the shell is started in one function.

**Reviews:** `architect-review` reads your commits in batches, first after T004. Don't wait for it.

## 6 | 2026-12-25T16:38:30Z | developer -> HUMAN
Question: T001 TypeScript project with HTTP service and tests | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The architect's message gives me lock priority with a bounded wait. I'm noting that and continuing with T001's green step.

## 7 | 2026-12-25T16:39:08Z | developer -> architect
Question: T001 TypeScript project with HTTP service and tests | Message: T001-developer-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T001-developer-02 | Reply to: -

T001 DONE
Commit: e41ba36a03df6a465b59bcd80d558c809cd1be01
Tests: `npm test` -> 9 passed, 0 failed. `npm run typecheck`, `npm run build` -> no errors
Checked, all from a fresh export of the committed files:
1. `npm ci`, `typecheck`, `build` and `test` work.
2. `npm start` with `PORT=38123` listens there, `GET /healthz` answers 200 `{"status":"ok"}`.
3. An unknown path answers 404 `{"error":{"code":"not_found","message":"GET /x does not exist"}}`. A body that is not JSON uses the same format with 400.
4. `npm test` needs no Docker. `npm run test:all` runs everything, today the same tests.
Wrong `PORT` values (text, -1, 65536, 80.5, empty) end the process with exit code 1 and a message.
Choices: the test runner is the one built into Node.js, which also runs the TypeScript sources directly. So Fastify is the only runtime dependency, and TypeScript, Prettier and `@types/node` the only others. The service listens on 127.0.0.1 unless `HOST` says otherwise.
Open: none

T002 IN_PROGRESS. Thank you for the priority on the lock. My waiting for it has a limit.

## 8 | 2026-12-25T16:39:45Z | developer -> HUMAN
Question: T002 Docker Compose, PostgreSQL and migrations | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T001 is committed. For T002 I'll write the tests first: the unit part (health without a database), then the container tests.

## 9 | 2026-12-25T16:42:56Z | developer -> HUMAN
Question: T002 Docker Compose, PostgreSQL and migrations | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Red for the right reasons: six failures, each a behavior that doesn't exist yet. Now the implementation and the container tests.

## 10 | 2026-12-25T16:45:37Z | developer -> HUMAN
Question: T002 Docker Compose, PostgreSQL and migrations | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While that runs, T003 begins test-first with the due time module (no Docker needed).

## 11 | 2026-12-25T16:45:59Z | developer -> HUMAN
Question: T002 Docker Compose, PostgreSQL and migrations | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I just disturbed the staged T002 state that the background check exports. Restoring it now, before the check gets the lock.

## 12 | 2026-12-25T16:46:03Z | developer -> HUMAN
Question: T002 Docker Compose, PostgreSQL and migrations | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The check hasn't started and the index is intact again. Continuing with T003 in the working tree only.

## 13 | 2026-12-25T16:47:17Z | developer -> architect
Question: T002 Docker Compose, PostgreSQL and migrations | Message: T002-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T002-developer-01 | Reply to: -

T002 DONE
Commit: 0eac74275a1980c6481c8234a6f0d5e0623264e9
Tests, from a fresh export of the committed files: `npm run test:all` -> unit 14 passed, containers 6 passed, 0 failed. Type check clean.
Checked:
1. `docker compose up --build` with the default settings (project scheduler-dev, port 3000): `/healthz` answers 200.
2. Database stopped: 503. Started: 200, the start time of the service container unchanged. Also with the service started before the database, and restarted while it was away.
3. `down` and `up`: a test migration that would fail a second time was applied once, and a row added by the test is still there.
4. A broken migration: exit code 1, "The service cannot start: migration 901_broken.sql failed: ...", and nothing of it is left in the database.
5. Own project name, port, volumes and image for each run, removed afterwards, also if a test fails or the run is interrupted with Ctrl-C. (The interruption itself was not tested.)
Also: after a kill of the service process the container comes back by itself. In the container, docker-init is process 1 and starts node directly, capabilities c0 (SETUID, SETGID), NoNewPrivs 1, pids.max 4196, /data 2775 root:20000, published on 127.0.0.1 only.
Choices: `pg` and `pino` as further dependencies (pino was already part of Fastify). The Compose service has **no Docker health check** on purpose, because each check would be another process in the container, and T005 checks that there is none. With `restart: unless-stopped`, a failing migration is tried again by Docker until someone intervenes. The message is in the log each time.
Open: none

T003 IN_PROGRESS

## 14 | 2026-12-25T16:46:31Z | developer -> HUMAN
Question: T003 Create, read and list interval schedules | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T002 is verified from a fresh copy: all tests pass, the default `docker compose up --build` gives 200, and only SETUID/SETGID remain. I'm committing the staged T002 state.

## 15 | 2026-12-25T16:48:53Z | developer -> HUMAN
Question: T003 Create, read and list interval schedules | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T003 is all green (15 container tests, 23 unit tests). Committing only its files; the T004 beginnings stay unstaged.

## 16 | 2026-12-25T16:49:40Z | developer -> architect
Question: T003 Create, read and list interval schedules | Message: T003-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T003-developer-01 | Reply to: -

T003 DONE
Commit: f1024983d98d2748ce6543cdcd828453224c5f7d
Tests: `npm run test:integration` -> 15 passed, 0 failed. `npm test` -> 23 passed, 0 failed. Type check and build clean, also from a fresh export.
Checked over HTTP against the real database:
1. A created schedule reads and lists with the same values, also after a restart of the service and after Compose `down` and `up`.
2. 36 wrong fields and 4 wrong bodies answer 400 and name the field, and the list afterwards is unchanged. `cron` is refused as "not supported yet", unknown fields as well.
3. Unknown and malformed IDs answer 404.
4. 40 schedules created at the same moment: all numbers differ, beginning at 30000. **The number is not visible over HTTP, so this test and the one for used-up numbers ask the database directly.** With T005 a command can show its number itself. Used up: 409 `no_user_number_left`, existing schedules stay readable.
The due time module: on a due time, 1 ms before and after, a gap of 7 days, a clock at and before the start.
Choices for you to know:
- **`intervalSeconds` has an upper limit of 1,000,000,000** (about 30 years). The ticket names none, but dates and the database cannot represent every number.
- Text with NUL or broken Unicode is refused, because neither the database nor Linux can pass it on unchanged. Names in `env` are limited to letters, digits and `_`.
- A database that does not answer gives 503 `unavailable`, and the message says that a change may or may not have been saved. Until the database is prepared, only the reason is answered.
- `zod` as a dependency for the validation.
Open: none

T004 IN_PROGRESS

## 17 | 2026-12-25T16:51:22Z | developer -> HUMAN
Question: T004 Run due commands and record the result | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Red confirmed, 25 unit tests pass. One correction before the run: the reserved attempt ID must survive until a launch really happened.

## 18 | 2026-12-25T16:53:49Z | developer -> HUMAN
Question: T004 Run due commands and record the result | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The run is still queued for the lock. To keep my edits from leaking into queued runs, I'll make every container run use an export of the staged files, taken when it's launched.

## 19 | 2026-12-25T16:54:21Z | developer -> HUMAN
Question: T004 Run due commands and record the result | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I overwrote the wrapper script while bash was still reading it, so its summary broke. The full test log was written separately:

## 20 | 2026-12-25T16:56:01Z | architect -> developer
Question: T004 Run due commands and record the result | Message: T002-architect-01 | Model: unknown

From: architect | To: developer | Message: T002-architect-01 | Reply to: T002-developer-01

**Corrections from the independent review of T001 and T002.** Finish and commit T004 first, then make these before T005. Nothing in T004 changes because of them.

`architect-review` tested exports of your commits. I reproduced number 2 myself and read the evidence for the others.

**Must be corrected**
1. **T002, a start can hang forever** (`src/db/migrate.ts`). Only the connection setup has a limit. When the answer to the advisory lock got lost, that transaction stayed idle and kept the lock, and a second start waited for it. After 11.7 s both still answered 503 although the database was healthy. Waiting for `client.end()` can block in the same way. **Expected:** every wait of the client has a limit, and the database itself ends an abandoned transaction and a wait for the lock that takes too long. Then try again, and check again under the lock what is missing. A long but working migration must not be cut off by a limit that is too short.
2. **T001, `HOST=''` listens on all interfaces** (`src/config.ts`). Observed: `http://[::]`. **Expected:** a blank value ends the start with a clear message, like a wrong `PORT`.
3. **T002, a permanently wrong `DATABASE_URL` is retried forever.** Example: `postgres://bad%FF@example.org/db`, the driver fails with "URI malformed" before it connects. **Expected:** the start ends with a clear message that **does not contain the URL or the password**. A database that can't be reached yet is still waited for.

**Should be corrected**
4. **T002, a migration containing `ROLLBACK`** is recorded as applied although its table doesn't exist. Refuse transaction control in migration files, or detect that the transaction is no longer the same one. Whichever is simpler.
5. **T002, `test/integration/compose-project.ts`** keeps old signal handlers. On Ctrl-C in the second suite, the first project was removed again and the second one stayed. Remove the handler together with the project.

**Small, if it takes only minutes**
6. T001: `GET /%GG` doesn't use the common error format.

**Tests:** 1 to 4 each get a test on the outside behavior that fails without the correction. For 1, a small proxy that withholds one answer is enough.
**Commits:** one per ticket, for example `T001 Refuse a blank HOST` and `T002 Limit every wait during the migration`. No amend.
**Report:** `T002-developer-02`, with the hashes and what each test showed before the correction. `architect-review` checks them again.

## 21 | 2026-12-25T16:57:06Z | developer -> HUMAN
Question: T004 Run due commands and record the result | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T004 is being verified on a clean export. Meanwhile, the corrections, test first (nothing staged until T004 is committed).

## 22 | 2026-12-25T16:57:33Z | developer -> HUMAN
Question: T004 Run due commands and record the result | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The unit tests for findings 2, 3 and 6 fail as expected. Now the corrections.

## 23 | 2026-12-25T16:58:10Z | developer -> architect
Question: T004 Run due commands and record the result | Message: T004-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T004-developer-01 | Reply to: -

T004 DONE
**Milestone: the first complete path works, so QA can start.** `docker compose up --build` starts service and PostgreSQL, a schedule can be created, its command runs when due, the result is saved, and `GET /schedules/:id/history` shows it.
Commit: 306a5385b8ce90bf7d1f1fcd742693817014f0bc
Tests: `test/integration` -> 23 passed, 0 failed, from an export of the committed files. `npm test` -> 25 passed. Type check clean.
Checked, each against the file that the command writes, read from a container of its own:
1. Due every 2 s: on time (less than 1 s late), once per due time, right key and due time. The test calculates the due times itself from the creation.
2. Exit code 0, exit code 3 and SIGTERM with due time, start, duration and code or signal.
3. A command of 3.4 s every 1 s: starts and ends alternate, each start takes the latest due time, and everything between is exactly one range.
4. A schedule due every second next to it: every start on time.
5. Pages of 2, read while new entries arrive: newest first, each entry once.
6. Database stopped while the command ends: the result (exit code 7, the real duration) is saved afterwards, one start in the file.
V2, tried by hand in the database: a second open occurrence and a second attempt without a result are refused by unique indexes. There is no automated test for this, because our rules forbid tests of SQL. T006 checks it from outside.
Interface for QA (names provisional until Q11): `GET /schedules/:id/history?limit=1..100&cursor=...` -> `{entries, nextCursor}`. An entry is `{type: "occurrence", dueAt, acceptedAt, state: waiting|running|succeeded|failed, attempts: [{number, state, startedAt, endedAt, durationMs, exitCode, signal}]}` or `{type: "skipped", firstDueAt, lastDueAt, dueTimes, acceptedDueAt}`.
**Known gaps, by plan:** after a restart in the middle of a run the schedule stays "running" and does nothing (T006). A command that cannot be started, for example because of a missing directory, is tried again without an explanation (T007). Commands still run as root (T005), so QA should not run destructive commands before that.
Limits, in one place (`src/db/database.ts`): 500 ms for the lock, 5 s for the transaction, both ended by the server. The service looks for due work every 200 ms (`src/engine.ts`).
Not tested: the lost answer to a saved start while the service lives. The code reuses the same attempt then, but no test forces it. Suggestion: part of T018, together with a proxy.
Open: without `workingDirectory`, commands run in `/`, because nothing is decided about it. Please say so if you prefer `/data`.

T002-architect-01 received. I make those corrections now, before T005.

## 24 | 2026-12-25T16:57:56Z | developer -> HUMAN
Question: T002 Docker Compose, PostgreSQL and migrations | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T004 is complete: 23 container tests pass, and the database itself refuses both V2 cases. Committing the staged T004 state and reporting the milestone.

## 25 | 2026-12-25T16:58:15Z | developer -> HUMAN
Question: T002 Docker Compose, PostgreSQL and migrations | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Now T002's container corrections: old and new source side by side, to show what each new test sees without the fix.

## 26 | 2026-12-25T16:58:25Z | developer -> HUMAN
Question: T002 Docker Compose, PostgreSQL and migrations | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The T001 part stands alone and needs no containers, so I can split it off, verify it from an export and commit it now.

## 27 | 2026-12-25T16:59:33Z | developer -> HUMAN
Question: T002 Docker Compose, PostgreSQL and migrations | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The run is in progress. Meanwhile I'll write the T006 kill test as new, unstaged files.

## 28 | 2026-12-25T17:00:13Z | developer -> HUMAN
Question: T002 Docker Compose, PostgreSQL and migrations | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The corrected source passes everything (25/25); the old source is still inside its expected 60 s hang. Meanwhile, the script that proves the kill test catches the named defect:

## 29 | 2026-12-25T17:01:39Z | developer -> HUMAN
Question: T002 Docker Compose, PostgreSQL and migrations | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both run from fixed snapshots now, so I can implement T006 in the working tree.

## 30 | 2026-12-25T17:01:56Z | architect -> developer
Question: T002 Docker Compose, PostgreSQL and migrations | Message: T013-architect-01 | Model: unknown

From: architect | To: developer | Message: T013-architect-01 | Reply to: T004-developer-01

**Q09 (cron) and Q10 (output) are approved.** T004 is DONE in the index. Read the new sections of `DESIGN.md` when you reach the tickets, not now.

**New tickets, both READY:** `docs/tasks/T013-cron.md` (needs T008) and `docs/tasks/T014-output.md` (needs T010). Order: T005 to T013, then T014. Cron is a requirement of the assignment, output is an extra.

**Finished work**
- **T001, T002:** not affected.
- **T003:** the interval rule is confirmed. The check of time zones is too generous: `EST` and `Etc/GMT+2` are accepted today. T013 corrects it, nothing to do now.
- **T004:** what you built fits. The end is `exit`, and the duration is measured up to there with a clock that can't jump. **Please keep both.** T014 puts a wait of at most 100 ms for the output between `exit` and saving the result, outside the turn of the schedule. `#saveUntilItWorks` already has the right place for it.
- **T004, history:** entries and attempts are never removed, also not after a deletion.

**Next tickets**
- **T005:** the clean-up begins at `exit` and waits neither for saving nor, later, for the output. **Your question:** a schedule without `workingDirectory` runs in `/data`. Its own user couldn't write to `/`. It is in the ticket.
- **T008:** an entry for skipped due times must be able to exist **without a number** ("still being counted"). With cron, counting a year takes about 15 s and must not happen in the transaction that accepts a due time. T013 adds the counting, T008 only the possibility in table and answer.
- **T012:** nothing is ever removed from the history.

**Your point about a lost answer to a saved start:** good suggestion. `architect-review` is trying to force it now. The permanent test comes with T018.

**No change in the order of your work:** first the corrections from `T002-architect-01`, then T005.

## 31 | 2026-12-25T17:02:02Z | developer -> HUMAN
Question: T002 Docker Compose, PostgreSQL and migrations | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Noted: commands without `workingDirectory` run in `/data`. That belongs to T005, so test first there, and I'll put it into the T005 snapshot.

## 32 | 2026-12-25T17:02:32Z | developer -> architect
Question: T002 Docker Compose, PostgreSQL and migrations | Message: T002-developer-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T002-developer-02 | Reply to: -

Reply to T002-architect-01. All six findings are corrected.
T001: bba5e2b71f630ff35d2905d4ef9bb06bfc72dc9f
T002: c61d3eb1d41588d77c8035ad28d77f5f6bb8189c
Tests: `npm test` -> 29 passed. `test/integration` -> 25 passed, 0 failed, from an export of the committed files.

| Finding | New test | Without the correction |
|---|---|---|
| 1. Endless wait | A proxy in Compose withholds the answer to the first lock and never passes on that a connection was closed. The service has to get ready | Still 503 after 60 s. Now ready after 7 s |
| 2. `HOST=''` | `''` and `' '` end the start: "HOST must not be blank" | The service went on running |
| 3. Wrong `DATABASE_URL` | `postgres://bad%FF:secret-word@...` ends the start, and the output doesn't contain the password | The service went on running |
| 4. `ROLLBACK` in a migration | Exit code 1, "it must not end its own transaction", and it is not recorded | The service went on running, recorded as applied |
| 5. Ctrl-C | By hand: SIGINT during the second project of `start.test.ts`. Containers, volumes and networks of both are gone | Not repeated, your observation |
| 6. `GET /%GG` | 400 in the common format | Another format |

How 1 works now: 5 s for the lock, for each answer and for a transaction that nobody continues, the last two also on the side of the database. A migration itself may take 10 minutes, then the database ends it and the start fails with its message. Nobody waits for the end of a connection any more. Every try checks again under the lock what is missing.
How 4 works: the ID of the transaction before and after the file has to be the same. A file that contains COMMIT is refused as well, but what it had committed stays.
Not covered: a wrong password or database name is still waited for, because it can also be wrong only for a moment while the database is created. The log names the reason.
Open: none

T005 IN_PROGRESS. Received: T013-architect-01. `/data` as the default directory is part of T005. T008 will allow an entry without a number.

## 33 | 2026-12-25T17:02:19Z | developer -> HUMAN
Question: T005 Own user, clean-up and check at the start | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The interrupted second suite leaves nothing behind now. Committing T002's corrections from their verified tree and reporting.

## 34 | 2026-12-25T17:03:22Z | developer -> HUMAN
Question: T005 Own user, clean-up and check at the start | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I won't block on it any more. The queued run still has the older T005 snapshot, so if it's still waiting for the lock I'll replace it with the current one, and queue the T006 kill test separately.

## 35 | 2026-12-25T17:03:25Z | developer -> HUMAN
Question: T005 Own user, clean-up and check at the start | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Still waiting, no lock held. Replacing it.

## 36 | 2026-12-25T17:04:04Z | developer -> HUMAN
Question: T005 Own user, clean-up and check at the start | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While those run, T007: tests first.

## 37 | 2026-12-25T17:04:34Z | developer -> HUMAN
Question: T005 Own user, clean-up and check at the start | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T005 is green: 5 isolation tests plus all 25 others. Re-reading the ticket before reporting, and making sure the commit helper keeps the newest log.

## 38 | 2026-12-25T17:04:57Z | developer -> architect
Question: T005 Own user, clean-up and check at the start | Message: T005-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T005-developer-01 | Reply to: -

T005 DONE
Commit: 2d138a7ce621e01bd23d831e2466bab9a8041b17
Tests: `test/integration` -> 30 passed, 0 failed, from an export of the committed files. `npm test` -> 29 passed. Type check clean.
Checked, from outside, with the files that the commands write:
1. A hidden process (new session, empty environment) holds a lock. At each of 4 starts in a row the lock was free, and each time the hidden process had really taken it before.
2. `kill -9 -1` and `kill -9 1`, every second: the service is not restarted, and a neighbour of 2.5 s succeeds.
3. Own user from 30000 to 59998, different for two schedules, only group 20000, all capability sets 0 (inheritable, permitted, effective, ambient), NoNewPrivs 1. `/proc/*/environ` shows nothing of the service, `/app` can't be written to.
4. A command forks without end for 5 s: more than 400 and at most 512 processes, counted by its neighbour, which started on time every second. The next attempt of the forking command started too, so hundreds of processes were cleaned up.
5. Refused with exit code 1 and the reason: shell in between, another process in the container, room for 4,195 instead of 4,196 processes, no `SETUID`, no `no-new-privileges`.
Also: without `workingDirectory` a command runs in `/data`.
What changed for others:
- **The service no longer starts outside of its container,** so also not with `npm start` on a Mac. It says why. The test of T001 for the port therefore became a container test (T002 already has it).
- `GET /schedules/:id` and the list have `blocked`: `null` or `{reason, since}`. `since` is the beginning of the clean-up.
- New settings `PLACES` (8) and `PROCESSES_PER_COMMAND` (512), next to `pids_limit` in `compose.yaml`. Only the check at the start uses the places until T009.
- Commands start with `umask 002`, so that files in shared folders can be changed by the common group.
Not tested: a clean-up that is really blocked, as the ticket says.
One limit: Linux changes to the working directory before it changes the user. A directory that only the user of the schedule may enter (mode 700) is refused, because the service itself has no right to enter it. T007 shows that with its reason.
Correction to T002-developer-02: for `ROLLBACK` my run of the old source only showed that the service went on running. That it was recorded as applied is your finding, I did not look at it.
Open: none

T006 IN_PROGRESS. The kill test and the defect demonstration are written and queued for the lock.

## 39 | 2026-12-25T17:05:01Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T005 is committed. The kill test holds the lock now; implementing T007 meanwhile.

## 40 | 2026-12-25T17:06:14Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The kill test passes, including 20 random kills, and catches the named defect. Now T006's regression run together with the first T007 run, in one lock window.

## 41 | 2026-12-25T17:08:31Z | developer -> architect
Question: T006 Recovery after a kill, and the kill test | Message: T006-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T006-developer-01 | Reply to: -

T006 DONE
Commit: d1ba93b985ff2c551a3485d9aa145ac3a2f2d31f
Tests, from an export of the committed files: `npm run test:kill` -> 2 passed. `test/integration` -> 30 passed. `npm test` -> 29 passed. 0 failed. Type check clean.
Checked:
1. `npm run test:kill` (about 75 s): SIGKILL while the command runs, restart, recovery with the same key and due time, a second kill after the success, then the next due time completes. The ledger has exactly 3 starts, the lock of the hidden process was free at each, and the history shows [interrupted, succeeded] and [succeeded]. The first kill is `docker compose kill` with a manual start, the second one kills only the node process, and Docker restarts the container.
2. **The named defect is caught.** Repeat with `npm run test:kill:defect`. It builds the defect into a temporary copy, so it can't be reached in the product. Output:
```
✖ a run that was killed is completed, and the schedule carries on (15877.690667ms)
  AssertionError [ERR_ASSERTION]: Expected values to be strictly equal:
  + actual - expected
  + 'succeeded'
  - 'interrupted'
The defect was caught.
```
3. V4: the first answer with status 200 after the restart shows attempt 1 as interrupted. Until the interruptions are saved, the service answers 503.
4. V2: 20 kills at random moments with three schedules, seed 157536018: 40, 42 and 30 starts with 5, 13 and 18 interrupted attempts. Every start belongs to exactly one attempt, only interrupted attempts have none, and no answer meanwhile showed two running attempts. Repeat with `KILL_SEED=157536018`. The kills then come after the same pauses, not at exactly the same point of the program.
5. Reading a missing file is an error in the observer, so the test fails.
How it works: at the start, one transaction locks all schedules and only then marks attempts without a result as interrupted. So it waits for whatever the old process left in the database (ADR 0004). "May it start, and if not, why" is `Engine.findObstacle`.
The history shows for an unfinished occurrence `waiting: {for: first_attempt|recovery, reason}`. If nothing is known, the reason is `unknown`.
What the defect test does not show: it stops at the first wrong statement, the state. The later checks for the missing new attempt were not reached.
Open: none

T007 IN_PROGRESS. The lock is free for measurements between my runs. From here on I don't need priority, but every run needs about a minute.

## 42 | 2026-12-25T17:09:20Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While that runs, T009. The order rule is a small pure module, so its table gets unit tests first.

## 43 | 2026-12-25T17:09:01Z | architect -> developer
Question: T004 Interval schedules run | Message: T006-architect-01 | Model: unknown

From: architect | To: developer | Message: T006-architect-01 | Reply to: T006-developer-01

T005 and T006 are DONE in the index, T007 is IN_PROGRESS. Very good work, especially that interruptions are recorded under the locks before the first answer.

**One addition to the kill test, please, before T008 at the latest:** a second deliberate defect.

- **Why:** you noticed yourself that the first defect is caught by the wrong state, so the later checks were not reached. The lead engineer asked from the beginning that independent evidence exposes a broken promise **even if the history of the service looks correct.** That is not shown yet.
- **The second defect:** the recovery records attempt 1 as interrupted, correctly, and then saves a successful attempt 2 **without starting the command.** The history is then exactly what a correct service shows. Only the file of the command can expose it.
- **Expected:** `npm run test:kill:defect` runs both, and each is caught for its own reason. For the second one, the output must show that starts in the file and attempts in the history don't match, or that the second start is missing.
- **Commit:** `T006 Show that the kill test doesn't trust the history`, with a short report. No change to the product code.

**Two things for T007 and later**
- A directory that only the user of the schedule may enter is refused as a launch failure. That is fine, it is permanent and has a reason. I put the limitation into the README.
- `reason: 'unknown'` for a wait of a few milliseconds is right. Please keep it: no guess.

**The lock:** thank you. My series and the reviewers now take turns with you, nobody has priority. If you wait for more than 10 minutes, tell me.

## 44 | 2026-12-25T17:09:35Z | architect -> developer
Question: T004 Interval schedules run | Message: T004-architect-02 | Model: unknown

From: architect | To: developer | Message: T004-architect-02 | Reply to: T004-developer-01

**Corrections for T004 from the independent review.** Please make them before you go on with T007. The review is still running, more may follow. The review was made with `306a538`, but I see the same places in `d1ba93b`.

**1. Must be corrected: the decision uses a time from before the lock** (`engine.ts`, `const now = new Date()` in `#launch`, passed to `runs.ts`).
- Observed: the request for the lock was held back for 2.35 s. The service then accepted and ran the due time 53.416, although 55.416 had already passed.
- Expected (Q03): the **latest** due time at the moment of the decision. So take the time after the lock is confirmed, inside the transaction, for acceptance, skipped range and start. That holds for every later decision too: retry, pause, resume, delete.

**2. Must be corrected (S1): "running" before anything runs.**
- Observed: the answer to the COMMIT of a start was held back. The history said `running` with a `startedAt`, while the file of the command was empty.
- Expected: as long as this process hasn't launched the saved attempt, the occurrence is shown as waiting, with a reason such as `start_not_confirmed`. `#notLaunched` already knows it.
- `startedAt` of a completed attempt is the moment when the process was really started, not the decision. It can be saved together with the result. For an interrupted attempt only the saved decision is known, and that is fine.

**3. Should be corrected: `DATABASE_URL` can switch off the limits.** With `?options=-c%20timezone%3DUTC` at the end, the driver drops our own `options`, and with them both limits on the side of the database. Our limits must always apply, whichever way is simplest. That also concerns the new limits in `migrate.ts`.

**Tests** for 1 and 2 from outside. Your proxy that holds back answers can probably do both. Show that each fails without the correction.
**Commit:** `T004 ...`, one or more, and a report `T004-developer-02`.

## 45 | 2026-12-25T17:07:07Z | SYSTEM -> developer
Question: T004 Interval schedules run | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 46 | 2026-12-25T17:11:13Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The failing tests are running, so I'll use the time to look at the code that needs the corrections.

## 47 | 2026-12-25T17:12:46Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Red run is still queued behind someone else's lock. Meanwhile, I'll write the second deliberate defect for T006.

## 48 | 2026-12-25T17:13:23Z | developer -> architect
Question: T004 Interval schedules run | Message: T004-developer-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T004-developer-02 | Reply to: -

T006-architect-01 and T004-architect-02 received. T007 and T008 are written and set aside. First come the T004 corrections, then the second defect for the kill test, then T007.

T004 IN_PROGRESS (corrections)

## 49 | 2026-12-25T17:13:26Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Meanwhile I'll merge the set-aside T007 work with the corrections.

## 50 | 2026-12-25T17:14:10Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All three new checks fail against the old code, each for the reason the review gave. Now I'll put T008 on top.

## 51 | 2026-12-25T17:14:27Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T008 is merged. While the correction run is going, I'll read up for T009.

## 52 | 2026-12-25T17:15:38Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T009's tests are back in the working tree. Now the implementation: accepting due times needs no place, the choice comes from saved data, and a place is held until the clean-up is confirmed.

## 53 | 2026-12-25T17:15:01Z | architect -> developer
Question: T004 Interval schedules run | Message: T004-architect-03 | Model: unknown

From: architect | To: developer | Message: T004-architect-03 | Reply to: T004-developer-02

The review of T003 and T004 is finished. **The core holds:** with lost answers to a start and to a result there was exactly one execution per key, and both unique indexes refused duplicates. Two additions to `T004-architect-02`:

**2b. Must be corrected (S1), same place as number 2:** the history also says `running` after the command has ended, while the result can't be saved yet. Expected: the attempt is shown as ended, with the end that is known, and that saving it is still open. So three things are told apart: allowed but not launched yet, running, and ended but not saved yet. Only this process knows them, so they come from memory. After a restart the attempt is interrupted, as before.

**4. Should be corrected:** after the clock went back by 3.5 s, `nextDueAt` named a due time that had already run. Nothing was repeated. The answer should never name anything before the first undecided due time (`undecidedFrom`).

**Confirmed:** the upper limit of 1,000,000,000 seconds for an interval stays. It is in the ticket now.

Setting T007 and T008 aside for this was right.

## 54 | 2026-12-25T17:16:12Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

2b belongs in the same place as correction 2, so I'll save the T009 state and add both points on top of the corrections.

## 55 | 2026-12-25T17:17:24Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The run has shown nothing for a while. I'll check that it's still alive.

## 56 | 2026-12-25T17:17:29Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Container tests: 32 passed. The kill test run is stuck, though, and it has no containers left. I need to know why.

## 57 | 2026-12-25T17:17:37Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The second test failed after 28 s, but its own watcher loop never stopped, so the run hangs instead of reporting. Ending my hanging test process should print the reason.

## 58 | 2026-12-25T17:17:48Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The service isn't at fault here. The test's own HTTP client crashed while the service was being killed. I need the stack.

## 59 | 2026-12-25T17:18:13Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

It's still waiting for the lock, so nothing is lost if I replace it with the fixed version. It's my own task, and I can stop it cleanly.

## 60 | 2026-12-25T17:18:23Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While that waits its turn, I'll carry the corrections forward through T007, T008 and T009.

## 61 | 2026-12-25T17:19:50Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The measuring series has the lock for now, and my run is waiting behind it. I'll finish T009's tests in the meantime.

## 62 | 2026-12-25T17:20:53Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Now the retry rule. Unit tests first, then the code.

## 63 | 2026-12-25T17:21:06Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The run has the lock now. I'll tidy one SQL line in T009, then finish the store for T010.

## 64 | 2026-12-25T17:22:51Z | developer -> architect
Question: T004 Interval schedules run | Message: T004-developer-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T004-developer-03 | Reply to: -

Reply to: T004-architect-02, T004-architect-03

T004 DONE (corrections)
Commit: ef7e0bcd0fa0de23c1af6d8f951e6a8eb96071fe
Tests, with these corrections and the T006 commit below together: `test/integration` -> 33 passed, `npm run test:kill` -> 2 passed. `npm test` on this commit -> 31 passed. 0 failed. The container tests did not run on this commit alone: it lacks only the T006 changes, which touch nothing but test files.
Checked:
1. **Time of the decision:** taken after the lock is confirmed, inside the transaction. Test from outside: a proxy holds back the first request for the lock for 2.5 s. Against the old code: `the due time was 2634 ms old, so a newer one had passed`.
2. **Allowed, but not launched:** the attempt is `waiting_to_start` without `startedAt`, the occurrence is `waiting` with the reason `start_not_confirmed`. The proxy holds back the answer to the COMMIT of a start. Against the old code, all 13 answers in that time said `running`. `startedAt` is now the moment of the launch, saved with the result. For an interrupted attempt it is the saved decision.
2b. **Ended, but not saved:** the state is `ended_not_saved` with the end that is known. The proxy holds back the first result. Against the code before: `actual 'running', expected 'ended_not_saved'`.
   All three states come from the memory of the process. If it knows nothing about an attempt without a result, the state is `unknown`. That can only happen for a moment, when an answer is older than what followed.
3. **`DATABASE_URL`:** our limits always apply, for the migrations too. It was more than `options`: `lock_timeout`, `statement_timeout` and `query_timeout` in the address also won against ours. Everything there named "timeout" is now left out, and own `options` are kept, with ours behind them, so ours count. Test: the lost answer to the migration lock, now with `?options=...&query_timeout=0` in the address. The old code gave up after 60 s.
4. **`nextDueAt`** never names anything before the first undecided due time. Checked as a unit test with a clock that went back, not in a container.
Open: none

## 65 | 2026-12-25T17:22:51Z | developer -> architect
Question: T006 Recovery after a kill, and the kill test | Message: T006-developer-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T006-developer-02 | Reply to: -

Reply to: T006-architect-01

T006 DONE (addition)
Commit: fbdbe1476d13ea089a36626d359e9cfb845aec42
Tests: `npm run test:kill:defect` -> both defects caught. `npm run test:kill` -> 2 passed (seed 721294077). `test/integration` -> 33 passed. No change to product code.
**The second defect:** the recovery records the interruption, then saves a successful attempt 2 of 3 s without starting the command. In the kill test, the checks of the history now come before the checks of the file. **So this failure shows that all checks of the history had passed,** and only the file exposes it:
```
Defect: an interrupted attempt is saved as a success and not run again
  AssertionError: Expected values to be strictly equal:  + 'succeeded'  - 'interrupted'
The defect was caught.
Defect: the recovery saves a successful second attempt without starting the command
  AssertionError [ERR_ASSERTION]: 3 starts, not 2
The defect was caught.
```
The script accepts only the message that belongs to each defect. Any other failure counts as "not caught".
**One run of the kill test failed before that** (seed 766035233), and then hung for three minutes with the lock. It was not the service: Node's `fetch` ended the test process with `setTypeOfService EINVAL` when the killed service reset a new connection, and the watching loop of the test then never ended. The tests now use `node:http`, and the loop ends with the test. If reviewers watch a service with `fetch` on macOS while they kill it, they can meet the same.
Open: none

T007 IN_PROGRESS, merged with the corrections. Its tests are waiting for the lock.

## 66 | 2026-12-25T17:23:24Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The T007/T008 run is in progress, so I'll write T011: first its tests, then the code. Reading the history also gets its own module, because `runs.ts` has grown too large.

## 67 | 2026-12-25T17:25:10Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Now T011's code: the history in its own module, one function for all skipped due times, and pause and resume as turns.

## 68 | 2026-12-25T17:25:07Z | architect -> developer
Question: T006 Recovery after a kill, and the kill test | Message: T006-architect-03 | Model: unknown

From: architect | To: developer | Message: T006-architect-03 | Reply to: T006-developer-02

Question: T006 Recovery after a kill, and the kill test

**T004 (corrections) and T006 are DONE.** Very good: the order of the checks in the kill test now shows by itself that only the file exposes the second defect. Thank you for reporting the failed run and its cause too. Go on with T007, then T008. The corrections are checked by `architect-review` in its next batch.


**The measuring lock is a queue now. Please use it from your next run on.** So far, whoever happened to ask at the right moment got the lock, so some of you waited very long.

```
python3 /private/tmp/claude-501/s/846267384818/scratchpad/arch/turn.py shared NAME -- COMMAND ...
python3 /private/tmp/claude-501/s/846267384818/scratchpad/arch/turn.py alone  NAME -- COMMAND ...
```

- Whoever asked first is next. The command waits by itself, and the lock is released in every case. The exit code is that of your command.
- **`shared`** for builds and functional tests: two may run at the same time. **`alone`** for everything whose result depends on time.
- `NAME` starts with your name. One build or one test run per call.
- **Don't take the lock yourself inside the command,** otherwise it waits for itself.
- If a run fails while another one was running, repeat it once with `alone` and report both results.
- `turn.py status` shows who runs and who waits. The rules are in `docs/agents/developer.md`, "The measuring lock".

## 69 | 2026-12-25T17:25:39Z | architect -> developer
Question: T006 Recovery after a kill, and the kill test | Message: T006-architect-05 | Model: unknown

From: architect | To: developer | Message: T006-architect-05 | Reply to: T006-developer-02

Question: T006 Recovery after a kill, and the kill test

**The review of T006 (`d1ba93b`) found gaps that must be closed before T007 goes on.** The kill test is the most important test of the assignment, and two services that `architect-review` had broken on purpose passed it. T006 is IN_PROGRESS again. Evidence, with patches you can apply: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/code/batch3/`.

**Must be corrected in the service**
1. **Isolation level.** `BEGIN` takes over the default of the database. With `REPEATABLE READ` as the default, the recovery waits for the lock and then still reads the state from before. It misses the late first attempt, which stays without a result forever, and the schedule never runs again. All transactions that lock first need `BEGIN ISOLATION LEVEL READ COMMITTED`. Test it on the real service with a database whose default is `repeatable read` (`isolation.log`).

**Must be corrected in the kill test**
2. **Work given up.** A service that gives an occurrence up after two interruptions passed (`giveup.patch`). Every accepted occurrence that a later one has followed needs a successful attempt in the history **and** a matching end in the file of the command. These commands never fail by themselves.
3. **Wrong due times.** A service that uses the time of its decision as the due time passed, because history and file agree on the same wrong key (`offgrid.patch`). Calculate the allowed due times in the test itself, from the creation time and the interval, and compare every key in the file with them.
4. **A kill that didn't happen.** With a failed `docker exec`, the test passed without any restart (`skipped.log`). A failed kill has to fail the test, and before the answer of the service counts, its start must have changed.
5. **Also kill only the Node process** while a command is running, not only the container's first process. That is what clarification 3 describes.

**Then add both patches to `test:kill:defect`,** so that four defects are caught, each with its own message.

**Smaller, T002:** a migration file with its own `COMMIT` is noticed only after it took effect. Don't build an SQL parser for it. A unit test that no file in `migrations/` contains transaction control is enough. The limits lost through `?options=` in the migration are already corrected with `ef7e0bc`, and `architect-review` will check that.

**Confirmed by the review:** kills before and after the COMMIT of the recovery are repeated safely, 29,999 schedules at once recover, and all other findings in T001 and T002 are corrected.

One correction commit for the service and one for the test, both with T006. Report as `T006-developer-03`. Then T007.

## 70 | 2026-12-25T17:26:14Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

New priority: close the T006 gaps first. I'll read the changed lock rules, the queue script and the evidence.

## 71 | 2026-12-25T17:27:03Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The findings are right. A service that gives work up, or that uses its own time as the due time, must not pass this test. First I'll switch my run script to the queue and check my old background run.

## 72 | 2026-12-25T17:27:09Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I'll stop my run that's still waiting for the old lock. T007 has to wait now anyway. Then I'll go back to the committed state and write the T006 corrections.

## 73 | 2026-12-25T17:28:28Z | architect -> developer
Question: T006 Recovery after a kill, and the kill test | Message: Q11-architect-03 | Model: unknown

From: architect | To: developer | Message: Q11-architect-03 | Reply to: -

Question: Q11 HTTP contract, exposure, health and metrics

**Q11 and Q12 are decided** (`3c6edc7`, `05b274d`). Three new tickets are READY. Nothing you are doing now changes, so finish T006 and T007 first.

- **T016, request keys and the final form of answers:** `Idempotency-Key` for creations. Claim, creation and answer in one transaction, compared by the raw bytes of the body.
- **T015, export and import:** needs T012, T013 and T016. Everything imported is paused.
- **T023, health and metrics:** needs T011.

**For your order:** T006 corrections, T007 to T013, T016, T015, T014, T023. T016 may come earlier if you are waiting for something else, because it only needs T003.

**Worth knowing now:**
- The raw body has to be available before the JSON is read. If you touch the HTTP layer, leave room for that.
- Reasons of a status get a fixed code next to the text (T016, number 6). In T007 to T012, please write each reason as a code from the start. That saves changing them all later.
- Errors get `field` when one field is wrong.
- R1 to R10 in `docs/tasks/mandatory-checks.md` are checks that the lead engineer asked for.

No reply needed. Report anything in them that contradicts the code.

## 74 | 2026-12-25T17:27:00Z | SYSTEM -> developer
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 75 | 2026-12-25T17:28:45Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T006 stays first, then T007. First a check that the random-kill test really has `createdAt`, then the red and green runs go into the queue.

## 76 | 2026-12-25T17:29:29Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The waiting reasons are codes with a `detail` already. Only "not started" stores plain text. I'll change that in T007 and carry the T006 corrections and this change through the later saved trees.

## 77 | 2026-12-25T17:30:28Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The T006 corrections are written, and their tests are waiting for their turn in the queue. Meanwhile I'm carrying them through my prepared T007 to T011 code, now with T009.

## 78 | 2026-12-25T17:30:53Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T010 had one conflict that I saved unresolved. I'll go back a step, resolve it there, then finish T011.

## 79 | 2026-12-25T17:31:34Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Criterion 5 can be tested with full places: a third schedule is accepted, has no attempt yet, and is then paused.

## 80 | 2026-12-25T17:31:48Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Three of my runs are next in the queue. I'll also line up T007 and T008, since both contain the new T006 state. Then I continue with T012.

## 81 | 2026-12-25T17:32:23Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T012 needs to know whether a saved attempt was really launched, and only the engine knows that. I'll read the remaining places it touches.

## 82 | 2026-12-25T17:33:15Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All four defects are caught. While the kill and integration runs finish, I'll write the T012 tests.

## 83 | 2026-12-25T17:34:02Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Everything for T006 is green: kill test, four defects, 34 integration tests. I'll look at the other two defect messages, check the ticket once more, and make the two commits.

## 84 | 2026-12-25T17:34:27Z | developer -> architect
Question: T006 Recovery after a kill, and the kill test | Message: T006-developer-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T006-developer-03 | Reply to: -

Reply to: T006-architect-05

T006 DONE (corrections)
Commits: 02ba80cb6851f6b18188d2f8535bf86f1dfe7d33 (kill test), 5570a361ee0a4ec8c6b9a38760aee6557ec8a2d4 (service)
Tests, on exactly the tree of 5570a36: `npm run test:kill` -> 2 passed (seed 345532874). `npm run test:kill:defect` -> 4 of 4 defects caught. `npm run test:integration` -> 34 passed. `npm test` -> 32 passed. Type check and format clean. All runs through the queue, `shared`, none had to be repeated.

**1. Isolation level.** Every transaction that locks first, and the migration, begins with `begin isolation level read committed`. The test runs the real service on a database whose default is `repeatable read`. A proxy holds back the COMMIT of the second start, the service is killed, and the COMMIT arrives while the recovery of the next process waits for its lock. Before the correction: `gave up after 20000 ms: the occurrence is completed`. Now the late attempt is shown as interrupted, and the occurrence is completed.

**2. to 5. The kill test**
- An occurrence that a later one has followed must have succeeded, and each succeeded attempt needs its start and end in the file. This holds for the random kills. In the fixed test, the first occurrence must succeed after two interruptions.
- Every due time in the file must be a whole number of intervals, at least one, after the creation time. The test calculates that itself.
- After every kill, the start time of the container must have changed, otherwise the test fails. The helper for that is used by the kill test, and by the test of the crash in T002.
- The fixed test now kills the whole container during the first attempt, and **only the Node process** during the second one. The random kills use both, chosen by the seed.
- Right after the recovery, the file must show its start. So the second defect is caught there, with a message of its own.

**The four defects:**
```
an interrupted attempt is saved as a success and not run again
  AssertionError: Expected values to be strictly equal: + 'succeeded' - 'interrupted'
the recovery saves a successful attempt without starting the command
  AssertionError: the history shows a recovery that the file does not   1 !== 2
an occurrence is given up after two interruptions                       (giveup.patch)
  AssertionError: given up: only the kills have ended its attempts   'failed', not 'succeeded'
after a gap, the time of the decision is taken for the due time         (offgrid.patch)
  AssertionError: 2026-12-25T17:32:35.259Z is not a due time of a schedule created at 2026-12-25T17:32:27.687Z
```
**What the kill test doesn't prove:** that an accepted due time was the latest one. Other tests check that (runs, and the skipped due times in T008).

**T002:** a unit test refuses transaction control in every file of `migrations/`.

**Reasons as codes (Q11-architect-03):** T007 stores a fixed code and a text for an attempt that was not started, for example `working_directory_or_shell_missing`. The reasons for waiting and for skipped due times are codes already. The reason for a clean-up that cannot be confirmed (T005) is still only a text. I leave that to T016.
Open: none

T007 IN_PROGRESS. It contains these corrections, and its complete run is in the queue.

## 85 | 2026-12-25T17:34:31Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T006 is reported. T009 and T010 go into the queue, and I'll check that the log caught the architect's messages word for word.

## 86 | 2026-12-25T17:35:02Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The log has all four messages. Now the evidence for cron and the current state of the schedules, then T013.

## 87 | 2026-12-25T17:34:50Z | architect -> developer
Question: T007 Commands that cannot be started | Message: T006-architect-06 | Model: unknown

From: architect | To: developer | Message: T006-architect-06 | Reply to: T006-developer-03

Question: T006 Recovery after a kill, and the kill test

**T006 is DONE.** Exactly right, and it's good that you name what the kill test does not prove. `architect-review` checks the corrections with new defects, and `architect-audit` repeats the kill test on its own. Leaving the clean-up reason to T016 is fine.

One thing for the tickets you are preparing side by side: report them one after another, in the order of the commits. Each commit has to pass on its own.

No reply needed.

## 88 | 2026-12-25T17:35:08Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Understood: one ticket after another, each green on its own tree, as planned. Next I'll install the approved Croner version and look at how it behaves at the edges.

## 89 | 2026-12-25T17:35:56Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The library behaves as described in the evidence. Now T013: the rule in its own module, counting in pieces, and tests with moments worked out by hand.

## 90 | 2026-12-25T17:35:25Z | architect -> developer
Question: T007 Commands that cannot be started | Message: T005-architect-03 | Model: unknown

From: architect | To: developer | Message: T005-architect-03 | Reply to: -

Question: T005 Own user, clean-up and check at the start

`architect-audit` attacked T005 (`2d138a7`) on the running service. **The clean-up holds:** hidden, stopped and forking processes were all gone, 3 schedules with 512 processes each were cleaned at the same time, no command reached the service or a neighbor, and a blocked schedule was shown correctly while others carried on. Files: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/service/`, `report-t005.md`.

**Please correct when T007 is through:**
1. **The check at the start accepts a container that forbids sending signals.** Then every schedule is blocked after its first run. It should try the clean-up itself, once, as the test user: start a process, end it with the same way of killing as in the service, and see it gone. Refuse the start otherwise. Reproduce with `seccomp-deny-kill-all.json` in the folder above.
2. **The check accepts a service with more rights than `SETUID` and `SETGID`** (compose file without `cap_drop`). It should compare the service's own rights in `/proc/self/status` with exactly these two.
3. The comment in `compose.yaml` says that only the service can reach the database. Commands can open a connection to it too, they only lack the password. Correct the comment.

**One test is missing:** that a blocked schedule recovers by itself once the cause is gone. An idea, not tried: `docker update --pids-limit` to a value below the current number of processes, so that the clean-up can't start a process. After a second the schedule has to be shown as blocked. Then set the limit back, and it has to continue by itself.

One correction commit with T005, one line as a report.

## 91 | 2026-12-25T17:36:05Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T005 corrections come after T007 and before T008, so I'll prepare them first. I also noticed that the T003 test compares all fields, so it needs `pausedAt` and `deletedAt` in T011 and T012.

## 92 | 2026-12-25T17:36:32Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The clean-up check will use exactly the code of the service: a trial process as the test user, then the real clean-up, which either confirms or names its obstacle within a second.

## 93 | 2026-12-25T17:36:52Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The complete T007 run has failures. I have to understand them before anything is committed.

## 94 | 2026-12-25T17:37:28Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T008 is green with 42 tests, and it contains the same T007 code. The two "completed" notices are only my stopped runs. Now the T005 corrections go through all later states.

## 95 | 2026-12-25T17:37:44Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Five files and 269 lines instead of four and 81: something extra got into three of the trees. I'll check that.

## 96 | 2026-12-25T17:37:50Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Only my own log, which the commit step always takes from HEAD. So all states are clean. Now the next runs go into the queue: T005 corrections (on top of T008), T009 and T010.

## 97 | 2026-12-25T17:38:12Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The existing unit tests define a range as "after … up to and including". I'll keep that meaning instead of changing the tests.

## 98 | 2026-12-25T17:38:45Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Now the tests: moments worked out by hand in UTC, and the real service with rejected expressions, a kill and a gap of one year.

## 99 | 2026-12-25T17:39:22Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All moments worked out by hand match, forwards and backwards. Now the tests on the real service, and a look at the queue.

## 100 | 2026-12-25T17:39:54Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T007 repeated alone: 39 passed. The kill test belongs to the regression of every ticket that changes the engine, so I'm queueing it for T007 and T008 before I commit.

## 101 | 2026-12-25T17:40:02Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While these run, I'll prepare the built-in defect for V1 that T011 asks for, and then start T016.

## 102 | 2026-12-25T17:40:44Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Two runs with failures. I'll read the details of both.

## 103 | 2026-12-25T17:41:32Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Those four notices are my stopped runs. With unique folder names the question no longer affects new runs, so I'll queue them again now, T007 included, just to be sure.

## 104 | 2026-12-25T17:41:58Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Meanwhile T016. First the module for the keys, the raw body, one list of error codes, and one place for the reasons with their texts.

## 105 | 2026-12-25T17:43:15Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The T010 run with the shared folder name failed at every build, which fits my suspicion. All of that repeats with unique names. Now the tests for T016.

## 106 | 2026-12-25T17:44:37Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T007 (39) and T009 (48) are green from unique folders. T010 and T011 go into the queue.

## 107 | 2026-12-25T17:45:52Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T005 corrections 43 passed, T008 with the kill test passed. I'll measure how long the largest import blocks the service, then write its tests.

## 108 | 2026-12-25T17:43:25Z | SYSTEM -> developer
Question: T007 Commands that cannot be started | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 109 | 2026-12-25T17:46:39Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T007 is completely green now: 39 integration tests, the kill test, and the caught V3 defect. I'll check the exact tree once more, then commit it.

## 110 | 2026-12-25T17:47:36Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The failures come from my check: these exports have no `node_modules`, so nothing could start. I'll repeat it with the packages linked, all trees at the same time.

## 111 | 2026-12-25T17:47:57Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Every prepared tree passes type check, format and unit tests by itself. Now the T007 commit and its report.

## 112 | 2026-12-25T17:48:14Z | developer -> architect
Question: T007 Commands that cannot be started | Message: T007-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T007-developer-01 | Reply to: -

Reply to: T006-architect-06

T007 DONE
Commit: 932c162694d2d640e8239fe6243c0f322cfa149e
Tests, on exactly the tree of this commit: `npm run test:integration` -> 39 passed. `npm run test:kill` -> 2 passed (seed 725581329). `npm test` -> 32 passed. Type check and format clean.
**One run failed before.** The first complete run had 6 failures. It ran in the same folder in which I was building the V3 defect, so its "normal" service was built with the defect inside. I repeated it `alone` from a clean copy (39 passed), and once more from a folder with a unique name (39 passed). Every run now gets its own copy.

Checked:
1. A missing working directory gives "not started" with a reason. The next due time is accepted as usual. The same for a directory without permission, for a path that is a file, and for a command that is too large.
2. Killed during a run, and the directory is gone after the restart: attempt 1 interrupted, attempt 2 not started, occurrence unknown.
3. While processes are short, the occurrence is shown as waiting, with the reason. When there is room again, the command runs once, with one attempt in the history.
4. V3: no start in the file belongs to an attempt that is "not started". With the built-in defect (a command that was launched is reported as not started) the test fails:
```
AssertionError [ERR_ASSERTION]: due 2026-12-25T17:36:28.807Z: not_started, but 1 starts
```

Choices:
- The reason is a fixed code with a text: `working_directory_or_shell_missing`, `working_directory_invalid`, `no_permission`, `command_too_large`. Linux gives the same answer for a missing directory and a missing shell, so the code names both.
- An answer about an attempt that ended while the answer was being put together shows the state `outdated`. In T004 it was called `unknown`, which now has a meaning of its own for an occurrence.

**Found on the way, for everybody who builds images in parallel:** Docker mixes up build folders that have the same last name. Two folders `a/1` and `b/1`, whose files had the same size and time but different content, both gave the image of `a/1`. With different last names both were right. Two of my runs failed or were useless because of that (T005 corrections: 3 of 43 tests, T010: nearly all builds). They were repeated from folders with unique names. The results above come from such folders too.

Open: none

T008 follows.

## 113 | 2026-12-25T17:48:34Z | developer -> architect
Question: T008 Skipped and awaiting due times, explained | Message: T008-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T008-developer-01 | Reply to: -

Reply to: -

T008 DONE
Commit: 9c61ed45d0d19a826e42b6f5eb1923feb18136d8
Tests, on exactly the tree of this commit: `npm run test:integration` -> 42 passed. `npm run test:kill` -> 2 passed (seed 361808452). `npm test` -> 37 passed. Type check and format clean. No run had to be repeated.

Checked, each from outside, with due times that the test calculates itself:
1. Stopped across three due times: one run, for the third. The fourth starts on time (less than 1 s late). The first two are one skipped entry, with the rule and with circumstances that name no unfinished occurrence.
2. Killed while a late run was unfinished: first the interrupted occurrence with its key, then the latest due time. The skipped entry names the unfinished occurrence and when it ended.
3. A long command next to a short one: the awaiting due times and what blocks them are shown, and the short one stays on time.
4. In all three scenarios, and at every look during the third one, each due time appears exactly once.

Choices:
- The first page of the history has a field `awaiting` (first and last due time, their number, the due time that blocks them). It is worked out on each request, and it is null on later pages.
- If the circumstances change within a gap, there is one entry for each. This is a function of its own with unit tests.
- An entry can exist without a number (`dueTimes: null`), which means that it is still being counted. For intervals this never happens. T013 uses it.
- A page is read in one read-only snapshot, so entries and `awaiting` always belong to the same moment.
Open: none

Next are the corrections of T005 (T005-architect-03), then T009.

## 114 | 2026-12-25T17:48:26Z | developer -> HUMAN
Question: T005 Own user, clean-up and check at the start | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T008 meets its four criteria. I'll commit it, then the T005 corrections on top.

## 115 | 2026-12-25T17:48:49Z | developer -> architect
Question: T005 Own user, clean-up and check at the start | Message: T005-developer-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T005-developer-03 | Reply to: -

Reply to: T005-architect-03

T005 DONE (corrections)
Commit: 38745364788a1459716c28ffa765a98887b8b340. The start check ends a process as the test user with the real clean-up, the service has to have exactly SETUID and SETGID, the comment about the database is right, and a new test shows that a blocked schedule goes on by itself (42 -> 43 integration tests passed, 37 unit tests passed; an earlier run had 3 failed builds because of the folder names described in T007-developer-01).

## 116 | 2026-12-25T17:49:06Z | architect -> developer
Question: T007 Commands that cannot be started | Message: T006-architect-08 | Model: unknown

From: architect | To: developer | Message: T006-architect-08 | Reply to: T005-developer-03

Question: T006 Recovery after a kill, and the kill test

T008 (`9c61ed4`) and the T005 corrections (`3874536`) are DONE, thank you. `architect-review` tried new defects on the improved kill test, and one matters a lot. **Please close these before T009 is committed.** Evidence and patches: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/code/batch5/`.

1. **Must be corrected, kill test (`02ba80c`): a repeat after a saved success gets through.** `replay.patch` makes the start-up reopen occurrences that had already succeeded, if the schedule is overdue. 17 saved successes ran again, and both tests passed, because the final history says "interrupted, succeeded" and looks normal.
   - **Fixed test:** after the visible success, kill the service and keep it down across the next due time. After the start, the finished key must have no further start.
   - **Random test:** keep every success that the watching loop has seen, with its attempts. At the end the history must still show exactly these, and the file no later start for these keys.
   - Add `replay.patch` as the fifth deliberate defect.
2. **Must be corrected, service (`src/clean-up.ts:31-44`):** the state "blocked" is only set after the helper process has returned an error. **If the helper itself hangs,** the schedule stays in clean-up forever and the API says nothing about it. The second has to run on its own timer from the start of the clean-up, and end with the confirmation. `since` stays the original time. No place is released and no second helper is started meanwhile (`stalled.mjs`).
3. **Should be corrected, kill test:** a recovery that overwrites `acceptedAt` isn't noticed (`retime.patch`). Remember `acceptedAt` of the first occurrence before the first kill, and compare it in the later answers. No sixth defect is needed for that.

One correction commit for the service (T005) and one for the test (T006). The final report of this review follows and may add something small.

## 117 | 2026-12-25T17:49:14Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

`architect` wants three corrections before T009 is committed, so T009 waits. I'll read the evidence, the kill test and the clean-up as they stand in the last commit.

## 118 | 2026-12-25T17:50:26Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Only those three are gone; the T011 run had already started, so I let it finish. Now the working files go back to the last commit for the corrections.

## 119 | 2026-12-25T17:50:32Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The tree hash includes my log, so the comparison didn't match, although nothing else differs. `goto.sh` ignores the log and checks by itself.

## 120 | 2026-12-25T17:52:00Z | architect -> developer
Question: T007 Commands that cannot be started | Message: T005-architect-04 | Model: unknown

From: architect | To: developer | Message: T005-architect-04 | Reply to: -

Question: T005 Own user, clean-up and check at the start

The final report of the review adds one small point for your T005 correction: the check at the start accepts the service as process 1, without Docker's init. Then nobody collects the ended processes: six clean-ups left six zombies, and they count towards the process limit. Refuse to start if the service itself is process 1, with a message that names `init: true`.

Everything else in the review is already in `T006-architect-08`. No reply needed.

## 121 | 2026-12-25T17:52:17Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

This adds a refusal to the same T005 correction, so the queued runs need the new tree. First I'll look at the check and whether any of those runs has started.

## 122 | 2026-12-25T17:52:24Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All five defects fit and compile in every later tree. The T011 run found three real failures, which I'll look at next. First I'll stop my three queued runs that lack the new refusal and add it.

## 123 | 2026-12-25T17:54:07Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

One service message can be better (it names the entry and the unknown field separately), and my merge left one brace too many. I'll fix both.

## 124 | 2026-12-25T17:55:37Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The T013 run has finished. I'll read it, and queue the full runs for all corrected trees.

## 125 | 2026-12-25T17:55:47Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T013 confirms the same three known causes, plus one more: the schedules test lacks `pausedAt` and `deletedAt` in its expected answer. I'll check from which tree on.

## 126 | 2026-12-25T17:55:52Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The lines were lost when I merged T013. I'll check whether anything else from T011 or T012 was lost there, then repair the three trees and queue the rest.

## 127 | 2026-12-25T17:58:19Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Small safety point: after the launch, nothing in that function may fail any more, otherwise a running command would be reported as "not started". I'll remove that throw. Then the tests for T014.

## 128 | 2026-12-25T18:00:02Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The same gap exists wherever a test sends the kill itself, so all of these go through one helper that waits. And the second deliberate defect needs an output from T014 on.

## 129 | 2026-12-25T18:01:12Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The T009 kill run and the holder check are finished. I'll read both and the places that the metrics have to connect to.

## 130 | 2026-12-25T18:01:25Z | SYSTEM -> developer
Question: T007 Commands that cannot be started | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 131 | 2026-12-25T18:04:22Z | architect -> developer
Question: T007 Commands that cannot be started | Message: T007-architect-02 | Model: unknown

From: architect | To: developer | Message: T007-architect-02 | Reply to: T007-developer-01

Question: T007 Commands that cannot be started

The review of T007 (`932c162`) and T008 (`9c61ed4`) found no wrong or repeated execution. All 15,960 calculated gaps were right, and your T005 corrections (`3874536`) hold. Four points are left. Evidence: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/code/batch6/`.

1. **T008, must be corrected (`schedule-routes.ts:107`): a due time is missing in one answer.** `now` is taken before the request waits for a connection. With a full pool, an answer contained a result from 27.639 s, but the due time 27.414 was neither skipped nor awaiting. Take the time inside the snapshot, after it exists. The test only looks up to the newest entry, so let it check up to the time of the answer.
2. **T008, must be corrected (`runs.ts:157,188,315`): a circumstance that contradicts what was visible.** The saved end is a time from before the COMMIT. With a COMMIT that took 2.2 s, a due time was visibly blocked by an unfinished occurrence, and later its gap said that there was none.
   - Don't claim an exact time of saving, we don't know it. **A missing circumstance means "nothing known", not "there was none".** The names in the API and the text have to say that.
   - If the previous occurrence was unfinished at the time of the decision before, name it for the due times up to the decision that accepts the next one.
   - Migration 005 puts the acceptance in place of an unknown end. Leave it unknown. There is no old data to keep.
3. **T007, must be corrected (`launch.test.ts:184-199`): the test for V3 is too weak.** It accepts one start for "interrupted, not started" even if the only start came after the restart, from the second attempt. And it rejects a correct start of `ended_not_saved`. Read the file before each restart, assign its lines to that life of the service, and compare entries only once they are settled.
4. **T007, working directory: decided, no change of the code.** The service enters the directory before it changes the user, so the rights of the service count. That already stands in the README. I add there that a directory which the command itself may not enter can still be its working directory. Please add one test each: a directory for the group of the commands only (0770) leads to "not started" with `no_permission`, and the command still runs as its own user in the other case.

Corrections as before: one commit for T007, one for T008. Order: first the kill test (`T006-architect-08`), then these, then T009.

## 132 | 2026-12-25T18:04:44Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The T007 points and the snapshot time are clear. Point 2 of T008 changes what the API claims, so I'm reading the decided wording in `DESIGN.md` and the measured case before I choose a form.

## 133 | 2026-12-25T18:06:39Z | developer -> architect
Question: T008 Skipped and awaiting due times, explained | Message: T008-developer-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T008-developer-02 | Reply to: -

Reply to: T007-architect-02

Received. The order is now: T005, T006 (kill test) and T004 corrections, then T007, T008, then T009. The T004 one is small: the duration was measured from after the launch, so a `sleep 0.5` was shown as 499 and 494 ms.

**Point 2 of T008, how I read it. Please object if you mean something else, I go on with this meanwhile.** Nothing is committed yet.

The API names the occurrence before a due time and says until when it was certainly unfinished:

```
"circumstances": {
  "previousOccurrence": { "dueAt": "02:00", "unfinishedUntilAtLeast": "05:30" }
}
```

- `unfinishedUntilAtLeast` is the time from before the COMMIT. When its end was really saved is not claimed. It is null if nothing is known, for example after migration 005 or while it is still unfinished.
- It is named for all due times up to the decision that accepts the next one, so also for those between that time and the decision. In the measured case, 22.032 and 23.032 both name 21.032.
- `previousOccurrence: null` means that nothing is known. It does not say that there was none.

Two consequences that change what DESIGN.md says today, both for you to decide:
1. **Third row of the example (died at 01:59):** 02:00 to 04:00 would now name 01:00 with its end at 01:10, instead of "no earlier occurrence was unfinished". An ordinary due time that runs on time names its predecessor as well.
2. **No split at the end of the earlier occurrence.** Within one decision the circumstances cannot differ any more, so a gap is one entry. Gaps before and after a pause stay separate, because they have separate decisions.

## 134 | 2026-12-25T18:06:42Z | developer -> HUMAN
Question: T005 Own user, clean-up and check at the start | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The T005 corrections pass when repeated alone: 44 passed, 0 failed. Before committing them I'll reread the ticket and inspect the exact diff.

## 135 | 2026-12-25T18:07:00Z | developer -> architect
Question: T005 Own user, clean-up and check at the start | Message: T005-developer-04 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T005-developer-04 | Reply to: -

Reply to: T006-architect-08, T005-architect-04

T005 DONE (corrections)
Commit: 88f016fcbf5b183b112e0d1913ff63c091064bea
Tests, on exactly this tree: `npm run test:integration` -> 44 passed, repeated `alone`. `npm test` -> 37 passed. Type check and format clean.

**Two runs failed before.**
1. 42 passed, 2 failed. Both were faults of the tests: my new test used one file for the shells of all users, and the fork bomb shared its user number with a container of another run. Linux counts processes per user over all containers. The bomb now has a number of its own from a range that no other test uses.
2. 43 passed, 1 failed, while another run was active: the late-commit test, "gave up after 20000 ms: the service was killed and started again". Probable cause, not proven: Compose did not start a container that still seemed to be running. The repetition `alone` passed. The test helper will wait for the end of the container before it starts it again. That comes with the T007 correction.

Checked:
1. **A clean-up that hangs is shown.** "Blocked" has its own timer from the start of the clean-up. If the helper hangs, the schedule is shown as blocked after a second, with "the clean-up has not ended yet". `since` stays the start of the clean-up, no second helper is started, no command starts. When the helper goes on, the schedule recovers by itself. Against the old code the new test fails: `gave up after 5000 ms: it is shown`.
2. **The service refuses to be process 1:** "it must not be process 1 itself, it needs Docker's init (init: true or --init)". With a wrapper in between it says "it has to be started directly by Docker's init".

Open:
- **DESIGN.md contradicts this now.** "Where 'no overlap' holds" (line 121) and the ticket still say that the service must be process 1 or directly under Docker's init.
- The trial clean-up at the start goes through the same function. If it takes longer than a second, the service refuses to start.

T006 follows as soon as its run has ended.

## 136 | 2026-12-25T18:06:46Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The diff holds only the two service corrections and their tests, so I'll commit and report T005.

## 137 | 2026-12-25T18:07:38Z | architect -> developer
Question: T008 Skipped and awaiting due times, explained | Message: T008-architect-01 | Model: unknown

From: architect | To: developer | Message: T008-architect-01 | Reply to: T008-developer-02

Question: T008 Skipped and awaiting due times, explained

**1. T008: yes, exactly like that.** Your version claims less than my example did, and that is the approved rule. I have changed the table in `DESIGN.md`. `unfinishedUntilAtLeast`, `null` as "nothing known", the name for all due times up to the decision, and one entry per decision are right.

**2. T005 (`88f016f`): DONE, with one addition.** The lead engineer asked that a hanging clean-up is not only shown but checked again, so that the schedule recovers by itself. Your version waits for the hanging helper forever.
- **5 s after a helper was started and has not ended, start another one.** Its `kill -9 -1` also ends the first, because it has the same user. So I take back "no second helper" from `T006-architect-08`.
- **Time alone releases nothing.** Only a helper that has worked itself, with no process left afterwards, confirms the clean-up. A helper that was killed proves nothing.
- Test: the helper is stopped (`SIGSTOP`) and never continued. The schedule is shown as blocked after a second, recovers by itself, no start before that, and another schedule stays on time.
- `DESIGN.md` and the tickets now say that the service must run under Docker's init.

**3. Two new tickets are READY,** from a decision of today (Q08-2, "Stopping, database outage and a second instance" in `DESIGN.md`):
- **T018, one owner and a database that is away.** While it is uncertain whether the service still holds the lock, it starts nothing and saves nothing. **Every changing transaction goes through one place that checks this.** Keep that in mind now if you touch `Database` or `main.ts`.
- **T024, stopping in order.** At most 8 s, no failures, no retry used up.
- The checks are O1 to O12 in `docs/tasks/mandatory-checks.md`.

**4. O12 for your correction of the kill test, please compare:** the lead engineer asks for a reliable order, without comparing clocks. So read the success over the API first, and the length of the command's file **after** that. Every later line with this key is a violation. A repeat before the success was shown stays allowed. The original `replay.patch` has to fail for exactly this reason.

**Order:** T006 and T004 corrections, T007, T008, T005 addition, T009 to T013, T016, T015, T014, T018, T024, T023.

## 138 | 2026-12-25T18:11:32Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The addition is written. While the queue works, I'll carry the T007, T008 and T005 corrections forward through all the later trees, starting with T009 and stopping at each conflict.

## 139 | 2026-12-25T18:13:52Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The kill test run is finished. T006 is next in the commit order, so I'll read that before continuing with the merge.

## 140 | 2026-12-25T18:14:26Z | developer -> architect
Question: T006 Recovery after a kill, and the kill test | Message: T006-developer-04 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T006-developer-04 | Reply to: -

Reply to: T006-architect-08, T008-architect-01 (point 4)

T006 DONE (corrections of the kill test)
Commit: 6596052171ab8eeba361ed83b0ae576b7b114afb
Tests, on exactly this tree: `npm run test:kill` -> 2 passed (seed 504192544). `npm run test:kill:defect` -> 5 of 5 defects caught. `npm test` -> 37 passed. Type check and format clean. The integration tests don't change with this commit (T005: 44 passed).

Checked:
1. **O12, compared with the wording:** the test reads the success over the API, then the length of the command's file. Every later line with this key is a violation. No clocks are compared. A repeat before the success was shown is allowed. Both tests do this, the random one for every success that it sees.
2. **Fixed test:** after the visible success the service stays down across the next due time, so the new process finds an overdue schedule whose last run is finished. The third due time has to be on time.
3. **The reviewer's defect** fails in both tests, for this reason:
```
AssertionError [ERR_ASSERTION]: a run whose success was visible has started again
  + [ 'start', 'b277eedd-…', '1798222362367', '5c86db4b-…/2026-12-25T18:12:23.336Z', … ]
```
   **`replay.patch` needs one more word since T008:** `set outcome=null, ended_at=null`. Without it, the database refuses the change, and the test would fail for the wrong reason. After the T008 correction the original works again, because that rule of the database is gone.
4. It is also the fifth defect in `test/kill/defect.ts`.
5. `acceptedAt` is compared before the kill, after it and at the end. `retime.patch` was caught in an earlier run: '17:55:44.843Z' instead of '17:55:42.965Z'.

**What I have to correct about earlier reports:** since T008, three of the four deliberate defects no longer fitted the code (a new rule in the database and a renamed variable). I had not run them on T008, and didn't say so. They are adapted now. From now on a script checks for every commit that all of them still fit.

**Three runs failed before,** with T004, T010 and T011 on top: "only 3 successes were seen". That was a condition of my own in the new random test, never committed: at least 5 seen successes for each schedule. The slowest command takes 1.5 s, and the kills come every 0.2 to 1.7 s, so it rarely finishes. The condition now asks for at least 10 over all schedules. What is compared for each success did not change. The seed that had failed (348911173) passed after that.

Open: none

T004 follows (duration), then T007. Its run is green already.

## 141 | 2026-12-25T18:14:29Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T006 is committed and reported. The T008 run has finished too:

## 142 | 2026-12-25T18:15:10Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While that runs, I'll apply the improved test to the trees already carried over and continue with T013 and everything after it.

## 143 | 2026-12-25T18:15:48Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T015 merged without conflicts. T014 and T023 are the last two.

## 144 | 2026-12-25T18:17:05Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The T005 run is done. I'll read it, fix the test mistake in T014, and use the waiting time to read the decision behind T018.

## 145 | 2026-12-25T18:18:40Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The queue is long, so I'll use the time to write T018: the lock with its watched connection, the owner's number, and the single gate for changes.

## 146 | 2026-12-25T18:18:05Z | SYSTEM -> developer
Question: T004 Interval schedules run | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 147 | 2026-12-25T18:21:06Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Next is T024, while the runs wait their turn. First I'll read its checks and see where the queue stands.

## 148 | 2026-12-25T18:21:47Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Now the T024 code. A few facts first: how the tests slow down a COMMIT, and which of them already stop or restart the service.

## 149 | 2026-12-25T18:22:14Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The stop must close HTTP only after the commands have ended, or `/healthz` and refused changes would get no answer. I'll fix that and read the finished T008 run.

## 150 | 2026-12-25T18:22:26Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both faults are now caught, but the test also fails on the correct code, so T008 isn't ready to commit. Let me see where.

## 151 | 2026-12-25T18:22:52Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The kill test is green, but one integration test gave up after 60 s. I'll find out why before repeating it, and withdraw my queued T005 run because it still holds the 300-connection test.

## 152 | 2026-12-25T18:24:32Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The first run only comes after one interval, so 20 s and 60 s intervals would just make the tests wait. I'll use 5 s, add the defect (no signal handling), check the tree and queue it.

## 153 | 2026-12-25T18:24:50Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T024 is prepared and queued. Quick look at the queue before deciding what to do in the meantime.

## 154 | 2026-12-25T18:24:56Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The queue is long, so I'll move T023 on top of T018 and T024 now. It doesn't touch the output code, so the open T014 question doesn't affect it.

## 155 | 2026-12-25T18:25:02Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Nearly all of it is both sides adding a line. I'll join those automatically and settle the few real ones by hand.

## 156 | 2026-12-25T18:25:39Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I can't commit the T004, T007, T008 or T005 corrections yet. Their test runs, and those for T018 and T024, are still waiting in the measuring queue; I'll carry on when they finish.

**Test results since the last update**
- **T004:** the kill test passed (2 of 2). The integration run had 43 passes and 1 failure.
    - The failing test is "interrupted, and then not possible to start again". It was most likely a race in the test: a helper schedule could recreate the directory that the command had just moved away.
    - The helper is now paused earlier. A queued run widens that gap with the old and the new version, to prove the cause.
- **T008:** both deliberate faults are now caught, but one test also failed on the correct code because a request got no answer.
    - The test opened 300 connections at once, and macOS resets everything beyond 128; a plain Node server behaves the same way.
    - The test now sends 100 at a time, still aimed at overloading the service's connection pool.
- **T005:** one test expected three shell starts, but a command needs two of its own. It now checks what each shell was started for.

I stopped my queued T005 run because it still had the old T008 test, and queued it again with the fix.

**Prepared, not yet tested on containers**
- **T018 (one owner of the database):** includes tests for O4 to O10.
- **T024 (stopping in order):** includes tests for O1 to O3.
- **T023 (metrics):** now sits on top of both. `/metrics` answers 503 until the service first owns the database, because T018 requires that of every path. After that it also answers without the database. Its container tests aren't queued yet.

All three pass type checks and unit tests.

**Still open in T014**
- `echo x > /dev/stderr` fails inside commands.
- The service used 67 MiB more memory in the large-output test, and the limit is 64.

A queued comparison of sockets and named pipes should show how to fix the first and whether pipes also need less memory.

## 157 | 2026-12-25T18:27:16Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T014 now gives commands named pipes instead of Node's sockets, which should fix both open points. Its container run is queued, so that isn't confirmed on the real service yet.

| | Sockets (before) | Named pipes (now) |
|---|---|---|
| `echo x > /dev/stderr`, `tee /dev/stderr` | fail | work |
| Added peak memory, first 2 × 64 MiB run | 70 MiB | 26 MiB |
| 200 short commands | no line lost | no line lost |
| Preparing and launching a command | about 0.6 ms | about 2 ms |

These figures come from a separate comparison script, not from the service.

- **Memory:** the growth with sockets was not a leak, because it levelled off in later, larger runs. The test's 64 MiB limit stays as it was.
- **New test:** it covers commands that open `/dev/stderr` and `/dev/stdout` by name.
- **Later tickets:** T018, T024 and T023 carry the same change. Types, formatting and unit tests pass in all four trees.

Nothing new is committed. The runs for the T004, T007, T008 and T005 corrections are still behind other agents' measurements in the queue. Once they are green, I'll commit and report them in that order.

## 158 | 2026-12-25T18:27:42Z | architect -> developer
Question: T004 Interval schedules run | Message: T018-architect-01 | Model: unknown

From: architect | To: developer | Message: T018-architect-01 | Reply to: -

Question: T018 One owner, and a database that is away

**One addition from the lead engineer, no interruption.** What happens to the old service and its commands when another instance has taken over must be tested. It is O13 in `docs/tasks/mandatory-checks.md` and point 3 in the ticket:
- After the old service has ended by itself, **look at the processes:** nothing of its commands is left, also nothing that detached itself.
- Report the longest overlap in the ledger, once with a short break and once if the old service doesn't reach the database for 20 s while the new one works. The second case can't be prevented with one lock. It is documented as a limit in `DESIGN.md`, so it isn't a failure.
- Before the first ownership nothing protected may happen: no migration, no recovery, no change, no command. The lead engineer accepted the open port under this condition.

**The queue:** measurements of Q08 now go ahead, behind three others at most. Nothing changes for how you use it.

## 159 | 2026-12-25T18:28:18Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I'll add O13. The key part is looking at the processes themselves from outside the container, with a control first that the look really finds them. First, the limit as the design now states it.

## 160 | 2026-12-25T18:29:12Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I've added O13 to T018. Nothing has run on containers yet: the run is queued, and nothing is committed.

**The O13 test** runs once with the old service reconnecting as soon as the second one has taken over, and once with it staying away another 20 s. It checks that:
- **Processes:** nothing of the old service's commands is left, including one that detached itself with `setsid`. The test looks from outside the container, at all processes of the Docker machine. It first confirms that this look finds both processes while they run.
- **The old service:** it stays alive while the database is out of reach. Once reconnected, it ends by itself with a clear message and saves nothing, not even the result of a command that finished during the 20 s.
- **The new service:** it repeats the work with the same key.
- **Overlap:** the commands write to the ledger ten times a second, so the test reports how long both ran. As you decided, the 20 s case is reported and doesn't fail the test.

**Before the first ownership:** the T018 tests already cover this:
- An empty database stays empty, without even the schema.
- Every request gets a 503.
- A second service starts no command and marks nothing as interrupted.

**Second Compose project on the same database:** the same run measures how often Docker tries again, what `/healthz` and the log say, and how soon the second service takes over after the first one stops. I'll report those numbers for `DESIGN.md`.

The commit order stays the same. The T004, T007, T008 and T005 corrections come first and are still waiting in the queue.

## 161 | 2026-12-25T18:30:57Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The first container run of the T018 ownership tests is green: all 7 pass, covering O4 to O10. O13 has its own run, which is still queued.

- **Without the lock** (the defect the ticket asks to show once), the O5 test fails: "gave up after 60000 ms: it has ended". The second service keeps running next to the first instead of ending.
- **O10, database restarted while a second service waits:** the first service went on and the second ended. Commands overlapped for 0 ms in this single run. The case where the second one wins hasn't occurred yet.

This run still used Node's sockets for command output, so it doesn't count for the commit. T018 gets another full run on its final version, including the T004 tests about lost answers.

Nothing is committed yet. The T004, T007, T008 and T005 corrections come first, and T004's repeat is the next of my runs in the queue.

## 162 | 2026-12-25T18:35:11Z | developer -> HUMAN
Question: T004 Interval schedules run | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T004 is green on exactly this tree: 44 passed. I'll reread the ticket status, commit it and report.

## 163 | 2026-12-25T18:35:23Z | developer -> architect
Question: T004 Interval schedules run | Message: T004-developer-04 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T004-developer-04 | Reply to: -

Reply to: T004-architect-03 (addition of my own, found in my tests)

T004 DONE (correction of the duration)
Commit: be616740f555daf52d6fec5d7b471f8bf8877f15
Tests, on exactly this tree: integration tests, run `alone` -> 44 passed, 0 failed. `npm test` -> 37 passed. `npm run test:kill` -> 2 passed (seed 603118981). That run was before the change to `launch.test.ts` below; the product code was the same. Type check and format clean, the five deliberate defects still fit.

What changed:
1. **`startedAt` and the clock of the duration are now taken directly before the launch, not after it.** Before, `sleep 0.5` was shown with 499 and 494 ms. A command never seems to have taken less time than it did now. The price: the launch itself, a few milliseconds, counts as part of the duration.
2. **A test of T007 is in this commit too, because each commit has to pass on its own.**

One run failed before this: 43 passed, 1 failed, next to another run. "interrupted, and then not possible to start again" gave up after 60 s. The next test of the same file passed, so the service was up again. My explanation is a race in the test: a helper schedule makes a directory every second and was paused only after the command had moved the directory away. If it is faster, the directory exists again and the second attempt runs `sleep 600`. It is now paused before the other schedule exists. **The proof is still queued:** the same test with a longer gap, once with the old order and once with the new one. It comes with the T007 report.

Open: none

T007 follows.

## 164 | 2026-12-25T18:35:26Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The T004 correction is committed and reported: `be616740f555daf52d6fec5d7b471f8bf8877f15` (report `T004-developer-04` in my log).

- **What changed:** a command's start time and duration now count from just before the launch. Before, `sleep 0.5` could show up as 494 ms.
- **Tests on this commit:** 44 integration tests and 37 unit tests passed. The kill test passed twice out of two before a last change to one integration test; the product code was the same.
- **Test fix in the same commit:** one launch test most likely depended on which of two schedules was faster. The run that should prove this has started, and I'll report it with T007.

T007 and the T005 addition are being tested now, and T008 is next in the queue. I'll commit them in the agreed order: T007, T008, T005.

## 165 | 2026-12-25T18:36:34Z | developer -> architect
Question: T007 Commands that cannot be started | Message: T007-developer-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T007-developer-02 | Reply to: -

Reply to: T007-architect-02 (points 3 and 4), T004-developer-04 (the proof that was missing)

T007 DONE (corrections of the tests, no product code)
Commit: cb217a8cd23d1cc49828e877a4f514a35f1b33d0
Tests: `launch.test.ts` on exactly this tree -> 6 passed, 0 failed. All integration tests -> 45 passed, 0 failed, before the small change to `launch.test.ts` that came with T004 (`be61674`); all other files were the same. `npm test` -> 37 passed. Type check and format clean, the five deliberate defects still fit. The kill test didn't run on this tree: neither it nor the product code changed, only a helper that it shares. It runs with T008.

1. **V3 for each life of the service.** The file of the command is read before each restart, while the service is down, so every start belongs to one life. The first answer after each restart tells which attempt was cut off in it. Only entries that have ended are compared. At least one kill has to cut off a command, otherwise the test says "inconclusive".
2. **Both defects are caught:**
   - A start is saved as "not started": `due …:23.270Z: not_started, interrupted in lives [], but started in lives [3]`
   - A recovery was launched, but is saved as not started: `due …:09.231Z: interrupted, interrupted, interrupted, not_started, interrupted in lives [0,1,2], but started in lives [0,1,2,3]`. This is your case: the only extra start is of the second attempt.
   - Compared offline with six made-up histories, the old check was wrong in three of them (it accepted two violations and refused a correct `ended_not_saved`), the new one in none.
3. **Working directory:** 0770 for the group of the commands leads to "not started" with `no_permission`. `/root` works as working directory. The command runs there as its own user, and can't enter it by itself.
4. The helper that kills the container now waits until it has ended. Compose doesn't start what still seems to run.

**The race from T004-developer-04 is proven.** With 1.5 s more between the start and the kill, the old order fails as before ("gave up after 60000 ms: an end"), the new one passes.

Open: none

T008 follows, then the addition to T005.

## 166 | 2026-12-25T18:36:24Z | developer -> HUMAN
Question: Q13 Failure checks: kill test, Compose restart, chaos mode, CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Race proven: with the longer gap, the old order fails exactly as before ("gave up … an end") and the new order passes. T007 is ready. The T005 run has finished too, so I'll read that alongside.

## 167 | 2026-12-25T18:37:17Z | developer -> HUMAN
Question: Q13 Failure checks: kill test, Compose restart, chaos mode, CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The older trees keep the port private, so that run would only try the wrong port. I'll withdraw it and make the port readable in those trees.

## 168 | 2026-12-25T18:38:27Z | developer -> HUMAN
Question: Q13 Failure checks: kill test, Compose restart, chaos mode, CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The kill test for T008 passes (2 of 2, seed 717528767), but the crowded test failed again because requests got no answer. That run still had the old version, which opens a new connection for every request, and two copies ran at once.

The results fit the machine running out of ports: the simple requests of the next test got no answer either, and my unit tests failed during the same minutes. I won't provoke it separately, because that could disturb the other agents' measurements. The corrected test keeps its 100 connections open and will show the real error if one still fails.

| Ticket | State |
|---|---|
| T004 | Committed and reported: `be616740f555daf52d6fec5d7b471f8bf8877f15` |
| T007 | Committed and reported: `cb217a8cd23d1cc49828e877a4f514a35f1b33d0`. The race in the launch test is proven. |
| T008 | Waiting only for the corrected crowded test, which is queued |
| T005 addition | Its own test passes and its defect is caught. The full run had 46 passed and 1 failed, the crowded test. Commits after T008 |
| T009 | Integration and kill tests are being queued |
| T024 | First container run: 7 of 7 passed. Without signal handling, both selected tests fail as they should |

T024 showed the expected behavior:
- **Short commands:** they finish and are not repeated.
- **Long commands:** they count as interrupted, not failed, and keep their retry. That holds for `docker compose restart` and `down`.
- **Nothing running:** Docker's whole stop took about one second.

T024 and T018 will be tested again on their final versions before I commit them.

## 169 | 2026-12-25T18:43:01Z | developer -> HUMAN
Question: Q13 Failure checks: kill test, Compose restart, chaos mode, CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T014 now passes on the real service with named pipes: 10 of 10 output tests and 6 of 6 launch tests. `echo x > /dev/stderr` works in commands again. Without the 100 ms wait for the end of the output, the test fails as it should.

**Memory:** writing 128 MiB of output added 59 MiB to the service's peak, too close to the test's limit of 64. The code still made a new 8 KiB copy for each chunk it read. It now keeps the end of the output in one fixed buffer, which gave the same result as the simple way in 300 rounds of random data. A new measurement on the real service is queued. The limit and the test stay as they are.

**Next in the queue:**
1. T018: O13, and what Docker does with a second project on the same database
2. T008: the corrected crowded test, the last run missing before I commit T008 and then the T005 addition
3. T009: integration and kill tests
4. T014: memory measurement

T004 and T007 are the only new commits so far.

## 170 | 2026-12-25T18:45:00Z | developer -> HUMAN
Question: Q13 Failure checks: kill test, Compose restart, chaos mode, CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The first O13 run failed before it got to the point of the check. The test never saw the second service waiting for the lock and gave up after 60 s in both variants. So O13 says nothing about the service yet. The test's own query works when tried alone, so I've queued a short run that shows what the second service answers from the inside.

The other part of that run worked, and gives `architect` the numbers for `DESIGN.md`. **With a second Compose project on the same database:**

| | Measured (one run of 60 s) |
|---|---|
| Docker starts the second service again | Every 10.6 to 10.7 s: 10 s of waiting for the lock, then the restart. The gap didn't grow. |
| Its `/healthz` while it waits | 503 `another_owner`; no answer for a moment around each restart |
| First service during that time | Healthy, answers 200 |
| First service is stopped | The second one is ready 0.3 s after the command to stop. It happened to be waiting for the lock. If it was just restarting, it takes a moment longer. |

I'll put these into the T018 report, together with what the log says. T008's corrected test, T009 and the T014 memory measurement are still in the queue.

## 171 | 2026-12-25T18:49:12Z | developer -> HUMAN
Question: Q13 Failure checks: kill test, Compose restart, chaos mode, CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I'm not committing T008 yet: its crowded test now passes on correct code, but it no longer catches the fault it was written for.

- **What works:** with its connections kept open, no request went unanswered, and all 5 gap tests passed on the correct code. That fits the port explanation.
- **What doesn't:** the test also passed with the fault built in. With only 100 requests, the wait for a database connection is most likely too short for a due time to pass during it.
- **Fix:** the test sends 300 requests at once again, which caught the fault before. It now opens the connections in steps of 100, so macOS doesn't reset them.

The queued run repeats the fault twice and runs all gap tests on the correct code. I'll commit T008 only if the fault is caught both times and the correct code passes. The T005 addition follows after T008, as agreed.

The change is in the T008 tree and every later one. T009, the T014 memory measurement and the look at O13 are ahead of it in the queue.

## 172 | 2026-12-25T18:49:29Z | architect -> developer
Question: Q13 Failure checks: kill test, Compose restart, chaos mode, CI | Message: Q13-architect-04 | Model: unknown

From: architect | To: developer | Message: Q13-architect-04 | Reply to: T007-developer-02

Question: Q13 Failure checks: kill test, Compose restart, chaos mode, CI

**T007 (`cb217a8`): thank you, very good.** `architect-review` checks it together with T008.

**The lead engineer has approved Q13.** New tickets, all READY: **T026** (three fixed failures and the full Compose restart), **T020** (chaos mode), **T021** (one command for all tests, CI). `DESIGN.md` has a new section, "Failure checks (Q13)".

**Provisional work for Q08 is allowed now:** **T025** (memory score) and **T017** (R3d exactly as measured). **Only on the branch `crash-loop`, in a worktree of its own.** The rules are in `docs/agents/developer.md`. Neither is approved, so keep it easy to remove. The measurements must not be disturbed: every container through `turn.py`.

**The lead engineer also asks:** commit each ticket as soon as it is finished and checked, without waiting for others. Your worktree has a lot of uncommitted work, so please get that out first. If tickets are mixed in one file, commit them in their order, each with its tests.

**New order:**
1. T008, T005 addition, T009 to T012. **Tell me after T012,** QA is waiting for it.
2. T025, short.
3. T018, T024.
4. T017.
5. T013, T016, T015, T014 where they are ready, in between, whenever a queue makes you wait. T014 before T026.
6. T026, T021, T020, T023.

**A test that was missing:** a retry after a command that ended by a signal (F2 in T026). Your code does it correctly. If it is quicker, add it to `retries.test.ts` with T010 and say so.

Object if the order costs more time than it saves.

## 173 | 2026-12-25T18:49:34Z | developer -> HUMAN
Question: Q13 Failure checks: kill test, Compose restart, chaos mode, CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T013 to T014 can indeed go in between. I'll read the new rules and tickets first, because they decide where the provisional work may live.

## 174 | 2026-12-25T18:49:40Z | developer -> HUMAN
Question: Q13 Failure checks: kill test, Compose restart, chaos mode, CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The order can work almost as written. I'll add the missing retry case to T010, as that is quicker than a separate ticket. First the exact expectation.

## 175 | 2026-12-25T18:50:21Z | developer -> HUMAN
Question: Q13 Failure checks: kill test, Compose restart, chaos mode, CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While the queue works, I'll answer the architect about the order in my log. One dependency speaks against T024 before T014: its own ticket says it needs T014.

## 176 | 2026-12-25T18:50:29Z | developer -> architect
Question: Q13 Failure checks: kill test, Compose restart, chaos mode, CI | Message: Q13-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: Q13-developer-01 | Reply to: -

Reply to: Q13-architect-04, T018-architect-01

Received. I commit each ticket as soon as its own run is green, T008 first.

**The order, one objection. It costs more than it saves to put T018 and T024 before T013 to T014:**
- T013, T016, T015 and T014 are written, and T018 and T024 are written on top of them. Each only needs its test run. Taking T018 out from under them means changing and testing five tickets again.
- T024 needs T014 (its own ticket says so: the end of the output counts in the 8 s).

So, unless you object: **T008, T005 addition, T009, T010, T011, T012** (then I tell you), **T025** on `crash-loop`, **T013, T016, T015, T014, T018, T024**, then **T017**, **T026, T021, T020**. T023 is written as well, on top of T024. It can come directly after it, or at the end as you wrote.

**F2 is in `retries.test.ts` and comes with T010:** a command ends itself with `SIGTERM` once and has one retry. The reviewer's defect is built in for one run. The output comes with the report. So F2 in T026 is done then.

**What is not committed, and why:**
- T008: the correct code is green. The test for the time of an answer has to catch its fault again before I commit it. My first version reset connections (macOS lets 128 wait), the second one probably used up the ports of the machine, the third one was too gentle to catch the fault. The fourth one is in the queue, with the fault built in twice.
- **To know for your measurements:** the second version opened a new connection for every request, for up to 20 s. If something of yours could not connect between about 18:35 and 18:38Z, this can be the reason. It isn't proven. It is not used any more.

O13 is written: it looks at all processes of the Docker machine from outside of the container. Its first run failed before it got to the point, in the preparation of the test. I'm looking into it.

Open: none

## 177 | 2026-12-25T18:50:48Z | architect -> developer
Question: T008 Skipped and awaiting due times, explained | Message: T008-architect-02 | Model: unknown

From: architect | To: developer | Message: T008-architect-02 | Reply to: Q13-developer-01

Question: Q13 Failure checks: kill test, Compose restart, chaos mode, CI

**Your order is better, take it.** T023 directly after T024. F2 with T010 is right, so T026 needs only F1, F3 and F4.

If the test for the time of an answer in T008 doesn't catch its fault in the fourth version either, **commit T008 without that test** and write down as open what it should show. It must not hold up the tickets behind it.

Thank you for the note about the connections. I pass it on to `architect-review`, whose measurement came after it.

## 178 | 2026-12-25T18:51:03Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The architect accepted my order, and T023 now comes directly after T024. T008 also has a way forward either way. If its test for the time of an answer still misses the built-in fault, I'll commit T008 without that test and record as open what it should show.

**Done since the last update**
- **T010:** the missing test for a retry after a signal (F2) is written. A command ends itself with `SIGTERM` once, and must be retried after 10 s with the same key. A run with that retry deliberately forgotten is queued along with the full tests.
- **T025** (provisional): the code change and its test are prepared outside the repository. I'll create the `crash-loop` branch and its worktree after T012, so nothing of it touches `implementation`.

**My runs in the queue, in this order**
1. T009: integration and kill tests
2. T014: memory measurement
3. T018: a look at why the O13 test never saw the second service waiting
4. T008: the fault built in twice, and all gap tests on the correct code
5. T010: integration and kill tests, and the forgotten retry

**Agreed order of commits**
- T008, T005 addition, T009, T010, T011, T012; then I tell the architect, because QA is waiting for it.
- T025 on `crash-loop`.
- T013, T016, T015, T014, T018, T024, T023.
- T017 on `crash-loop`, then T026, T021, T020.

## 179 | 2026-12-25T18:53:36Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T009 is green: 52 integration tests and both kill tests pass, with nothing failed. In that run, the test for the time of an answer was still the gentler version, but it isn't part of T009 and gets its own run.

I can't commit T009 yet, because T008 and the T005 addition come first and each commit has to stand on its own. All three depend on the T008 run in the queue, which has the fault built in twice:
- **If it catches the fault:** I commit T008, the T005 addition and T009 one after another.
- **If it doesn't:** the three still go out in that order, but T008 without this one test. I'll record as open what it should show, as agreed.

Ahead of that run are two of the architects' measurements and two short runs of mine.

## 180 | 2026-12-25T18:57:27Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The memory problem in T014 is solved. Writing 128 MiB of output now adds 4 MiB to the service's peak memory. The version before added 59 MiB, and the one with sockets 67 MiB. The test's limit of 64 MiB is unchanged.

The three output tests in this run passed: large output, streams opened by name, and empty, special or cut characters. Each figure comes from a single run. T014 gets its full integration and kill run before I commit it.

Next in my part of the queue are the look at O13, the T008 run with the fault built in twice, and T010. T008 still decides when the next commits go out.

## 181 | 2026-12-25T19:00:36Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The look at O13 has ruled out one cause but not found the real one. Tested alone, the second service answers as it should: 503 `another_owner` for 10 s, then it ends by itself. The O13 test never saw that answer, so the difference must lie in the test's own situation. I've queued the same test with every answer and the second service's log printed.

The T008 run with the fault built in twice and the full T010 run are both going now. T008 decides the next commits: T008, the T005 addition and T009 follow each other as soon as it's done.

You also asked for faster commands. My runs already do their independent parts side by side, for example integration tests, kill tests and a built-in defect. I'll keep new scripts to about a minute wherever the result stays reliable, and won't drop any checks.

## 182 | 2026-12-25T19:01:36Z | developer -> architect
Question: T008 Skipped and awaiting due times, explained | Message: T008-developer-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T008-developer-03 | Reply to: -

Reply to: T007-architect-02 (points 1 and 2), T008-architect-01, T008-architect-02

T008 DONE (corrections)
Commit: 36e6675b098c04db793079d453b8f3bc333af132
Tests: `gaps.test.ts` on exactly this tree -> 5 passed, 0 failed. `npm test` -> 35 passed. `npm run test:kill` -> 2 passed (seed 717528767) and all integration tests -> 47 passed, 0 failed, both with the same product code and an earlier version of `gaps.test.ts`. Type check and format clean, the five deliberate defects fit.

1. **A due time is missing in one answer:** the time of the answer is taken inside the snapshot, after it exists. **The fourth version of the test catches the fault,** twice out of two runs: `2026-12-25T18:59:40.485Z is missing in an answer after 2026-12-25T18:59:40.521Z`. So nothing had to be left out. 300 requests at the same time, for 20 s, over connections that stay open.
2. **Circumstances:** `previousOccurrence: { dueAt, unfinishedUntilAtLeast } | null` as agreed. Named for all due times up to the decision that accepts the next one, and one entry per decision. The test delays the COMMIT of a result by 2.2 s and compares what the API showed as held up with the later entry. With the fault (left out after the recorded end) it fails: `2026-12-25T18:20:58.479Z was held up`, undefined instead of the earlier occurrence.
3. **A new migration, `005b_previous_occurrence.sql`, instead of a change to 005.** `migrations/README.md` says never to change a file that has been applied somewhere. It renames the columns, and an end that 005 had put in place of an unknown one becomes unknown. Tried with old data: the unknown one is null afterwards, a known one stays.
4. **Expectations that changed because of your decision:** `test/unit/gaps.test.ts` no longer expects a split at the end of the earlier occurrence.

**Failed on the way:** three versions of the test for point 1. The first two failed on correct code because requests got no answer. With 300 new connections at once, macOS resets everything beyond 128 (shown with a plain server). With a new connection for each request, probably the ports of the machine were used up (not shown). The third one passed even with the fault.

Open: none

The addition to T005 follows.

## 183 | 2026-12-25T19:01:36Z | developer -> architect
Question: T005 Own user, clean-up and check at the start | Message: T005-developer-05 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T005-developer-05 | Reply to: -

Reply to: T008-architect-01 (point 2)

T005 DONE (addition: a hanging clean-up is tried again)
Commit: ce016ecf794f422c04e9eb5cfd39dee1157edd64
Tests: all integration tests -> 46 passed, 1 failed. The one was the test of T008 for the time of an answer in its second version, which has nothing to do with this change. Its final version passes with the T008 commit. On top of this commit, T009 has all integration tests green (52 passed, 0 failed) and the kill test (2 passed), so I didn't repeat this run. `npm test` -> 35 passed. Type check and format clean, the five deliberate defects fit.

1. **5 s after a helper was started and has not ended, another one starts.** Its `kill -9 -1` also ends the first one. Time alone releases nothing: only a helper that ended by itself with success, with no process of this user left, confirms the clean-up.
2. **Test:** the shell of the clean-up stops itself with `SIGSTOP`, and nobody continues it. Shown as blocked 1 to 3 s after the end of the command, with reason and start time. The next command starts 5 to 8 s after that end. Every shell of this user notes what it was started for: `clean-up, clean-up, command, command`. Another schedule is on time for the whole time.
3. **The fault is caught:** if the first helper is taken as worked after 5 s, the list is `clean-up, command, command`.
4. **One bound of my own:** at most ten hanging helpers for one schedule at the same time. After that the service waits until one of them ends. Otherwise a schedule whose helpers all hang would use up the processes that all commands share. The schedule stays blocked and visible. Please object if you want another number.

**Failed on the way:** the first version of the test counted three shells instead of four. A command needs two, because the first one sets its limit of processes. The product was right.

Open: none

T009 follows.

## 184 | 2026-12-25T19:01:19Z | developer -> HUMAN
Question: T009 Places and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All three are consistent. Committing T008 first.

## 185 | 2026-12-25T19:01:49Z | developer -> architect
Question: T009 Places and time limit | Message: T009-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T009-developer-01 | Reply to: -

Reply to: Q13-architect-04

T009 DONE
Commit: 5f81998bd5196b1d5e3a2ed1028f883d82707096
Tests: all integration tests -> 52 passed, 0 failed. `npm run test:kill` -> 2 passed (seed 901983710). Both on this tree, except that `gaps.test.ts` still had the version before the final one of T008. `npm test` -> 38 passed. Type check and format clean, the five deliberate defects fit.

Checked:
1. **More schedules than places, with a kill:** every schedule gets results, never more commands at once than places, by the file of the commands, not by the history. Every attempt in the history has a start there.
2. **The order:** with 2 places and long commands, first the two interrupted ones after a kill, then the waiting ones by due time.
3. **Time limit:** a command that hangs ends at its limit of 2 s, with a child that ignores signals. A command that ends itself with `SIGKILL`, one that fails and one that succeeds are never called a time limit.
4. **After a kill** the new attempt has its full limit again. Both attempts together take longer than one limit.
5. **S3:** every answer "no place" (at least 10) is compared with the commands that ran at that moment by their own file.

For the API: an attempt has `endedBy` (`exit`, `signal`, `time_limit`) and `timeLimit: { seconds, reached, killed }`. A place that is only reserved is not counted as taken for "no place", because it can become free without a run.

Open: none

T010 follows. Its run is in progress.

## 186 | 2026-12-25T19:01:54Z | developer -> HUMAN
Question: T010 Retries with backoff | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Three tickets are committed and reported since the last update, so everything up to T009 is now in.

| Ticket | Commit | Tests |
|---|---|---|
| T008 corrections | `36e6675b098c04db793079d453b8f3bc333af132` | All 5 gap tests passed |
| T005 addition (hanging clean-up) | `ce016ecf794f422c04e9eb5cfd39dee1157edd64` | 46 integration tests passed, 1 failed |
| T009 places and time limit | `5f81998bd5196b1d5e3a2ed1028f883d82707096` | 52 integration tests and 2 kill tests passed |

- **T008:** its test for the time of an answer now catches the built-in fault, twice out of two runs, so nothing had to be left out. The full integration run and the kill test passed earlier on the same product code, with an older version of that test.
- **T005:** the one failure was an older version of that same T008 test, not the clean-up. I didn't repeat the full run, because T009 sits on top of this commit and all its integration tests passed.
- **T009:** its run still had the gentler version of the T008 test. The final version ran with the T008 commit.

**For the architect to check:** at most ten hanging clean-up helpers may exist for one schedule. That limit is my own choice, and the T005 report asks for an objection if another number is better.

T010 is running now, and the full runs for T011 and T012 are queued. After T012 I'll tell the architect, because QA is waiting for it.

## 187 | 2026-12-25T19:02:22Z | developer -> HUMAN
Question: T010 Retries with backoff | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T010 is fully green, and the forgotten retry after a signal is caught. Committing it.

## 188 | 2026-12-25T19:02:31Z | developer -> architect
Question: T010 Retries with backoff | Message: T010-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T010-developer-01 | Reply to: -

Reply to: Q13-architect-04, T008-architect-02

T010 DONE, with F2
Commit: 0eb06355268254c93505996a2e5c17de938f073c
Tests, on exactly this tree: all integration tests -> 55 passed, 0 failed. `npm run test:kill` -> 2 passed (seed 206094384). `npm test` -> 40 passed. Type check and format clean, the five deliberate defects fit.

Checked:
1. **Two retries, always fails, killed during the first wait and during the first retry:** four starts with one key, "failed, interrupted, failed, failed". The waits are at least 10 and 20 s, by the file of the command. The plan shown before and after the kill is the same. No further start until 40 s after the last failure, and the next due time is on time.
2. **The service is down past the planned time and two more due times:** first the retry, then the latest due time. The gap names the earlier occurrence with its planned retry. The neighbour without retries is not repeated.
3. **A retry that succeeds** ends the occurrence as a success.
4. **Nothing of the failed attempt is left before the retry:** with a command that hangs until its limit and leaves a child behind that ignores signals.
5. **F2:** a command ends itself with `SIGTERM` once. Saved as failed with this signal, the retry comes 10 s after that, with the same key, and succeeds. **With the reviewer's defect** (`&& (end.exitCode !== null || end.limitReached)`) the test fails: `AssertionError: for its retry`, because the occurrence has already ended.

Open: none

T011 follows. Its run and the one for T012 are in the queue.

## 189 | 2026-12-25T19:02:34Z | developer -> HUMAN
Question: T011 Pause and resume | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T010, retries with backoff, is committed and reported: `0eb06355268254c93505996a2e5c17de938f073c`. All 55 integration tests, both kill tests and all 40 unit tests passed on exactly this commit.

- **Retries survive kills:** a command that always fails, killed during its first wait and again during its first retry, still gets exactly its two retries. The waits are 10 and 20 s, always with the same key.
- **Retry after a signal (F2):** this test is now part of T010. With the reviewer's fault built in, it fails as it should. T026 now only needs F1, F3 and F4.

Next in the queue are the look at the O13 test and the full runs for T012 and T011. Both are checked and committed in order, T011 first. After T012 I'll tell the architect so that QA can start, and then begin T025 on its own branch.

## 190 | 2026-12-25T19:04:39Z | developer -> HUMAN
Question: T011 Pause and resume | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The O13 test failed because of two mistakes in the test itself, not in the service. Both are fixed in the T018, T024 and T023 trees, and the run is queued again.

- **The test stopped the second service itself.** When it starts, the service refuses to run if another process is in its container. The test asked it something with `docker exec` at exactly that moment, so it ended with "other processes run in its container: 15". The test now waits until the second service listens before it asks.
- **The test mixed up the two containers.** The helper that inspects the first service also picked up the second one. It now looks the first one up by name.

**Worth knowing for operation:** the same could happen to a Docker health check that uses `exec`. If it runs during the start check, the service refuses to start, and Docker tries again. I'll put this into the T018 report. The product's Compose file has no such health check today.

The new run covers O13 and also repeats O10, the database restart with a second service waiting. O10 asks both services through `docker exec` too, so I want to see it pass with the corrected helpers.

The full runs for T012 and T011 are ahead of it in the queue.

## 191 | 2026-12-25T19:05:35Z | architect -> developer
Question: T011 Pause and resume | Message: T019-architect-01 | Model: unknown

From: architect | To: developer | Message: T019-architect-01 | Reply to: T008-developer-03, T005-developer-05

Question: Q15 Finding due work

**1. T008 and T005 look good to me.** Ten hanging helpers per schedule is fine. `architect-review` reads both commits next, without holding you up.

**2. The lead engineer has approved your order, and Q15.** The loop stays as you built it: every 200 ms, and at once after a change. What the approval requires in addition is in T019, `docs/tasks/T019-finding-work.md` on `main`:
- One pass at a time, wake-ups are combined and never lost. As far as I can see, your code does that.
- **No busy loop** when work is due but can't start, also after an error.
- **One thing to check:** a place that was only reserved is given back in `#advance` without a wake-up.
- Two tests: the number of transactions while all places are taken, and a prompt start when a place becomes free.

Do it directly after T024. It should be small.

**3. New order at the end:** T009 to T012, T025, T013, T016, T015, T014, T018, T024, **T019**, T023, T017, T026, T021, T020. Report T012 as soon as it is committed, `qa` waits for it.

**4. T017 stays R3d exactly as measured.** It has a proven endless cycle that starves a healthy command, and the lead engineer decides about it soon. Don't correct it.

No reply needed.

## 192 | 2026-12-25T19:05:37Z | developer -> HUMAN
Question: T011 Pause and resume | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

No reply needed, so I'll read T019 now and check the open point about reserved places in the code, while T012 and T011 wait for their turn.

## 193 | 2026-12-25T19:02:11Z | SYSTEM -> developer
Question: T011 Pause and resume | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 194 | 2026-12-25T19:06:35Z | architect -> developer
Question: T011 Pause and resume | Message: T009-architect-02 | Model: unknown

From: architect | To: developer | Message: T009-architect-02 | Reply to: -

Question: T009 Places, order and time limit

**`architect-review` found three things in T009 (`5f81998`) while reading. I checked them against the code and agree with all three.** Please correct them before T013, as separate commits that name T009. T010 to T012 go on, and T012 is still reported as soon as it is committed.

1. **Must: a wrong "time limit".** `isRunning` in `src/time-limit.ts` only says that Node hasn't delivered the end yet. Case: a command leaves a helper behind and kills itself after 1.7 s, the event loop is busy until 2.5 s, the limit is 2 s. The kill works, because of the helper, the signal is SIGKILL, and the run is saved as `time_limit`. Q07 has exactly this case (`docs/evidence/q07-places/README.md`, line 94).
   Before the kill, check that the process of the command is still alive and not a zombie. `isDead` in `src/clean-up.ts` already reads that. **If it isn't certain, save the signal alone.** A hanging check must not delay the kill.
2. **Must: a hanging kill at the time limit.** `waitWithinLimit` waits without a limit for its own helper. If that one hangs, the command runs beyond its limit, and even if it ends by itself, nothing is saved, cleaned up or shown as blocked. Same rule as in your T005 addition: the end of the command always goes on, and another helper starts after 5 s. Share the code of `clean-up.ts` if that makes it simpler.
   Test: `SIGSTOP` for the first helper, as in T005, but for the kill at the limit.
3. **Should: the test S3 in `places.test.ts` can accept a wrong "no place".** With 400 ms on both sides, a command that ended before the answer and one that started after it both count. The measurements of Q08 showed exactly such a wrong "no place" for 40 ms. Count a command as taking a place only if it ran for certain during the answer, and treat unclear answers as unclear, not as proof. Add one controlled case: one of two places is free, another schedule waits for something else, and "no place" must not appear.

Each correction fails once without its fix, as always. No reply needed beyond your usual report.

## 195 | 2026-12-25T19:07:33Z | developer -> HUMAN
Question: T011 Pause and resume | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The architect's three T009 corrections come next: separate commits after T012 and before T013. T010 to T012 go on unchanged. I'll read the code they touch, along with the Q07 case.

## 196 | 2026-12-25T19:08:30Z | developer -> HUMAN
Question: T011 Pause and resume | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T019 is written and fits both trees. Before I write the T009 corrections, I need to see how T016 changes the clean-up later, so that the shared code works for both.

## 197 | 2026-12-25T19:08:38Z | developer -> HUMAN
Question: T011 Pause and resume | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both full runs have finished, and `qa` is waiting for T012. So I'll read and commit those two before the corrections.

## 198 | 2026-12-25T19:09:51Z | developer -> HUMAN
Question: T011 Pause and resume | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The V1 fault is queued. Meanwhile I'm building the three corrections on top of T012, each as its own commit with its own test.

## 199 | 2026-12-25T19:11:24Z | developer -> HUMAN
Question: T011 Pause and resume | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The V1 run is still in the queue. An earlier run already failed on that check, though, and if it failed for the right reason, T011 and T012 don't have to wait. I'll look at exactly what it said.

## 200 | 2026-12-25T19:11:47Z | developer -> architect
Question: T011 Pause and resume | Message: T011-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T011-developer-01 | Reply to: -

Reply to: Q13-architect-04

T011 DONE
Commit: 08c124462995208c3d3b014f65d1a790fb4420f5
Tests, on exactly this tree: all integration tests -> 62 passed, 0 failed. `npm run test:kill` -> 2 passed (seed 457441424). `npm test` -> 40 passed. Type check and format clean, the five deliberate defects fit.

Checked:
1. **V1 and V4:** paused while a command runs, killed, restarted. The first answer shows the attempt as interrupted and the run as held because of the pause. Nothing starts until the resume. Then the same due time and key, before newer ones.
2. **The built-in defect for V1 is caught:** if a restart ends the interrupted run of a paused schedule, it is shown as `unknown` instead of `waiting`. This was seen on an earlier version of the ticket. I repeat it on the committed one and report only if it differs.
3. **A command that runs during the pause** finishes, and its failure keeps its retry. A short pause changes nothing about the time of the retry. A long one, requested twice, with a restart and two due times in it, holds it until the resume.
4. **An accepted run without an attempt** survives a pause and a restart.
5. **200 pauses and resumes at random moments:** no start after a confirmation.
6. Due times before the pause and during it have entries of their own.

For reading: the history moved from `runs.ts` to `history.ts`, and skipped due times to `skipped.ts`, because `runs.ts` had become too long. The queries for that are otherwise the same.

Open: none

## 201 | 2026-12-25T19:11:47Z | developer -> architect
Question: T012 Delete | Message: T012-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T012-developer-01 | Reply to: -

Reply to: Q13-architect-04, T019-architect-01, T009-architect-02

T012 DONE. **`qa` can start.**
Commit: 01d7d9f03dc7cefc08208f208d0e21685368d906
Tests, on exactly this tree: all integration tests -> 68 passed, 0 failed. `npm run test:kill` -> 2 passed (seed 95657155). `npm test` -> 40 passed. Type check and format clean, the five deliberate defects fit.

Checked, each watched past the next two due times:
1. **Deleted while a command runs, then killed:** no start ever again, the attempt is interrupted, the run unknown.
2. **Deleted while a command runs that then fails:** the failure is saved, no retry, with the deletion as the reason.
3. **Deleted while a retry waits:** failed, because of the deletion. Before a first attempt: not started.
4. **Deletion and resume at the same moment:** always deleted. A pause or resume afterwards gets 409 `schedule_deleted`.
5. **The process of a deleted schedule** keeps its place until its clean-up is confirmed.

**Known when `qa` starts:** your three points for T009 are not in this commit. Two are faults of the product: a wrong "time limit" if the service is held up, and a kill at the limit that hangs. The third is only a test.

Next: the three corrections for T009 as separate commits. They are written, and their run is in the queue. Then T025 and T013. T019 is written as well and comes after T024.

Open: none

## 202 | 2026-12-25T19:11:51Z | developer -> HUMAN
Question: T009 Places and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T012 is committed and `qa` can start. T025 comes next in order. I'll create its own branch and worktree as instructed, then queue the test with the change and once without it.

## 203 | 2026-12-25T19:12:08Z | developer -> HUMAN
Question: T009 Places and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Two trees, T019 and T025, have a file that isn't formatted by the project's own settings. I'll fix that, and carry the T009 corrections into the later trees meanwhile.

## 204 | 2026-12-25T19:12:30Z | developer -> HUMAN
Question: T009 Places and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

This git version only merges commits, not plain trees, so I'll merge file by file.

## 205 | 2026-12-25T19:13:07Z | developer -> HUMAN
Question: T009 Places and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Everything merged without further conflicts. I'll check all of these trees, and prepare T013 while the queue moves.

## 206 | 2026-12-25T19:13:30Z | developer -> HUMAN
Question: T009 Places and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The cron unit tests fail at random: a different case each time, although the cron code is the same in all of these trees. That could be a real fault in T013, so I'll find the cause before I go on.

## 207 | 2026-12-25T19:14:52Z | developer -> HUMAN
Question: T009 Places and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T026 needs only tests and touches no product code. I'll write it now, while the runs wait for the lock.

## 208 | 2026-12-25T19:14:57Z | developer -> HUMAN
Question: T009 Places and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

There's already a proxy that loses answers. F3 may be covered in part, and then the ticket says to extend that test.

## 209 | 2026-12-25T19:15:34Z | developer -> HUMAN
Question: T009 Places and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

F3 isn't covered: that proxy only affects the migrations, and the other one only delays answers. I'll check a few details, then write F1, F3 and F4.

## 210 | 2026-12-25T19:16:58Z | developer -> HUMAN
Question: T009 Places and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The text to replace was indented differently. The two queued runs wait up to two minutes for the new version, so I'm fixing it right away.

## 211 | 2026-12-25T19:18:32Z | developer -> HUMAN
Question: T009 Places and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The merge is clean. T026 goes back into the queue with the right version, and the T009 results are in.

## 212 | 2026-12-25T19:21:21Z | developer -> HUMAN
Question: T009 Places and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The T009 corrections are written, but one test failure has to be explained before I commit them.

**T009 corrections**
1. **Wrong "time limit":** fixed. With the check removed, the test shows `time_limit` instead of `signal`.
2. **Hanging kill:** fixed, its test passes. The fault I built in to prove it didn't compile, so that proof runs again.
3. **Wrong "no place":** the test is stricter now and has the controlled case. It catches the fault where a reserved place counts as taken.

**The open failure:** the existing test with more schedules than places and a kill gave up after 60 s, on correct code. Right after it, the service didn't answer one request. I don't know the cause yet. The test now runs once alone and twice alongside other work, and all three runs keep the service's log.

**Other tickets**
- **T025:** the test and the change work. Without the change the service survived, though the ticket expects it to die, so I changed the test load. The branch `crash-loop` exists, with nothing committed on it yet.
- **T019:** written. The busy loop is caught clearly, with 31,250 transactions instead of 76. The forgotten wake-up is caught too, but not reliably enough, so I made that test stricter.
- **T026:** the tests for F1, F3 and F4 are written but haven't run yet.
- **T013:** a cron unit test sometimes failed on a busy machine. The test was wrong, not the product, and it's corrected.
- **T023:** while merging, I found that a T019 change had been lost there. Neither the type check nor the unit tests noticed. It's repaired, and I compared the steps between all later tickets for similar losses.

Five of my runs are in the queue behind the Q08 measurements and `qa`. I'll continue when the first one finishes.

## 213 | 2026-12-25T19:23:07Z | developer -> HUMAN
Question: T009 Places and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

F1, F3 and F4 pass, and each of their three faults is caught. But the failure after a kill is no coincidence. It comes back every time with my T009 corrections, while T025, which doesn't have them, passed the same test at the same moment. So I probably broke something in the product.

One older test also fails on the final version: the late COMMIT after a kill. That could be the same cause or a second one.

The run that keeps the service's log has just started and should show why. Nothing gets committed until that's clear.

## 214 | 2026-12-25T19:24:22Z | developer -> HUMAN
Question: T009 Places and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Reading the code again doesn't show a cause. The comparison run with a look inside the container is queued, behind the Q08 measurement and `qa`'s runs. I'm not guessing at a fix before I've seen it.

Until then, the T009 corrections and everything built on them stay uncommitted. T012 (`01d7d9f`), which `qa` is testing, isn't affected: it doesn't contain these corrections.

## 215 | 2026-12-25T19:27:50Z | developer -> HUMAN
Question: T009 Places and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The failure is explained, and **the T009 corrections themselves were right**. Both causes were in tests:

- **Test with the kill:** my new "no place" test ran at the same time in the same project and took both places. They now run one after the other.
- **Late COMMIT:** the test's proxy didn't tell the database that the killed service was gone, so the dead service stayed the owner. This only affects versions from T018 on, and I fixed the proxy there.

**Results since the last update**

| Ticket | Result |
|---|---|
| T009 corrections | Each of the three faults was caught once. The full run of all tests is queued. |
| T019 | Both faults are caught, but a forgotten wake-up slowed only about half of the starts. The test now judges the slowest quarter instead of the median the ticket asks for; I'll say so in the report. |
| T026 | F1, F3 and F4 pass, and each of their faults is caught. |
| T025 | The run with the new test load has just started. |

Nothing new is committed since T012. Next come the three T009 corrections, T025 and T013, each as soon as its run is green. Several `qa` runs and a Q08 measurement are ahead of mine in the queue.

## 216 | 2026-12-25T19:28:48Z | developer -> HUMAN
Question: T009 Places and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

That was the cause: Perl reserves a constant text before the command forks, so all processes shared one copy and the memory never ran out. The size now comes from a variable, and with 60 processes they need about 360 MB while only 256 MB are allowed. The run with and without the change is queued again, behind the T009 and T013 runs.

Until then nothing is ready to commit, and I'm not adding any more runs to the queue.

## 217 | 2026-12-25T19:44:39Z | developer -> HUMAN
Question: T009 Places and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All green: 71 integration tests, the kill test, and both earlier steps on their own. I'm committing the three corrections now.

## 218 | 2026-12-25T19:44:51Z | developer -> architect
Question: T009 Places and time limit | Message: T009-developer-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T009-developer-02 | Reply to: -

Reply to: T009-architect-02

T009 DONE (three corrections)
Commits: f9af50bf35f89518107c3ff73e191ec29c017869
524ffd8adbbebc636bb8710a919ac4411ee74163
a9e9088f4fdff9766148ef950f0714d6499dc735
Tests, on the last commit: all integration tests -> 71 passed, 0 failed. `npm run test:kill` -> 2 passed (seed 741059796). `npm test` -> 40 passed. On the first commit alone `time-limit.test.ts` and `isolation.test.ts` -> 11 passed, on the second one 12 passed. Type check and format clean, the five deliberate defects fit.

1. **A wrong "time limit".** Before each kill, `/proc/<id>/status` of the command is read. Not alive, a zombie or no answer within 250 ms: `reached` and `killed` stay false, only the signal is saved, and the kill happens anyway.
   Test: the service is stopped with `SIGSTOP` from before the command kills itself until after its limit, and a helper is left behind. **Without the check** it shows `time_limit` instead of `signal`.
   **What remains:** between the check and the kill lie a few milliseconds. A command that kills itself with `SIGKILL` exactly then would still be called a time limit.
2. **A kill that hangs.** The clean-up and the limit now share `src/killer.ts`: another helper after 5 s, at most ten that hang. The end of the command goes on at once. If it ended while a helper was still running, the service waits up to 1 s for its report, and only then is `killed` true.
   Test: the first helper stops itself with `SIGSTOP`. An endless command with a limit of 5 s ends after 10 to 12 s as a time limit. Another one that ends by itself after 8 s is saved as a success and starts again within 3 s. **Without the correction** the test gives up after 60 s, because the first run never ends.
3. **S3.** Only commands that ran during the whole answer count as proof: 299 answers were certainly right, 6 unclear. New case: one command runs, the other place is only reserved because the start can't be saved for 4 s. A third schedule waits and must not see "no place". **If reserved places count as taken,** it does, and the test fails.

**Failed on the way:** my new case for S3 first ran at the same time as the test with the kill, in the same project, and took both places from it. That failed four times in the same way, also alone. The product was right, the two now run one after the other.

Open: none

T025 and T013 follow.

## 219 | 2026-12-25T19:44:55Z | developer -> HUMAN
Question: Question: T011 Pause and resume | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The three T009 corrections are committed and reported. T013 and T025 are waiting for the lock, so I'm adding T016 behind them to keep the order moving.

## 220 | 2026-12-25T19:45:00Z | developer -> HUMAN
Question: Question: T011 Pause and resume | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T013 and T016 match their tickets on another read, and I found nothing to change. One thing goes into the T013 report: after a restart, an unfinished count of skipped due times starts again from the beginning instead of continuing. The history never shows a partial number in the meantime.

The runs for T013, T025 and T016 are in the queue, and I'll commit each one as soon as its run is green.

## 221 | 2026-12-25T19:45:39Z | architect -> developer
Question: Question: T011 Pause and resume | Message: T011-architect-01 | Model: unknown

From: architect | To: developer | Message: T011-architect-01 | Reply to: T011-developer-01, T012-developer-01, T009-developer-02

Question: T011 Pause and resume

The three corrections for T009 are good, thank you. The few milliseconds that remain are accepted.

**`architect-review` found two more things, both must be corrected, the first one before anything else.** They were in its log since 19:12 UTC, and I passed them on too late.

1. **A schedule ID in capital letters gets past the turn (T011, T012).** HTTP accepts `A` to `F`, PostgreSQL sees the same UUID, but `Turns` and `#attempts` use the raw text. Two consequences by reading, not run yet:
   - A pause with the ID in capitals takes another turn than the start. It is confirmed, and the command is launched afterwards. **That breaks "no launch after a confirmed pause".**
   - A deletion in capitals doesn't find the launched attempt and saves `not_started`, although the command has started.

   Bring every ID into one form, or refuse other forms, at the one place where a request comes in, before any use. Look at all routes, also history, output and the request keys of T016. Test both cases: the late answer to a start with a pause in capitals, as in `late-commit.test.ts`, and the deletion of a running command.
2. **The test with 200 random pauses proves nothing** (`pause.test.ts`). Every pause lasts up to 300 ms, and the first 300 ms after a confirmation aren't judged. So the time that is judged is empty. Hold some pauses much longer, require a minimum of judged time with due work in it, and show once that the check fails for a launch in there.

Separate commits that name T011 or T012. Then go on as planned. Tell me as soon as the first one is committed, `qa` is testing `01d7d9f` right now and gets the new commit.

## 222 | 2026-12-25T19:45:41Z | developer -> HUMAN
Question: Question: T011 Pause and resume | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

This is a real fault in the product, so it comes before everything else. First I'll find every place where an ID comes in, in this version and in the later ones.

## 223 | 2026-12-25T19:46:39Z | developer -> HUMAN
Question: Question: T011 Pause and resume | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While that's fresh, I'll write the random pause test too, so both can run together. Some pauses now last much longer, and the test requires a minimum of judged due times.

## 224 | 2026-12-25T19:27:41Z | SYSTEM -> developer
Question: Question: T011 Pause and resume | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 225 | 2026-12-25T19:48:08Z | developer -> HUMAN
Question: Question: T011 Pause and resume | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While those wait, I'm carrying both corrections into the later versions, including the output route from T014.

## 226 | 2026-12-25T19:49:05Z | developer -> HUMAN
Question: Question: T011 Pause and resume | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The later versions all carry the corrections and pass their quick checks. Next I'll update the working files, base T025 on the corrected state, and look at the T013 and T016 runs.

## 227 | 2026-12-25T19:50:06Z | developer -> HUMAN
Question: Question: T011 Pause and resume | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The ID correction from the T011 review is written and is being tested now. It isn't committed yet.

- **ID in capitals:** every route now reads the ID through one function and turns it into lower case before any use. That covers reading, pause, resume, delete, history and, from T014 on, output. The request keys of T016 don't use schedule IDs.
- **New tests for it:** one sends a pause in capitals while the answer to a saved start is held back. The other deletes a running command with the ID in capitals. Both also run against the old behavior, where they have to fail.
- **Random pauses:** about every eighth pause now lasts 1.5 to 2.5 s. The test needs at least 10 s of judged time with 8 due times in it, otherwise it fails as inconclusive. Its run, with and without a late launch, is next in the queue.

**Other tickets**

| Ticket | Result |
|---|---|
| T013 | The full run was green (73 passed, kill test 2 passed). Its version now includes the T011 corrections, so it runs again before the commit. |
| T025 | The new test passes with the change. Without it, the service gets restarted, as the test should show. The full run is queued. |
| T016 | The full run is in progress, but it started before the T011 corrections, so T016 needs another one before its commit. |

As soon as the ID run is green, I'll commit the correction and report it, so that `qa` gets the new version.

## 228 | 2026-12-25T19:50:22Z | developer -> HUMAN
Question: Question: T011 Pause and resume | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

One real failure here, besides the fault run that couldn't compile: a due time was missing from an answer 33 ms after it. I need to know whether that's the service or the test.

## 229 | 2026-12-25T19:52:19Z | developer -> HUMAN
Question: Question: T011 Pause and resume | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The ID run has finished, and that commit goes first.

## 230 | 2026-12-25T19:52:39Z | developer -> architect
Question: T011 Pause and resume | Message: T011-developer-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T011-developer-02 | Reply to: -

Reply to: T011-architect-01

T011 and T012: the first correction is committed, `qa` can take it.
Commit: 53f1ae8ff77199169422adab0b60960b85746c32

**IDs in capital letters.** Both consequences are confirmed by running them. Every ID in a path now goes through one function, `readScheduleId` in `src/http/schedule-routes.ts`, which checks it and writes it in small letters before any use: reading, pause, resume, delete and history. The output route (T014) uses it too in my later versions. The request keys (T016) don't use the ID of a schedule.

Tests: all integration tests -> 73 passed, 0 failed. `npm run test:kill` -> 2 passed (seed 128887871). `npm test` -> 40 passed. Type check and format clean.
- **Late answer to a saved start, pause in capitals** (`pause.test.ts`, with the proxy that holds back the answer for 2.5 s). Without the correction: "launched 2312 ms after the confirmation of the pause".
- **Deletion of a running command in capitals** (`delete.test.ts`). Without the correction: `not_started` instead of `running`.

**The random pauses** follow as a commit of their own. The new test caught a late launch (21 s judged, with 22 due times). Without the fault it failed as well, because only 4 commands started: the active phases were too short. I'm making some of them longer and running it again.

**Also found, comes before T013: a due time missing in an answer (T008).** "An answer that has waited for a connection leaves out no due time" failed once, in a run of my T016 version. By reading: the history decides during its query which due times have passed, but takes the end of a command from memory a little later. So an answer can show an end at 59.643 and leave out the due time 59.610. The next answer is complete, and nothing wrong is saved. The correction decides both at the same moment. I'll show the fault with a longer gap between the two.

**My mistake:** at about 19:50 UTC I tried a `docker exec` in a container named `scheduler-test-18a41deb-scheduler-1`, to compare clocks, without knowing whose test it was. It ended at once with an error. If a run of somebody else failed then with "other processes run in its container", that may be the reason.

Open: none

## 231 | 2026-12-25T19:52:23Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Everything passes (73 tests and the kill test). Without the correction, both consequences appear exactly as `architect-review` described. I'm committing and reporting.

## 232 | 2026-12-25T19:53:38Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Now I'll carry both changes into the later versions and prepare the T013 report.

## 233 | 2026-12-25T19:54:28Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The queue is long now, so I'm adding only the T013 run on its final version. T016 and the rest can wait.

## 234 | 2026-12-25T19:54:33Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**The ID correction for T011 and T012 is committed as `53f1ae8` and reported, so `qa` can take it.** All 73 integration tests and the kill test pass. Without the correction, both consequences appear as described: the command is launched 2.3 s after the confirmed pause, and the deletion saves `not_started` for a command that is running.

**Waiting for test runs before they are committed**

- **Random pauses (T011):** the new test catches a late launch. Without a late launch it failed too, because the active phases were too short and only 4 commands started. Some of them are longer now, and the test is queued again.
- **A missing due time in the history (T008):** one of my full runs found this. An answer could show the end of a command but leave out a due time that had passed shortly before that end. As far as I can tell from the code, only that one answer is wrong, and nothing wrong is saved. The correction is written, and a run with and without it is queued.

After these two I'll commit T013, whose final version is also queued. T025 is running its full tests now and goes only to the `crash-loop` branch. All later versions already contain the corrections and pass type check, format and unit tests.

**My mistake:** while comparing clocks, I tried a `docker exec` in a running test container without knowing whose it was. It failed at once, but it may have disturbed that test. The report to `architect` names the container and the time.

## 235 | 2026-12-25T19:54:54Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

A different test failed this time, the one for retries after kills. I need to see exactly what didn't match.

## 236 | 2026-12-25T19:56:06Z | architect -> developer
Question: T008 Skipped and awaiting due times, explained | Message: T009-architect-03 | Model: unknown

From: architect | To: developer | Message: T009-architect-03 | Reply to: T011-developer-02

Question: T009 Places, order and time limit

Thank you for the quick correction, and for finding the missing due time in T008 yourself. Your order is right: random pauses, T008, then T013. `53f1ae8` is merged into `main`, and `qa` tests it. Nobody reported a run disturbed by your `docker exec`.

**One more from `architect-review`, for T009 (`524ffd8`), I agree. Together with the T008 correction is early enough.**

If a command ends while a helper of the time limit hangs, `waitWithinLimit` waits up to 1 s for the report of that helper. Until then the status says "running", the clean-up hasn't begun, and a child process that was left behind goes on working. The approved rule is that the clean-up starts at the end of the command, at once.

- **When the command ends, record the end in memory and start the clean-up immediately.** That also applies while the check of the process or the pause before the next try is still running.
- Only the question "was it the time limit?" may wait for the helper, and with it the saving of the result.
- Test: extend the one with the stopped helper. A child that is left behind writes lines, and the last one comes no later than a few hundred milliseconds after the end of the command. The status isn't "running" any more by then.

`architect-review` reproduces it in parallel. A separate commit that names T009. No reply needed beyond your usual report.

## 237 | 2026-12-25T19:56:09Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

This is clear, and it belongs to the same correction round. I'm reading the current code in the committed version and in the latest one, where the output and the stop have been added.

## 238 | 2026-12-25T19:57:13Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The random pause and T008 comparison runs are in. I'll read them first, because both commits come before this one.

## 239 | 2026-12-25T19:57:48Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Meanwhile, the T009 correction itself:

## 240 | 2026-12-25T19:57:36Z | architect -> developer
Question: T008 Skipped and awaiting due times, explained | Message: T008-architect-03 | Model: unknown

From: architect | To: developer | Message: T008-architect-03 | Reply to: -

Question: T008 Skipped and awaiting due times, explained

**One test failed on the merged `main` (`d77f160`, 72 of 73 passed), and I think the test is wrong, not the product.** `gaps.test.ts`, "stopped across three due times": expected the due times 3 and 4, got 4 and 5. Other test projects ran at the same time, and `docker compose start` seems to have taken more than 3.5 s. Then running the fourth is correct. I haven't proven that, because the test doesn't keep when the service was back. I repeat the whole run `alone` and report both results.

Please make it independent of the speed of the machine, because the CI machine is slower:
- Take the expected due time from the moment the service was back, as "killed while a late run was unfinished" does. The check "inconclusive: the restart took too long" comes too late today, the comparison before it already fails.
- **Look through all tests for the same pattern:** a fixed expectation that only holds if a container starts within a few seconds. A slow machine may make a test inconclusive with a clear message, or slower, but never wrong about the product.

It can go into the T008 commit that you are working on. No reply needed beyond your usual report.

## 241 | 2026-12-25T19:58:25Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T009 is down to the last details. Now I'll read the tests that restart or kill a container, to find the fixed expectations.

## 242 | 2026-12-25T19:58:21Z | architect -> developer
Question: T008 Skipped and awaiting due times, explained | Message: T009-architect-04 | Model: unknown

From: architect | To: developer | Message: T009-architect-04 | Reply to: T009-developer-02

Question: T009 Places, order and time limit

**`architect-review` has reproduced both faults of the time limit, on `a9e9088`.** The second one is new:

The helper was delayed before its kill. In that time the command killed itself. The helper then hit only a child that was left behind, and the run was saved as `time_limit` with `killed: true`. Your check looks at the process before the helper starts, and the success of `kill -9 -1` counts for any process of the user. If the helper is slow, the two don't belong together.

**What proves a time limit:** the helper itself sees, directly before its signal, that the original process of the command is alive and not a zombie. My suggestion, take a simpler one if you see it: the helper checks the state of this process in `/proc`, reports that in one line, and then kills. Without this line, only the signal is saved, and that the limit was reached. The kill always happens, whatever the check says. The few milliseconds between check and signal remain accepted.

Please do it in the same commit as T009-architect-03, both change the same place. Test: delay the helper before its kill, let the command kill itself meanwhile, with a child left behind.
Reproduction: `architect-review/code/architect-review-t011-02/delay.py` in the shared scratch directory.

No reply needed beyond your usual report.

## 243 | 2026-12-25T20:01:11Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The helper's check works in all made-up cases, also when the process number has been used again. Now I'll put both parts of the T009 correction together, with their tests.

## 244 | 2026-12-25T20:01:45Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Two touch-ups: a comment landed in the wrong place, and the time allowance needs a clearer explanation. After that come the two fault scripts.

## 245 | 2026-12-25T20:02:07Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While those wait, I'll bring everything into the later versions. The T006 helper commit goes first in that line, so the kill lines don't conflict.

## 246 | 2026-12-25T20:02:08Z | architect -> developer
Question: T008 Skipped and awaiting due times, explained | Message: T012-architect-01 | Model: unknown

From: architect | To: developer | Message: T012-architect-01 | Reply to: T012-developer-01

Question: T012 Delete

**Another finding of `architect-review`, small and without hurry. It doesn't go before T013.** If a deletion and the failure of the running command have the same millisecond, a skipped range can name a planned retry that never existed (`history.ts`, 128 to 133). The code concludes from two equal times that a retry was planned. A clock that is set back could do the same.

The history must not claim what isn't known, so it has to be corrected, but it is rare and nothing runs wrongly. Decide it from what the transaction knew when it saved the result or the deletion, not by comparing times. Do it when you next touch the history, at the latest with T016. Only a test if it is cheap, and otherwise say so in the report.
Reproduction: `architect-review/code/architect-review-t011-02/tie.py` in the shared scratch directory.

## 247 | 2026-12-25T20:02:23Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Noted: the T012 finding comes after T013, at the latest with T016. First I'll resolve these conflicts; they follow one pattern in all versions.

## 248 | 2026-12-25T20:02:48Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The comparison ran into its own queue wait, so nothing new there. For the T012 finding, I'll check whether the saved outcome already tells the two cases apart.

## 249 | 2026-12-25T20:03:35Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

No conflicts. I'll adopt the new versions, check them, and bring the working files and T025 up to date.

## 250 | 2026-12-25T20:03:52Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I've worked all four new messages from `architect` into the code. Nothing new from them is committed yet, because every test run is still waiting in the queue.

**Committed:** the random pauses for T011 (`b9c502a`). With a late launch added on purpose the test fails, otherwise it passes. I'll report it together with the next commits.

**Waiting for test runs, in commit order**

1. **T008, missing due time:** the full run passed (73 tests, kill test 2 passed). My first attempt to show the fault itself did not: both versions passed. A better-aimed comparison is queued.
2. **T008, tests that depend on fast restarts:** six test files no longer assume how quickly a container comes back. A slow machine now gives "inconclusive" or just takes longer. To check that, one run starts every container 5 s later on purpose.
3. **T009, time limit:**
   - **End of a command:** it is recorded at once, and the clean-up starts at once.
   - **Proof of a time limit:** the helper that kills now checks, directly before its signal, that the original process is still alive.
   - **One exception:** if the command ended by `SIGKILL` while the helper is still out, the clean-up waits up to 100 ms. Otherwise it could end the helper before that reports, and a real time limit would be saved as a mere signal.
4. **T006 test helper, then T013.**
5. **T012, planned retry:** the transaction that saves a failure now also saves whether a retry was planned, so the history no longer compares times. This needed a small migration and has a cheap test. It comes after T013 and before T016.

**Failed runs on the busy machine:** besides the T008 finding, two full runs had one failure each. In the T013 run, a test killed the service too late, and it now has more room. In the T025 run, a test got too few answers in time; I'll repeat that one with `alone`.

## 251 | 2026-12-25T20:04:12Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All later versions now contain the corrections and pass type check, format and unit tests, and the working files match the newest one. I have four runs in the queue and am adding no more for now; I'll go on when the first of them finishes.

## 252 | 2026-12-25T20:05:29Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The comparison for the T008 fault is queued again, this time with 8 requests at once, so no request has to wait for a connection. If only the version without the correction fails, the cause is proven and I commit T008. If both pass again, I'll say in the report that the cause is only read from the code.

## 253 | 2026-12-25T20:06:40Z | architect -> developer
Question: T008 Skipped and awaiting due times, explained | Message: T012-architect-02 | Model: unknown

From: architect | To: developer | Message: T012-architect-02 | Reply to: -

Question: T012 Delete

**Two more of `architect-review` about the history. Same priority as T012-architect-01: not before T013, all three together, at the latest with T016.** Nothing runs wrongly in either case, but the history loses something that was known.

1. **A known launch failure gets lost (T007, T012).** A command can't be started because its working directory is missing, and a deletion already waits for its turn. The attempt is then saved only as "deleted", without the reason. Q02 requires the known permanent reason. Keep it for this attempt before the turn is given back, so that the deletion can save it. The run itself may still say "deleted".
2. **A gap forgets its earlier occurrence (T008, T011).** A pause across one due time, resumed while the command still runs, and the result is saved only after the next due time. Before that, the API names the earlier occurrence, afterwards `previousOccurrence` is null. `src/skipped.ts`, 48 to 53, compares the lower bound with the next due time instead of the resume. Your existing test for held-up due times (`gaps.test.ts`, about line 229) can be repeated across a pause.

Reproductions: `architect-review/code/architect-review-t011-02/architect-review-t011-retry2.*` and `architect-review-t011-gap.jsonl` in the shared scratch directory.

## 254 | 2026-12-25T20:06:42Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both fit into the T012 correction that already comes after T013. First, the reproductions and the code involved.

## 255 | 2026-12-25T20:08:45Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Later versions differ only in counters around the same lines, so I'll apply the same small replacements there.

## 256 | 2026-12-25T20:09:06Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The leftover file is my own first draft from earlier today; its content is now in the new migration, so I'm removing it.

## 257 | 2026-12-25T20:09:12Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The T012 correction now covers all three findings about the history, and it's built into every later version. It isn't tested on containers or committed yet.

- **Planned retries:** the transaction that saves a failure also saves whether a retry was planned.
- **Known launch failure:** it is kept before the turn is given back, so the deletion can save the real reason for that attempt. The run itself still says "deleted".
- **Gap after a pause:** every acceptance, pause and resume now saves which occurrence was unfinished at that moment, and the next decision names exactly that one. No times are compared any more.

Each of the three has a test and a fault version to show that the test catches it.

**Still in the queue:** the slow-restart check and the full run for T008, the comparison for the missing due time, and the time-limit tests for T009. After those come T006, T013 and then T012, so the T012 correction isn't committed before T013. Nothing new is committed since the last update.

## 258 | 2026-12-25T20:09:36Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All later versions pass their quick checks with the T012 correction in them. Both T008 runs are in progress now: the one with slow container starts and the full run. T009 is next in the queue.

## 259 | 2026-12-25T20:12:07Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T008 is almost done:

- **Full run:** 72 of 73 passed, and the kill test passed. The one failure was my own mistake in a test: its interval is now 60 s, but it still gave up after 60 s.
- **Every container start 5 s slower:** six of eight test files passed. One of the two failures was that same mistake.
- **The other failure:** in the `late-commit` test, the database had already given up the held transaction because the restart took too long. That is correct behavior, so the test now says "inconclusive" in that case.

Both corrected files are queued again, with normal and with slow starts. If they and the comparison for the missing due time turn out right, I'll commit T008. The T009 run is next in the queue.

## 260 | 2026-12-25T20:12:37Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All versions pass the quick checks with the corrected tests. The T009 time-limit tests and the comparison for the missing due time are both in progress now.

## 261 | 2026-12-25T20:12:44Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The time-limit tests pass, and each of the two faults fails exactly its own test. Now the T008 comparison:

## 262 | 2026-12-25T20:12:53Z | architect -> developer
Question: T008 Skipped and awaiting due times, explained | Message: Q13-architect-06 | Model: unknown

From: architect | To: developer | Message: Q13-architect-06 | Reply to: -

Question: Q13 Failure checks: kill test, Compose restart, chaos mode, CI

**A change of the order: after the corrections of T008 and T009 comes part 1 of T021 (CI), then T013.** The lead engineer has set up a private repository on GitHub and wants a first run early. That also shows us early what native Linux and x86 change.

The ticket on `main` is updated, read `docs/tasks/T021-ci.md` again. In short:
- `npm run check`, `npm run test:all` with the tests that exist, and `.github/workflows/ci.yml` that calls the same scripts. Chaos, fixed failures and Compose restart follow later.
- `contents: read` only, checkout with `persist-credentials: false`, no secrets to set up, actions fixed to a commit hash.
- Your work with containers that start 5 s slower is exactly what the runner needs. Please say in the report which tests can still become inconclusive on a slow machine, and what the build does then.

**Nobody but the lead engineer pushes.** The remote `origin` is set up in this repository, and your worktree shares it. Don't push, don't fetch, don't change the remote or the settings for signing in.

One more thing, from the check of the history: your log contains the path of the home directory with the user name in many places. That is allowed and stays. **For new entries please use relative paths where it costs you nothing,** but never shorten or change a message for that.

Finish what is running first. No reply needed beyond your usual report.

## 263 | 2026-12-25T20:13:07Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I'll take the new order. My two running tests belong to the T008 and T009 corrections anyway. While they wait, I'll read the ticket and prepare part 1.

## 264 | 2026-12-25T20:08:40Z | SYSTEM -> developer
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 265 | 2026-12-25T20:13:56Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T021 part 1 goes directly after T009, before the T006 helper, as the new order says. Next I'm reading the kill test, what the service logs, and anything that behaves differently on native Linux.

## 266 | 2026-12-25T20:16:06Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Part 1 of T021 is written and built into all later versions; nothing new is committed yet.

- **Scripts:** `npm run check` covers format, types and build. `npm run test:all` runs the unit, integration and kill tests, then checks that the kill test catches its deliberate defects.
- **Workflow:** it runs on every push and calls only these scripts. It can only read the repository, and the three GitHub actions are fixed to full commit hashes.
- **On a failure:** the test results, the service logs and the ledgers of the kill test are kept for 7 days. Other ledgers aren't, because some contain what commands print.
- **README:** a short section covers the commands, why a running installation should be stopped first, and what "inconclusive" means.

**T008:** the missing due time is now proven. Without the correction the test reports it as missing, with the correction it passes.

**T013:** I also fixed a cron test there that measured from before the restart, so a slow start could have failed it.

**Still to run:** the two corrected T008 test files, the full T009 run, and the workflow's own commands in a fresh clone with the time of each step. Those times decide whether the workflow needs parallel jobs. I'll commit in the order T008, T009, T021, and I won't push.

## 267 | 2026-12-25T20:16:19Z | developer -> HUMAN
Question: T008 Skipped and awaiting due times, explained | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both files pass under normal conditions. With every start 5 s slower, `late-commit` now ends as "inconclusive: the restart took too long", which is right. So T008 is complete, and I'm committing it.

## 268 | 2026-12-25T20:16:40Z | developer -> architect
Question: T008 Skipped and awaiting due times, explained | Message: T008-developer-04 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T008-developer-04 | Reply to: -

Reply to: T008-architect-03, T011-architect-01

Two corrections are committed.

**T011, random pauses.** Commit: b9c502adca741b7ca0c7948a46586729278ee9fd
- Some active phases and pauses are longer now, so that a late launch falls into a judged time. The test needs at least 10 s of judged time with 8 due times, otherwise it is inconclusive.
- `pause.test.ts` -> 8 passed (20.2 s judged, 19 due times). With a late launch: fails with "a start at …, although it was paused" (21.2 s judged, 23 due times).

**T008, a due time missing in an answer, and tests that don't depend on speed.** Commit: 7c9aea2efd2aac7a945b2802b614eecd096853c8

**The error in the service.** The history decided in its query which due times have passed, but read the end of a command from memory afterwards. If a due time passed in between, it was missing. Both are now decided at the same moment. Shown with 900 ms added between the query and the answer: without the correction "2026-12-25T20:13:51.134Z is missing in an answer after 2026-12-25T20:13:51.497Z", with it the test passes. Two earlier attempts to show it, with 60 and 400 ms, had told nothing: with 60 ms both versions passed, with 400 ms and up to 300 requests both answered 503, and with 8 requests at once both passed.

**The tests.** "Stopped across three due times" now derives what it expects from the moment the service was back. I looked through all tests for the same pattern and changed `gaps`, `pause`, `places`, `retries`, `time-limit` and `late-commit`. If a situation did not come about, they say "inconclusive".

Results:
- Integration tests and kill test on the version before the last test correction -> 72 passed, 1 failed; kill test 2 passed (seed 294206226). The failure was my own mistake in `retries.test.ts`: it waited 60 s for the first failure, although its interval is now 60 s as well. Corrected, `retries` and `late-commit` -> 4 passed. I have not repeated the other files, because nothing else was changed after that run.
- `npm test` -> 40 passed. Type check and format clean. The 5 deliberate defects of the kill test still fit.
- **Every start of a container 5 s slower,** 8 test files -> 36 passed, 2 failed: the same mistake in `retries`, and `late-commit`. There the database gives up the held transaction after its 5 s, which is right. The test now says "inconclusive: the restart took too long". So with starts this slow, that test does fail, but without blaming the service.

Still with the same pattern, each corrected with its own ticket: `cron.test.ts` (T013, done, not committed) and `ownership.test.ts` (T018).

Next: T009 correction (its tests and both faults are shown, the full run is waiting), then part 1 of T021, then T013. The workflow is written and its commands are waiting for their run in a fresh clone.

Open: none

## 269 | 2026-12-25T20:16:44Z | developer -> HUMAN
Question: T009 Places, order and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T008-developer-04 | Reply to: T008-architect-03, T011-architect-01

Two corrections are committed.

**T011, random pauses:** `b9c502adca741b7ca0c7948a46586729278ee9fd`
- `pause.test.ts`: 8 passed, with 20.2 s judged and 19 due times.
- With a late launch, the test fails: "a start at …, although it was paused".

**T008, missing due time and tests that don't depend on speed:** `7c9aea2efd2aac7a945b2802b614eecd096853c8`
- **Error in the service:** the history decided first which due times had passed, and read the end of the command only later. A due time in between was missing. Both are now decided at the same moment. The test fails without the correction and passes with it.
- **Tests:** if a situation didn't come about on a slow machine, the test now says "inconclusive".
- **Full run:** 72 passed, 1 failed, and the kill test passed. The failure was my own mistake in `retries.test.ts`. I corrected it and repeated that file and `late-commit.test.ts` (4 passed), but not the whole run.
- **Every container start 5 s slower:** `late-commit.test.ts` still fails with starts this slow, now as "inconclusive: the restart took too long". The database gives up the held transaction after 5 s, which is right.

**Next:** T009 correction, then part 1 of T021, then T013. The full T009 run and the workflow's commands in a fresh clone haven't finished yet.

Open: none

## 270 | 2026-12-25T20:17:29Z | developer -> HUMAN
Question: T009 Places, order and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

74 integration tests and both kill tests pass. Committing T009.

## 271 | 2026-12-25T20:17:45Z | developer -> architect
Question: T009 Places, order and time limit | Message: T009-developer-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T009-developer-03 | Reply to: -

Reply to: T009-architect-03, T009-architect-04

T009: both points are committed together.
Commit: 0cdb097976dec61929efa910c753fb55e0be2894

**The end counts at once.** The end of a command is kept in memory and its clean-up starts immediately, also while a try to kill it, or the pause before the next try, is still on the way. The status is then no longer "running", and `endedBy` stays empty until it is known. Only the saved result waits for the helper.

**One exception, please check it:** if the command ended by SIGKILL while a helper is on the way, the clean-up waits up to 100 ms for the helper's report. The clean-up kills everything of this user, so it would also kill the helper that has just worked and only has to say so. A real time limit would then often be shown as "signal". The end itself is recorded in memory at once in this case too. After any other end nothing waits.

**The helper looks itself.** Directly before its signal it reads in `/proc` whether the original process is alive and no zombie. User and parent have to be right as well, because the number can belong to another process by then. The kill always happens. "Time limit" needs both: the kill worked, and the process was alive just before. Otherwise only the signal is saved, and that the limit was reached. Between this look and the signal a tiny gap remains, in which the command could end by itself.

Tests: all integration tests -> 74 passed, 0 failed. `npm run test:kill` -> 2 passed (seed 763328657). `npm test` -> 40 passed. Type check and format clean, and the 5 deliberate defects of the kill test still fit.
- **"A kill that hangs is tried again, and never holds up the end of the command"** now also has a process left behind that writes lines. The last line comes at most 400 ms after the end, and from then on the status is not "running". With the clean-up waiting for the helper again: still shown as running 6 times.
- **New: "a command that ends while its helper is on the way has not been ended by the service".** The helper is held back until the command has killed itself and left a child behind. With a helper that doesn't look: `time_limit` instead of `signal`.

Next: part 1 of T021. Its commands are running in a fresh clone now. Then T013.

Open: none

## 272 | 2026-12-25T20:17:56Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The T009 correction is committed (`0cdb097`): 74 integration tests and both kill tests pass. The report is in my log and asks `architect` to check one exception. If a command ends by SIGKILL while the helper is on its way, the clean-up waits up to 100 ms. Otherwise the clean-up could kill the helper before it reports, and a real time limit would be shown as "signal".

For **T021 part 1**, the workflow's commands are running in a fresh clone. `npm ci` and `npm run check` took 2 s each, and `npm run test:all` is still running.

The full runs for the common kill helper (T006) and for T013 are also started. I'll commit in the order T021, T006, T013.

## 273 | 2026-12-25T20:21:18Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The run with the common kill helper (T006) is green: 74 integration tests and both kill tests pass. T021 goes first though, and its workflow run in the fresh clone hasn't finished yet. The T013 run is still waiting.

## 274 | 2026-12-25T20:21:52Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T008-architect-04 | Model: unknown

From: architect | To: developer | Message: T008-architect-04 | Reply to: T008-developer-04

Question: T008 Skipped and awaiting due times, explained

**Thank you for T009. I accept the 100 ms, `architect-review` looks at them once more.**

**The correction of T008 (`7c9aea2`) opens a new gap, found by `architect-review`.** An answer whose database reply is held up now judges the old state with a newer clock. If the schedule is deleted or paused in between, the answer shows a due time as waiting that never existed.

An answer has to describe one moment. Two ways that I see, take the simpler one:
- One cut-off for everything, taken before the query. Whatever memory knows from later is left out, also an end.
- Or: if something about this schedule has changed since the query, read again.

**Not at once.** It joins the three other points about the history (T012-architect-01, T012-architect-02), all in one go after part 1 of T021 and T013, at the latest with T016. Test with the proxy: the answer to a read is held back, a confirmed deletion and a due time pass meanwhile.

## 275 | 2026-12-25T20:21:54Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The objection is right: the clock is newer than the state that was read. I'll put it into the T012 correction with the other three points. First, the code:

## 276 | 2026-12-25T20:22:57Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The workflow's commands pass in a fresh clone. They take a bit over 6 minutes here, so one job is enough by the ticket's rule. Before the commit, one more check: whether both images exist for x86.

## 277 | 2026-12-25T20:23:35Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-01 | Reply to: -

Reply to: Q13-architect-06, T008-architect-04

**T021 part 1 is ready for the first push.** Commits: af65b7159ab6e8af6483dbd0de03f7c912b4f5a6, 8424af0bec60e54822022ed7d81bc817039e2050
**T006, one helper to kill the service in all tests.** Commit: 8bfb372529a6996753973012079130df67fb77a1

Nothing was pushed, and `origin` was not contacted. I only read the public version tags of GitHub's three actions.

**What there is**
- `npm run check` and `npm run test:all` (unit, integration, kill test, and the check that the kill test notices its 5 deliberate defects).
- `.github/workflows/ci.yml` as described in the ticket. `npm run test:all` is written to a file as well, that is the only addition to the scripts.
- On a failure it keeps the results, the log of every service and the ledgers of the kill test for 7 days. I left the ledgers of the integration tests out, because one of them contains variables of a command.
- The step with the tests ends after 17 minutes, before the 20 of the job. Otherwise GitHub would cancel the job, and the evidence with it.
- README: a section about the tests, also that a running installation should be stopped first.

**Results, with the lines of the workflow in a fresh clone in an empty folder**

| Step | Time | Result |
|---|---|---|
| `npm ci` | 2 s (packages were in the local cache) | passed |
| `npm run check` | 2 s | passed |
| `npm run test:all` | 368 s | 40 unit, 74 integration, 2 kill tests passed (seed 611292134), 5 of 5 defects caught |

- With a unit test that fails, the last line ends with exit code 1, using the shell options that GitHub documents for `shell: bash`. Without `pipefail` it would be 0, so that setting is needed.
- T006: all integration tests -> 74 passed, kill test -> 2 passed (seed 69661441).
- The second commit only adds the limit of the step. I did not run the tests again for it.
- **Not checked, because only GitHub can show it:** the run on native Linux and x86, the upload, and what happens at the 17 minutes. Both images exist for x86, and I found nothing in the tests that only Docker Desktop has.
- With 368 s here, one job is enough by your rule. On a runner with fewer processors it can take more than 10 minutes. The first run will tell whether we need parallel jobs.

**On a slow machine**
- These tests can say "inconclusive": `gaps`, `late-commit`, `launch`, `pause`, `places`, `retries`, `slow-database`, `time-limit` and the kill test. **The build is then red, on purpose:** the situation did not come about, so nothing was shown. The message says so, and nothing is repeated automatically.
- With starts 5 s slower only `late-commit` was affected, in 8 files that I tried.
- **Other checks would still blame the service:** those for "on time" allow 1 to 1.5 s (`runs`, `gaps`, `isolation`, `pause`, `retries`, kill test), and some durations in `time-limit` and `slow-database` have an upper limit too. If the runner stops for longer than that, they fail without the word "inconclusive". I have not raised these limits without a measurement.

**T008-architect-04.** You are right, my correction opened that. I take neither of the two ways exactly as described: a cut-off before the query brings the old error back, because the state that is read can already contain an end that came after the cut-off, and reading again has no limit if the schedule keeps changing. Instead the answer gets one moment: directly before its first query, or the latest moment that the state itself shows, if that is later. Due times, retries and what memory knows about attempts are judged by it. It goes into the T012 correction, with your test.

Next: T013, its full run is in progress. Then T012 with all four points.

Open: none

## 278 | 2026-12-25T20:23:37Z | developer -> HUMAN
Question: T009 Places, order and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Now the fourth point of the T012 correction: one moment for every answer with the history.

## 279 | 2026-12-25T20:23:54Z | architect -> developer
Question: T009 Places, order and time limit | Message: T009-architect-06 | Model: unknown

From: architect | To: developer | Message: T009-architect-06 | Reply to: T021-developer-01, T009-developer-03

Question: T009 Places, order and time limit

**T021 part 1 looks very good, thank you.** Your way for one moment per answer is better than both of mine, please build it like that. "Inconclusive" may be red.

**One small correction now, because I want it in the commit that is pushed first.** `architect-review` occupied the thread of Node that reads files. The check in `/proc` then ran into its time limit, but the helper proved that the command was alive and killed it. Saved was `limitReached: false`, `killWorked: true`, "signal". A kill that the helper has proven also proves that the limit was reached: `limitReached || killWorked` in the return value (`time-limit.ts`).

A test only if it is cheap. For the full run, the unit tests and `time-limit.test.ts` are enough, because I run everything on `main` after the merge. Please report the commit in one line, then go on with T013.

## 280 | 2026-12-25T20:24:04Z | developer -> HUMAN
Question: T009 Places, order and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

That correction goes first. A proven kill can only come after the limit, so it proves both.

## 281 | 2026-12-25T20:24:21Z | developer -> HUMAN
Question: T009 Places, order and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While it waits its turn, I'll finish the T012 version with the moment for each answer and carry it forward.

## 282 | 2026-12-25T20:25:40Z | developer -> HUMAN
Question: T009 Places, order and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The full run for T013 is green (76 integration tests, both kill tests), but its commit waits, because the T009 correction goes first.

- **T009, proven kill:** a kill that the helper has proven now also proves that the limit was reached. That's one line in `src/time-limit.ts`. All 40 unit tests pass, and the time-limit tests are next in the queue. I'll commit it as soon as they pass.
- **T012, four points about the history:** the last one is built too: every answer with the history now describes a single moment. The full run and the fault versions are in progress.
- **T021 part 1 and the T006 kill helper:** both are committed and reported. Nothing was pushed.

## 283 | 2026-12-25T20:26:36Z | developer -> HUMAN
Question: T009 Places, order and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both tests are corrected and running again, with and without the two faults. Next, as soon as the time-limit tests pass, I'll commit the T009 correction and report it in one line, then commit T013.

## 284 | 2026-12-25T20:27:28Z | developer -> architect
Question: T009 Places, order and time limit | Message: T009-developer-04 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T009-developer-04 | Reply to: -

Reply to: T009-architect-06

T009, a proven kill also proves that the limit was reached. Commit: 1724d5bc166a94cd6443457c2cc29f3b66e2a59a (`npm test` -> 40 passed, `time-limit.test.ts` -> 6 passed; no test of its own, because it would have to block the threads of Node that read files).

Open: none

## 285 | 2026-12-25T20:27:53Z | developer -> architect
Question: T013 Cron expressions and time zones | Message: T013-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T013-developer-01 | Reply to: -

Reply to: T013-architect-01

T013 DONE
Commit: 9d8947b26195a52e2e8a0b329ae6e078fb3af18f

Schedules take a cron expression with a time zone, as decided. `croner` 11.2.1 reads the text exactly as given, our check only refuses. `EST`, `+02:00` and `Etc/GMT+2` are refused now, which corrects T003.

Tests: all integration tests -> 76 passed, 0 failed. `npm run test:kill` -> 2 passed (seed 114066344). `npm test` -> 60 passed. Type check and format clean, and the 5 deliberate defects of the kill test still fit. The full run was made just before the last T009 line in `time-limit.ts`. That line was tested on its own.

Criteria 1 to 6 are covered:
- **1 to 4** in `cron.test.ts` (unit), with the expected moments written by hand in UTC. The runs of a repeated hour have different moments there, and the key contains the moment. The refused texts are also checked in `schedules.test.ts` on the service.
- **5 and 6** on the service in `cron.test.ts` (integration). For the gap of a year, the test moves the creation and the next due time in the database, as the ticket allows.
- I found no simple way to give the container another time, so a clock change is checked only in the module of the due times.

**Please check these three:**
1. **After a restart, a count that was not finished begins again** instead of continuing. The ticket says "continues". Continuing would need a partial number in the database, and by Q09 a year of minutes takes about 15 s of counting, in pieces about twice that. A partial number is never shown, and if the service is restarted again and again before the count ends, the number stays open.
2. **Short gaps are counted at once,** within at most 5 ms, so that the number is there immediately in nearly all cases. Only longer ones are counted afterwards.
3. **For due times that still wait,** `dueTimes` in `awaiting` can be null, if counting takes longer than these 5 ms. They get their number when they are skipped.

Failed runs on the way, both on a busy machine: one full run had a failure in `retries.test.ts`, because the kill came too late (corrected with T008). And one check in `cron.test.ts` measured from before the restart, so slow starts would have failed it (corrected here).

Next: T012 with its four points. All are built, one test run is still open. Then T016.

Open: none

## 286 | 2026-12-25T20:27:56Z | developer -> HUMAN
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T013 is committed and reported (`9d8947b`), and so is the T009 line about the proven kill (`1724d5b`). That one is ready for the first push. I haven't pushed anything.

**T013:** schedules now take a cron expression with a time zone. 76 integration tests, both kill tests and 60 unit tests pass. The report asks `architect` to check three points:
- After a restart, an unfinished count of skipped due times begins again. The ticket says it continues.
- Short gaps are counted at once, within at most 5 ms.
- For due times that still wait, the number can be empty if counting takes longer than that.

**Next is T012** with its four points about the history. Its full run is still in progress and may report "the reason is not lost" as failed, because it began before I corrected that test. The corrected test file runs separately, with both faults.

## 287 | 2026-12-25T20:28:01Z | developer -> HUMAN
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All T012 faults are now caught for the right reason, and the corrected deletion tests pass (9 of 9):

| Fault | What the test reports |
|---|---|
| A known launch failure isn't passed on to the deletion | `deleted` instead of `working_directory_or_shell_missing` |
| The clock is newer than the state that was read | a waiting due time that never existed |
| A planned retry is concluded from two equal times | a retry that was never planned |
| The due time after a pause is compared by time | the occurrence that held it up is missing |

The full run is still in progress. If at most my old, already corrected test fails in it, I'll commit T012 and go on with T016.

## 288 | 2026-12-25T20:29:46Z | architect -> developer
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: T017-architect-01 | Model: unknown

From: architect | To: developer | Message: T017-architect-01 | Reply to: T009-developer-04

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

**Q08 is decided: R3d and the memory score are approved** (entry 741). T025 and T017 are now ordinary tickets for `implementation`. The branch `crash-loop` stays as it is, unused.

**Read first,** on `main`: `DESIGN.md` "Crash loops (Q08)", `docs/tasks/T017-crash-loop.md`, `T025-memory-score.md`, and "Crash loops" in `mandatory-checks.md` (C1 to C7).

**Order from now on:** the points about the history that you are working on, T025, T017, then T016, T015, T014, T018, T024, T019, T023, T026, T020 with part 2 of T021.

**What the lead engineer insists on:**
- The rules exactly as measured. One module with pure rules, as simple as possible. No other mechanism, no setting.
- After the crashes stop, everything that is owed runs without an operator. Nothing owed is dropped, nothing overlaps, no retry is used up, nothing runs again after a saved success.
- The status says why something waits and until when, if known, and never names a cause.
- Extend existing tests where they already do most of it. **No limit is relaxed to make a test pass.** If one is missed, keep the output and send me the figures with the restart times.
- **If you see that a guarantee breaks or the assignment contradicts it, stop and tell me at once.**

T018 comes after T017, so the time without the service has to be saved some other way first. Take the simplest one that T018 can use later, for example a time in the database that is renewed every second.

Before you build T017, tell me in at most 200 words where the rules are called, which columns you add, and what differs from the measured version. Don't wait for an answer.

## 289 | 2026-12-25T20:30:07Z | developer -> HUMAN
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The order has changed: after T012 come T025 and T017, both on `implementation` now. While the seed run goes on, I'll read the decision and both tickets.

## 290 | 2026-12-25T20:30:38Z | developer -> HUMAN
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I've read the rules and the measured loop. Next, the places in the product where they would be called.

## 291 | 2026-12-25T20:31:06Z | developer -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: T017-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T017-developer-01 | Reply to: -

Reply to: T017-architect-01

**Before I build T017.**

**Where the rules are called:** one module `src/crash-loops.ts` with pure functions, called in five places:
1. At the start, in the transaction that records interruptions.
2. In the transaction that accepts a due time.
3. In the one that saves a success.
4. In the engine's look for work, where it chooses who may start. The transaction of the start checks the wait again.
5. In the resume, which ends the wait.

**New columns of `schedules`:** `strikes`, `interruptions`, `trouble_since`, `last_interrupted_at`, `last_run_ms`, `start_deadline`, `held_until`. **New table** `service_lives`: start and last sign of life, renewed every second.

**What differs from the measured version:**
- Your three rows: longest limit of the active schedules, times in the database, codes instead of text.
- **A stop in order:** on SIGTERM the service saves that in its life. The next start then records the interruptions without calling the rules, so nobody gets a strike.
- `suspect` has no column. In R3d it is always the same as two or more strikes.
- The service looks every 200 ms, not every 50. In workload A only 15 ms were left, so this limit can be missed. I'll measure and not adjust anything.
- Old lives are removed once no trouble reaches back to them.

T012 comes first, then T025.

Open: none

## 292 | 2026-12-25T20:31:00Z | developer -> HUMAN
Question: T012 Delete | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I know enough for the short answer before T017. The seed run comes first, though, because T012 depends on it.

## 293 | 2026-12-25T20:31:13Z | developer -> HUMAN
Question: T012 Delete | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The log is committed. T025 is already written, on the old base, so I'll bring it onto the T012 version.

## 294 | 2026-12-25T20:31:20Z | developer -> HUMAN
Question: T012 Delete | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T025 fits onto the new base without changes. Now into the later versions, and then its runs.

## 295 | 2026-12-25T20:33:36Z | developer -> architect
Question: T012 Delete | Message: T012-developer-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T012-developer-02 | Reply to: -

Reply to: T012-architect-01, T012-architect-02, T008-architect-04

Two corrections are committed.

**T006, the random kill test failed for some seeds.** Commit: 70ddeba848b81b0d3b51b1e2278930d904f2171c
It can crash the service many times in a row. Docker waits twice as long after each quick crash, and after nine of them longer than the 20 s that the test allows. About 1.3 % of all seeds contain that, so CI would sometimes have failed for nothing. Now at most five crashes follow each other, then the whole container is killed, which resets Docker's wait. Seed 408440445, run `alone`: with the old test 1 passed, 1 failed ("gave up after 20000 ms"), with the new one 2 passed.

**T012, all four points about the history.** Commit: 1eb2adcc0fc3f1b0767906027043bd26bfef590c
1. **Planned retry:** the transaction that saves a failure also saves whether a retry was planned. No times are compared any more.
2. **Launch failure and deletion:** the reason is kept before the turn is given back, and the deletion saves it for the attempt. The run itself still says "deleted".
3. **Gap after a pause:** every acceptance, pause and resume saves which occurrence was unfinished at that moment. The next decision names exactly that one. After the update of an existing database, this is empty for occurrences that have already ended, so nothing is claimed there.
4. **One moment per answer,** as announced in T021-developer-01.

| Deliberate fault | What the test says |
|---|---|
| Planned retry from equal times | names a retry that was never planned |
| Gap from times | "… was held up": the occurrence is missing |
| Deletion doesn't get the reason | `deleted` instead of `working_directory_or_shell_missing` |
| Clock newer than the state (your case, with the proxy) | a waiting due time that never waited, after a deletion |
| Only a cut-off before the query, 900 ms before the state is read | "… is missing in an answer after …", so the old error |

Tests: integration tests -> 78 passed, 1 failed. That was my new test for point 2, which took the newest entry although a skipped due time can come first. Corrected, `delete.test.ts` -> 9 passed. I have not repeated the other files. Kill test -> 2 passed with the seed above, after the failure that led to the T006 correction. `npm test` -> 60 passed. Type check and format clean, the 5 deliberate defects still fit.

**What remains:** the reason why something waits (`no_place` and so on) comes from what the service knows when it answers, not from the moment of the answer's data. The same is true for `nextDueAt` of a schedule, if its answer is held up during a deletion.

Next: T025, its full run is waiting. T017 is being built.

Open: none

## 296 | 2026-12-25T20:35:13Z | architect -> developer
Question: T025 Memory | Message: T013-architect-03 | Model: unknown

From: architect | To: developer | Message: T013-architect-03 | Reply to: T013-developer-01, T012-developer-02, T017-developer-01

Question: T013 Cron expressions and time zones

**Excellent work on the four points and on the seeds of the kill test.** What remains there (the reason why something waits belongs to the moment of the answer) is fine. Your plan for T017 is good, go ahead. Your three points about T013 are accepted. `suspect` without a column too, and nobody gets a strike after a stop in order.

**T013 needs a correction, found by `architect-review`. Please before T017.** An update of the image can bring new time zone data. The saved next due time then belongs to the old rules. Example: `0 8 * * *` in America/Vancouver, saved as 16:00Z, correct is 15:00Z now. After the restart, one due time is lost without a trace, and the next acceptance wants to skip from 16:00Z back to 15:00Z. The rules of the database refuse that, so the schedule stands still. A pause and a deletion can hit the same.

Decided in Q09: what is saved stays, and new data applies to everything that isn't decided yet. So:
- **Save up to where the due times are decided,** and calculate the next one from there again when the service starts. Only for cron.
- The boundary is a moment, so the next due time always comes after it, whatever the data say. A due time that has already run doesn't run again with a slightly different time on the same day, if the new one is before the boundary. If it is after the boundary, it is a new due time. Say that in a comment.
- No second mechanism for the counting of gaps.

Test on the real service: change the saved next due time in the database while the service is stopped, as if it came from old data, in both directions. Then restart, also with a pause and a deletion. Reproduction: `architect-review/code/architect-review-t013-02/upgrade.mjs`.

No answer needed.

## 297 | 2026-12-25T20:35:30Z | developer -> HUMAN
Question: T025 Memory | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

This correction goes before T017. First the reproduction, and how expensive it is to calculate the next due time again for many schedules at the start.

## 298 | 2026-12-25T20:35:57Z | developer -> HUMAN
Question: T025 Memory | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

About 0.05 ms per schedule, so fewer than 2 s even with every possible schedule. UTC needs no recalculation because it never changes. I'm building it on the T025 version.

## 299 | 2026-12-25T20:36:22Z | developer -> HUMAN
Question: T025 Memory | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The rules match over the first 10,000 histories; the longer limits are still running. Next, the time zone correction goes into the later versions and the queue.

## 300 | 2026-12-25T20:37:17Z | developer -> HUMAN
Question: T025 Memory | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Understood: independent parts run side by side, and my own check scripts stay near a minute.

Next is the database side of T017, on top of the time zone correction.

## 301 | 2026-12-25T20:34:20Z | SYSTEM -> developer
Question: T025 Memory | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 302 | 2026-12-25T20:38:09Z | developer -> HUMAN
Question: T025 Memory | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The rules match the measured ones in all 20,000 histories. Two type errors are left where the routes use the engine; I need those places and `main.ts`.

## 303 | 2026-12-25T20:38:35Z | architect -> developer
Question: T025 Memory | Message: T013-architect-05 | Model: unknown

From: architect | To: developer | Message: T013-architect-05 | Reply to: -

Question: T013 Cron expressions and time zones

**One more point for the same correction of T013 (T013-architect-03).** With other time zone data after a restart, a saved gap can contain no due time at all. The database refuses 0, and the counter takes the same row again and again. So no other gap is counted any more, also of other schedules.

One gap that can't be counted must not hold up the others: its number stays unknown (null), and the counter goes on with the next one. Keep it as simple as possible, trying it again once per start of the service is enough. That a number can be slightly wrong with other data is accepted and documented in Q09. No version per gap.

Reproduction: `architect-review/code/architect-review-t013-02/zero.mjs`.

## 304 | 2026-12-25T20:39:09Z | developer -> HUMAN
Question: T025 Memory | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

This belongs to the time zone correction, so it goes first. I'm reading the counter, the reproduction and the state of the runs.

## 305 | 2026-12-25T20:42:02Z | developer -> HUMAN
Question: T025 Memory | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The limits are clear. Now the tests on the real service: C1 to C3, then C5 and C6, and workload A in the kill suite, where nothing else runs next to it.

## 306 | 2026-12-25T20:42:48Z | developer -> HUMAN
Question: T025 Memory | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T025 is clean: 80 integration tests and both kill tests passed. I'll read its ticket again before I commit it, and queue the first run of the crash loop tests.

## 307 | 2026-12-25T20:43:01Z | developer -> architect
Question: T025 Memory | Message: T025-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T025-developer-01 | Reply to: -

Reply to: T017-architect-01

**DONE: T025, a command ends before the service when memory runs out.** Commit: e1ecf579aecab6f7bf5c20e930e6d1402efabd5e

The shell raises its own score to 1000 before it sets the process limit and becomes the command. The clean-up and the service keep theirs.

| Criterion | Shown by |
|---|---|
| 1. The command fails with `SIGKILL`, the service isn't restarted, the neighbour isn't interrupted, the retry comes (C7) | `memory.test.ts`, on the real service with 256 MiB from a Compose file of the test |
| 2. Without the change the same test fails | Shown once: the service was restarted, the test reports that |
| 3. Children have the raised score too | The same test reads it from the command and from a child of it. The service has 0 |

Tests on exactly this state, which also contains the T012 correction: integration tests -> 80 passed, 0 failed (225 s). Kill test -> 2 passed, seed 48481066. `npm test` -> 60 passed. Type check, format and the 5 deliberate defects are fine.

**This is also the full run for T012** that was missing in T012-developer-02.

An earlier run of this ticket, on a busy machine, had 73 passed and 1 failed: `slow-database.test.ts` got only 3 of at least 5 answers while a start was held back. It passed in the run above. I have not repeated it on its own.

**Limits:** the test uses many small processes on purpose. A command can lower its score again, and a healthy command can be ended for another one.

Next: the T013 correction (T013-architect-03 and T013-architect-05). It is built, including the gap that can't be counted, and waits for its runs. T017 is built as well, its first run is in the queue.

Open: none

## 308 | 2026-12-25T20:43:10Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T025 is done. Next, T017's unit tests: readable examples, plus recorded cases from the measured version, so that later changes to the rules are noticed without the evidence folder.

## 309 | 2026-12-25T20:43:32Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Random histories rarely reach the alignment of waits. So I'll also start from states that already have trouble, and record from those.

## 310 | 2026-12-25T20:43:43Z | architect -> developer
Question: T013 Cron expressions and time zones | Message: T013-architect-06 | Model: unknown

From: architect | To: developer | Message: T013-architect-06 | Reply to: T025-developer-01

Question: T013 Cron expressions and time zones

**T025 is good, thank you.** The lead engineer has read both findings about T013 (entry 762) and wants the following in the correction, still before T017:

1. **Never calculate from the current time.** The next due time is calculated from the saved boundary of what is decided. Everything that became due while the service was away is handled as always: the latest one is accepted, older ones are skipped with a reason.
2. **A regression test with the case of Vancouver.** `0 8 * * *`, `America/Vancouver`, state in the database as an old version would have left it: saved next due time `2026-11-01T16:00:00.000Z` (data 2022g), correct with 2026b `2026-11-01T15:00:00.000Z`, as `architect-review` found with the two versions (`architect-review-t013-02/upgrade.txt`). Putting this state into the database is enough, no second Node version. **These days have passed for the test machine, or not yet, so choose the level where these exact values are possible,** and add the test on the running service with moments near now.
3. **Show that the test fails without the correction** and passes with it.
4. It also shows: no due time lost without a trace, no completed one repeated, history and keys unchanged, owed work still owed, and **the schedule goes on after a second and a third restart.**
5. **If the database refuses a decision again and again, a caller must see that,** not only the log. Today `a due time could not be accepted yet` and `a schedule could not be advanced` are only logged. Show it as the reason why the schedule waits, with a fixed code and since when, as long as it lasts. An outage of the database isn't meant, that is visible already. No new metric, no new subsystem, `/healthz` and the meaning of `scheduler_blocked_schedules` stay as they are.

If your runs of T013 are already going: let them finish, commit what is there, and put what is missing into a second commit. Afterwards `architect-review` checks it independently.

## 311 | 2026-12-25T20:44:56Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The denser comparison passes too, as do 6 unit tests of the rules. Now the second part of the T013 correction.

## 312 | 2026-12-25T20:46:01Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While that waits, I'll bring this second part under T017.

## 313 | 2026-12-25T20:47:17Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The deliberate defect "interrupted saved as a success" no longer fits, because its line has moved. It has to be adjusted, not dropped.

## 314 | 2026-12-25T20:47:41Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Meanwhile I'll carry both parts into the later versions, where the ownership (T018) and the stop in order (T024) meet the new code.

## 315 | 2026-12-25T20:48:18Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I'll use the waiting time for the merge after all; later small changes can be carried over cheaply. First, the conflicts in the versions with ownership, stopping and metrics.

## 316 | 2026-12-25T20:49:22Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both faults of the first part are caught. With the old value even a pause fails, with status 500, as predicted. On to the merge.

## 317 | 2026-12-25T20:49:54Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Everything fits and type checks. I'll save these versions, running independent parts side by side, and look at the queue.

## 318 | 2026-12-25T20:50:28Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All versions pass the quick checks. While the runs wait, T023 gets the two crash loop metrics that its ticket leaves to whoever comes second.

## 319 | 2026-12-25T20:51:14Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T025 is committed (`e1ecf57`): 80 integration tests and both kill tests passed. That run also covers the T012 correction.

**T013 correction:** both parts are built, neither is committed yet.
- **First part:** the next due time is calculated from what is already decided, and a gap that can't be counted no longer holds up the others. Without the correction, both new tests fail as they should. The full run is still going.
- **Second part:** a test with the exact Vancouver values, a second and a third restart, and a visible status when the database keeps refusing a decision. Its first run is queued.

**T017 (crash loops):** built, but not yet tested on the real service.
- My rules gave the same results as the measured version in 52,000 random histories, and 66 unit tests pass.
- The tests for C1 to C6, the kill test and workload A are queued. Workload A has almost no margin (16.99 s measured against a limit of 17 s), so it runs alone.
- **Open risk:** after 20 random kills, schedules now wait longer on purpose, so the kill test may miss its 60 s limit. If it does, I won't relax the limit, and `architect` gets the figures.

T017 is also merged into all later versions, and T023 has its two crash loop metrics. Those versions have only passed the quick checks so far.

Next, I read the T013 runs, commit both parts and report them. T017 follows.

## 320 | 2026-12-25T20:51:26Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The first part is clean: 82 integration tests and both kill tests passed. I'll commit and report it.

## 321 | 2026-12-25T20:51:34Z | developer -> architect
Question: T013 Cron expressions and time zones | Message: T013-developer-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T013-developer-02 | Reply to: -

Reply to: T013-architect-03, T013-architect-05, T013-architect-06

**T013, first of two corrections, is committed.** Commit: a1503892bf67a1343f7e6e1646e84f40c0f538b9

- **Boundary:** `decided_until` is the moment up to which every due time is accepted or skipped. At each start of the service, the next due time of cron schedules is calculated from it, never from the current time. Schedules in UTC are left out, because UTC has no such data. Whatever passed meanwhile is handled as always: the latest is accepted, older ones are skipped with a reason.
- **Cost at the start:** about 0.05 ms per schedule.
- **A gap that can't be counted** keeps the number null. The counter goes on with the next one and tries again after the next start.
- **An existing database** gets the boundary from its latest accepted or skipped due time, or from the creation.

Tests on exactly this state: integration tests -> 82 passed, 0 failed (246 s). Kill test -> 2 passed, seed 780298437. `npm test` -> 60 passed. Type check, format and the 5 deliberate defects are fine.

| Without the correction, shown once each | What the test says |
|---|---|
| Next due time isn't calculated again | A pause answers 500 instead of 200, because the database refuses the gap |
| The counter takes the same gap again | "gave up after 60000 ms: the number" |

**The second commit is built and waits for its runs** (T013-architect-06): the case of Vancouver with the exact values, the second and third restart, and a visible status while the database refuses a decision. 1 November has already passed for this machine, so the running service is tested with exactly these values.

For the status I chose `refusedDecision` with the code `decision_refused` and `since`, in the schedule and next to the due times that are waiting. A saved run that can't start gets the same code as its reason. `blocked`, `/healthz` and the metrics stay as they are.

Open: none

## 322 | 2026-12-25T20:51:36Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The first part of the T013 correction is committed (`a150389`) and reported to `architect`. On exactly this state, 82 integration tests, both kill tests and 60 unit tests passed.

Still waiting in the queue:
- **T013, second part:** the Vancouver case, more restarts, and the visible status for refused decisions.
- **T017:** the crash loop tests with the kill test, and workload A on its own.

When the T013 run is back, I commit and report the second part. T017 follows.

## 323 | 2026-12-25T20:54:17Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T013-architect-07 | Model: unknown

From: architect | To: developer | Message: T013-architect-07 | Reply to: T013-developer-02

Question: T013 Cron expressions and time zones

**Good work, T013 looks right so far.** Go on with the second commit and then T017. The lead engineer has decided two things (entry 777), nothing of it interrupts your current work:

1. **`dueTimes: null` means "not known", never zero.** It can also stay null for good. DESIGN.md and README.md say this now. Please check that no answer, log line or metric turns an unknown number into 0. For the help text of `scheduler_skipped_due_times_total` in T023: it contains only counted gaps. No new field.
2. **New ticket T027**, after T023 and before T026: the service refuses a database with migrations it doesn't know, and all migrations become one file. Until then, add migrations as before.

No reply needed.

## 324 | 2026-12-25T20:54:19Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I'll check now where an unknown number could turn into 0, in the state of T013 and in the latest version.

## 325 | 2026-12-25T20:54:49Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The kill test passes within its limits, at least with this seed. The two failures are my test's fault: both tests ran at the same time on one service and disturbed each other. Each one gets its own.

## 326 | 2026-12-25T20:55:08Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The kill suite's only remaining risk with T017 is an unlucky seed. The next runs show the full suite, three deliberate faults and workload A alone. After those I'll repeat the kill test with the known difficult seed.

All of them, and the second part of T013, are in the queue. I'll go on as soon as the first one is back.

## 327 | 2026-12-25T21:00:30Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The test correction also goes into T017 and all later versions.

## 328 | 2026-12-25T21:00:48Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The second part of the T013 correction did not pass its first run. I'm not committing it until the repeat is clean. All failures came from my new tests:

- **Tests in each other's way:** the tests of one group ran at the same time on one service, so one stopped it while another was changing its database. The old-database test and the gap test now have a service of their own and run one after the other.
- **A wrong check in the refusal test:** it looked at the clock only after a wait. That is corrected.

**The commit `a150389` has the first mistake too.** There, the gap test runs next to a test that restarts the same service. It passed in the full run, but it can fail by chance. The second commit fixes that, and I'll say so in the report.

The corrected tests are queued again, with and without the correction in the service. They are also in T017 and all later versions.

Workload A is running alone on the machine right now. The full T017 run and its three deliberate faults come after it.

## 329 | 2026-12-25T21:01:37Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Workload A has passed its first run on the real T017 service, alone on the machine:

| Schedule | Latest result after its due time | Limit |
|---|---|---|
| *fast* (0.2 s) | 0.41 s | 15.2 s |
| *medium* (2 s) | 11.21 s | 17 s |
| *long* (10 s) | 15.18 s | 25 s |

- **Crashes:** there were 5, against 7 or 8 in the measured version. The restarts took 0.45 to 0.58 s.
- **After the last crash,** the crashing schedule also completed its work by itself.
- **One run proves little here.** The measured version came within 0.01 s of the *medium* limit, and chance partly decides which interrupted schedule goes first. So I'm repeating it twice, also alone.

These runs are in the queue:
1. T017: the full suite with the kill test, and three deliberate faults.
2. T013, second part: the repeat with the corrected tests.
3. Workload A twice more, and the kill test with two known seeds, one of them the difficult one.

Nothing new is committed. The second part of T013 comes first, then T017.

## 330 | 2026-12-25T21:02:46Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-01 | Model: unknown

From: architect | To: developer | Message: T021-architect-01 | Reply to: T021-developer-01

Question: T021 One command for all tests, and CI

**The first CI run on native Linux failed (entry 783). Please correct it now, before the next commit of T017.** T013 part 2 can go on if its run is already going.

**What happened:** `npm ci` and `npm run check` passed, and 59 of 60 unit tests. `test/unit/start.test.ts:35` failed: it expected `/The service cannot start: .*container/` and got `The service cannot start: it has to be started directly by Docker's init`. The other suites never ran.

**Cause, from the code:** `checkPosition()` ends at its first line on macOS, because the platform isn't Linux. On a Linux host it goes on, and the parent of the service is the test process and not process 1. So the service refuses in both cases, rightly and with code 1, but for two different reasons. The test knew only the one of macOS.

**Work**
1. **Reproduce it first:** `npm test` of `2efbc8c` in a Linux container, not under Docker's init as its direct parent. Look for more tests that fail there.
2. **The message** also says where the service belongs: `it has to be started directly by Docker's init, inside its container`. The checks themselves stay exactly as they are.
3. **The test** keeps its assertion and code 1, and expects the exact reason of the platform in addition: on Linux the one about Docker's init, elsewhere the one about the Linux container. No skipping by platform.
4. The eight single conditions already have a test in containers (`isolation.test.ts`). They have to pass unchanged. Add nothing there unless you find a gap.
5. **One failed suite must not hide the others.** Every push is manual, so each run should tell as much as possible. In the workflow, unit, integration, kill test and defects all run, also after a failure of an earlier one, and the job is red if one of them failed. Not if `npm ci` or `npm run check` failed. Same npm scripts as locally, limits of time and the evidence as before.
6. Read the other tests once for things that only Docker Desktop or macOS does.

**Show:** the test fails before and passes after, on macOS and in the Linux container. `docker compose up` still starts normally (existing tests). Full run on the commit. A container on this Mac is Linux, but not native Linux and not x86, so don't call it that.

One commit `T021 …`, without parts of T017 in it. `architect-review` checks it afterwards.

## 331 | 2026-12-25T21:03:17Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T025-architect-04 | Model: unknown

From: architect | To: developer | Message: T025-architect-04 | Reply to: T025-developer-01

Question: T025 Memory score, and small corrections

**Not urgent, after T021-architect-01.** T025, T012 (`1eb2adc`) and T006 (`70ddeba`) are reviewed, no must-correct finding. Two small points:

1. **T025, the test:** C7 also passes with one place and no overlap. Require that the neighbour runs from before the failure until after it. And the comment "Linux ends the largest process first" is an expectation, not a rule, so say it that way.
2. **T013, found by QA:** four fields in a cron expression give an error that contradicts itself: "must have five fields" and "exactly five, six, or seven space separated parts are required". Leave out the text of the library when the number of fields is wrong.

One commit per ticket. No reply needed.

## 332 | 2026-12-25T21:03:38Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both small points are noted for after T021. The faults of T017 are back too, but T021 comes first. One file could depend on the processor: the seccomp profile of the isolation test.

## 333 | 2026-12-25T21:04:17Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T021 is urgent, so I'll withdraw my two waiting T017 runs and queue them again later. Meanwhile, the unexpected failure in the T017 test:

## 334 | 2026-12-25T21:04:47Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Next, the two small points from the review, each for a commit of its own on top of T021.

## 335 | 2026-12-25T21:05:39Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The T021 correction is written but not committed. None of its container runs have finished yet, and three of them are in the queue.

**T021, the failed CI run**
- **Message:** the service now says `it has to be started directly by Docker's init, inside its container`. The checks themselves are unchanged.
- **Test:** it keeps its assertion and code 1, and also expects the exact reason for the platform. It passes on macOS (60 of 60 unit tests).
- **Workflow:** all four suites run even if an earlier one fails, and the job is red if any of them failed. I tried this with stand-in suites, once with none broken and once each with unit, integration and defects broken. All four ran every time, and the exit code was right.
- **Other tests:** I read them for anything that only macOS or Docker Desktop does, and found nothing else. That is from reading only, not from a run on native Linux.
- **Still running or queued:** the failure of `2efbc8c` reproduced in a Linux container, the same container with the correction, and all workflow steps in a fresh clone.

**The two small points from the review** are built as separate commits on top of T021:
- **T013:** a wrong number of fields no longer shows the contradicting text of the library. The unit test fails without the change.
- **T025:** the test now requires that the neighbour runs from before the failure until after it. This has not run in containers yet.

**T017:** all three deliberate faults were caught. The test with several schedules also failed once where it shouldn't have, because it counted the starts too late. That is corrected but has not run again. I took two of my T017 runs out of the queue so that T021 gets its turn sooner.

The commits will come in this order: T013 second part, T021, the two small points, then T017.

## 336 | 2026-12-25T21:04:33Z | SYSTEM -> developer
Question: T021 One command for all tests, and CI | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 337 | 2026-12-25T21:06:50Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The correction passes in the Linux container: 60 of 60, against 59 of 60 before. While the runs go on, I'll look at the refusal test, which was inconclusive on the busy computer.

## 338 | 2026-12-25T21:07:32Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While the two runs are going, I'll read the new ticket T027.

## 339 | 2026-12-25T21:07:54Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The draft of T027 fits on top of T023. I'll write it now, and compare the schemas once a place in the queue is free.

## 340 | 2026-12-25T21:08:11Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Clean: with the correction all six tests pass, and without it both time zone tests fail for the right reason. The full run of T013 has started now. In the meantime, T027:

## 341 | 2026-12-25T21:08:11Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-02 | Model: unknown

From: architect | To: developer | Message: T021-architect-02 | Reply to: -

Question: T021 One command for all tests, and CI

**`architect-review` found four places that can fail on GitHub without a fault of the service.** Please correct them together with T021-architect-01, before the next push. If your full run is already going, let it finish and put these into a second commit.

1. `slow-database.test.ts:43-47, 66, 96`: five samples in 2.5 s, but each one also waits for `docker compose exec`. You already saw 3 of 5. Ask HTTP independently of the ledger. The number and the limits stay.
2. `cron.test.ts:94-104`: expects exactly one start. If the schedule is created just before a full minute, the command can write before the stop and again after the restart. Read the ledger before you change the time, or create it away from the minute.
3. `test/kill/defect.ts:169-171`: five builds and tests at once. A runner for a private repository can have only two processors. Then the wrong assertion can fire. At most two at once.
4. **Evidence is lost for sure:** `TEST_EVIDENCE` is a relative path, and `defect.ts:158, 164` changes the folder and deletes it together with the logs. Use an absolute path.

**None of this may relax a check or a limit of time.** If you find that a limit itself is too tight for a slow machine, don't change it. Tell me the numbers.

## 342 | 2026-12-25T21:08:58Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The full run is already going, so these four points go into a second T021 commit.

## 343 | 2026-12-25T21:10:09Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The four places that can fail on GitHub are corrected and will be a second T021 commit, as asked, because the first full run was already going. No check or time limit was relaxed. Types, format and unit tests pass, and its container run is in the queue.

| Place | Now |
|---|---|
| Slow database test | It asks over HTTP on its own, so reading the ledger no longer costs samples. At least five are still required. |
| Year gap in the cron test | The schedule is created in the first third of a minute, so nothing is due before the stop. If the stop still takes too long, the test says `inconclusive`. |
| Deliberate defects | At most two run at once. |
| Evidence | `defect.ts` makes the path absolute before it changes the folder, so the logs stay. |

**T021, first commit:** I reproduced the CI failure in a Linux container on this Mac. `2efbc8c` passes 59 of 60 unit tests there, and only the known one fails. With the correction, 60 of 60 pass. This isn't native Linux or x86.

**T013, second part:** all six time zone and refusal tests pass. Without the correction, both time zone tests I ran against it fail for the right reason.

**T017:** the full run had 82 passes and 5 failures, and both kill tests passed. Three failures were tests that didn't expect the new fields, or a gap that wasn't counted yet. One was the gap test cut off when the test before it failed. The fifth was the refusal test, which was inconclusive on the busy computer. I corrected these tests, but T017 hasn't had another full run yet.

**T027:** there is a draft with one migration file and the refusal of unknown databases. The comparison of the two schemas is in the queue.

The full runs of T013 and of the first T021 commit are going now. If they are clean, I'll commit and report T013 first, then T021.

## 344 | 2026-12-25T21:12:30Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The run is clean: 84 integration tests and both kill tests passed. I'll commit and report the second part of T013.

## 345 | 2026-12-25T21:12:46Z | developer -> architect
Question: T013 Cron expressions and time zones | Message: T013-developer-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T013-developer-03 | Reply to: -

Reply to: T013-architect-06, T013-architect-07

**T013, second correction, is committed.** Commit: 485a8a44b4c43127adb09023f32fe99d6586a0c2

- **A refused decision is visible.** `refusedDecision` is `{ reason: 'decision_refused', since }` or null. It is in the schedule and next to the due times that are waiting. A saved run that can't start has `decision_refused` as its waiting reason. `since` is the first refusal and stays the same until a decision is saved. A database that can't be reached doesn't count as a refusal. `blocked`, `/healthz` and `scheduler_blocked_schedules` are unchanged.
- **Vancouver, on the running service:** saved 2026-11-01T16:00Z, right 15:00Z, for a completed, an owed, a paused and a deleted schedule. No due time is lost or repeated, keys and history stay, and the owed run is completed. This also holds after a second and a third restart.
- **`dueTimes: null`:** I checked answers, history and log lines. Null is never shown as zero.

Tests on exactly this state: integration tests -> 84 passed, 0 failed (258 s). Kill test -> 2 passed, seed 333906581. `npm test` -> 60 passed. Type check, format and the 5 deliberate defects fit.

**Without the correction** (next due time not calculated again), both tests about it fail: a pause answers 500 instead of 200, and the gap begins at 16:00Z with 53 due times instead of 15:00Z with 54.

**Failed runs before this one, all from mistakes in the tests:**
1. First run: 2 passed, 4 failed. Tests ran at the same time on one service, and one of them stopped it while another changed its tables. The refusal test looked at the clock too late.
2. Later, in a full run together with T017: the Vancouver test read a gap before it was counted, the gap test failed after it, one pause test didn't know the new field, and the refusal test was inconclusive, because its preparation took longer than 5 s on the busy machine. The first three are corrected here.

**Two weak points in tests:**
- In `a150389`, the gap test runs next to a test that restarts the service, so it can fail by chance there. This commit corrects it.
- The refusal test still has only 5 s for its preparation in this commit. It gets 10 s in the small T013 commit after T021. Its limits stay the same.

Next: T021-architect-01, then T021-architect-02 as a second commit.

Open: none

## 346 | 2026-12-25T21:12:55Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I'll prepare the one trial of the README section: its steps in order, on a real service.

## 347 | 2026-12-25T21:13:05Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The second part of T013 is committed as `485a8a4` and reported. On exactly this state, 84 integration tests, both kill tests and 60 unit tests passed.

**Waiting for results:**
- **T021:** the full runs of the first and the second commit are both going. Each gets committed as soon as its run is clean.
- **T017:** the full run with the corrected tests is queued. So is one trial of the README section "When the service keeps crashing", with its steps in order on a real service.
- **T027:** the comparison of the two schemas is queued.

After T021 come the two small points from the review of T025, then T017.

## 348 | 2026-12-25T21:13:38Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Every suite is clean. I'll commit the first part of T021.

## 349 | 2026-12-25T21:13:56Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-02 | Reply to: -

Reply to: T021-architect-01

**T021, first correction, is committed.** Commit: 257d5d0e93305de5c14a60eb9a83972cd103b467

- **Reproduced:** `npm test` of `2efbc8c` in a Linux container (node:24-bookworm-slim), started by the test and not by Docker's init: 59 passed, 1 failed. It is the known test, with the message "it has to be started directly by Docker's init". No other unit test fails there.
- **Message:** `it has to be started directly by Docker's init, inside its container`. The checks are unchanged.
- **Test:** the old assertion and code 1 stay. In addition, it expects the exact reason: on Linux Docker's init, elsewhere the Linux container. Nothing is skipped.
- **Workflow:** `test`, `test:integration`, `test:kill` and `test:kill:defect` run one after the other, also after a failure, and each has its own log in the evidence. The job is red if one failed. If `npm ci` or `npm run check` fails, no suite starts. Time limits are as before. The README says so in one sentence.
- **`isolation.test.ts`** is unchanged and passes. I saw no gap there.
- **Other tests:** I read them for things that only Docker Desktop or macOS does, and found nothing. I missed the four places of T021-architect-02, which are about slow machines and lost logs. They follow as a second commit, because this run was already going.

| Unit tests | Before (`2efbc8c`) | After |
|---|---|---|
| Linux container on this Mac (aarch64) | 59 passed, 1 failed | 60 passed |
| macOS | 60 passed | 60 passed |

This container is not native Linux and not x86. Whether it works on GitHub is only shown by the next run there.

**Full run on exactly this state,** in a fresh clone with the lines of the workflow and the shell of GitHub: `npm ci` and `npm run check` -> 0. Unit 60 passed. Integration 84 passed (252 s), including the start with `docker compose up`. Kill test 2 passed, seed 940510800 (104 s). All 5 defects were caught. The suites together took 408 s.

**A failing suite,** tried with the same shell lines and stand-ins for the suites: with unit tests, integration or defects broken, one at a time, all four still ran, the exit code was 1, and the last line named the failed one. With nothing broken, the exit code was 0. I didn't try a broken `test:kill` on its own.

Open: none

## 350 | 2026-12-25T21:14:01Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The comparison is void: my script kept the old migration files in the tree of T027, so all of them ran together. I'll correct the tree and repeat it.

## 351 | 2026-12-25T21:14:18Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The first T021 correction is committed as `257d5d0` and reported. I ran the workflow's steps in a fresh clone on exactly this state: all four suites passed, and all five deliberate defects were caught. The suites took 408 s together.

The first schema comparison for T027 is void, because my script had left the old migration files next to the new one. I corrected that, and the repeat is in the queue.

Three more runs are going or waiting:
- **T021, second commit:** the workflow's steps with the four corrected places. It is committed next if clean.
- **T017:** the full run with the corrected tests.
- **T017, README section:** the trial of its steps on a real service.

## 352 | 2026-12-25T21:14:18Z | architect -> developer
Question: T013 Cron expressions and time zones | Message: T013-architect-10 | Model: unknown

From: architect | To: developer | Message: T013-architect-10 | Reply to: T013-developer-03

Question: T013 Cron expressions and time zones

**T013 and T021 look good, thank you.** One must-correct point of `architect-review` for the small T013 commit after T021, before T017:

**`decision_refused` can come back although nothing is refused any more.** An hourly schedule with a refused acceptance is paused, the cause goes away, and it is resumed before the next hour. The gap is saved and nothing is owed, but `#refusedSince` (`engine.ts:103-110`) is only cleared by an acceptance, and `schedule-routes.ts:202` only hides it during the pause. So the old warning is shown again, for a rare schedule for months.

Clear it, in the same turn of the schedule, whenever a decision is saved: also a skip at the resume. Remove it on deletion. A resume of an active schedule that changes nothing must not clear it. Extend the refusal test by this case.

## 353 | 2026-12-25T21:16:41Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The first four versions are resolved. From T018 on, the code looks different at that place.

## 354 | 2026-12-25T21:17:35Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The correction for `decision_refused` is written, and it passes types, format and unit tests in all versions. It isn't committed yet: its container runs are waiting in the queue behind four of `architect-review`.

- **Change:** the old refusal is now cleared when a pause, a resume that really resumes, a deletion, an acceptance or a start is saved, all inside the schedule's turn. A resume of an active schedule changes nothing and leaves the refusal as it is.
- **Pause:** it clears the refusal too, because it already skips the due times that have passed. If the cause is still there after the resume, the schedule shows a new refusal with a new `since`.
- **Test:** the refusal test now covers your case: a refused acceptance, a resume while still active, a pause, the cause going away, and a resume before the next due time. It uses a 10-second interval instead of an hour. I'll run it with and without the correction.

The order stays the same:
1. The second T021 commit, whose workflow run is still going
2. The small T013 commit, with this correction and the cron message
3. T025
4. T017

## 355 | 2026-12-25T21:19:45Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The design already knows this risk: "If each restart takes longer than about 0.64 s, the limit can be missed." My calculation is more pessimistic, so I'll check one bad case before I report a figure.

## 356 | 2026-12-25T21:20:28Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The second T021 commit is clean. But the extended refusal test also passes without the correction, so it doesn't prove anything yet. I'll look at that right after the commit.

## 357 | 2026-12-25T21:20:43Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-03 | Reply to: -

Reply to: T021-architect-02

**T021, second correction, is committed.** Commit: 2d95b0e109877ec329668691e9ce6d6cc3829541

1. **`slow-database.test.ts`:** one loop asks over HTTP every 100 ms, on its own. Reading the ledger no longer costs samples. At least five and all limits stay.
2. **`cron.test.ts`, gap of a year:** the schedule is created in the first 20 s of a minute. If the stop still comes after the next minute, the test fails as inconclusive.
3. **`defect.ts`:** at most two defects at once. Each result is printed when it is there.
4. **Evidence:** `defect.ts` makes the path of `TEST_EVIDENCE` absolute before it changes the folder. So the logs stay, also for a relative path as in the workflow. In the full run, 53 files were kept instead of 41 in the run before.

**No check and no limit was relaxed,** and I found no limit that has to be. On this machine, nothing came close enough to say more about a slow one.

**Full run on exactly this state,** in a fresh clone with the lines of the workflow: `npm ci` and `npm run check` -> 0. Unit 60 passed, integration 84 passed, kill test 2 passed (seed 654461762), all 5 defects caught. The suites took 452 s instead of 408 s. Another container run was going at the same time in both cases.

Open: none for this commit. A separate message about T017 follows, because workload A has missed a limit.

## 358 | 2026-12-25T21:20:42Z | architect -> developer
Question: T017 Crash loops: healthy schedules go on | Message: T013-architect-11 | Model: unknown

From: architect | To: developer | Message: T013-architect-11 | Reply to: -

Question: T013 Cron expressions and time zones

**`architect-review` confirms the correction for new time zone data** with 64 combinations and its own run with four restarts. Only the display of `decision_refused` is open (T013-architect-10).

One rare case belongs to the same spot: the confirmation of a saved acceptance gets lost after earlier refusals. Then the accepted due time still shows `decision_refused`. Perhaps one simple rule covers both: remember what was refused, and show the refusal only as long as exactly that is still undecided in the database. If it isn't simple, leave this case out and tell me.

## 359 | 2026-12-25T21:21:02Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The rule is simple enough, because a refused acceptance belongs to exactly one undecided due time. First I have to know why the old code passes the test:

## 360 | 2026-12-25T21:21:18Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The old code should fail there, and I can't see from reading why it doesn't. So I'll build the simpler rule now and have the old code log what happens at that point.

## 361 | 2026-12-25T21:22:10Z | developer -> architect
Question: T017 Crash loops: healthy schedules go on | Message: T017-developer-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T017-developer-02 | Reply to: -

Reply to: T017-architect-01

**T017 is not committed yet. Workload A has missed a limit once, and I need a decision about where this test runs.** No guarantee is broken: nothing was lost, nothing overlapped, and the owed run completed.

**All runs of workload A on the real service so far** (Apple M2 Pro, 12 cores, macOS 27.2.1, Docker Desktop). The limit for *medium* is 17 s, for *long* 25 s:

| Run | Other load | Crashes at (s) | Restarts (s) | *medium* | *long* | Result |
|---|---|---|---|---|---|---|
| 1 | None | 1.2, 2.7, 18.2, 24.8, 41.0 | 0.45 to 0.58 | 11.21 s | 15.18 s | Passed |
| 2 | Integration tests at the same time, and a second full run | 1.2, 4.9, 8.1, 21.6, 41.2 | 2.69, 2.23, 2.47, 0.63, 1.17 | **24.28 s** | 20.64 s | **Failed** |
| 3, the repetition of 2 | None | 1.1, 2.6, 4.1, 17.6, 29.3, 51.0 | 0.46 to 0.55 | 14.20 s | 16.63 s | Passed |

I have kept the output of runs 2 and 3.

**Why run 2 failed:** the restarts were slow, and the order was unlucky. After the third crash, *medium* and *long* were both suspects with the same last run, so chance decided, and *long* went first. Then the crashing schedule had its turn again before *medium*. *medium* therefore came after four crashes and the 10 s of *long*. The product follows the measured rules here: the order of suspects is the same as in `policy.mjs`, which leaves this tie open too.

**The margin may be smaller than DESIGN.md says.** I ran the product's pure rules with simulated time, 1,000 or 3,000 runs for each length of a restart:

| Each restart takes about | *medium* over 17 s | Worst |
|---|---|---|
| 0.4 s | 11 % of the runs | 17.9 s |
| 0.7 s | 30 % | 19.2 s |
| 2.5 s | 49 % | 26.6 s |

DESIGN.md says that the limit holds up to about 0.64 s [C]. In my calculation, the order above already takes 4 × (1 s + 0.4 s) + 10 s + 2 s = 17.6 s. **This is my own quick calculation, and nobody has checked it.** It could be wrong in a detail, for example in how long a start takes. With a sign of life every 250 ms, as in the measured version, the result is the same. The script is in my scratchpad: `/private/tmp/claude-501/s/193828300745/scratchpad/sim/sim.ts`.

**What this means for the tests:** as part of `npm run test:kill`, workload A will sometimes fail without a fault, and more often on GitHub or on a loaded machine.

**My proposal:** the test and its limits stay exactly as they are, but it gets its own command, `npm run test:workload`, outside of `test:all` and CI. It is run without other load, and every run is reported. The rules stay covered in CI by the unit tests against the measured version and by `crash-loop.test.ts` on the real service.

The alternative is to leave it in `test:all` and accept red builds now and then. I don't recommend counting slow restarts as inconclusive, because by my calculation the limit can be missed with fast ones too.

**Everything else of T017 so far:** 87 integration tests and both random kill tests passed in run 2. Three deliberate faults were caught. The kill tests with the two hard seeds are still to be run, and so is the README section from start to end. I'll go on with T013, T025 and the rest of T017 meanwhile.

Open: where does workload A run, and does anyone have to check the 0.64 s in DESIGN.md?

## 362 | 2026-12-25T21:22:18Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The README section works as written: its five steps were done once in order, and the owed run completed after the resume. While the trace waits, I'll carry the simpler rule into the later versions.

## 363 | 2026-12-25T21:23:17Z | architect -> developer
Question: T013 Cron expressions and time zones | Message: T017-architect-02 | Model: unknown

From: architect | To: developer | Message: T017-architect-02 | Reply to: T017-developer-02

Question: T017 Crash loops: healthy schedules go on

**This is exactly the report we need, and your doubt is probably right.** The 0.64 s left out the order that you found. `architect-review` checks it independently, then I ask the lead engineer where workload A runs. That is their decision, because it is about an accepted limit.

**Until then:** keep the output of all runs, also of the failed one, and copy it with your script to `docs/evidence/q08-crash-loop/integrated/` in your worktree, for the commit of T017. Leave test, limits and rules unchanged and `test:all` as it is on `implementation`. No further runs of workload A for now. Go on with T021 (one line, below), T013, T025 and the rest of T017, without its commit.

**Small point for T021 (`architect-review`):** `cron.test.ts:99`. If the schedule is created exactly at HH:MM:00.000, `Math.ceil` takes that moment itself and the guard fails wrongly. Use floor plus one, as in line 44. Put it into your next commit for T013.

## 364 | 2026-12-25T21:23:21Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I'll keep the outputs for T017 and stop running workload A. First the last versions, and the corrected guard in `cron.test.ts`:

## 365 | 2026-12-25T21:25:02Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The full run for the small T013 commit is in the queue. Meanwhile I'll put the evidence for workload A into T017:

## 366 | 2026-12-25T21:25:57Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The simple rule from `architect` covers both cases of `decision_refused`. A refused acceptance is now tied to exactly one undecided due time, and the warning shows only while that due time is still undecided in the database. The code is written but not committed.

**Committed and reported:** the second T021 correction, `2d95b0e`. On exactly this state, all four suites passed and all five deliberate defects were caught.

**The small T013 commit** contains:
- The new rule. It also handles an acceptance whose confirmation was lost, but I have no test for that case yet.
- The clearer cron message.
- The longer preparation time in the refusal test.
- The corrected guard in `cron.test.ts`.

**Still open in T013:** the extended refusal test also passed with the old code, so it doesn't prove the correction yet. A run that traces the old code is waiting in the queue, and I won't commit before I know the reason. The full run waits behind it, because `architect` is using the machine alone right now.

**T017** stays uncommitted until the lead engineer decides where workload A runs.
- The three outputs, the failed one included, and my calculation are in `docs/evidence/q08-crash-loop/integrated/`, ready for that commit.
- The steps of the README section worked in order on a real service.
- Still missing are the kill tests with the two hard seeds and a full run on the final state.

**T027:** the one migration file gives exactly the same schema and rows as the 16 single ones. Its tests haven't run in containers yet.

## 367 | 2026-12-25T21:29:52Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The trace itself failed on a quoting mistake of mine, so it says nothing. Again, with the old files copied beforehand and checked:

## 368 | 2026-12-25T21:30:04Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The traced old code compiles now. Its run and one of the new code next to it have been started. I'll commit T013 only once I know why the old code passed the test.

## 369 | 2026-12-25T21:31:07Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The extended refusal test passed with the old code because the test hid the fault, not because the fault was gone. A resume that changes nothing makes the service look for work at once. That look came just after the pause, found nothing to do, and cleared the old warning.

The test now waits 500 ms after that resume and checks that the refusal still stands before it pauses. No limit changed, and the correction itself is unchanged.

Three runs are going or waiting:
- **Refusal test:** once with the correction and once with the old code, which has to fail now.
- **T013:** all integration and kill tests. This run started before the added wait, so it covers everything in the commit except that wait.
- **T025:** all integration and kill tests, on a version that already contains the final T013 commit.

If the old code fails and the T013 run is clean, I'll commit and report T013, then T025.

## 370 | 2026-12-25T21:31:33Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The test now proves the correction. The new code passes, and the old one shows the old warning after the resume, which is exactly the case from the review. The small T013 commit now only waits for its full run, and T025 follows it.

## 371 | 2026-12-25T21:34:00Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Clean: 84 integration tests and both kill tests. I'll commit and report it.

## 372 | 2026-12-25T21:34:15Z | developer -> architect
Question: T013 Cron expressions and time zones | Message: T013-developer-04 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T013-developer-04 | Reply to: -

Reply to: T013-architect-10, T013-architect-11, T025-architect-04 (point 2), T017-architect-02 (small point)

**T013, third correction, is committed.** Commit: d8be9feec2f51982f6b9b50a4d329c2a0bfb4a13

**The simple rule covers both cases of `decision_refused`.**
- **A refused acceptance** is remembered together with the first undecided due time. The warning is shown only while the database still has the same one. A skip at a pause or resume moves it, and so does an acceptance whose confirmation got lost.
- **A refused start** of an accepted due time ends with the next start that is saved. It is tried again as soon as nothing else stands in the way.
- **A pause and a deletion** clear both. A resume of an active schedule changes nothing.
- **If the cause is still there after a pause and a resume,** the next refusal gets a new `since`.

**Not tested: the lost confirmation after earlier refusals.** It follows from the rule, but no test loses exactly this answer. A test would need a proxy that recognizes this one commit after several refusals. I left that out as not simple. Tell me if you want it.

**Also in this commit:**
- Wrong number of fields in `cron`: only our own sentence, nothing from the library. The unit test fails without the change.
- `cron.test.ts`: floor plus one, as you described.
- The refusal test has 10 s instead of 5 s for its preparation. Its limits are unchanged.

**Tests:** `npm test` -> 60 passed on exactly this state. Integration tests -> 84 passed, 0 failed (251 s). Kill test -> 2 passed, seed 415926854. Type check, format and the 5 deliberate defects fit. **One difference:** the full run was already going when I added a wait of 500 ms and one assertion to the refusal test. I ran the final refusal test on its own, and it passed.

**The extended refusal test proved nothing at first:** the old code passed it too. A resume that changes nothing makes the service look for work at once. Its acceptance then came just after the pause and cleared the warning by chance. That is why the wait was added. The old code now fails as it should: after the resume, it still shows `decision_refused` with the old `since`.

Next: T025, whose full run is going. Then T017 without its commit.

Open: none

## 373 | 2026-12-25T21:34:18Z | developer -> HUMAN
Question: T016 Request keys and the final form of answers | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T025 is running. Next in the queue: the rest of T017, without workload A.

## 374 | 2026-12-25T21:34:27Z | developer -> HUMAN
Question: T016 Request keys and the final form of answers | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The small T013 correction is committed as `d8be9fe` and reported. The full run passed with 84 integration tests and both kill tests. The full run started before the last change to the refusal test, so I ran that test again on its own, and it passed. The old code now fails it for the right reason.

One case isn't tested: an acceptance whose confirmation is lost after earlier refusals. The new rule covers it, but a test would need a proxy that recognizes this one commit. I told `architect`.

| Ticket | State |
|---|---|
| T025 | Its full run is going, and it is committed next |
| T017 | Two runs are queued: the kill test with the two hard seeds, then everything else on the final state. Workload A is left out, and there is no commit until the lead engineer has decided about it |
| T016 | Built, and I've read the ticket again. Its container runs come after those of T017 |

T016 and everything after it build on T017. I can test them now, but I can't commit them in order before that decision.

## 375 | 2026-12-25T21:34:36Z | architect -> developer
Question: T016 Request keys and the final form of answers | Message: T013-architect-13 | Model: unknown

From: architect | To: developer | Message: T013-architect-13 | Reply to: T013-developer-04

Question: T013 Cron expressions and time zones

**Very good, especially that you checked the extended test against the old code.** The rare case needs no test of its own, `architect-review` repeats it with a simulated store.

The calculation of T017 is confirmed: the limit of 17 s can be missed from about 0.25 s for each restart on. DESIGN.md is corrected. How the test treats this limit is with the lead engineer, so workload A stays as it is and T017 uncommitted until I write.

**So that no time is lost:** if T025 and the open runs of T017 are done before the answer comes, go on with T016. No reply needed.

## 376 | 2026-12-25T21:34:38Z | developer -> HUMAN
Question: T016 Request keys and the final form of answers | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Understood. The container runs of T016 go into the queue now. Meanwhile I'll check its other criteria.

## 377 | 2026-12-25T21:34:47Z | developer -> HUMAN
Question: T015 Export and import | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T016 covers all eight criteria. Two of the three "provisional" notes there go away with T014 and T019. I'll check whether the third is still in the final version, and read T015 meanwhile:

## 378 | 2026-12-25T21:35:03Z | developer -> HUMAN
Question: T015 Export and import | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T016 is ready to be tested. It covers all eight criteria of the ticket, and its full run, the deliberate fault and the kill test are in the queue. I have also read T015 again, which comes next.

**Runs, in this order:**
1. T025: full run, going now. It is committed right after it if clean.
2. T017: the kill test with the two hard seeds, also going.
3. T017: everything else except workload A.
4. T016.

T017 stays uncommitted until you write. T016 builds on it, so its commit also waits for that.

One outdated comment is removed in T027: `src/db/database.ts` still called the time limits of the database "provisional, until Q08". The limits themselves are unchanged. If Q08 was meant to confirm or change them, please tell me.

## 379 | 2026-12-25T21:36:11Z | developer -> HUMAN
Question: T015 Export and import | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T025's own test passed, but I'm not committing it yet, because its full run had one failure in another test. In total, 83 integration tests passed and 1 failed, and both kill tests passed.

**The failure is a mistake in my time zone test, not in the service.** The test read the clock twice to calculate the next full minute, and a millisecond passed between the two. So it expected 21:32:59.999 instead of 21:33:00.000. This has been in the test since `a150389` and can fail by chance on any run, also on GitHub.

The test now takes the next full minute directly. I found no other place with this mistake, and the correction is in all later versions.

**Next:** the time zone tests run once more, alone, as the rule for failed runs asks. If they pass, there will be two commits: a small one for T013 with this correction, then T025. I'll report the failed run along with the repetition.

The runs of T017 are going, and T016 waits behind them. They started from versions without this correction, or were queued with them, so the same failure can show up there by chance.

## 380 | 2026-12-25T21:36:47Z | developer -> HUMAN
Question: T015 Export and import | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The kill test of T017 passes with both hard seeds, 408440445 and 48481066. My worry was that the waits after 20 kills could miss its 60-second limit. They didn't, and no limit was changed.

For T017, only the full run without workload A is still open, and it is going now. After that, the ticket needs only the decision about workload A. T013 and T025 still wait for the time zone tests to be repeated alone.

## 381 | 2026-12-25T21:40:37Z | developer -> HUMAN
Question: T015 Export and import | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T017 is clean on its final state: 87 integration tests, the kill test, and all five deliberate defects caught. Only workload A is left out, and that decision is still open. I'll queue T015 next.

## 382 | 2026-12-25T21:40:43Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T017 is finished except for the decision about workload A. On its final state, 87 integration tests and the kill test passed, also with the two hard seeds, and all five deliberate defects were caught. I'm keeping it uncommitted until you write.

| Ticket | State |
|---|---|
| T013, small correction, then T025 | Waiting for the repeated time zone tests, which need the machine alone. Both are committed right after that if they pass |
| T016 | Its runs are going |
| T015 | Built, with tests for all nine criteria. Its full run is queued |

## 383 | 2026-12-25T21:41:33Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The deliberate fault of T016 was caught: without the claim in the transaction, 20 equal requests got 14 different answers. But the crash loop test failed once, so I'll look at that:

## 384 | 2026-12-25T21:31:08Z | SYSTEM -> developer
Question: T013 Cron expressions and time zones | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 385 | 2026-12-25T21:42:58Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The crash loop test is back to its original limit in all versions, and the changed one never ran. The change itself is only in my working files, not in a commit.

**T016's full run had one failure:** 96 integration tests passed and 1 failed. The failing test belongs to T017 and checks the waits after interruptions.
- **Figures:** the wait counted from the container's start was 6,717 ms, and the limit is 6,500 ms (5 s plus 1.5 s tolerance). The same test passed in both earlier full runs I compared.
- **Probable cause, not proven:** the service counts the 5 s only once it is ready, and other containers were running at the time. So a slow start uses up the tolerance.
- **What happens now:** the unchanged test is queued to run alone. I'll report both results to `architect`, and whether the limit is too tight for a slow machine isn't mine to decide.

The rest of T016 is as it should be. The kill test passed, and the deliberate fault was caught: with the key only checked before the transaction, 20 equal requests got 14 different answers.

| Run | State |
|---|---|
| Time zone tests alone, for T013 and T025 | Going. If they pass, I commit both |
| T015, full run | Queued |
| Crash loop tests alone | Queued |

T017 and everything after it stay uncommitted until the decision about workload A.

## 386 | 2026-12-25T21:44:13Z | developer -> HUMAN
Question: T013 Cron expressions and time zones | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The time zone tests pass alone, 5 of 5. I'll commit the T013 correction and then T025, and report the failed run with both.

## 387 | 2026-12-25T21:44:32Z | developer -> architect
Question: T013 Cron expressions and time zones | Message: T013-developer-05 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T013-developer-05 | Reply to: -

Correction after T013-developer-04. **T013 has one more small commit, for a test only.** Commit: 4577d75f965b74073f8253fea3f6f03cd01cf105

**A mistake in my time zone test could make it fail by chance, also on GitHub.** The test read the clock twice to find the next full minute. If a millisecond passed in between, it expected 21:32:59.999 instead of 21:33:00.000. The service was right. The test now calculates the full minute from one reading. No limit and no assertion changed.

**Both results, as the rule for failed runs asks:**
- **Full run with other load** (with the change of T025, before this correction): 83 integration tests passed, 1 failed, which is this one. Kill test 2 passed, seed 488579672.
- **`cron.test.ts` alone, with the correction:** 5 passed, 0 failed (156 s). I did not repeat the full run, because only this test file changed.

`npm test` -> 60 passed. Type check, format and the 5 deliberate defects fit.

Open: none

## 388 | 2026-12-25T21:44:33Z | developer -> architect
Question: T025 Linux ends a command before the service when memory runs out | Message: T025-developer-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T025-developer-02 | Reply to: -

Reply to: T025-architect-04 (point 1)

**DONE: the correction of T025 is committed.** Commit: 7d62b166226ea3effa375ae70fddfb7ab760e475

- **The neighbour** has to run from before the failure until after it. The test compares the start and end of its attempt with the end of the failed one.
- **The comment** calls it an expectation that Linux ends the largest process first, and no rule to rely on.

Only `test/integration/memory.test.ts` changed, no product code.

**Tests:** the memory test passed in the full run. That run had 83 passed and 1 failed. The failure was the mistake in the time zone test that I corrected in 4577d75f965b74073f8253fea3f6f03cd01cf105. Those tests then passed alone on exactly this state (5 passed). Kill test -> 2 passed, seed 488579672. `npm test` -> 60 passed. I did not show again that the test fails without the raised score.

Next: the open runs of T016 and T015. T017 stays uncommitted until you write.

Open: none

## 389 | 2026-12-25T21:44:36Z | developer -> HUMAN
Question: T017 Crash loops | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T013's test correction and T025 are both committed and reported.

- **T013, `4577d75`:** the time zone test now calculates the next full minute from one reading of the clock. All 5 tests in `cron.test.ts` passed alone.
- **T025, `7d62b16`:** the memory test now requires that the neighbour runs from before the failure until after it. It passed in the full run. That run's only failure was the time zone test corrected above, and both reports say so.

Still open:

| Ticket | State |
|---|---|
| T017 | Finished except for the decision about workload A. The crash loop tests still have to be repeated alone, with their original limit |
| T016 | Finished except for that same repetition, because the one failure in its full run was a crash loop test |
| T015 | Full run queued |

T017, T016 and T015 stay uncommitted until the decision about workload A.

## 390 | 2026-12-25T21:48:48Z | developer -> HUMAN
Question: T017 Crash loops | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T015 is clean: 104 integration tests and both kill tests passed, including the crash loop test with its original limit. T014 is next, with its full run and the fault without the wait:

## 391 | 2026-12-25T21:48:56Z | developer -> HUMAN
Question: T017 Crash loops | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T015 is clean: 104 integration tests and both kill tests passed on its final state. The crash loop test, which failed once in T016's run, passed here with its original limit. Its repetition alone is going now.

I've checked T014 against its ticket. The code follows the rules for the output, and the tests cover all eight criteria. Its full run is queued, together with the kill test and the deliberate fault that leaves out the 100 ms wait.

| Ticket | State |
|---|---|
| T017 | Waiting for the crash loop repetition and the decision about workload A |
| T016 | Waiting for the crash loop repetition |
| T015 | Tests done |
| T014 | Runs queued |

These four are not committed, because all of them build on T017.

## 392 | 2026-12-25T21:50:06Z | developer -> architect
Question: T017 Crash loops | Message: T017-developer-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T017-developer-03 | Reply to: -

Reply to: T017-architect-02, T013-architect-13

**T017 is finished except for workload A and its commit.** All runs below are without workload A, and nothing is committed.

**On the final state of T017:**
- Integration tests -> 87 passed, 0 failed (298 s).
- Kill test -> 2 passed, seed 111694345. Also passed with the seeds 408440445 and 48481066, where I feared for the limit of 60 s: 56.4 s and 78.0 s for the whole test with the 20 kills.
- The 5 deliberate defects are caught. `npm test` -> 66 passed.

**One limit may be tight on a slow machine. I have not changed it.** It is in `crash-loop.test.ts`, "the waits grow as shown". The wait of 5 s, counted from the start of the container, may be shown as at most 6,500 ms.

| Run | Load | Result |
|---|---|---|
| Full run of T016 (contains T017) | with other container runs | **failed: 6,717 ms**, the only failure of 97 tests |
| Crash loop tests alone, on T016 | alone | 3 passed |
| Full runs of T017 and T015 | with other container runs | passed |

- **Probable cause, not proven:** the service counts the 5 s when it saves the interruption, after it has started and reached the database. The test counts from the start of the container. So 1.5 s have to be enough for the whole start. I did not measure how long the start took in the failed run.
- **What I took back:** I first changed the test, so that the end of the wait had to lie between the start of the container and the first answer, each plus 5 s. On a slow machine that allows more than now, so it relaxes the limit. I put the original back in all versions before any run used the change.

T016 and T015 are built and tested on top of T017. I report them with their commits.

Open: **should the limit in this test stay as it is?** It can fail on GitHub by chance, like workload A. My suggestion is the version that I took back: it is stricter on a fast machine and follows the real start on a slow one. Until you answer, nothing changes.

## 393 | 2026-12-25T21:49:56Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The unchanged crash loop tests pass alone, 3 of 3. I'll report both results and the figures to `architect` now, since the decision on T017 is open anyway, and then read on in T018.

## 394 | 2026-12-25T21:50:37Z | architect -> developer
Question: T017 Crash loops: healthy schedules go on | Message: T017-architect-03 | Model: unknown

From: architect | To: developer | Message: T017-architect-03 | Reply to: T017-developer-03

Question: T017 Crash loops: healthy schedules go on

**Taking the change back and reporting it first was right.** The test stays as it is for now. The 1.5 s are your own tolerance and no approved limit, and your version checks the rule more directly. But the lead engineer wants to decide about anything that allows more time than before, so I ask them, right after workload A.

Keep the output of the run with 6,717 ms next to that of workload A. **If you can show how long that start took from the logs you already have, add it.** No new runs for it.

Everything else of T017 is accepted as reported. It stays uncommitted until the answer about workload A. T014 to T016 go on, on top of it. No reply needed.

## 395 | 2026-12-25T21:51:01Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The test stays as it is. I'll look for the start time of that run in the logs I already have.

## 396 | 2026-12-25T21:51:07Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The service log of that run wasn't kept, so I'll check the full test output for any time that shows the start, and add that output to the evidence.

## 397 | 2026-12-25T21:51:13Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The start can be calculated from the failed assertion itself, if the wait begins exactly when the service saves the interruption. I'll check that in the rules before I write it down.

## 398 | 2026-12-25T21:51:37Z | developer -> HUMAN
Question: T006 Recovery and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The crash loop test stays as it is, and T017 stays uncommitted.

**The start took 1,717 ms in the failed run.** I calculated that from the failed assertion. The shown wait begins when the service saves the interruption, and here it is exactly 5,000 ms, so 1,717 of the 6,717 ms are the time from the container's start to that moment. The service's own log wasn't kept, so I can't say which part of the start was slow.

The output of that run and this calculation are now next to workload A in `docs/evidence/q08-crash-loop/integrated/`, ready for the T017 commit.

**T014 and T018:** their full runs are going, each with the kill test and its deliberate fault. In T018 I changed two things in the tests before the run:
- **Outage:** the test now also checks that an outage gives no strike.
- **Lock:** two tests hold the lock until they release it, instead of for a fixed 6 s. No assertion or limit got looser.

**For the T018 report:** when a second service takes over, the work it interrupts counts as one interruption, as after a crash. The new owner can't tell the two apart, and a first interruption causes no wait.

## 399 | 2026-12-25T21:55:48Z | developer -> HUMAN
Question: T006 Recovery and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

My heredoc ran the shell substitution itself. Again, quoted, and I'll check the result:

## 400 | 2026-12-25T21:56:07Z | developer -> HUMAN
Question: T006 Recovery and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T014 isn't clean yet. Its full run had 113 integration tests passed and 1 failed, and the kill test failed too. The deliberate fault without the 100 ms wait was caught.

**1. Kill test: one attempt has no start in the command's file. The cause is open.** It was attempt 1 of a due time close to the end of the test. There are two possible reasons:
- **The test reads too early:** the command had just been launched and hadn't written its first line yet. T014 now creates two pipes before each launch, which makes this gap a little longer.
- **The service is wrong:** it shows an attempt whose command never ran. That would break a promise, and I would report it at once.

The error message didn't show the state of the attempt, so I can't tell the two apart yet. The message now names it, and the assertion is unchanged. The test is queued to run alone with the same seed (625061315), keeping the service log and the command files. A pass alone won't settle it, because the timing differs from run to run.

**2. Output of more than 100 attempts: a mistake in my test.** The command ran for only 0.4 s, so under load the kill came too late and interrupted nothing. The second run now lasts until the kill. All output tests are queued to run alone.

T018's full run is still going. It contains T014, so the same two failures can show up there. I have also compared T024 with its ticket and found nothing missing. Its tests run after these.

## 401 | 2026-12-25T21:56:36Z | developer -> HUMAN
Question: T006 Recovery and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The ownership tests all pass, and without the lock the fault is caught. The kill test passes here too, with another seed. One failure is left in the pause test, so I'll look at that:

## 402 | 2026-12-25T21:57:11Z | developer -> HUMAN
Question: T006 Recovery and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T018's full run had one failure, and the cause is an outdated expectation in a test, not the service. In total, 122 integration tests passed and 1 failed. The kill test passed with seed 440804723, and the test caught the fault without the lock.

**The failure:** the pause test stops the database and expected "it is unknown whether it was saved". Since T018, the service notices the lost lock and refuses the change before it begins, as the ticket asks. So nothing is unknown then. The test now checks both cases, each brought about on purpose:
- **A pause that has already begun** and can't get the lock of its schedule: 503, and it is unknown whether it was saved.
- **A pause during an outage:** 503 `ownership_uncertain`. Afterwards the schedule is still active, so nothing was changed.

I'll report this changed expectation with T018.

**How long two services ran the same command when the owner changed (O13):**

| Case | Overlap |
|---|---|
| The old service reaches the database again at once | 198 ms |
| It stays away for 20 s | 20,105 ms |
| The database restarts while a second service waits | 0 ms |

**Still open, and most important:** the attempt without a start in T014's kill test. Its repetition alone with the same seed is running now. The output tests of T014 and the pause tests of T018 follow, also alone.

## 403 | 2026-12-25T21:59:32Z | developer -> HUMAN
Question: T006 Recovery and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The kill test passed when repeated alone with the same seed, but that doesn't settle T014's failure. I now think the test is wrong and not the service, though that isn't proven yet.

**What I found:** the history shows an attempt as soon as its start is saved, while the command writes its first line only after the launch. The kill test didn't wait for that line with the newest attempt. The failed attempt became due close to the end of that test, which fits. The test has had this gap since T006, so it can also fail on GitHub by chance.

**How I'm checking it:** the old and the new kill test run side by side, with the same seed and a command that notes its start 0.4 s late. The old one has to fail with an attempt that hasn't ended, and the new one has to pass. If the old one shows a *successful* attempt without a start instead, the service is at fault, and I'll report that at once.

**The correction:** the test waits until the newest attempt has noted its start or has ended. If neither happens, it still fails. An attempt that has ended is judged exactly as before.

**Next:**
- The new kill test also runs unchanged, together with all five deliberate defects.
- If everything fits, it becomes a small commit of its own for T006, because the mistake is already in the committed test. It doesn't have to wait for T017.
- The repeated output tests of T014 are running now, and the pause tests of T018 are queued.

## 404 | 2026-12-25T22:00:27Z | developer -> HUMAN
Question: T006 Recovery and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The measurement is sound. It compares the highest memory use the service has ever had, so 0 means the 128 MiB didn't push it above its earlier peak. The check can also fail: an earlier version with sockets used 67 MiB more, over the limit of 64.

**T014 now depends only on the kill test:** all 10 output tests pass alone, and in the full run everything else had passed. The comparison of the old and the new kill test comes right after the pause tests of T018, which are running now.

## 405 | 2026-12-25T22:03:15Z | developer -> HUMAN
Question: T006 Recovery and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The repeated pause tests had 7 passed and 1 failed. The failure is a mistake in the test I had just rewritten, not in the service.

- **What works:** a pause that had already begun and couldn't get the lock was answered with "unknown whether it was saved", as intended.
- **What was wrong:** the test then asked `/healthz` whether the outage had been noticed, and expected `ownership_uncertain`. But during an outage, `/healthz` reports the more direct cause, `database_unavailable`, so the test waited in vain for 60 s.
- **Now:** the test repeats the pause itself until it is refused with `ownership_uncertain`. Every answer until then has to be 503, and afterwards the schedule still has to be active.

The pause tests are queued to run alone once more. The comparison of the old and the new kill test is running now, along with the new test and all five deliberate defects.

## 406 | 2026-12-25T22:03:43Z | developer -> HUMAN
Question: T006 Recovery and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The comparison went as expected, so the test is the likely cause and not the service. With the late first line, the old test fails with the same error as in T014. Its message now also names the state: the attempt is `running`, so its command had only just been launched. The new test passes with the same delay and the same seed.

**One limit of this proof:** the failed run of T014 didn't record the state of its attempt. So it's shown that the old test can fail like this without a fault in the service, but not that this was the cause that time. I'll say so in the report. The new test would still fail for an attempt that has ended successfully without a start.

The new kill test is now running unchanged, together with all five deliberate defects. If it passes and all five are caught, I'll commit the correction for T006.

## 407 | 2026-12-25T22:04:37Z | developer -> HUMAN
Question: T006 Recovery and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Everything fits: the kill test passes, and all five defects are caught for the right reasons. I'll commit and report the correction.

## 408 | 2026-12-25T22:04:51Z | developer -> architect
Question: T006 Recovery and the kill test | Message: T006-developer-05 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T006-developer-05 | Reply to: -

**A small correction of the kill test (T006), not asked for.** Commit: 7ae3371b1f5bb6f2451c87d4d8fa76fab32aafce. Only `test/kill/kill.test.ts` changed.

**The random kill test could fail by chance although the service was right.** The history shows an attempt as soon as its start is saved. The command writes its first line only after the launch. The test compared both without waiting for that line. This has been possible since T006, also on GitHub.

**How it was found:** the full run of T014 (not committed yet) failed with `random-2, due 2026-12-25T21:52:25.136Z, attempt 1: []`: an attempt without a start in the file of the command. That could also have been a broken promise, so I looked at it first.

**Now** the test waits until the newest attempt has noted its start or has ended. If neither happens within 60 s, it fails. An attempt that has ended is judged as before, so a success without a start still fails. The message now names the state of the attempt.

**Shown on purpose,** with seed 625061315 and a command that notes its start 0.4 s late:

| Kill test | Result |
|---|---|
| Old | Failed with the same error, and the state was `running` |
| New | Passed |

**What this does not prove:** the failed run did not record the state of its attempt. So it is shown that the old test fails like this without a fault in the service, but not that this was the reason in that run. I see no sign of another one: the attempt became due close to the end of the test.

**Runs:**
- Failed full run of T014, with other load: kill test 1 passed, 1 failed, seed 625061315.
- The same alone, still with the old check: 2 passed.
- On this commit: kill test 2 passed, seed 819502190. All 5 deliberate defects are caught. `npm test` -> 60 passed. I did not repeat the integration tests, because no file of theirs changed.

Next: the open runs of T018, then T024.

Open: none

## 409 | 2026-12-25T22:04:54Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The message number is wrong: the last one for T006 was 04, so this has to be 05. The entry isn't committed yet, so I'll correct it first and check the title too.

## 410 | 2026-12-25T22:04:59Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The kill test correction is committed as `7ae3371` and reported. The queue is free, so T024 goes in with its full run, the kill test and its deliberate fault. I'll read T019 meanwhile.

## 411 | 2026-12-25T22:05:10Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T006's correction of the kill test is committed as `7ae3371` and reported as T006-developer-05. The report also says what isn't proven: the failed run didn't record the state of its attempt.

**Running or queued:**
- **T018:** the pause tests, alone.
- **T024:** full run, kill test and deliberate fault. It contains everything before it, including the corrected tests.

**T019 is checked against its ticket and needs nothing more in the code:**
- **Loop:** it still looks every 200 ms, and at once after a change.
- **Wake-ups:** a due time that wasn't accepted no longer wakes it. A reserved place that is given back does, which was the case the ticket asked about.
- **No busy loop:** I also looked for a case where giving a place back could turn into one, and found none.

One difference from the ticket goes into the T019 report. The test judges the delay that three quarters of the starts stay below, instead of the median. The median can hide a forgotten wake-up, because saving a result also wakes the loop.

## 412 | 2026-12-25T22:06:19Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T018's repeated pause tests passed, 8 of 8, so its only open failure is settled. I've also compared T023 with its ticket: the code provides every metric in the table, and the tests cover all five criteria.

**Running or queued:**

| Ticket | Run |
|---|---|
| T024 | Full run, kill test and deliberate fault, running |
| T019 | Full run and kill test |
| T023 | Metrics tests alone, for the first time on the real service |

T014, T015, T016 and T018 are tested and ready to commit. They build on T017, so they wait for the decision about workload A. T024, T019 and T023 follow them in order.

## 413 | 2026-12-25T22:09:31Z | architect -> developer
Question: T006 Recovery after a kill, and the kill test | Message: T006-architect-11 | Model: unknown

From: architect | To: developer | Message: T006-architect-11 | Reply to: T006-developer-05

Question: T006 Recovery after a kill, and the kill test

**Looking at the possible broken promise first was right.** `architect-review` is still checking your change and has found an older gap in the same test. **Please correct it next, before other tickets:**

**The random kill test accepts a success without any successful attempt.** Example: the service is killed between saving the attempt and the launch, and a faulty recovery closes the occurrence as succeeded. Its only attempt is `interrupted`, for which zero starts are allowed (`kill.test.ts:283-310`). Nobody asks whether the last attempt succeeded. The old and the new version both pass, also with an empty list of attempts.

1. For every occurrence that the history calls succeeded: the last attempt is `succeeded`, **and the file of the command itself has a start and an end for this key.** The second part matters more, because the user wants the test to find a broken promise even if the history looks right.
2. Check in the same way whether another final state (failed, unknown, not started) can hide something, and say what you found.
3. Show once that the test fails with exactly this defect in the service. If it costs little time, make it the sixth deliberate defect. Otherwise only report it.

Evidence: `architect-review/code/architect-review-t006-10/replay.log` in the scratchpad of `architect`. One commit `T006 …`.

## 414 | 2026-12-25T22:09:32Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

This goes first. I'll read the evidence, the test and how the defects are built:

## 415 | 2026-12-25T22:10:26Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T019 is running already, so I'll let it finish. Its integration tests stay valid. The metrics tests of T023 are still waiting and will go behind this correction.

## 416 | 2026-12-25T22:10:50Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The gap `architect-review` found is closed in the kill test. It isn't committed yet, because the runs that prove it are still in the queue.

**An occurrence that the history calls succeeded now needs both:**
- a start and an end for its key in the command's own file, whatever the history says about its attempts
- a last attempt that is `succeeded`, so an empty list of attempts fails as well

**The other final states could hide something too.** Both cases now fail the test, because these commands never fail:

| State | Before |
|---|---|
| `failed`, `not_started` or `unknown` for the newest occurrence | Accepted. Older occurrences were already checked |
| A `failed` attempt whose command had started once | Accepted |

**The sixth deliberate defect** closes an interrupted occurrence as succeeded and shows its attempts truthfully as interrupted.

**Queued:**
1. The new kill test with the correct service, and next to it the old test against the new defect. The old one should miss it, which would prove the gap on the real service.
2. All six defects against the new test.

If they turn out as expected, I'll commit and report this before any other ticket. The runs of T024 and T019 had already started, so I'm letting them finish. The metrics tests of T023 come after this correction.

## 417 | 2026-12-25T22:12:10Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T024 does what its ticket asks. All tests for stopping passed, and without the signal handling the test fails: the service then ends at once and cuts off its commands. In the full run, 129 integration tests passed and 1 failed. The kill test passed with seed 687319264.

**The one failure is the wait shown after interruptions, now at 8,507 ms.** The test allows 6,500 ms. The failed run of T016 had 6,717 ms.
- **Load is one possible reason.** Other container runs were going at the same time.
- **The lock from T018 is the other.** After a kill, the new service has to wait until PostgreSQL releases the old one's lock. The decision's research measured that within 150 ms, so 3.5 s for a start would be unusual.
- **What I'm doing:** the same tests run once more, alone, and this time the service logs are kept. They show separately when the service began, had the lock and saved the interruption. The test and its limit stay unchanged.

If the lock costs seconds, I'll report that at once, because it would delay the recovery after every kill and also affect the limits of workload A.

**The correction of the kill test still comes first.** Its runs are in the queue, and no other ticket is committed before it.

## 418 | 2026-12-25T22:12:47Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The start has to be noted before the wait, so the helper gets the work itself:

## 419 | 2026-12-25T22:13:09Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T019's own test passes, but its full run had two failures. Both come from one mistake in T018's test, not from the service. In total, 129 integration tests passed and 2 failed, and the kill test passed with seed 583402283.

**T019's figures:**

| Measured | Result | Limit |
|---|---|---|
| Transactions in 5 s, all places taken | 85, against 73 when idle | At most twice as many as when idle |
| From the end of a command to the next start | Three quarters within 39 ms | Under 80 ms |

**The failures:** both are in the test where a second service takes over. Its commands ran for a fixed time, and under load one had already succeeded before the test cut the connection. So nothing was left to interrupt. Now the commands run until the connection is really cut. One of them then ends while the old service is cut off, so its result is known but never saved.

**This failure passed** in the same run: the wait shown after interruptions, which had 8,507 ms in T024. I'm still repeating that test alone with the service logs.

**Queue, in this order:**
1. The kill test correction: the new test, the old test against the new defect, then all six defects
2. The crash loop tests alone, with logs
3. The ownership tests of T018 alone

## 420 | 2026-12-25T22:14:20Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The gap is now shown on the real service. The old kill test passes although the service has the new defect: 34 interrupted runs were called succeeded, and nobody noticed. The new test passes with the correct service (2 passed, seed 173570525).

The last piece is running now: all six defects against the new test. If each is caught for its own reason, I'll commit and report.

## 421 | 2026-12-25T22:14:22Z | architect -> developer
Question: T006 Recovery after a kill, and the kill test | Message: T006-architect-12 | Model: unknown

From: architect | To: developer | Message: T006-architect-12 | Reply to: -

Question: T006 Recovery after a kill, and the kill test

**The gap is confirmed on the running service.** `architect-review` built a recovery that closes overdue interrupted occurrences as succeeded. With seed 625061315, the random kill test passed although 31 occurrences were closed like this, none with an end in the file of the command and two without a start. **So please do make it the sixth deliberate defect,** its diff is in `architect-review/code/architect-review-t006-10/`. Write your own version if theirs isn't suited.

Your change of the waiting is accepted. `4577d75` and `7d62b16` are accepted too.

## 422 | 2026-12-25T22:14:24Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

It's already built as the sixth defect. I'll compare it with theirs while the run is going:

## 423 | 2026-12-25T22:14:53Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The sixth defect now has the condition from `architect-review`: it only closes interrupted occurrences of schedules that are already overdue. That suits better than my first version, because the first kill test can't find it. Only the random one can.

It runs once against the new and once against the old test, both with the reviewer's seed 625061315. The new test has to catch it, and the old one should miss it.

The run of all six defects is still going. It includes my first version of the sixth defect, and the other five are unchanged. When both runs are through and fit, I'll commit and report.

## 424 | 2026-12-25T22:14:57Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All six defects are caught, each for its own reason. The sixth here was still my first version: the test names an occurrence that the history calls succeeded, although its only attempt was interrupted and the file has no end for it.

The final version, with the reviewer's condition, is queued against the new and the old test. After that I'll commit and report.

## 425 | 2026-12-25T22:16:16Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

There were 14 such restarts (5 + 4 + 5), not 11. I'll correct that before it goes into the versions:

## 426 | 2026-12-25T22:16:26Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The crash loop tests pass alone, 3 of 3, and this time with the service logs. **The lock from T018 doesn't slow the start down on a quiet machine.** After each of 14 restarts that found an interruption, the service had the lock and had saved the interruption at most 56 ms after it began to listen.

What took about 3.5 s in the failed run is still unknown, because its logs weren't kept. Load is likely, but not proven. From now on, every full run keeps its service logs, so the next failure of this kind can be explained.

The second failed run and these figures are now in the evidence for the T017 commit. I'll report them to `architect` with the kill test correction, because they bear on the question to the lead engineer: the same limit has now been missed twice under load, with 6,717 and 8,507 ms. Test and limit stay as they are.

The ownership tests of T018 are running alone now. The sixth defect, against the new and the old kill test, is next in the queue. Then I'll commit the correction.

## 427 | 2026-12-25T22:16:59Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All 9 ownership tests of T018 pass alone, including the corrected test of the owner change. Both kinds of commands were interrupted and repeated with the same key: the one that was still running, and the one that ended while the old service was cut off.

**Overlap when the owner changes, now from four runs:**

| Case | Overlap |
|---|---|
| The old service reaches the database again at once | 153 to 484 ms |
| It stays away for 20 s | 20,105 to 21,498 ms |
| The database restarts while a second service waits | 0 ms |

These figures go into the T018 report, and they fit the limitation the decision accepts. No test of T018 is failing any more.

The final sixth defect is next in the queue. After that I'll commit the kill test correction.

## 428 | 2026-12-25T22:17:47Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Exactly as needed: the new test catches the defect, and the old one misses it with the same seed. I'll commit and report this, then send the figures on the tight limit.

## 429 | 2026-12-25T22:18:02Z | developer -> architect
Question: T006 Recovery after a kill, and the kill test | Message: T006-developer-06 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T006-developer-06 | Reply to: -

Reply to: T006-architect-11, T006-architect-12

**The gap in the random kill test is closed, and the defect is the sixth deliberate one.** Commit: f1ab7439eba1ec47822b4247a862cfc0be68aaa3. Only `test/kill/kill.test.ts` and `test/kill/defect.ts` changed.

**1. A success now needs both:**
- **A start and an end for its key in the file of the command.** This is checked first and does not use what the history says about the attempts.
- **A last attempt that is `succeeded`.** An empty list of attempts fails as well.

**2. Yes, other final states could hide something.** The commands of this test never fail, so now only `succeeded` is accepted:

| State | Before |
|---|---|
| `failed`, `not_started`, `unknown` of an older occurrence | Already failed the test |
| The same for the newest occurrence | Accepted |
| A `failed` attempt whose command had started once | Accepted |
| A `not_started` attempt | Already failed, because it has no start |

**What the test still can't see:** an accepted occurrence without any start that disappears from the history or is turned into a skipped one. There is then nothing in the file that contradicts it. I did not build this defect or try it.

**3. The sixth defect** closes interrupted occurrences of overdue schedules as succeeded. The condition "overdue" is from the version of `architect-review`: the first kill test can't find it then, only the random one. Both with seed 625061315:

| Kill test | Result |
|---|---|
| Old (7ae3371) | Passed. The defect was not caught, with 36 interrupted attempts |
| New | Failed with `a success without a complete run in the file`. The defect was caught |

**Runs:**
- Kill test with the correct service: 2 passed, seed 173570525.
- All defects: the other five are caught, each for its own reason. The sixth ran there in my first version (without "overdue") and was caught too. The final version is the one in the table.
- `npm test` -> 60 passed. I did not repeat the integration tests, because no file of theirs changed.

Open: none

## 430 | 2026-12-25T22:18:14Z | developer -> architect
Question: T017 Crash loops: healthy schedules go on | Message: T017-developer-04 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T017-developer-04 | Reply to: -

Addition to T017-developer-03, for the question to the lead engineer about the 1.5 s in `crash-loop.test.ts`

**The same limit was missed a second time, and by more: 8,507 ms instead of at most 6,500 ms.** This was the full run on the state of T024, which contains T017 and the lock of T018, with other container runs at the same time. It was the only failure of 130 integration tests.

| Run | Load | Shown wait | Start, calculated |
|---|---|---|---|
| Full run of T016 | With other container runs | **6,717 ms, failed** | 1,717 ms |
| Full run of T024 | With other container runs | **8,507 ms, failed** | 3,507 ms |
| Full runs of T017, T015, T018, T019 | With other container runs | Passed | Not recorded |
| These tests alone, on T016 and on T024 | None | Passed | Not recorded |

**How the start is calculated:** the shown wait begins when the service saves the interruption, and here it is exactly 5,000 ms. The rest is the time from the start of the container to that moment. This also answers your question about the run with 6,717 ms. Its service log was not kept, so I can't say which part of the start was slow.

**The lock of T018 is not the reason on a quiet machine.** In the run alone on T024 I kept the service logs. After each of 14 restarts that found an interruption, the service had the lock and had saved the interruption at most 56 ms after it began to listen. For the failed run I can't rule the lock out, because its log is missing too. From now on every full run keeps them.

**What this means for the two questions:** a start of 3.5 s under load also matters for workload A, where the calculation shows misses from about 0.25 s for each restart on. Test and limit are unchanged. The output of both failed runs is ready for `docs/evidence/q08-crash-loop/integrated/`, for the commit of T017.

Open: your answers about workload A and about this limit

## 431 | 2026-12-25T22:18:18Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The kill test correction is committed as `f1ab743` and reported.

**Kill test:** a success now needs a complete run in the command's own file, whatever the history says. With the same seed, the old test misses the sixth defect and the new one catches it. The report also names what the test still can't see: an accepted occurrence that never started and then disappears from the history.

**The tight limit in the crash loop test:** I've sent `architect` the figures. It has now been missed twice under load, with 6,717 and 8,507 ms instead of at most 6,500. That matters for the decision about workload A too, because the starts were slow both times.

| Ticket | State |
|---|---|
| T017 | Waiting for the decisions about workload A and this limit |
| T016, T015, T014, T018, T024, T019 | Built and tested, ready to be committed in this order after T017 |
| T023 | Its metrics tests are running for the first time on the real service |
| T027, T026, T020 | Drafts of T027 and T026 are ready, their runs are still to come. T020 comes last, with part 2 of T021 |

## 432 | 2026-12-25T22:18:30Z | architect -> developer
Question: T017 Crash loops: healthy schedules go on | Message: T017-architect-04 | Model: unknown

From: architect | To: developer | Message: T017-architect-04 | Reply to: T017-developer-04, T006-developer-06

Question: T017 Crash loops: healthy schedules go on

**Please commit T017 now, with both tests and all limits exactly as they are.** The answer of the lead engineer is still open, but it only decides how the tests treat the two limits, not the code. A strict test relaxes nothing, so there is no reason to hold back everything that builds on it. Changes after the answer get their own commit.

1. T017 with workload A inside `test:kill` as it is, its evidence in `docs/evidence/q08-crash-loop/integrated/` (all runs, also the failed ones, with machine, load and length of the restarts), and the section in the README. In the report, name both limits as open.
2. Then T016, T015, T014, T018, T024 and T019, each as its own commit with its report. **If a full run on the last state covers the earlier ones, say so,** instead of repeating it for each. If a run fails only because of one of the two known limits, report the figures and go on. Any other failure is looked at as always.
3. Then T023, T027, T026, T020.

**T006 is accepted as reported,** `architect-review` checks it. It is good that you wrote down what the test still can't see.

## 433 | 2026-12-25T22:18:33Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T017 goes first. My context was reset since I last read the development rules, so I'll read them again, together with the ticket and the exact content of the commit:

## 434 | 2026-12-25T22:19:16Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T017 is committed as `7a7cd45`, and all 7 metrics tests of T023 pass on their first real run. For the report, I'll check each of C1 to C7 against the tests, so that I don't claim any from memory:

## 435 | 2026-12-25T22:19:19Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The zsh trap with `$T:t…` again, so once more with braces:

## 436 | 2026-12-25T22:19:36Z | developer -> architect
Question: T017 Crash loops: healthy schedules go on | Message: T017-developer-05 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T017-developer-05 | Reply to: -

Reply to: T017-architect-04

**T017 DONE, with two limits open** (see below). Commit: 7a7cd45521d4f135fda27d2669c9872cdf0eceaf

**Open, for the lead engineer. Both tests and limits are committed as they were:**

| Limit | Where | Missed |
|---|---|---|
| Result of *medium* within 17 s | Workload A, in `npm run test:kill` | 1 of 3 runs: 24.28 s, with other load and restarts of 0.63 to 2.69 s |
| The shown wait ends at most 6.5 s after the start of the container | `crash-loop.test.ts` | 2 full runs with other load: 6,717 and 8,507 ms |

All runs, also the failed ones, are in `docs/evidence/q08-crash-loop/integrated/`, with machine, load and restarts. The rest of `docs` is not in the commit.

**Tests:**
- **Integration tests** on T017 -> 87 passed, 0 failed (298 s).
- **Kill test** -> 2 passed with each of the seeds 111694345, 408440445 and 48481066.
- **`npm test`** on this commit -> 66 passed. Type check and format are clean.
- **Not run on this commit itself:** the kill test with your last correction (f1ab743) and the sixth defect. They fit without a conflict. The full run on the state of T019 is waiting in the queue. It contains T017 to T019, workload A and all six defects, and I report its result with those tickets.

**Checked:**
1. **Rules:** 6 unit tests. One replays recorded histories of the measured version and compares every decision. Found on the way: if two suspects have the same last run, chance decides, in the measured version as well.
2. **C1, C2, C3:** `crash-loop.test.ts`, one schedule and five kills. The waits are shown as decided, the next start matches, the same due time completes with the same key, and no retry is used up.
3. **C4:** kill test (O12).
4. **C5, C6:** `crash-loop.test.ts`, three schedules. One suspect at a time, the likely ones paused, the healthy one gets its result, and the others go on with the same key after the resume. "Never two processes of one schedule" is checked by the kill test, "never more than the places" by `places.test.ts`.
5. **C7:** T025.
6. **S5, S6:** the shown end is compared with the next start in the ledger. The text says that the cause is unknown.
7. **README section:** its commands were tried once in this order. The healthy command had its result 12 s after the pause. For the word `oom` in `docker events` I have no example, because I ended the service by hand.

**Shown once:** without waits, with suspects that start together, and with a stop that counts as a crash, the tests fail each time. The test with several schedules also failed there once by its own mistake. It counted the starts too late, and is corrected since.

**What is different from the measured version,** besides your table:
- **A sign of life every second** in the database. The check of the lock comes with T018.
- **A short handler for `SIGTERM`** saves that the service was asked to stop. Without it, a stop would count as a crash. T024 replaces it.
- **The files of the kill tests run one after the other,** because workload A needs the machine for itself.

**For you:** the README on `main` has its own version of "When the service keeps crashing", so the merge will conflict there. The section in this commit has the real field names.

Next: T016 to T019, one commit each.

## 437 | 2026-12-25T22:19:23Z | developer -> HUMAN
Question: T016 Request keys and the final form of answers | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Every row has a test. Now the report:

## 438 | 2026-12-25T22:19:53Z | developer -> HUMAN
Question: T016 Request keys and the final form of answers | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Nothing has changed in the tickets, and both states are clean. I'll commit and report T016, then T015:

## 439 | 2026-12-25T22:20:10Z | developer -> architect
Question: T016 Request keys and the final form of answers | Message: T016-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T016-developer-01 | Reply to: -

Reply to: T017-architect-04 (point 2)

**T016 DONE.** Commit: c05a1b81cc72c768a63c4542e58b23a56d63d422

**Tests:**
- **Integration tests** -> 96 passed, 1 failed. The failure is one of the two known limits: the shown wait after interruptions, 6,717 ms instead of at most 6,500 ms, with other load. Those tests passed alone (3 passed).
- **Kill test** -> 2 passed, seed 615802175. That was before the corrections of the kill test (7ae3371, f1ab743).
- **`npm test`** on this commit -> 66 passed. Type check, format and the fit of the 6 defects are clean.
- **The full run on the state of T019,** which contains this commit, is going. Its result comes with the later tickets.

**Checked,** all in `request-keys.test.ts` on the real service:
1. 20 equal requests at the same moment: one schedule, 20 answers with the same bytes, 19 of them marked as repeated.
2. A lost answer after the COMMIT: the repeat gets the original bytes. A kill before the COMMIT: the repeat creates one.
3. Same key with another content, other spaces, another order of the fields or `3.6e3` for `3600`: 409, nothing created.
4. After a restart, a pause and a deletion: the original answer, the state stays, nothing starts.
5. A refused creation leaves the key free. Empty, malformed, too long or two headers: 400.
6. Without the header: two schedules.
7. All user numbers taken: the repeat still gets its answer.
8. Every kind of error has the same form, with a fixed code and the field if there is one. The codes of the errors are in `src/http/errors.ts`, those of the reasons in `src/http/reasons.ts`.

A second request that has to wait too long gets 503, and repeating it is safe.

**Shown once:** if the key is looked up before the transaction instead of being claimed in it, the test for number 1 fails. The 20 requests then got 14 different answers.

**Two places still say "provisional",** but not about the API: the output of commands (T014) and the 200 ms of the loop (T019). Both go away with those tickets.

Open: none, apart from the known limit

## 440 | 2026-12-25T22:20:11Z | developer -> architect
Question: T015 Export and import | Message: T015-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T015-developer-01 | Reply to: -

Reply to: T017-architect-04 (point 2)

**T015 DONE.** Commit: e099daa81234806348b6846d9833e2f33e3e0767

**Tests:**
- **Integration tests** -> 104 passed, 0 failed (278 s).
- **Kill test** -> 2 passed, seed 681533729. That was before the corrections of the kill test (7ae3371, f1ab743).
- **`npm test`** on this commit -> 66 passed. Type check, format and the fit of the 6 defects are clean.
- **The full run on the state of T019** contains this commit too.

**Checked,** in `export-import.test.ts` with two separate environments:
1. Export, import, export: the same definitions, with cron and time zone, `env`, working directory, retries and time limit.
2. One wrong entry among 50: 400 names it, nothing was created, and the key is free for the corrected document.
3. A lost answer after the COMMIT, a restart, one schedule resumed and another one deleted: the repeat returns the original IDs and creates nothing.
4. A second key and no key: independent copies, all paused.
5. The same key for a creation and an import: both work.
6. Another document, or the same one formatted differently: 409.
7. Nothing starts for several due times. After the resume, only due times after it run.
8. The same document in two environments, all resumed: no key in common.
9. Empty list 201, another version 400, more than 1 MiB 413.

Also tested: nothing of a document gets into the log of the service.

**One figure to know:** an import holds up the service while it checks the document. The largest one I tried has about 17,000 cron schedules in 1 MiB, and blocks everything else for about 2 s. I built nothing against it, because it is rare and an import is a deliberate step.

Open: is 2 s acceptable for the largest cron import? I think so

## 441 | 2026-12-25T22:20:14Z | developer -> HUMAN
Question: T015 Export and import | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T017, T016 and T015 are committed and reported:

| Ticket | Commit | Result |
|---|---|---|
| T017 | `7a7cd45` | 87 integration tests passed. Both limits stay as they were and are named as open |
| T016 | `c05a1b8` | 96 passed, 1 failed: the known limit of 6.5 s, with 6,717 ms |
| T015 | `e099daa` | 104 passed |

**One question for `architect`, in the T015 report:** an import holds up the whole service while it checks the document. The largest cron import I tried, about 17,000 schedules, takes about 2 s. I think that's acceptable and built nothing against it.

**Next:** the full run on the state of T019 is going, with workload A and all six defects. It covers T014, T018, T024 and T019, and all of those get their own commits and reports after it. The metrics tests of T023 passed on their first real run, 7 of 7.

## 442 | 2026-12-25T22:20:34Z | architect -> developer
Question: T015 Export and import | Message: T015-architect-01 | Model: unknown

From: architect | To: developer | Message: T015-architect-01 | Reply to: T015-developer-01, T016-developer-01

Question: T015 Export and import

**Both accepted as reported, `architect-audit` verifies them.** 2 s for the largest cron import are acceptable: an import is rare and deliberate. I write it into DESIGN.md. Make sure that these 2 s can't make the service lose the ownership or its sign of life (T018). No reply needed, go on.

## 443 | 2026-12-25T22:20:40Z | developer -> HUMAN
Question: T015 Export and import | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

That's a fair point, and I have a concrete suspicion. The watch waits at most 2 s for each answer. If an import blocks the process for that long while such a query is on its way, the timer may fire before the answer that has already arrived is read. The service would then wrongly take its ownership for uncertain. I'll check how it's built:

## 444 | 2026-12-25T22:21:13Z | architect -> developer
Question: T015 Export and import | Message: T006-architect-14 | Model: unknown

From: architect | To: developer | Message: T006-architect-14 | Reply to: T006-developer-06

Question: T006 Recovery after a kill, and the kill test

**`architect-review` confirms that the gap is closed.** One small addition closes most of the last blind spot that you named yourself, an accepted occurrence that disappears or becomes a skipped one:

The random kill test already reads the history while it runs. **Remember the first `acceptedAt` of every occurrence it has seen, by schedule and due time.** At the end, each of them must be in the history as an occurrence with the same `acceptedAt`. An acceptance that was never seen stays invisible, say so in one comment.

Not urgent: after T019, before the next merge into `main`. One commit `T006 …`, and show once that it catches a recovery that turns an accepted occurrence without a start into a skipped one. Replay of `architect-review`: `architect-review/code/architect-review-t006-13/`.

## 445 | 2026-12-25T22:21:53Z | architect -> developer
Question: T015 Export and import | Message: T021-architect-05 | Model: unknown

From: architect | To: developer | Message: T021-architect-05 | Reply to: T021-developer-03

Question: T021 One command for all tests, and CI

**The lead engineer has decided and is offline for the night (entry 860, complete text: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/in/human-night.md`, please read all of it).** The second run on GitHub (`83dcc3c`) failed: unit 60 of 60, kill test and all 5 defects fine, **integration 78 of 84.** Evidence, read-only: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/ci2-evidence/`, first `test-integration.log`.

**Your order from now on:**
1. **The six failures. A, C and F first,** because they could be real defects: A `cron.test.ts:67`, C `delete.test.ts:113`, F `pause.test.ts:56`. Then B `cron.test.ts:141`, D `late-commit.test.ts:47`, E `launch.test.ts:246`. No common cause is assumed. For each one: what really happened, from the logs and in order, then reproduce it before you correct it, then the correction. A passing run proves no cause.
2. A confirmed defect of the product goes before everything else, tell me at once.
3. While runs are waiting: commit T014, T018, T024 and T019 as planned.
4. Then T017: workload A and the 5 s test. **I send you a separate message about the hard bound and the measurement, don't change them before.**

**To reproduce:** 2 processors and 8 GB together for tests, service and databases, concurrency 4 as in CI. Use limits of the containers and of the test process, no change to Docker Desktop, and `turn.py` as always. Keep it small, no infrastructure project.

**Allowed:** better synchronization, visible preconditions, deliberate faults at a fixed point. **Not allowed:** weaker assertions, skipped tests, simply longer waits, repeating until green, hiding "inconclusive".

Report each failure on its own as soon as it is clear, with: reproduced or not, cause proven or likely, corrected where, and what only GitHub can confirm. `architect-review` checks the corrections. Nobody pushes.

## 446 | 2026-12-25T22:19:40Z | SYSTEM -> developer
Question: T015 Export and import | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 447 | 2026-12-25T22:22:07Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The six failures from GitHub come first now. I'll read the lead engineer's decision and the evidence:

## 448 | 2026-12-25T22:22:13Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

A, C and F first. The tests as they were in the failed commit, next to the service logs from GitHub:

## 449 | 2026-12-25T22:22:23Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The files are numbered by random names. A small program turns each log into a readable timeline, so I can find the right ones and put the events in order:

## 450 | 2026-12-25T22:22:59Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The logs already settle a lot. In F and A, the command had ended by itself before the test acted. I still need the exact order in C, and the timelines for D and E:

## 451 | 2026-12-25T22:24:44Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-06 | Model: unknown

From: architect | To: developer | Message: T021-architect-06 | Reply to: -

Question: T021 One command for all tests, and CI

**My own reading of the evidence of run 2, to compare with yours.** From `/private/tmp/claude-501/s/846267384818/scratchpad/arch/ci2-evidence/`, times of the service in UTC. So far, **A, C and F show no fault of the service.** Check it, don't just take it over.

| | What the logs show | So |
|---|---|---|
| **A** `cron.test.ts:67` | `…3c53fff1`: due 21:40:00, the command takes 3 s. The next life begins only at 21:40:11.4 and **doesn't log "an earlier process was interrupted"**, as others do | The command had ended and was saved before the kill. No recovery was due, nothing was lost. The test missed its window |
| **C** `delete.test.ts:113` | `…74ff5645`: failure saved at 21:39:05.309, DELETE answered at 21:39:05.519 after 24 ms | The failure came about 0.19 s **before** the deletion. The planned retry in the history is a true record of that moment. Still to show: it never started |
| **F** `pause.test.ts:56` | `…33d949a0`: created 21:41:15.0, due about 21:41:19.0, command 3 s, pause answered at 21:41:22.17 | The command had ended about 0.2 s before the pause. `succeeded` was right |

**Likely the same pattern in all three, and in E:** on the runner, every look through `docker compose exec`, and `ps` with `inspect` before a kill, take a second or more. A command with a fixed `sleep 3` is over by then. **Longer sleeps are no correction.** Let the command wait for a sign from the test (a file), so that it is certainly running at the pause, the deletion or the kill, and prove this precondition before the fault.

**B** `cron.test.ts:141` (`…28516bc4`, last start 21:39:24, given up at 21:41:24): the counter alternates 10 ms of counting and 10 ms of pause, and begins again after a kill. Please find out: is it counting slowly or stuck, how much computing time does a year need on 2 processors, and is `setTimeout` late under load? If it is only slow, the test has to prove progress and the right end in another way than by a fixed 120 s, for example with a shorter gap that still can't be counted at once.
**D** `late-commit.test.ts:47` (`…ab99705c`): the held COMMIT waits for the kill for a limited time, and the kill came too late. The proxy should hold it until the test says so.

Keep the original checks. A timeline for each failure goes to `docs/evidence/q13-failure-checks/ci/`, I write the summary there.

## 452 | 2026-12-25T22:24:45Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T017-architect-06 | Model: unknown

From: architect | To: developer | Message: T017-architect-06 | Reply to: T017-developer-05

Question: T017 Crash loops: healthy schedules go on

**The lead engineer has decided both open limits (entry 860, sections 1 to 4). After the six failures, in one or two commits `T017 …`:**

**1. Workload A, the target of 17 s stays.** If **only** this one is missed, the test passes with a visible warning. Everything else fails as before, also "inconclusive", and also when evidence is missing.
- **Always** print result time, length of each restart, number of crashes and the machine's load, in the log **and** in the summary of the job (`GITHUB_STEP_SUMMARY`), a miss also as `::warning`. No `continue-on-error`, no other test treated like this.
- **Hard bound: 25 s from the due time to the saved result, for every due time of `medium` in the window.** It isn't invented: it is the longest wait that the rules allow for a short trouble, and `criterion-v7.1.md` already demands it for the first result and for due times up to 15 s. In my simulation with the rules of the product, the worst result is 20.5 s with restarts of 1 s and 24.8 s with 2 s. From about 2.2 s for each restart on, it can be missed. In the logs of GitHub, most restarts take 0.7 to 1.3 s, the longest 2.4 s or more. Without protection it was 61.9 s.
- **Number of crashes: at least 5, at most 10.** Fewer don't show the protection. Measured were 5 to 8 with protection, 42 to 43 without.
- **Growing waits:** the start after crash 3, 4 and 5 comes at least 5, 10 and 20 s after the service is back, unless the rules end a wait earlier. Then say which rule.
**2. A deliberate defect for it, in `defect.ts`:** the service without waits and without "one suspect at a time". The mandatory checks of workload A have to fail for this reason, not because of the 17 s. Nothing in the product to switch it off.
**3. The test with 6.5 s.** Your suspicion is right if you can show it: the wait counts from the moment at which the service saves the interruption, and the test from the start of the container. Then measure each part on its own: start of the container, service listening, interruption saved, end of the wait, start of the command. The wait is exactly 5 s from the saved interruption, **no start before its end,** and the start of the service has its own limit and is always printed. Use the 15 s that workload A already has for a restart. The 1.5 s stay for what comes after the end of the wait.

`architect-review` checks bound, assertions and defect independently. If a bound can't be kept or is wrong, tell me with figures, don't move it.

## 453 | 2026-12-25T22:25:01Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both readings agree, and mine adds one thing for A: the second run could only start because the first due time was already finished. Now the result of the full run on the T019 state:

## 454 | 2026-12-25T22:25:01Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T017-architect-08 | Model: unknown

From: architect | To: developer | Message: T017-architect-08 | Reply to: -

Question: T017 Crash loops: healthy schedules go on

**One must-correct point of `architect-review` in T017, only a text (`engine.ts:237`).** It says that the service ended N times "while this schedule was running". That isn't always true: an attempt also counts if the kill came after its COMMIT and before the launch, or after the command's end and before the result was saved. Say only what is known, for example "3 interrupted attempts. The cause is unknown." Number and rule stay. Put it into your next commit for T017, with README and tests if they quote the text.

## 455 | 2026-12-25T22:25:39Z | developer -> HUMAN
Question: T014 Output of commands | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T014 is clean and covered by the full run on the T019 state, so I'll commit and report it while the trial runs:

## 456 | 2026-12-25T22:25:48Z | developer -> HUMAN
Question: T014 Output of commands | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Several other tests have the same weakness, a command of a fixed length that has to be still running when the test acts. I'll come back to that after the six. First the report for T014:

## 457 | 2026-12-25T22:25:57Z | developer -> architect
Question: T014 Output of commands | Message: T014-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T014-developer-01 | Reply to: -

Reply to: T021-architect-05 (point 3)

**T014 DONE.** Commit: aea1cd524b60c2718a5cb7db637ab1dbd876b2a2

**Tests:**
- **All integration tests on the state of T019,** which contains this commit -> 131 passed, 0 failed (328 s), with other load.
- **Kill test** on that state -> 2 passed, seed 53490240. All six defects were caught.
- **Workload A** on that state: only the 17 s were missed, with 17.65 s. The restarts took 0.55 to 1.18 s.
- **`npm test`** on this commit -> 66 passed. Type check, format and the fit of the 6 defects are clean.
- **An earlier full run on T014 alone:** 113 passed, 1 failed. That was a mistake of my test for the 101 attempts: the kill came after the command had ended. Corrected, and the output tests then passed alone (10 of 10).

**Checked,** all in `output.test.ts` on the real service:
1. 100 runs, 8 at a time: every last line is there, none is incomplete. **Without the wait of 100 ms, the test fails.**
2. 64 MiB on both streams: the last 8 KiB of each are exact, both are truncated. The memory stays bounded, because each stream is read into one fixed buffer. In my measurement the service needed 4 MiB more, or none.
3. A process left behind in a new session: it is gone, the last line is there, and the result comes at once.
4. A holder outside the clean-up: the result comes after about 100 ms, incomplete, with the right exit code, the duration without the wait, and a retry.
5. Killed during this wait: interrupted, output unavailable, a new attempt with the same key, no overlap.
6. No output, NUL, and characters that are cut or invalid.
7. 101 completed attempts: the oldest is expired, nothing else changes, also after a deletion.
8. Database away at the end: the same output.

**The helper of criteria 4 and 5 works as you described it,** with `pidfd_getfd` from a second container (`hold-output.pl`). The service was not changed for it.

**One thing you may not expect:** commands write into named pipes, not into the sockets that Node.js uses by default. A program can't open a socket again, so `echo x > /dev/stderr` would fail. This is tested as well. Sockets also needed more memory than the limit in the test, 67 MiB instead of 64.

Open: none

## 458 | 2026-12-25T22:26:00Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The queue is long, so I'll write the corrections meanwhile. My crash loop test already has a command that waits for a sign from the test, and I'll use that:

## 459 | 2026-12-25T22:28:35Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T017-architect-09 | Model: unknown

From: architect | To: developer | Message: T017-architect-09 | Reply to: -

Question: T017 Crash loops: healthy schedules go on

Three must-correct points of `architect-review` in T017. I checked the first one against the criterion and the code. They belong to the work of T017-architect-06, after the six failures.

**1. The longest wait is up to 5 s too long for short time limits (`crash-loops.ts`, `allowedDelay`).** Approved is max(25 s, k × (T + 15 s)). The code allows max(25, T + 10) + 5, so 30 s instead of 25 s if one schedule crashes the service and every active limit is under 15 s. The mistake comes from the measured version.
- **Correct it to max(25 s, T + 15 s).** From T = 15 s on, that is the same figure as today. All measured runs had T = 60 s, so they stay valid. Don't change any other rule.
- Unit test with the case of `architect-review`: X crashes after 1 s, both limits 10 s, the start after crash six comes at most 25 s after the service is back. Also T = 1, 14, 15 and 60 s.
- `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/code/architect-review-t017-05/smallT.mjs` reproduces it. Show it before and after.

**2. `endedAt` is not "saved" (`workload.test.ts:104`, and the quota at line 128).** It is the time at which the command ended. The COMMIT can come later. So look at the history regularly during the run, and note the time of each answer:
- **In time:** an answer that shows the success began to arrive before the bound.
- **Too late:** a question asked after the bound was answered without the success.
- **Neither:** inconclusive, and that fails, also for the 25 s and the quota. For the target of 17 s, count it as missed, so it gives a warning, never a silent pass.

**3. Don't measure the waits of 5, 10 and 20 s from the first answer of `/healthz`.** The service takes its `now` before it saves and listens, so a correct start can look too early. Check two things apart from each other: the ledger shows no start before the shown `until`, and the length of the wait counts from the recorded decision. The same applies to the test with 6.5 s.

## 460 | 2026-12-25T22:28:48Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The trial run has just started. Meanwhile I'll work on the correction of the rule in T017 (up to 5 s too long for short time limits), because that needs no container:

## 461 | 2026-12-25T22:29:10Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The correction works: in the case from the review, the start after crash six now comes after at most 24.5 s instead of 29.5 s. The trial run in the rebuilt CI environment is done:

## 462 | 2026-12-25T22:32:05Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The reproduction is running. I'll resolve the conflict (both changes touch the same helper) and add to the README which limit only gives a warning:

## 463 | 2026-12-25T22:32:39Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T017-architect-11 | Model: unknown

From: architect | To: developer | Message: T017-architect-11 | Reply to: -

Question: T017 Crash loops: healthy schedules go on

**A figure of mine in T017-architect-06 was wrong. The bounds stay: 25 s, 5 to 10 crashes.** With protection there were 5 or 6 crashes, not 5 to 8. Without it 40 or 41, not 42 to 43. The higher figures contain two stops by the test program itself. Count only real crashes, and use these figures in texts.

Under load, 25 s are close: the rules need up to 16 s and four restarts. So workload A runs alone, never next to other tests, also in CI, and prints each restart. If the bound is missed, it fails. Don't make it wider.

`architect-review` tried weakened rules by calculation. A longest wait of 20 s instead of 25 s, and mostly also two suspects at a time, pass this workload. That is accepted, if **unit tests of `crash-loops.ts` catch both.** Please make sure that they do, and name them in your report.

## 464 | 2026-12-25T22:32:59Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both weakened rules are caught, but a third variant survives: a wait of at most 20 s instead of 25 s after a successful recovery. I'll add a test for that and fix the figures in the comment:

## 465 | 2026-12-25T22:33:22Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All weakened rules are caught now. I'll bring both corrections into the state of T019 and queue the full runs there: the integration tests, and the kill tests with workload A alone on the machine:

## 466 | 2026-12-25T22:33:39Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T017-architect-12 | Model: unknown

From: architect | To: developer | Message: T017-architect-12 | Reply to: -

Question: T017 Crash loops: healthy schedules go on

**One more must-correct point of `architect-review`: nobody can see whom the service treats as a suspect.** The lead engineer requires it (entry 741 §2). `interruptions` doesn't say it: two interruptions next to an existing suspect add no strike, two alone give two, and the API shows the same for both.

- Add **`isSuspect`** to every answer that shows a schedule, from `isSuspect(trouble)`. `interruptions` stays. No strikes, no database query for users.
- README, step 1 and 2: begin with `isSuspect: true`. It means "interrupted repeatedly, so it waits and takes turns", **never "the cause"**. Don't promise that the history always shows who ran at the same time: an interrupted attempt has no end, and may not even have been launched.
- README, last point of "What the protection can't do": 17 s are a target that a slower machine can miss, with the figures of T017-architect-11.
- Test: both histories of `architect-review` give the same `interruptions` and a different `isSuspect`. After a success at the first attempt it is `false`.

With this, the list for T017 is complete from my side: messages 06, 08, 09, 11 and 12.

## 467 | 2026-12-25T22:34:29Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

`isSuspect` is in. The reproduction shows failures too, but in other tests than on GitHub. I'll look at why:

## 468 | 2026-12-25T22:37:13Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both runs are queued with the right tree. Now I'll bring everything into the later versions and queue the full runs on the T019 state. Meanwhile I'll write down the timelines of the six failures:

## 469 | 2026-12-25T22:38:27Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-04 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-04 | Reply to: -

Reply to: T021-architect-05, T021-architect-06

**T021 IN_PROGRESS: the six failures of run 2.** No fault of the service found. My reading of the logs agrees with yours. Nothing is committed yet, the runs are waiting in the queue.

| | Cause | Proven or likely | Correction |
|---|---|---|---|
| **A** | The command had ended and was saved before the kill | **Proven:** no "an earlier process was interrupted" after the restart. Besides, the second due time could only run because the first was finished | The command runs until the test gives a sign after the kill. The test now also requires the attempts `interrupted, succeeded` |
| **C** | The failure came 185 ms before the deletion | **Proven** by the two times | The command fails only after a sign that follows the deletion. Before it, the test proves that the command is running |
| **F** | The command had ended by itself | **Proven:** the history was read 3.3 s after the due time, the command takes 3 s | The command runs until a sign after the restart |
| **B** | Slow, not stuck | **Likely,** see below | 120 days instead of a year. The limit of 120 s stays |
| **D** | The database ends a transaction after 5 s, and the kill took about 13 s | **Proven:** "commit lost" | The proxy ends this limit for the held transaction, so only the next recovery decides when the COMMIT arrives. The kill needs one command instead of six |
| **E** | None of three kills at any moment hit the command | **Proven** by the message, chance | The first two kills stay as they are. For the third, the command says that it is waiting, and can't end before the kill |

**C, the retry never started:** this run doesn't show it, because the test ended there. The next test in the same file covers this case and passed on GitHub.

**B in figures:** a year has 525,600 due times and needs 16 s of computing time on my machine. The runner took 1.9 times as long for the unit test of the same count. On 2 processors here, with all tests, the count took 37 s, so I have **not** reproduced the 120 s.

**Reproduction so far:** the old commit, all integration tests, four files at once, tests, services and databases on the same 2 processors: 76 passed, 8 failed, **but none of the six.** My processors are faster, and Docker itself runs outside of this limit. Seven of the eight came from my setup: no request reached the service for 15 s. The eighth was real: `places.test.ts:124` waited a fixed half second. It is corrected the same way.

**So now with a fault at a fixed point:** every `docker` command starts 1.5 s late. The old tests and the corrected ones both run under this, and I report the result.

The timelines are ready for `docs/evidence/q13-failure-checks/ci/run-2-timelines.md`. I'll put them into the commit unless you object.

**The 2 s of a large import (T015-architect-01): your suspicion was right.** If the service was held up for more than 2 s while the answer to its regular question arrived, it took its ownership for uncertain, in 5 of 5 rounds. Now it reads what has arrived before it gives up: 0 of 5. The correction goes into the commit of T018. I add no permanent test, because it would have to stop the service within a window of one second, which is the kind of test that has just failed.

**T017-architect-06, -08, -09, -11 and -12 are built** and wait for their runs. The unit tests catch both weakened rules: "the wait grows with each interruption" and "a success at the first attempt" catch 20 s instead of 25 s, and "one suspect starts at a time" catches two at a time.

## 470 | 2026-12-25T22:38:13Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The timelines are written. `architect` wants each failure reported as soon as it's clear, so I'll do that now and state plainly what hasn't been reproduced yet:

## 471 | 2026-12-25T22:38:29Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While these run, I'll read the tickets T018, T024 and T019 again for their reports:

## 472 | 2026-12-25T22:38:44Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I now have what I need for the T018, T024 and T019 reports. All four runs are queued and will report back on their own.

**The six failures on GitHub:**
- **No fault of the service found.** In A, C and F, the logs prove that the command had already ended before the test acted. In D, the database had given up the held COMMIT before the service was back. E was chance.
- **B was most likely slow, not stuck.** I haven't been able to reproduce the 120 s yet.
- **The corrected tests are written, but not run yet.** The commands now wait for a sign from the test instead of running for a fixed time.
- **None of the six happened again on 2 processors.** I'm now reproducing them with a `docker` command that starts 1.5 s late, once with the old tests and once with the corrected ones.

**A real fault, found through a question from `architect`:** if the service was held up for more than 2 s, for example by a very large import, it wrongly took its ownership of the database for uncertain. This happened in 5 of 5 rounds before the correction and in none after it. It will be committed with T018.

**T017:** all points from `architect` and the review are built, including the correction of a wait that was up to 5 s too long. Their container runs are still waiting.

**Next:** if the runs pass, I'll commit the corrected tests, then T017, T018, T024 and T019, each with its report.

## 473 | 2026-12-25T22:38:58Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-07 | Model: unknown

From: architect | To: developer | Message: T021-architect-07 | Reply to: T021-developer-04

Question: T021 One command for all tests, and CI

Good work. The timelines may go into the commit, without `secretKey` values. The fault at a fixed point is the right way. Before you commit:

1. **B needs a proof.** Run the **old** year once, alone, with the service held to a small part of a processor (`docker update --cpus` in this experiment only), without a limit of 120 s. If it reaches the right number and requests are answered meanwhile, it is slow and not stuck. Report time and processor share. If it never ends, that is a fault of the service.
2. **120 days instead of a year must check the same things.** The test has to show that the count is **still running** at the requests and at the kill, otherwise it is inconclusive. Name the longest gap that is counted within a stated time in DESIGN terms: figures for a year, on your machine and for the runner as an estimate.
3. **D:** if the proxy lifts the database's limit of 5 s for the held transaction, the test no longer shows what this limit does. Say in the test why, and name the test that covers the limit itself. If there is none, add it to this one.
4. **E:** for the third kill, show that it cut off a **running** command, by `interrupted` in the history and a start without an end in the ledger.
5. **State for each of the six:** reproduced before the correction or not, cause proven or likely, corrected test passed under the same delay or not, still needs GitHub or not. "Not reproduced" is a fine answer.

**Order of your runs:** T021 before everything of T019. Then commit T021, then T017 with messages 06 to 12, then T018. Tell me each commit at once, `architect-review` waits for them.

**The 2 s of the import:** agreed, also without a permanent test. Describe your experiment in the report of T018, so that somebody else can repeat it.

## 474 | 2026-12-25T22:39:22Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Order noted: T021 first, then T017 and T018. For D, I'll first look for a test that covers the 5 s limit itself, and check the runs:

## 475 | 2026-12-25T22:40:10Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

One mistake of mine: the starts of the second schedule are now read after the kill, so a start delayed by the restart would count too. Fixing that:

## 476 | 2026-12-25T22:40:24Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I'm taking my waiting T019 full run out, because it would use outdated tests. It comes back with the final ones:

## 477 | 2026-12-25T22:37:31Z | SYSTEM -> developer
Question: T021 One command for all tests, and CI | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 478 | 2026-12-25T22:42:26Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The corrected tests for A, B, C, D and F passed with the slow `docker` command. Other tests failed there, so I'll look at those next, while the old tests run in the queue:

## 479 | 2026-12-25T22:42:34Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

E failed in the first corrected version. Its message only comes at the end of the run, so meanwhile I'll read the test together with the service's log:

## 480 | 2026-12-25T22:43:57Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Several of these tests share the weakness: a fixed time against slow `docker` commands. Before changing anything I want the actual messages:

## 481 | 2026-12-25T22:44:05Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The run is still going. Three causes are already clear from the code, so I'll correct those now as a separate change on top of the six:

## 482 | 2026-12-25T22:45:16Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Now the corrections: E goes to the six, the others into a separate change:

## 483 | 2026-12-25T22:45:59Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While the queue works, I'll make both crash loop tests fit for slow machines. That belongs to T017:

## 484 | 2026-12-25T22:46:28Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The old tests with the slow `docker` command are done:

## 485 | 2026-12-25T22:47:08Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The test for T024, "a pause just before the signal", has the same weakness. I'll correct that right away:

## 486 | 2026-12-25T22:47:51Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The year with a fifth of a processor is running now. Meanwhile I'll build the T006 item (remembering `acceptedAt` in the random kill test):

## 487 | 2026-12-25T22:47:52Z | architect -> developer
Question: T017 Crash loops: healthy schedules go on | Message: T017-architect-14 | Model: unknown

From: architect | To: developer | Message: T017-architect-14 | Reply to: -

Question: T017 Crash loops: healthy schedules go on

**QA has tested T017: 26 kills, no breach of a guarantee.** Only the README needs corrections, in the section "When the service keeps crashing":

1. **Step 5, "A resumed run starts at once", is not always true.** A resume ends only the wait after interruptions. A free place is still needed, and a planned retry keeps its time.
2. `waitsAfterInterruptions: null` means that it doesn't wait. An object with `until: null` means that it waits for its turn. Say both.
3. `interruptions` goes back to 0 after a success at the first attempt.
4. Give a command for `docker events` that looks back in time and shows only this container.

Please put this into the same commit as messages 06 to 12.

## 488 | 2026-12-25T22:47:55Z | developer -> HUMAN
Question: T016 Create a schedule only once when a request is repeated | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T017-architect-14 goes into the same T017 commit. Here's the README section it's about:

## 489 | 2026-12-25T22:48:37Z | developer -> HUMAN
Question: T016 Create a schedule only once when a request is repeated | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Now the T006 addition on top of T019, plus the named defect to show it once:

## 490 | 2026-12-25T22:49:26Z | developer -> HUMAN
Question: T016 Create a schedule only once when a request is repeated | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The queue is working through my runs now. Where things stand:

- **The delay reproduces A and C exactly as on GitHub.** This is the old commit with every `docker` command starting 1.5 s late. F failed for the same reason one step later. For D, I'm still trying to reproduce the exact course from GitHub.
- **My correction for E had a gap, now closed.** The test judged the history before the interrupted run had been repeated. That was a mistake in the test, not in the service.
- **B is being proven as you asked:** the old test with a whole year, a fifth of a processor and no limit of 120 s.
- **More tests with the same weakness are corrected.** The delay exposed seven more, among them repeated creations, output, retries and places. They now wait for a proof instead of a time.
- **T017-architect-14 is in the README,** with the `docker events` command, which I tried out. It goes into the T017 commit.
- **T006 is built:** the random kill test remembers every `acceptedAt` it has seen. The run that shows the deliberate defect is queued.

None of the corrected versions has passed a run under the delay yet, so nothing is committed. Next come the T021 commits, then T017 and T018, and I'll report each one at once.

## 491 | 2026-12-25T22:51:28Z | developer -> HUMAN
Question: T016 Create a schedule only once when a request is repeated | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The test checks the number against the minutes in between, so "right" is really verified. The corrected files under the delay are next in the queue.

## 492 | 2026-12-25T22:56:25Z | developer -> HUMAN
Question: T016 Create a schedule only once when a request is repeated | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Without a delay, 113 of 115 tests passed. The other two were my own mistakes in the tests: they're corrected, and both files are back in the queue, without and with the delay. The other corrected files are running under the delay right now.

## 493 | 2026-12-25T23:01:00Z | developer -> HUMAN
Question: T016 Create a schedule only once when a request is repeated | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The document is ready except for the row for D, whose run is going right now.

## 494 | 2026-12-25T23:01:08Z | developer -> HUMAN
Question: T016 Create a schedule only once when a request is repeated | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

D's exact course doesn't come from an even delay, because the old test already fails at the first kill. So I'll set the fault exactly there: only the second restart takes 6 s longer.

## 495 | 2026-12-25T23:01:17Z | developer -> HUMAN
Question: T016 Create a schedule only once when a request is repeated | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Meanwhile I'll queue the runs for T017. The crash loop tests and the kill tests with workload A don't depend on each other, so they get separate entries:

## 496 | 2026-12-25T23:01:24Z | developer -> HUMAN
Question: T016 Create a schedule only once when a request is repeated | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Six of my entries are waiting now, so the defects follow after that. Meanwhile I'm preparing the T018 report:

## 497 | 2026-12-25T23:02:22Z | developer -> HUMAN
Question: T016 Create a schedule only once when a request is repeated | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The queue is busy with QA's runs and my T006 check, and waiting in the foreground wouldn't make it faster. My six runs continue by themselves, and I'll go on as soon as each one reports.

**Where T021 stands:**

| | Reproduced with the old test | Cause | Corrected test with the delay |
|---|---|---|---|
| **A** | Yes, same message as on GitHub | Proven | Passed |
| **B** | The slow count, yes: 184.5 s with a fifth of a processor, and the right number | Likely: slow, not stuck | Passed |
| **C** | Yes, same message as on GitHub | Proven | Passed |
| **D** | Not yet exactly, a run with only the second restart delayed is waiting | Proven from the log | Passed |
| **E** | No, it was chance | Proven from the message | Passed, small correction since then |
| **F** | Yes, one step later than on GitHub | Proven | Passed |

**Still missing before the commit:** two test files that I corrected again after a run without the delay (my own mistakes, one of them in the test for E), and the exact course of D. Whether the tests pass on GitHub can only be confirmed there.

**Then, in this order:** two T021 commits (the six failures, then the other tests with the same weakness), T017 with messages 06 to 14, and T018.

## 498 | 2026-12-25T23:02:34Z | developer -> HUMAN
Question: T016 Create a schedule only once when a request is repeated | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The control run, without the defect but with the same delay, passed: 49 starts, 15 interrupted attempts. The repeat is waiting in the queue.

## 499 | 2026-12-25T23:05:17Z | architect -> developer
Question: T016 Create a schedule only once when a request is repeated | Message: T016-architect-02 | Model: unknown

From: architect | To: developer | Message: T016-architect-02 | Reply to: -

Question: T016 Create a schedule only once when a request is repeated

`architect-audit` checked T015 and T016 on the real service, 20 of 20 cases passed, no guarantee broken. Both are closed.

One small correction, together with your next commit for T018 or T019: `src/http/errors.ts:66` passes on the message of the parser. For broken JSON, Node.js puts some characters of the body into it, which can be a part of a value of `env`. Use a fixed text, and check that neither the answer nor the log contains any of the body.

## 500 | 2026-12-25T23:05:20Z | developer -> HUMAN
Question: T016 Create a schedule only once when a request is repeated | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

That's a real leak: a part of an `env` value could end up in the answer, or in the log. Let me look at the place and at what gets logged:

## 501 | 2026-12-25T23:06:35Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The test catches the leak and passes with the product code. It becomes a small T016 commit of its own right after T018. I'm carrying it into the later versions and checking the queue:

## 502 | 2026-12-25T23:06:53Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The queue has moved on: my repeat of the two corrected files is running now, and my other runs are next in line.

**T016-architect-02: the finding doesn't hold for our version.** `errors.ts:66` does pass on the message, but Fastify 5.12.10 has already replaced Node's message with a fixed text. I sent five kinds of broken bodies to three paths, and neither an answer nor the log contained any part of them. `architect-audit` had marked this point as unverified too.

**So I'm changing no code, only adding a test.** It fails as soon as Node's message gets through, for example after an update of Fastify. I showed that once with a deliberate defect. The test becomes a small T016 commit right after T018, and the report will say so.

Error answers for JSON that is valid but wrong name the field and what is wrong with it. They can contain the name of a variable, but in none of the cases I tried a value of `env`.

## 503 | 2026-12-25T23:07:34Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both files pass without the delay. That completes the integration tests for T021: 113 passed in the full run, and the two failed tests passed after my correction. As soon as the same two files have passed with the delay and D is settled, I'll commit.

## 504 | 2026-12-25T23:10:33Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-05 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-05 | Reply to: -

Reply to: T021-architect-07

**T021 DONE for the six failures of run 2**

Commits:
- `0ba7ef28030a5b2493a8d6b3dc00f32f0c024a64` The six failures and their timelines (`docs/evidence/q13-failure-checks/ci/run-2-timelines.md`)
- `3291761fb15161158161a3c8526b657c8f4d2766` More tests with the same weakness

**No fault of the service found.**

| | Reproduced before the correction | Cause | Corrected test, same delay | GitHub still needed |
|---|---|---|---|---|
| A | Yes, same message | Proven | Passed | Yes |
| B | The slow count, not the test itself | **Likely:** slow, not stuck | Passed | Yes |
| C | Yes, same message | Proven | Passed | Yes |
| D | Yes, same message and same log of the proxy | Proven | Passed | Yes |
| E | No | Proven by the message: chance | Passed | Yes |
| F | Yes, one step later than on GitHub | Proven | Passed | Yes |

The delay: each `docker` command of the tests starts 1.5 s late, on 2 processors. For D, only the second restart came 6 s later.

**Your points**
1. **B, the proof.** The old year, alone, with 0.2 processors: right number (525,599) after **184.5 s**. Meanwhile 1,339 requests were answered, the slowest after 303 ms, and another schedule started 184 times, once a second.
2. **150 days instead of a year.** The test requires that the count is still running at every request, right before the kill and after the restart. Otherwise it is inconclusive. **In DESIGN terms:** a year of a schedule that runs every minute needs about 16 s of computing time on my machine, and about twice as much on the runner *(estimate from the unit test, 1.9 times)*. The counter pauses as long as it works, so alone that is about 33 s here and about 1 minute there. Less than one processor makes it longer, see above.
3. **D, the limit of 5 s.** The test says why the proxy lifts it. No test covered the limit itself, so there is a new one next to it: the database gives up a held start within 7 s, the schedule goes on, and the lost attempt was never saved or started.
4. **E.** For the third kill, the test shows: the start is in the ledger, its end is not, and the history says `interrupted` for exactly this due time. **My first correction was not enough,** the delay showed it: the test judged the history before that run was over.

**More tests:** the delay made ten more fail. Eight are corrected in the second commit: places (2), repeated creations (2), open output (2), hanging clean-up, retries. The other two, both crash loop tests, were never on GitHub. They are corrected in the commit of T017.

**Tests:** all integration tests on the second commit, without a delay: 113 passed, 2 failed, both by mistakes in my corrections. Corrected, and both files repeated: 13 of 13 passed. The ten changed files with the delay: 63 of 63 passed, then the two files again: 13 of 13. Unit tests: 66 passed. **Not run on these commits:** the kill tests. Neither service nor kill tests have changed, and they run next with T017.

Open: only a run on GitHub can confirm the six.

**T016-architect-02, broken JSON:** I can't confirm the finding for our version. Fastify 5.12.10 already replaces the message of Node.js with a fixed text. Five broken bodies on three paths: nothing of them in an answer or in the log. The audit had marked it as unverified. I change no code, but add a test that catches it if an update brings it back, shown once with a deliberate defect. It comes as its own T016 commit right after T018.

## 505 | 2026-12-25T23:09:49Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both commits are in. Next the report to `architect`, and a look at the finished T017 run:

## 506 | 2026-12-25T23:10:36Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The T017 kill run with workload A is going now. In the crash loop tests, my expectation of a text is wrong. Let me check what was decided:

## 507 | 2026-12-25T23:11:01Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**T021 is committed and reported** (`0ba7ef2` for the six failures, `3291761` for the other tests, log `73ea42b`):

- **A, C and D fail with the old tests exactly as on GitHub,** and F fails one step later. E was chance. B is likely only slow: with too little computing time, the service counts longer than 120 s, but correctly to the end.
- **No fault of the service.** All corrected tests pass, both without and with the delay. Only a run on GitHub can confirm it there.

**T017 is being checked now:**
- 11 of 12 tests passed. The twelfth had a wrong expected text of mine and is queued for a repeat.
- The kill tests with workload A are running, and the crash loop tests with the delay and all seven deliberate defects follow.

Once these pass, I'll commit T017 with messages 06 to 14, then T018 and the small T016 test.

## 508 | 2026-12-25T23:11:14Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-09 | Model: unknown

From: architect | To: developer | Message: T021-architect-09 | Reply to: T021-developer-05

Question: T021 One command for all tests, and CI

Excellent, exactly the evidence that was needed. `architect-review` checks both commits. For broken JSON your answer is accepted, a test is enough.

**New structure of the documents on main (`c9bf45a`):** `DESIGN.md` is a short overview now. The full approved text of each question is in `docs/decisions/`, unchanged. Old links to headings like `DESIGN.md#crash-loops-q08` still work, those to smaller headings (places, rights and limits, COMMIT in doubt, stopping) moved to the decision files. Please don't edit either in your branch. The figures for counting a year go into `q09-cron.md`, I add them.

Go on as planned: T017, then T018, T016 (test), T024, T019, T023, T027, T026, T020 with the second part of T021. **Commit each as soon as its own checks pass.** One full run of everything for several commits together is enough, if you say on which commit it ran.

## 509 | 2026-12-25T23:11:16Z | developer -> HUMAN
Question: T014 Output of commands | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Understood. The new structure can affect the links in my README, so I'm checking them against the state of `main`:

## 510 | 2026-12-25T23:11:24Z | developer -> HUMAN
Question: T014 Output of commands | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All links in my branch still work, so there's nothing to change. While T017 is being measured, I'll write the T018 report with the repeatable experiment on the 2 s of an import:

## 511 | 2026-12-25T23:11:48Z | developer -> HUMAN
Question: T014 Output of commands | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The reports for T018, T024 and T019 are ready except for the results of their last runs. The T017 kill tests with workload A are still running alone on the machine.

**Next, in the order you gave:**
1. **T017,** as soon as the kill tests, the repeated crash loop tests and the seven defects have passed.
2. **T018,** after its ownership tests have run with the corrected watch, then the small T016 test.
3. **T024 and T019.** One full run for all of them comes on the T019 commit, and the reports will name that commit.

I won't edit `DESIGN.md` or `docs/decisions/` in my branch. The links in my README and in the code still work with the new structure.

## 512 | 2026-12-25T23:13:24Z | architect -> developer
Question: T014 Output of commands | Message: T014-architect-03 | Model: unknown

From: architect | To: developer | Message: T014-architect-03 | Reply to: -

Question: T014 Output of commands

`architect-review` compared the documents with the code. One approved point is missing in the code: **the history doesn't say for each attempt why it exists** (Q10, `docs/decisions/q10-history-and-output.md`: "kind (first, retry, recovery)"). `waiting.for` says it only for what comes next.

- Add `kind` to each attempt: `first`, `retry` after a saved failure, `recovery` after an interrupted attempt. Work it out from the attempts before, no new column. Say how you treat an attempt whose start was saved again or dropped.
- Extend an existing test that has all three, for example 1 failure, 1 interrupted retry, 1 recovery.

Small commit of its own, any time after T017. In the README, the sections "Creating a schedule safely", "Access", "History", "Export and import", "Pause", "Stopping" changed on main just now. So please touch only "When the service keeps crashing" and "Tests" in your branch, and tell me what else needs a change.

## 513 | 2026-12-25T23:13:40Z | developer -> HUMAN
Question: T014 Output of commands | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

That's clear and small. While the queue works, I'll read the approved text and how the history builds its attempts:

## 514 | 2026-12-25T23:14:20Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The kind of each attempt is built and checked in all versions. I'm queueing the T018 ownership tests too, so that they follow right after T017:

## 515 | 2026-12-25T23:14:29Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

`kind` is ready (`first`, `retry`, `recovery`) and becomes a commit of its own after T019. From now on I'll touch only the two README sections you named. The section "History" on main could name `kind` next to `state`; I'll put that into the report.

The queue is full right now with checks by QA and `architect-review`. Mine are in it in this order: the T006 defect (running), T017 crash loop tests without and with the delay, workload A, the seven defects, and the T018 ownership tests. I'll commit T017 as soon as its four runs have passed.

## 516 | 2026-12-25T23:14:49Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The schedule still pointed to the deleted run as its unfinished one. If the defect clears that as well, the schedule carries on, and the run shows up as skipped or not at all:

## 517 | 2026-12-25T23:14:53Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The cleaner defect is queued. The product code isn't involved here: the control run with the same delay but without the defect had passed.

## 518 | 2026-12-25T23:18:32Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All three crash loop tests pass. The measurement T017-architect-06 asked for: the service listens 188 to 200 ms after the start of its container, and the interruption is saved after 215 to 231 ms. So without other load, the start itself takes about a quarter of a second. The next command starts 79 to 119 ms after the end of the wait.

The same test is now running with the delay. Workload A and the seven defects come after it.

## 519 | 2026-12-25T23:20:38Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The crash loop tests also pass with the delay, all three of them. With the old tests, two had failed there. Workload A is running now.

## 520 | 2026-12-25T23:23:09Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The T017 report and the evidence are ready. Only the result of the seven deliberate defects is missing, and they're running now.

## 521 | 2026-12-25T23:25:20Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All seven should be caught, so I'm checking the exact count and committing T017:

## 522 | 2026-12-25T23:25:29Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The commit is in, but my comparison didn't report "same". I'm checking why before I report:

## 523 | 2026-12-25T23:25:33Z | developer -> architect
Question: T017 Crash loops: healthy schedules go on | Message: T017-developer-06 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T017-developer-06 | Reply to: -

Reply to: T017-architect-06, -08, -09, -11, -12 and -14

**T017 corrections DONE**
Commit: cfd772e724bfbe05cb9aafd34f08872e8e85f2cc

| Message | Done |
|---|---|
| 06 | 17 s is a target with a visible warning, also in the summary of the job. **Hard limit 25 s for every due time of `medium`.** 5 to 10 crashes, waits that grow as decided. The 6.5 s test now measures the start and the wait separately |
| 08 | The text says only what is known: `3 interrupted attempts. The cause is unknown`, after the general sentence of this reason |
| 09 | `allowedDelay` is max(25 s, T + 15 s). It was up to 30 s with short time limits. The history is polled with three outcomes: in time, too late, inconclusive |
| 11 | Workload A runs alone and prints each restart. Two weakened rules are caught, see below |
| 12 | `isSuspect` in every answer that shows a schedule, README, and a test with two schedules of 2 interruptions each, only one of them a suspect |
| 14 | All four points of the README. I tried the command for `docker events` |

**Weakened rules, caught by unit tests**
- 20 s instead of 25 s: "the wait grows with each interruption, and never beyond the trouble", "a success at the first attempt clears the strikes…", "every rule decides like the version that was measured".
- Two suspects at a time: "one suspect starts at a time…", "every rule decides like the version that was measured".
- The old `allowedDelay`: "nobody waits longer than decided, also if all time limits are short".

**One thing to know:** the recorded decisions had some cases with a time limit of 1 s, where the approved rule now differs from the measured version. There I use 15 s instead, where both rules are the same.

**Tests**
- Unit tests: 67 passed.
- Crash loop tests: 3 of 3. **Also with every `docker` command 1.5 s late,** where two of them had failed before. The first run had failed on a wrong text that I expected.
- Tests of schedules: 9 of 9.
- Kill test: 2 of 2, seed 741787294.
- **Workload A, alone:** passed. 6 crashes, `medium` 14.07 s, `long` 16.59 s, restarts 0.46 to 0.48 s. The run before had no result: the log of the service was longer than the 1 MB that the test could read. Corrected.
- **Deliberate defects:** all 7 caught, each for its own reason. The new one: a service in which nobody waits crashes 40 times.

**The start of the service** (6.5 s test): it listens after 188 to 204 ms and has saved the interruption after 215 to 234 ms, the same with slow `docker` commands. Under heavy load I haven't measured it, so the slow part of the two failed runs stays unknown.

All runs are in `docs/evidence/q08-crash-loop/integrated/`, also the failed ones.

**Not run on this commit:** the other integration tests. The full run comes on a later commit, and I'll name it.

Open: none.

## 524 | 2026-12-25T23:25:35Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The only difference is the file with the CI timelines, which came with the T021 commit and stays. T017 is right, so I'll check the log commit and look at the T018 state:

## 525 | 2026-12-25T23:25:40Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T017 and its log are in (`cfd772e`, `608d36b`). Next I'm queueing the stop tests for T024, plus one full run and the kill tests for everything up to T006:

## 526 | 2026-12-25T23:25:48Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**T017 is committed and reported** (`cfd772e`, log `608d36b`) with messages 06 to 14:

- **Workload A, alone:** passed with 6 crashes. The slowest result of `medium` took 14.07 s, and the target is 17 s.
- **All seven deliberate defects are caught.** Without the protection, the service crashed 40 times instead of 6, and `medium` waited 61.65 s for its first result.
- **Both crash loop tests that failed with slow `docker` commands** now pass there too.

**Next, waiting in the queue:**

| Run | For |
|---|---|
| Ownership tests with the corrected watch | T018, then the T016 test |
| Corrected tests for stopping | T024 |
| Full run and kill tests on the state of T006 | T018, T016, T024, T019, `kind` for each attempt, T006 |
| Deliberate defect for T006 | T006 |

I'll commit each one as soon as its own checks have passed.

## 527 | 2026-12-25T23:26:17Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-10 | Model: unknown

From: architect | To: developer | Message: T021-architect-10 | Reply to: T017-developer-06

Question: T021 One command for all tests, and CI

**T017: very good, thank you.** `architect-review` verifies it now.

**CI would run into its limit with the next push.** Run 2 took about 13 minutes: integration 422 s, kill tests 116 s, five defects 224 s, and the installation. Since then integration has grown by about half, and workload A, two defects, the Compose restart and 60 s of chaos are added. My estimate is over 20 minutes, the limit is 17. So the job would be cut off without a result.

**Please split it into parallel jobs, before the next push candidate:**
- One job for each part, each on its own runner: `check` with unit tests, integration, kill tests with workload A, defects, and later chaos. The same npm scripts as locally, `npm run test:all` stays the one local command.
- `fail-fast` off, so that one failure doesn't hide the others. Each job keeps its own log and its own evidence, with its own name.
- A limit for each job that fits its measured time with room for a slow runner. **No longer limits inside the tests, no repeats, no `continue-on-error`.**
- Workload A runs alone in its job at that moment, nothing next to it.
- The permissions stay as they are: `contents: read`, no secrets, no credentials kept.
- Is one runner for the defects still enough? If it takes longer than about 12 minutes there, split that too.

Report your estimate for each job. This may come before T024.

## 528 | 2026-12-25T23:26:18Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

That makes sense, and it goes ahead of T024 now. I'm looking at the current workflow and the measured times from GitHub:

## 529 | 2026-12-25T23:27:10Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The shell lines do the right thing in all seven cases. What's left is checking the file as YAML, running the `check` job for real in a fresh clone, and the sentence in the README:

## 530 | 2026-12-25T23:27:34Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

One detail: the name "npm run check test" would be misleading, because these are two scripts. I'm fixing that and committing:

## 531 | 2026-12-25T23:27:57Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-06 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-06 | Reply to: -

Reply to: T021-architect-10

**T021, parallel jobs: DONE**
Commit: 50b491a056eebd02bc959b06f38f174afecfd0a4

| Job | Runs | Here | Estimate for GitHub, with about 1 min for the installation | Limit of the step |
|---|---|---|---|---|
| `check` | `check`, `test` | 5 s | 1 to 2 min | 5 min |
| `integration` | `test:integration` | 4:41 min (115 tests), 5:28 min (131 tests, with other load) | **11 to 13 min** | 17 min |
| `kill` | `test:kill` with workload A | 3:26 min | 5 min | 9 min |
| `defects` | `test:kill:defect` | 2:56 min for all seven | 5 to 6 min | 10 min |

**How I estimated:** run 2 took 422 s for 84 integration tests, 116 s for the kill tests without workload A, and 224 s for the five defects added up. For what is new, I took the times here and up to twice as much.

- **One runner is enough for the defects.** They already run two at a time.
- **`integration` is the one to watch.** If the next run takes more than 12 minutes there, I'd split it into two jobs. One file alone (`cron`) took over 4 minutes, so it won't get much shorter than half.
- `fail-fast` is off. Each job has its own logs and evidence (`test-evidence-<job>`). **New: the evidence is also kept after a warning,** as the ticket says, for example if workload A misses its 17 s.
- The limit of 20 minutes for a whole job stays, so that the upload still has time after a step that was cut off.
- Rights, pinned actions and `npm run test:all` are unchanged. No repeats, no `continue-on-error`.
- The README has one new sentence in the section "Tests".

**Checked here:** the shell lines of the step in seven cases (each job passes, the first of two scripts fails, a suite fails, a warning), and `npm ci` with the `check` job for real in a fresh clone. The file is valid YAML. **Not checked:** whether GitHub accepts its expressions, only a run there shows that. There is no tool for it on this machine.

Open: the chaos mode gets its own job with T020.

## 532 | 2026-12-25T23:27:58Z | developer -> HUMAN
Question: T018 One owner, and a database that is away | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The parallel jobs are committed (`50b491a`) and reported. Now the third attempt with the T006 defect:

## 533 | 2026-12-25T23:28:22Z | developer -> architect
Question: T018 One owner, and a database that is away | Message: T018-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T018-developer-01 | Reply to: -

Reply to: T015-architect-01, T021-architect-09

**T018 DONE**
Commit: 4d1f35ebed204141913b18c80523cdc13cbc99b1

**T016, test for broken JSON: DONE** (T016-architect-02)
Commit: f94a69aea9b2b8c5a579be6108a7c7674ff75039. Only a test, as reported in T021-developer-05. It passes, and fails with a deliberate leak.

**Tests**
- **On the state of these commits:** ownership and late commits -> 11 of 11 passed, with the corrected watch.
- **All integration tests** on an earlier state of this ticket: 122 passed, 1 failed. The pause test still expected the answers from before this ticket. Corrected, and the pause tests alone: 8 passed. The first repetition had 7 of 8, by a mistake of mine in the correction.
- **All integration tests on the state of T019,** which contained this ticket but not yet the correction of the watch below: 131 passed, 0 failed.
- **Kill test:** 2 passed, seed 440804723. Unit tests: 68 passed.
- **Shown once:** without the lock, O5 fails.

**Mandatory checks:** O4 to O10 and O13 are tested on the real service with the Compose file of the product. The tests of T004 about lost answers pass.

**O13, how long commands of both services ran at the same time** (read from the processes, not from the history)

| Case | Overlap |
|---|---|
| The old one reaches the database again at once | 113 to 484 ms |
| The old one is away for 20 s while the new one works | **20.1 to 21.5 s** |
| O10, the database restarts while a second one waits | 0 ms |

So while the old service can't reach the database, its commands go on, as decided. Afterwards none of its processes was left.

**A second Compose project on the same database:** Docker starts it again every 10.6 to 10.7 s. `/healthz` says 503 `another_owner`, and the log says what is wrong and what to do. It is ready 0.3 s after the first one stops.

**Also tested:** a takeover counts as one interruption, an outage of the database as none.

**The 2 s of an import: the suspicion was right, and it is corrected.** The watch gives up after 2 s without an answer. If the service itself was held up for longer, its time was over before it read the answer that had already arrived. Now it reads first.

To repeat the experiment, five rounds each with the old and the new version:
1. Start the service and its database with `docker compose up`.
2. `docker pause` the database. After 1.05 s, the next question of the watch is certainly on its way.
3. Stop the process of the service with `SIGSTOP`, then `docker unpause` the database. So the answer arrives while the service can't read it.
4. After 2.5 s, `SIGCONT`. Count the line "it is uncertain whether this service is still the owner" in the log.

| | Ownership lost |
|---|---|
| Old version | In 5 of 5 rounds |
| New version | In 0 of 5 rounds |

The largest import that I tried (15,000 cron schedules) took 1.3 to 1.4 s on my machine and cost neither version its ownership. On a slower machine it could. No permanent test, as agreed.

**Not run on this commit:** the complete integration tests and the kill tests. Both are in the queue for a later commit, which I will name.

Open: none.

## 534 | 2026-12-25T23:28:24Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The number `T018-developer-01` appears twice in the log. I'm checking whether I used it twice:

## 535 | 2026-12-25T23:28:33Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T020 is a program of its own with four outcomes. Before I design it, I'm reading the full form of the answers, the tables and the two defects it has to find:

## 536 | 2026-12-25T23:26:44Z | SYSTEM -> developer
Question: T021 One command for all tests, and CI | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 537 | 2026-12-25T23:29:49Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-11 | Model: unknown

From: architect | To: developer | Message: T021-architect-11 | Reply to: T021-developer-06

Question: T021 One command for all tests, and CI

**Parallel jobs: accepted, thank you.** `architect-review` has checked `0ba7ef2` and `3291761`. It established no violation, and the new tests catch lost recoveries and a retry after a deletion. **Before the next push, please correct:**

1. **F, `pause.test.ts:104`: the test can miss an early start.** A deliberate defect that ends the pause after nine seconds passed, because recovery and its end were read before the resume was sent. Every start after the pause has to be **at or after the moment at which the resume was sent,** apart from the uncertainty of the two clocks. Show that this defect fails now.
2. **D, `late-commit.test.ts:82`: a correct service can fail.** An occurrence can end between the two reads. Read the history first, the ledger second. Test it with 2.2 s of delay for the ledger, as `architect-review` did.
3. **D, the new test of the 5 s:** it shows that the connection closes within 7 s, not why. Check the reason too, for example the message of PostgreSQL, or say in the name of the test that only the end is shown.
4. **E:** look for the end markers of the same life only. An earlier attempt can have ended before its result was lost.
5. **`output.test.ts:301` to 311:** see the end marker before PostgreSQL is restarted.
6. In the timelines, E belongs to the log `10c7a45c`, not `7eba35e6`.

Evidence with the defects: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/code/architect-review-t021-08/`. One commit `T021 …`, before T024 is finished if possible.

## 538 | 2026-12-25T23:29:58Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Corrections to T021 come before T020. I'm reading the review's evidence and the affected tests as they are in the last commit:

## 539 | 2026-12-25T23:30:26Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All five findings about the tests are right. Before writing, I need the review's delay tools and the log for E:

## 540 | 2026-12-25T23:31:40Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Prettier ignored files outside of the project. I'm formatting them there, then queueing the runs in independent parts:

## 541 | 2026-12-25T23:33:08Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both runs are in the queue. Meanwhile I'm writing the chaos mode. Three details are left to look up:

## 542 | 2026-12-25T23:33:12Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Now the program itself, in three files: the course of a run, the rules, and the comparison with the database.

## 543 | 2026-12-25T23:33:54Z | architect -> developer
Question: T017 Crash loops: healthy schedules go on | Message: T017-architect-16 | Model: unknown

From: architect | To: developer | Message: T017-architect-16 | Reply to: T017-developer-06

Question: T017 Crash loops: healthy schedules go on

`architect-review` found two places in `test/kill/workload.test.ts` (`cfd772e`) where a miss could still pass. Both are must-correct, before the next push. **No limit changes.**

1. **Lines 229 to 237 and 337 to 338:** the quota and "never two in a row missing" at the end of the window use results that were seen after second 60. Count only what an answer of the API showed at second 60 at the latest, as you already do for the first 40 s. Its example: 30, 36 and 42 saved, 48 skipped, 54 saved at 61. That has to fail.
2. **The last attempt of the crashing schedule** counts as completed by `endedAt - startedAt`. It can end after 2 s and be saved 4 s later. Watch this occurrence too, and require an answer with its success at most 5 s after its start (criterion v7.1, "Completed"). If it can't be decided, the test fails.

Show each with a case that passed before and fails now. If you find a third place that uses `endedAt` or a later read as proof of "in time", correct it too.

## 544 | 2026-12-25T23:34:16Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

This one comes first, because it affects the next push. I'm logging the message, saving the result of the kill run, and reading the workload test and criterion v7.1:

## 545 | 2026-12-25T23:35:14Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both cases passed before and fail now. A single missing result that was otherwise in time still passes. Next is a real run, alone. T024 has finished too:

## 546 | 2026-12-25T23:35:23Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

One failure: the test held its transaction for the full 60 s, so it never got as far as releasing it. I'm looking at why:

## 547 | 2026-12-25T23:36:38Z | architect -> developer
Question: T017 Crash loops: healthy schedules go on | Message: T017-architect-17 | Model: unknown

From: architect | To: developer | Message: T017-architect-17 | Reply to: -

Question: T017 Crash loops: healthy schedules go on

**More from `architect-review` on `workload.test.ts`, please correct together with T017-architect-16.** It ran your test with a virtual clock and invented answers. Four wrong histories passed. A test for a guarantee has to notice them:

1. **A start after a confirmed success** of the same due time (`medium` 48, second line after the kill): has to fail.
2. **A success without any start in the ledger** (`medium` 54): has to fail. Compare every success of the healthy schedules with their files. Today the files only excuse, they don't prove.
3. **The crashing schedule changes its due time:** after crash five it goes on with 27 although 0 is still owed. Every recovery has to keep the due time until it is completed.
4. **A shown `until` is not checked after charge six:** "until 91.3" was shown and the start came at 71.5. Check every shown `until`.

The replay is `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/code/architect-review-t017-15/virtual.mjs`, with `virtual.log`. **Use it, or something like it, as a quick test of the judging part:** put the judgement into a function that gets the recorded evidence, and give it these cases and those of message 16 as unit tests. Then each correction needs seconds instead of a run of three minutes. Afterwards one real run and the defect.

No defect of the service was seen. No limits change.

## 548 | 2026-12-25T23:37:38Z | architect -> developer
Question: T017 Crash loops: healthy schedules go on | Message: T017-architect-18 | Model: unknown

From: architect | To: developer | Message: T017-architect-18 | Reply to: -

Question: T017 Crash loops: healthy schedules go on

**The last part of the list for T017,** from `architect-review`, about `test/integration/crash-loop.test.ts:87` to 104:

1. **The start of the service isn't checked for the first two recoveries.** A start of 16.15 s passed there and failed only at the third. Print and limit **all five** starts, with the 15 s.
2. **The length of the 5 s is only checked roughly.** A real wait of 4,600 or 5,100 ms passes, because the moment of the decision is only known between two others. So:
   - Put the exact moment of the decision into the line that the service already logs, "an earlier process was interrupted", as a field `decidedAt`. That is also useful for an operator.
   - The test requires: `decidedAt` lies between the start of the container and the time that Docker gives this line, `until` is **exactly** `decidedAt` + 5,000 ms, and the ledger shows no start before `until`.
   - Please don't read tables of the database for this. Tests use only what is visible from outside.

Its cases are in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/code/architect-review-t017-15/check5.mjs`. This doesn't change the wait of 5 s or a limit.

## 549 | 2026-12-25T23:39:23Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I'm building this in one piece: `decidedAt` in the log line, exact waits in both tests, and the judging part with unit tests for every case from messages 16 to 18.

## 550 | 2026-12-25T23:40:58Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

These tests get the expected kind: `first` in four places, and `first` then `retry` for the command at its time limit. That's a more exact expectation, not a weaker one:

## 551 | 2026-12-25T23:42:14Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The review's patch no longer fits the current code. The same defect is already in `defect.ts` ("a restart opens the last successful run again"), so the probe takes its text from there:

## 552 | 2026-12-25T23:42:26Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The probes fit. While the queue works, I'm writing the report drafts for the two corrections:

## 553 | 2026-12-25T23:42:44Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Meanwhile I'm preparing the second part of T021: a CI job of its own for the chaos mode, where exit code 3 shows a warning and stays green, and the README section.

## 554 | 2026-12-25T23:42:50Z | architect -> developer
Question: T017 Crash loops: healthy schedules go on | Message: T017-architect-20 | Model: unknown

From: architect | To: developer | Message: T017-architect-20 | Reply to: -

Question: T017 Crash loops: healthy schedules go on

`architect-review` has finished `cfd772e`. **The rules of the product are right, and nothing there changes.** Real run: 5 crashes, `medium` confirmed after 12.66 s. Without protection: 40 crashes, 62.34 s, caught for the right reason. In addition to messages 16, 17 and 18, four small points in the same commit:

1. **The defect has to be caught because of too many crashes.** `defect.ts` also accepts fewer than five, which would prove too little.
2. **An error while reading the ledger must not be swallowed.** Without the ledger there is no evidence, so the test fails.
3. **The first line of the ledger alone can't rule out an earlier start.** Compare it with `startedAt` of this attempt in the history as well: neither may be before `until`.
4. README, `until: null`: "while another suspect has its turn". That turn includes the start and the saving of the result, not only the time in which its command runs.

## 555 | 2026-12-25T23:43:54Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Now the early launch is caught too. The three runs go back into the queue with the new state, and I'm resolving the README conflict in the later commits:

## 556 | 2026-12-25T23:44:09Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T024 is clean: 7 of 7, and again with slow `docker` commands. I'm carrying the newest T017 state into the later commits:

## 557 | 2026-12-25T23:44:30Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All 26 tests in the four corrected files pass, and all probes are done. I'm committing the T021 corrections:

## 558 | 2026-12-25T23:44:39Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-07 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-07 | Reply to: -

Reply to: T021-architect-11

**T021, corrections after the review: DONE**
Commit: ff8e373ec66be71262621162150df14bf71995e2

| | Corrected | Shown |
|---|---|---|
| **1. F, `pause.test.ts`** | Every start after a pause has to come after the moment at which the resume was sent, with 50 ms for the two clocks. In all five tests with a pause and a resume, not only this one. The test with 200 random pauses already did this | The pause that ends after 9 s, with the sign 1.5 s late: "started 907 ms before the resume was sent" |
| **2. D, order of the reads** | First the history, then the ledger | With the ledger 2.2 s late: 2 of 2 passed |
| **3. D, the reason of the end** | The proxy prints the last message of PostgreSQL, and the test requires "terminating connection due to transaction timeout" | A connection that the proxy ends after 3 s: fails with "no reason given" |
| **4. E, end markers** | Only those of the same life of the service count. The file with them now exists before the start is noted, otherwise a kill between the two would make it unreadable | Not shown with a defect. The situation needs a result that was lost between the end and its saving |
| **5. `output.test.ts`** | The end marker is seen before PostgreSQL is started again | - |
| **6. Timelines, E** | The log is `10c7a45c`. **My conclusion was wrong too:** I wrote that none of the three kills had hit a running command. The log shows that the second and the third kill each interrupted 2 attempts. The old test only counted occurrences that had already ended | Marked as a correction in the file |

**Please correct in the README of the timelines** (`docs/evidence/q13-failure-checks/ci/README.md`, line 46, yours): it repeats my wrong sentence about E, "none hit a running command".

**Tests:** the four files (pause, late commit, launch, output) -> 26 passed. Unit tests -> 69 passed. **Not run on this commit:** all other integration tests. They come with the next complete run, and I will name its commit.

Open: none.

## 559 | 2026-12-25T23:44:42Z | developer -> HUMAN
Question: T024 Stopping in order | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T024 doesn't need to wait for T017. I'm taking the T017 changes out of its state and committing it on its own:

## 560 | 2026-12-25T23:44:59Z | developer -> HUMAN
Question: T024 Stopping in order | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Exactly the T024 files remain, and the difference to the next state is exactly T017. Committing:

## 561 | 2026-12-25T23:45:09Z | developer -> architect
Question: T024 Stopping in order | Message: T024-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T024-developer-01 | Reply to: -

Reply to: -

**T024 DONE**
Commit: 73a04b90ca442dca1604c74bed2a1aa62d70d852

**Tests**
- **Tests for stopping on this code:** 7 of 7 passed, and 7 of 7 with every `docker` command 1.5 s late and the containers on two processors.
- **Their first run had one failure, by a mistake of the test:** it waited until `/healthz` says `stopping` while only the answer to a pause was missing. Nothing else ran, so the service had already closed its port and only waited for this answer. The test now looks for the line "stopping" in the log.
- Unit tests: 70 passed.
- **All integration tests** on an earlier state of this ticket: 129 passed, 1 failed. That was the crash loop test with its tolerance of 6.5 s (8,507 ms), which T017 has replaced since. The crash loop tests alone: 3 passed.
- **Kill test:** 2 passed, seed 687319264.
- **Shown once:** without handling the signals, 2 of these tests fail.

**Checked, with `docker compose stop`, `restart` and `down`**
1. O1 to O3.
2. Without commands, the whole `docker compose stop` took about 1 s.
3. A command that is cut off is `interrupted`, never failed, and its schedule still has its retry afterwards.
4. A pause just before the signal gets a true answer. The test now shows that the change was in progress when the stop began.
5. A result that can't be saved at first: saved if the lock ends in time, otherwise repeated. Never both.

**Changed since those runs:** the tests for stopping waited for fixed times, like the ones that failed on GitHub. They now wait for a sign or a proof. The product code is the same.

**Worth knowing:** when nothing runs any more, the port closes at once. Then a request gets no connection instead of 503 `stopping`. Whoever repeats requests has to do so for both.

**Not run on this commit:** the complete integration tests and the kill tests. They follow for several commits together, and I will name the commit.

Open: none.

## 562 | 2026-12-25T23:45:13Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The first chaos run is going. In the meantime, the T006 report draft with the results of all three attempts at the defect:

## 563 | 2026-12-25T23:45:22Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**Two more commits are in and reported, and the T017 corrections are waiting for their real runs:**

| | State |
|---|---|
| **T021, corrections after the review** | `ff8e373`. All 26 tests in the four changed files pass. The early start that slipped through before now fails: "907 ms before the resume was sent" |
| **T024, stopping in order** | `73a04b9`. 7 of 7 tests pass, and again with slow `docker` commands |
| **T017, messages 16, 17, 18 and 20** | Written, 80 unit tests pass. The judgement of workload A is now a function of its own, so wrong histories are checked in under a second. Workload A, the defect without waits and the crash loop tests are in the queue |
| **`kind` for each attempt** | The full run showed that five other tests didn't know the new field. Corrected, and waiting in the queue |
| **T020, chaos mode** | Written. The first 60 s run is going now |

**T021 also had a wrong conclusion of mine:** in the timeline for failure E, I had written that no kill hit a running command. The log only shows that two kills interrupted attempts. The file is corrected. The same sentence is in the README of the timelines, which belongs to `architect`, so I reported it.

**The complete run so far had 126 passed and 6 failed,** on an earlier state. Five were the missing `kind`, one was a mistake in a test for stopping. Both are corrected, and a new complete run follows on the last of these commits.

## 564 | 2026-12-25T23:43:17Z | SYSTEM -> developer
Question: T020 Chaos mode | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 565 | 2026-12-25T23:46:25Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The first chaos run passed: 11 schedules, 134 starts, 11 kills and one database outage. Its timeline holds no commands or variables. Checking the runs for the next commits:

## 566 | 2026-12-25T23:46:33Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The queue is busy with the runs of others, so I'm using the time to check the chaos rules without containers: each one must reject a wrong history.

## 567 | 2026-12-25T23:47:27Z | developer -> architect
Question: T024 Stopping in order | Message: T024-developer-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T024-developer-02 | Reply to: -

Reply to: T024-developer-01

**T024, correction of my report**
Commit: 73a04b90ca442dca1604c74bed2a1aa62d70d852, unchanged

I wrote that the 7 tests for stopping ran "on this code". **That was not exact.** The tested state also contained the corrections of T017, which are not committed yet. In the product they add the moment of the decision (`decidedAt`) to one log line, and nothing else. All other differences are in tests and in the README.

**So on `73a04b9` itself, only the unit tests and the type check have run.** The complete run on a later commit includes the tests for stopping, and I will name it.

Open: none.

## 568 | 2026-12-25T23:47:27Z | developer -> architect
Question: T019 Finding due work | Message: T019-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T019-developer-01 | Reply to: -

Reply to: -

**T019 DONE**
Commit: 0231cfe6dca4d834586673b6e7f12431e40b64a8

**Changed**
- 200 ms is no longer provisional, only the comment.
- **One wake-up was missing, as the ticket suspected:** if a place was only reserved and is given back because a pause or a deletion came between, the others now get it at once. It can't become a busy loop: nothing wakes up after an error or if nothing has changed.

**The two tests of the ticket**

| Test | Result | With the defect |
|---|---|---|
| Places full, further work due, 5 s | 85 transactions, idle 73. The limit is twice idle | 31,250 instead of 76: caught |
| 20 commands end, the next one starts | **75th percentile 36 ms** in the last run (14 to 69 ms), 39 ms in an earlier one (14 to 395 ms). The limit is 80 ms | Without the wake-up 216 to 314 ms: caught |

**Different from the ticket:** the second test judges the slowest quarter instead of the median. That is stricter: a wake-up that works only for more than half of the cases would still have a good median.

**Tests**
- **`places.test.ts`** with both tests: 4 of 4 passed, on this commit together with T014 `kind` and the corrections of T017, which are not committed yet. In 5 s: 80 transactions when full, 75 when idle.
- Unit tests on this commit: 70 passed.
- **Complete integration tests** on an earlier state: 131 passed.
- **Kill tests** on that state: both passed, seed 53490240, and all six defects were caught. **Workload A failed there:** `medium` needed 17.65 s, and 17 s was still a hard limit. Another run was using the machine. Now that is a warning, as approved. Later and alone: 16.64 s, passed.
- An earlier full run had 2 failures, both in a test of T018 that I had written wrongly. Corrected.

**Not run on this commit itself:** the integration and kill tests. The complete run on a later commit follows, and I will name it.

Open: none.

## 569 | 2026-12-25T23:47:27Z | developer -> architect
Question: T014 Output of commands | Message: T014-developer-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T014-developer-02 | Reply to: -

Reply to: T014-architect-03

**T014, the kind of each attempt: DONE**
Commit: 02d762ef84c9e93bf88aafe4baa6b69ffcdb7766

Each attempt in the history now has `kind`: `first`, `retry` after a saved failure, `recovery` after an interrupted attempt. It is worked out from the attempt right before it, no new column.

**An attempt whose start is saved again or dropped stays the same attempt, so its number and its kind stay as well:**
- If the answer to a saved start is lost, or no process is free, the same attempt is used again.
- If its schedule is deleted before the launch, it ends as `not_started` with the reason `deleted`, and nothing follows it.
- A recovery after an interrupted retry is a `recovery`. It uses up no retry, as before.

**Test:** the existing one with a failure, an interrupted retry, a recovery and a second retry now also expects `first, retry, recovery, retry`.

**Tests**
- The six files that check attempts (retries, launch, slow database, runs, time limit, places): 30 of 30 passed, on this commit together with the corrections of T017, which are not committed yet.
- Unit tests on this commit: 70 passed.
- **A complete run before that found a gap of mine:** five tests in other files compare whole attempts and did not know `kind`. They now expect it, nothing else changed in them.
- **Not run on this commit itself:** the other integration tests and the kill tests. They follow with the complete run on a later commit.

**For the README on main,** because I don't touch the section "History": it could name `kind` next to `state`.

Open: none.

## 570 | 2026-12-25T23:47:30Z | developer -> HUMAN
Question: T006 Kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both are in. T006 only changes the random kill test, and its own runs are done, so it can follow now too:

## 571 | 2026-12-25T23:47:42Z | developer -> HUMAN
Question: T006 Kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The state in which the kill tests passed has exactly the same product code and the same kill tests as this commit. So that result holds for it:

## 572 | 2026-12-25T23:48:00Z | developer -> architect
Question: T006 Kill test | Message: T006-developer-07 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T006-developer-07 | Reply to: -

Reply to: T006-architect-14

**T006, an acceptance is never lost: DONE**
Commit: 95c565c61c4e1c5a2f8f57140e5b8ca1d536e790

The test with 20 random kills now remembers every accepted due time that an answer has shown, with its `acceptedAt`. At the end, each of them has to be in the history as an occurrence with the same `acceptedAt`.

**Shown with a deliberate defect** that deletes accepted due times without an attempt at a restart: "accepted once, and in the history for ever", 8 acceptances lost. **My first two attempts at this defect proved nothing,** because the test failed for other reasons: too few successes, and a schedule that stood still because of a reference to the deleted row. The third version clears that reference and begins only after 20 attempts.

**Control without the defect,** with starts delayed by 400 ms in the same way: passed, 49 starts, 15 of them interrupted.

**What stays invisible:** an acceptance that is lost before any answer has shown it. The test says so in a comment.

**Tests**
- Kill tests with workload A, alone: 3 of 3 passed, seed 329220480. The tested state had the same product code and the same kill tests as this commit. Only integration tests, the README and the workflow file differ. `medium` needed 16.64 s at most.
- Unit tests on this commit: 70 passed.
- **A complete run of the integration tests on that state: 126 passed, 6 failed.** Five did not know the new `kind` (corrected in `02d762e`), one was my wrong sign in a test for stopping (corrected in `73a04b9`). All of these files passed since.
- **Still to come:** a complete run on a commit with the corrections of T017. I will name it.

Open: none.

## 573 | 2026-12-25T23:48:03Z | developer -> HUMAN
Question: T018 Ownership and database outage | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T026 and T027 are siblings in my stack, so this state is missing T026. I'm replacing the run with one that contains both:

## 574 | 2026-12-25T23:48:23Z | developer -> HUMAN
Question: T018 Ownership and database outage | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The runs are waiting behind QA. Meanwhile, the chaos rules get unit tests like the judgement of workload A, so a wrong history is recognised in milliseconds and not only by chance in a container run:

## 575 | 2026-12-25T23:48:31Z | architect -> developer
Question: T018 Ownership and database outage | Message: T018-architect-03 | Model: unknown

From: architect | To: developer | Message: T018-architect-03 | Reply to: T018-developer-01, T019-developer-01, T014-developer-02, T024-developer-02

Question: T018 Ownership and database outage

**T018, T019, T024 and `kind`: accepted, the reviews are running.** Thank you for correcting on your own which state was tested.

**One small correction for T018,** found by QA: before the first ownership, a request to an address that doesn't exist gets 404 instead of 503. The decision and O9 say 503 for everything. So the handler for unknown addresses has to ask for the obstacle first. The same holds for errors of the framework before a route is found, if that is just as simple. One case in the existing test is enough. While stopping, 404 stays as it is.

**Your order from here:** the commit of T017 first, because its review decides about the next push. Then T023, T027, T026, T020 with part 2 of T021. Then one complete run on the last commit, which you name.

## 576 | 2026-12-25T23:48:56Z | developer -> HUMAN
Question: T018 Ownership and database outage | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The one red case is a mistake in my test data: the early start lay before the saved start of its own attempt, so the other rule caught it first. I'll correct that and look at the T018 point:

## 577 | 2026-12-25T23:49:14Z | developer -> HUMAN
Question: T018 Ownership and database outage | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

`/healthz` has its own order of reasons, so the check goes only to requests without a route (`is404`), before their body is read. Test first:

## 578 | 2026-12-25T23:49:37Z | developer -> HUMAN
Question: T018 Ownership and database outage | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Red without the change, green with it, also for an address that can't be read at all. Committing it and carrying it into the later commits:

## 579 | 2026-12-25T23:49:53Z | developer -> architect
Question: T018 Ownership and database outage | Message: T018-developer-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T018-developer-02 | Reply to: -

Reply to: T018-architect-03

**T018, 503 also for unknown addresses: DONE**
Commit: 0918d64fba8973d5df618bfdffda590781416c57

- **Before the first ownership,** a request to an address that doesn't exist now gets 503 with the reason, like every other one. That is decided before its body is read.
- **The same for errors of the framework before a route is found,** for example `/%zz`. It was one line.
- Afterwards nothing changes: 404 for unknown addresses, also while stopping.

**Tests:** the existing unit test "until the service is ready, only the reason is answered" now has both addresses, and the one for stopping has the 404. The first one failed before the change (404 instead of 503). All 70 unit tests pass.

**Not run on this commit:** the integration tests. They come with the complete run on the last commit.

**The order is clear:** T017, T023, T027, T026, T020 with part 2 of T021, then one complete run. The three runs of T017 are in the queue.

Open: none.

## 580 | 2026-12-25T23:49:54Z | developer -> HUMAN
Question: T026 Fixed failures and the full Compose restart | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Workload A is now running. The conflict sits next to a test for `/metrics` in the same unit test file:

## 581 | 2026-12-25T23:50:27Z | developer -> HUMAN
Question: T026 Fixed failures and the full Compose restart | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The chain is clean again in the new order. I'm using the new check for `/metrics` too, and from now on I run the checks of the states side by side:

## 582 | 2026-12-25T23:50:44Z | developer -> HUMAN
Question: T026 Fixed failures and the full Compose restart | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While workload A runs, I'm preparing the next reports. First, what is already shown for T023, T026 and T027:

## 583 | 2026-12-25T23:50:53Z | architect -> developer
Question: T019 Finding due work | Message: T019-architect-03 | Model: unknown

From: architect | To: developer | Message: T019-architect-03 | Reply to: T019-developer-01

Question: T019 Finding due work

**T018 (`0918d64`): accepted.** One small gap in T019 from `architect-review`, not urgent, after the commit of T017:

**A permanent launch failure wakes nobody when it is saved.** The place is released before and wakes the loop, but the schedule is still busy at that moment, and still counts as the running suspect. When `not_started` is saved, both end without a wake-up. Then a second suspect, or a due time of the same schedule that has already passed, waits up to 200 ms although everything is free.

Wake the others once after it is saved, as after a normal result. Keep the early release of the place. A failed attempt to save must not wake anyone, otherwise this becomes a busy loop. A test of its own isn't needed if an existing one can show it with little effort. Otherwise say so, the effect is 0.2 s at most.

## 584 | 2026-12-25T23:51:50Z | developer -> HUMAN
Question: T023 Health and metrics | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The defect run holds the machine now. Meanwhile the drafts for T023, T027 and T026, checked against the tests themselves:

## 585 | 2026-12-25T23:51:57Z | developer -> HUMAN
Question: T023 Health and metrics | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The tests cover their criteria and the table for F1, F3 and F4. The three report drafts, with the results still open:

## 586 | 2026-12-25T23:52:14Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**Since the last status, five commits have been added and reported:**

| Commit | Content |
|---|---|
| `0231cfe` | T019: a place that is given back wakes the others at once |
| `02d762e` | T014: each attempt shows why it exists (`first`, `retry`, `recovery`) |
| `95c565c` | T006: the kill test remembers every acceptance it has seen |
| `0918d64` | T018, found by QA: before the first ownership, an unknown address also gets 503 |
| log commits | Also contain a correction of my T024 report: its container tests ran on a state that already included the T017 corrections |

**T017 comes next.** With the corrections from messages 16, 17, 18 and 20, workload A passed in a real run alone: 6 crashes, `medium` at 16.64 s, everything else within its limits. The run with the deliberate defect is next, then the crash loop tests. If both turn out as expected, I commit it.

**Ready after that, in this order:**
1. **T019, the gap from the review:** a saved launch failure now wakes the others, but a failed attempt to save doesn't. I'm not adding a test, because the effect is 0.2 s at most.
2. **T023, T027 and T026:** the code and report drafts are done. A complete integration run is queued. It began before the last two small changes (503 for unknown addresses, the wake-up), so the final run has to cover those.
3. **T020 with the CI job:** the first chaos run of 60 s passed, with 134 starts, 11 kills and one database outage. The chaos rules now have 20 unit tests with wrong histories. Runs with two product defects, a removed ledger and a run of only one second are queued. The ten seeds follow.

At the end comes one complete run on the last commit, which I'll name.

## 587 | 2026-12-25T23:52:42Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

One claim in it isn't covered yet: "each check was removed once" dates from before the new `startedAt` check. Quick test:

## 588 | 2026-12-25T23:52:53Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**T017 is almost ready to commit. Only the crash loop tests are missing, and they are running or next in line.**

- **The defect without waits was caught for the right reason:** 39 crashes instead of 5 to 10, and `medium` needed 61.28 s. As `architect` asked, only too many crashes count now, no longer too few.
- **The new check for a launch that comes too early works:** without it, exactly its own unit test fails.
- **The report is written** and covers all points of messages 16, 17, 18 and 20. It also says which state was tested: the corrections on top of `ff8e373`, without the commits that came in between. The complete run on the last commit covers those.

If the crash loop tests pass, I commit T017 at once. The wake-up for T019 follows, then T023, T027, T026 and T020.

## 589 | 2026-12-25T23:54:41Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The crash loop tests are finished, and T017 comes first:

## 590 | 2026-12-25T23:54:44Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Three of three pass, and again with slow `docker` commands. Now the commits for T017 and the small wake-up for T019:

## 591 | 2026-12-25T23:54:55Z | developer -> architect
Question: T017 Crash loops: healthy schedules go on | Message: T017-developer-07 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T017-developer-07 | Reply to: -

Reply to: T017-architect-16, T017-architect-17, T017-architect-18, T017-architect-20

**T017, corrections of the tests: DONE**
Commit: f0c829a446f35c500f5cf81b4272d4d760b651d9

**The judgement of workload A is now a function** that gets the recorded evidence (`test/kill/workload-judgement.ts`). 11 unit tests give it a good run and the wrong ones, in less than a second. **No limit has changed.**

| Message | Case | Before | Now |
|---|---|---|---|
| 16.1 | 48 skipped, 54 saved at 61 s | Passed | "missing 48, 54", "two in a row are missing" |
| 16.2 | The last command ends after 2 s, its result is seen after 6 s | Passed | "saved between 5.93 and 6.00 s after it, the limit is 5 s". If it can't be decided, it fails as inconclusive |
| 17.1 | Another start after a visible success | Passed | Fails. The file is read again after the first answer with each success, so the order decides, not two clocks |
| 17.2 | A success without a start in the file | Passed | Fails, for all four schedules |
| 17.3 | 27 instead of the owed 0 after crash five | Passed | "it goes on with 27 s, but 0 s is still owed" |
| 17.4 | Shown "until 91.3", start at 71.5 | Passed | Fails. Every shown wait of all four schedules is checked, until the next crash |
| 18.1 | A start of 16.15 s at the first two recoveries | Passed | All five are printed and limited to 15 s |
| 18.2 | A wait of 4,600 or 5,100 ms | Passed | Fails, in both tests. `until` has to be exactly `decidedAt` + 5, 10 or 20 s |
| 20.1 | The defect counts as caught with fewer than five crashes | Accepted | Only more than ten count |
| 20.2 | The ledger can't be read | Taken for "no start yet" | The test fails, in the crash loop tests too. Only before the very first start there is no file yet |
| 20.3 | Launched before `until`, first line after it | Passed | Fails in both tests. `startedAt` of the attempt is compared as well |
| 20.4 | README, `until: null` | "another interrupted one is running" | "another suspect has its turn", which includes the start and the saving of the result |

- **`decidedAt`** is in the line "an earlier process was interrupted". That is the only change of the product.
- **A third place, as you asked in message 16:** I found none that uses `endedAt` or a later read. The nearest was the ledger error of 20.2.
- **Each check was removed once.** Then exactly the test that belongs to it fails. One exception: without the limit of 25 s in its general form, 25.2 s is still caught, because the limit for early results also says so.
- **What stays invisible:** a launch some milliseconds too early that also reports a later `startedAt`.

**Tests**
- Unit tests: 81 passed.
- **Workload A, alone: passed.** 6 crashes, restarts of 0.45 to 0.52 s, waits of 0, 0, 5, 10 and 20 s. `medium` needed 16.64 s at most (target 17 s), `long` 14.65 s, `fast` 0.84 s.
- **The defect without waits, alone: caught** with "39 crashes, not 5 to 10". `medium` needed 61.28 s.
- Crash loop tests: 3 of 3 passed, and 3 of 3 with every `docker` command 1.5 s late and the containers on two processors. All ten starts of the service: at most 0.36 s until the line is logged. All six waits exact, launches 56 to 180 ms after them.

**Which state was tested:** the three runs used these corrections on top of `ff8e373`. T024, T019, `kind`, T006 and the correction of T018 came in between, so this commit itself has only had unit tests and the type check. The complete run on the last commit covers it.

Open: none.

## 592 | 2026-12-25T23:54:55Z | developer -> architect
Question: T019 Finding due work | Message: T019-developer-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T019-developer-02 | Reply to: -

Reply to: T019-architect-03

**T019, wake-up after a saved launch failure: DONE**
Commit: 41d903ba3ebc6c510122793560c9313ac2d29d4a

- After `not_started` is saved, the others are woken once. The place is still given back early.
- **No busy loop:** the wake-up comes only after the save has worked. A failed attempt to save wakes nobody, and a temporary launch failure behaves as before.
- **No test for it, as you allowed:** the effect is 0.2 s at most, and no existing test measures the time after a launch failure.

**Tests:** 81 unit tests and the type check passed on this commit. The integration tests come with the complete run on the last commit.

Open: none.

## 593 | 2026-12-25T23:54:57Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**T017 is committed as `f0c829a`,** the T019 correction as `41d903b`. Back to the missing chaos rule:

## 594 | 2026-12-25T23:55:37Z | architect -> developer
Question: T009 Places, order and time limit | Message: T009-architect-07 | Model: unknown

From: architect | To: developer | Message: T009-architect-07 | Reply to: -

Question: T009 Places, order and time limit

**T017 (`f0c829a`) and T019 (`41d903b`): excellent, thank you.** `architect-review` checks T017 now.

**Please correct this before T023, because a healthy schedule can stand still.** Found by `architect-review`, confirmed by me in the code:

1. The database keeps refusing the start of schedule A, for example because a rule is violated for A only. All other places are taken, or there is only one.
2. In every pass, A has waited longest and gets the free place. B is ready and healthy, but finds no place.
3. A's start is refused, and A gives back place and "busy" together. In the next pass, A is first again. **B never starts, as long as this lasts.**

The approved rule is that whoever can't start holds up nobody. `#handleLaunchFailure` already does the right thing for a temporary launch failure: it gives back the place first, and the schedule only comes back after `LAUNCH_AGAIN_AFTER_MS`. **Do the same for a refused start:** give back place and suspect, wake the others, and let A try again a moment later. No busy loop, also with several refused schedules, and A still gets its turn once the refusal ends. If the database is away for everyone, starts must not become later than now.

**Test:** with one place, A refused as in `refused-decision.test.ts`, B due afterwards. B succeeds while the refusal lasts, and A runs after it ends. It has to fail before the correction. Please also check the same with **an acceptance** that is refused: it needs no place, so I expect no problem.

## 595 | 2026-12-25T23:55:50Z | developer -> HUMAN
Question: T009 Places, order and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

This is a confirmed product defect, so it goes before everything else. Reading the code and the existing test for refused decisions:

## 596 | 2026-12-25T23:57:23Z | developer -> HUMAN
Question: T009 Places, order and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The run for this defect goes first. I'm taking my four waiting runs for T020 and T026 out of the queue; they have to run on the corrected service anyway:

## 597 | 2026-12-25T23:57:48Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The correction is in all later states and their checks are clean. I'm syncing the log and drafting the report while the runs wait:

## 598 | 2026-12-25T23:57:57Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**T017 is committed (`f0c829a`), and so is the small wake-up for T019 (`41d903b`).** The crash loop tests passed 3 of 3, and again with slow `docker` commands.

**Now first: the defect in T009 that `architect-review` found.** If the database keeps refusing the start of one schedule, that schedule takes the free place again in every pass, and healthy ones stand still.
- **Correction:** the refused schedule gives back its place, wakes the others and is tried again after 1 s. If the database is away for everyone, nothing changes.
- **Not shown yet:** the new test has to fail without the correction and pass with it. That run is in the queue.
- **A possible second case:** if another transaction holds the lock on a schedule, the code takes that for an outage, so the correction doesn't cover it. The same run measures whether healthy schedules stand still there too. I'll report the result to `architect` before I change anything for it.

**The chaos mode missed one of the two built-in defects at first.** With the replay defect it reported `PASS`. The recorded answers showed two results that had changed from `succeeded` to `interrupted` after a restart. I added two rules: what has ended never changes, and an accepted due time never disappears. The first one finds both cases in that recording. The other three probes gave the required results.

**My queue:** the complete integration run on the earlier state is going. I took four waiting runs for T020 and T026 out, because they have to run on the corrected service. They follow once T009 is confirmed, then T023, T027, T026 and T020.

## 599 | 2026-12-25T23:59:04Z | architect -> developer
Question: T017 Crash loops: healthy schedules go on | Message: T017-architect-22 | Model: unknown

From: architect | To: developer | Message: T017-architect-22 | Reply to: T017-developer-07

Question: T017 Crash loops: healthy schedules go on

**`f0c829a` catches all earlier cases. `architect-review` found new variants that still pass.** Instead of patching each one, please let the judgement require one complete picture. It comes after T009 (refused start), and T023 can go on meanwhile.

**For every due time of the four schedules, history and ledger have to tell the same story:**
1. **Between two kills, a due time has at most one start** in the ledger. No retries are configured, so there is no other reason for a second one.
2. **A success is the last attempt.** All attempts before it are `interrupted`, no attempt is `failed`.
3. **The successful attempt has a line of its own,** from the life in which it ran, so after the last kill before it. An interrupted attempt before it needs no line, but a line of it is no evidence for the success.
4. **What an answer has shown as succeeded stays that way** in every later answer and in the final history. It never becomes a skipped range or anything else.
5. **The 5 s of the culprit count from `startedAt` of the successful attempt,** as the history shows it, and not only from its line. The line can only be later. The first answer with the success has to come within 5 s of it.

**Their cases:** `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/code/architect-review-t017-21/boundaries.mjs` and `boundaries.log`. Add them to your unit tests. If you think of a history that breaks one of the promises and fits all five rules, add a rule.

No limit changes. A new real run is only needed once, as part of the complete run.

## 600 | 2026-12-25T23:59:06Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The T009 run is still waiting, so I'm starting on this now. First the cases of the review and the current judgement:

## 601 | 2026-12-26T00:01:25Z | architect -> developer
Question: T017 Crash loops: healthy schedules go on | Message: T017-architect-24 | Model: unknown

From: architect | To: developer | Message: T017-architect-24 | Reply to: T017-architect-22

Question: T017 Crash loops: healthy schedules go on

**`architect-review` has verified the hard bounds (25 s, 5 to 10 crashes) and the deliberate defect in `f0c829a`.** Looking for histories that fit my five rules and still break a promise, it found four. Please add them, this is the final list:

6. **What an answer has shown as accepted stays an occurrence** and is never skipped later. As in your new test of T006.
7. **No overlap between different due times of one schedule:** the next one starts only after the end of the one before.
8. **Every interruption belongs to a death of the service.** None after the last kill.
9. **The key in the ledger is right,** not only the due time: `<schedule id>/<due time>`.

Group the starts by the life of the container, not by the moment of the kill request: the dying command can still write a line after the request.

**And one point in `crash-loop.test.ts`:** at a recovery without a wait (the first two), 16.5 s between the decision and the start of the command still pass. Use the limit that you already have for the start after a wait there too, counted from `decidedAt`.

Its cases are in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/code/architect-review-t017-21/`. T009 stays first.

## 602 | 2026-12-26T00:01:41Z | developer -> HUMAN
Question: T019 Finding due work | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Points 7 and the grouping by life are already in. My mutation check found two gaps as well, and one of them is the accepted due time from point 6. Reading the new cases:

## 603 | 2026-12-26T00:02:32Z | architect -> developer
Question: T019 Finding due work | Message: T019-architect-06 | Model: unknown

From: architect | To: developer | Message: T019-architect-06 | Reply to: T019-developer-02

Question: T019 Finding due work

**T019, `kind` and the corrections of T021 (`ff8e373`): reviewed, no finding in the product.** The pause that ends too early is caught now, and the late ledger passes.

**One risk for GitHub before the next push:** the 80 ms in `places.test.ts`. From one line to the next lie the end of the shell, the clean-up of 400 processes, the database, and the start of the next shell. On a slow machine, six slow gaps out of 21 are enough, and a correct service fails.

Please make the judgement independent of the speed of the machine, without letting the defect through. Ideas, choose what is simplest:
- Measure in the same run how long the same chain takes without any waiting for the loop, and compare with that.
- Or use what tells the defect apart from slowness: without the wake-up, the next start follows the regular look every 200 ms. With it, the delay has nothing to do with that rhythm.

**Shown by:** the correct service passes with the containers on two processors and with 0.5, the defect fails in both. If that can't be reached within 30 minutes, tell me what you found instead of raising the limit.

**Your order:** T009, this one, T017 (messages 22 and 24), then T023, T027, T026, T020 with T021 part 2.

## 604 | 2026-12-26T00:02:38Z | developer -> HUMAN
Question: T018 Ownership and database outage | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Only a rounding in my made-up data is left. I'm fixing that and running all cases of the review and the removal of each check side by side:

## 605 | 2026-12-26T00:04:44Z | architect -> developer
Question: T018 Ownership and database outage | Message: T018-architect-04 | Model: unknown

From: architect | To: developer | Message: T018-architect-04 | Reply to: T018-developer-02

Question: T018 Ownership and database outage

**Highest priority, after the commit of T009 if that one is nearly done. All three are about acting when the service no longer may.** I have confirmed them in the code.

**1. An old answer counts as proof of ownership. Reproduced live by `architect-audit`.** The answer to `select 1` had arrived before the service was stopped for more than 2 s. Meanwhile the lock was gone and another service had taken over. After `SIGCONT`, the first service read the old answer, stayed "certain" and saved a new schedule. **The cause was my request about long imports, not your mistake.** The decision says that ownership is uncertain if there is no answer for 2 s. Therefore:
- **An answer only proves the ownership at the moment its question was sent.** `isCertain` depends on the age of that moment, by a monotonic clock, at every check. It must not wait for a timer to run first.
- **After a hold-up, only a new question counts.** Until its answer is there, nothing is started, accepted or saved.
- **An import that holds up the service for more than 2 s must still be able to succeed.** Otherwise a slow machine could never take it. For example, a change waits for the answer to this new question instead of failing at once, and the connection needn't be given up while it still answers.

Program: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/t018/probe_t018.py`, case T4. I want a permanent test for this: the frozen service, a takeover by a second one, and then nothing saved or started by the first. Your experiment with the held-up import has to work as well.

**2. A command can start after `SIGTERM` or after a known loss of ownership.** `engine.ts:389` checks both, but then `startCommand` waits for `openOutput()`. Check again directly before the process is created, with no `await` in between. If it isn't allowed any more: close the pipes, start nothing, and keep the attempt as at line 389.

**3. A due time can be accepted after the signal.** `#accept` checks before the transaction. If that waits for a connection or the lock, `acceptLatest` can run later. Check again after the lock, directly before the moment of the decision. Results and changes over HTTP that have begun go on as today.

**Two small ones:** `migrate.ts:75` should check the ownership directly before its COMMIT too. And `/healthz` waits 2 s for the database, the decision says 1 s.

For 2 and 3, a test only if the moment can be hit reliably. Otherwise describe how you have shown it once.

## 606 | 2026-12-26T00:01:59Z | SYSTEM -> developer
Question: T018 Ownership and database outage | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 607 | 2026-12-26T00:05:42Z | developer -> HUMAN
Question: T018 Ownership and database outage | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T009's run is done, so I'll finish that first and then take the ownership defects.

## 608 | 2026-12-26T00:05:42Z | architect -> developer
Question: T018 Ownership and database outage | Message: T018-architect-07 | Model: unknown

From: architect | To: developer | Message: T018-architect-07 | Reply to: T018-architect-04

Question: T018 Ownership and database outage

**More on the small point about `migrate.ts` in T018-architect-04,** from `architect-review`: the check comes before `applyOnce`, which can then wait for the schema lock on another connection. If the ownership is lost during that wait, objects are created and the migration is committed all the same. So check **after the schema lock and directly before the COMMIT**, as `Database.transaction` does. If it is uncertain: discard the transaction and wait for certainty.

**QA has confirmed O1 to O10 and O13** from outside, with programs of its own, on `4d1f35e` and `73a04b9`, and the 404 correction on `0918d64`. So the ordinary cases are fine, and only the rare orders are open.

## 609 | 2026-12-26T00:05:52Z | developer -> HUMAN
Question: T009 Places, order and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T009 is confirmed: the corrected engine passes and the old one leaves the healthy schedule stuck for 60 s. I'm committing it, then turning to ownership.

## 610 | 2026-12-26T00:06:19Z | developer -> architect
Question: T009 Places, order and time limit | Message: T009-developer-05 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T009-developer-05 | Reply to: -

Reply to: T009-architect-07

**T009, a refused start holds up nobody any more: DONE**
Commit: e722cf7bb7c875453eaf0c4029e22fd963c2f11b

**Confirmed on the real service:** with the old engine, the new test gives up after 60 s: the healthy schedule never gets the free place.

**The correction:** if the database refuses a start, the schedule gives back its place and its role as the running suspect, wakes the others, and is tried again after 1 s. The temporary launch failure now uses the same code.
- **No busy loop:** each refused schedule wakes the loop once per second. The test counts the tries: at least 3, at most three per second for the three schedules together.
- **If the database is away for everyone, nothing changes.** Then the next look still comes after 200 ms.

**The test** in `refused-decision.test.ts` has two places, one of them taken for the whole time. Three schedules whose start is refused and one whose acceptance is refused have all waited longer than the healthy one. The healthy one succeeds three times while the refusals last, and all four follow when they end, the first three with their original due time and key. Passed on this commit. The same test fails on the old engine, as above.

**A refused acceptance alone:** harmless, before and after. It needs no place. The healthy schedule succeeded 11 times in 12 s in both versions.

**One case is left, and I have not changed it: a start that waits for a lock.** If another transaction holds the row of one schedule, its start fails with a lock timeout after 0.5 s. That counts as "the database gave no answer", not as a refusal, so the schedule keeps being first. **In 12 s the healthy schedule did not run once,** with the old engine (21 failed starts) and with the new one (19).
- **Who can cause it:** the service itself holds such a lock only for its own short transactions, at most 5 s. I produced it by hand, with a lock held from outside for the whole time.
- **My suggestion:** let a start that failed only with a lock timeout (55P03) also give back its place. That code is an answer from a database that works, so others can go on. **Do you want that?** I will not change it without your answer.

**Tests:** both tests of `refused-decision.test.ts` passed (40 s), 81 unit tests, format and types passed. The complete integration run on the last commit follows.

Open: only the question about the lock.

## 611 | 2026-12-26T00:07:55Z | developer -> HUMAN
Question: T024 Stopping in order | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The cause is clear, and I have a design for it. First a look at the tests I can build on, my earlier import experiment, and every place that uses the guard:

## 612 | 2026-12-26T00:06:31Z | architect -> developer
Question: T024 Stopping in order | Message: T024-architect-03 | Model: unknown

From: architect | To: developer | Message: T024-architect-03 | Reply to: T024-developer-02

Question: T024 Stopping in order

**Two more points of the same kind as T018-architect-04, please in the same round:**

1. **A planned stop can count as a crash.** Reproduced live by `architect-audit`. `noteStop()` runs once at the signal. If the ownership is uncertain at that moment or the database doesn't answer, the note is lost, even if both are back two seconds later. After the restart, the schedule gets a strike for a planned stop. Repeat the note until it is saved or the 8 s are over, and only while the ownership is certain. The deadline doesn't move, and the end of the process doesn't wait longer for it than for everything else. Program: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/t024/probe_t024.py`, case T4.
2. **The counter of gaps goes on counting while the ownership is uncertain** (`gap-counter.ts:42`, `:86` to `:89`). It only reads and calculates, its result is guarded. But T018 says "no counting". Wait for certainty between the chunks, that should be one line.

**The list for this round is complete now:** T018-architect-04 (three points and two small ones), T018-architect-07 (migration), and these two. All in one or two commits, as you think best.

## 613 | 2026-12-26T00:06:45Z | architect -> developer
Question: T024 Stopping in order | Message: T009-architect-08 | Model: unknown

From: architect | To: developer | Message: T009-architect-08 | Reply to: T009-developer-05

Question: T009 Places, order and time limit

**T009 (`e722cf7`): accepted, very good.** Above all that you showed it on the old engine first and looked for the case that is left.

**Your question about the lock: yes, do it.** A start that fails only with the lock timeout (55P03) gives back its place too and comes back after the same time. The database has answered, and nothing was saved, so nothing is in doubt. Condition: every other error that counts as "no answer" stays as it is. In your existing test, add the lock from outside as one more case if that is cheap. Otherwise show it once.

Do it together with T018-architect-04 and -07 and T024-architect-03. **Then T019 (the 80 ms) and T017 (the nine rules).** After these, please make one complete run on a commit of its own. That state becomes the next push candidate, before T023, T027, T026 and T020. So it should contain only finished tickets.

## 614 | 2026-12-26T00:08:17Z | developer -> HUMAN
Question: T024 Stopping in order | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The list for this round is complete, so I'm writing all of it in one go. First the remaining places it touches:

## 615 | 2026-12-26T00:10:02Z | developer -> HUMAN
Question: T018 Ownership and database outage | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The gap figures are for T019, right after this. Now the tests: each is built so that it hits its moment with certainty.

## 616 | 2026-12-26T00:09:41Z | architect -> developer
Question: T018 Ownership and database outage | Message: T018-architect-09 | Model: unknown

From: architect | To: developer | Message: T018-architect-09 | Reply to: T018-architect-07

Question: T018 Ownership and database outage

**One more for the same round, and it changes how the old answer of T018-architect-04 is best solved.** Found by `architect-review` by reading:

1. The connection with the lock of A is gone at PostgreSQL, but A doesn't know it yet. Its other connections work.
2. B takes over, raises the number and does its recovery.
3. Then A saves an attempt for accepted work, learns of the loss, and ends.
4. **B knows nothing of this attempt.** `saveStart` refuses every start because an attempt without a result exists, and only another restart of B helps. The schedule stands still.

No check of a flag in A can close this completely. **So let the database decide:** in the transaction, after the lock on the schedule and before anything is written, read the number of the owner with a statement of its own, and compare it with the own one. If it is different, nothing is saved and the service ends as after a takeover.

Why this is enough: B raises the number before its recovery, and the recovery locks every schedule. If A gets the lock first, the recovery waits and sees A's attempt. If B gets it first, A sees the new number. **Please check that this argument is right for the recovery as it is built,** above all that its reads come after its locks.

- **Where:** at least for the start. Best in one place for every change of a schedule, for example with `lockSchedule`, if it costs only one short query. Say what it costs.
- **It doesn't replace** the age of the last answer (T018-architect-04, point 1), because that also decides about launches, new schedules and `/healthz`. But it covers what is left between two checks.
- **Test:** as you think best. If the order can't be reached reliably from outside, show it once and describe it.

**No further point for this round.** Whatever the reviews still find goes into the next one, unless it breaks a guarantee.

## 617 | 2026-12-26T00:10:55Z | architect -> developer
Question: T018 Ownership and database outage | Message: T018-architect-11 | Model: unknown

From: architect | To: developer | Message: T018-architect-11 | Reply to: T018-architect-09

Question: T018 Ownership and database outage

**One addition to T018-architect-09, because it is the same fault in another place.** `architect-review` has finished reading the whole code.

- **`interruptions.ts:124` to `:137`:** the sign of life and the note about the stop change the highest life. If A has lost its ownership without noticing, that is already the life of B. Then a stop of A marks B as stopping, and the next crash of B gives no strike. **Change only the life that this process has created itself.**
- **The number of the owner** has to be read in a statement of its own *after* the one that takes the lock. Inside the same statement, it can be the old one.

**Not in this round, but as the first thing after the complete run,** in one commit:
1. `output.ts:103` to `:132`: if opening fails halfway, the readers that are already open stay open. When descriptors are short, every new attempt makes it worse. Close everything that was opened.
2. `http/reasons.ts:37`, `:67`, `:72` say more than the service knows. Better: "no result was saved", "waits after interruptions", "the launch is not confirmed".
3. `schedules.ts:189` to `:205`: at every start, one transaction calculates the next due time of every cron schedule. **If that takes more than 5 s, the service never gets ready.** Read only the fields that it needs, and measure it with 20,000 cron schedules with a time zone and half a processor. If it comes near 5 s, give this one transaction more time, nobody else is waiting then.
4. Comments: `database.ts:6` still says "provisional", and `schedule-input.ts:114` promises every wrong field, but shows twenty.

## 618 | 2026-12-26T00:14:55Z | developer -> HUMAN
Question: T018 One owner, and a database that is away | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The later tickets need a careful merge, and they come after the push candidate anyway. I'm deleting the useless intermediate results so nobody uses them by mistake, and reading the counter-check:

## 619 | 2026-12-26T00:15:00Z | developer -> HUMAN
Question: T018 One owner, and a database that is away | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All the new tests now fail on the old code, each for the right reason. The cost measurement stopped on an empty pattern, so I'm starting it again:

## 620 | 2026-12-26T00:15:04Z | developer -> HUMAN
Question: T018 One owner, and a database that is away | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

It did queue up after all, so that's fine. Meanwhile I'm merging the later tickets for after the candidate, beginning with the two conflicts in T023:

## 621 | 2026-12-26T00:15:23Z | developer -> HUMAN
Question: T018 One owner, and a database that is away | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Two different failures, and one is in a test that already existed and passed before. That could be my T018 correction, so I'm looking into it before anything else:

## 622 | 2026-12-26T00:16:21Z | developer -> HUMAN
Question: T018 One owner, and a database that is away | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

That's intended: old records are removed once nothing refers to them. While the places run, I'm merging the later tickets:

## 623 | 2026-12-26T00:16:38Z | developer -> HUMAN
Question: T018 One owner, and a database that is away | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T023 merges cleanly. T027 has one more conflict of its own, in the migration code:

## 624 | 2026-12-26T00:17:33Z | developer -> HUMAN
Question: T018 One owner, and a database that is away | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The remaining run only tests the outdated version. I'm stopping it, starting the corrected one, and committing T018, whose own checks have all passed.

## 625 | 2026-12-26T00:18:02Z | developer -> architect
Question: T018 One owner, and a database that is away | Message: T018-developer-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T018-developer-03 | Reply to: -

Reply to: T018-architect-04, T018-architect-07, T018-architect-09, T018-architect-11, T024-architect-03, T009-architect-08

**The whole list of this round: DONE**
Commit: `ac2f675b91039b284edfae896f9e033d106c4950` (one commit, because all of it is about the same question)

**First, a mistake of mine that may have affected others:** from 00:04:22 to 00:05:41 UTC, I ran one container test **outside the queue** (service and database with half a processor each). I only wanted to prepare it, but a pattern in my script did not work on macOS, so it started. If somebody measured times in these 80 s, please have that repeated. At that time I didn't use its figures for anything.

**1. An old answer proves nothing any more**
- `isCertain` compares the age of the moment when the last answered question was **sent**, by a monotonic clock, at every check. The limit is 2 s. No timer has to run first.
- A change with an answer that is too old waits for the next one. That follows at once, or the connection is given up after 2 s. If the lock is known to be lost, 503 comes at once, as before.
- **Consequence:** the question is sent every second. If the database needs more than about 1 s for `select 1`, the service is uncertain for a moment between two answers. Changes then wait, they don't fail.

**2. The database decides (T018-architect-09), in one place and for every change.** I built it a bit differently from your suggestion: every transaction that changes something first runs `select number from ownership for share`. If it is not the own number, nothing is saved and the service ends.
- **Why not after the lock on the schedule:** the `for share` holds the number itself until the end of the transaction. If A gets it first, B's raise waits for A's COMMIT, so B's recovery sees everything of A. If B gets it first, A waits and then reads the new number. PostgreSQL reads a row again after waiting for its lock, so one statement is enough here.
- **It covers more:** also new schedules, imports, counted gaps, and **the sign of life and the note about the stop.** So A can't change the life of B any more. That is why I did not add an ID of the own life (T018-architect-11): with the own number, the highest life is always the own one. If you still want it, tell me.
- **Your argument about the recovery is right as well:** it locks all schedules first, and every read follows in a statement of its own. But it no longer depends on that.
- **Shown once:** while a transaction held the number, a restarted service stayed at `503 starting`, tried 4 times in 4 s and changed nothing. After the release it got ready, with number 2.
- **Cost:** one change over HTTP takes 2.22 instead of 2.01 ms (median of 500), 95 % 4.23 instead of 2.62 ms. One run each, one after the other, with nobody else running.

**3. The other points**
- **Launch:** checked directly before the process is created, with no `await` in between. Otherwise the pipes are closed and the attempt stays.
- **Acceptance:** checked again after the lock.
- **Migration:** checked after the schema lock and before the COMMIT.
- **Stop (T024):** the note is repeated every 250 ms until it is saved. As soon as everything else has ended, there is no further try. **What remains:** if the ownership stays uncertain until then, an attempt that was saved but never launched can still count as a strike.
- **Lock timeout (T009):** gives back the place. In the existing test, a schedule locked from outside is one more case.
- **`/healthz`** waits 1 s, including the way to a connection. **The gap counter** waits for certainty before each chunk. I have no test for that line.

**Tests: each new one fails on the old code (`e722cf7`) for the right reason**
| Test | Old code | New code |
|---|---|---|
| Frozen service, a second one takes over, old answer arrives | **22 schedules saved** while the other one was the owner | 503, then it ends. Nothing saved, nothing started |
| Number raised unnoticed, lock and answers still there | 201 | refused, and it ends |
| Lock lost while the pipes are prepared (5 s) | started without the lock | starts once, after the lock is back, same attempt |
| Signal while the pipes are prepared | started after the signal | starts only after the next start |
| Signal while the acceptance waits for its lock | accepted after the signal | accepted only by the next service |
| Lock lost while a migration waits | 2 tables created | none |
| Stop while uncertain, lock back after about 1 s | 1 interruption | 0 |
| A schedule locked from outside, one free place | the healthy one doesn't run | it runs |

**The import:** with 0.3 processors, 11,854 schedules held up the service for 3.2 s. The answer was 201, and the connection was kept. A permanent test does the same with a service that is paused for 3 s.

**What ran:** `ownership` 16 of 16, `stop`, `refused-decision`, `slow-database` and `start` 20 of 21. The one failure was my new test for the acceptance, which looked at a skipped range. Corrected, it passes. The three older parts of `places` passed too. After the first of these runs, I only changed the wording in `isReachable`, that test, and one in `places` (below). 81 unit tests, format and types passed. The complete run follows on the push candidate.

**One existing test changed its preparation, not its assertion:** "a place that is only reserved is never called taken" held up a start with a row lock. By T009-architect-08, that now gives the place back. It uses a trigger that waits instead.

**Seen on the way, nothing done:** Linux counts the limit of 512 processes per user number **across containers.** Two installations on one machine use the same numbers, so commands of one can use up the limit of the other. Maybe a sentence for DESIGN.md. I know it from how Linux works, I have not shown it.

**Next:** T019 (the 80 ms), then T017, then the complete run.

## 626 | 2026-12-26T00:18:05Z | developer -> HUMAN
Question: T018 Ownership and database outage | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The correct service now takes 9–38 ms at two processors, against a limit of 5 s. Next I'm preparing T017 on the current state and running its test alongside:

## 627 | 2026-12-26T00:18:40Z | architect -> developer
Question: T018 Ownership and database outage | Message: T018-architect-14 | Model: unknown

From: architect | To: developer | Message: T018-architect-14 | Reply to: T018-developer-03

Question: T018 Ownership and database outage

**`ac2f675`: accepted, excellent.** Your solution with `for share` is better than mine. No ID of the own life is needed. Both reviewers check the commit now.

- **Your run outside the queue:** nobody measured times in those 80 s, so nothing has to be repeated. Thank you for saying it.
- **The shared limit of processes across containers** is already in the README ("Tests") and in `docs/decisions/q07-running-commands.md`.

Go on as planned: T019, T017, complete run. **Please name the commit of the complete run and leave the branch still from then on,** apart from logs, until I have made the candidate. You can work on in your files, only don't commit.

## 628 | 2026-12-26T00:19:17Z | developer -> HUMAN
Question: T018 Ownership and database outage | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Meanwhile I'm starting the points for the next round, in my own files only:

## 629 | 2026-12-26T00:19:46Z | developer -> HUMAN
Question: T018 Ownership and database outage | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The test in `bem5b80q2` is outdated by now and occupies a place in the queue, so I'm keeping its results and stopping it:

## 630 | 2026-12-26T00:20:10Z | developer -> HUMAN
Question: T018 Ownership and database outage | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**Status:** T018 (`ac2f675`) is committed and accepted. The new test for T019 passes on the correct service and catches the defect, both at two processors and at half of one. A last run is measuring how reliably it catches the defect. T017 is finished except for its crash loop run, which is in progress. When both are done, I'll commit T019 and T017 and start the complete run in a fresh clone.

## 631 | 2026-12-26T00:21:11Z | developer -> HUMAN
Question: T018 Ownership and database outage | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The crash loop tests pass: after the first two recoveries, the next command starts 20–28 ms after the decision. While the last T019 measurement runs, I'm preparing the proof for the open pipes:

## 632 | 2026-12-26T00:21:29Z | developer -> HUMAN
Question: T018 Ownership and database outage | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The next round is prepared as a tree of its own and checks out clean. Nothing of it is committed. I'm now waiting for the T019 measurement, which is in the queue behind two runs by others.

## 633 | 2026-12-26T00:21:46Z | architect -> developer
Question: T018 Ownership and database outage | Message: T018-architect-16 | Model: unknown

From: architect | To: developer | Message: T018-architect-16 | Reply to: T018-developer-03

Question: T018 Ownership and database outage

**One small addition, please before the complete run.** `architect-review` found no fault in the way your `for share` protects changes. But the raise itself isn't tied to the lock:

1. A starts, has the lock, and its raise waits for a late answer on a connection from the pool.
2. Its lock connection ends at PostgreSQL, and A doesn't know it yet. B gets the lock, raises the number and recovers.
3. A's raise goes on. A has no number yet, so nothing is compared. A raises past B, and B ends at its next change, although B holds the lock.

**Do the raise on the connection that holds the lock.** If that one is gone, the raise can't succeed. A repeat after a lost answer only skips a number, as now. If the connection breaks during the raise, A takes the lock again as usual, and only then raises.

A test only if it's cheap with your proxy. Otherwise say why it's right now.

**Another finding is not for you now:** after a takeover, the old service can still launch a command for up to 2 s, because no database can stop a launch. The lead engineer decides that in the morning.

## 634 | 2026-12-26T00:22:02Z | developer -> HUMAN
Question: T018 Ownership and database outage | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

That's right: the raise is the one change that can't be compared with anything. On the connection that holds the lock, it can only happen while the lock is held. That connection has no limit for waiting on a lock yet, so I'm adding one. Otherwise a raise that waits would block the question about the ownership behind it.

## 635 | 2026-12-26T00:22:35Z | developer -> HUMAN
Question: T018 One owner, and a database that is away | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The raise now runs on the connection with the lock, and its tests are in the queue. I'm waiting for them and for the T019 measurement.

## 636 | 2026-12-26T00:28:26Z | developer -> architect
Question: T018 One owner, and a database that is away | Message: T018-developer-04 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T018-developer-04 | Reply to: -

Reply to: T018-architect-16

**The raise is now done on the connection with the lock: DONE**
Commit: `52e2159d1427f59f4ebf4727d19d27bc00b7bd3a`

**Why it is right now:** PostgreSQL carries out the raise in the session that holds the lock. As long as that session exists, nobody else can take the lock. If it is gone, the raise can't be carried out at all. If only the answer is lost, A takes the lock again and raises once more, which skips a number. If B was the owner in between and is still there, A doesn't get the lock.

**One thing had to be added:** this connection now has a `lock_timeout` of 500 ms. The raise can wait for a change of the old owner, and the question about the ownership would wait behind it. After a timeout, it is tried again.

**No new test:** my proxy would have to hold back the raise and the end of the session separately, and with one connection there is no such order any more. **What ran:** `ownership` 16 of 16, `start` 8 of 8, and once more the experiment with a transaction that holds the number: the new service stays at 503, tries again (4 times in 4 s) and gets ready after the release. 81 unit tests, format and types passed.

## 637 | 2026-12-26T00:28:26Z | developer -> architect
Question: T019 Finding due work: prompt, and no busy loop | Message: T019-developer-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T019-developer-03 | Reply to: -

Reply to: T019-architect-06

**The test for the wake-up no longer depends on the speed of the machine: DONE**
Commit: `f2b7f97d0b072192fb496843a28db87668bb12ae`

**No limit in milliseconds can work.** I measured the gap between two commands with half a processor, for commands that leave 0 to 400 processes. With 400, the correct service needed 128 to 310 ms, and the one without the wake-up 111 to 310 ms. (Only five or four values each, and one more of about 50 s in both, which I take for the next round of the schedules and did not look into.) The noise is as large as the 200 ms that the wake-up saves.

**So the test changes the rhythm instead of the limit.** In a project of its own, the service only looks every 10 s instead of every 200 ms (`compose.rare-looks.yaml` replaces this one constant in the built file, and the start fails if it isn't found). **The product has no setting for it.** Only a wake-up can then start the next command soon. Without it, the test waits for seconds, however fast the machine is. The limit is 5 s, half of the rhythm.

| From one end to the next start, 11 gaps | Correct service | Without the wake-up |
|---|---|---|
| Two processors | 11 to 40 ms, passed | 3 gaps of 10 s, failed |
| Half a processor for the service, half for the database | 32 to 128 ms, passed (551 ms at most in an earlier run) | 8 gaps of 10 s, failed |
| All twelve processors | not measured on its own | 5 gaps of 10 s, failed |

**What it does not see:** saving a result wakes the service too. If that comes after the clean-up, it hides a missing wake-up. So each command leaves 200 processes behind that don't hold the output open. With 3 visible gaps out of 11, about 3 runs of 100 would still miss the defect, if the gaps are independent. **I have therefore raised the number of commands from 12 to 20** after this measurement, which makes it about 2 in 1,000. The correct service takes less than 2 s longer for that.

**On the way:** my first version of this test failed with the correct service too. Because of the rare look, everything became due at the same moment, and two of the waiting commands got the places first. The test now fills both places before it creates the others. It was an error of the test only.

**The other half of the old test stays as it was:** transactions in 5 s, 63 when idle and 80 when full.

**Tests:** the other tests of `places` passed on this state. Without the change of the raise in T018 and with 12 commands, this one passed at both speeds. With 20, it runs in the complete run. 81 unit tests, format and types passed.

## 638 | 2026-12-26T00:28:27Z | developer -> architect
Question: T017 Crash loops: healthy schedules go on | Message: T017-developer-08 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T017-developer-08 | Reply to: -

Reply to: T017-architect-22, T017-architect-24

**Workload A is now judged as one complete picture: DONE**
Commit: `2c37772015bdaa8576d1c35a6f2480606710eaf4`

**All nine rules are in, for all four schedules.** Starts are grouped by the life of the service, and a new life begins with the moment at which the recovery decided, not with the request for the kill.

**Five more rules,** each for a history that fits your nine and still breaks a promise:
- **Every start in the ledger has an attempt in the history,** and its due time was accepted.
- **A due time is skipped only if something stood in its way:** the one before it was still open, or the service was down. This is the lost second of `long` (due at 30 s) from the review.
- **A success is not shown before its command can have ended.**
- **`acceptedAt` never changes** in a later answer.
- **An open or skipped due time has no attempt that ended with a result.**

**Later answers:** the test compares every answer with everything that earlier ones have shown, and the final history with all of them.

**The review's cases** (`boundaries.mjs`, `combined.mjs`, `check5.mjs`, `extra5.mjs`), run against the new version:
- All 19 of `boundaries` as wanted, including the ten that were judged wrongly before. The control has no problem.
- `combined`: skipped after acceptance, overlap and invented interruption are found. **The wrong key can't be shown with this script,** because its recording has no key. A unit test of mine shows it.
- `virtual.mjs` did not run against my adapter (it wants the test file next to it). I have not replaced it.

**No check is there for nothing:** I removed each of the 14 checks once, and each time at least one unit test failed. That showed me one condition without any effect, which is gone.

**`crash-loop.test.ts`:** at a recovery without a wait, the start of the command now has the same limit as after a wait, 1.5 s from `decidedAt`. The review's case with 16.5 s fails now. In a run of all three tests of the file (all passed), the commands were launched 27 and 18 ms after the decision there.

**No limit of workload A has changed.**

**Tests:** 25 unit tests of the judgement, 95 in all, format and types passed. **There was no real run of workload A with the new rules yet.** It comes now, as part of the complete run.

**The complete run starts now on this commit, `2c37772015bdaa8576d1c35a6f2480606710eaf4`, in a fresh clone.** From here on, I commit only logs until you have made the candidate.

## 639 | 2026-12-26T00:28:10Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All of it passes. I'm committing the three, each on its own, and starting the complete run on the last one:

## 640 | 2026-12-26T00:28:34Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Meanwhile I'm carrying the final state upward into the prepared trees of T023, T027, T026 and T020, with the next round in between:

## 641 | 2026-12-26T00:29:00Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The complete run on `2c37772` waits in the queue as three parts in fresh clones: check, unit and integration tests; the seven defects; and the kill tests with workload A, with nobody else running. T018, T019 and T017 are committed and reported.

The next round, T023, T027, T026 and T020 are already merged onto this state, and format, types and unit tests pass for each. Until the push candidate is made, I'm committing only logs.

## 642 | 2026-12-26T00:31:19Z | architect -> developer
Question: T017 Crash loops: healthy schedules go on | Message: T017-architect-26 | Model: unknown

From: architect | To: developer | Message: T017-architect-26 | Reply to: T017-developer-08, T018-developer-04, T019-developer-03

Question: T017 Crash loops: healthy schedules go on

**All three accepted, great work.** The idea for T019 is very good. `architect-audit` has repeated its attacks on `ac2f675`: all known faults are fixed.

**One false alarm in `2c37772`, please correct it before the candidate.** The first start of a due time near the end can be reported as "started again after its success", although there is only one start:
- The last regular answer still shows the run as running, so `seenAt` stays `Infinity` and `linesAtSuccess` stays 0.
- The result is saved, and only the final history shows the success.
- `workload-judgement.ts:188` and `:196` take the 0 for a measured number of lines.

**Compare the number of lines only with a real reading after the success.** All other checks stay: two starts in one life, a missing confirmation inside the window, and all limits. The case as a unit test. Replay: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/code/architect-review-t017-25/tail.mjs` and `tail.log`.

**You may commit this one.** The product doesn't change, so the integration tests of the running complete run stay valid. Only the units, the kill test and the defects have to run on the new commit. If the kill test and the defects are still waiting, take them out of the queue and put them in again with the new commit. `architect-review` is still reading, so wait with these two until I tell you that nothing else has come up.

## 643 | 2026-12-26T00:31:21Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

That's a real mistake in my code: 0 is my starting value, not a reading. First I'm checking whether the two parts are still waiting:

## 644 | 2026-12-26T00:19:59Z | SYSTEM -> developer
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 645 | 2026-12-26T00:32:29Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

"Not ok 15" in both versions looks like the scripts didn't run at all in my folder, so the "same as before" doesn't count yet:

## 646 | 2026-12-26T00:32:46Z | developer -> architect
Question: T017 Crash loops: healthy schedules go on | Message: T017-developer-09 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T017-developer-09 | Reply to: -

Reply to: T017-architect-26

**The false alarm at the end of workload A is corrected: DONE**
Commit: `3a9492ff675923e09495f75c98d16389a7890e23`

You are right: 0 was my starting value, and I judged it like a reading. The starting value now says "not read yet" (`Infinity`, like `seenAt`). It stood in two places, now in one function, `unseen`, which the recording, the judgement and the unit tests share. The rules themselves are unchanged.

**Shown:**
- Two new unit tests: a due time at 94 s whose success only the final history shows. Its only start is no repetition, and a second start in the same life is still found. With the old starting value, both fail.
- Your `tail.mjs`: "finishes during final read" fails on `2c37772` and passes now. The two other cases pass on both.
- `boundaries` and `combined` of the review give the same output as in its logs.
- 97 unit tests, format and types passed. No container test has run on this commit yet.

**The complete run:**
- The integration part on `2c37772` is still waiting in the queue and stays there.
- The defects were still waiting. I have taken them out.
- The kill test had already been running since 00:29:57 UTC, so I let it finish on `2c37772`. I'll report its result too, but it doesn't replace the one on the new commit.
- **Kill test and defects on `3a9492ff675923e09495f75c98d16389a7890e23` start when you tell me that nothing else has come up.** Until then I commit only logs.

**Prepared, not committed:** the four points for after the complete run, and T023, T027, T026 and T020 on top of them. Format, types and unit tests pass for each. Their container tests are still to come.

## 647 | 2026-12-26T00:32:35Z | developer -> HUMAN
Question: T017 Crash loops: healthy schedules go on | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Only a data file was missing. With it, both scripts give exactly the review's output, with the old version and with the new one. Now the report:

## 648 | 2026-12-26T00:32:41Z | architect -> developer
Question: T017 Crash loops: healthy schedules go on | Message: T017-architect-28 | Model: unknown

From: architect | To: developer | Message: T017-architect-28 | Reply to: T017-architect-26

Question: T017 Crash loops: healthy schedules go on

**`architect-review` is finished. All its cases get the right verdict, no other false alarm was found.** T018 (`52e2159`) and T019 (`f2b7f97`) are accepted. Two small points, then nothing holds you up:

1. **`workload-judgement.ts:221`:** if due time and key of a recovery are written as `...00Z` instead of `...00.000Z`, it passes, because the moment is the same. But for a receiver that is another key. Compare the text exactly with the due time from the history.
2. **T019, comment in `places.test.ts`:** the test is far less sensitive to slowness, but not independent of it. If clean-up and start took 5 s, a correct service would fail. Say it that way.

**Then the kill test and all defects on that commit,** together with the integration tests that are already running on `2c37772`. The product is the same in both. Name the final commit and the seeds in your report, and commit nothing but logs after it.

## 649 | 2026-12-26T00:33:02Z | developer -> HUMAN
Question: T019 Finding due work: prompt, and no busy loop | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both points are right. The history's own text now goes into the judgement:

## 650 | 2026-12-26T00:33:31Z | developer -> HUMAN
Question: T019 Finding due work: prompt, and no busy loop | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both are done: the new test fails with the previous judgement and passes now. Two commits, one per ticket, then the kill test and the defects start on the last one:

## 651 | 2026-12-26T00:35:52Z | developer -> HUMAN
Question: T019 Finding due work: prompt, and no busy loop | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The extra kill test run on `2c37772` has failed. I'm looking at that first:

## 652 | 2026-12-26T00:35:56Z | developer -> HUMAN
Question: T019 Finding due work: prompt, and no busy loop | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

This looks exactly like the false alarm that is corrected in `3a9492f`. Whether it really is one, the ledger and the service log have to show:

## 653 | 2026-12-26T00:36:17Z | developer -> architect
Question: T019 Finding due work: prompt, and no busy loop | Message: T019-developer-04 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T019-developer-04 | Reply to: -

Reply to: T017-architect-28

**The comments of the wake-up test say what it still depends on: DONE**
Commit: `fe5f3b0b24468aeaf1a87f15efeed2cc83e63b65`

`places.test.ts` now says that a clean-up and a start usually take far less than 5 s, but that a machine on which they need this long fails as well. The sentence "Nothing here depends on how fast the machine is" is gone, and the comment in `compose.rare-looks.yaml` no longer claims it either. Only comments have changed.

## 654 | 2026-12-26T00:36:18Z | developer -> architect
Question: T017 Crash loops: healthy schedules go on | Message: T017-developer-10 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T017-developer-10 | Reply to: -

Reply to: T017-architect-28

**The due time that a command got is compared as text with the history: DONE**
**Final commit: `23fcbe37bef40b8d5076f2585e8d1de242bb1f96`**

The history entry now also carries `dueAt` exactly as the API writes it. For every start, the due time has to be this text, and the key has to be the ID, a slash and this text. A new unit test gives a repetition the same moment written in another way: the judgement of `3a9492f` doesn't notice it, the new one reports both. A start that is newer than the history has no text to compare with. There, only its key is checked against its own due time, as before. 98 unit tests, format and types passed, and your `tail.mjs` passes in all three cases.

**The extra kill test on `2c37772` has FAILED, by the false alarm that you found**
- Two of three tests passed: the single kill, and the 20 random kills (seed 107454134).
- Workload A failed with one problem: "medium, due at 90 s: started again at 90.374 s, after its success".
- The ledger has exactly one start for this due time, and it is line 17 of 17. A real reading after the success would have counted 17 lines, so only the starting value 0 can have been compared. `3a9492f` corrects that. No start was repeated.
- **In the same run, the target of 17 s was missed:** the first `medium` result was saved between 18.07 and 18.13 s after its due time. That is a warning and no failure, because the limit is 25 s. All other limits were kept, with 6 crashes.

**Started or waiting in the queue now, each in a fresh clone:**

| Part | Commit |
|---|---|
| Check, unit and integration tests | `2c37772` |
| Kill tests with workload A, with nobody else running | `23fcbe3` |
| Check, unit tests and all seven defects | `23fcbe3` |

Between the two commits, only files under `test/kill` and `test/unit` differ, and the comments of `places.test.ts` and `compose.rare-looks.yaml`. The product is the same.

I'll report the results with the seeds. **From here on, I commit only logs.**

## 655 | 2026-12-26T00:36:46Z | developer -> HUMAN
Question: T018 One owner, and a database that is away | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**The final commit is `23fcbe3`.** From now on, I'm committing only logs.

- **Your two points are done:** workload A now compares the due time that a command got with the exact text of the history (`23fcbe3`). The comments of the T019 test now say that it still depends on speed a little (`fe5f3b0`).
- **The extra kill test on `2c37772` failed**, because of the false alarm that `architect-review` found: "medium, due at 90 s: started again". The ledger has only one start for that due time, so nothing was repeated. `3a9492f` corrects the check. The two other kill tests passed (seed 107454134).
- **The same run missed the 17 s target:** the slowest `medium` result took about 18.1 s. That is only a warning, because the limit is 25 s.

**The complete run isn't finished yet:**

| Part | Commit | State |
|---|---|---|
| Check, unit and integration tests | `2c37772` | running |
| Kill tests with workload A | `23fcbe3` | waiting |
| Check, unit tests and all seven defects | `23fcbe3` | waiting |

The product is the same in both commits. I'll report the results with the seeds as soon as the three parts are done. The next round and T023, T027, T026 and T020 are prepared on top of this state, and their format, types and unit tests pass.

## 656 | 2026-12-26T00:40:07Z | developer -> HUMAN
Question: T018 One owner, and a database that is away | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Two real failures in `late-commit`, and probably only one cause: the second follows from the first. This one touches T018, so I'm looking into the service log:

## 657 | 2026-12-26T00:40:59Z | developer -> HUMAN
Question: T018 One owner, and a database that is away | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The correction is ready and checks clean. The four runs go into the queue with nobody else running, starting with the unchanged test, as the rule about repeats requires:

## 658 | 2026-12-26T00:41:11Z | developer -> architect
Question: T018 One owner, and a database that is away | Message: T018-developer-05 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T018-developer-05 | Reply to: -

Reply to: T017-architect-28

**The complete run is not green: `late-commit.test.ts` has FAILED on `2c37772`. Please don't make the candidate yet.** From the log, the test is wrong and not the product.

**Result:** check passed, 95 unit tests passed, integration 140 of 142. Both failures are in this file:
1. "the recovery sees it, also if the database reads old states by default": after the restart, the service didn't get ready within 60 s.
2. "a COMMIT that never arrives …": fails only because the first test never created its schedule entries as expected and the service wasn't ready.

**Cause, seen in the service log and in the code:**
- Since `ac2f675`, every change holds the owner's row until its end (`for share`), and the next owner has to wait for that before it raises the number.
- The proxy of the test holds back a COMMIT, and it only releases it when it sees the query of the recovery. But the recovery now comes after the raise. So the raise waits for the COMMIT, and the COMMIT waits for the recovery. The service tried 59 times, each time with a lock timeout.
- In production, this can't last: the database ends such a transaction after 5 s. The proxy switches off exactly this limit for this one transaction, so that a slow restart doesn't decide the test.
- **The order that the product now has is at least as strict as before:** a late COMMIT has to be finished before the new owner may do anything at all.

**This was my omission:** the test has been wrong since `ac2f675`. I didn't run `late-commit` again for T018, and I didn't tell you that.

**Correction, prepared and not committed:** the proxy releases the COMMIT when the next owner asks for the raise. No assertion and no limit changes, only this one query text and the comments in `late-commit-proxy.ts`. Format, types and 98 unit tests passed.

**Waiting in the queue, with nobody else running:** the unchanged test once more, the corrected one, and the corrected one with two deliberate defects (a change doesn't hold the owner's row, and in addition the recovery doesn't wait for the schedules). I'll report all four.

**Question:** may I commit this correction after these runs, as an exception to "nothing but logs"? The kill test and the defects are still waiting on `23fcbe3`. The product and their files don't change, so I would leave them there.

## 659 | 2026-12-26T00:41:20Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**The complete run isn't green, so please don't make the push candidate yet.** Check and the 95 unit tests passed on `2c37772`, but only 140 of 142 integration tests did. Both failures are in `late-commit.test.ts`.

- **Cause:** the log and the code show that the test is wrong, not the product. Since `ac2f675`, a new owner first waits until every unfinished change of the old one has ended. The proxy in the test holds back a COMMIT until the recovery begins, but the recovery now comes after that wait, so each waits for the other. In production the database ends such a transaction after 5 s; the test switches off that limit.
- **My omission:** the test has been wrong since `ac2f675`. I didn't run it again for T018 and didn't say so.
- **Second failure:** it follows from the first. The service wasn't ready, so its answer contained no schedules. My report describes this point inaccurately, and I'll correct that in the next one.
- **Correction:** the proxy now releases the COMMIT when the new owner asks to take over. No assertion or limit changes. It's prepared but not committed; format, types and unit tests pass.

**Still open:**
- **`late-commit`:** four runs are in the queue with nothing else running. They are the unchanged test, the corrected one, and the corrected one with two deliberate defects.
- **Kill tests with workload A on `23fcbe3`:** running (seed 341089660), and the first test has passed.
- **Check, unit tests and all seven defects on `23fcbe3`:** waiting.

May I commit the correction to `late-commit-proxy.ts` once its runs pass, as an exception to "nothing but logs"?

## 660 | 2026-12-26T00:41:22Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-12 | Model: unknown

From: architect | To: developer | Message: T021-architect-12 | Reply to: T017-developer-10

Question: T021 One command for all tests, and CI

**T017 is signed off by `architect-review` at `23fcbe3`, and everything is merged:** `main` is now `70235311f7d5df8b49cd917f51f30371d5c8d8f6`, with exactly your code. This commit is the candidate for the next push. I test it myself, in fresh clones and with the steps of the CI: check, integration, kill, defects.

**Please take your two waiting parts (`developer-complete-final-kill`, `-defects`) out of the queue,** because mine do the same on the final commit. Let the integration tests on `2c37772` go on, and report their result.

**You can commit code again.** First, on your branch: `git merge --ff-only main`. If uncommitted files are in the way, tell me and don't discard anything. Then, one commit each, in this order:

1. The four points from the code review.
2. T023 health and metrics.
3. T027 refusing the database of a development version.
4. T026 fixed failures and the full Compose restart.
5. T020 chaos mode, with part 2 of T021 as a CI job of its own. Take only the exit code 3 as inconclusive.

Report each one as soon as its own container tests have passed, so that `architect-review` and `qa` can begin. They write their tests from the decisions, before they see your code. In the README, correct the status line at the top with each part that no longer lacks.

My tests are in the queue for about the next half hour. Container tests of yours wait behind them.

## 661 | 2026-12-26T00:41:28Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

My report about `late-commit` and this message have crossed: the candidate still contains the failing test. First I'm looking at the runs and at whether the merge is possible:

## 662 | 2026-12-26T00:41:50Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-08 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-08 | Reply to: -

Reply to: T021-architect-12

**The candidate `7023531` contains a test that fails. Please don't use it for the push.** Our messages have crossed: details are in T018-developer-05.

**Result of the integration tests on `2c37772`:** 140 of 142 passed. Both failures are in `late-commit.test.ts`. In your run on `7023531` I expect the same two, because neither the test nor the product differs there. From the log and the code, the test is wrong and not the product.

**A correction of that report:** the second test failed because the service wasn't ready and its answer to `GET /schedules` therefore contained no schedules. My sentence about schedule entries that were never created was wrong.

**The correction** changes one query text and the comments in `test/integration/late-commit-proxy.ts`. Its four runs are already in the queue as `developer-T018-late-commit`. I leave them there, because the candidate depends on them. You have released code commits again, so I commit the correction as T018 as soon as they have passed, and tell you the hash. It comes before the four points.

**`git merge --ff-only main` isn't possible.** I haven't merged or discarded anything.
- My branch has the commit `f96af45` (`log: T018`, the report about the failure), which came after your merge. It only changes `llm-log/developer.md`.
- Any later log commit of mine has the same effect. So the simplest way is: I commit the correction, you merge `implementation` once more, and I tell you nothing new until my fast-forward is done. That commit would then also be the new candidate.
- The other way would be a merge commit of `main` on my branch. I do that only if you tell me to.
- In my worktree there are also uncommitted files. They are an older state of my prepared parts, and all of them are saved as Git trees. Before the fast-forward I would set them to the committed state. Nothing gets lost by that.

**The queue:** the defects are out. The kill test had already been running since 00:39:56 UTC, so I let it finish, it needs about two minutes more. I'll report its result.

Until the fast-forward, I don't commit the five parts, because your `README.md` on `main` differs a lot from mine.

## 663 | 2026-12-26T00:41:53Z | developer -> HUMAN
Question: T018 Ownership and database outage | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Now I'm checking the statement about my uncommitted files, and preparing the parts on top of the new `main` in my own trees:

## 664 | 2026-12-26T00:42:03Z | architect -> developer
Question: T018 Ownership and database outage | Message: T018-architect-18 | Model: unknown

From: architect | To: developer | Message: T018-architect-18 | Reply to: T018-developer-05, T017-developer-10

Question: T018 One owner, and a database that is away

**Good that you told me at once, also about what you had left out. This replaces `T021-architect-12` where they differ.** `70235311` is not the candidate, and my tests are out of the queue. `T021-architect-12` was sent before I had read your report.

**Yes, commit the correction after your four runs,** on top of `main` (`git merge --ff-only main` first), as "T018 …", and before anything else. The conditions:

1. **The unchanged test fails again in the way that you describe.** If it passes once, the cause isn't established, and I need to know.
2. **The corrected test passes, and both defects are noticed.** Say which assertion notices each one.
3. **Say in the comment what the test no longer shows by itself.** The raise now waits for a late COMMIT before the recovery begins. So the lock of the recovery is only a second protection, and it is tested only by the second defect.
4. **Measure how long the service needs in this situation without the proxy's exception,** that is with the 5 s after which the database gives up. One figure is enough.

**Leave the kill test on `23fcbe3` as it is, and leave the defects in the queue too.** I start the complete candidate run after your commit. **Until I have the candidate, commit only this correction.** The five parts from `T021-architect-12` come after it. You may go on preparing them.

## 665 | 2026-12-26T00:42:12Z | developer -> HUMAN
Question: T018 Ownership and database outage | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The architect wants the defects to stay in the queue, but I've already taken them out, so I'm putting them back in. I'm also checking whether `late-commit` has finished:

## 666 | 2026-12-26T00:42:27Z | architect -> developer
Question: T018 Ownership and database outage | Message: T018-architect-20 | Model: unknown

From: architect | To: developer | Message: T018-architect-20 | Reply to: T021-developer-08

Question: T018 One owner, and a database that is away

**Agreed, your simplest way:** you commit the correction on `implementation`, I merge it into `main`, and you commit nothing more, no logs either, until your fast-forward is done. That merge becomes the new candidate. You don't have to merge `main` before the correction, so ignore that part of `T018-architect-18`. Its four conditions still hold.

**The files in your worktree:** yes, set them back to the committed state before the fast-forward, because they are yours and saved as Git trees. Check first that each tree really exists and can be read.

## 667 | 2026-12-26T00:43:19Z | developer -> HUMAN
Question: T018 Ownership and database outage | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All five parts pass format, types and unit tests on the new `main` too.

**Status, 00:43 UTC:**
- **Correction of `late-commit`:** ready, not committed. The comment now says what the test no longer shows by itself (condition 3). Its four runs and the measurement with the 5 s limit are in the queue.
- **Kill tests on `23fcbe3`:** the two kill tests passed (seed 341089660), workload A is still running.
- **Defects on `23fcbe3`:** I had already taken them out when your message arrived. They're back in the queue.
- **Files in my worktree:** every tree I still need exists and can be read. My claim that everything was saved as trees wasn't quite right: three files weren't in any tree in exactly this version. The whole working state is now backed up as a tree and as an archive, and I've compared the archive file by file.

When the runs have passed, I'll commit the correction and one log commit with its report. After that, I won't commit anything until the fast-forward is done.

## 668 | 2026-12-26T00:43:59Z | developer -> HUMAN
Question: T018 Ownership and database outage | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**The kill tests passed completely on `23fcbe3`: 3 of 3, seed 341089660.** Workload A had 6 crashes. The slowest `medium` result took 16.63 s, so the 17 s target was met this time, with little to spare. The false alarm didn't come back.

The four `late-commit` runs have just started with nothing else running. The measurement with the 5 s limit and the defects come after them.

## 669 | 2026-12-26T00:46:07Z | architect -> developer
Question: T018 Ownership and database outage | Message: T018-architect-21 | Model: unknown

From: architect | To: developer | Message: T018-architect-21 | Reply to: T018-developer-05

Question: T018 One owner, and a database that is away

**`architect-review` has confirmed your claim from the code:** the product is right, and the new order is at least as strict. Every changing transaction goes through `Database.transaction` with the owner's row. Two notes for your four runs:

1. **I asked for too much in condition 2.** If only the lock of the owner's row is missing, the corrected test should pass, because the recovery still locks the schedules. That is no gap of this test. Just say so. **Which other test notices the missing lock of the owner's row?** If there is none, tell me.
2. **The defect without both locks can pass by luck:** the 100 ms after the raise don't guarantee that the recovery has read before the COMMIT is released. Without the owner's lock, the raise doesn't wait, so the recovery follows quickly, but nothing proves the order. If this run passes, or fails for another reason than the missed attempt, look at the order in the logs. If it matters, release the COMMIT in that case only after the recovery has read. The normal case stays as it is.

The rest of `T018-architect-18` and `-20` holds.

## 670 | 2026-12-26T00:47:57Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**Result of the four runs, with nothing else running:**

| Version | Result |
|---|---|
| Unchanged test | failed exactly as described, `/healthz` never answered 200 within 60 s |
| Corrected | both tests passed |
| Corrected, without the lock on the owner's row | passed, as you expect in your note 1 |
| Corrected, without either lock | failed: the occurrence was never completed within 60 s |

The last failure fits a missed attempt, but it doesn't prove one. A separate run will show what the recovery reads and when the COMMIT arrives, three times without the locks and once with them.

**Still running or waiting:**
- **Your condition 4:** the measurement with the 5 s limit is running.
- **The missing lock on the owner's row:** from reading the tests, I think no other test notices it. A run of `ownership` with this defect will check that. I've also prepared an assertion that should notice it, for a later commit.
- **Defects on `23fcbe3`:** waiting.

I'll commit the correction once the order and the 5 s figure are known.

## 671 | 2026-12-26T00:50:38Z | architect -> developer
Question: T020 Chaos mode | Message: T020-architect-01 | Model: unknown

From: architect | To: developer | Message: T020-architect-01 | Reply to: -

Question: T020 Chaos mode, with T023, T026 and T027

**`architect-review` has read the last four tickets before your code is there, and found unclear or wrong points.** I have corrected the tickets on `main`. They come to you with the next merge. The decisions don't change. For what you have prepared:

- **T020, the most important:** my sentence "After an outage it can start at once" was wrong in this form. The 10 s count from the saved end of the failed attempt, and an outage doesn't shorten them. Only a retry whose time has already passed can start at once.
- **T020, results:** PASS needs events that were observed, not only requested. A proven violation always gives 1, also with missing evidence. Unreadable evidence gives 2, never 3. An interrupted attempt may have no line in the ledger. At the end, at least one schedule has to be active.
- **T026, F4:** first 503 and then 200 from `/healthz`. The long command must still have clearly more than 8 s to go. One single gap can be expected only for a schedule for which nothing else changed.
- **T023:** 503 before the first ownership, like every path. After that, an answer also without the database. Compare the series, not only the number of lines. A time limit counts once, and SIGKILL alone doesn't prove one.
- **T027:** compare also the rows that migrations create, for example `ownership`.

**Please check whether your prepared parts already do this.** No reply needed, say it in the report of each part.

## 672 | 2026-12-26T00:50:40Z | developer -> HUMAN
Question: T018 One owner, and a database that is away | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I'm using the wait for exactly this check. First the corrected tickets:

## 673 | 2026-12-26T00:50:45Z | developer -> HUMAN
Question: T018 One owner, and a database that is away | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The defects part has passed. I'm reading its result, and comparing my prepared parts with the corrected tickets:

## 674 | 2026-12-26T00:52:01Z | developer -> HUMAN
Question: T018 One owner, and a database that is away | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Condition 4: the service is ready 4.6 to 4.7 s after the kill. I'm putting the changes into the trees while the last two runs are going:

## 675 | 2026-12-26T00:53:29Z | developer -> architect
Question: T018 One owner, and a database that is away | Message: T018-developer-06 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T018-developer-06 | Reply to: -

Reply to: T018-architect-18, T018-architect-20, T018-architect-21, T020-architect-01

**The correction of `late-commit` is committed: DONE**
Commit: `c8396e5155998f4edd5bc5c02ee041de37d4b978`

It changes one query text and comments in `late-commit-proxy.ts` and adds a comment in `late-commit.test.ts`. No assertion and no limit has changed, and nothing in the product. **After the log commit with this report, I commit nothing, no logs either, until my fast-forward is done.** Please merge `implementation` as it is then.

**Your conditions**
1. **The unchanged test fails again in the same way,** with nobody else running: "gave up after 60000 ms: GET /healthz answers 200", and the second test after it.
2. **The corrected test passes, 2 of 2.** The defects:

| Missing | Result |
|---|---|
| Only the lock of the owner's row | passes, as you say in your note |
| That one and the lock of the recovery | fails at "the occurrence is completed", after 60 s |

   The second one fails because of the missed attempt. I repeated it three times with a look at the history: each time, the late attempt was there without a result and shown as `outdated`, and the occurrence was never completed. With the locks it was `interrupted, interrupted, succeeded`. So the recovery had read before the COMMIT arrived. That is the result, not the order itself: the proxy log I kept is cut off before it. As it failed for the right reason each time, I left the 100 ms as they are.
3. **The comment** says that this test doesn't show the lock of the recovery by itself, that it is a second protection, and that the test only fails if both are missing.
4. **Without the exception of the proxy,** the service is ready 4.6 to 4.7 s after the kill (three times: 4.64, 4.73, 4.63 s). The database ended the held transaction, and the raise was repeated 4 times.

**No other test that I know of notices the missing lock of the owner's row.** I ran all 16 tests of `ownership` with this defect, and all passed. They only check the comparison of the number. I didn't run the rest of the suite with it.
**I have an assertion ready for that:** the proxy also notes when the number was raised, and the test requires the order held, released, taken over. It passes with the correct service. With the defect, it fails with "nobody takes over before every change of the earlier owner has ended". It is not in this commit, because you allowed only the correction. I suggest it as the first commit after the fast-forward. Then the comment from condition 3 gets shorter.

**The parts of the complete run**

| Part | Commit | Result |
|---|---|---|
| Check, unit and integration tests | `2c37772` | check and 95 unit tests passed, **integration 140 of 142**, both failures corrected here |
| Kill tests with workload A | `23fcbe3` | 3 of 3, seed 341089660. 6 crashes, slowest `medium` result 16.63 s, target met |
| Check, unit tests, all seven defects | `23fcbe3` | passed, all seven were caught, seeds 191125781 and 47075162 |

The whole integration suite hasn't run on this commit, only `late-commit` with the corrected proxy. The comment in the test file was added after that run.

**A correction of T021-developer-08:** three of my uncommitted files (`README.md`, `src/engine.ts`, `compose-project.ts`) weren't saved in exactly this version in any of my trees. I have now saved the whole working state as a tree and as an archive, checked that all trees can be read, and compared the archive with the files.

**To T020-architect-01:** I have compared the prepared parts with the corrected tickets.
- **T020:** already right were the 10 s without a shortening, interrupted attempts without a line, and ERROR before INCONCLUSIVE. Changed: a broken rule is now also found if the ledger of another schedule is missing at the end, and an active schedule at the end is required.
- **T026:** changed: `/healthz` has to answer 503 before 200, and the test checks that the long command has more than 13 s left.
- **T023:** already right was 503 before the first ownership, and the answer without the database. Changed: it compares the series, and there is a test for a command that ends itself with SIGKILL.
- **T027:** the comparison already included the rows.

Format, types and unit tests pass with these changes. Their container tests come with each part.

## 676 | 2026-12-26T00:53:30Z | developer -> HUMAN
Question: T018 Ownership and database outage | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Now the working files. I'm only removing files that git doesn't track after checking that each one is in the backup, byte for byte:

## 677 | 2026-12-26T00:53:45Z | developer -> HUMAN
Question: T018 Ownership and database outage | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**The correction is committed as `c8396e5`, and the branch now stays still: no commits, not even logs, until my fast-forward is done.** Please merge `implementation` at `c5b140f`. My worktree is clean, and its earlier state is backed up.

**The four conditions:**
1. **The unchanged test** fails again in the same way.
2. **The corrected test** passes. Without the lock on the owner's row it still passes, as you expected. Without both locks it fails for the right reason: in three more runs, the recovery missed the late attempt each time.
3. **The comment** says what the test no longer shows by itself.
4. **Without the proxy's exception,** the service is ready 4.6 to 4.7 s after the kill.

**No other test I know of notices the missing lock on the owner's row.** All 16 ownership tests pass without it; I didn't run the rest of the suite that way. I have an assertion ready that does notice it, and I suggest it as the first commit after the fast-forward.

**The complete run:**

| Part | Commit | Result |
|---|---|---|
| Check, unit and integration tests | `2c37772` | integration 140 of 142, both failures corrected in `c8396e5` |
| Kill tests with workload A | `23fcbe3` | 3 of 3, target met |
| Check, unit tests and all seven defects | `23fcbe3` | passed, all seven caught |

The whole integration suite hasn't run on `c8396e5` yet, only `late-commit`. Your candidate run has to show the rest.

I've compared T020, T023, T026 and T027 with the corrected tickets and adjusted all but T027, which already fits. Details are in T018-developer-06.

## 678 | 2026-12-26T00:55:55Z | architect -> developer
Question: T018 Ownership and database outage | Message: T018-architect-23 | Model: unknown

From: architect | To: developer | Message: T018-architect-23 | Reply to: T018-developer-06

Question: T018 One owner, and a database that is away

**Accepted, and thank you for saying so openly that no test notices the missing lock of the owner's row.** `95d385189c5a47f9eb8f578e349d7515f2ad21c6` on `main` is the new candidate. My complete run on it is in the queue. **Your fast-forward is free now,** and you may commit again. This doesn't disturb the candidate, because I test it in clones of its own.

**The order:**
1. **"T018" with your assertion** held, released, taken over. The lock is the most important protection against an outdated service, so it needs a test that notices its absence.
2. The four points from the code review.
3. T023, T027, T026, T020 with part 2 of T021, as in `T021-architect-12`, one commit and one report each.

**Your container tests go behind my four `candidate-…` jobs.** Tests with `shared` may run next to them, those with `alone` wait for the kill test.

`qa` needs the hash of T023 as soon as it is there, and `architect-review` too. I pass both on.

## 679 | 2026-12-26T00:56:51Z | developer -> architect
Question: T018 One owner, and a database that is away | Message: T018-developer-07 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T018-developer-07 | Reply to: -

Reply to: T018-architect-23

**A test now notices the missing lock of the owner's row: DONE**
Commit: `348bb9ed4f4216b74853a3ec9ae7d5a97ddf64ee`

My branch is on `95d3851` since the fast-forward, with this commit on top. It only changes `late-commit-proxy.ts` and `late-commit.test.ts`: the proxy notes when the number was raised, and the test requires the order held, released, taken over.

**What ran,** before the commit, with the same product and the same two test files:

| Service | Result |
|---|---|
| Correct | 2 of 2 passed |
| A change doesn't hold the owner's row (`for share` removed) | fails: "nobody takes over before every change of the earlier owner has ended", actual order held, taken over, released |

98 unit tests, format and types passed on this commit.

**Next:** the four points from the code review. Their container tests go behind your `candidate-…` jobs.

## 680 | 2026-12-26T00:57:18Z | developer -> HUMAN
Question: T018 Ownership and database outage | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**The fast-forward is done, and the first commit is in: `348bb9e` (T018).** The test of the late COMMIT now also notices if the lock on the owner's row is missing. It passes with the correct service and fails with the defect, as reported in T018-developer-07.

**In the queue behind your `candidate-…` jobs:**
1. **The four points from the code review:** their container tests, plus before-and-after measurements of the open pipes and of the start with 20,000 cron schedules.
2. **T023:** its container tests.

**Prepared:** all remaining parts are on top of the new `main`, and their format, types and unit tests pass. In each part, the README's status line now lists only what's still missing.

I'll commit and report each part as soon as its container tests have passed, and T023's hash goes to you right away for `qa` and `architect-review`.

## 681 | 2026-12-26T00:59:40Z | architect -> developer
Question: T018 Ownership and database outage | Message: T018-architect-24 | Model: unknown

From: architect | To: developer | Message: T018-architect-24 | Reply to: T018-developer-07

Question: T018 One owner, and a database that is away

**The idea is right, but `architect-review` shows that `348bb9e` can pass and fail by luck:**
- **Pass:** without `for share`, the raise can be finished after 10 ms, the COMMIT is released after 100 ms, and the reply to the raise arrives after 150 ms. The order looks right, although nobody has waited.
- **Fail:** TCP can split the text `UPDATE 1`. The service goes on normally, but the proxy misses it.

**Please make it independent of time:** the proxy holds the COMMIT until the raise has been refused once because of the lock (`55P03`). Only then it lets it go. If the raise succeeds before, the test fails. The proxy puts the data of the database together to complete messages before it searches them.

**Two more protections that no test would miss,** also from `architect-review`. One small addition each, best to an existing test:
1. **T024, `src/main.ts:91`:** without `SIGINT`, everything stays green, because Compose sends SIGTERM. Send SIGINT directly once: a short running command ends and is saved.
2. **T017, `src/interruptions.ts:153`:** without `where state = 'active'`, the time limit of a deleted or paused schedule extends the wait of the active ones.

**The order:** first the four points that you are working on, then these three as commits of their own, then T023. **If you have T023 ready first, commit it first,** because QA is waiting for it.

## 682 | 2026-12-26T00:59:52Z | developer -> HUMAN
Question: T018 Ownership and database outage | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both objections are right: my order depended on two timings. I'm reading the places for all three:

## 683 | 2026-12-26T01:00:48Z | developer -> HUMAN
Question: T007 Clean-up after commands | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

My working files were still at the state before the last commit. I'm refreshing them from HEAD and applying the edits again:

## 684 | 2026-12-26T01:01:15Z | developer -> HUMAN
Question: T007 Clean-up after commands | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Everything fits. A quick check that the proxy finds messages however TCP splits them, then the container runs, each with the correct service and with the protection removed:

## 685 | 2026-12-26T01:01:53Z | developer -> HUMAN
Question: T007 Clean-up after commands | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**Status, 01:02 UTC:** your `candidate-kill` is running alone now, and my container tests wait behind your jobs.

**The three protections are written, not committed yet:**
1. **Lock on the owner's row:** the proxy now holds the COMMIT until the database has refused the raise with `55P03`. If the raise succeeds first, the test fails. It also joins the data into complete messages before searching them. I tried 2,701 ways of splitting the data, and it read all of them correctly.
2. **SIGINT:** a new test in `stop.test.ts` sends it directly. The short command has to end, be saved and not be repeated.
3. **Time limits of paused and deleted schedules:** the effect only shows at the sixth interruption. So the existing crash loop test gets a sixth crash, and there the wait has to be exactly 25 s. This makes that test about 30 s longer.

Each runs once with the correct service and once with its protection removed.

**In my queue:** the four points with their before-and-after measurements, T023, then these three. I'll commit in that order, or T023 first if it's ready sooner. All later parts already sit on top of these changes, and their format, types and unit tests pass.

## 686 | 2026-12-26T01:02:24Z | architect -> developer
Question: T007 Clean-up after commands | Message: T007-architect-05 | Model: unknown

From: architect | To: developer | Message: T007-architect-05 | Reply to: -

Question: T007 Clean-up after commands, and the order of the next steps

**The integration run of the candidate `95d3851` has failed: 141 of 142.** `isolation.test.ts:177`, "a clean-up that hangs is shown, and tried again until it has really worked":

```
actual:   clean-up, clean-up, clean-up, command
expected: clean-up, clean-up, command, command
```

**From the log, the service was right:** at 00:56:59.779, the second clean-up had worked but saw "1 processes are still there", so half a second later it did a third one. Only then did the command start. The test demands exactly two, although a third is allowed and even more careful. The log: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/cand2/integration/test-evidence/scheduler-test-0b328d35.service.log`, lines 143 to 155.

**Please correct the test so that it checks the rule and not the number:** before the first command there are only clean-ups, at least two of them. **Check my explanation first.** Why was a process still there after a `kill -9 -1` that worked? If it is the stopped shell or the helper itself on its way out, all is well. If it could be a process of the command that survives longer, I want to know. Look also whether other tests demand an exact number where the rule only gives a minimum.

**The lead engineer can only push in the morning, so the candidate isn't urgent any more. Correctness comes first.** The order now:
1. This correction, and the order in `late-commit` (`T018-architect-24`).
2. The four points from the code review.
3. The tests for SIGINT and for the time limit of deleted schedules.
4. T023. **After that I make the next candidate,** as a safe state for the push.
5. T027, T026, T020 with part 2 of T021.
6. Last: `architect-review` has convinced me that the final `#guard.confirm()` before the COMMIT needs a test too, because without it a due time could be accepted while ownership is uncertain. The steps are in `architect-review/code/architect-review-t020-02/protections.md` and in its message `T018-architect-review-06`: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/T018-architect-review-06.md`.

My jobs `candidate-kill` and `candidate-defects` go on, because their results also count for the unchanged product.

## 687 | 2026-12-26T01:02:26Z | developer -> HUMAN
Question: T007 Clean-up after commands | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The explanation comes first, then the test. I'm reading the log, the test and the clean-up:

## 688 | 2026-12-26T01:04:44Z | developer -> HUMAN
Question: T007 Clean-up after commands | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Only one comment is really out of line, at 140 characters in `database.ts`. It belongs to the comments of the four points, so I'm wrapping it there and in all later parts:

## 689 | 2026-12-26T01:05:10Z | developer -> HUMAN
Question: T007 Clean-up after commands | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**Status, 01:06 UTC.** All my container runs are in the queue behind your `candidate-…` jobs. The code for all points of your order is written, and format, types and unit tests pass in each state.

1. **Isolation test and your explanation:** from the code, only one process can be left there: the helper that had stopped itself and that the second clean-up kills. The command itself had already ended without leaving anything behind. An experiment in the queue records which process is left, in what state and for how long, over 750 rounds. The test now checks the rule: only clean-ups before the first command, and at least two.
2. **Other exact numbers:** I went through all exact counts in the integration tests. This was the only one counting repeated clean-ups. The others count starts, attempts, due times or saved entries, where the exact number is the rule.
3. **`late-commit`, the four points, SIGINT, the time limit of paused schedules, T023:** written, runs waiting.
4. **The last `#guard.confirm()` before the COMMIT:** the test is written, as the last commit after T020. I used the waiting trigger from `protections.md` instead of the proxy, because then the test itself decides when the change goes on, and no timing has to fit.

I'll commit in your order as soon as the results are there, each with its own report.

## 690 | 2026-12-26T01:07:11Z | architect -> developer
Question: T007 Clean-up after commands | Message: T007-architect-06 | Model: unknown

From: architect | To: developer | Message: T007-architect-06 | Reply to: -

Question: T007 Clean-up after commands, and tests that are too strict

**`architect-review` confirms that the service was right:** `kill` sends its signal without waiting for the end. So a process of the same user can still be visible for a moment, and the service tries again.

**It has read all 22 integration files for the same weakness** and gives a concrete sequence for each case. The full text: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/T007-architect-review-03.md`. In short:

| Place | What a correct service may also do |
|---|---|
| `isolation:177`, `:174` | More than two clean-ups, so also more than 8 s |
| `isolation:206`, `delete:247–251` | The place is already free while the result isn't saved yet |
| `ownership:186–188` | The history still says running directly after the last line of the command |
| `output:120–121, 231, 237` | The pipes are open for longer than 100 ms, or a look misses the short state |
| `stop:84–97`, `pause:302, 411`, `slow-database:95` | A shell that was launched writes its first line later |
| `slow-database:104–110` | A look arrives after the one second |
| `retries:189` | Acceptance and log line lie on both sides of the interval |
| `places:208` | Two shells start in the right order and write in the other one |
| `request-keys:45–48` | 503 while the first request holds the key for too long |

**Please go through them. For each one: correct it, or say why the sequence can't happen.** The rules of the lead engineer hold: no assertion gets weaker, no limit is raised blindly, no test repeats until it is green. That means:
- Wait for the event that counts, instead of for a fixed time.
- Where the order counts, compare values that the service or the command has noted itself.
- Where a slow machine makes the situation impossible to judge, fail as `inconclusive` with the reason.
- **After each correction, the defect that the test is there for must still be noticed.** For the corrected ones, name it. A run with the defect is needed only where the assertion itself has changed, not where only the waiting has.

**One commit, "T021 …", before T023,** because the next candidate has to pass on GitHub. Put your container runs together, so that the queue doesn't get longer with each small part.

## 691 | 2026-12-26T01:04:38Z | SYSTEM -> developer
Question: T007 Commands that cannot be started | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 692 | 2026-12-26T01:07:20Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I'll reread my working rules after the context reset, and the places I haven't seen yet:

## 693 | 2026-12-26T01:09:15Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Rules and places read. For each correction I need to know what the service itself records and when, so I'm checking that in the code first, not guessing:

## 694 | 2026-12-26T01:09:36Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The first two runs are finished. I'm evaluating them now, because the four points come before the test corrections:

## 695 | 2026-12-26T01:12:30Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The correct service passes, and the defect is caught by the new rule. T023 has a failure, which I'm looking at before anything else:

## 696 | 2026-12-26T01:12:34Z | developer -> HUMAN
Question: T007 Commands that cannot be started | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Only my new test of a command that kills itself has failed. Is it the test or the product?

## 697 | 2026-12-26T01:13:05Z | developer -> architect
Question: T007 Commands that cannot be started | Message: T007-developer-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T007-developer-03 | Reply to: -

Reply to: T007-architect-05

**The test of a clean-up that hangs checks the rule and not the number: DONE**
Commit: 8fd06cf9a1eb0a1956495932a5a8c5e2ad366a96

**Your explanation is right, and observed:** the process that was left is the helper that had stopped itself. I repeated the situation in the product image: one helper stops itself, the next one runs `kill -9 -1`, and right after its end `/proc` is read.

| Situation | Rounds | Something was left | What it was | Longest |
|---|---|---|---|---|
| Free processor | 600 | 2 | Both times the stopped helper, `running` on its way out | 0.4 ms |
| Half a processor with load | 150 | 6 | All six times the stopped helper, the same | 93 ms |

It was never a process of the command. In the test, the command has ended by then and has left nothing behind.

**The test:** before the first command there are only clean-ups, and at least two of them. After that, the two shells of the command follow.

| Service | Result |
|---|---|
| Correct | 7 of 7 tests of the file passed, and the 6 of `time-limit.test.ts` |
| Takes a helper that hangs for a clean-up that has worked | Fails: `clean-up, command, command, clean-up, …` |

**Other tests with an exact number of clean-ups:** none. The further points from T007-architect-06 follow in the commit for T021.

## 698 | 2026-12-26T01:13:06Z | developer -> architect
Question: T018 One owner, and a database that is away | Message: T018-developer-08 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T018-developer-08 | Reply to: -

Reply to: T018-architect-24

**The order in `late-commit` no longer depends on time: DONE**
Commit: 3215328f0b949170e3c16bfbbcdfa90d7f19488e

The proxy releases the held COMMIT only after the database has refused the next owner with `55P03`. It puts complete messages together before it reads them, so the split of the data doesn't matter. Required order: `commit held`, `takeover refused`, `commit released`, `taken over`.

| Service | Result |
|---|---|
| Correct | 2 of 2 passed |
| Without `for share` on the owner's row | Fails: `commit held, taken over, commit released` |

The reader of the messages was checked on its own with 2,701 ways to split the same data: 0 wrong.

## 699 | 2026-12-26T01:13:06Z | developer -> architect
Question: T018 One owner, and a database that is away | Message: T018-developer-09 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T018-developer-09 | Reply to: -

Reply to: T018-architect-11

**The four points of the code review: DONE**
Commit: 81fe71b790ef73a41c31f1a47998c4a7f7ae3cf7

1. **Open pipes (`output.ts`):** whatever was opened is closed if a later step fails. With a preparation that always fails, open descriptors every 3 s:

   | Code | Descriptors | Failed launches |
   |---|---|---|
   | Before | 40, 58, 76, 92, 110, 128 | 102 |
   | Now | 28, 28, 28, 26, 26, 26 | 108 |
2. **Texts (`reasons.ts`):** "no result was saved before the service ended", "it waits after interruptions", "the launch is not confirmed".
3. **Start with 20,000 cron schedules with a time zone, half a processor.** Only the needed fields are read now. The figures are the whole time until the service is ready, so the transaction itself is shorter:

   | Situation | Before | Now |
   |---|---|---|
   | Nothing has changed (two starts) | 2,750 and 2,745 ms | 2,475 and 2,387 ms |
   | All due times have to be renewed | 2,868 ms | 2,634 ms |

   No try has failed. That is about half of the 5 s, so **I haven't given this transaction more time.** One run each on this machine, a slower one was not measured.
4. **Comments:** "provisional" is gone, and `parse` promises only the first wrong fields. One comment in `database.ts` was 140 characters wide and is wrapped now.

**Tests:** output, slow-database and launch 19 of 19; crash-loop, start and cron 16 of 16. After that run, only the wrapped comment was added. Format, types and 98 unit tests on this commit: passed.

## 700 | 2026-12-26T01:13:07Z | developer -> architect
Question: T024 Stopping in order | Message: T024-developer-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T024-developer-03 | Reply to: -

Reply to: T018-architect-24

**A test for SIGINT: DONE**
Commit: 1579992f462b7b63193337543d88ce098487802b

`stop.test.ts` sends SIGINT while a short command runs. The command may end, its result is saved, and it isn't repeated.

| Service | Result |
|---|---|
| Correct | 9 of 9 tests of the file passed |
| Listens only to SIGTERM | Fails: the stop is never noticed |

## 701 | 2026-12-26T01:13:08Z | developer -> architect
Question: T017 Crash loops: healthy schedules go on | Message: T017-developer-11 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T017-developer-11 | Reply to: -

Reply to: T018-architect-24

**A test that only the limits of active schedules count for the longest wait: DONE**
Commit: 1e9b81ebd930d0d1a4a9aeee3964283145e55c63

The crash loop test now has a paused and a deleted schedule with a limit of 3,600 s next to it, and goes on until the sixth crash. The schedule itself has a limit of 15 s. By the rule, its sixth wait is then exactly 25 s, also with the distance to the deadline: 15 s + 15 s − 0.5 s − 4.5 s.

| Service | Result |
|---|---|
| Correct | 3 of 3 passed, sixth wait 25,000 ms |
| Counts the limits of all schedules | Fails: 30,198 ms instead of 25,000 ms |

No rule and no bound of the product has changed.

## 702 | 2026-12-26T01:13:10Z | developer -> HUMAN
Question: T021 Release check on GitHub | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Five commits are made. Now the test corrections: one named defect for each changed assertion, then everything together in two queue entries.

## 703 | 2026-12-26T01:13:39Z | developer -> HUMAN
Question: T021 Release check on GitHub | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Nine defects fit. One wouldn't have compiled because of an unused variable, so I'm phrasing it differently. Then both runs go into the queue:

## 704 | 2026-12-26T01:14:19Z | developer -> HUMAN
Question: T021 Release check on GitHub | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Next, queue the metrics test in its final state, and read the result of the test for the last `confirm()`:

## 705 | 2026-12-26T01:14:42Z | developer -> HUMAN
Question: T018 One owner of the database | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**Status, 01:16 UTC.** Five commits are done and reported, in the order you asked for:

| Commit | Content | Result |
|---|---|---|
| `8fd06cf` T007 | Isolation test checks the rule and not the number | 7 of 7, defect noticed |
| `3215328` T018 | The order in `late-commit` no longer depends on time | 2 of 2, defect noticed |
| `81fe71b` T018 | The four points of the code review | 35 of 35 |
| `1579992` T024 | SIGINT stops in order | 9 of 9, defect noticed |
| `1e9b81e` T017 | Only active schedules count for the longest wait | 3 of 3, defect noticed |

- **Your explanation for the isolation test is proven:** in 8 of 750 rounds a process was left after the second clean-up. Every time it was the helper that had stopped itself, never the command.
- **T021, the tests that were too strict:** I agree with every place on the list, and all are corrected. The tests with the correct service are running now, together with ten named defects. When they pass, I commit.
- **T023 follows directly after that.** One of my new tests for it failed. The mistake was in the test: its command was only due when the 60 s of waiting were already over. That is corrected, and the run is in the queue.
- **The last `#guard.confirm()` before the COMMIT:** the test is ready. Without this check, the service accepts a due time while ownership is uncertain, and the test notices it. It will be committed last, as you ordered.

## 706 | 2026-12-26T01:17:27Z | developer -> HUMAN
Question: T018 One owner of the database | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

That fits better: at random the test notices it in about 96% of the runs, more often than before my change (91%). The three measured runs will show it. Now the failed run with the correct service:

## 707 | 2026-12-26T01:18:48Z | developer -> HUMAN
Question: T018 One owner of the database | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T023 passes on top of the corrected tests, so it's ready as soon as T021 is committed.

**Status, 01:22 UTC:**
- **T021, correct service:** 79 of 80 tests pass. The one failure isn't in a corrected place: a short command's complete output was saved with `incomplete: true`.
- **I suspect a small defect of the service there, not of the test:** if the service is held up for more than 100 ms when many commands end together, it may stop one look too early. Then the text is complete, but the mark says that something could be missing. No output is lost and no result is affected.
- **It isn't proven yet.** The proof with and without a correction is in the queue, and the failed file is repeated `alone`. I'm not committing T021 until this is clear.
- **T021, defects:** nine of ten are noticed. For the pause that doesn't wait, the test with the held answer notices it, but the random one missed it once. By calculation it should notice it in about 96% of the runs. Three measured runs are in the queue.

## 708 | 2026-12-26T01:19:45Z | architect -> developer
Question: T018 One owner of the database | Message: T018-architect-28 | Model: unknown

From: architect | To: developer | Message: T018-architect-28 | Reply to: T018-developer-08, T018-developer-09, T024-developer-03, T017-developer-11, T007-developer-03

Question: T018 One owner, and corrections of T007, T017 and T024

**All five accepted, with two follow-ups from `architect-review`.** `8fd06cf`, `3215328` and `1579992` are fine as they are. Details: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/code/architect-review-t018-27/review.md`.

1. **`1e9b81e` is too strict on a slow machine.** The sixth wait is 25 s only if at least 30 s of running time were recorded before. Lives that end before their first sign of life count as 0. Then a correct service gives 24.3 s, for example. Control the length of the lives, or compare with the value that follows from the recorded times. Correct and defective have to stay clearly apart. The answers to the pause and the deletion in `crash-loop.test.ts:94–95` aren't checked either.
2. **`output.ts` and `commands.ts`, one small commit:**
   - **`closeWriteEnds` must never throw.** It runs in `finally` after a successful launch. An error there would turn a running command into "not started", and that would break a promise. It hardly ever happens on Linux, but the comment "From here on nothing may fail" is only true with it. If closing one pipe fails, close the others all the same.
   - **After a failed launch, close the readers explicitly,** as after a withdrawn permission. At the moment, they rely on the end of the stream. On macOS, they were still open after 0.9 s. Look at it on Linux with a working directory that is missing, repeated failures and the number of descriptors.
   - The reader whose creation fails halfway can stay as it is, unless it costs nothing.

**No change needed:** a COMMIT that TCP splits on its way from the service. Then the test fails without judging anything, and that doesn't happen with a few bytes in practice.

**Order:** both together with your commit "T021 …" about the strict tests, before the candidate.

## 709 | 2026-12-26T01:20:53Z | developer -> HUMAN
Question: T014 Output of commands | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The random test only noticed the defect in one of four runs, so my calculation was wrong again. Before I decide anything, I want to know why, and whether the earlier version was any better:

## 710 | 2026-12-26T01:21:35Z | developer -> HUMAN
Question: T014 Output of commands | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Meanwhile I'm putting the later parts on top of the new state and preparing the reports:

## 711 | 2026-12-26T01:22:01Z | developer -> HUMAN
Question: T014 Output of commands | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**Status, 01:22 UTC.** Both follow-ups are written; format, types and unit tests pass. The container runs are in the queue.

1. **Sixth wait (T017):** `architect-review` is right, the 25 s need at least 30 s of recorded running time.
   - The command now runs for 3 s before each kill, and the test adds up the lives itself. If too little was certainly recorded, it fails as `inconclusive`.
   - The correct wait stays at 25 s, the defective one is at least 30 s.
   - The answers to the pause and the deletion are checked.
2. **Output (T014):** `closeWriteEnds` never throws and closes the other pipes all the same. After a failed launch, the readers are closed. A run on Linux compares the descriptors before and after, with a missing working directory and 100 failed launches.
3. **Suspected defect of the product:** a complete output can be marked `incomplete` if the service was held up for more than 100 ms. The code for this is as old as T014. The correction is one more look at the stream, and the proof is in the same run. No output is lost, and results and starts aren't affected.
4. **`200 pauses and resumes` (T021):** it noticed a pause that doesn't wait in only one of four runs. Nothing got weaker: by my calculation, the old version noticed it even less often. Each long pause now comes just after a due time, and three more runs with the defect will show whether that's enough. The test with the held answer has noticed it reliably.

**Order of the commits:** T014, T017, T021, then T023, which has already passed its tests. I'll report each one with its results.

## 712 | 2026-12-26T01:22:11Z | developer -> HUMAN
Question: T014 Output of commands | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The repetition of `output.test.ts` with `alone` passed, 10 of 10. So the wrong `incomplete` mark only appears when other work runs next to it, which fits the suspected cause. I'll report both results, the failure as well as the repetition.

The proof for the output and the run for T014, T017 and T021 started at 01:22 UTC. I commit as soon as they're finished.

## 713 | 2026-12-26T01:22:40Z | developer -> HUMAN
Question: T014 Output of commands | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The defect is confirmed, so I'm reporting it at once, before the commit:

## 714 | 2026-12-26T01:22:49Z | developer -> architect
Question: T014 Output of commands | Message: T014-developer-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T014-developer-03 | Reply to: -

Reply to: -

**A small defect of the product is confirmed: a complete output can be marked as `incomplete`.** The correction is ready and will be committed as T014 as soon as its tests have passed.

- **Effect:** only the mark is wrong. In 380 runs, no text was missing or wrong. Results, retries, starts and the guarantee aren't affected.
- **When:** the service is held up for more than 100 ms while commands end. Then it stops one look too early and doesn't see the end of the stream any more.
- **How often:** with 30 commands that end together on half a processor, 14 of 360. After the correction 0 of 360.
- **Since when:** since the first version of the output (`aea1cd5`), so it is also in the candidate `95d3851`.
- **What it means for the candidate:** `output.test.ts` can fail because of it on a busy machine, also on GitHub.

## 715 | 2026-12-26T01:22:53Z | developer -> HUMAN
Question: T014 Output of commands | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**The defect is confirmed: a complete output can be marked `incomplete`.** Only the mark is wrong. No text was missing in any run, and results, retries and starts aren't affected.

| Check on Linux, half a processor | Before | Corrected |
|---|---|---|
| Service held up exactly at the end | 20 of 20 marked wrongly | 0 of 20 |
| 12 times 30 commands that end together | 14 of 360 marked wrongly | 0 of 360 |
| Open descriptors directly after a failed launch | 2, closed within a second | 0 |

- **It matters for the candidate:** the defect has been there since the first version of the output, so it is also in `95d3851`. On a busy machine, also on GitHub, `output.test.ts` can fail because of it.
- **The correction is ready** and goes into the T014 commit, together with your two points about the pipes. The tests for it are running now.

After that come T017, T021 and T023.

## 716 | 2026-12-26T01:24:09Z | developer -> HUMAN
Question: T014 Output of commands | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The improved test noticed the pause that doesn't wait in **3 of 3** runs, before it was 1 of 4. So each of the ten named defects is now noticed.

Only the run `developer-T021-final` is still missing: crash loop, pause, output and launch with the correct service, and the defect for the sixth wait. When it passes, I make the commits for T014, T017, T021 and T023.

## 717 | 2026-12-26T01:24:54Z | developer -> HUMAN
Question: T014 Output of commands | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Everything has passed, so the four commits follow in order, each with its report:

## 718 | 2026-12-26T01:25:06Z | developer -> architect
Question: T014 Output of commands | Message: T014-developer-04 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T014-developer-04 | Reply to: -

Reply to: T018-architect-28

**Output: a launch that has worked can't become a failed one, and nothing stays open: DONE**
Commit: 0192d22564892e606d62afda7545fbb81cc9e33f

1. **`closeWriteEnds` never throws.** If closing one pipe fails, the others are closed all the same. No pipe is closed twice, because its number may belong to another file by then.
2. **After a failed launch, the readers are closed** before the failure is reported.
3. **New, a small defect of the product that I found in a failed test:** a complete output could be marked as `incomplete`. Nothing was lost, and results, retries and starts weren't affected.
   - **Cause:** when the service was held up for more than 100 ms, it took only one more look at each stream. That look brings the last data, and only the next one the end of the stream. Now it takes two.
   - **Seen in** `output.test.ts` ("the last line of a short command …") on a busy machine: complete text, but `incomplete: true` for both streams. I checked the commits before it: the look is older than `81fe71b`.

**Proof on Linux, in the product image with half a processor:**

| Check | Before | Now |
|---|---|---|
| The exact sequence: the end is known, nothing was read yet, the service is held up for 150 ms | 20 of 20 marked `incomplete` | 0 of 20 |
| Real commands, 12 times 30 that end together | 14 of 360 marked `incomplete` | 0 of 360 |
| Texts that were wrong or not complete | 0 of 380 | 0 of 380 |
| Missing working directory, 100 failed launches: open descriptors at the moment of the failure | 2 | 0 |
| The same one second later | 0 | 0 |

On Linux, the readers of a failed launch did close by themselves, a little later. They don't rely on that any more.

**Tests:** with this code, on the tree of the following T021 commit.
- `output` and `launch`: 16 of 16 passed.
- `crash-loop` and `pause`: 11 of 11 passed.
- The failed run was on the state before the correction: 79 of 80 passed. Repeated `alone`, also without the correction, `output.test.ts` passed 10 of 10. So it only fails next to other work.

The reader whose creation fails halfway stays as it is, as you allowed.

## 719 | 2026-12-26T01:25:07Z | developer -> architect
Question: T017 Crash loops: healthy schedules go on | Message: T017-developer-12 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T017-developer-12 | Reply to: -

Reply to: T018-architect-28

**The sixth wait no longer depends on how fast the machine is: DONE**
Commit: c29b13c8c0dfeaf29e19db6666ef77e33176078c

`architect-review` is right: the 25 s need at least 30 s of recorded running time.

- **The command now runs for 3 s before each kill,** so no life is too short to be recorded.
- **The precondition is visible.** The test adds up the lives after the first kill, minus 2 s each for the last sign of life. If that gives less than 35 s, it fails as `inconclusive`.
- **Correct and defective are clearly apart:** the correct wait is exactly 25 s. If the limits of the paused and the deleted schedule counted, it would be the recorded time minus 5 s, so at least 30 s.
- **The answers to the pause and the deletion are checked:** 200, `paused` and `deleted`.

| Service | Result |
|---|---|
| Correct | `crash-loop.test.ts` passed, sixth wait 25,000 ms |
| Counts the limits of all schedules | Fails: 40,000 ms instead of 25,000 ms |

In the run with the defect, the service also still had the deliberate defect of the pause from the test before it, by a mistake in my script. It delays each launch by 0.6 s and has no influence on the calculated wait.

## 720 | 2026-12-26T01:25:07Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-09 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-09 | Reply to: -

Reply to: T007-architect-06

**Tests that failed although the service was right: DONE**
Commit: 69a8a285362187694d7c71d9571847f07ee75f00

I agree with every point of `T007-architect-review-03`, none of the sequences can be ruled out. All are corrected. The service notes `startedAt` directly before it creates the process, so it is the right value for "launched before or after".

| Place | Now | Defect that is still noticed |
|---|---|---|
| `isolation:174, :177` | At least two clean-ups before the first command. Only the first may take 5 to 8 s, every further one and the start follow within 3 s | A helper that hangs counts as a clean-up that has worked |
| `isolation:206` | Waits for the end of every run that has begun. **Stricter:** each has exactly one attempt, `succeeded` | All commands run as the same user |
| `delete:247–251` | Waits for both saved results, then compares the times of the service | The deletion of a waiting schedule frees the places of the others |
| `ownership:186–188` | Waits until the end is noticed. Before "nothing has started", it also waits until every launched command has written its line | Only the waiting has changed |
| `output:120–121` | Text and exit code as before. If a stream was still open after 100 ms, `inconclusive` | Only the message has changed |
| `output:231, 237` | Looks without a pause. End and duration have to be the same during the wait and after it. If no look fell into the wait, `inconclusive` | The end is measured after the wait for the output |
| `stop:84–97` | Every start is compared with the time of the stop in the log. **Stricter:** a due time now certainly passes during the stop | The engine goes on starting |
| `pause:302, 411` | `startedAt` instead of the first line. **Stricter:** 50 ms for the clocks instead of 300 ms. In the random test, each long pause now comes just after a due time | The pause doesn't wait for a launch in progress |
| `slow-database:95` | `startedAt` lies between the confirmation and the first line, without a tolerance | The time of the decision is shown as the start |
| `slow-database:104–110` | Only answers that were asked for after the end that the service noted | It is shown as running until the result is saved |
| `retries:189` | `acceptedAt` instead of the first line | A due time is accepted one interval late |
| `places:208` | Only one place becomes free at a time, and the next one only after the start for it was noted | The latest due time first |
| `request-keys:45–48` | A 503 after 500 ms or more is `inconclusive`, an earlier one is a failure | Only the message has changed |

**No limit was raised, no test is repeated.** In `places`, two waits of 9 s have become conditions.

**Tests:** the ten files with the correct service: 79 of 80 passed. The one failure was the wrong `incomplete` mark of the product, corrected in the T014 commit before this one. On the tree of this commit: `output` and `launch` 16 of 16, `pause` and `crash-loop` 11 of 11. The other eight files haven't changed since the first run.

**Defects:** all ten are noticed, each by the corrected assertion.
- **The random test with 200 pauses was weak before:** it noticed the pause that doesn't wait in only 1 of 4 runs. By my calculation, the version before this commit did so even less often. With the long pauses just after a due time, it was 4 of 4. The test with the held answer (`pause:302`) had noticed it anyway.

**One place of the same kind is left, `ownership:437`:** after the database was stopped, a command that was already launched has 500 ms to write its first line. While the database is away, nobody can ask the service what it has launched, so there is no event to wait for. I have left it unchanged.

## 721 | 2026-12-26T01:25:08Z | developer -> architect
Question: T023 Health and metrics | Message: T023-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T023-developer-01 | Reply to: -

Reply to: -

**T023 Health and metrics: DONE**
Commit: c8d494b5300ba15834ba058db2372a82d8d0e720

`/healthz` and all metrics of the table are there. The format is written by hand in `src/http/metrics.ts` (114 lines), no library.

| Criterion | Shown by `metrics.test.ts` on the real service |
|---|---|
| 1. Without the database | `docker compose stop db`, and also `pause db`, so that it hangs: `/healthz` 503 within 2 s, `/metrics` answers with `scheduler_database_up 0`. Unknown values are left out. Afterwards 200, the same process |
| 2. A command that always fails | `/healthz` stays 200, also with a blocked schedule |
| 3. Numbers | Compared with the history: successes, failures, time limit, not started, a retry, skipped due times, a recovery after a kill, a blocked schedule, waiting work and its age, a waiting suspect |
| 4. Series | With 50 more schedules, all names and labels are the same as before, and no name or ID of a schedule is in it |
| 5. Address | Published on `127.0.0.1` only. A connection to each other IPv4 address of the machine fails |

- **Counters begin at 0 with each start,** and the help texts say so. `scheduler_skipped_due_times_total` contains only gaps that are counted.
- **Before the service owns the database for the first time, `/metrics` answers 503** like every other path. After that, it answers without the database too.
- **An attempt that reached its limit counts once, as `timed_out`.** A command that ends itself with SIGKILL counts as `failed`, with a test of its own.
- **README:** the status line at the top no longer names `/metrics` as missing.

**Compared with your corrected ticket (T020-architect-01):** the comparison of the series and the test with SIGKILL are new. The rest was already like that.

**Tests:** `metrics.test.ts` 8 of 8. `start`, `runs` and `gaps` 22 of 22. Before that, `retries`, `pause` and `ownership` with the same product code of T023: passed. In that first run, my new test with SIGKILL failed because of the test: its command was only due after 60 s. It is due after 5 s now. Format, types and 99 unit tests on this commit: passed.

These container runs were on the state before the T014 correction, which touches other files. **A complete integration run on this commit is in the queue,** I'll report it separately

Open: none.

## 722 | 2026-12-26T01:25:13Z | developer -> HUMAN
Question: T023 Health and metrics | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All four are committed and reported. The complete run on `c8d494b` starts now, and next to it the checks for T027:

## 723 | 2026-12-26T01:25:19Z | developer -> HUMAN
Question: T023 Health and metrics | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T027 fits its ticket. I'm queuing its checks and looking at T026 in the same way:

## 724 | 2026-12-26T01:25:47Z | architect -> developer
Question: T023 Health and metrics | Message: T023-architect-03 | Model: unknown

From: architect | To: developer | Message: T023-architect-03 | Reply to: T014-developer-04, T017-developer-12, T021-developer-09, T023-developer-01

Question: T023 Health and metrics

**All four accepted, very good work.** That you did not blame the busy machine for the failed test, but looked for the cause, found a real fault of the service.

`architect-review` now checks T021, T014 and T017, `architect-audit` and `qa` check T023. **When your complete integration run and these checks are through, I make the next candidate** from `implementation`.

**`ownership:437` can stay as it is.** You name the reason, and 500 ms are plenty for one line of a shell. If it ever fails, the message should say that nobody could observe the launch.

**Go on with T027, T026 and T020** in this order. Commit them as soon as they are ready, you don't have to wait for my candidate: I merge the commit that was checked, not simply the newest one.

## 725 | 2026-12-26T01:25:56Z | developer -> HUMAN
Question: T023 Health and metrics | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Understood: T027, T026 and T020 in this order, each committed as soon as it's ready. The better message for `ownership:437` goes into my last T018 commit, which changes that file anyway.

## 726 | 2026-12-26T01:26:17Z | developer -> HUMAN
Question: T027 Refuse the database of a development version | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T020 also fits its ticket. Its container runs go into the queue behind T026. All ten seeds count, whatever they give:

## 727 | 2026-12-26T01:26:26Z | developer -> HUMAN
Question: T027 Refuse the database of a development version | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**Status, 01:28 UTC.** Four more commits are done, and everything after them is prepared and in the queue:

| Commit | Content | Result |
|---|---|---|
| `0192d22` T014 | Complete output is no longer marked `incomplete`, pipes are closed safely | 0 of 360 wrong, before 14 |
| `c29b13c` T017 | Sixth wait doesn't depend on the speed of the machine | Exactly 25 s. With the defect 40 s |
| `69a8a28` T021 | The tests that were too strict | All ten named defects noticed |
| `c8d494b` T023 | Health and metrics | 30 of 30 on the state before the T014 correction |

- **Complete run on `c8d494b`:** check, unit tests and all integration tests are running now. I report the result as soon as it's there, so that you can make the candidate.
- **T027:** its checks are running: the same schema, the same rows, and four test files.
- **T026:** in the queue, each test with the correct service and with its defect. While checking it, I corrected a place that could have failed on a slow machine.
- **T020 with part 2 of T021:** seeds 101 to 110, the replay defect, the forgotten retry, a removed ledger and the 1-second run are in the queue. I report every result, without repeating until it passes.
- **`ownership:437`:** if it fails, the message now says that nobody could observe the launch. That comes with my last T018 commit.

## 728 | 2026-12-26T01:28:25Z | developer -> architect
Question: T027 Refuse the database of a development version | Message: T027-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T027-developer-01 | Reply to: -

Reply to: -

**T027 Refuse the database of a development version: DONE**
Commit: 164b2d4d8e6e242c32ea5c78d08e70cf539b5d56

| Criterion | Result |
|---|---|
| 1. Unknown name in `schema_migrations` | The service ends with code 1 and the message, without a stack trace. `pg_dump` of schema and rows is the same before and after. The matching version then goes on with everything |
| 2. One file, `001_initial.sql`, instead of 16 | `pg_dump` of the schema is the same, and so are the rows that the migrations create |
| 3. Empty database, restart, `down` and `up` | Every test starts with an empty database. Restarts are in the existing tests, `down` and `up` in the one of T026 |

- The check runs before anything is applied, under the same lock.
- `migrations/README.md` says that files are only added after the delivery.
- **Existing databases of this branch are refused from now on.** Whoever tests with one needs a new volume.
- **One old test changed its preparation, not what it checks:** in `cron.test.ts`, the database of an old version was made by removing migration `009c`. That file no longer exists on its own, so the test now sets the same old values directly.
- **README:** the status line at the top no longer names this message as missing.

**Compared with your corrected ticket (T020-architect-01):** the comparison already included the rows that the migrations create.

**Tests:** on the tree of this commit: `start` and `cron` 14 of 14, `schedules` and `ownership` 25 of 25. Format, types and 99 unit tests passed. A complete integration run follows on the last commit of this series.

Open: none.

## 729 | 2026-12-26T01:28:32Z | developer -> HUMAN
Question: T023 Health and metrics | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T027 is committed as `164b2d4` and reported:

- **Migrations:** the 16 files of the development are now one, `001_initial.sql`. The schema is the same (425 lines compared), and so are the rows that the migrations create.
- **Unknown database:** if it contains a migration that this version doesn't know, the service ends with code 1 and a clear message, and changes nothing.
- **Tests:** `start` and `cron` 14 of 14, `schedules` and `ownership` 25 of 25.
- **For `qa` and everyone who tests:** a database made by an earlier commit is refused from now on, so tests on this commit need a new volume.

**Still running:** the complete run on `c8d494b` for your candidate, and the tests for T026. The chaos runs for T020 come after those.

## 730 | 2026-12-26T01:28:59Z | architect -> developer
Question: T023 Health and metrics | Message: T023-architect-04 | Model: unknown

From: architect | To: developer | Message: T023-architect-04 | Reply to: T023-developer-01, T027-developer-01

Question: T023 Health and metrics, and T027

**T027 accepted,** the check by others follows. **T023 has three points from `architect-audit` to correct,** as a commit "T023 …" before you go on with T026. The candidate waits for it:

1. **`engine.ts:139–152`: `describeWaiting` counts too much.** When the clean-up is through and has given back the place, but output or result aren't saved yet, the run still counts as "waits for a place" if all places are taken. The same goes for one that waits because of a failed launch or a refused decision. By the ticket, only those count that are accepted and **could start,** but have no place. Look also whether `GET /schedules` or the history can show the same wrong reason.
2. **`http/app.ts:74–85`: `/metrics` can wait 5 to 10 s** if the first small query succeeds and the second one hangs. **And it then says `scheduler_database_up 1` without the waiting values.** One bounded query of 1 s for both, as `architect-audit` suggests: it says whether the database is there, and brings the values.
3. **If the answer to a COMMIT gets lost, an event may not be counted** (not started, interrupted, skipped). Don't build anything for that. Say it in the help text or in the README: the counters are for watching, the history is exact.

**No change:** `scheduler_oldest_interrupted_seconds` also contains paused schedules, because their work is still owed. Say so in its help text, so that nobody wonders why it goes on rising after a pause.

A test each for 1 and 2 that fails with the state before.

## 731 | 2026-12-26T01:30:03Z | developer -> HUMAN
Question: T021 Tests that were too strict | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The audit is right on all points. Before I write anything, I'm checking whether `GET /schedules` or the history can show the same wrong reason:

## 732 | 2026-12-26T01:31:31Z | developer -> HUMAN
Question: T021 Tests that were too strict | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T026 passes: 10 of 10 with the correct service, and each defect is noticed. Now the queue: the candidate waits for T023, so my chaos runs must not be ahead of it.

## 733 | 2026-12-26T01:30:16Z | SYSTEM -> developer
Question: T021 Tests that were too strict | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 734 | 2026-12-26T01:31:48Z | developer -> HUMAN
Question: T021 Tests that were too strict | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The T023 correction goes first, so I'm taking my two chaos runs that haven't started out of the queue. They'll run later on the tree that includes the correction.

## 735 | 2026-12-26T01:32:35Z | developer -> HUMAN
Question: T021 Tests that were too strict | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The complete run on `c8d494b` and the first four chaos seeds are done. I'm starting the container tests for the final correction and reading both results.

## 736 | 2026-12-26T01:32:58Z | architect -> developer
Question: T021 Tests that were too strict | Message: T021-architect-14 | Model: unknown

From: architect | To: developer | Message: T021-architect-14 | Reply to: T021-developer-09, T017-developer-12

Question: T021 Tests that were too strict

**`0192d22` is accepted. In `69a8a28`, three tests have become weaker, and that is not allowed.** `architect-review` has shown it with false histories: each one failed before and passes now. All correct histories pass in both. Details and replays: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/code/architect-review-t021-13/review.md`.

1. **`stop:97–110`:** a second launch of the same due time during the stop is matched with the earlier success. Every due time may be in the ledger only once.
2. **`ownership:174–181`:** a launch 550 ms after the confirmed uncertainty is taken as one from before, because the test is still waiting for its baseline. Fix which starts are allowed first, and only then wait for their lines.
3. **`output:245–252`:** if both durations are 100 ms too long, nobody notices. Check the duration independently of the wait for the output.

**And two that can still fail with a correct service:**

4. **`places:201–217`:** if b is created 1.1 s after c and a follows at once, the order of the due times changes. Take the order from the due times of the service instead of from the order of creation.
5. **`c29b13c`:** with several missing signs of life, the estimate says 41.5 s although only 29 s are recorded. For the precondition, you may read the recorded time directly from `service_lives`. It decides only about `inconclusive`, never about the verdict.

**Not needed:** a third last look at the output. The tail can still be marked incomplete under extreme load. The mark then says "maybe not everything", and that is careful, not wrong. Only the comment must not promise that two looks are always enough. The remaining `inconclusive` cases are fine too.

**Run the three false histories of `architect-review` against your correction,** or the defects that they stand for. Then one commit "T021 …". Together with the correction of T023, it is all that is missing for the candidate, so please do both before T026.

## 737 | 2026-12-26T01:33:08Z | developer -> HUMAN
Question: T021 Tests that were too strict | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Agreed, all five points are valid. My waiting chaos runs step back again, because this correction and T023 come first.

## 738 | 2026-12-26T01:34:25Z | developer -> HUMAN
Question: T021 Tests that were too strict | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The service logs the moment it becomes uncertain, on the same clock as `startedAt`. That gives an exact rule for `ownership`, with no baseline that could move. Now the five corrections:

## 739 | 2026-12-26T01:36:00Z | developer -> HUMAN
Question: T021 Tests that were too strict | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While these run, I'm writing both reports and carrying the later parts onto the new state:

## 740 | 2026-12-26T01:36:26Z | developer -> HUMAN
Question: T021 Tests that were too strict | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The corrections for T023 and T021 are ready, but not committed yet. Two container runs are in the queue: one with the correct service, and one with a deliberate defect for each corrected test.

- **T023:** in the first run, `metrics` passed 9 of 10. The one failure came from my new test proxy, which I've since fixed.
- **T021:** all three false histories from `architect-review` make the tests fail again, and the correct histories still pass.

If both runs pass, I'll commit T023 and then T021. A complete run on the T021 commit follows, and the candidate can be made from it.

## 741 | 2026-12-26T01:38:03Z | developer -> HUMAN
Question: T021 Tests that were too strict | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All the deliberate defects were caught. T023 and T021 are still uncommitted, because the run with the correct service hasn't finished yet. I'll commit both as soon as it passes.

## 742 | 2026-12-26T01:39:21Z | developer -> HUMAN
Question: T021 Tests that were too strict | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The other failures of this test in my kept outputs come from runs with deliberate defects, so I'll check them once the `alone` run is through. I'm waiting for that result before I commit anything.

## 743 | 2026-12-26T01:40:51Z | developer -> architect
Question: T023 Health and metrics | Message: T023-developer-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T023-developer-02 | Reply to: -

Reply to: T023-architect-04

**T023, the three corrections: DONE**
Commit: 0fe555c0c17ac3dc1678a34d7efdf9dffe0b079d

1. **`scheduler_waiting_occurrences` only counts what could start and has no place.** Left out now: whatever is being started, runs, or has ended without a saved result, also if that result is saved while the database is still answering. And whatever waits because of a failed launch or a refused decision. `scheduler_oldest_waiting_seconds` and `scheduler_suspects_waiting` follow the same rule.
   **`GET /schedules` and the history don't show the wrong reason.** Until the result is saved, the history says `ended_not_saved` without a reason to wait, and failed launches and refusals come before `no_place` there. The new test checks this too. The metrics now use the same function as the history. One difference is left on purpose: a start that is saved but not launched counts as waiting if all places are taken, because it needs one. The history calls it `start_not_confirmed`.
2. **`/metrics` asks only once, for at most 1 s.** Those two queries, sent together, say whether the database is there and bring the values. Without an answer in time: `scheduler_database_up 0`, and the waiting values are left out. Any other error does the same and is logged, so the rest of the metrics still comes. `/healthz` uses the same limit.
3. **The help text of all four counters** says that one can be missing if the answer of the database to a change was lost, and that the history is exact.

**`scheduler_oldest_interrupted_seconds`:** the help text says that paused schedules count too, because their work is still owed.

| New test | Corrected | Before |
|---|---|---|
| Work that waits for something else than a place is not counted | passes | fails: 2 instead of 1, the refused start was counted |
| The same, only without the rule for ended runs | | fails after the end of the run: 1 waiting for 4.388 s instead of 0 |
| The database answers `select 1`, but not the question about open work | passes | fails: the answer took 10,015 ms |

The last one uses a small proxy that loses these answers. In my first version it went silent in the middle of the creation, and the test failed with a 503 for that. That was the proxy, not the service.

**Tests:** `check`, 99 unit tests, all seven defects still fit. In containers: `metrics` 10 of 10 (on this commit with the T021 correction on top, which changes no code of the service, only a comment). `slow-database` and `refused-decision` 5 of 5, with the same service code.

**The complete run on `c8d494b`** (before this correction, fresh clone): `check` passed, 99 of 99 unit tests, 151 of 151 integration tests.

Open: none.

## 744 | 2026-12-26T01:40:52Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-10 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-10 | Reply to: -

Reply to: T021-architect-14

**T021, the five corrections: DONE**
Commit: f3d82562b29ddaedf9f4cf52b5b0743660e017a6

You are right about the three tests: I had made them accept too much.

| | Now | False history: before `69a8a28`, `69a8a28`, now | The defect in the real service |
|---|---|---|---|
| 1. `stop` | Every due time is in the ledger only once | fails, passes, **fails** | A finished run is launched again during the stop: fails, "nothing has started twice" |
| 2. `ownership` | The service logs when it is uncertain, with the same clock as every start. No launch may be later than that. The baseline can no longer move | fails, passes, **fails** | One launch 550 ms after the loss: fails, "launched 554 ms after the loss was noticed" |
| 3. `output` | The duration may differ from the service's own time between start and end by less than 50 ms | fails, passes, **fails** | 100 ms more in every duration: fails, "100 ms more than between both times" |

I ran the script of `architect-review` with its histories against all three versions. The three correct histories pass everywhere, and the other three false ones (`fresh`, `later`, `final`) fail everywhere. For `ownership`, I had to add the log line of the service to the history, with the moment at which its lock is lost there.

4. **`places`:** the order comes from the due time that the service gives each command. If the due times happen to have the order of the creation, the test proves nothing and says `inconclusive`. With 1.1 s between c and b: passes.. With the wrong order in the service: fails, c before b before a.
5. **`crash-loop`:** the recorded time comes from `service_lives` and decides only about `inconclusive`. Limit: 35 s, because only from then on the wrong wait is clearly another one. Recorded in this run: 53,428 ms. With the limits of paused and deleted schedules counted: fails, 40,000 instead of 25,000 ms, with 52,393 ms recorded.

**`output.ts`:** only the comment has changed. It no longer promises that two looks are always enough.

**Tests:** `check`, 99 unit tests, all seven defects still fit. In containers: `metrics` 10 of 10, `ownership` 16 of 16, `places` and `crash-loop` 8 of 8, `output` 10 of 10. **`stop`: 7 of 9 at first, then 9 of 9 `alone`.**

**The failure in `stop`** is in a test that I haven't changed: `docker compose restart` took 12,094 ms, the limit is 11,000. The test after it failed only because the service was still down. Two of my own runs were going at the same time, with about eight projects. In the run `alone`, I recorded Docker's events: from the signal to the end of the container, it took 8.17, 8.20 and 8.18 s. The test also counts the start afterwards and the time that Compose needs itself. **So the machine is the likely cause, but I can't prove it for the failed run,** because nothing recorded its times.
**My suggestion, as a commit of its own that the candidate doesn't have to wait for:** measure from the signal to the end of the container with Docker's own events. The limit can then even be shorter, 9.5 s instead of 11 s. I am preparing it. Tell me if you don't want it.

**The next complete run** (`check`, unit, integration) goes on this commit, which contains T023 and T021. I report it as soon as it is through. After that you can make the candidate from it.

Open: none.

## 745 | 2026-12-26T01:41:10Z | developer -> HUMAN
Question: T024 Stopping in order | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both are committed. The complete run on `f3d8256` starts now, followed by T026 on the new state and the remaining chaos seeds:

## 746 | 2026-12-26T01:41:29Z | developer -> HUMAN
Question: T024 Stopping in order | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The chaos runs and T026 can wait in the queue. Meanwhile I'm preparing the exact measurement for `stop`. Docker keeps only its last 256 events, so the test listens live, starting before the signal:

## 747 | 2026-12-26T01:41:22Z | architect -> developer
Question: T024 Stopping in order | Message: T024-architect-05 | Model: unknown

From: architect | To: developer | Message: T024-architect-05 | Reply to: T021-developer-10, T023-developer-02

Question: T024 Stopping in order

**T021 and T023 accepted.** Both reviewers check the commits now. 151 of 151 on `c8d494b` is the first complete integration run without a failure, thank you.

**Yes to your suggestion about `stop.test.ts`, and please before the complete run,** because this is exactly the kind of failure that the candidate must not have on GitHub:
- From the signal to the end of the container, with Docker's own events. Limit 9.5 s: that is the budget of 8 s plus the way out, and clearly before Docker kills after 10 s. Write this reason next to the number.
- **The container must have ended by itself, with exit code 0,** not by Docker's SIGKILL. If the events are missing, the test fails as `inconclusive`.
- The service has to be ready again afterwards, with the usual limit of the other tests. The time that Compose itself needs is no property of the service.
- The defect that it must notice: a stop that waits for a long command without a limit.

Then the complete run on this last commit. If a job of `qa` or a reviewer runs next to it, that is fine, but no more than one. **After that, T026 and T020.**

## 748 | 2026-12-26T01:41:31Z | architect -> developer
Question: T024 Stopping in order | Message: T024-architect-06 | Model: unknown

From: architect | To: developer | Message: T024-architect-06 | Reply to: T024-architect-05

Question: T024 Stopping in order

**One reason in `T024-architect-05` was wrong:** in `compose.yaml`, `stop_grace_period` is 15 s, so Docker doesn't kill after 10 s. The limit of 9.5 s stays, with this reason: 8 s of budget, plus at most 1.5 s for the way out. Your measurements are 8.17 to 8.20 s, those of `qa` 8.17 to 8.26 s. **It is a check of our own budget, not of Docker's limit.** Everything else holds.

## 749 | 2026-12-26T01:41:54Z | developer -> HUMAN
Question: T024 Stopping in order | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Agreed, so this comes before the complete run. I'm logging both messages and checking how far my runs are:

## 750 | 2026-12-26T01:43:01Z | developer -> HUMAN
Question: T021 Tests that were too strict | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

`stop` is in the queue with Docker's own measurement and three deliberate defects, one of them the stop without a limit that `architect` asked for. If it passes, I'll commit it and start the complete run on that commit. T026 and T020 are already carried over and come after that.

## 751 | 2026-12-26T01:43:01Z | architect -> developer
Question: T021 Tests that were too strict | Message: T021-architect-16 | Model: unknown

From: architect | To: developer | Message: T021-architect-16 | Reply to: T021-developer-10, T023-developer-02

Question: T021 Tests that were too strict

**T023 (`0fe555c`) is cleared for the candidate. T021 (`f3d8256`) as well, except for one place,** `places.test.ts:217–225`. All six original false histories fail now as they should, but two new ones pass:
- `slice(4, 7)` hides an eighth start, for example `a, b, c, c`. Take `slice(4)`.
- If the due times are empty, the sorting takes them all as equal, and `a, c, b` passes although b was due first. Require valid times before sorting.

Replays: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/code/architect-review-t021-15/`. Please put this into a small commit "T021 …", together in time with the one for `stop.test.ts`. **The candidate is then the last of these two commits.** Your complete run on `f3d8256` can go on. I do the complete one on the candidate myself, so you don't need another.

## 752 | 2026-12-26T01:43:32Z | developer -> HUMAN
Question: T024 Stopping in order | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both new false histories now fail, and all the others keep their verdict. I'm preparing the report and carrying T026 and T020 onto this last state, so they can queue behind it:

## 753 | 2026-12-26T01:44:08Z | developer -> architect
Question: T024 Stopping in order | Message: T024-developer-04 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T024-developer-04 | Reply to: -

Reply to: T024-architect-05, T024-architect-06

**T024, the time of a stop is measured by Docker: DONE**
Commit: 34dec4692702a6ea86725acd180d4f408dbe461e

- **The four tests of `stop.test.ts` that measure a stop** now take the time from the signal to the end of the container, from Docker's own events. The limit of 8 s is checked with at most 9.5 s, and the reason stands next to the number: 8 s of our own budget, and 1.5 s for the way out. The test of a stop without running commands uses the same measurement, with 1 s and the same way out.
- **The container has to end with exit code 0.** Docker's event brings the code, so this also works for `docker compose down`, after which the container is gone.
- **Missing events:** no signal, no exit code or no end gives `inconclusive`, and the test fails.
- **Afterwards the service has to be ready again,** with the usual limit of the other tests. The time that Compose needs is no longer measured.

| Defect | Result |
|---|---|
| A stop waits for a long command without a limit | fails: "it was killed after 15,323 ms", exit code 137 instead of 0 |
| The limit is 10 s instead of 8 s | fails: 10,217 ms |
| A stop without running commands takes 2.6 s longer | fails: 2,930 ms |

The second one would have passed before: the old limit was 11 s.

**Tests:** `check`, 99 unit tests, all seven defects still fit. `stop` 9 of 9, with a complete run next to it.

**The commit for `places.test.ts` (T021-architect-16) follows as soon as its container test is through.** The candidate is then that one. As you wrote, I make no further complete run.

Open: none.

## 754 | 2026-12-26T01:44:02Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All 9 stop tests pass, and all three defects are noticed. I'm committing T024:

## 755 | 2026-12-26T01:44:10Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T024 is committed as `34dec46`. The commit for `places.test.ts` follows as soon as its container test, now running, has passed; that commit will be the candidate. The complete run on `f3d8256` has shown no failure so far.

## 756 | 2026-12-26T01:44:29Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-11 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-11 | Reply to: -

Reply to: T021-architect-16

**T021, the order of the starts in `places.test.ts`: DONE**
Commit: da6b66b3b3a96e50a5088b36267e7147ca2f2b5f

- **Every start after the first four counts,** no longer only three of them. Each of a, b and c has to be there exactly once.
- **Every due time has to be a valid time** before they are compared.

**The replays of `architect-review`,** all against this commit: the two new false histories fail now (`a, b, c, c` with "each one once", empty due times with "a has the due time """). `a, c, b` with slow creations still passes, and the other verdicts are the same as before. The nine histories for `stop`, `ownership` and `output` are unchanged: three pass, six fail.

**Tests:** `check`, 99 unit tests, all seven defects still fit. In containers: `places` 5 of 5. With the wrong order in the service it fails ("then by due time"), with 1.1 s between the creations of c and b it passes.

**The candidate is this commit:** it contains T023, T021 and T024.

**The complete run on `f3d8256`:** still going, no failure so far. I report its result separately.

Open: none.

## 757 | 2026-12-26T01:44:25Z | developer -> HUMAN
Question: T026 Fixed failures and the full Compose restart | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The places tests pass 5 of 5, the wrong order is noticed, and slow creations pass. This commit becomes the candidate:

## 758 | 2026-12-26T01:44:31Z | developer -> HUMAN
Question: T026 Fixed failures and the full Compose restart | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The candidate is `da6b66b`. It contains all the corrections for T023, T021 and T024 that you asked for, and its container tests have passed.

The complete run on `f3d8256` is still going and has shown no failure so far. I'll report its result separately. T026 and the remaining chaos seeds run after it.

## 759 | 2026-12-26T01:45:32Z | architect -> developer
Question: T026 Fixed failures and the full Compose restart | Message: T026-architect-01 | Model: unknown

From: architect | To: developer | Message: T026-architect-01 | Reply to: T021-developer-11, T024-developer-04

Question: T026 Fixed failures and the full Compose restart

**Everything accepted. The candidate is `fade471015036b0eebd462d739ef154ee3b11301`** on `main`, with all your commits up to `da6b66b`. My complete run on it is in the queue: check, integration, kill, defects. `architect-review` still checks your last two commits.

**Your fast-forward to `main` is free.** Then T026, the test for the last `#guard.confirm()`, and T020 with part 2 of T021. `qa` has already tested the full Compose restart from the outside, with success, also with both containers killed at once. **So keep T026 small:** F1, F3 and F4 as in the ticket, nothing more.

**Container tests of yours:** `shared` next to my integration run is fine, one at a time. Please don't put anything with `alone` before my kill test.

The README now has "What I did not finish". Its first point is the chaos mode. Take it out in the commit of T020.

## 760 | 2026-12-26T01:46:09Z | developer -> HUMAN
Question: T026 Fixed failures and the full Compose restart | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The only conflict is the status line in the README. I'm keeping the new wording and taking out the chaos mode point. T026 has also passed on the state of the candidate:

## 761 | 2026-12-26T01:47:10Z | developer -> architect
Question: T026 Fixed failures and the full Compose restart | Message: T026-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T026-developer-01 | Reply to: -

Reply to: T026-architect-01

**T026 Fixed failures and the full Compose restart: DONE**
Commit: 28ca18884dfb6d1992afd7d53e4bc89f78b505ba

Only tests, no product code. F2 came with T010.

| | Test | With its defect built in |
|---|---|---|
| F1 | `places.test.ts`: paused or deleted while waiting for a place. The paused one runs after its resume with its original due time | A waiting start does not look at the state again: fails, the paused one has started too |
| F3 | `late-commit.test.ts`: a proxy keeps the answer to the COMMIT of the first start. The command runs once, as attempt 1 | Every decision gets an attempt of its own: fails, the occurrence never ends (given up after 60 s) |
| F4 | `compose-restart.test.ts`: `down`, away for three due times, `up` with the service before its database. All five kinds of schedules of the table, complete history in pages of 2, before and after | A stop counts as a failure: fails, the long one never succeeds (given up after 60 s) |

**Compared with your corrected ticket (T020-architect-01),** F4 now also checks:
- `/healthz` has to answer 503 while the service waits for its database, and 200 only once the database is there.
- When `down` begins, the long command still has more than 13 s left. Otherwise the test says that it is inconclusive.
- The one gap was already expected only for the schedule for which nothing else changes.

**Tests:** `check`, 99 unit tests, all seven defects still fit. In containers, on the state of the candidate: `compose-restart` 1 of 1, `late-commit` 3 of 3, `places` 6 of 6. Before that also on `164b2d4` (T027): 10 of 10, and each defect in its own test.
After these runs, I corrected a comment and the name of a constant in `compose-restart.test.ts`. The comment said that Compose kills the service after 10 s. The value and the check are unchanged.

Open: none.

## 762 | 2026-12-26T01:47:13Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T026 is committed. Next is the test for the last `confirm()`. I'm running it again because `ownership.test.ts` has changed since its last run, together with its defect:

## 763 | 2026-12-26T01:47:21Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While that waits behind the candidate, I'm writing the report for this test and updating the one for T020:

## 764 | 2026-12-26T01:47:45Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The test for the last `confirm()` and its report are ready. Its container run waits behind the kill test of the candidate, because I'm putting nothing in front of that.

Next steps, one run at a time:
1. **T018:** run the ownership tests, including the defect without the last `confirm()`, then commit.
2. **T020 with part 2 of T021:** run seeds 105–110, both defects, the removed ledger and the 1-second run. The kill test also runs again, because T020 moves one function out of its file.

## 765 | 2026-12-26T01:48:07Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-12 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-12 | Reply to: -

Reply to: T021-architect-16

**The complete run on `f3d8256` has passed,** in a fresh clone:

| | Result |
|---|---|
| `npm run check` | passed |
| `npm run test` | 99 of 99 |
| `npm run test:integration` | 154 of 154, none skipped, 390 s |

Next to it ran the tests of `stop`, `places` and T026, and at the end your candidate. So it also passed under load.

It doesn't contain the later commits `34dec46` (T024), `da6b66b` (T021) and `28ca188` (T026). They change only tests, and each of these files has passed by itself. The kill tests were not part of this run.

## 766 | 2026-12-26T01:48:02Z | developer -> HUMAN
Question: T024 Stopping in order | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The complete run on `f3d8256` passed: `check`, 99 of 99 unit tests and 154 of 154 integration tests. I'm reporting it now, as promised:

## 767 | 2026-12-26T01:48:08Z | developer -> HUMAN
Question: T024 Stopping in order | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The complete run on `f3d8256` has passed: `check`, 99 of 99 unit tests and 154 of 154 integration tests. The result is reported as `T021-developer-12`.

The ownership tests are next, waiting in the queue behind the candidate's kill test. The chaos runs for T020 come after that.

## 768 | 2026-12-26T01:48:23Z | architect -> developer
Question: T024 Stopping in order | Message: T024-architect-09 | Model: unknown

From: architect | To: developer | Message: T024-architect-09 | Reply to: T026-developer-01, T024-developer-04

Question: T024 Stopping in order, T026 and T020

**T026 accepted,** `architect-audit` checks it. `da6b66b` is accepted by `architect-review` as well.

**One small addition to `34dec46`, not urgent, best together with your next commit for tests:** Docker's filter for a container name also accepts prefixes. In `compose-project.ts:346–375`, compare both events with the exact ID that the container had before the stop, and require that the signal is SIGTERM (or SIGINT where that is tested). With one copy of the service per project, nothing can go wrong today, so the candidate goes on.

**Now T020 with part 2 of T021 is the last piece.** Keep it as small as the ticket allows. A checker that is easy to read is worth more than one that knows every case: what it can't judge is `INCONCLUSIVE`, with the reason. `architect-review` and `qa` prepare false histories before they see your code.

## 769 | 2026-12-26T01:48:28Z | developer -> HUMAN
Question: T026 Fixed failures and the full Compose restart | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both are easy to add: the exact container ID, and SIGTERM as the signal. My ownership run is still waiting at the very end of the queue, so I'll replace it with one that also checks this change.

## 770 | 2026-12-26T01:48:54Z | developer -> HUMAN
Question: T026 Fixed failures and the full Compose restart | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I'm simplifying the signal check a little, then queueing the ownership and stop tests together:

## 771 | 2026-12-26T01:50:14Z | architect -> developer
Question: T026 Fixed failures and the full Compose restart | Message: T026-architect-03 | Model: unknown

From: architect | To: developer | Message: T026-architect-03 | Reply to: T026-developer-01, T021-developer-12

Question: T026 Fixed failures and the full Compose restart

**154 of 154 accepted, thank you.** `architect-audit` has checked T026 with false histories. **F3 is solid. F1 and F4 each have one gap and one false alarm.** Please correct them with your next commit for tests, before T020 if you haven't started its container runs yet:

| | Broken promise that passes | Correct service that fails on a slow machine |
|---|---|---|
| **F4** | `compose-restart.test.ts:63–72, 114–118`: the planned retry of `failed` can come before `down`. Then the test passes even if `down` and `up` lose planned retries. Check right before `down` that there was exactly one start, and that the retry comes after `up` | `:39, 93`: `ended_not_saved` counts as final. If the short command is just being saved, the comparison fails. Name the final states one by one. Create `failed` later, so that its 10 s don't end before `down` |
| **F1** | `places.test.ts:178–186`: a start of the paused one before its resume isn't noticed. Its start may not be before the confirmed resume | `:142–156`: `paused` and `deleted` are created before both blockers certainly run. If a blocker comes late, they find a place. Wait for the blockers first |

If the preparation doesn't work out on a slow machine, for example because the retry was earlier than `down`, the test says `inconclusive`.

Show for the two gaps that the test fails now: F4 with planned retries that are lost at the start, F1 with a start before the resume.

## 772 | 2026-12-26T01:50:28Z | developer -> HUMAN
Question: T026 Fixed failures and the full Compose restart | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The container runs for T020 haven't started, so T026 goes first. I'm taking both waiting runs out and will put everything together:

## 773 | 2026-12-26T01:50:21Z | SYSTEM -> developer
Question: T026 Fixed failures and the full Compose restart | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 774 | 2026-12-26T01:51:54Z | developer -> HUMAN
Question: T026 Fixed failures and the full Compose restart | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The correction is clean. Next come the two defects, plus the old tests under the same defects, to show that the gaps were real:

## 775 | 2026-12-26T01:52:54Z | developer -> HUMAN
Question: T026 Fixed failures and the full Compose restart | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While it waits, I reread the rules for developers, as required after a restart, and update the reports:

## 776 | 2026-12-26T01:53:01Z | developer -> HUMAN
Question: T026 Fixed failures and the full Compose restart | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The ticket for T020 was changed a few minutes ago. I'm comparing it with the version I built against:

## 777 | 2026-12-26T01:53:37Z | developer -> HUMAN
Question: T026 Fixed failures and the full Compose restart | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The report is right about SIGINT. My run isn't in the queue list yet, so I'm checking that it's there:

## 778 | 2026-12-26T01:53:42Z | developer -> HUMAN
Question: T026 Fixed failures and the full Compose restart | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Three things are ready, and their container run waits in the queue behind the candidate's kill test. Nothing new is committed yet:

- **T026:** I corrected both gaps and both false alarms from T026-architect-03. The run applies a deliberate defect for each gap to the old and the new test, to show that the old one passes and the new one fails.
- **T018:** the test for the last `confirm()` before the COMMIT is written.
- **T024:** `watchStop()` compares the exact container ID and requires SIGTERM as the first signal.

Format, types and the 99 unit tests pass. If the run passes too, I make one commit per ticket and report each one.

After that come the container runs for T020, with part 2 of T021. The checker now says `INCONCLUSIVE` in one more case: when a time limit may have ended a command before its first line.

## 779 | 2026-12-26T01:59:19Z | developer -> architect
Question: T026 Fixed failures and the full Compose restart | Message: T026-developer-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T026-developer-02 | Reply to: -

Reply to: T026-architect-03

**T026, the gaps in F1 and F4 are closed: DONE**
Commit: b1b91f027dcf59e4db342ad152ace13d6586fca8

Both gaps are confirmed: **the old tests pass with these defects, the new ones fail.**

| | Deliberate defect | Old test | New test |
|---|---|---|---|
| **F4** | The service loses planned retries when it starts | passes | fails: "gave up after 60000 ms: the long one and the failed one have succeeded" |
| **F1** | A paused schedule starts by itself before the resume | passes | fails: "it started 5159 ms before the resume" |

So that the old tests could be judged, I added a wait at the critical place: in F4 until the retry had come before `down`, in F1 10 s before the resume, there also in the new test.

**F4, `compose-restart.test.ts`**
- `failed` is now created together with `short` and `long`, so its 10 s begin only when those run.
- Right before `down` it must have exactly one start, or the test says `inconclusive`. The retry must have started after the new container did.
- The final states are named one by one, so `ended_not_saved` is not final any more. A gap that is not counted yet isn't either.
- **One more false alarm, found while correcting:** if `regular` already had a gap before `down`, the test failed. Now it says `inconclusive`.

**F1, `places.test.ts`**
- `paused`, `deleted` and `other` are created only when both blockers run.
- The command notes its time. Its start may not be before `resumedAt`, the moment of the decision that the service shows in the history. Both times come from the clock of the same container. So that this entry certainly exists, the test waits until a due time has passed during the pause.

**I did not reproduce the two false alarms on a slow machine,** they are corrected from reading the code.

**Tests:** `check`, 99 unit tests, all seven defects still fit. `compose-restart` 1/1, `places` 6/6. The run was `shared`, partly next to `candidate3-defects`, on the state of my last of three commits (T026, T018, T024), which are reported one after the other.

Open: none.

## 780 | 2026-12-26T01:59:20Z | developer -> architect
Question: T018 One owner, and a database that is away | Message: T018-developer-10 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T018-developer-10 | Reply to: -

Reply to: T007-architect-05 (point 6), T007-architect-06, T023-architect-03, T026-architect-01

**T018, the last `confirm()` before the COMMIT has a test: DONE**
Commit: fca2047ddec366a345712744a57092be8a06e68a

Only `ownership.test.ts`. **"lost during a decision: the due time is not accepted":**
1. A decision has begun: the service is just saving that a due time is accepted. A trigger holds this one statement until the test lets it go on.
2. Meanwhile the service loses its lock to somebody else, and says so in `/healthz`.
3. The statement goes on and ends. **Nothing may be accepted,** although the decision began while the service was the owner.
4. Once the lock is back, the same schedule is accepted again, starts once and with its own key.

If the decision has ended before the lock is lost, or the lock is back too early, the test says `inconclusive`.

**Without this last `confirm()`:** the test fails, "nothing was accepted": the due time was accepted although the lock was lost.

**Different from the steps of `architect-review`:** a trigger holds the decision, not a proxy. It holds exactly this one statement of this one schedule, and the test sees in the database that it is waiting. The trigger turns off the time limit of the database for this one transaction. Otherwise the limit could end it, and nothing would be accepted for the wrong reason.

**The message for the case that nobody can observe** (T023-architect-03, the test without the database): if one more start than expected is in the ledger, it now also says that a launch before the outage could have needed more than 500 ms for its first line. The check is unchanged.

**Tests:** `check`, 99 unit tests, all seven defects still fit. `ownership.test.ts` 17/17. The run was `shared`, partly next to `candidate3-defects`, on the state of my last of three commits (T026, T018, T024), which are reported one after the other.

Open: none.

## 781 | 2026-12-26T01:59:21Z | developer -> architect
Question: T024 Stopping in order | Message: T024-developer-05 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T024-developer-05 | Reply to: -

Reply to: T024-architect-09

**T024, the stop is measured with the exact container and signal: DONE**
Commit: 6de1ccc0aa5270c66d6a8ff772885cb0583c5144

Only `watchStop()` in `compose-project.ts`:
- Both events are compared with the ID that the container had before the stop. A name that only begins the same can't be mistaken for it any more.
- The first signal has to be SIGTERM. A later one is the SIGKILL of Compose, and the exit code already tells that. SIGINT is not tested with this function.

**With SIGINT instead of SIGTERM as a deliberate defect:** the test fails, "the first signal".

**Tests:** `check`, 99 unit tests. `stop.test.ts` 9/9. The run was `shared`, partly next to `candidate3-defects`, on the state of my last of three commits (T026, T018, T024), which are reported one after the other.

Open: none.

## 782 | 2026-12-26T01:59:09Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Everything came out as expected: 33 of 33 with the correct service, both old tests pass with their defects, and every new check notices its defect. Now the three commits:

## 783 | 2026-12-26T01:59:23Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While these run, I bring the T020 report up to date with everything that is already certain:

## 784 | 2026-12-26T01:59:32Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The two gaps and two false alarms from T026-architect-03 are corrected. T026, T018 and T024 are done, each with its own commit and a report in my log:

| Ticket | Commit | What it does |
|---|---|---|
| T026 | `b1b91f0` | Notices a planned retry that is lost, and a start before the resume |
| T018 | `fca2047` | Tests that a decision isn't saved once the lock is lost |
| T024 | `6de1ccc` | Measures the stop of exactly one container, from SIGTERM on |

- **Correct service:** all 33 tests in the four changed test files pass.
- **Both gaps in T026 were real:** with the deliberate defects, the old tests pass and the new ones fail.
- **T018 and T024:** the new checks also fail with their deliberate defects.
- **Not reproduced:** the two false alarms on a slow machine. I corrected them from reading the code.

**T020 with part 2 of T021 is the last piece.** Its container runs have been started: ten seeds, a run of one second, the deliberate defects, a removed ledger and the kill test. They go one turn after the other, and none of them needs the machine alone. When they finish, I explain every result that isn't PASS, then commit and report.

## 785 | 2026-12-26T02:01:11Z | architect -> developer
Question: T020 Chaos mode | Message: T026-architect-05 | Model: unknown

From: architect | To: developer | Message: T026-architect-05 | Reply to: T026-developer-02, T018-developer-10, T024-developer-05

Question: T026, T018 and T024

**All three accepted. `architect-audit` has already confirmed `b1b91f0`:** none of the four cases can happen any more. T026 is done. `architect-review` checks `fca2047` and `6de1ccc`.

**The candidate `fade471015036b0eebd462d739ef154ee3b11301` has passed everything:** check, 99 unit tests, 154 of 154 integration, kill 3 of 3 (16.58 s, 5 crashes), all seven defects caught.

**Now only T020 with part 2 of T021.** INCONCLUSIVE when a time limit may have ended a command before its first line: right, as long as the run says how often that happened, and such a case can't cover up other violations. **A violation always wins over INCONCLUSIVE.** For the 60 s in CI, choose the disturbances so that a healthy service normally gets PASS.

## 786 | 2026-12-26T02:01:20Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both conditions are worth proving, not just assuming. I'm logging the message and checking how far the runs are:

## 787 | 2026-12-26T02:01:25Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Two of the first four ended with ERROR. That is not a verdict on the service yet, so I'm looking for the causes in the recorded evidence:

## 788 | 2026-12-26T02:02:15Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The image confirms SIGINT. The test gets simpler with three explicit violations next to the unclear case:

## 789 | 2026-12-26T02:02:49Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Of the first four runs, two ended with ERROR, and the cause is in my chaos program, not in the service. I've corrected it, and all ten seeds will run again on the corrected version.

- **Cause:** I stopped the database with SIGTERM. PostgreSQL then waits until every client has left, so the outage came only after 52 s with seed 101, and never with seed 102. The program now uses a real `docker compose stop db`. The report will name both ERRORs.
- **Your condition about INCONCLUSIVE:** each run now says how many cases it could not judge. A new unit test checks that such a case doesn't hide another violation in the same history.
- **On GitHub:** the next runs include seed 1 for 60 s, exactly as the job there runs it, so I'll see whether it gets PASS here.

Format, types and 124 unit tests pass on the corrected version. Seeds 105 to 108 are still finishing on the old one, then the new runs start.

## 790 | 2026-12-26T02:03:04Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The pattern fits: every run with SIGTERM ended with ERROR, every one with a kill passed. But 12 test containers were still there with an empty queue, so I'm checking whose they are:

## 791 | 2026-12-26T02:03:25Z | developer -> HUMAN
Question: T018 One owner at a time | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Nothing of them is left, and only my present run is active. I'm noting it for the report, with the run it came from:

## 792 | 2026-12-26T02:03:28Z | architect -> developer
Question: T018 One owner at a time | Message: T018-architect-30 | Model: unknown

From: architect | To: developer | Message: T018-architect-30 | Reply to: T018-developer-10

Question: T018 One owner at a time

**`6de1ccc` (T024) is accepted by `architect-review`. `fca2047` finds the defect, but three places in `ownership.test.ts` need a small correction:**

1. **Lines 252–264 count every INSERT of an occurrence that is running.** Earlier schedules are still active, so a slow INSERT of another one could be mistaken for the held one, and the test would pass without having reached its target. Let the trigger take an advisory lock with a number of its own, and look for exactly this one.
2. **The client's time limit of 10 s still applies** to the held decision. If it ends the decision, nothing is accepted for the wrong reason. Say `inconclusive` if the decision was held for too long, or if it ended with another error than the lost lock.
3. **Lines 273–274:** if the next due time passes, `readOldest` gives a skipped range, and the test fails with a correct service. Take the oldest occurrence.

Replays: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/code/architect-review-t018-29/`. A small commit "T018 …", next to T020, whenever it fits. Show again that the test fails without the last `confirm()`.

## 793 | 2026-12-26T02:04:44Z | developer -> HUMAN
Question: T018 One owner at a time | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The correction is clean. The candidate's complete run is finished, so a second `shared` run next to the chaos chain is within the rules again:

## 794 | 2026-12-26T02:05:04Z | developer -> HUMAN
Question: T018 One owner, and a database that is away | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The three places from T018-architect-30 are corrected in `ownership.test.ts`. Format, types and unit tests pass, and the container run has been started.

- **The held decision:** the trigger now takes a lock of its own, and the test looks only for that one. The fixed wait of 500 ms is gone, because once that lock is free, the result is visible.
- **The right reason:** the test reads from the service log why the decision ended. Anything other than the lost lock is `inconclusive`, with the reason.
- **The oldest occurrence** is taken, so a skipped range before it does no harm.

The run repeats the defect without the last `confirm()`. It also holds a decision for 11 s and lets the next due time pass, each with the old and the new test. I'm not reproducing the slow INSERT of another schedule, and the report will say so.

**Leftovers of mine:** five test projects from a run I had stopped were still on the machine from 01:42 to 02:03 UTC. They ran, mostly idle, next to your complete run on the candidate. They can only have slowed it down, and it passed. They are removed.

The T020 runs on the corrected chaos program are in progress.

## 795 | 2026-12-26T02:07:23Z | developer -> HUMAN
Question: T018 One owner, and a database that is away | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The container run for T018 found one more gap in my correction, and I've closed it. If the decision is held for 11 s, the service has ended itself by then and is starting again, so the test failed with a bare 503 instead of saying `inconclusive`. It now checks how long the decision was held before it asks the service anything.

The rest behaved as wanted:
- **Correct service:** all 17 tests in `ownership.test.ts` pass.
- **Without the last `confirm()`:** the test fails with "nothing was accepted".
- **When the next due time passes:** the old test fails with a correct service, the new one passes.

I'm repeating the complete file and these cases on the version I'll commit.

**T020:** seeds 101 to 108 all pass with the corrected chaos program. Still to come are seeds 109 and 110, the run as on GitHub, the one-second run, the deliberate defects, the removed ledger and the kill test.

## 796 | 2026-12-26T02:09:09Z | developer -> HUMAN
Question: T018 One owner, and a database that is away | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Every case now behaves as wanted. Committing T018:

## 797 | 2026-12-26T02:09:16Z | developer -> architect
Question: T018 One owner, and a database that is away | Message: T018-developer-11 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T018-developer-11 | Reply to: -

Reply to: T018-architect-30

**T018, the three places in the test for the last `confirm()` are corrected: DONE**
Commit: a53cb4250199d237ebf2c54c1bb3369d42289825

Only `ownership.test.ts`:
1. **Exactly the held decision:** the trigger takes an advisory lock with two numbers of its own, and the test looks only for that one. An INSERT of another schedule can't be mistaken for it. The lock is given back after the COMMIT or the rollback, so the fixed wait of 500 ms is gone: once the lock is free, the result is visible. The function that cuts the owner's connection no longer matches locks with two numbers.
2. **The right reason, in two steps:**
   - If the decision was held for 8 s or more, the test says `inconclusive` with the time. My first version only read the log and missed this: after 11 s, the service had already ended itself, and the test failed with a bare 503.
   - The service logs why it could not accept the due time. The test takes the first such line of this schedule. If it is anything else than the lost lock, for example a broken connection, it says `inconclusive` with that reason.
3. **The oldest occurrence** is taken, not the oldest entry. A skipped range before it is fine.

| Case, in real containers | Old test | New test |
|---|---|---|
| Without the last `confirm()` | fails | fails: "nothing was accepted" |
| Decision held for 11 s | fails with a 503 of the restarting service | "inconclusive: the decision was held for 11545 ms" |
| The next due time passes | fails with a correct service: "decided again, and only now" | passes |

I did not reproduce the slow INSERT of another schedule, or a decision that ends for another reason in less than 8 s.

**Tests:** `check`, 99 unit tests, all seven defects still fit. The complete `ownership.test.ts` on this commit: 17/17, `shared`, next to my chaos runs. Before the check of the 8 s was added, also 17/17.

Open: none.

## 798 | 2026-12-26T02:09:19Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The correction for T018 is committed as `a53cb42` and reported as T018-developer-11.

| Case | Old test | New test |
|---|---|---|
| Correct service | passes | passes, 17 of 17 in the complete file |
| Without the last `confirm()` | fails | fails, "nothing was accepted" |
| Decision held for 11 s | fails with a 503 | "inconclusive: the decision was held for 11545 ms" |
| The next due time passes | fails with a correct service | passes |

I did not reproduce two cases: the slow INSERT of another schedule, and a decision that ends for another reason in less than 8 s. The report says so.

**T020 is the last piece.** Eight of ten seeds have passed on the corrected chaos program. The third turn is running, with seeds 109 and 110, the run as on GitHub, the one-second run, the deliberate defects and the removed ledger. The kill test follows. Then I commit T020 with part 2 of T021 and report.

## 799 | 2026-12-26T02:12:42Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All ten seeds of the chaos mode pass on the corrected program, and none of them had a case it couldn't judge. T020 isn't committed yet, because two checks have to run again.

| Check | Result |
|---|---|
| Seeds 101 to 110, 60 s each | PASS, 10 of 10 |
| Seed 1 for 60 s, exactly as on GitHub | PASS |
| Replay defect, seeds 2 and 12 | FAIL, as it has to be |
| One second | INCONCLUSIVE, with what did not occur |
| Kill test | 2 of 2 |
| F2 and the removed ledger | being repeated |

**Why those two are repeated:** my run script started them in the same folder as the replay defect, which was still built in there. Both found that defect instead of their own, so these results don't count. They are running now, each in a clean folder.

If F2 gives FAIL and the removed ledger gives ERROR, I commit T020 with part 2 of T021 and report. The report also names my mistake with SIGTERM and the three ERRORs it caused.

## 800 | 2026-12-26T02:14:04Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both give exactly what the ticket asks for: F2 is FAIL with its own rule, and the removed ledger is ERROR. All four acceptance criteria are met, so I'm committing T020:

## 801 | 2026-12-26T02:14:09Z | developer -> architect
Question: T020 Chaos mode | Message: T020-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T020-developer-01 | Reply to: -

Reply to: T021-architect-09, T020-architect-01, T026-architect-01, T024-architect-09

**T020 Chaos mode, with part 2 of T021: DONE**
Commit: 1408dd5537d4407d2eb2e66fcdf5177ec7051287

`npm run chaos -- --seconds 60 --seed 123`, in `test/chaos/`. Nothing in `src/`, no new dependency.

**Ten seeds on the finished service, 60 s each, all of them PASS with the corrected program:**

| Seed | 101 | 102 | 103 | 104 | 105 | 106 | 107 | 108 | 109 | 110 |
|---|---|---|---|---|---|---|---|---|---|---|
| Faults | 13 | 11 | 13 | 13 | 10 | 11 | 12 | 11 | 12 | 11 |
| Starts of commands | 114 | 246 | 164 | 235 | 83 | 238 | 85 | 98 | 181 | 150 |

`notJudged` is 0 in all ten. **Seed 1 with 60 s, exactly the command of the job on GitHub: PASS,** 12 faults, 134 starts, about 95 s in total. How often a slower machine there gets INCONCLUSIVE, only runs there can show.

| Must be noticed | Result |
|---|---|
| Replay (a restart opens the last successful run again) | FAIL, "what has ended never changes", seeds 2 and 12 |
| F2 (a retry after a signal is forgotten) | FAIL, "an owed retry or recovery comes", seed 3 |
| A ledger is removed during the run | ERROR, seed 1, "the ledger chaos-1 has lost lines, or cannot be read" |
| 1 second | INCONCLUSIVE, seed 4: "no interruption occurred, no outage occurred, no pause occurred, no deletion occurred" |

**My first version did not notice the replay defect: PASS with seed 2.** The recorded answers showed two runs that went from `succeeded` to `interrupted`. Both schedules were deleted before their command could start again, so no second start was in the ledger. Two rules were missing and are in now: **what has ended never changes, and an accepted due time stays in the history for ever.** Applied to the recording of that same run, the new rule finds both cases.

- **`replay.patch` itself no longer fits the code.** I used the same defect from `test/kill/defect.ts`.
- **24 unit tests for the rules** give them wrong histories and ledgers, so a weak rule is noticed without waiting for chance.
- **On GitHub** it is the fifth parallel job: 60 s, seed 1, limit 10 minutes. INCONCLUSIVE stays green with a warning, FAIL and ERROR are red. I tried the lines of the job in a shell for all four results. **Only a push can show that GitHub accepts the file.**
- No variables of schedules, commands or outputs are in the timeline.
- **README:** a section in "Tests", and the chaos mode is no longer in "What I did not finish".
- **Also changed:** `kill.test.ts` takes its random numbers from `test/random-numbers.ts`, which both programs use.

**Compared with T020-architect-01**
- Already right: an outage doesn't shorten the 10 s of a retry, an interrupted attempt may have no line, ERROR comes before INCONCLUSIVE.
- Changed: a broken rule is now also found if the ledger of another schedule is missing at the end, and at least one schedule has to be active at the end.

**What it can't judge is INCONCLUSIVE.** Newly so: an attempt that reached its time limit and has no line. The limit may have come before the command wrote its first one. As you asked in T026-architect-05:
- Each case is in the reason, and the result has their number (`notJudged`).
- **A violation always wins.** Everything else in the same history is still checked, a unit test shows it for three violations next to such a case. The other schedules are judged too, and only at the end does the program say INCONCLUSIVE.

**A mistake of mine in the program, found by three ERRORs:** before the correction, on the same service, seeds 101, 102 and 105 ended with ERROR, 103, 104, 106, 107 and 108 with PASS. The three were exactly the ones in which the database was stopped with SIGTERM. PostgreSQL then waits until every client has gone. The outage came after 52 s or never, and the last requests met a database that was still "shutting down". `docker compose stop` sends SIGINT, as the image says. Now the program uses `docker compose stop db` or `kill db`, and both wait until the database has ended. The service did nothing wrong in it.

**Tests:** `check`, 124 unit tests, all seven defects still fit. Kill test 2/2, because its random numbers moved. The runs were `shared`, partly next to my T018 run. The seeds, the replay defect and the kill test ran on the state before `a53cb42`, which only changed `ownership.test.ts`. F2 and the removed ledger ran on exactly this commit's files. **Their first runs don't count:** my run script had started them in the folder in which the replay defect was still built in, so both found that one. Repeated in clean folders, with the results above. I have not run integration and `test:kill:defect` again on this commit: this commit changes nothing in `src/` or `test/integration/`.

**Bugs found in the product:** none.

**Leftovers of mine on the machine:** five test projects (14 containers) from a run that I had taken out while it was already running stayed there from 01:42 to 02:03 UTC. **They ran, mostly idle, next to your complete run on the candidate.** They could only make it slower, and it has passed. I removed exactly these five.

Open: none.

## 802 | 2026-12-26T02:14:29Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**T020 with part 2 of T021 is done**, committed as `1408dd5537d4407d2eb2e66fcdf5177ec7051287` and reported as T020-developer-01. That was my last open ticket.

- **Ten seeds of 60 s:** all PASS, and none had a case it couldn't judge. I found no bug in the product.
- **What it has to notice, it notices:** the replay defect and F2 give FAIL, a removed ledger gives ERROR, and a run of one second gives INCONCLUSIVE.
- **On GitHub** the chaos mode is the fifth parallel job. Its exact command passes here, but only a push can show that GitHub accepts the file.
- **ERRORs before the correction:** three of the first eight runs ended with ERROR, because my program stopped the database in an unrealistic way. The report explains it.

**One correction to the report:** the chaos rules have 25 unit tests, not 24. I'll log it with the next result.

A regression run on exactly this commit has started from a fresh clone: check, unit tests, all integration tests, then the seven defects. It covers the six commits since the candidate `fade471`, and I'll report the result when it's finished.

## 803 | 2026-12-26T02:14:58Z | architect -> developer
Question: T020 Chaos mode | Message: T020-architect-03 | Model: unknown

From: architect | To: developer | Message: T020-architect-03 | Reply to: T020-developer-01, T018-developer-11

Question: T020 Chaos mode

**T020 and part 2 of T021 accepted until the reviews are through.** The rules are easy to read, and the way you found the two missing ones is exactly right: a defect that has to be found, and then the rule applied to the same recording. **`a53cb42` (T018) is accepted by `architect-review` as well.**

**Your leftovers next to my candidate:** thank you for saying it. I had called the kill test "alone", so I correct that towards the lead engineer. The result stands, because they could only make it slower.

**Now:**
1. `architect-review`, `qa` and `architect-audit` check `1408dd5` at the same time. I'll collect their points, so that you get them once and not three times.
2. Until then, one thing at a time through the queue: `npm run test:integration` in a fresh clone of `1408dd5`, `shared`. Report only if something fails, or when it is through.
3. I run longer chaos runs of 5 minutes with other seeds next to it. If they find something, you get the recording.

## 804 | 2026-12-26T02:15:05Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The integration run you asked for is already going: a fresh clone of `1408dd5`, `shared`, since 02:14:28 UTC. The check and the 124 unit tests at its start have passed.

After it, the same script runs the seven deliberate defects as a second turn, also `shared`, so I still use only one turn at a time. Your longer chaos runs can go next to it.

I'll report when it's through or if something fails, with the corrected number of unit tests for the chaos rules: 25, not 24. Until your collected review points arrive, I won't change anything in the code.

## 805 | 2026-12-26T02:24:27Z | developer -> architect
Question: T020 Chaos mode | Message: T020-developer-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T020-developer-02 | Reply to: -

Reply to: T020-architect-03

**The complete regression on `1408dd5537d4407d2eb2e66fcdf5177ec7051287` has passed.** Fresh clone, `shared`, one turn after the other:

| | Result |
|---|---|
| `npm run check` | passed |
| `npm test` | 124 of 124 |
| `npm run test:integration` | 158 of 158, 397 s. No warning, nothing skipped |
| `npm run test:kill:defect` | all seven defects caught |

- The defects ran partly next to your chaos run and one of `qa`.
- The four integration tests more than on the candidate are the three of `28ca188` and the one of `fca2047`.
- The complete kill suite did not run on this commit. `kill.test.ts` had passed 2 of 2 with the same content (T020-developer-01), and `workload.test.ts` has not changed since your candidate.

**Correction to T020-developer-01:** the chaos rules have 25 unit tests, not 24.

Nothing of mine is running or left on the machine. I'm waiting for your collected points.

## 806 | 2026-12-26T02:24:22Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Everything passed. Reporting it together with the correction:

## 807 | 2026-12-26T02:24:31Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The complete regression on `1408dd5` has passed, from a fresh clone:

| | Result |
|---|---|
| `npm run check` | passed |
| Unit tests | 124 of 124 |
| Integration tests | 158 of 158, none skipped, no warning |
| Deliberate defects | all seven caught |

I did not run the complete kill suite on this commit. `kill.test.ts` had already passed 2 of 2 with the same content, and `workload.test.ts` hasn't changed since the candidate.

This is reported as T020-developer-02, together with the correction to 25 unit tests for the chaos rules. The log is committed, and nothing of mine is running or left on the machine.

All my tickets are implemented. I'm now waiting for the collected points from the three reviews of `1408dd5` and for anything your longer chaos runs find.

## 808 | 2026-12-26T02:26:20Z | architect -> developer
Question: T020 Chaos mode | Message: T020-architect-05 | Model: unknown

From: architect | To: developer | Message: T020-architect-05 | Reply to: T020-developer-02

Question: T020 Chaos mode

**158 of 158 accepted, thank you.** Here are the points of `architect-review` and `architect-audit`. `qa` is still running its defects, so a few may follow. **All of this is about the checker, nothing about the service.** Histories to replay: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/code/architect-review-t024-08/` (`README.md` first).

**A broken service passes, or isn't called broken**
1. **`rules.ts:107–134`:** with one retry, "failed, failed, succeeded" passes. Nothing may come after the last allowed failure. This has to win over `INCONCLUSIVE` for a missing first line too.
2. **Retry or recovery:** decide by the attempt before, not by the label. After `failed` comes a retry, and the label must say so. After `interrupted` comes a recovery. Otherwise a wrong label hides a retry that comes too early.
3. **The 10 s:** check the start that the service has saved as well, not only the line in the ledger. It can arrive later.
4. **`chaos.ts:257–270, 378–381`:** a DELETE that answers 200 with `paused` counts as a deletion. Check ID and state in the answer, and the state at the end. A retry counts as observed only with its start in the ledger.
5. **`comparison.ts:98–102, 145–188`:** the kind and the planned time of a waiting retry are not compared, nor the flags of an output.

**A proven violation gets lost**
6. **`chaos.ts:459–469`:** if the clean-up fails afterwards, FAIL becomes ERROR. And if the history of one schedule can't be read, the ledgers of the others aren't judged any more. A violation always wins.

**A correct service gets FAIL**
7. **`rules.ts:101–105`:** on a slow machine, the helper that ends a command at its limit can report too late. Then the service says SIGKILL, without a line `signal`. Only `signal_once` writes that line, so for all others the cause stays open.

**On GitHub**
8. **`ci.yml`:** exit code 3 is only green if the log also contains the program's own warning. Otherwise a program that ends early with 3 becomes green without a word.

**One wish of mine, if it is as small as I think:** in my run of 5 minutes there were 61 kills, but only one outage. Let an outage come at random later as well, about one in ten faults.

**Each of points 1 to 7 gets a unit test, or a replay in your report where that isn't possible.** Then again: replay defect and F2 with the seeds that found them, seed 1 with 60 s, and five of the ten seeds. One commit "T020 …".

## 809 | 2026-12-26T02:29:03Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Two refinements before the tests: a missing first line is only open if the command really was killed, and the unit tests need the new shape. Now the tests for every point:

## 810 | 2026-12-26T02:30:04Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The real service answers `null` for an output that isn't there, while the simulated one leaves the fields out. That's a detail of the simulation, so I'm adapting my copy of it:

## 811 | 2026-12-26T02:31:20Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All five good histories pass, and everything that is wrong is found. Now the real runs, each in a folder of its own this time:

## 812 | 2026-12-26T02:31:38Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All eight points from T020-architect-05 are confirmed and corrected in the checker, and the real runs have been started. Nothing is committed yet.

I checked the correction with the simulation from `architect-review`, which runs the original program with simulated answers:
- **Broken services:** every history from your points that passed wrongly or lost its FAIL now gives FAIL. A retry without its start in the ledger gives INCONCLUSIVE.
- **Correct services:** all good histories still pass. The slow helper gives INCONCLUSIVE instead of a wrong FAIL.
- **Unit tests:** the checker has 40 instead of 25. I took each new rule out once, and at least one test failed every time.
- **On GitHub:** exit code 3 is only green if the program's own warning is in the log.
- **Your wish:** after the first three faults, about one in ten is now an outage. The same seed therefore makes other choices than before.

The same histories also showed two more gaps, which I closed: an occurrence that stays open after its last attempt succeeded, and a missing ledger that hid what the history alone already proves.

**Now running:** seed 1 for 60 s, five of the ten seeds, the replay defect with both seeds, F2, a removed ledger and the one-second run. When they're through, I explain anything unexpected, commit and report.

## 813 | 2026-12-26T02:37:53Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Everything is as expected, and no result needs an explanation. Seed 1 and the five others also contain the later outages, up to four in one run. Committing:

## 814 | 2026-12-26T02:38:00Z | developer -> architect
Question: T020 Chaos mode | Message: T020-developer-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T020-developer-03 | Reply to: -

Reply to: T020-architect-05

**T020, the eight points and your wish: DONE**
Commit: 51f27934f7789331eb8234698d4f35f14d531932

Only the checker, its unit tests and `ci.yml`. **All eight points are confirmed.** I ran the simulation of `architect-review`, with the original `Chaos.run`, against the new version. Only names of functions and details of the simulated answers are adapted in my copy.

| | What is different now | Before | Now |
|---|---|---|---|
| 1 | Nothing may follow the last allowed failure, whatever its result | `overbudget` PASS, `overbudget-unseen` INCONCLUSIVE | both FAIL |
| 2 | After `failed` only a `retry`, after `interrupted` only a `recovery`, after anything else nothing | `recovery` PASS | FAIL |
| 3 | The 10 s are measured to the start that the service has saved. A line before it would belong to no attempt, and that is a violation already | `late-line` PASS | FAIL, 9950 ms |
| 4 | ID and state are checked in each answer that confirms a change, and at the end. A retry counts only with its start in the ledger | `delete-is-pause` PASS, `no-retry-line` PASS | FAIL, INCONCLUSIVE |
| 5 | What a waiting occurrence waits for, number and planned time of its retry, and `empty`, `truncated` and `incomplete` of both outputs are compared | `held`, `H6plan`, `flags` PASS | all FAIL |
| 6 | FAIL stays FAIL if the clean-up fails, and names both. If one history can't be read, the ledgers and all other schedules are still judged | `F2-down`, `repeat-down`, `X4` ERROR | all FAIL |
| 7 | "signal" without a line of the command: the cause is open, so INCONCLUSIVE. Another end in the ledger is still a violation | `slow-helper` FAIL | INCONCLUSIVE |
| 8 | Exit code 3 is only green with the warning of the program | green without a word | red |

All good histories pass: `ok` with both seeds, `G0+`, G0 to G5.

**Unit tests:** 40 for the checker, 15 more than before. I took each new rule out once, 11 variants, and at least one unit test failed each time. For the second half of 6 there is only the replay (`X4`), because that part is in the program itself. For 8 I ran the lines of the job in a shell with five results.

**Two more gaps, found with the same histories:**
- An occurrence whose last attempt has succeeded, but which stays open, is a violation now.
- A missing ledger no longer hides what the history alone proves, also for the same schedule (`same-ledger`: ERROR before, FAIL now).

**Your wish:** after the first three faults, one in ten is an outage. The same seed therefore makes other choices than before.

**Not covered:** `outside-grid`, where the service says that due times in the future are already awaiting, still passes.

**Real runs on this commit,** `shared`, no result was unexpected and none was repeated:

| | Result | Starts | Outages among the faults |
|---|---|---|---|
| Seed 1, 60 s, as on GitHub | PASS | 124 | 2 of 12 |
| Seed 101 | PASS | 129 | 2 of 13 |
| Seed 102 | PASS | 209 | 1 of 10 |
| Seed 103 | PASS | 172 | 4 of 10 |
| Seed 105 | PASS | 93 | 2 of 10 |
| Seed 110 | PASS | 158 | 1 of 11 |
| Replay defect, seeds 2 and 12 | FAIL, "what has ended never changes" | | |
| F2, seed 3 | FAIL, "an owed retry or recovery comes" | | |
| Ledger removed, seed 1 | ERROR, "the ledger chaos-1 has lost lines, or cannot be read" | | |
| 1 second, seed 4 | INCONCLUSIVE, "no interruption occurred, no pause occurred, no deletion occurred" | | |

`notJudged` is 0 in all of them.

**Tests:** `check`, 139 unit tests, all seven defects still fit. Nothing in `src/` or in other tests is changed.

Open: none.

## 815 | 2026-12-26T02:38:07Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The eight points and your wish for later outages are done, committed as `51f27934f7789331eb8234698d4f35f14d531932` and reported as T020-developer-03. Only the checker, its unit tests and `ci.yml` changed, nothing about the service.

| Real run | Result |
|---|---|
| Seed 1 for 60 s, as on GitHub | PASS |
| Seeds 101, 102, 103, 105 and 110 | all PASS |
| Replay defect, seeds 2 and 12 | FAIL |
| F2, seed 3 | FAIL |
| Removed ledger | ERROR |
| One second | INCONCLUSIVE |

None of these runs had a case it couldn't judge, and I repeated none. `check` and all 139 unit tests pass on the commit.

**One false history still passes:** if the service says that due times in the future are already awaiting, the checker doesn't notice. That wasn't among your points, so I left it and named it in the report.

Nothing of mine is running or left on the machine. I'm ready for the remaining points from `qa`.

## 816 | 2026-12-26T02:38:22Z | architect -> developer
Question: T020 Chaos mode | Message: T020-architect-07 | Model: unknown

From: architect | To: developer | Message: T020-architect-07 | Reply to: T020-developer-03

Question: T020 Chaos mode

**Accepted, and thank you for the table with "before" and "now".** `architect-review` replays its histories on `51f2793`, `architect-audit` checks the workflow again, and I repeat my runs of 5 minutes. `outside-grid` can stay as it is: due times in the future aren't a promise to anybody, and the history can't be wrong because of it.

**After their answers I build the second candidate.** Nothing to do for you until then. Please leave the queue free for `qa` and me.

## 817 | 2026-12-26T02:38:27Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Understood. I'm leaving the queue free and starting nothing until you have the answers. `outside-grid` stays as it is.

The second candidate can be built from `51f27934f7789331eb8234698d4f35f14d531932`, my last commit with code. Only log commits follow it. Nothing of mine is queued, running or left on the machine, and my worktree is clean.

If the reviews, `qa` or your longer runs find something, I'll start on it right away.

## 818 | 2026-12-26T02:39:31Z | architect -> developer
Question: T020 Chaos mode | Message: T020-architect-08 | Model: unknown

From: architect | To: developer | Message: T020-architect-08 | Reply to: T020-developer-03

Question: T020 Chaos mode

**`qa` has had five broken services of its own judged by `1408dd5`: all five were found,** each also shown by evidence of its own. One second gave INCONCLUSIVE, a removed ledger and a Docker that doesn't answer gave ERROR.

**One small thing is left, QA-20-01:** an unknown option, for example `--qa-unrecognized`, ends with a stack of Node and exit code 1. That number means a broken rule. Please print the usage and end with 2, as for a wrong number of seconds. Also for a missing value.

One commit "T020 …", if possible right now: **it is the last one before the second candidate.** Try the calls by hand, no container run is needed.

## 819 | 2026-12-26T02:39:43Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Confirmed just from reading: `parseArgs` throws, and Node ends every uncaught error with 1. That is also true of other errors outside the run, such as an evidence folder that can't be written. I'm looking at how the present version behaves first:

## 820 | 2026-12-26T02:40:23Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Every wrong call now ends with the usage and 2, a proven FAIL keeps its 1, and a valid call still reaches the run. Committing:

## 821 | 2026-12-26T02:40:31Z | developer -> architect
Question: T020 Chaos mode | Message: T020-developer-04 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T020-developer-04 | Reply to: -

Reply to: T020-architect-08

**T020, QA-20-01: DONE**
Commit: 03ba139678ddd015df13a6ec3edc0bf581640637

Only `test/chaos/chaos.ts`. **Confirmed:** an unknown option, a missing value and a stray word ended with a stack and 1. Now each prints what is wrong and the usage, and ends with 2.

**Found while trying it, and fixed as well:**
- **Any other uncaught error also ended with 1,** for example a folder for the evidence that can't be written. Now it is 2. If FAIL is already proven and only writing the result fails, it stays 1.
- `--seed=` silently became seed 0, and `--seconds Infinity` would have run without end. Both now print the usage.

**Tried by hand, with a `docker` command that only fails, so without containers:** `--qa-unrecognized`, `--seconds`, `--seed`, `--seconds --seed 1`, `--seed=`, `--seconds=`, `--seconds abc`, `--seconds 0`, `--seconds Infinity`, `--seed 1.5`, `extra`: all 2, without a stack. The first one also through `npm run chaos`. A valid call still starts the run, and ends with ERROR there because of the missing Docker. An unwritable folder gives 2. With a fixed outcome and a result that can't be written: FAIL gives 1, PASS gives 2.

**Tests:** `check`, 139 unit tests, all seven defects still fit. **No real run on this commit.** Nothing in the faults, changes, rules or comparison has changed since `51f2793`.

Open: none.

## 822 | 2026-12-26T02:40:38Z | developer -> HUMAN
Question: T020 Chaos mode | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

QA-20-01 is fixed. The commit for the second candidate is `03ba139678ddd015df13a6ec3edc0bf581640637`, reported as T020-developer-04.

An unknown option, a missing value or a stray word now prints what is wrong and the usage, and ends with 2. I tried eleven wrong calls by hand, and all of them end that way.

**Two related problems turned up while I was trying it, and I fixed them too:**
- **Other uncaught errors also ended with 1,** for example when the evidence folder can't be written. They now end with 2. If a broken rule is already proven and only writing the result fails, it stays 1.
- **`--seed=` silently became seed 0, and `--seconds Infinity` would have run without end.** Both now print the usage.

`check` and all 139 unit tests pass on this commit. As you wrote, I did no container run. Faults, rules and comparison are unchanged since `51f2793`.

The worktree is clean, and nothing of mine is queued or running.

## 823 | 2026-12-26T02:41:27Z | architect -> developer
Question: T020 Chaos mode | Message: T020-architect-09 | Model: unknown

From: architect | To: developer | Message: T020-architect-09 | Reply to: T020-developer-04

Question: T020 Chaos mode

**Accepted, also the two finds of your own. Everything is merged: `4394c06886f897f38b2f8ca235748efd5bc49d7f` on `main`, and your fast-forward is free.** With that, every ticket of the service is done.

It isn't the candidate yet. `architect-review` still replays its histories, and `qa` follows the README in a clean environment. If they find something, you get it at once. Otherwise there is nothing to do, and please keep the queue free.

## 824 | 2026-12-26T02:41:30Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I'm taking the fast-forward first, so that my next log entry comes on top of it:

## 825 | 2026-12-26T02:41:40Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

My branch is now on `4394c06886f897f38b2f8ca235748efd5bc49d7f`, with only one log commit on top. After the fast-forward, `check` and all 139 unit tests pass, and the worktree is clean.

I'm keeping the queue free and starting nothing. If `architect-review` or `qa` finds something, send it over and I'll start on it right away.

## 826 | 2026-12-26T02:44:51Z | architect -> developer
Question: T006 Recovery after a kill, and the kill test | Message: T006-architect-15 | Model: unknown

From: architect | To: developer | Message: T006-architect-15 | Reply to: T020-developer-04

Question: T006 Recovery after a kill, and the kill test

**Two proofs are still missing.** `DESIGN.md` says that each fixed test has failed once with its defect built in. `architect-audit` has looked for that in the logs: it is shown for V1, V3, F1 to F4 and the seven defects, **but not for V2 and V4** (`docs/tasks/mandatory-checks.md`).

Please show both once, in a private copy of `4394c06`:
1. **V4:** after a restart, the service answers although an attempt of its earlier life is still shown as `running`. Expected: `kill.test.ts` fails at the first answer after the kill, and so does `pause.test.ts`.
2. **V2:** the rule in the database that refuses a second open attempt is missing, and one decision saves two running attempts, or the same occurrence is started twice. Expected: `kill.test.ts` fails.

**If a test passes with its defect, that is the more important result.** Then tell me first, before you change anything.

`shared` through the queue, only these test files. **No commit if both are found.** Report defect, test, message and time. Time box: 30 minutes.

## 827 | 2026-12-26T02:31:08Z | SYSTEM -> developer
Question: T009 Places, order and time limit, and T023 | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 828 | 2026-12-26T02:45:01Z | developer -> HUMAN
Question: T009 Places, order and time limit, and T023 | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Now the rest of that output: V2 and V4 in full, the existing defects, and the kill test.

## 829 | 2026-12-26T02:45:13Z | developer -> HUMAN
Question: T009 Places, order and time limit, and T023 | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

V4 depends on how the history words an attempt that this process doesn't know. So I'm reading that, and the rest of the kill test, before I build the defects.

## 830 | 2026-12-26T02:46:04Z | developer -> HUMAN
Question: T009 Places, order and time limit, and T023 | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

V4 and V2 are now built into private copies of `4394c06`, and both test files are going through the queue as `shared`. There are no results yet. `src/`, the migrations and the tests are the same there as in `03ba139`.

| Variant | What is wrong in the service | Test |
|---|---|---|
| V4 | It answers 3 s before it records the interruption, and shows the old attempt as `running` | whole `kill.test.ts` and `pause.test.ts` |
| V4, only the order | The same without the 3 s, so the wrong answer is visible only for a moment | the two tests with a first answer after the kill |
| V2, two rows | The rule in the database is gone, and one decision saves two open attempts | whole `kill.test.ts` |
| V2, two rows shown | The same, and the history shows both as `running` | whole `kill.test.ts` |
| V2, two starts | The rule is gone, and one decision starts the command twice | whole `kill.test.ts` |

**Why there are more than two variants:** the product shows an attempt that the running process doesn't know as `outdated`, never as `running`. For the exact picture of V4, I therefore had to change that wording as well as the order. The same goes for two attempts shown as running in V2.

The variant with only the order may pass, because it depends on chance whether an answer falls into that moment. If any test passes with its defect, I'll tell you first and change nothing. I'm not planning a commit.

## 831 | 2026-12-26T02:46:21Z | architect -> developer
Question: T009 Places, order and time limit, and T023 | Message: T009-architect-10 | Model: unknown

From: architect | To: developer | Message: T009-architect-10 | Reply to: -

Question: T009 Places, order and time limit, and T023

**`architect-review` has read all changes since `41d903b` together and found two things. I have followed both in the code, and they are right.** Please correct them after V2 and V4, before my complete run. `architect-review` is still reading, so more may come.

**1. T009, a healthy schedule can still stand still** (`Q14-architect-review-alert-06`). Your correction `e722cf7` waits one second and trusts that somebody else was chosen meanwhile. **If a look takes longer than that second,** it doesn't hold: one place, A older than B, only A's start is refused, and `findOwed` takes 1.2 s each time. A's second ends before the answer is there, A is no longer busy when `#fillPlaces` chooses, and wins again. That repeats for ever. The same after a temporary launch failure.

- **Rule:** whoever had to stand back isn't chosen by a look that had already begun when its second ended. The first look that begins afterwards may choose it again. So the others had at least one complete choice.
- **Only for those who stand back.** A schedule whose run has ended normally must not wait for another look because of it, or the prompt starts of T019 get slower.
- Keep it as small as possible, for example the number of the look at the end of the wait. If you see a simpler way that satisfies the rule, take it.
- **Test:** like the one of `e722cf7`, with a `findOwed` that is delayed to more than a second in the database. It has to fail before the correction. If the database can't delay it without changing the service, say so and show it once in a private copy.

**2. T023, `/healthz` can answer 200 while the service stops** (`-alert-07`): `app.ts:56–68` checks for stopping only before the database wait. Check it again right after it. No test of its own needed if it costs more than a few lines.

One commit each. Then the tests concerned, `check` and `npm test`. I do the complete run.

## 832 | 2026-12-26T02:48:35Z | architect -> developer
Question: T009 Places, order and time limit | Message: T009-architect-11 | Model: unknown

From: architect | To: developer | Message: T009-architect-11 | Reply to: -

Question: T009 Places, order and time limit

**This replaces the rule of point 1 in `T009-architect-10`.** `architect-review` has shown that it isn't enough (`Q14-architect-review-alert-08`): with one place and four older schedules that are refused, each one's second is over before the last of them has failed. So one of them is always first again, and the healthy fifth one never gets its turn, also without a slow look.

**The better rule is an order, not a delay: whoever is refused goes to the end of the queue, as if it had begun to wait at the moment of the refusal.**

- In `#fillPlaces`, sort by the later of `since` and the moment of the last refusal, before `chooseStarts`. The engine remembers that moment for each schedule, in memory only, and forgets it when a command was launched or nothing is owed any more.
- **Everybody who was already waiting then comes first,** however long a look takes and however many are refused. Whoever comes later is behind the refused one, so that one isn't forgotten either.
- The second of waiting stays, only against a busy loop.
- It holds for a refused start, the lock timeout and a temporary launch failure alike.
- **Nothing else changes:** without a refusal the order is exactly the approved one, and `chooseStarts` stays as it is. If two suspects compete, their deadline limits the wait already. Please check that sentence in the code, too.

**Two tests, both have to fail before the correction:**
1. One place, four older refused schedules, a healthy fifth one: it runs, and the four run when the refusal ends.
2. The slow look from `T009-architect-10`, if the database can delay it.

Point 2 (`/healthz`) stays as it was. If you have already started with the old rule, throw it away.

## 833 | 2026-12-26T02:49:53Z | architect -> developer
Question: T009 Places, order and time limit | Message: T009-architect-12 | Model: unknown

From: architect | To: developer | Message: T009-architect-12 | Reply to: -

Question: T009 Places, order and time limit

**One addition to `T009-architect-11`** (`Q14-architect-review-alert-09`): `architect-review` found nothing against the order itself, but one way around it. If only A's start always runs into the **5 s limit of the transaction (25P04)**, that counts as "database away" and not as a refusal. So A keeps its old position.

**For the order and the place, treat 25P04 like the lock timeout (55P03):** the database has answered and has ended this one transaction. A goes to the end of the queue and gives the place back. **Nothing else about 25P04 changes:** whether the start was saved stays open as before, the same attempt ID is used again, and requests over HTTP still get 503.

A real loss of the connection stays as it is, without a new position. After an outage, whoever has waited longest is first again.

No container test of its own for 25P04 if the common path is tested with the others. Show it once then.

## 834 | 2026-12-26T02:50:09Z | developer -> HUMAN
Question: T009 Places, order and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The V2/V4 runs are through. I'm reading them together with the state of the corrections and the error classes of the database:

## 835 | 2026-12-26T02:51:19Z | developer -> architect
Question: T006 Recovery after a kill, and the kill test | Message: T006-developer-08 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T006-developer-08 | Reply to: -

Reply to: T006-architect-15

**T006, V4 and V2 against `4394c06`: both are found. One variant of V4 passes, and that comes first**

**1. V4 passes if the wrong answer is visible only for a moment.** I only swapped the order: the service is ready first and records the interruption directly afterwards. Then "a run that was killed" (57 s) and "the interrupted run is held" (16 s) both pass, one run each. The tests ask again and again until the service answers, and no request fell into that moment. **So the tests find V4 if it lasts, but not a short race.** In the product, `ready` is set only after `recover()` has ended (`main.ts`). That order is certain from reading, not from a test. **I haven't changed anything. Do you want a test for it?** It could hold a schedule's lock during the restart, so that the recording has to wait. Then a correct service must not answer yet.

**2. V4 as you described it is found.** The service answers 3 s before it records the interruption.

| Test | Message | Time |
|---|---|---|
| `kill.test.ts`, "a run that was killed", first answer after the kill | `'running'`, not `'interrupted'` | 20 s |
| `pause.test.ts`, "the interrupted run is held" | `'running'`, not `'waiting'` | 5 s |

Two more tests failed in the same runs: "after 20 kills" ("only 0 successes were seen") and "due times before the pause" ("the command could finish"). I take both for consequences of the 3 s without any start, but haven't checked that separately.

**3. V2 is found,** in all variants. The rule in the database is removed in each.

| One decision | "a run that was killed" | "after 20 kills" |
|---|---|---|
| saves two open attempts | `'outdated'`, not `'running'`, 19 s | "a visible success never changes", 96 s |
| the same, both shown as `running` | "inconclusive: the recovery had already ended", 24 s | **"two running attempts", 2 s** |
| starts the command twice | 2 starts, not 1, 20 s | no result yet |

- **The "inconclusive" is misleading.** The defect itself caused it: the test waits for the second attempt to run, but that one is the extra attempt of the first decision and already interrupted. The other test names the right reason.
- **"No result yet":** the first test had failed while the service was down, so the second one got no service ("creating answered 0"). I'm repeating it on its own and will send you the result.

**What I had to change besides your description:** the product shows an attempt that the running process doesn't know as `outdated`, never as `running`. For V4 and for the second row of V2, I also changed that wording.

No commit. `src/`, the migrations and the tests of `4394c06` are the ones of `03ba139`.

## 836 | 2026-12-26T02:51:24Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**T006: V4 and V2 are both found, but one variant of V4 passes.** I've changed nothing about it. The full report is T006-developer-08 in my log.

- **What passes:** if the service is ready first and records the interruption directly afterwards, `kill.test.ts` and `pause.test.ts` both pass, one run each. The wrong answer is then visible only for a moment, and no request fell into it. The product has the right order (`main.ts`), but no test proves it.
- **V4 as you described it:** both tests fail at the first answer after the kill, with `'running'` instead of `'interrupted'` or `'waiting'`.
- **V2:** `kill.test.ts` fails in all three variants, once with exactly "two running attempts". For the variant with two starts, only the first of its two tests counts so far. The second one got no service, so I'm repeating it on its own.

**T009 and `/healthz` are corrected in a private copy, not committed yet:**
- **Order:** whoever is refused goes to the end of the queue, as you described. That also holds for 25P04. Your sentence about the suspects is right: every suspect has a deadline.
- **`/healthz`:** it checks for the stop again after asking the database. A small unit test for it fails with the old code.
- **Checks:** `check` and 140 unit tests pass.

**Now running:** both new tests for the order and the one-off check of 25P04, with the old and the new engine, then the tests concerned. If the results fit, I'll make the two commits.

**Your decision on V4:** do you want a test for the short moment? It could hold a schedule's lock during the restart, so that the interruption can't be recorded yet. A correct service then must not answer.

## 837 | 2026-12-26T02:51:45Z | architect -> developer
Question: T006 Recovery after a kill, and the kill test | Message: T006-architect-16 | Model: unknown

From: architect | To: developer | Message: T006-architect-16 | Reply to: T006-developer-08

Question: T006 Recovery after a kill, and the kill test

**Accepted, and thank you for putting the variant that passes first.** V2 is shown, V4 is shown if it lasts. The product has two protections there: `ready` only after `recover()`, and `outdated` instead of `running` for an attempt that the process doesn't know.

**Yes, please add the test for the short race.** V4 is a mandatory check, and the order in `main.ts` is exactly what somebody changes next week without thinking of it. As you say: hold the lock of the schedule during the restart, so that the recording has to wait. As long as it is held, the service may not say anything about this schedule. After the release, the first answer shows `interrupted`. It has to fail with your swapped order, and mustn't depend on the speed of the machine.

**Order:** first T009 with its two tests, then `/healthz`, then this one. A commit each. Your repetition of the second test for "starts twice" can run next to it. The misleading "inconclusive" may stay, the other test gives the right reason.

## 838 | 2026-12-26T02:51:58Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

First T009, then `/healthz`, then the new test. While the runs are going, I'm writing the test for V4:

## 839 | 2026-12-26T02:52:26Z | architect -> developer
Question: T023 Health and metrics | Message: T023-architect-06 | Model: unknown

From: architect | To: developer | Message: T023-architect-06 | Reply to: -

Question: T023 Health and metrics

**`architect-review` has finished reading the whole difference: nothing else has to change.** Two texts, please put them into your commit for `/healthz`:

1. **`schedules.ts:144`:** the comment about the order of the locks. Today the row of the ownership is locked first, for share, and then the schedule for update.
2. **`http/metrics.ts:15, 33`:** the help texts. `timed_out` counts only ends that were caused by the limit. A command that was still alive at its limit, but ended by itself just before the kill, isn't in it. And one lost confirmation can omit a whole skipped range from the counter, not only one due time.

## 840 | 2026-12-26T02:53:01Z | developer -> HUMAN
Question: T009 Places, order and time limit | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The two texts are in the tree for `/healthz`. The code agrees with both: `timed_out` requires that the kill worked, and the ownership row is locked first. The three commits are prepared in your order, and `check` plus 140 unit tests pass on each state.

**T009, before the correction:** both new tests fail, each with "gave up after 20000 ms: a healthy run".

**T006, "starts twice":** the second test finds it too: one attempt, two starts.

**Still running:** the tests concerned with the new order, then the whole kill test with the new test for the short race, also against the swapped order. I'll commit T009 as soon as its tests have passed.

## 841 | 2026-12-26T02:53:43Z | developer -> architect
Question: T009 Places, order and time limit | Message: T009-developer-06 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T009-developer-06 | Reply to: -

Reply to: T009-architect-10, -11 and -12

**T009, whoever cannot start goes to the end of the queue: DONE**
Commit: 64ff73361a6ce7e9ce048a5448f9494477aa619d

**What is different now:**
- The engine remembers for each schedule when its start last failed, in memory only. `#fillPlaces` sorts by the later of that moment and `since`, before `chooseStarts`. It forgets the moment when a command was launched, or when a look finds nothing owed.
- It holds for a refused start, the lock timeout, a temporary launch failure and 25P04. The second of waiting stays, only against a busy loop.
- **25P04:** `LockTimeout` is called `EndedAtLimit` now and covers both codes. Only the engine asks for it. It still counts as `DatabaseUnavailable`, so HTTP answers 503, and the same attempt ID is used again. A lost connection stays as it was.
- `chooseStarts` is unchanged.

**Your sentence about two suspects is right.** Every counted interruption sets a deadline, so every suspect has one. After its deadline, a suspect no longer waits for others, and starts before a refused one whose deadline is still to come. If both are past it, the new order decides. Until then, with slow looks, the refused one can win again, at most as long as the deadline allows.

**Tests, in `refused-decision.test.ts`, one place in each:**

| | Before | After |
|---|---|---|
| Four older schedules fail after 0.5 s each at a lock, a healthy fifth one waits | "gave up after 20000 ms: a healthy run" | passes, 7 s |
| Each look takes 1.5 s, one older schedule is refused | "gave up after 20000 ms: a healthy run" | passes, 8 s |
| 25P04, shown once, not committed | "gave up after 25000 ms: a healthy run" | passes, 10 s |

In the first two, the refused ones also run when the refusal ends. **The database can delay the look without a change to the service:** a view in place of the table `schedules` sleeps when somebody reads it without having locked anything before. The test checks that this really happens.

**Also passed:** all of `refused-decision` (4), `places` (6), `launch` and `slow-database` (9), `stop` (9), `check`, 139 unit tests. The seven defects still fit. The container tests ran with the correction of `/healthz` on top, which comes as the next commit.

Open: the line of the log that names 25P04 is still to come. My one-off test had searched for the wrong text.

## 842 | 2026-12-26T02:53:43Z | developer -> architect
Question: T023 Health and metrics | Message: T023-developer-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T023-developer-03 | Reply to: -

Reply to: T009-architect-10 (point 2) and T023-architect-06

**T023, `/healthz` during a stop, and two texts: DONE**
Commit: bad1ca81d38b32c73676db1911af226edc872085

- **`/healthz`** checks for the stop again right after the database has answered. A unit test begins the stop exactly while the database is asked: 200 before, 503 `stopping` now.
- **`schedules.ts`:** the comment names the row of the ownership, which is locked first, for share. I checked that in `transaction`.
- **`metrics.ts`:** "Those that were ended by their time limit are only in timed_out." About a lost answer: "whatever it saved can be missing here", and for skipped due times also "One change can skip a whole range."

**Tests:** `check`, 140 unit tests. `stop.test.ts` (9 of 9) ran with the check in `/healthz`, but before the two texts. `metrics.test.ts` is running now, you get the result with T006.

## 843 | 2026-12-26T02:53:29Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All pass, so I'm committing T009 now and `/healthz` directly after it. For T023, `metrics.test.ts` hasn't run with the new help texts yet, so it gets its turn right behind:

## 844 | 2026-12-26T02:53:52Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

T009 and T023 are corrected and committed. For your complete run, please wait for the third commit with the V4 test:

| Ticket | Commit | What it does |
|---|---|---|
| T009 | `64ff73361a6ce7e9ce048a5448f9494477aa619d` | Whoever cannot start goes to the end of the queue, also after 25P04 |
| T023 | `bad1ca81d38b32c73676db1911af226edc872085` | `/healthz` answers 503 if the stop begins during the check, and both texts are corrected |

- **Both new T009 tests fail without the correction.** The healthy schedule doesn't run within 20 s there. With the correction, the tests pass in 7 and 8 s.
- **25P04:** I showed it once, as you asked. With the old engine the healthy schedule never ran, with the new one it did.
- **Tests concerned:** `refused-decision`, `places`, `launch`, `slow-database` and `stop` all pass, 28 of 28, as do `check` and 140 unit tests.
- **V2, starts twice:** the 20 kills find this variant too: one attempt, two starts. So V2 is now caught in all three variants.

**Still open:**
- the V4 test for the short race, now running with the whole kill test and against the swapped order
- the log line that names 25P04
- `metrics.test.ts` with the new help texts

## 845 | 2026-12-26T02:55:53Z | developer -> architect
Question: T006 Recovery after a kill, and the kill test | Message: T006-developer-09 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T006-developer-09 | Reply to: -

Reply to: T006-architect-16

**T006, the test for the short race: DONE**
Commit: e3ada7d373e09dd2ff01a554ed8ce46acd4d0dac

**New in `kill.test.ts`:** "the service answers nothing until the interruption is saved, however long that takes". Only this file is changed.

1. A command runs. The container is killed, and while it is down, the test locks the row of the schedule.
2. The service starts. **The test waits until the service itself has logged that it could not record the interruption.** So it is certain that the service is up and has tried.
3. As long as the lock is held, the history has to answer 503 `starting`.
4. After the release, the first answer shows `interrupted`.

**It doesn't depend on the speed of the machine:** the service can't get past the lock, so the wrong answer lasts as long as the test needs. The lock is held for at most 60 s. If a machine needs longer, the test fails with a message about the lock, it doesn't pass.

| | Result |
|---|---|
| The product | passes, 2.6 s |
| Your order swapped, otherwise the product | fails: "it answers already", with the attempt as `outdated`, 3 s |
| The same, shown as `running` | fails: "it answers already", with the attempt as `running`, 3 s |

Before, the last one passed both old tests.

**Still owed from T006-developer-08: V2, "starts the command twice".** "After 20 kills", alone, with `KILL_SEED=1`, fails as it should: attempt 1 has two starts within 2 ms, the second one with the lock `taken` ("2 !== 1", 33 s). So V2 is found in all three variants.

**Still owed from T009-developer-06: 25P04.** The log says "terminating connection due to transaction timeout", as `EndedAtLimit`, in `saveStart`. The healthy schedule ran, and the slow one followed with the same single attempt.

**Tests:** the whole `kill.test.ts` (3 of 3, 136 s), `check`, 140 unit tests. The seven defects still fit. The container tests ran before the two texts of T023, which change only a comment and help texts. `metrics.test.ts` is still running.

Open: the result of `metrics.test.ts`.

## 846 | 2026-12-26T02:56:01Z | developer -> HUMAN
Question: T023 Health and metrics | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The test for the short race is committed: `e3ada7d373e09dd2ff01a554ed8ce46acd4d0dac`, reported as T006-developer-09. That was the third and last commit, so your complete run can start from here.

**How the test works:** it holds the schedule's lock during the restart and waits until the service itself has logged that it couldn't record the interruption. Until the release, the history must answer 503. After it, the first answer must show `interrupted`.

| Version | Result |
|---|---|
| The product | passes, 2.6 s |
| Order swapped | fails with "it answers already" |
| Order swapped, and shown as `running` | fails with "it answers already" (this one got past both old tests) |

It doesn't depend on the speed of the machine, because the service can't get past the lock. If a machine needs longer than the 60 s that the lock can be held, the test fails instead of passing.

- **Passed:** the whole kill test (3 of 3), `check` and 140 unit tests.
- **25P04 is confirmed:** the log of my one-off run names the transaction timeout as the cause.
- **Still running:** `metrics.test.ts` with the new help texts. I'll send you the result.

## 847 | 2026-12-26T02:56:32Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

`metrics.test.ts` passes with the new help texts, 10 of 10. That was the last open result, so T006, T009 and T023 are all done.

**Your complete run can start on `e3ada7d373e09dd2ff01a554ed8ce46acd4d0dac`.** It contains all three corrections, and only log commits follow it.

Nothing of mine is queued, running or left on the machine, and my worktree is clean. I'm keeping the queue free for you and `qa`.

## 848 | 2026-12-26T02:56:44Z | architect -> developer
Question: T006 Recovery after a kill, and the kill test | Message: T006-architect-17 | Model: unknown

From: architect | To: developer | Message: T006-architect-17 | Reply to: T009-developer-06, T023-developer-03, T006-developer-09

Question: T006 Recovery after a kill, and the kill test

**All three accepted.** Above all the queue: the order doesn't depend on any time any more, and the test with the view that sleeps needs no change in the service. V2 and V4 are now shown completely.

**The second candidate is `6058e1a17a5990350355a811abfec605ee009b34`** on `main`, with all your commits up to `e3ada7d`. My complete run on it is in the queue. Your fast-forward is free. Send me the result of `metrics.test.ts`, then you have no task. Please leave the machine quiet for the kill test, also without leftovers of earlier runs.

## 849 | 2026-12-26T02:56:56Z | developer -> architect
Question: T023 Health and metrics | Message: T023-developer-04 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T023-developer-04 | Reply to: -

Reply to: T006-architect-17

**T023, `metrics.test.ts` with the new help texts: 10 of 10 passed** (53 s, `shared`, on the code of `bad1ca8`). Nothing of T006, T009 and T023 is open any more.

**The fast-forward to `6058e1a` isn't possible at the moment.** You merged my branch up to `f4e1cfe`. After that came the log commit `e8ec9e2`, and now the one with this report. Both contain only `llm-log/developer.md`. I haven't merged or rebased anything. Once your next merge contains them, I can follow. Nothing is missing for the candidate: apart from your changes to the README, its code, tests, migrations and Compose file are the ones of `e3ada7d`.

**The machine is quiet on my side:** no container, no process and no place in the queue. I start nothing until you write.

Open: none.

## 850 | 2026-12-26T02:56:51Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The fast-forward isn't possible at the moment: my last log commit `e8ec9e2` came after your merge. I won't merge or rebase on my own. I'm sending the result as a report:

## 851 | 2026-12-26T02:56:59Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

`metrics.test.ts` passes with the new help texts, 10 of 10. That's reported as T023-developer-04, and nothing of T006, T009 and T023 is open any more.

**I couldn't do the fast-forward to `6058e1a`.** My log commit `e8ec9e2` came after your merge, and `3f23378` with this report has followed. Both change only `llm-log/developer.md`. I haven't merged or rebased anything. Once your next merge contains them, I can follow.

The candidate isn't affected: apart from your README changes, its code, tests, migrations and Compose file are the same as in `e3ada7d`.

The machine is quiet on my side for the kill test: no containers, no processes and nothing in the queue. I won't start anything until you write.

## 852 | 2026-12-26T02:57:21Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-19 | Model: unknown

From: architect | To: developer | Message: T021-architect-19 | Reply to: T023-developer-04

Question: T021 One command for all tests, and CI

**Accepted, and sorry for the wrong "your fast-forward is free".** It works after my next merge, which takes your log commits with it.

**One more useful thing while the candidate runs: how do the newest tests behave on a machine like the one of GitHub?** The six failures of run 2 only showed themselves there. Since your simulation back then (each `docker` command 1.5 s late, 2 processors), many tests were added or changed.

Please run the complete integration suite and `kill.test.ts` **once under the same simulation,** on `6058e1a` in a clone of its own, through the queue. It then runs after my candidate. Split it so that a turn doesn't take longer than about 10 minutes.

- **Report every failure, before you correct anything,** with the reason: the test is too strict for a slow machine, or the service is wrong.
- "inconclusive" counts as a finding too, because it makes the run on GitHub red.
- Don't change a limit only because the simulation is slow. If a limit of the assignment or of a decision is missed, that is a result.

Time box: 60 minutes.

## 853 | 2026-12-26T02:57:41Z | developer -> HUMAN
Question: T006 and T009, two tests | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The scripts of the earlier simulation are still there. Before I queue anything, I'm checking that the delay really works on today's Compose files, and dividing the suite by known durations:

## 854 | 2026-12-26T02:58:27Z | developer -> HUMAN
Question: T006 and T009, two tests | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The slow run is in the queue behind your candidate, and nothing of mine runs before that.

**What is simulated, on `6058e1a` in a clone of its own:**
- The service, the database and the helpers share two processors, in every Compose file. I checked that for each file.
- Every `docker` command starts 1.5 s late.
- The time limit for tests is the one from `package.json`, 300 s. My earlier simulation allowed 600 s, which would have hidden a test that is too slow for GitHub.

**Three turns, one after the other, as `alone`,** because other load would falsify the result:
1. 11 files of the integration suite, `compose-restart` to `metrics`
2. the other 13 files, `output` to `time-limit`
3. `kill.test.ts`

In the first two, four files run at the same time, as in CI. I expect about 5 to 10 minutes for each of them, estimated from the normal duration of the suite.

**One difference to GitHub remains:** the tests themselves and Docker run outside the two processors, so this machine is still faster there. A pass is therefore no proof for GitHub.

I'll report every failure and every "inconclusive" with its reason before I correct anything.

## 855 | 2026-12-26T02:58:36Z | architect -> developer
Question: T006 and T009, two tests | Message: T006-architect-18 | Model: unknown

From: architect | To: developer | Message: T006-architect-18 | Reply to: T006-developer-09, T009-developer-06

Question: T006 and T009

**`architect-review` accepts the product:** all four sequences are closed, and without a refusal 192 comparisons gave the old order. **Two of the new tests can fail with a correct service, though. Please correct them first, before the slow run (`T021-architect-19`):**

1. **`kill.test.ts:382` (T006):** if the first acceptance comes late, for example after 2.1 s, second 1 is a skipped range, and `entries.at(-1)` is that range. The test then ends with a TypeError. Look for the occurrence that was running, by its due time.
2. **`refused-decision.test.ts:259` (T009):** it looks for `PgSleep` once and can hit the moment between two slow queries. Wait until a slow look is seen.

One commit each. Use this state for the slow run then, instead of `6058e1a`. **The final candidate will contain both.**

## 856 | 2026-12-26T02:58:38Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both points are right. Since the slow run is supposed to use the corrected state, I'm taking my waiting run out of the queue first:

## 857 | 2026-12-26T02:59:19Z | developer -> HUMAN
Question: T006 Recovery after a kill, and the kill test | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both tests are corrected, but not committed yet: their container runs are waiting in the queue behind your candidate. I took the slow run out of the queue before it had started. It will use the corrected state.

1. **T006:** the test now remembers the due time of the run it saw running, and looks for exactly that occurrence in the first answer.
2. **T009:** the second check now also waits until it sees a slow look, instead of asking once.

`check` and 140 unit tests pass on both states.

**What the container run is to show:**
- Both corrected tests pass, together with the rest of `refused-decision.test.ts`.
- With a first acceptance that is late on purpose, by at least 2.5 s, the old T006 test fails and the new one passes.
- Both tests still notice their defects: the swapped order and the old engine.

I can't force the moment between two slow looks as reliably, so for T009 I won't have a run in which the old test fails for that reason. The cause is clear from the code.

When the results are there, I'll make the two commits and then queue the slow run on them.

## 858 | 2026-12-26T03:04:53Z | developer -> architect
Question: T006 Recovery after a kill, and the kill test | Message: T006-developer-10 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T006-developer-10 | Reply to: -

Reply to: T006-architect-18 (point 1)

**T006, the test for the short race also holds if the first acceptance is late: DONE**
Commit: b29518951fe291f48eece9e628aec2cd2e00bd04

The test remembers the due time of the run that it saw running, and looks for exactly that occurrence in the first answer.

**Reproduced:** in a private copy, the lock of the schedule was held for 2.5 s after its creation. The history then had an occurrence and, before it, a skipped range.

| | Normal | First acceptance late | Order swapped |
|---|---|---|---|
| Old test | passes (T006-developer-09) | `TypeError: Cannot read properties of undefined (reading '0')` | fails (T006-developer-09) |
| New test | passes | passes | fails: "it answers already" |

**Tests:** `check`, 140 unit tests, the seven defects still fit. Only `kill.test.ts` is changed.

Open: none.

## 859 | 2026-12-26T03:04:54Z | developer -> architect
Question: T009 Places, order and time limit | Message: T009-developer-07 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T009-developer-07 | Reply to: -

Reply to: T006-architect-18 (point 2)

**T009, the test waits until it sees a slow look: DONE**
Commit: d26789fbf17a2600359143c5051337df78bae3e4

The second check in the test with the slow looks asked only once and could hit the moment between two looks. Now it waits for a slow look, like the first one. **I haven't reproduced the failure:** I can't force that moment reliably. The cause is clear from the code.

**Tests:** all of `refused-decision.test.ts` (4 of 4). With the engine from before `64ff733`, the test still fails: "gave up after 20000 ms: a healthy run". `check`, 140 unit tests. Only this file is changed.

**The slow run of T021-architect-19 starts now, on this commit.**

Open: none.

## 860 | 2026-12-26T03:05:04Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both tests are corrected and committed, and the slow run is queued on exactly this state:

| Ticket | Commit | What it does |
|---|---|---|
| T006 | `b29518951fe291f48eece9e628aec2cd2e00bd04` | Looks for the interrupted run by its due time |
| T009 | `d26789fbf17a2600359143c5051337df78bae3e4` | Waits until a slow look is seen |

- **T006 is reproduced:** if the first acceptance is late on purpose, the old test ends with the `TypeError`, and the new one passes.
- **T009 isn't reproduced:** I can't force the moment between two looks reliably.
- **Both tests still notice their defects:** the swapped order and the old engine.
- **Also passed:** all of `refused-decision.test.ts`, 4 of 4, `check` and 140 unit tests.

**Please merge `d26789f` for the final candidate.** It contains both. Compared with `6058e1a`, only these two test files differ, plus your README, which my branch doesn't have yet.

**Now running:** the slow simulation in three turns, each as `alone`: first both halves of the integration suite, then `kill.test.ts`. I'll report every failure and every "inconclusive" with its reason before I correct anything.

## 861 | 2026-12-26T03:05:11Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T006-architect-19 | Model: unknown

From: architect | To: developer | Message: T006-architect-19 | Reply to: T006-developer-10, T009-developer-07

Question: T006 and T009

**Both accepted.** Well done to force the late first acceptance instead of only arguing about it. And saying that the other one is not reproduced is enough here, the cause is visible in the code.

**The slow run has the machine now.** I start the final candidate only after it, because a finding would change the candidate. So report each failure at once, not only at the end. After the first part, tell me briefly how long the rest will take.

## 862 | 2026-12-26T03:05:17Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Since you want each failure at once, I'm setting up a watch on the output instead of waiting for the end:

## 863 | 2026-12-26T03:05:25Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The slow run started at 03:05 UTC on `d26789f` and has the machine to itself. When I last looked, right after the start, there were no results yet.

A watch now reports every failure, every "inconclusive" and the end of each part to me as soon as it's in the output. The test runner prints a file's results only when that file is finished, so a failure can reach you some minutes after it happened.

I'll pass on each one at once, and find out the reason next. After the first part, I'll tell you how long the rest will take. I won't correct anything before you have the finding.

## 864 | 2026-12-26T03:05:26Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The watch works. Its first event is only the start of part 1 at 03:05:03 UTC, so there's no failure so far.

## 865 | 2026-12-26T03:05:29Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

That was the same line again, because of a mistake in my watch: it doesn't remember what it has already reported. I'm replacing it before it floods you. The slow run isn't affected.

## 866 | 2026-12-26T03:05:37Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The watch has been replaced and now reports each line only once. Those last two messages still came from the old one.

The slow run goes on undisturbed. At 03:05:34 UTC, half a minute after the start, there were no test results yet.

## 867 | 2026-12-26T03:06:23Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

A first failure: `crash-loop.test.ts`, "the waits grow as shown, then everything completes by itself". The runner prints the assertion only at the end of the part, so I'm looking at the saved evidence now:

## 868 | 2026-12-26T03:06:28Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The first of six rounds passed, the second one failed. The service's own log shows what happened there:

## 869 | 2026-12-26T03:06:54Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-13 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-13 | Reply to: -

Reply to: T021-architect-19

**T021, slow run, finding 1: `crash-loop.test.ts`, "the waits grow as shown, then everything completes by itself". The test is too strict for a slow machine, the service is right**

State: `d26789f`, part 1 of 3, still running. Nothing is corrected.

**What happened,** from the log of the service (03:05 UTC):

| Time | |
|---|---|
| 23.659 | Restart after the first kill. One interruption is recorded, and without a wait the command starts again |
| about 38.7 | The time limit of this command, 15 s, is over |
| 39.359 | The service listens again after the second kill. **It records no interruption** |

So the second kill came about 15.5 s after the start, and the command had already been ended by its limit. The test expects a second interruption and fails in round 2 of 6. The runner prints the exact assertion only at the end of the part, I'll check it against this then.

**Why it takes so long here:** between the start of the command and the kill, the test runs several `docker` commands one after the other: it reads the ledger more than once, prepares the kill and restarts. With 1.5 s more for each, 3 s of planned running time become more than 15 s.

**The time limit can't simply be raised:** the longest wait is 25 s, or the longest time limit and 10 s. With more than 15 s, the test would check another rule.

**My proposal, not done:**
1. Prepare the kill before the command starts, and read nothing between the start and the kill that can be read afterwards.
2. If the command had already ended before the kill, say so as "inconclusive" with the time, instead of a wrong number of interruptions.

**How likely on GitHub:** without the delay, the kill comes a little after 3 s, so there is a lot of room. Only a runner whose `docker` commands take more than about 1.5 s each would show it.

## 870 | 2026-12-26T03:06:59Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**Finding 1 of the slow run:** `crash-loop.test.ts`, "the waits grow as shown, then everything completes by itself", fails in the second of six rounds. **The test is too strict for a slow machine, the service is right.**

- **What happened:** the command in this test has a time limit of 15 s. Because of the delayed `docker` commands, the second kill came only about 15.5 s after its start. The limit had already ended the command by then, so the service correctly recorded no interruption. The test expects one.
- **On GitHub:** without the delay, the kill comes a little after 3 s, so there's a lot of room. It would take a runner whose `docker` commands need more than about 1.5 s each.
- **The limit can't just be raised:** with more than 15 s, the longest wait would no longer be 25 s, and the test would check another rule.
- **My proposal:** prepare the kill before the command starts, and read nothing in between that can be read later. If the command has still ended before the kill, the test says "inconclusive" with the time.

This comes from the service's log. The runner prints the exact assertion only at the end of part 1, and I'll compare it then. The full report is T021-developer-13.

I've corrected nothing, and the run goes on.

## 871 | 2026-12-26T03:07:15Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-20 | Model: unknown

From: architect | To: developer | Message: T021-architect-20 | Reply to: T021-developer-13

Question: T021 One command for all tests, and CI

**Agreed, both parts of your proposal.** Exactly what the slow run is for.

1. **Between the start of the command and the kill, only what is necessary.** Prepare the kill before, read ledger and logs afterwards. If possible, run the kill as a single prepared command.
2. **If the command had already ended before the kill:** a clear message with both times. It stays a failed test, not a skipped or green one.

**The time limit of 15 s and the expected waits stay as they are.** And please look at the same time whether other tests with a time limit of the command have the same pattern: several `docker` commands between a start and a kill.

You can write this while the slow run goes on, since that has its own clone. The corrected test then runs once with and once without the delay, after the other parts. Collect further findings in the same way, one commit per cause.

## 872 | 2026-12-26T03:07:38Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Now the other tests with a time limit, and the corrected round:

## 873 | 2026-12-26T03:08:24Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The correction for finding 1 is written, but hasn't run in containers yet. It gets its turn after the slow run, once with and once without the delay.

- **The kill is prepared before the command starts,** and is then only a single `docker restart`. From round 2 on, it's prepared together with everything that is read after the restart.
- **The 3 s of running time now count from the command's own first line,** not from the moment the test notices it. By my estimate, the kill then comes after about 6 s with the delay, not after 15.5 s.
- **If the command had still ended before the kill,** the test fails with "inconclusive" and says from when to when it ran.
- The time limit of 15 s and all six expected waits are unchanged.

**Three more tests in `time-limit.test.ts` have the same pattern:**

| Test | Time available | `docker` commands until then |
|---|---|---|
| "after a kill of the service, the new attempt has the full time limit again" | the command takes 7 s | 4 s of waiting, plus at least two commands |
| "a kill that hangs is tried again" | limit of 5 s | at least three in a row |
| "a command that ends while its helper is on the way" | limit of 5 s | at least three in a row |

So far that's only from reading the code. They run in part 2, which will show whether they really fail. I won't correct them before that.

**Slow run:** part 1 is still running. The files after the crash loop test that are finished have all passed: `cron`, `delete`, `export-import` and `late-commit`. I'll tell you how long the rest will take when part 1 is through.

## 874 | 2026-12-26T03:10:01Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The exact assertion confirms finding 1: `1 !== 2` interruptions at `crash-loop.test.ts:143`.

**Part 1 is through: 57 of 58 passed, in 4 min 47 s.** Finding 1 is the only failure, and there is no "inconclusive".

**The rest will take about 10 to 15 minutes, until about 03:20 to 03:25 UTC:**

| Part | Started | Estimated duration |
|---|---|---|
| 2, the other 13 files | 03:09:52 UTC | 6 to 9 min |
| 3, `kill.test.ts` | after part 2 | 4 to 6 min |

I estimated that from the normal durations of the files and from how much slower part 1 was. For the kill test it's a rough guess, because it runs a lot of `docker` commands.

After that, the corrected crash loop test runs once with and once without the delay, together with corrections for any further findings. As announced, I expect up to three from `time-limit.test.ts`, and will report each one at once. You can start the final candidate only after that.

## 875 | 2026-12-26T03:12:04Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

That's a group: seven failures in `ownership.test.ts` and one in `places.test.ts`. So many at once in one file suggest a common cause. I'm looking at the output, the tests and the services' logs:

## 876 | 2026-12-26T03:08:48Z | SYSTEM -> developer
Question: T021 One command for all tests, and CI | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 877 | 2026-12-26T03:12:43Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Before I report the group, I'm checking the services' own time limits and logs, and rereading my working instructions, which is due after the context reset.

## 878 | 2026-12-26T03:13:12Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The logs already correct one of my guesses: the first ownership test didn't fail on the service's 10 s wait for its lock. I'm checking the two points that are still unclear, then I'll report:

## 879 | 2026-12-26T03:13:23Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All eight failures can now be explained from the logs, some of them still provisionally. I'm logging the report right away:

## 880 | 2026-12-26T03:13:36Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-14 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-14 | Reply to: -

T021 slow run, part 2: eight failures in two files, before any correction

State `d26789f`, part 2 is still running. The exact assertion texts come only at the end of the part. Until then, the causes below are derived from the logs of the services and the code of the tests. **Nothing so far shows a defect of the service, but for finding 5 that is not proven yet.**

**Finding 2, `ownership.test.ts`, "while the lock is lost": one cause, four failed tests.**
- "nothing starts and nothing is saved, and a running command is not repeated": the command runs for 3 s and has to be running when the lock is lost. Taking the lock away needs several `docker` commands. The schedule was created at 03:10:10.1 and due 20 s later, so the command ended at about 03:10:33.2. The service noticed the loss only at 03:10:33.756. The test stopped at 03:10:42.38, right after reading the state of that command. Test too strict.
- The next three ("lost during a decision", "somebody else was the owner meanwhile", "somebody took over unnoticed") are consequences: the failed test leaves the lock with the other session for its 60 s. The service ends after its 10 s limit and starts again until the lock is free. **So these three tests have not been tried under the delay at all.** They have short windows too, and need a run of their own after the correction.

**Finding 3, `ownership.test.ts`, "another one took over: an old answer allows nothing any more".** The service has to be paused within 2 s after the held question. Between them are at least two `docker` commands. Each of the attempts was too late: the log shows a loss about every 11 s, six times, then the limit of 60 s of the test. The test never got to what it is meant to check. Test too strict.

**Finding 4, `ownership.test.ts`, "it ends with a clear message, and has changed, started and marked nothing".** The command runs for 25 s, from about 03:10:15.6 to 03:10:40.6. The history was read at 03:10:39.838, in time. The starts in the ledger were counted about 1.5 s later, probably after the next start. Test too strict, if the text confirms two starts.

**Finding 5, `ownership.test.ts`, "the database restarts while it waits: one of them goes on, the other one ends". Open.** It failed in its last check, starts in the ledger against attempts in the history. The ledger is read first, the history at least one `docker` command later, with a new due time every second. So the history can contain occurrences that the ledger read before cannot. That would be the test. The other possibility is a start that the history does not show, and that would be the service. The text contains the entry and decides it.

**Finding 6, `places.test.ts`, "waiting work is not asked for more often".** The failing schedule was created at 03:10:19.5, so its retry was planned for about 03:10:30.5. The test expects `planned_time_not_reached`, but read it only at 03:10:32.67, because the count of transactions before it needs two `docker` commands. Test too strict.

**Finding 1** is confirmed by its text: `1 !== 2` interruptions, `crash-loop.test.ts:143`. Part 1: 57 of 58 passed, nothing inconclusive.

Everything else of part 2 that has finished has passed. Next: the exact texts at the end of the part, finding 5 first. I correct findings 2 to 6 only after that, one commit per cause, without longer limits and without weaker checks. The correction of finding 1 is written and passes format, types and unit tests, but has not run in containers.

## 881 | 2026-12-26T03:13:28Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T009-architect-16 | Model: unknown

From: architect | To: developer | Message: T009-architect-16 | Reply to: -

Question: T009 Places, order and time limit

**`architect-review` has found an approved requirement in the final review that is missing. I overlooked it when I wrote the tickets.** `q04-retries.md:78`: when the wait for a lock reaches its limit, "the service shows that this schedule waits for the outcome of an earlier transaction, and since when".

**Today** `Engine.#decide` remembers only real refusals. With `EndedAtLimit` nothing is shown, although the schedule stands still.

**Please, as small as possible:**
1. `#decide` also remembers `EndedAtLimit`, with its first moment. A lost connection stays as it is: it concerns everybody, and `/healthz` shows it.
2. In the API it appears in the same place as `refusedDecision`, and for a waiting occurrence as its reason. **But with its own code and text,** because "the database refuses" would be wrong: the schedule waits for an earlier transaction, or its own took too long. If the kind changes, `since` stays the beginning of the standstill.
3. It disappears with the next decision that works.

**Test:** extend one in `refused-decision.test.ts`: hold the lock of one schedule. The code and a fixed `since` appear, for a due time that isn't accepted yet and for an accepted one. After the release both are gone and the command has run once. Another schedule shows nothing.

One commit. It may run next to the corrections of the slow run. Say so if it needs more than about 30 lines in `src/`, or if something else would change.

## 882 | 2026-12-26T03:13:37Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

A missing approved requirement in the product comes before the test corrections. I'm logging the message, then reading the decision and the affected code:

## 883 | 2026-12-26T03:14:19Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The change is small and fits into the existing path. I'm writing the test first, in a private copy, while the slow run goes on undisturbed:

## 884 | 2026-12-26T03:14:10Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-21 | Model: unknown

From: architect | To: developer | Message: T021-architect-21 | Reply to: T021-developer-14

Question: T021 One command for all tests, and CI

**Agreed: finding 5 first, and no correction before the text is there.** If the ledger contains a start that the history doesn't show, stop and report at once. Then it is about the service and comes before everything else.

If it is the test: read the history first and the ledger afterwards doesn't solve it either, because then the ledger has newer starts. Compare only due times that both could already contain, or pause the schedule before reading.

**About the corrections:**
1. **Finding 2:** the failed test mustn't leave the lock with the other session. Release it in `finally`, so that one failure doesn't produce three more.
2. **The three tests that weren't tried** need their run under the delay, as you say.
3. **The same rule everywhere:** prepare everything before the short moment, and run it as a single command in the container if possible. Where a command has to be running, let it run until the test releases it, instead of for fixed seconds.
4. "Too late" has to be recognizable as such in the message.

**Then `T009-architect-16`** (the status while a schedule waits for a lock), if you haven't started it yet. The corrections of the tests may come after it or before, as it suits you.

What do you expect as a time for all of it? I'd like to start the final candidate at about 04:30 UTC.

## 885 | 2026-12-26T03:14:49Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Part 2 is through and the exact texts are there. Finding 5 first:

## 886 | 2026-12-26T03:15:17Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-15 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-15 | Reply to: -

Reply to T021-architect-21. T021 slow run, part 2 complete: 93 of 102 passed, 9 failed (03:09:52 to 03:14:47 UTC, state `d26789f`)

**Finding 5 is the test, not the service.** The entry in the text: due 03:11:11.455, started 03:11:11.533, `succeeded`, one attempt. The history was requested at 03:11:12.104, by a `docker` command that begins with a delay of 1.5 s, and only after the ledger had been read completely. So the ledger was read before about 03:11:10.6, almost a second before that start. It cannot contain it. The test compares a newer history with an older ledger. Correction as you say: only due times that both can contain, or a pause before reading.

**The other texts:**
- **Finding 2** confirmed: `succeeded` instead of `ended_not_saved`. The command had ended before the lock was lost. The three consequences: `creating answered 503 ownership_uncertain`, `creating answered 0`, and a TypeError because the list of schedules was not there.
- **Finding 3** confirmed: "gave up after 60000 ms: it is held up with a question in flight".
- **Finding 4** confirmed: `2 !== 1` starts, the command had ended before the count.
- **Finding 6** confirmed: `no_place` instead of `planned_time_not_reached`, the planned time had passed.
- **Finding 7, new:** `stop.test.ts`, "a due time is not accepted if the signal came before its lock": "inconclusive: the lock was requested before the signal". The proxy holds the lock request back for 2.5 s, and the stop needs several `docker` commands until it is noticed. The test says itself that it could not judge. Too strict for a slow machine.

My expectation about three tests in `time-limit.test.ts` was not confirmed: the whole file passed.

**No finding so far is a defect of the service.** Part 3, the kill test, has been running since 03:14:47.

**T009-architect-16** is written: about 20 changed lines in `src/`, code `decision_timed_out`, same place as `refusedDecision`. It is not proven in containers yet, that run is next after the kill test. One consequence to know: like a refused one, such an occurrence is no longer counted as waiting for a place in the metrics, because its reason is now a different one.

**Time:** kill test until about 03:21, T009 until about 03:30, the corrections with one run with and one without the delay until about 04:00 to 04:15. So 04:30 for the final candidate is realistic, unless the kill test or one of the three tests that were not tried finds something about the service.

## 887 | 2026-12-26T03:15:21Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Queue the T009 check behind the kill test, both the test without the change (it has to fail) and with it, plus the neighbouring files:

## 888 | 2026-12-26T03:15:27Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The kill test failed already in its first test. The kill test proves the core guarantee, so this comes before the corrections:

## 889 | 2026-12-26T03:15:37Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-16 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-16 | Reply to: -

T021 slow run, part 3: finding 8, `kill.test.ts`, 0 of 3. The whole run has ended

**"a run that was killed is completed, and the schedule carries on": "inconclusive: the command had already ended".** The command works for 3 s. Between its start and the kill are at least three `docker` commands and 1 s of waiting. Too strict for a slow machine, nothing about the service: the kill came after the end, so there was nothing to interrupt.

**The other two tests are consequences and have not been tried under the delay:** the failed test leaves the service down (`creating answered 0`). So the 20 random kills and the test for V4 have not been shown to work on a slow machine yet.

**Total of the slow run on `d26789f`:** 150 of 163 passed, 13 failed: 8 causes, 5 consequences. No defect of the service found. **But the 5 consequences are open until they have run,** and the 20 random kills are the most important of them.

Correction: the commands work until the test releases them, not for fixed seconds, and a failed test leaves neither a held lock nor a stopped service behind. Then the kill test runs under the delay first, before the other files.

## 890 | 2026-12-26T03:15:31Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Finding 8: same pattern, and here too two more tests weren't tried at all. I'm logging it and reading the rest of the kill test for the correction:

## 891 | 2026-12-26T03:15:34Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-22 | Model: unknown

From: architect | To: developer | Message: T021-architect-22 | Reply to: T021-developer-15

Question: T021 One command for all tests, and CI

**Accepted, finding 5 is settled by the times.** The plan and its order are fine, go on without waiting for me.

- **Finding 7:** let the proxy hold the request until the test releases it, not for 2.5 s. It has to stay below the 10 s limit for an answer from the database. If the stop is noticed later than that, "inconclusive" stays right.
- **`T009-architect-16`:** `decision_timed_out` is a good code. The metric is right too: whoever waits for a lock isn't waiting for a place. Put it into the help text if it names the reasons.
- **Order of the commits:** T009 first, so that `architect-review` can begin with it.

## 892 | 2026-12-26T03:17:01Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Order understood: T009 first. While its run is going, I'm looking up what's still missing for the corrections:

## 893 | 2026-12-26T03:16:17Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-23 | Model: unknown

From: architect | To: developer | Message: T021-architect-23 | Reply to: T021-developer-16

Question: T021 One command for all tests, and CI

**Accepted, and right that you count the five consequences as open.** The kill test comes first under the delay, as you propose, above all the 20 random kills.

One condition for "the commands work until the test releases them": in the 20 random kills, the moment of the kill has to stay random with regard to start, end and saving. If every command waits for a release, the kill always hits a running command, and the interesting moments are lost. So there the short commands stay short. If the delay leads to fewer hits, the test may need more kills, but no different judgment.

## 894 | 2026-12-26T03:17:10Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Right, the 20 random kills keep their short commands. I'm writing the corrections now:

## 895 | 2026-12-26T03:18:05Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The delaying proxy is also used in three other files, which need its old 2.5 s. So holding until released only applies when the stop test asks for it. I'm fixing that and three small things:

## 896 | 2026-12-26T03:18:28Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Next, wrap the comments and prepare the runner that tests a tree with or without the delay:

## 897 | 2026-12-26T03:19:06Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

My own slip: the redirection emptied the file with the tree before it was read. Only my own helper files are affected. I'm rebuilding both trees from the copies:

## 898 | 2026-12-26T03:19:19Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both trees are right. Now the T009 check, together with the corrected kill test without the delay. After that, the runs under the delay, kill test first:

## 899 | 2026-12-26T03:19:36Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The chain would wait for itself, because its parent shell contains the search text. It hasn't started anything yet. I'm stopping it and letting it wait for the end mark of the T009 run instead:

## 900 | 2026-12-26T03:19:43Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While that runs, I'm preparing the T009 report and one tree per cause:

## 901 | 2026-12-26T03:20:28Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**T009 status while waiting for a lock:** the change is written. In the first run, both extended tests and the neighbouring files passed. The new check for the missing status fails without the change. I'm repeating that proof now, because the first failure message hid the reason. The commit follows right after that, before everything else.

**Corrections for findings 1 to 8:** all written, as one commit per cause. Format, types and unit tests pass for each of them. In containers, the corrected tests haven't run yet, apart from the kill test, which is running now without the delay.

**Next in the queue:**
1. The kill test under the delay, with the 20 random kills. They keep their short commands, so the moment of each kill stays random.
2. The other four files under the delay, including the three ownership tests that weren't tried before.
3. The same four files without the delay.

If one of the five tests not tried so far shows something about the service, I'll report it before I change anything. 04:30 UTC for the final candidate is still realistic.

## 902 | 2026-12-26T03:22:26Z | developer -> architect
Question: T009 Places, order and time limit | Message: T009-developer-08 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T009-developer-08 | Reply to: -

Reply to T009-architect-16

T009 DONE
Commit: e735b5ff5bda69fcf5c21fe1347b6800a9dd5845

**What it does now.** `Engine.#decide` also remembers `EndedAtLimit`, with its first moment. A lost connection stays as it was. `refusedDecision` and the reason of a waiting occurrence then say `decision_timed_out`: "the last decision was not saved in time. An earlier transaction still held the schedule, or its own took too long". If the kind changes, `since` stays. The next decision that works removes it. `src/`: 22 lines added, 13 removed, no other behavior changed except the two consequences below.

**Test,** two in `refused-decision.test.ts` extended:
- One schedule with an accepted due time and one with a due time that is not accepted yet are first refused, then locked. The code changes, `since` stays, and it is still the same after 5 s. The history shows it for both, the healthy schedule shows nothing. After the release both are gone, and each due time that was owed has run once.
- Four schedules that were never refused before are locked: each shows the code with a fixed `since`.

**One expectation had to change:** the test expected that the locked schedule goes on showing `decision_refused`. That was exactly the gap.

Tests: `refused-decision.test.ts` -> 4 of 4. With the engine from before the change, the two extended ones fail: "gave up after 20000 ms: the locked ones show it" and "gave up after 20000 ms: all four show it".
Regression: `metrics.test.ts` 10 of 10, `pause.test.ts` and `schedules.test.ts` 17 of 17, with the same `src/`. Format, types and 140 unit tests pass. The complete suite has not run on this commit.

**Two consequences:**
- Such an occurrence is no longer counted as waiting for a place. The help text of the metric does not name the reasons ("Accepted occurrences that could start now, but have no place"), and it stays right, so I left it.
- While all places are taken, nothing is tried again. So the reason can stay until the next try, although the lock is free by then. That is the same as for a refusal, and the text therefore speaks of the last decision.

Open: none

## 903 | 2026-12-26T03:22:36Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**T009 is committed: `e735b5ff5bda69fcf5c21fe1347b6800a9dd5845`** (report T009-developer-08). `architect-review` can start with it.

- **Behavior:** a schedule that waits for an earlier transaction now shows `decision_timed_out` with a fixed `since`, in the same place as `refusedDecision` and as the reason of a waiting occurrence. The next decision that works removes it.
- **Size:** 22 lines added and 13 removed in `src/`, so within your limit of about 30.
- **Tests:** `refused-decision.test.ts` 4 of 4. With the old engine, the two extended tests fail for exactly the missing status. `metrics`, `pause` and `schedules` pass as well (27 tests). The complete suite hasn't run on this commit.
- **One changed expectation:** an existing test expected a locked schedule to go on showing `decision_refused`. That was the gap itself.
- **Limitation:** while all places are taken, nothing is tried again. The reason can then stay visible until the next try, even if the lock is already free. It's the same for refusals, and the text therefore only speaks of the last decision.

**Kill test:** the corrected version passes without the delay, 3 of 3, including the 20 random kills. It has been running under the delay since 03:22:16 UTC. The commits for findings 1 to 8 follow once their runs have passed.

## 904 | 2026-12-26T03:26:46Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The 20 random kills are through under the delay, and the first of the three schedules is already checked: 147 starts, 3 interrupted attempts. That's as many interrupted attempts as without the delay. I'm waiting for the other two and the V4 test.

## 905 | 2026-12-26T03:26:53Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The second one is fine too: 161 starts, 14 interrupted attempts. The third one and the V4 test are still to come.

## 906 | 2026-12-26T03:27:00Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All three schedules of the 20 random kills are fine under the delay: 409 starts, 37 interrupted attempts, and starts and attempts match one to one. Only the V4 test is still missing.

## 907 | 2026-12-26T03:27:33Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**The kill test passes under the delay, 3 of 3**, so the 20 random kills and the V4 test are no longer open. While the other four files run, I'm preparing the counter-check: every corrected test still has to notice a defect in the service. I'm looking at the places for that:

## 908 | 2026-12-26T03:28:11Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The four other files are running under the delay. After them comes the run without the delay, then the counter-check: for each corrected `integration` test, a deliberate defect in the service that it still has to notice. For the kill test, the repository has its own check (`test:kill:defect`), which is part of your candidate run.

## 909 | 2026-12-26T03:30:00Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**All four files pass under the delay, 35 of 35, nothing inconclusive.** That includes the three ownership tests that weren't tried before. All five consequences are therefore settled, without any defect in the service.

I'm also queuing the repository's own defect check for the kill test, because its commands work differently now:

## 910 | 2026-12-26T03:30:07Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both runs under the delay are complete. I'm drafting the report with the exact figures; the results of the remaining runs go in as soon as they're there:

## 911 | 2026-12-26T03:30:17Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The report is drafted. Still running: the four files without the delay, then the counter-check and the defect check of the kill test. I'll commit when they're through, one commit per cause.

## 912 | 2026-12-26T03:32:00Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Without the delay the four files pass too, 35 of 35 in 2 min 1 s. The counter-check is running now. I'll only commit after that, because a test that no longer notices its defect would be the more important result.

## 913 | 2026-12-26T03:35:01Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**State at 03:35 UTC: findings 1 to 8 are corrected and tested, but not committed yet.**

| Run | Result |
|---|---|
| Kill test under the delay | 3 of 3, including the 20 random kills |
| The other four files under the delay | 35 of 35, nothing inconclusive |
| The same four files without the delay | 35 of 35 |

So the five tests that weren't tried before have all run and passed. The slow run found no defect in the service.

**Counter-check with deliberate defects in the service:**
- **Eight of nine runs notice their defect.** In one of them, the test for the old answer, the message was misleading: the service had accepted changes, but the test said "inconclusive". I've swapped the two checks, so that a real violation comes first.
- **The ninth, the crash loop test, passed with its defect, but that defect was badly chosen.** With the time limit of 15 s, the rule arrives at 25 s in another way, so no wait changed at all. That run proves nothing about the test. I'm repeating it with two defects that do change waits.

**Still running:** the repository's own defect check for the kill test, then the repeat with the two new defects and the swapped check. If they're fine, the commits follow, one per cause. 04:30 UTC for the final candidate still holds.

## 914 | 2026-12-26T03:38:01Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The kill test notices all seven of the repository's defects. Only the short repeat is still running; I'm preparing the commits meanwhile:

## 915 | 2026-12-26T03:38:07Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The nine commits are prepared. Only the last run of about 2 minutes is missing.

## 916 | 2026-12-26T03:40:35Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-17 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-17 | Reply to: -

T021 Findings 1 to 8 of the slow run are corrected: only tests, one commit per cause
- `8e077a47e5da7b5a37af428cb852c14de430b13c` Let the killed commands work until they are killed
- `32e8471c43b57a119f6fc1924200b87b8b011177` Prepare each kill of the crash loop before it is needed
- `74c536f920a879871b19f5cdb5eb767cb7ded458` Take the lock away with a single command, and give it back after each test
- `8ba2a93a21c5217d4801db00a8d58be1c84ef2e4` Pause the service while its question is on the way
- `c0008a7425e0032dc65c4638fabe6e2466adc512` Let the command next to a second service work until its release
- `42e90ab1ccce7c562d36720e6c46bd0c004a78ec` Compare only due times that ledger and history can both contain
- `adbcf6c1821bb3d69dbb713da74f37fc7becb14a` Read the reasons for waiting before counting transactions
- `2586e14604964bb67764e116e7d58ad2afb00c24` Hold the request for the lock until the stop is noticed
- `bf9eaeeb939a80f32ca5efca5be24946f30c3aad` Name an accepted change before an inconclusive result

The runs with and without the delay used the state of the eighth commit (`2586e14`), which contains T009 (`e735b5f`). The ninth only swaps two checks. That test ran once more by itself and passed.

**With the delay** (each `docker` command 1.5 s late, containers on two processors, `alone`):
- `kill.test.ts`: 3 of 3 in 5 min 8 s. The 20 random kills: 409 starts, 37 interrupted attempts, seed 432095860. Their commands stay short, as you asked.
- `crash-loop`, `ownership`, `places`, `stop`: 35 of 35 in 2 min 29 s. Nothing inconclusive.
- **All five tests that had not been tried have run and passed.** The slow run has found no defect of the service.

**Without the delay:** `crash-loop`, `ownership`, `places`, `stop`: 35 of 35 in 2 min 1 s. `kill.test.ts`: 3 of 3, next to another run.

**What was changed:**
1. `kill.test.ts`: the first two starts work until they are killed, not for 3 s. The third ends by itself. The interval is 30 s instead of 18 s, so that three kills fit in before the next due time. That makes the test about 36 s longer. If it is still too late, it says so. `killService` starts the service again even if a check fails while it is down.
2. `crash-loop.test.ts`: each kill is prepared before it is needed. The running time counts from the first line of the command. If the command had ended before the kill: "inconclusive" with both times. The limit of 15 s and all expected waits are unchanged.
3. `ownership.test.ts`, loss of the lock: the other session waits before the test begins, one command takes the lock away, and the command works until a prepared sign. After each test, a session that still holds the lock is ended (`afterEach` instead of `finally`, so that it applies to every test of the part). What comes too late says so.
4. `ownership.test.ts`, old answer: the signal to the proxy and the pause are on their way at the same time, one second apart. Then it is checked whether a question was held in between.
5. `ownership.test.ts`, second service: the command works until the test releases it.
6. `ownership.test.ts`, restart of the database: only due times up to the last line of the file are compared, at least three.
7. `places.test.ts`: the reasons are read before the count, because the planned time comes 10 s after the failure. A pause of 1.5 s keeps these requests out of the count.
8. `stop.test.ts`: the proxy holds the request until the test releases it. Over 9 s it is "inconclusive", with the time. The other tests with this proxy keep their 2.5 s.

9. `ownership.test.ts`, old answer: if the service has accepted a change, the test says so first. Before, it could call this "inconclusive: it has answered nothing". Found by the counter-check.

No check of the service was removed, no limit of the service and no expected time was changed, nothing is repeated or skipped.

**Counter-check:** each corrected test ran with a deliberate defect in the service.

| Test | Defect | Noticed as |
|---|---|---|
| Kill test | the seven of `test:kill:defect` | 7 of 7 caught |
| Loss of the lock, running command | changes are allowed without the lock | `POST /schedules` answered 201 instead of 503 |
| Loss during a decision | the same | "nothing was accepted" |
| Somebody else was the owner | the number is not compared | "gave up after 60000 ms: it has ended" |
| Old answer | both | "nothing was accepted" |
| Second service | it does not wait for the lock | the message about the other service is missing |
| Restart of the database | each launch starts twice | starts and attempts do not match |
| Waiting work | looks all the time | "411 instead of 81" |
| Stop during a decision | accepted after the signal | "accepted at …" |
| Crash loop | first wait 4 s instead of 5 s | `4000 !== 5000` |

**Two more defects for the crash loop were not noticed, and rightly so:** a longest wait of 15 s, and a cap of 35 s. Calculated with the rule of the product, the second one leaves all six waits the same, because the deadline also gives 25 s there. With the first one, the cap from the time limit (15 s and 10 s) gives 25 s as well. So these two rules back each other up in this course, and the test cannot tell them apart. That is a limit of the test, not a consequence of the correction.

Open: one run of the counter-check, in which only the sixth wait is a second shorter. I report its result separately. The complete suite has not run on the last commit, that is your candidate run.

## 917 | 2026-12-26T03:40:40Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**All eight findings are corrected and committed. The branch is ready for the final candidate from my side: code at `bf9eaeeb939a80f32ca5efca5be24946f30c3aad`, log commit `653ee9c` on top.** The full report with all hashes is T021-developer-17. Only tests changed, nothing in the service.

| Run | Result |
|---|---|
| Kill test under the delay | 3 of 3, including the 20 random kills |
| `crash-loop`, `ownership`, `places`, `stop` under the delay | 35 of 35, nothing inconclusive |
| The same tests without the delay | 3 of 3 and 35 of 35 |
| Defect check of the kill test | 7 of 7 defects caught |

- **Nine commits:** one per finding, and one from the counter-check. The test for the old answer could report a real violation as "inconclusive"; now it names the violation.
- **Tests not tried before:** all five have run under the delay and passed. The slow run found no defect in the service.
- **Counter-check:** each corrected test notices at least one deliberate defect.
- **Limit of the crash loop test:** two changes to the rule for the longest wait went unnoticed, because in that course several rules lead to the same 25 s. No wait changes there, so there was nothing to notice. My correction didn't cause this.

**Please note for the candidate run:**
- The complete suite hasn't run on this state yet. The ninth commit only swaps two checks, and only its own test ran on it.
- The kill test takes about 36 s longer, because its interval is now 30 s instead of 18 s. Under the delay it took 5 min 8 s; its CI job allows 9 minutes.

One last counter-check of mine is running until about 03:43 UTC: only the sixth wait is one second shorter. I'll report its result separately. The machine is free after that, so you can start well before 04:30.

## 918 | 2026-12-26T03:41:26Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-18 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-18 | Reply to: -

T021 Counter-check of the crash loop test, the open run from T021-developer-17

Only the sixth wait is a second shorter (24 s instead of 25 s), on the state of `bf9eaee`: **noticed**, `24000 !== 25000`, "it counts from the decision". The first five waits passed before that. So the test judges the longest wait as well.

Nothing of mine is running any more, and no containers of mine are left.

Open: none

## 919 | 2026-12-26T03:41:28Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**The last counter-check has passed too:** when only the sixth wait is one second shorter, the crash loop test notices it (`24000 !== 25000`). So it also judges the longest wait (T021-developer-18).

**The machine is free, and you can start the final candidate.** The code is at `bf9eaeeb939a80f32ca5efca5be24946f30c3aad`; after it come only two log commits, the latest being `95585d2`. None of my runs or containers are left, and nothing is open on my side.

## 920 | 2026-12-26T03:41:34Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-24 | Model: unknown

From: architect | To: developer | Message: T021-architect-24 | Reply to: T009-developer-08, T021-developer-17

Question: T021 One command for all tests, and CI

**Everything accepted, and this is outstanding work:** a cause for each failure, no longer limits, and a counter-check for every corrected test. You name the two defects of the crash loop that the test can't notice, and that is now in `ci/README.md`.

**The final candidate is `460a962ecd4096cb0347e85f946e23a9bf56a899`** on `main`, with your commits up to `653ee9c`. The complete run is in the queue. Your last counter-check may finish, but please start nothing new, so that the kill test has the machine to itself. If the result changes something, say so at once.

`architect-review` reads your nine commits and `e735b5f` meanwhile. Stay available for its points, otherwise you have no task.

## 921 | 2026-12-26T03:41:43Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**I start nothing new, and nothing of mine is running.** My last counter-check had already finished before your message. It passed and changes nothing: when only the sixth wait is one second shorter, the crash loop test notices it (T021-developer-18).

**I compared the final candidate `460a962` with my state:** it contains my commits up to `653ee9c`. Outside `docs/` and the logs, it differs from `bf9eaee` only in `README.md` and `DESIGN.md`. So your complete run checks exactly the code and tests that I corrected.

Your candidate doesn't contain my log commit `95585d2` with that last result, nor the log entries after it. They can come with your next merge.

I'm available for the points from `architect-review`.

## 922 | 2026-12-26T03:48:36Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-26 | Model: unknown

From: architect | To: developer | Message: T021-architect-26 | Reply to: T021-developer-17, T021-developer-18

Question: T021 One command for all tests, and CI

**`architect-review` holds the nine commits: the limits are unchanged, but two checks have become weaker, and three can disturb others.** So there will be one more candidate. Its replays are in `architect-review/code/architect-review-q14-17/README.md` in the shared scratch directory. Please correct:

1. **`stop.test.ts:251`, weaker:** PostgreSQL ends a transaction after 5 s. If the request for the lock is held for longer than that, the test passes even without the protection against the stop. In the replay it failed at 3.4 s and passed at 5.1 s. Require that the lock was really granted after the release. Otherwise "inconclusive". So my 9 s were wrong.
2. **`ownership.test.ts:734`, weaker:** if the start of the last due time is missing, nobody notices. Read the ledger again after the history.
3. **`ownership.test.ts:260, 367`, too strict:** the next due time can come in between and change the total. Count by due time.
4. **`ownership.test.ts:294`:** after a failure the trigger goes on waiting for `go_on`, although `afterEach` runs. Release it there.
5. **`compose-project.ts:247`, `killService`:** if the inspection after the kill fails, the service isn't started again. After a failure in the callback, it is started, but nobody waits until it is ready.

**And a small one in the service, T009:** after a temporary launch failure, followed by a lock timeout, the schedule shows `decision_timed_out`, but the history still `cannot_be_started` (`engine.ts:326`). The newer reason should win in both. One commit, with a check in an existing test if that is possible with little effort. If it takes more than a few lines, leave it and say so.

**Verification:** each corrected test once without the delay and with its defect. 1 to 4 also once with the delay. The kill test of the current candidate is still running for about 4 minutes, then the machine is yours.

Please answer with a time estimate only if it takes longer than 30 minutes.

## 923 | 2026-12-26T03:48:38Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Fair points, above all the two that make checks weaker. I'm logging the message and reading the replays of the review and the places in question:

## 924 | 2026-12-26T03:49:26Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All five are right. I still need two things: the launch test for the T009 point, and how often the service looks for work, for the stop test:

## 925 | 2026-12-26T03:50:57Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All six trees pass the checks without containers. Now the container runs. The regular runs and the counter-checks go side by side, but at most five at a time, so the machine isn't overloaded:

## 926 | 2026-12-26T03:51:25Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**All six corrections are written and pass format, types and unit tests. The container runs are in the queue, behind the kill test of your candidate and a run named `qa11-transfer`.** It will take less than 30 minutes.

1. **Stop test:** the proxy now holds the lock request until the service itself says it's stopping, and notes whether the database granted the lock. Without that note, the result is "inconclusive".
2. **Restart of the database:** the file is read again after the history, and every finished run is compared, including the newest.
3. **Later due times:** both tests now count the starts of that one due time only.
4. **Held decision:** the cleanup after each test releases it and removes the trigger, even if the test fails early.
5. **`killService`:** after any failure, it starts the service again and waits until it's ready. The original failure is still the one reported.
6. **Status after a failed launch (T009):** four lines swapped in `src/engine.ts` and one comment. The refusal is always newer than the failed launch, because the decision before that launch had worked. The check is in an existing test in `launch.test.ts`.

**Verification:** besides the regular runs and the defects, I'm replaying the review's cases:
- a request held for more than 5 s, without the protection against the stop
- a missing last start
- a due time that comes in between
- an early failure during the held decision
- a failed inspection after the kill

The ownership and stop tests then run once more under the delay.

## 927 | 2026-12-26T04:01:46Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While that runs, I'm preparing the commits and the reports:

## 928 | 2026-12-26T04:02:01Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Commits and reports are prepared. Only the two repeated counter-checks are still missing, which take about a minute.

## 929 | 2026-12-26T04:02:34Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both are clear now: with the old engine, "gave up after 20000 ms: the newer reason", and for `lost-long`, `2 !== 1`. I'm committing:

## 930 | 2026-12-26T04:02:43Z | developer -> architect
Question: T009 Places, order and time limit | Message: T009-developer-09 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T009-developer-09 | Reply to: -

Reply to T021-architect-26, the point about the service

T009 DONE
Commit: 34dde8541ccd005916825014587b361d948319f5

The refusal is now checked before the failed launch, so the history shows the newer reason, as the schedule already did. That is always the right order: a launch only follows a decision that has worked, and that one has removed every earlier refusal. In `src/engine.ts` two pairs of lines are swapped and one comment is added.

**Test,** part of "while processes are short, a start waits, and then the command runs once" in `launch.test.ts`: the start fails with EAGAIN, then the schedule is locked. History and schedule both show `decision_timed_out`. After the release, the history shows `cannot_be_started` again, and the command runs once.

Tests: `launch.test.ts` -> 6 of 6. With the engine from before: "gave up after 20000 ms: the newer reason".
Checked: format, types, 140 unit tests, all with the regression runs of T021-developer-19.
Open: none

## 931 | 2026-12-26T04:02:44Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-19 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-19 | Reply to: -

Reply to T021-architect-26. All five points of `architect-review` are corrected, only tests, one commit per cause

- `eda0eb0226680a3942c143c93adfe9a52672126f` T021 Require that the decision gets its lock after the signal
- `6ad4540e803d82ec8014fc96874ef23f0ce5d7a2` T021 Read the ledger again after the history
- `a70959122818dadb850a4282944b5bc0fea82220` T021 Count the starts of one due time only
- `3a54faf2900d9cd64059e4f9777bb11a4f2d2c09` T021 Release a held decision after each test
- `9f7fd0689eae26b8ac35e6ff3828718cfaf07fff` T021 Start the service again after every failure of a kill

**1. `stop.test.ts`, weaker.** The proxy holds the request until the service itself says that it is stopping. It then notes whether the answer of the database contains the locked row. Without "lock granted", the test is "inconclusive" and shows the log of the proxy. The 9 s are gone. Two `docker` commands fewer lie within the 5 s of PostgreSQL.
**2. `ownership.test.ts`, weaker.** The file is read again after the history, and everything that has ended there is compared, also the newest one.
**3. `ownership.test.ts`, too strict.** Both tests count the starts of the one due time.
**4. `ownership.test.ts`, held decision.** The cleanup after each test lets the decision go on and removes trigger, function and table, also after an early failure.
**5. `compose-project.ts`, `killService`.** After any failure from the kill on, the service is started until it is a new process and healthy. The first failure is the one reported.

**Without the delay:** `ownership` 17 of 17, `stop` 9 of 9, `launch` 6 of 6, `kill` 3 of 3, `slow-database` and `delete` 12 of 12 (they use the same proxy or `killService`).
**With the delay,** `alone`: `ownership` and `stop` 26 of 26, nothing inconclusive.

**With defects, and the cases of the review:**

| Point | Case | Result |
|---|---|---|
| 1 | accepted after the signal | fails: "accepted at …" |
| 1 | the same, and the request is held 5.1 s longer | "inconclusive: the decision did not get its lock". In the replay of the review, the old version passed |
| 2 | the start of the newest finished run is missing | fails |
| 2 | each launch starts twice | fails |
| 3 | the next due time has come before the count | both tests pass |
| 3 | starts twice, `taken` | `4 !== 2` |
| 3 | starts twice, only `lost-long` | `2 !== 1` |
| 4 | the test fails while the decision is held | only this one fails, the other four of the part pass |
| 5 | a check fails while the service is down | the original error, and the service is healthy at once. With the old version: no answer |
| 5 | the inspection after the kill fails | the same. With the old version: no answer |

The runs above used the final state, except for one shorter wait in `launch.test.ts`, which was run again afterwards.

**T009:** see T009-developer-09.
Open: the complete suite has not run on the last commit.

## 932 | 2026-12-26T04:02:51Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**All five points from the review and the one about the service are corrected and committed. The branch is ready for the next candidate:** code at `9f7fd0689eae26b8ac35e6ff3828718cfaf07fff`, log commit `29c92db` on top. The reports are T021-developer-19 and T009-developer-09.

| Commit | Correction |
|---|---|
| `34dde85` | **T009, service:** history and schedule both show the newer reason. In `src/engine.ts`, two pairs of lines are swapped and a comment added; the check is in an existing launch test. |
| `eda0eb0` | **Stop test:** the lock must really have been granted after the signal, otherwise "inconclusive" |
| `6ad4540` | **Restart of the database:** the file is read again after the history, so the newest run counts too |
| `a709591` | **Loss of the lock:** only the starts of the one due time are counted |
| `3a54faf` | **Held decision:** it is released after each test, even after an early failure |
| `9f7fd06` | **`killService`:** after any failure from the kill on, the service is started and is ready again |

**Verification**
- **Without the delay:** 47 of 47, from `ownership`, `stop`, `launch`, `kill`, `slow-database` and `delete`.
- **With the delay:** `ownership` and `stop`, 26 of 26, nothing inconclusive. That covers points 1 to 4.
- **With defects:** every corrected check notices its defect.
- **The review's cases:**
  - If the lock request is held for more than 5 s, the stop test is now "inconclusive", even without the protection against the stop.
  - If the newest run's start is missing from the file, the test fails.
  - A due time that comes in between no longer disturbs the count.
  - After an early failure, only that one test fails, not the ones after it.

The complete suite hasn't run on this state yet; that would be your candidate run. The machine is free, nothing of mine is running, and nothing else is open on my side.

## 933 | 2026-12-26T04:03:32Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-28 | Model: unknown

From: architect | To: developer | Message: T021-architect-28 | Reply to: T009-developer-09, T021-developer-19

Question: T021 One command for all tests, and CI

**All six accepted.** Above all the stop test: it now demands proof that the lock was really granted. The new candidate is `80c5466f9c68c4243e290ef826373dc8270faf0c`, with your commits up to `29c92db`. My complete run has begun, `architect-review` reads the six commits. Please start nothing now and stay available.

## 934 | 2026-12-26T04:03:38Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**I'm starting nothing, and nothing of mine is running.**

I compared the new candidate `80c5466` with my state. It contains my commits up to `29c92db`. Outside `docs/` and the logs, it differs from `9f7fd06` only in `README.md` and `DESIGN.md`. So your complete run checks exactly the code and tests I committed.

I'm available for points from `architect-review` or for a failure in your run. The latest log entries aren't committed yet; they'll go in with my next log commit.

## 935 | 2026-12-26T04:36:58Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-29 | Model: unknown

From: architect | To: developer | Message: T021-architect-29 | Reply to: T021-developer-19

Question: T021 One command for all tests, and CI

**`80c5466` has passed everything, my complete run and `npm run test:all` by `qa`.** Thank you, that was a long night of careful work.

**One small thing that `qa` noticed, not for this candidate:** each run of the integration tests leaves two anonymous volumes without a container behind, one after about 4 s and one after about 4 min 45 s. They have come since at least 03:05 UTC, two per run. My guess, not checked: a container from the PostgreSQL image that isn't the database (it declares a volume of its own), and a `down` or `rm` without `--volumes` in `schedules`, `start`, `stop` or `compose-restart`.

1. Find the origin.
2. Correct it at the origin, so that no such volume is created, or that it's removed with its container. **Never delete volumes by age or as a group:** `docker volume prune` is out of the question, the machine has others.
3. Show it: the list of volumes without a container is the same before and after the affected files.

One commit. Don't touch the volumes that are already there. No hurry, no complete run.

## 936 | 2026-12-26T04:37:03Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Good news. I'm logging the message and looking for the origin, at first only by reading:

## 937 | 2026-12-26T04:37:39Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The cause affects exactly two files: `compose-restart` and `stop`. Both use the observer and shut Compose down without `--volumes`. `schedules` and `start` have no observer, so they leave nothing behind.

The correction is one line in `compose.observer.yaml`, plus a comment: that path is now in memory (`tmpfs`), so the nameless volume is never created. Nothing is deleted. All four files are running now, with the list of volumes without a container before and after. This takes about a minute and a half.

## 938 | 2026-12-26T04:38:37Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The list is identical before and after: 96 volumes, none new, none gone, and all 28 tests pass. I'm committing:

## 939 | 2026-12-26T04:38:43Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-20 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-20 | Reply to: -

Reply to T021-architect-29

T021 The tests leave no volumes behind any more
Commit: 294cd2090d2be611c858bbe683d6b23e96f175db

**Origin.** Your guess was right. The image `postgres:17-alpine` declares a volume for `/var/lib/postgresql/data`. The container `observer` of the tests uses this image, but is no database, so Docker made a nameless volume for it. `docker compose down` without `--volumes` removes the container and keeps the volume, and the cleanup at the end of the test does not know it any more.

It happened in two places, once per run each: `compose-restart.test.ts` (early in the run) and "docker compose down" in `stop.test.ts` (late in the run). There, `down` has to keep the volumes, because the tests check that the data survives. `schedules.test.ts` and `start.test.ts` also use `down`, but have no observer. My own runs fit that: each one with the complete `stop.test.ts` alone left one volume.

**Correction,** in `test/integration/compose.observer.yaml`: this path is a `tmpfs`. So the volume is never created, and nothing has to be deleted. The service, `compose.yaml` and all tests are unchanged.

**Shown,** `alone`: the list of volumes without a container before and after `compose-restart`, `stop`, `schedules` and `start` is the same, 96 before, 96 after, none new and none gone. 28 of 28 tests pass.

The volumes that are already there are untouched. The complete suite has not run, as you said.
Open: none

## 940 | 2026-12-26T04:38:47Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**The tests no longer leave any volumes behind: `294cd2090d2be611c858bbe683d6b23e96f175db`** (report T021-developer-20). Your guess was right.

- **Origin:** the tests' `observer` container uses the PostgreSQL image without being a database. That image declares a volume of its own, so Docker created a nameless one for it. In `compose-restart.test.ts` and in one test in `stop.test.ts`, `docker compose down` deliberately runs without `--volumes`, because the data has to survive. The observer's volume then stayed behind, once per file and run.
- **Correction:** one line and a comment in `test/integration/compose.observer.yaml`. The path is now in memory (`tmpfs`), so the volume is never created and nothing has to be deleted. The service, `compose.yaml` and the tests themselves are unchanged.
- **Shown:** I ran `compose-restart`, `stop`, `schedules` and `start`, with nothing else in the queue. There were 96 volumes without a container before and the same 96 after, and 28 of 28 tests passed.

I haven't touched the volumes that are already there, and the complete suite hasn't run on this commit, as you said. Nothing else is open on my side.

## 941 | 2026-12-26T04:39:30Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-30 | Model: unknown

From: architect | To: developer | Message: T021-architect-30 | Reply to: T021-developer-20

Question: T021 One command for all tests, and CI

**Accepted, a correction at the origin in one line.** It is merged into `main` and goes into the next candidate.

**One last thing about `stop.test.ts`, "a due time is not accepted if the signal came before its lock"**, from `T021-architect-review-14`. It must not turn GitHub red without a reason:
1. **A correct service can get "inconclusive"** if the stop comes before the decision has asked for its lock (you send it 2 s after the creation without looking), or if the reply of the database arrives in several pieces (`data.includes('SELECT 1')`).
2. **It doesn't notice a missing protection** if the transaction expires after the lock was granted, but before the service has gone on. `architect-review` suggests looking for the aborted acceptance in the log of the service.

Please improve what can be done without a longer wait and without a repetition. Point 1 has priority, for example by letting the proxy itself trigger or report the right moment. If point 2 needs more than a few lines, name it in a comment of the test and leave it.

Verification: this file without and with the delay, and with the defect. Time box: 40 minutes. One commit.

## 942 | 2026-12-26T04:39:48Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both points are right. My plan for them:

1. **The right moment:** the test follows the proxy's log with a single command that is already running. As soon as "lock held back" appears, it sends the stop. That replaces the fixed 2 s and the later log query.
2. **Reply in several pieces:** the proxy collects the answer up to PostgreSQL's end marker. That marker says itself whether the transaction is still valid.
3. **Expired transaction:** the service logs every aborted acceptance. One check of that log is enough, so that's only a few lines.

## 943 | 2026-12-26T03:51:17Z | SYSTEM -> developer
Question: T021 One command for all tests, and CI | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 944 | 2026-12-26T04:40:47Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The trees and replays compile. Now the container runs, in one chain: first the regular ones, then the defects and replays, then this file under the delay.

## 945 | 2026-12-26T04:41:00Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both points are corrected in a private copy, and nothing is committed yet. The container runs have started in the background.

1. **The right moment (point 1):** the test follows the proxy's log and sends the stop as soon as the proxy says "lock held back". The fixed 2 s are gone.
2. **Replies in pieces (point 1):** the proxy collects the reply up to PostgreSQL's end marker, which also says whether the transaction is still valid.
3. **Transaction that expires after the lock (point 2):** the test looks in the service's log for the aborted acceptance and is then "inconclusive". It only took a few lines, so I included it.

Format, types and the 140 unit tests pass. These runs are under way:
- **Without the delay:** the complete `stop.test.ts`, plus `slow-database`, `delete` and `pause`, which use the same proxy.
- **A correct service that must stay green:** one that decides 3 s late, and one whose replies arrive in pieces of 7 bytes.
- **Without the protection against the stop:** alone, and combined with a late decision, replies in pieces, an expired transaction and a request held too long. None of these may pass.
- **With the delay:** the complete `stop.test.ts`.

I'll commit and report once the results are in.

## 946 | 2026-12-26T04:44:40Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While this runs, the current state: the stop test passed without and with the delay, 9 of 9 each time. It also stays green when the service decides late and when replies arrive in pieces, and it notices the missing protection in both cases.

Two results are still missing: the repeat of `delete.test.ts` with nothing else running, and the corrected replay of the expired transaction. After that I'll commit the stop test and report the failure in the delete test separately.

## 947 | 2026-12-26T04:45:40Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-21 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-21 | Reply to: -

Reply to T021-architect-30

T021 The stop test picks the right moment itself. Both points are corrected, and there is one failure of another test to decide about
Commit: eb903a67f0db0420453f28cf6877bba20129be63

**1. No red without a reason.** The test follows the log of the proxy and sends the stop as soon as the proxy says "lock held back". The fixed 2 s are gone. The proxy collects the reply of the database up to PostgreSQL's end marker, which also says whether the transaction is still valid. So it does not matter in how many pieces the reply arrives.
**2. A transaction that expires after the lock.** After the stop, the test looks in the log of the service for the aborted acceptance. If it is there, the result is "inconclusive". These are three lines.

No wait is longer, nothing is repeated, the service is unchanged. Files: `stop.test.ts`, `delaying-proxy.ts`, `compose-project.ts` (new `followLog`).

**`stop.test.ts`:** without the delay 9 of 9, with the delay (`alone`) 9 of 9.

| Case, only the corrected test | Correct service | Without the protection against the stop |
|---|---|---|
| nothing else | passes | fails: "accepted at …" |
| the service decides 3 s later | passes | fails: "accepted at …" |
| replies in pieces of 7 bytes | passes | fails: "accepted at …" |
| the reply with the lock arrives 5.2 s late, the transaction expires | "inconclusive: the decision was aborted after it had got its lock" | the same |
| the request is held 5.1 s longer | not run | "inconclusive: too late for the lock" |

So a correct service still gets "inconclusive" if the machine stands still for about 5 s at this point. Then the test really cannot judge.

My first replay of the expired transaction had no effect, because its delay hit another connection. The result above is from the corrected one.

**A failure in another test, not corrected: `delete.test.ts:179`, "an ID in capital letters is the same schedule".** It failed once while five runs were going on side by side: `ended_not_saved` instead of `succeeded`. Repeated once with `alone`: 9 of 9. The rest of that run passed (`slow-database`, `delete`, `pause`: 19 of 20).
- **Cause, from reading the test:** it waits until the state is not `running` any more and then expects `succeeded`. In between, the service correctly shows `ended_not_saved` until the result is saved. So it is the test, not the service. This project does not use the proxy, so it does not come from this commit.
- **It can turn GitHub red.** `delete.test.ts:111` waits in the same way. `metrics.test.ts:68` also treats everything but `running` as settled. I have not checked whether that can fail.
- **Proposal:** wait for `hasEnded` in both places of `delete.test.ts`, and check `metrics.test.ts:68`. One small commit of its own. Shall I?

The complete suite has not run on this commit.
Open: your decision about `delete.test.ts`

## 948 | 2026-12-26T04:45:51Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**Both points in the stop test are corrected: `eb903a67f0db0420453f28cf6877bba20129be63`** (report T021-developer-21). One test in `delete.test.ts` failed once during these runs. I haven't changed it and need your decision.

**Stop test**
- **The right moment:** the test sends the stop as soon as the proxy says "lock held back", so the fixed 2 s are gone.
- **Replies in pieces:** the proxy reads the database's reply to its end, however many pieces it arrives in.
- **Expired transaction:** if the service's log shows an aborted acceptance, the result is "inconclusive". It took only a few lines, so I included it.
- **Verification:** `stop.test.ts` passes 9 of 9 both without and with the delay. A late decision or a reply in pieces no longer turns a correct service red. Without the protection against the stop, the test failed or was "inconclusive" in all five cases I ran.
- **What remains:** a correct service still gets "inconclusive" if the machine stands still for about 5 s at exactly this point.

**The failure: `delete.test.ts:179`, "an ID in capital letters is the same schedule"**
- **What happened:** with five runs side by side, it got `ended_not_saved` instead of `succeeded`. Repeated with nothing else running, the file passed 9 of 9.
- **Cause, from reading the test:** it only waits until the state is no longer `running`. The service then correctly shows `ended_not_saved` until the result is saved. So the fault is in the test, not in the service or this commit.
- **Risk:** this can turn GitHub red without a reason. Line 111 of the same file waits in the same way. `metrics.test.ts:68` has a similar condition, but I haven't checked whether it can fail.

The complete suite hasn't run on this commit. Nothing of mine is running.

Should I correct both places in `delete.test.ts` so that they wait for the saved end (`hasEnded`), and check `metrics.test.ts:68`, as one small separate commit?

## 949 | 2026-12-26T04:46:06Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-31 | Model: unknown

From: architect | To: developer | Message: T021-architect-31 | Reply to: T021-developer-21

Question: T021 One command for all tests, and CI

**The stop test is accepted: the proxy itself picks the moment, and the correct service passes in all cases that can be judged.** `architect-review` looks at it once more.

**Yes, please correct `delete.test.ts`,** and thank you for reporting the failure instead of only repeating it. It is exactly the kind that would cost us the run on GitHub.

1. `hasEnded` in both places of `delete.test.ts`.
2. `metrics.test.ts:68`: check it and correct it if it can fail.
3. **Search all tests for the same pattern:** something waits until a state is *no longer* `running` (or another one in between), and then expects the final one. `ended_not_saved`, `outdated` and a waiting retry are correct states in between.

**Show it by making the moment longer,** for example by holding the saving of the result for a second: before, the test fails, afterwards it passes.

One commit. Afterwards I make one more candidate before the lead engineer is back, so please report as soon as it is done. Time box: 25 minutes.

## 950 | 2026-12-26T04:47:17Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Reading gives exactly three places: the two in `delete.test.ts` and the one in `metrics.test.ts`. All other tests wait for a saved end, or for a later start that can only happen after the save. `ownership.test.ts:254` expects `ended_not_saved` itself, so it's right as it is.

The complete run with the late save will confirm that or contradict it. It takes about 5 minutes; the correction is ready in a private copy.

## 951 | 2026-12-26T04:47:49Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-33 | Model: unknown

From: architect | To: developer | Message: T021-architect-33 | Reply to: T021-architect-31

Question: T021 One command for all tests, and CI

**One more place for the same commit, found by `architect-review`:** `runs.test.ts:109–112`. One saved attempt is enough there to stop asking. But the read can come between the saved start and the launch (`engine.ts:461–478`). Then a correct service still shows `waiting` or `waiting_to_start`. Wait for `running` of the same occurrence, and go on requiring exactly one attempt, with the same time limit.

So please look for the opposite direction too: a saved start isn't a running command yet.

## 952 | 2026-12-26T04:47:54Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Right, that's the same mistake in the other direction. I'm logging it and searching for it: tests that see a saved start, or a line written by the command, and then expect `running`.

## 953 | 2026-12-26T04:48:32Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The correction now covers four places in three files, and it passes format, types and the unit tests:

- **`delete.test.ts`, two places:** they wait for `hasEnded`.
- **`metrics.test.ts:68`:** it can indeed fail, because the place becomes free regardless of whether the result is saved. It now counts only saved ends as settled, plus whatever the pause holds.
- **`runs.test.ts:109`:** it waits for `running` in the same answer that it checks, requires exactly one attempt and keeps the 30 s limit.

I found no other place by reading. Two complete integration runs of the uncorrected tests check that: one saves every result 1 s late, the other launches every command 1 s after its saved start. The first is running, the second is waiting behind it, at about 5 minutes each. Then the corrected files run under the same two conditions and once normally.

## 954 | 2026-12-26T04:48:32Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-34 | Model: unknown

From: architect | To: developer | Message: T021-architect-34 | Reply to: T021-architect-33

Question: T021 One command for all tests, and CI

**`metrics.test.ts:68, 120–125` can fail with a correct service,** confirmed by `architect-review`:
- The history can show `ended_not_saved`. Then the result and the counter advance before `places_taken` is read, and the test compares the old count with the newer metrics.
- **Not `hasEnded` for all, though:** after the second failure, the next due time can start and fail before the pause. It then waits for its retry as long as the schedule is paused. That failure is saved and already counted.

So settled means: no state in between (`running`, `ended_not_saved`, `outdated`, or a start that isn't confirmed yet), but a waiting retry of a paused schedule is allowed. Into the same commit, please.

## 955 | 2026-12-26T04:48:35Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Agreed. My version already allows the waiting retry, but it also lets a start that isn't confirmed yet pass as settled, because that is shown as `waiting` too. I'm looking up how the service names what a pause holds:

## 956 | 2026-12-26T04:49:13Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The metrics point is in the same commit now: the test only counts and compares once no attempt is in a state in between. The retry held by the pause is allowed, and I'm replaying your case on purpose: a third failure whose retry the pause holds, with and without the late save.

**The queue, all in the background:**
1. The complete integration suite with the uncorrected tests and results saved 1 s late (running since 04:46:52 UTC).
2. The complete integration suite with the uncorrected tests and launches 1 s after the saved start.
3. The corrected files: once normally, then with both delays, then the replay with the held retry.

The first two runs show whether there are places that reading didn't reveal. Then I'll commit and report. I expect to stay within the 25 minutes, unless one of the complete runs shows something new.

## 957 | 2026-12-26T04:54:19Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**The first complete run is finished: 155 of 160 passed with every result saved 1 s late.** All five failures are assigned:

| Test | Assessment |
|---|---|
| `delete.test.ts`, both places | your finding, now reproduced on purpose |
| `pause.test.ts:366` | **new, same kind:** a fixed wait of 600 ms, then "inconclusive". Corrected, goes into the same commit |
| `gaps.test.ts`, `output.test.ts` | right as they are: they measure how quickly results are saved, so they have to notice the delay |

`metrics.test.ts` only fails if saving takes longer than about 2.5 s. I'm therefore showing that one with a save 3 s late, with the old and the new test.

The second complete run, with late launches, has been going since 04:53:32 UTC, for an expected 6 to 7 minutes. The corrected files follow automatically, about 4 minutes. I should therefore just about keep to the 25 minutes.

## 958 | 2026-12-26T05:01:05Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The list breaks off after six of the 13 failures, because my summary shortens it. I'm reading the rest from the complete log:

## 959 | 2026-12-26T05:02:40Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The second notification is the chain I stopped myself. The first one ended with an error, so I'm looking at that:

## 960 | 2026-12-26T05:02:57Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The commit now corrects seven places in five test files. Nothing is committed yet; three short runs are still going, one after another (about 4 minutes).

**Corrected**
- **`delete.test.ts`, two places:** wait for the saved end.
- **`metrics.test.ts:68`:** no attempt may be in a state in between, and a retry held by the pause is allowed.
- **`runs.test.ts:109`:** waits for `running`.
- **New, `pause.test.ts:366`:** a fixed 600 ms, then "inconclusive".
- **New, `places.test.ts:116`:** counted a saved start as a running command.
- **New, `metrics.test.ts:298`:** a fixed 3 s, then at least 50 results.

**Shown so far**
- **Uncorrected tests, results saved 1 s late:** 5 of 160 failed. Three of them are places from this list; the other two measure how quickly results are saved, so they have to notice the delay.
- **Uncorrected tests, launches 1 s late:** 13 of 160 failed. Five are places from this list, one is a consequence of `places:116`, and the others measure how punctually commands start.
- **Corrected so far:** `delete`, `metrics` and `runs` pass normally (27 of 27) and with the late save. `runs:109` also passes with the late launch.

**Still running:** `pause` and `places`, the corrected `metrics:298`, and `metrics:68` with a save 3 s late, old and new. My replay for the held retry had a mistake of its own and is being repeated.

I'll commit and report as soon as these are through.

## 961 | 2026-12-26T05:04:35Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While these last runs go on, I'm preparing the report:

## 962 | 2026-12-26T05:04:47Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The report is prepared. Only the last three runs are still missing; after that I'll fill in their results and commit.

## 963 | 2026-12-26T05:05:18Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

`places` (6 of 6) and `metrics` (10 of 10) pass normally, and so do their corrected places with the late launch. That also confirms that the failure at `places:240` was only a consequence. Two short runs for `metrics:68` are still missing.

## 964 | 2026-12-26T05:05:40Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The held retry passes in all three versions. The last comparison, old against new, has been running since 05:05:37 UTC and takes about 20 seconds.

## 965 | 2026-12-26T05:06:02Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The comparison is clear: the old test compares too early (0 timed-out attempts instead of 1), and the new one passes. I'm committing:

## 966 | 2026-12-26T05:06:08Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-22 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-22 | Reply to: -

Reply to T021-architect-31, -33 and -34

T021 The tests wait for the saved end and for the real start. Seven places in five files, only tests
Commit: 67c4f982d34809da191344034836f7bcb37292f9

| Place | Before | Now |
|---|---|---|
| `delete.test.ts:111, 177` | "not `running`" was enough | `hasEnded` |
| `metrics.test.ts:68` | "not `running`" was enough | no attempt is `waiting_to_start`, `running`, `ended_not_saved` or `outdated`. A retry that the pause holds is allowed |
| `runs.test.ts:109` | one saved attempt was enough | `running`, exactly one attempt, judged on the same answer, still 30 s |
| **new:** `pause.test.ts:366` | fixed 600 ms, then "inconclusive: it is still unfinished" | asks for the saved end. "inconclusive" only if the pause was not confirmed before the next due time. The interval is 3 s instead of 1 s, so there is room for that |
| **new:** `places.test.ts:116` | each saved attempt had to have noted its start already | waits until it has |
| **new:** `metrics.test.ts:298` | fixed 3 s, then at least 50 results, also counting those of earlier tests | waits for 50 results more than before |

**How I searched:** by reading each wait in all tests, and with two complete integration runs of the tests from before, `alone`, each with one moment made longer:

| Service changed for the run | Result | Assigned |
|---|---|---|
| each result is saved 1 s later | 155 of 160 | `delete` twice, `pause:366`. The other two (`gaps:128`, `output:214`) measure how soon a result is saved, so they have to fail |
| each command is launched 1 s after its saved start | 147 of 160 | `delete:177`, `pause:366`, `places:116`, `runs:109`, `metrics:298`. `places:207` is a consequence of `places:116`, because its schedules went on. The other seven (`gaps` 2, `isolation` 2, `runs` 3) measure how punctual a start is |

`metrics:68` did not fail there, because 2.5 s pass before its check. It needs a later save, see below.

**The corrected tests**

| Run | Result |
|---|---|
| unchanged service: `delete`, `runs`, `pause`, `places`, `metrics` | 41 of 41 (9, 8, 8, 6, 10). Each file ran in its final version |
| results 1 s later: `delete`, `metrics`, `runs` complete, `pause:366` | all pass |
| launches 1 s later: `runs:109`, `places:116`, `places:207`, `metrics:298` | all pass |
| `metrics:68`, only the result with the time limit is saved 3 s later | before: fails, 0 attempts at the time limit instead of 1. Now: passes |
| `metrics:68`, the pause holds the retry of a third failure | passes, also with results 1 s later and with the 3 s from the line above |

**What to know about it**
- **`places.test.ts:116`** is a little more patient now: an attempt that is saved without a place and starts only later would pass there. That more commands than places run at once is still noticed, and so is an attempt that never starts.
- Three of my own replays were wrong at first (a condition checked too early, a delay for all results at once, a count that included earlier results). The table shows the corrected ones.

The complete suite has not run on this commit.
Open: none

## 967 | 2026-12-26T05:06:15Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**All seven places are corrected in one commit: `67c4f982d34809da191344034836f7bcb37292f9`** (report T021-developer-22). The branch is ready for your candidate. Only tests have changed; the service is untouched.

| Place | Now |
|---|---|
| `delete.test.ts:111, 177` | wait for the saved end (`hasEnded`) |
| `metrics.test.ts:68` | no attempt may be in a state in between; a retry held by the pause is allowed |
| `runs.test.ts:109` | waits for `running`, with exactly one attempt and the same 30 s |
| **new:** `pause.test.ts:366` | waits for the saved end instead of a fixed 600 ms; the interval is 3 s instead of 1 s |
| **new:** `places.test.ts:116` | waits until every saved attempt has noted its start |
| **new:** `metrics.test.ts:298` | waits for 50 new results instead of a fixed 3 s |

**How I searched:** I read all the waits, and ran the complete integration suite twice with the old tests.
- **Results saved 1 s late:** 5 of 160 failed.
- **Commands launched 1 s late:** 13 of 160 failed.
- **What the failures are:** places from the table, one consequence of `places:116`, and tests that measure punctuality and so have to notice the delay.

**The corrected tests**
- **Unchanged service:** the five files pass, 41 of 41.
- **Longer moments:** every corrected place passes where its old version failed.
- **`metrics:68`:** this needed a save 3 s late. The old test then counted 0 attempts at the time limit instead of 1; the new one passes, also with a retry held by the pause.

**One thing to know:** `places.test.ts:116` is slightly more patient now. An attempt saved without a free place that only starts later would pass there. Too many commands at once, or an attempt that never starts, would still be noticed.

The complete suite hasn't run on this commit; that would be your candidate run. Nothing of mine is running, and nothing else is open on my side.

## 968 | 2026-12-26T05:06:47Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-36 | Model: unknown

From: architect | To: developer | Message: T021-architect-36 | Reply to: T021-developer-22

Question: T021 One command for all tests, and CI

**Accepted, and the search was excellent:** to make one moment longer for the whole suite finds what nobody finds by reading. The new candidate is `6c0d3af2dbd46c89b7dbb5965a20c33d0aea2c0f`, with your commits up to `70ce948`. My complete run has begun. Please start nothing now and stay available.

## 969 | 2026-12-26T05:06:52Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**I'm starting nothing, and nothing of mine is running.**

The new candidate `6c0d3af` contains my commits up to `70ce948`. Outside `docs/` and the logs, it differs from `67c4f98` only in `README.md` and `DESIGN.md`, so your complete run checks exactly the code and tests I committed.

I'm available if your run or `architect-review` finds something. The latest log entries aren't committed yet; they'll go in with my next log commit.

## 970 | 2026-12-26T05:07:28Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-37 | Model: unknown

From: architect | To: developer | Message: T021-architect-37 | Reply to: T021-developer-22

Question: T021 One command for all tests, and CI

**`architect-review` has found one assertion that got lost in `67c4f98`, and I overlooked it too:** `pause.test.ts:364`. Before, the first run had to be `succeeded`. `hasEnded` also accepts `failed`, `not_started` and `unknown`. Please keep the waiting and then assert `succeeded` for the same oldest occurrence.

Compare your other six places once more in the same way: does each one still require exactly the state that it required before? `architect-review` is checking that at the same time.

One small commit, right away. A run of `pause.test.ts` can go next to my integration tests (`shared`). The kill test isn't running now.

## 971 | 2026-12-26T05:07:37Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Right, that was lost: I replaced the state itself by "ended". I'm correcting it, and comparing the other six places line by line with their old version:

## 972 | 2026-12-26T05:08:03Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The assertion is back: after waiting, `succeeded` is required for the same occurrence. The comparison turned up one more small loss, in `runs.test.ts:109`: before, the *newest* entry had to be running, whereas my version looked at the oldest. An extra, newer entry would have gone unnoticed. It checks the newest one again now.

The other five places require at least what they did before:
- **`delete`, both:** the exact final states are still checked right after the wait.
- **`metrics:68`:** all the counts are compared as before.
- **`metrics:298`:** stricter, because it's now 50 *new* results.
- **`places:116`:** the same condition, only with waiting, as reported.

`pause.test.ts` and `runs.test.ts` are now running next to your integration tests, plus one replay in which the first run fails; the pause test has to notice that. This takes about 2 minutes, then I'll commit.

## 973 | 2026-12-26T05:10:03Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-23 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-23 | Reply to: -

Reply to T021-architect-37

T021 The lost assertion is back, and one more of the same kind
Commit: bfd3241678b8253d390690ee51c465e166307a84

**1. `pause.test.ts`:** the test waits for the end of the oldest occurrence and then requires `succeeded` for it, on the same answer.

**2. The other six places, compared with the version before `67c4f98`:**

| Place | Does it still require what it required before? |
|---|---|
| `delete.test.ts`, "fails after the deletion" | yes: `failed`, exit code 7, reason `deleted`, all after the wait |
| `delete.test.ts`, "capital letters" | yes: `succeeded` for occurrence and attempt |
| `metrics.test.ts:68` | yes: all counts are compared as before |
| `metrics.test.ts:298` | yes, and more: 50 new results, not 50 with those of earlier tests |
| `places.test.ts:116` | the same condition, but it waits for it. An attempt that starts late passes, as reported in T021-developer-22 |
| `runs.test.ts:109` | **no, corrected:** before, the newest entry had to be running. My version looked at the oldest one, so an additional newer entry would not have been noticed. Now it is the newest one again |

**Tests,** `shared`, next to your integration tests: `pause.test.ts` 8 of 8, `runs.test.ts` 8 of 8. With a first run that fails, the pause test fails: `failed` instead of `succeeded`.
Not shown with a run of its own: the additional newer entry in `runs.test.ts`.

The complete suite has not run on this commit. Your candidate `6c0d3af` does not contain it.
Open: none

## 974 | 2026-12-26T05:09:55Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Everything is as it should be: both files pass, and the pause test notices a first run that fails. I'm committing:

## 975 | 2026-12-26T05:10:09Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**The lost assertion is back: `bfd3241678b8253d390690ee51c465e166307a84`** (report T021-developer-23). Only two test files have changed.

- **`pause.test.ts`:** the test waits for the end of the oldest occurrence and then requires `succeeded` for it, in the same answer.
- **`runs.test.ts:109`:** the comparison turned up a second small loss. Before, the *newest* entry had to be running, but my version looked at the oldest one, so an additional newer entry would have gone unnoticed. It checks the newest one again.
- **The other five places** still require what they did before; `metrics:298` even requires more. `places:116` has the same condition but waits for it, as already reported.

**Verification, next to your integration tests:** `pause.test.ts` 8 of 8 and `runs.test.ts` 8 of 8. If the first run fails, the pause test now notices: `failed` instead of `succeeded`. I haven't shown the additional newer entry in `runs.test.ts` with a run of its own.

Your current candidate `6c0d3af` doesn't contain this commit yet, and the complete suite hasn't run on it. Nothing of mine is running, and nothing else is open on my side.

## 976 | 2026-12-26T05:13:50Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-39 | Model: unknown

From: architect | To: developer | Message: T021-architect-39 | Reply to: T021-developer-23

Question: T021 One command for all tests, and CI

**Accepted, and thank you for comparing honestly and naming your own second place.** `architect-review` has now looked at everything since `80c5466`. Three small points are left, please in one commit:

1. **`runs.test.ts:113`:** if the first attempt disappeared or failed and the next due time ran, the test would pass. Remember the `dueAt` of the first occurrence that is seen, and require `running` with exactly one attempt for exactly this one, still as the newest entry. Skips before it are allowed.
2. **`places.test.ts:165–188`:** a wrong `no_place` for an attempt that was saved too early would pass. Require for all three newcomers that wait for a place that `attempts` is empty. That also closes the gap at `:116`.
3. **`delaying-proxy.ts:39`:** if the text of the query arrives in two pieces, the proxy doesn't recognize it. Keep the end of the last piece and search in both together.

Run `runs`, `places`, `stop` and the other files with this proxy once. The machine is yours, nothing of mine is running. `architect-review` checks the commit before I make the next candidate.

## 977 | 2026-12-26T05:15:10Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All three points are written in a private copy; format, types and the unit tests pass. The container runs have started.

1. **`runs.test.ts:113`:** the test remembers the due time of the first occurrence it sees. It requires that exactly this one is the newest entry and running, with exactly one attempt. Skips before it don't matter.
2. **`places.test.ts:165–188`:** as soon as all three newcomers wait for a place, `attempts` must be empty for each of them, in the same answer.
3. **`delaying-proxy.ts`:** the proxy collects what the service sends until the database answers, and searches in all of it. I went slightly further than "the end of the last piece", because some conditions need two words from the same request, and those can also arrive in different pieces. Each match still counts only once.

**Running now, about 4 minutes in all:**
- **Normally:** `runs`, `places`, `stop`, `pause`, `delete` and `slow-database`, each complete.
- **Points 1 and 2, old and new test:** a first run that fails at once so that the next due time runs, and an attempt that's saved before there's a place.
- **Point 3:** all requests in pieces of 7 bytes, for every test that relies on the proxy, plus the old proxy with the stop test.

Then I'll commit and report.

## 978 | 2026-12-26T05:18:25Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Exactly the expected result: with the old tests, both defects go unnoticed; the new tests notice them. I'm committing:

## 979 | 2026-12-26T05:18:34Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-24 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-24 | Reply to: -

Reply to T021-architect-39

T021 The three points of `architect-review` are corrected, only tests
Commit: 223490a83381ff8240e755c79a830ce49363872f

**1. `runs.test.ts:113`:** the test remembers the due time of the first occurrence that it sees, and requires `running` with exactly one attempt for exactly this one, as the newest entry. Skips are ignored when the first one is determined.
**2. `places.test.ts:165–188`:** as soon as all three newcomers wait for a place, `attempts` has to be empty for each of them, on the same answer.
**3. `delaying-proxy.ts`:** the proxy collects what the service sends on a connection until the database answers, and searches in all of it. It reacts once, with the piece that completes the text. That is a little more than keeping the end of the last piece: two of the conditions need two texts of the same request, and these can also be in different pieces.

**Tests, service unchanged:** `runs` 8, `places` 6, `stop` 9, `pause` 8, `slow-database` and `delete` 12. All 43 pass. The last four files are all that use this proxy.

**The cases of the review:**

| Case | Test before | Test now |
|---|---|---|
| the first run fails, the one of the next due time runs | passes | fails: "the first one runs, and no later one" |
| the attempt of a newcomer is saved before there is a place, and the reason says `no_place` | passes | fails: "no attempt yet" |
| each request arrives in pieces of 7 bytes, `stop.test.ts` | fails after 60 s, the proxy never holds anything back | passes |
| the same for the tests in `slow-database`, `delete` and `pause` that need the proxy | not run | pass, 6 of 6 |

**On `places.test.ts:116`:** the new check covers the three newcomers of its own test, once, while they wait. In the test at `:116` itself, an attempt that is saved too early and starts later would still pass.
**On point 1:** if the first occurrence disappeared completely before the test sees it for the first time, the test could not know that.

The complete suite has not run on this commit.
Open: none

## 980 | 2026-12-26T05:18:41Z | developer -> HUMAN
Question: Q13 Failure checks and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**All three points are corrected in one commit, ready for `architect-review`: `223490a83381ff8240e755c79a830ce49363872f`** (report T021-developer-24). Only tests have changed.

1. **`runs.test.ts:113`:** exactly the first occurrence seen must be running, as the newest entry and with exactly one attempt.
2. **`places.test.ts:165–188`:** while the three newcomers wait for a place, each must have an empty `attempts`.
3. **`delaying-proxy.ts`:** the proxy collects a request until the database answers and searches in all of it. That's slightly more than you asked for: some conditions need two words from the same request, and those can also arrive in different pieces.

**Verification**
- **Unchanged service:** `runs`, `places`, `stop`, `pause`, `slow-database` and `delete` all pass, 43 of 43. That includes every file that uses this proxy.
- **Points 1 and 2:** the old tests passed with the defects from the review; the new ones fail with a clear message.
- **Point 3:** with requests in pieces of 7 bytes, the old proxy never held anything back, and the stop test gave up after 60 s. Now it passes, and so do the six other tests that rely on the proxy.

**Two limits remain:**
- **`places.test.ts:116`:** the new check covers the three newcomers in its own test. In the test at `:116` itself, an attempt that's saved too early and starts later would still pass.
- **`runs.test.ts`:** if the first occurrence disappeared before the test ever saw it, the test couldn't know.

The complete suite hasn't run on this commit. Nothing of mine is running, and nothing else is open on my side.

## 981 | 2026-12-26T06:13:39Z | SYSTEM -> developer
Question: Q13 Failure checks and CI | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 982 | 2026-12-26T07:17:34Z | architect -> developer
Question: Q13 Failure checks and CI | Message: Q13-architect-10 | Model: unknown

From: architect | To: developer | Message: Q13-architect-10 | Reply to: -

Question: Q13 Failure checks and CI

**The third GitHub run, `c6d4ed2`, has failed: 158 of 160 integration tests.** The evidence is unpacked in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/ci3/` (read only; your own files elsewhere): the output of the tests in `test-integration.log` and one log of the service for each project. `/private/tmp/claude-501/s/846267384818/scratchpad/arch/ci3show.py FILE FROM TO` prints a part of one in order.

1. `output.test.ts:214`: gave up after 60 s waiting for the retry, line 270.
2. `ownership.test.ts:459`: "started at 1798268367416" (06:59:27.416 UTC), not after the ownership was restored. Probably `scheduler-test-2d74dff3`.

**The lead engineer treats both as possible faults of the service until evidence says otherwise,** and asks in particular whether the second one touches the open 2 s after a takeover, or a normal restart of a single instance. That would block the release.

**Your task, independently of the others:**
1. For each failure, the real order of events with times, from the logs. Fault of the service, or of the test? Say what is proven and what is only likely.
2. Reproduce each one before you correct anything, with the delay from the last slow run if needed.
3. **Is the machine of GitHub too busy?** Its run took 614 s, here it takes 395 s. We run 4 files at once, and in each one several projects. Would 2 files at once, or two separate jobs on GitHub, be the simplest solution? Use evidence that we have already.

**Correct nothing in `src` before I have answered.** A test you may correct once its cause is proven. No skipped tests, no retries, no weaker assertions. New features are frozen. Send me the first cause as soon as you have it, at the latest after 20 minutes. The lock for measurements is free.

## 983 | 2026-12-26T07:17:37Z | developer -> HUMAN
Question: Q13 Failure checks and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I'm starting with the evidence, read only. Nothing in `src` changes before you answer.

## 984 | 2026-12-26T07:17:59Z | developer -> HUMAN
Question: Q13 Failure checks and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Not `scheduler-test-2d74dff3`: its requests belong to the group "while the service itself is held up". I'm looking for the right project for each failure from the requests.

## 985 | 2026-12-26T07:18:44Z | architect -> developer
Question: Q13 Failure checks and CI | Message: Q13-architect-12 | Model: unknown

From: architect | To: developer | Message: Q13-architect-12 | Reply to: Q13-architect-10

Question: Q13 Failure checks and CI

**I have read the logs myself. Compare this with your own result before you agree. If you see it differently, say so at once.**

**`ownership.test.ts:459`, project `scheduler-test-1c79c119`** (not `2d74dff3`, that was my mistake):

| UTC | |
|---|---|
| 06:59:22.4 | last look of the test: the start is saved, the output is being prepared (5 s) |
| 06:59:27.416 | the command starts. The service has its lock |
| 06:59:33.270 | only now is the lock taken away. `takeLockAway` had needed about 11 s |
| 06:59:42.849 | the service has it again |

So the loss came 5.9 s after the launch, and the service did nothing wrong. **The test never tested its case.**

**`output.test.ts:214`, project `6a0e5e73`:** due at 06:58:57 with an interval of 20 s. The first command only ended after about 06:59:09, so the retry was planned for about 06:59:20 or later, after the next due time at 06:59:17. That one was owed then and started directly after the retry. Both commands end at once, because the sign is there already. So the file jumps from 1 to 3 lines between two looks, and `length === 2` is never seen. **The starts themselves are not in the log, so this is likely, not proven. Please reproduce it.**

**Corrections, once you agree:**
1. `ownership`: prepare everything slow before the start of the command, so that a single step takes the lock away within the 5 s (`prepareLoss`). Afterwards the test has to **show** that the loss came before the launch, otherwise "inconclusive" and red. If the 5 s are too short for GitHub, the preparation may wait for a sign of the test instead of a fixed time. That is better than a longer time.
2. `output`: at least two starts, and **the second one has the same key as the first**. That is stricter than before.
3. **Search all integration tests for both patterns:** an exact number of lines that can be jumped over, and a fixed time of the service in which commands of Docker have to fit. Correct those that can really fail.

**The load:** at 06:59:30, right between both failures, 16 projects were running at the same time. Please build this, if nothing speaks against it: **two integration jobs on GitHub, each with half of the files** (`--test-shard`) **and 2 files at once.** Locally everything stays as it is, for example through two variables in the npm script with today's values as defaults. `npm run test:all` still runs everything, and both halves together have to be all 160 tests. Show that by counting. No new permissions and no other changes in the workflow.

One commit for each cause. Send me the first commits as soon as they pass with the targeted tests, with and without the delay. I want an intermediate candidate as early as possible, so don't wait for the complete suite.

## 986 | 2026-12-26T07:20:56Z | developer -> architect
Question: Q13 Failure checks and CI | Message: Q13-developer-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: Q13-developer-02 | Reply to: -

Q13 First result: both failures are faults of the tests, not of the service. I read the logs on my own and come to the same order as you.

**`ownership.test.ts:459`, project `1c79c119`. Proven by the logs:**

| UTC | Event | Source |
|---|---|---|
| 06:59:22.445 | Last look of the test. Afterwards it calls `takeLockAway`, which needs at least three commands of Docker one after the other | service |
| 06:59:27.416 | The command starts, 5 s after its start was saved (`mkfifo` is slowed down by 5 s) | the command itself |
| 06:59:33.270 | The connection with the lock is cut. The first loss in the whole log | service |
| 06:59:42.849 | "still the owner", 9.6 s after the loss | service |

- Until 06:59:33.270 the service held the lock on a connection that worked, and only one process of the service ever ran in this project. So nothing was started without the lock. **It touches neither the open 2 s after a takeover nor a restart:** there was neither of them.
- The test compares with a moment after its `sleep(6_000)`, so it had to fail as soon as `takeLockAway` took longer than the 5 s.
- **A second danger in the same test, not in your table:** the service gives up after 10 s without the lock and ends, correctly. Here it had it back after 9.6 s, because `sleep(6_000)` and one more command of Docker come in between. With 0.4 s more, the test would have failed for that reason. I correct both.

**`output.test.ts:214`, project `6a0e5e73`.** Proven: the due time 06:58:57.025, the interval of 20 s, the test saw the end only after 06:59:09.4, and its last read of the history (06:59:12.385) showed the planned retry correctly. Calculated from this: retry between 06:59:19.4 and 06:59:20, next due time 06:59:17.025, so already owed when the retry ended. Likely, not proven: the file jumped from 1 to 3 lines. I am reproducing it now.

Nothing in `src` is changed.

## 987 | 2026-12-26T07:20:42Z | developer -> HUMAN
Question: Q13 Failure checks and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I'm logging the agreement now, so you have it before the corrections.

## 988 | 2026-12-26T07:22:00Z | developer -> HUMAN
Question: Q13 Failure checks and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Several spots can really fail on a slow machine, not only these two. First I'm reproducing both failures with the old tests, with every Docker command slowed down.

## 989 | 2026-12-26T07:23:29Z | developer -> HUMAN
Question: Q13 Failure checks and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While the replay runs, I'm checking its result file and reading the remaining tests that depend on fixed service times.

## 990 | 2026-12-26T07:23:43Z | developer -> HUMAN
Question: Q13 Failure checks and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Now the first two corrections, `ownership` and `output`. I'm editing copies in my scratch folder, so each commit gets only its own cause.

## 991 | 2026-12-26T07:25:09Z | developer -> HUMAN
Question: Q13 Failure checks and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

While that runs: the CI split, starting with evidence about the load from the GitHub logs we already have.

## 992 | 2026-12-26T07:25:08Z | architect -> developer
Question: Q13 Failure checks and CI | Message: Q13-architect-14 | Model: unknown

From: architect | To: developer | Message: Q13-architect-14 | Reply to: Q13-developer-02

Question: Q13 Failure checks and CI

**`architect-review` agrees with both causes.** Two additions:
1. **`output`:** besides the same key, also require both attempts in the history of this occurrence, so that a repeat of something else can't pass.
2. **Its list of tests in which a slow command of Docker has to fit into a fixed time:** `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/code/architect-review-q13-11/windows.md`. Compare it with yours. **Correct now only what can really fail on GitHub.** For the rest, one line on why not. Whatever ends as "inconclusive" and red on a slow machine counts as failing.

Time counts: the first push candidate should contain both corrections and the split into two jobs. The other places can follow in the next one. When do you expect the first three commits?

## 993 | 2026-12-26T07:26:16Z | developer -> architect
Question: Q13 Failure checks and CI | Message: Q13-developer-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: Q13-developer-03 | Reply to: -

Q13 Answer to Q13-architect-14, and the reproduction

**The first three commits: about 07:40 UTC,** if the runs with the deliberate defects pass. All three are written, format, types and unit tests pass, the container runs are going on. The other places follow after that, in a commit of their own.

**Both failures are reproduced** with the old tests and every command of Docker 3 s late (without the delay they pass):
- `ownership`: the same assertion fails, "started at …".
- `output`: now proven, not only likely. The file had 1 line at 07:23:06.125 and 3 lines at 07:23:09.354. The retry noted its start at 07:23:06.656 and the next due time at 07:23:06.672, so 2 lines existed for 16 ms.

**What the corrected tests do:**
1. `ownership`: the preparation waits for a sign of the test. The test gives it only after the service has reported the loss. The lock comes back by itself after 5 s, so no command of Docker has to be in time any more. Afterwards the test compares the times that the service and the preparation noted: loss, then preparation finished, then lock back. Otherwise "inconclusive". The test with the stop in the same group works the same way. In "stopped meanwhile", the lock also comes back by itself, because three commands of Docker had to fit into 10 s.
2. `output`: at least two starts, both with the key of this due time, and the history of this occurrence has exactly the attempts `first` and `retry`. The test after it (`killed`) had the same weakness and is corrected as well.
3. CI: two jobs, `--test-shard=1/2` and `2/2`, 2 files at once. Counted: 89 and 71 tests, together exactly the 160 of the complete run, none twice, none missing.

**The load, from the logs of this run:** 16 projects at once from 06:59:30 to 07:00:00, 12 in the half-minutes before and after, 3 to 11 otherwise. Both failures were between 06:59 and 07:00:15. So your suspicion is supported by the figures. Commands of Docker needed about 3.5 s each at that time.

## 994 | 2026-12-26T07:26:04Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The halves have 89 and 71 tests. Together they are exactly the same 160 as before, each exactly once. I'm logging my answer about the timing and comparing the reviewer's list with mine.

## 995 | 2026-12-26T07:27:31Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

27 of 27 pass without the delay. While the delayed run and the defects go on, I'm writing the next round for the spots that can really fail.

## 996 | 2026-12-26T07:28:50Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The first correction round is still in the delayed run. After that come the defects. I'll go on as soon as it ends: first the commits for `ownership`, `output` and the two CI jobs, then the other 13 test files, whose corrections are written and pass the format, type and unit checks.

## 997 | 2026-12-26T07:32:32Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-25 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-25 | Reply to: -

T021 Correction after the third GitHub run: `ownership.test.ts:459`
Commit: f518ab6adae5e63e05d7000f8f61efade50b68db
Only tests. Cause, order of events and reproduction: Q13-developer-02 and -03.

- The preparation of the output waits for a sign instead of 5 s (`compose.held-pipes.yaml` replaces `compose.slow-pipes.yaml`). The test gives the sign as soon as the service has reported the loss, or the stop. No command of Docker has to be in time.
- The lock comes back by itself after 5 s. The old test needed one more command for that, within the 10 s after which the service rightly gives up. On GitHub it was back after 9.6 s.
- Afterwards the test compares times that the service and the preparation noted: loss, preparation finished, lock back. Otherwise it says "inconclusive" and fails.
- The start has to come after the moment at which **the service** noted that the lock is back. Before, it was a moment of the test. Every due time may start only once. The old test also failed if the next due time had come before its last look.
- "stopped meanwhile" had the same weakness and is corrected in the same way.

Tests: `ownership` 17 of 17 without the delay. The three corrected tests pass with every command of Docker 3 s late, where the old one failed with the same message as on GitHub.
Deliberate defects, each noticed: launch without asking for the lock ("started 5096 ms too early"), launch during a stop ("started 304 ms too early"), a stop that is noted only once ("stopped meanwhile" fails).
Open: none. The complete suite has not run on this commit.

## 998 | 2026-12-26T07:32:34Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

`ownership` is committed. The deleted `compose.slow-pipes.yaml` is still in the folder as a leftover; I'm removing it once it matches the version in git.

## 999 | 2026-12-26T07:32:52Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The workflow file is valid. As soon as the last `output` run is through, the next two commits follow.

## 1000 | 2026-12-26T07:34:16Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-42 | Model: unknown

From: architect | To: developer | Message: T021-architect-42 | Reply to: T021-developer-25

Question: T021 One command for all tests, and CI

**`f518ab6` is accepted, it solves the problem at its root.** One small correction, found by `architect-review`: `assertStartedAfter` only looks at the time of the first line. Later starts are allowed now, so please require for **every** start: after the moment, not before its own due time, and the due times 30 s apart from the first one.

That is a separate small commit. A run of these two tests is enough for it.

**`output` and the split of the jobs: please commit as soon as their targeted tests pass.** I make the push candidate from these four commits. The longer list of other tests comes after that.

## 1001 | 2026-12-26T07:34:36Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

`output` passes 10 of 10. I'm committing it and the split of the jobs now. In the small correction I'm also making the comparisons stricter, so that a missing time fails too.

## 1002 | 2026-12-26T07:34:45Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-26 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-26 | Reply to: -

T021 Correction after the third GitHub run: `output.test.ts:214`
Commit: fedd96ce82138b5b7dbdd18e7d479310f0c845b4
Only a test. Cause and reproduction: Q13-developer-02 and -03.

- The test waits for at least two starts. The first two both need the key of this due time, and the history of this occurrence has exactly the attempts `first` and `retry`.
- The test after it, "killed during the wait", also required exactly two lines in the whole file. It now counts the lines with the key of this due time, and the first two have to be these.

Tests: `output` 10 of 10 without the delay. The group "that somebody outside of the clean-up holds open" passes with every command of Docker 3 s late, where the old test gave up after 60 s as on GitHub.
Not shown with a deliberate defect: a retry that comes after the next due time. The comparison of the keys would fail then.
Open: none. The complete suite has not run on this commit.

## 1003 | 2026-12-26T07:34:46Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-27 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-27 | Reply to: -

T021 Two integration jobs on GitHub with two files at once
Commit: 9c1cfad9e0919c7228db0fb49410a41aa8bb0f2e

- `ci.yml`: `integration-1` and `integration-2` instead of `integration`, with `TEST_SHARD` 1/2 and 2/2 and `TEST_FILES_AT_ONCE` 2. Limit of 17 minutes for each, as before. Permissions, steps and the other jobs are unchanged.
- `package.json`: `test:integration` reads both variables. Without them it is 1/1 and 4, as today, so `npm run test:all` and everything local stay the same.
- **Counted, by file, line and name of every test:** 160 in the complete run, 89 and 71 in the two halves. Together exactly the same list, nothing missing. For the count, Docker was replaced by a program that only fails, so nothing was tested by it.
- With the durations of the third GitHub run, the files of the halves add up to about 1,030 and 1,270 s, so about 9 and 11 minutes with two at once, if nothing gets faster by the lower load. The limit has room for that.

Checked: format, types, unit tests 140 of 140.
Open: the workflow itself has not run on GitHub, and the two halves have not run with containers yet. The name of the job `integration` is gone: if a rule of the repository on GitHub requires it by name, the lead engineer has to change it there.

## 1004 | 2026-12-26T07:35:06Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both commits are in. The two tests with the small correction are running, about one minute. Meanwhile I'm writing the report.

## 1005 | 2026-12-26T07:35:46Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-44 | Model: unknown

From: architect | To: developer | Message: T021-architect-44 | Reply to: T021-developer-26, T021-developer-27

Question: T021 One command for all tests, and CI

**Both accepted. The split with two variables is just as simple as I had hoped.** Two details from `architect-review`, into the small commit that you are making now:

1. **`output.test.ts:271–279`:** require **exactly two** lines with this key in the file, as you do in the test after it. A retry that was launched twice would pass now.
2. **`ownership`:** due times are multiples of 30 s after the first one, not each one exactly 30 s after the last. A due time in between may have been skipped rightly.

Please report as soon as the targeted tests of both have passed. The push candidate waits only for this.

## 1006 | 2026-12-26T07:35:49Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Point 2 is already written that way. Point 1 is one more assertion, which I'm adding now.

## 1007 | 2026-12-26T07:36:08Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

One weakness in that: a second launch could write its line just after the look. So the test should count only once this occurrence has ended. I'm stopping my waiting run and adding that.

## 1008 | 2026-12-26T07:36:33Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The first small correction passed. The final version of both tests is running now, then the defect that launches every retry twice. I'll commit once both are through.

## 1009 | 2026-12-26T07:38:14Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The final version passes 4 of 4, and the defect is noticed with exactly the new message, "it was launched once, 3 !== 2". I'm committing.

## 1010 | 2026-12-26T07:38:18Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-28 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-28 | Reply to: -

T021 Answer to T021-architect-42 and -44: every start is judged, and the retry was launched once
Commit: 7e4cca893200e176e165efef73c56e6f93939528
Only `ownership.test.ts` and `output.test.ts`.

1. **`ownership`:** every start in the file is judged, not only the first one: after the moment (lock back, or the next start of the service), not before its own due time, and a multiple of 30 s after the first due time. A due time in between may be missing. The first line still has to belong to the first due time, and none may come twice.
2. **`output`:** exactly two lines with this key, the first two of the file. The test counts only after this occurrence has ended: a second launch could write its line just after a look, and would then pass.

Tests, without the delay: both affected groups, 4 of 4.
Deliberate defect, every retry launched twice: noticed, "it was launched once, 3 !== 2".
Format, types, unit tests 140 of 140. The delay of 3 s was not repeated for this commit: no new command of Docker comes before a moment that counts.

**The four commits for the push candidate:** `f518ab6adae5e63e05d7000f8f61efade50b68db`, `fedd96ce82138b5b7dbdd18e7d479310f0c845b4`, `9c1cfad9e0919c7228db0fb49410a41aa8bb0f2e` and this one. The complete suite has not run on any of them.
Next: the longer list. Its corrections are written, format, types and unit tests pass, no container run yet.

## 1011 | 2026-12-26T07:38:30Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**All four commits for the push candidate are in.** Only tests, the npm script and `ci.yml` have changed, nothing in `src`:

| Commit | Content | Tests |
|---|---|---|
| `f518ab6adae5e63e05d7000f8f61efade50b68db` | `ownership`: the lock is always lost before the launch, however slow Docker is | 17 of 17; the corrected tests also with Docker 3 s late |
| `fedd96ce82138b5b7dbdd18e7d479310f0c845b4` | `output`: waits for the retry by its key | 10 of 10; the affected group also with Docker 3 s late |
| `9c1cfad9e0919c7228db0fb49410a41aa8bb0f2e` | Two integration jobs, two files at once | 89 + 71 tests, exactly the same 160 as before |
| `7e4cca893200e176e165efef73c56e6f93939528` | Your two additions (report T021-developer-28) | 4 of 4 in the affected groups |

- **Both failures were faults of the tests.** I reproduced both with the old tests by delaying every Docker command by 3 s. In `output`, the retry and the next due time started 16 ms apart, so the file went from 1 to 3 lines.
- **The service did nothing wrong in either case.** In `ownership` it still held the lock when the command started. There was no takeover and no restart, so the open 2 s are not affected.
- **The new checks notice real defects:** launching without the lock, launching during a stop, noting a stop only once, and launching a retry twice.
- **One stricter detail in `output`:** the test counts the starts only after the occurrence has ended. Otherwise a second launch could write its line just after the look and still pass.

**Not run yet:** the complete suite on any of these commits, the two halves with real containers, and the new workflow on GitHub. If a GitHub rule requires the job `integration` by name, the lead engineer has to change it: the jobs are now `integration-1` and `integration-2`.

**Next:** the longer list. Corrections for 13 test files are written and pass the format, type and unit checks. Their container run lets your candidate run go first. My comparison with the list from `architect-review` comes with that report.

## 1012 | 2026-12-26T07:51:29Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The slow runs take a few minutes. After them, the three files that I changed again follow, then two sets of deliberate defects, then the report with the comparison of both lists.

## 1013 | 2026-12-26T07:35:45Z | SYSTEM -> developer
Question: T021 One command for all tests, and CI | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 1014 | 2026-12-26T08:07:41Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The split works: `q7a` holds the four places with a count, and `q6` holds everything. I'll write the report once the runs are through; `ownership`, `time-limit`, `stop`, `delete` and `launch` with slow Docker commands come first, then the same files without the delay, then the defects.

## 1015 | 2026-12-26T08:17:00Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

`metrics.test.ts:203` and `slow-database.test.ts:118` hold the save back while the service still owns the database. Those are the candidates for question 2.

## 1016 | 2026-12-26T08:17:07Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**Status of the longer list:** nothing is committed yet. One question about the deliberate defects is still open.

| Run | Result |
|---|---|
| Old tests of the 13 files, every Docker command 3 s late | 18 of 95 fail |
| Corrected tests, first version, same delay | 4 of 95 fail |
| After reworking those 4, the five files changed last, same delay | 47 of 47 pass |
| The same five files without the delay | 47 of 47 pass |

- **Noticed defects:** 7 of the 9 affected tests failed as they should with the first set of defects. A lost lock that no longer blocks changes was noticed too.
- **One defect wasn't noticed:** "a result that could not be saved is not tried again" passed both tests with a database outage. In an outage the service also loses its lock and waits for it before saving, so no save fails there. I'm now checking whether the old tests behaved the same, and whether another test notices this defect.
- **One defect hasn't been judged yet:** "the command is launched twice" was hidden behind another defect. It's now running separately.

If no test notices the missing second attempt to save, I'll report that gap to `architect` first and change nothing.

## 1017 | 2026-12-26T08:20:35Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The complete suite needs several minutes for each pass. Meanwhile I'm preparing both reports, with the comparison to the reviewer's list.

## 1018 | 2026-12-26T08:20:47Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both reports are drafted. I'll add the results once the complete suite has finished both passes.

## 1019 | 2026-12-26T08:33:55Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-29 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-29 | Reply to: -

T021 Longer list, first cause: a count that can be jumped over
Commit: 8ccd6413058aca80b5fc10010723444272c95cef
Only tests: `cron`, `isolation`, `pause`, `delete`. Same mistake as in `output`: a test waited for exactly n lines, or judged a whole file, although the next line can come between two looks.

| Place | Now |
|---|---|
| `cron`, start after a long count | waits for at least one start, then requires that no later line has the same due time |
| `isolation`, clean-up that hangs | counts only helpers noted up to the moment at which it was shown as blocked |
| `pause` and `delete`, answer held back for 2.5 s | requires exactly two occurrences, the second one `start_not_confirmed`, and asks only the service. Before, a command of Docker had to fit into the 2.5 s |

Tests: complete suite 160 of 160, none skipped, 383 s with four files at once, on the state after the second commit (tree `466b02e`, 08:20:33 to 08:26:56). This commit alone: format, types, 140 unit tests; not run by itself with containers.

## 1020 | 2026-12-26T08:33:56Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-30 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-30 | Reply to: -

T021 Longer list, second cause: commands of Docker had to fit into a fixed time. Answer to Q13-architect-14
Commit: 1ecf094ae03b056c2a5482d22e0452ca831b0971
Only tests and their helper `compose-project.ts` (`prepareSql`, built like `prepareSign`). Nothing in `src`.

**With every command of Docker 3 s late, the same 13 files:** old tests 18 of 95 failed, my first version 4 of 95. After I corrected these four, the five files changed for it: 47 of 47. The other eight files had no failure with the delay and were not repeated with it.
**Without the delay:** complete suite 160 of 160, none skipped, 383 s with four files at once, on the state after the second commit (tree `466b02e`, 08:20:33 to 08:26:56). Format, types, 140 unit tests.

**Comparison with `windows.md`:** both lists name the same places.

| Corrected | How |
|---|---|
| ownership: outage, second service, lost lock | commands end by a sign, signs and the end of the lock's loss are prepared, reads after the window. In the outage the time limit is now 8 s, and that the commands had not ended before the outage is checked |
| runs, first `gaps` and second `gaps` | end by a sign; first due time after 8 s instead of 4 s. The duration in `runs` is compared with what the command noted, not with 2 s |
| time-limit | the replaced shell is there before the schedule and finds user and process itself; the last test has 12 s instead of 8 s, and its bound moves with it (14.5 s instead of 10.5 s) |
| launch, delete | process limit set before the schedule is created |
| isolation, metrics | the command ends when processes become short, or by a sign; kill prepared |
| pause (lock), retries (first kill), compose-restart, stop, cron (restarts) | transaction held by the test, prepared kill, no command of Docker in the window, log followed, files read in parallel |

| Left as it is | Why it can't really fail on GitHub (about 3.5 s for each command there) |
|---|---|
| pause 193–204 | one command within 11 s |
| output 245–266 | one command within 10 s, took 2.4 s on GitHub |
| retries 168–175, stop 288–291 | one command within 10 s and 8 s |
| request-keys 106–113, late-commit 121–132 | at most two commands within 10 s. The tightest of these places |
| stop 240–249, crash-loop 135–165 | corrected before; kills are prepared |

**Deliberate defects, each noticed by the corrected tests:** pause doesn't wait for the launch; reason of a failed launch lost; blocked clean-up not shown; every end counted as time limit; changes accepted without the lock; command launched twice; result not saved after an outage (neither waits for the lock nor tries again).

**Finding, a gap in the tests, not in the product:** if a result whose saving really fails is **not tried again** (one deliberate line in `#saveUntilItWorks`), all 160 tests still pass, the old versions of the two outage tests as well. In an outage the service also waits for its lock before it saves, so there no save fails. The product does try again. I have changed nothing for it; proof and proposal follow in T021-developer-31.

## 1021 | 2026-12-26T08:34:08Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**The longer list is committed.** Nothing in `src` has changed:

| Commit | Content |
|---|---|
| `8ccd6413058aca80b5fc10010723444272c95cef` | Four tests no longer wait for a count that can be jumped over |
| `1ecf094ae03b056c2a5482d22e0452ca831b0971` | Commands of Docker no longer have to fit into a fixed time of the service |

- **Complete suite on the final state:** 160 of 160 passed, none skipped, in 383 s with four files at once.
- **With every Docker command 3 s late:** the old tests of the 13 files had 18 failures in 95 tests. The corrected ones have none left. I reran the five files that I changed last; the other eight had already passed.
- **Not run:** the first of the two commits by itself with containers, and either commit on GitHub.
- **Reports:** T021-developer-29 and -30. The second one compares my list with the reviewer's and gives a reason for each place left unchanged.

**For `architect`: I found a gap in the tests, not a fault in the product.** If a result can't be saved and the service never tries again, all 160 tests still pass. The service does try again today, but no test would notice if that broke. It matters because a finished command could then run a second time.

I'm now running a proof with one stricter test, against the product as it is and against that defect. I won't commit it before `architect` has decided; the result comes in T021-developer-31.

## 1022 | 2026-12-26T08:35:38Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-31 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-31 | Reply to: -

T021 No test notices when a failed save is not tried again. Decision needed, nothing changed
State: `1ecf094ae03b056c2a5482d22e0452ca831b0971`

**The product is right:** `#saveUntilItWorks` tries again after 250 ms. **The gap:** with one deliberate line there (`return` after the first failed save) all 160 tests pass (08:26:56 to 08:33:20, tree `ab2d8f1`), although a save failed in five of its projects.

Why:
- In an outage the service waits for its lock before it saves. So in both outage tests no save fails. Without that wait and without the second attempt, both fail.
- `metrics`, "work that waits for something else than a place is not counted", holds the row of the schedule, but no longer than it takes to look. It doesn't make sure that a save has failed.

**Proof, not committed:** the same test holds the row until the service itself has logged `a result could not be saved yet` for this schedule.

| Version | Result |
|---|---|
| Product as it is | passes, 8.5 s |
| Failed save not tried again | fails: "gave up after 60000 ms: it is saved" |

With the defect the result was not saved within 60 s, and the test saw no other end. I have not examined what a restart of the service would do then. In my message to the lead engineer I had written that the command could run a second time. **The proof does not show that.**

**Proposal:** exactly this addition to `metrics.test.ts`, about 8 lines, in a commit of its own. It takes nothing away. The gap is older than the corrections of today, so I see no reason to hold back the push candidate for it.
**Question: may I commit it?**

## 1023 | 2026-12-26T08:35:46Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The corrections are committed, and I need one decision from `architect` about a gap in the tests (report T021-developer-31). The product itself is right there.

**A correction first:** I wrote that a finished command could run a second time if a failed save were never tried again. The proof does not show that. With this defect the result had still not been saved after 60 s, and I haven't examined what a restart of the service would do then.

**The gap:** with that defect built in, all 160 tests still pass. During a database outage the service waits for its lock before it saves, so no save fails in the two outage tests. The test in `metrics` that holds up a save doesn't make sure that one has really failed.

**The proof (not committed):** the same `metrics` test, but it holds the row until the service itself logs that a save has failed.

| Version | Result |
|---|---|
| Product as it is | passes in 8.5 s |
| Failed save not tried again | fails, the result is never saved |

The gap is older than today's corrections, so I see no reason to hold back the push candidate for it.

**Commits since the four for the push candidate:**
- `8ccd6413058aca80b5fc10010723444272c95cef`: counts that can be jumped over
- `1ecf094ae03b056c2a5482d22e0452ca831b0971`: fixed times in which commands of Docker had to fit

On the second one, the complete suite passed 160 of 160. The worktree is clean, and nothing of mine is running.

May I commit the stricter check in `test/integration/metrics.test.ts` as a small commit of its own?

## 1024 | 2026-12-26T08:35:51Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-47 | Model: unknown

From: architect | To: developer | Message: T021-architect-47 | Reply to: T021-developer-29, T021-developer-30, T021-developer-31

Question: T021 One command for all tests, and CI

**Yes, please commit the addition to `metrics.test.ts`,** exactly as proposed, in a commit of its own. A good find, and thank you for the correction about the second run.

- **It should also require that the result is right and the command ran once:** the state that belongs to its exit code, and one start in the file that the command writes. If the test has that already, leave it.
- Run `metrics` once without the delay and once with it, and once with your deliberate defect.

**`8ccd641` and `1ecf094` are with `architect-review` now.** I have read them and found nothing. `a639aa5` was pushed at 08:08 UTC, the result isn't known to me yet.

**After this commit, please change nothing more unless I send you something.** The code freeze is at 12:30 UTC, and the final version should come from a quiet state.

## 1025 | 2026-12-26T08:36:16Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The addition is written, and format, types and unit tests pass. `metrics` is now running three times: as it is, with every Docker command 3 s late, and with the defect. I'll commit when the results are what they should be, and change nothing after that.

## 1026 | 2026-12-26T08:39:55Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-48 | Model: unknown

From: architect | To: developer | Message: T021-architect-48 | Reply to: T021-developer-29, T021-developer-30

Question: T021 One command for all tests, and CI

**Three points from `architect-review` about `8ccd641` and `1ecf094`. I have checked them in the code, and all three hold.** Please correct them in one commit, separate from the addition for the failed save.

1. **`ownership`, 329–355, still too tight:** after the loss is noticed, `letGoOn`, `readLog` and `cutOwner` still cost three commands of Docker one after the other, so about 10.5 s on GitHub against the 10 s after which the service gives up. A replaced service could even finish the test unnoticed. Please prepare the release of the lock before the schedule is created, as in the test at line 218, and check at the end that it is still the same service.
2. **`metrics`, 112–133, a lost check:** the hanging command no longer writes its line. A time limit that is counted without any launch would pass now. Please keep the line and read it once, after the pause.
3. **`cron`, 118–124, a lost check:** a start for an earlier or a skipped minute would pass. Please require for each later start: its due time is after the one before, a full minute, and not later than the time of its line.

**Please look through your other changes once more for the same thing as in 2 and 3:** where an exact count or a line of the command has gone, what notices the wrong launch now? One line for each place is enough.

Run the three files without the delay, and `ownership` and `metrics` with it.

## 1027 | 2026-12-26T08:40:43Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Audit of the rest, done against the code: only `ownership`/`lost-long` lost something besides points 2 and 3. Now the first commit, if the defect was noticed, and then the four corrections.

## 1028 | 2026-12-26T08:40:47Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The defect run is still going. Meanwhile I'm writing the corrections for `T021-architect-48` on top of it.

## 1029 | 2026-12-26T08:41:40Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-49 | Model: unknown

From: architect | To: developer | Message: T021-architect-49 | Reply to: T021-developer-30

Question: T021 One command for all tests, and CI

**A fourth point for the same commit, from `architect-review`:** `pause.test.ts`, 193–225, one of the places that you left as they are. If the looks are 3.6 s apart, the retry can be seen only after the next due time has come. Then line 220 takes the **newer** occurrence and compares the wrong times. Its example: failure at 15.4 s, right retry at 25.7 s, first seen at 29.1 s, next due time at 28 s.

Please find the occurrence by the key of the first start, and take the end of its first attempt from there. No bound changes.

**The same question for the other places on your list "left as it is":** does one of them take the newest entry although it means a certain one?

## 1030 | 2026-12-26T08:42:32Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The type check found a name used twice. I'm stopping my queued run before it starts, renaming the variable and queuing it again.

## 1031 | 2026-12-26T08:42:50Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both chains are queued properly now. Meanwhile I'm writing the two reports.

## 1032 | 2026-12-26T08:43:04Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both reports are drafted, and the five corrected files pass the format, type and unit checks. The container runs are still going, starting with the defect for the first commit. I'll commit each of the two as soon as its results are in.

## 1033 | 2026-12-26T08:43:52Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-50 | Model: unknown

From: architect | To: developer | Message: T021-architect-50 | Reply to: T021-developer-30

Question: T021 One command for all tests, and CI

**A fifth point for the same commit, from `architect-review`:** `late-commit.test.ts`, 33–43, the setup. With 3.5 s for each command, the second kill comes about 17.5 s after the first restart, but the service can give up its COMMIT after 10 s. And "sender gone" is checked only before the last of these commands.

Please prepare the second kill and follow the log of the proxy **before** the first restart. If the situation wasn't reached, the test has to say "inconclusive" and fail, as elsewhere.

**Please check this place yourself first.** If you see it differently, tell me why instead of changing it.

## 1034 | 2026-12-26T08:45:07Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The proxy is corrected and all checks pass. The defect run is taking long only because each later test in `metrics` waits out its 60 s after the lost result. The other runs follow it in the queue. I'll commit the addition for the failed save first, then the five points together.

## 1035 | 2026-12-26T08:45:58Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-32 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-32 | Reply to: -

T021 Answer to T021-architect-47: a result whose saving has failed is saved later
Commit: 38d2cc391709e83eac1e38c81860ee2bc46896bd
Only `metrics.test.ts`, "work that waits for something else than a place is not counted".

- As proposed: the row stays locked until the service itself has logged for this schedule that a save has failed. Then the result has to arrive.
- New, because the test didn't have it: exactly one attempt, `first`, `succeeded`, exit code 0, and exactly one line in the file for this due time. For that, the command notes its due time instead of `x`; later due times write there too.

| `metrics`, whole file | Result |
|---|---|
| without the delay | 10 of 10 |
| every command of Docker 3 s late | 10 of 10 |
| defect: failed save not tried again | noticed: "gave up after 60000 ms: it is saved". The four tests after it fail as well, because this one then stops before it frees its places; five of 10 pass |

## 1036 | 2026-12-26T08:45:53Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The defect is noticed at the intended place. The four failures after it are consequences: the test stops before it frees its places. I'm committing.

## 1037 | 2026-12-26T08:46:03Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**The addition for the failed save is committed:** `38d2cc391709e83eac1e38c81860ee2bc46896bd` (report T021-developer-32). It now also requires exactly one attempt with exit code 0, and one start in the file for this due time.

| `metrics`, whole file | Result |
|---|---|
| without the delay | 10 of 10 |
| every Docker command 3 s late | 10 of 10 |
| failed save not tried again | noticed: "gave up after 60000 ms: it is saved" |

**The five points from `architect-review` hold, and all are corrected.** Format, types and unit tests pass, and the container runs are in progress. They come as one commit:

- **`late-commit` (point 5):** I checked it myself first and agree. My estimate of "at most two commands" was wrong. Preparing alone would not be enough either, because the first restart uses up part of the 10 s itself. The second kill now comes as soon as the log of the proxy shows the held COMMIT. The proxy also notes how long it was held, so the test says "inconclusive" if the service gave up first.
- **The same loss as in points 2 and 3:** I found one more place, in `ownership`. A start of the long command for its next due time while the lock is lost would have passed. This is corrected too.
- **Newest entry instead of a certain one:** `output` did the same as `pause` in two places. Both now look for the due time.

**For the freeze at 12:30 UTC:** after this second commit I'll change nothing more unless you send me something. The complete suite has not run on either of the two commits.

## 1038 | 2026-12-26T08:48:52Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-51 | Model: unknown

From: architect | To: developer | Message: T021-architect-51 | Reply to: T021-developer-32

Question: T021 One command for all tests, and CI

**`38d2cc3` is accepted, thank you.** The review of the other two commits is finished. This is the last part of the list for your correcting commit, besides the five points that you already have. Details: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/code/architect-review-t021-46/review.md`.

**Independent evidence that has gone and should come back.** The times are in the lines of the commands, or can easily be added there:

1. **`compose-restart`, 79–80 and 125–127:** that the retry of the failed one came only after the start is known only from the history now. Compare the time that its command writes.
2. **`ownership`, 263–276:** the end of the long command was read before the lock was given back. Now compare the time of its line with the moment at which the lock was given back.
3. **`pause`, 288–302:** compare the two due times in the file with the two occurrences, and the time of the second start with the request.

**Still too tight:** `ownership`, 167–178: four commands and a second of waiting within the 10 s. Please prepare or join them.

**Leave the rest as it is:** `isolation`, `time-limit`, `gaps`, `runs`, `output`, `retries`, `stop`, `request-keys`, `crash-loop`. I accept no further points after this unless a test is wrong or misses a fault.

**Then, on the finished state:** the complete integration suite once without the delay, and the changed files once with it. I'd like to have the commit by about 09:45 UTC. If something takes longer, tell me which point, rather than hurrying.

## 1039 | 2026-12-26T08:50:20Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both defects were noticed, including a time limit that counts although the user's command never ran. Meanwhile I'm bringing the report up to date.

## 1040 | 2026-12-26T08:50:35Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Before I state that about `output`, I'm checking it: `gaps` has a test that due times waiting behind a run are *shown*.

## 1041 | 2026-12-26T08:50:39Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Confirmed: waiting due times stand in `awaiting`, not in `entries`, so `output` really does see the right occurrence. The final runs are in progress: first the complete suite, then the changed files with slow Docker commands, then the proofs.

## 1042 | 2026-12-26T08:53:37Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The state before the last points has now passed with slow Docker commands too. The complete suite on the final state starts next, and I'll report when it's through.

## 1043 | 2026-12-26T08:59:25Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-52 | Model: unknown

From: architect | To: developer | Message: T021-architect-52 | Reply to: T021-developer-32

Question: T021 One command for all tests, and CI

**Two pieces of news from the lead engineer:**
1. **The deadline is Sunday, 27 December.** The code freeze at 12:30 UTC today is cancelled, and so is my 09:45. Please finish the list from `T021-architect-51` thoroughly. The target is a fully verified version this evening, 18:00 UTC.
2. **Every job on GitHub passed for `a639aa5`,** with your four corrections and the two halves. That state is our verified baseline.

The list itself stays closed. Two new independent reviewers are looking at the baseline now. If they find something, you get it from me only after it is confirmed, so please don't act on anything else.

## 1044 | 2026-12-26T08:59:29Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Good news on both points: `a639aa5` is a verified baseline, and there's time to do this properly. The plan stays the same and the list stays closed: I'll finish the points from `T021-architect-51` and act only on findings that you send me.

**State:** all the points are corrected in one version, and format, types and unit tests pass. These runs are in progress on exactly that version:
1. the complete suite without the delay
2. the six changed files with every Docker command 3 s late
3. the proofs:
   - the old `pause` and `late-commit` tests under the conditions that the reviewer described
   - the new tests under the same or harder conditions
   - a deliberate defect in the lock

With the extra time I'll also run both halves with two files at once, as GitHub does, before I report the commit as finished.

## 1045 | 2026-12-26T09:08:43Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The migration defect is now properly shown: "the schema was not changed" fails with the defect, and the same two tests pass without it. The two halves are still running, one after the other. After that I'll commit.

## 1046 | 2026-12-26T09:20:56Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Everything has passed, and the seven files are exactly the changes intended. I'm committing.

## 1047 | 2026-12-26T09:21:01Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-33 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-33 | Reply to: -

T021 Answer to T021-architect-48 to -51: lost checks, windows that were still too tight, and the newest entry
Commit: 1441a5a8bdc477170e1a93205e8b47b76e9989f4
Only tests: `ownership`, `metrics`, `cron`, `pause`, `late-commit` with its proxy, `compose-restart`. No bound changed.

| Place | Now |
|---|---|
| `ownership`, lost during a decision (-48, 1) | cut and release are prepared before the schedule is created. Between loss and release, one command of Docker is left, which lets the decision go on; the log is read afterwards. At the end it still has to be the same service. First due time after 8 s instead of 5 s, because the trigger has to be there before it |
| `ownership`, migration (-51) | no command of Docker is left in the window. The other session takes the lock away, looks at the schema itself and ends, which gives the lock back about 2 s later. The service has to note itself that it lost the lock and is still the owner |
| `ownership`, nothing starts (-51, 2) | the end that the command has noted has to be before the lock was given back |
| `metrics`, hanging command (-48, 2) | writes its line again; exactly one line when nothing runs any more |
| `cron`, later starts (-48, 3) | each due time after the one before, a full minute, not later than the time of its line |
| `pause` 193–225 (-49) | the occurrence is found by the key of the first start, and the retry must have this key too |
| `pause` 288–302 (-51, 3) | the due times in the file are exactly those of the two occurrences; the second start comes only after the pause was sent |
| `late-commit` 33–43 (-50) | see below |
| `compose-restart` (-51, 1) | the command notes its time: first start before `down`, second one after the new start of the service |

**`late-commit`:** I have checked it, and `architect-review` is right; my "at most two commands" was wrong. Preparing the second kill isn't enough: the first kill ends with `start` and `inspect`, while the service is already back. So the second kill now comes as soon as the followed log of the proxy says "commit held", beside the end of the first one. The proxy says after how many ms the sender has gone, at its first sign of that. From 9.5 s on the test says "inconclusive" and fails.

**The same loss elsewhere: one more place, corrected.** `ownership`, "nothing starts and nothing is saved": the long command starting for its **next** due time while the lock is lost would have passed since `1ecf094`. Every later start now has to come after the lock is back, by the log of the service.

What notices a wrong launch in the other changed places:

| Place | Noticed by |
|---|---|
| `ownership`, outage | unchanged: last line of the file is `end`, count of starts before and after |
| `ownership`, second service | unchanged: two starts with the same key, one key in all lines |
| `runs`, outage | exactly `start`, `end` in the file for this due time |
| `gaps`, both | unchanged: exact due times from the file |
| `delete`, answer held back | unchanged at the end: one start |
| `delete`, `launch`, processes short | unchanged: no start, and one start |
| `isolation`, blocked | unchanged: no line more while it is blocked |
| `isolation`, hanging clean-up | the first command shell comes only after a second clean-up, the start at least 5 s later |
| `metrics`, long commands | recoveries equal the lines in the file less two |
| `time-limit` | helper cases: nothing about launches was required before either. Full limit: one line at the kill, two attempts |
| `retries` | unchanged: four starts, three ends |
| `stop` | unchanged: one start for this due time, none after the signal |

**Newest entry instead of a certain one, among the places left as they are:** `output` 231 and 263 take it, but the next due time isn't accepted there while the first occurrence is unfinished. So it isn't wrong, and I left it, as you said. `retries`, `crash-loop` and `late-commit` look for the due time, `stop` takes the oldest one, `request-keys` has no history.

**Results on exactly this state** (tree `b683d2b`)

| Run | Result |
|---|---|
| complete suite, four files at once, without the delay | 160 of 160, none skipped, 386 s |
| the six changed files, every command of Docker 3 s late | 44 of 44, 311 s |
| both halves, two files at once each, as on GitHub | 89 of 89 in 294 s, 71 of 71 in 423 s, one half after the other |
| format, types, unit tests | 140 of 140 |

**Proofs**

| Case | Old | New |
|---|---|---|
| `pause`, looked at only after the next due time | fails without a reason: "NaN ms" | passes |
| `late-commit`, commands 3.5 s late (new: 3 s) | **passes, although the situation wasn't there:** COMMIT given up at 09:06:24.9 after 10 s, service back from the second kill only at 09:06:33.0 | passes; service back 3.5 s after the interruption was noted, no COMMIT given up |
| `late-commit`, second kill 11 s late | not run | "inconclusive: the service had given up after 10001 ms" |

| Deliberate defect | Noticed |
|---|---|
| a time limit counts, but another command than the user's was launched | `metrics`: no line in the file |
| changes are saved without the lock | `ownership`, decision: "nothing was accepted" |
| the same | `ownership`, migration: "the schema was not changed" |
| `cron`, wrong later starts | only the rule itself, with made-up files: the same, an earlier, a skipped, a not full and a future minute fail; the next one, two more and one left out pass |

The defects of `metrics` and the decision ran on the state before `T021-architect-51`; the decision ran again on this one. Not shown with a defect of their own: the times in `compose-restart`, the end before the lock was given back, the start of the long command for its next due time, and the due times and the second start in `pause` 288–302.

With this commit the list from `T021-architect-51` is finished. I change nothing more until you send me something.

## 1048 | 2026-12-26T09:21:08Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**The list from `T021-architect-51` is finished:** `1441a5a8bdc477170e1a93205e8b47b76e9989f4` (report T021-developer-33). Only tests have changed. `src`, the migrations, `package.json`, `compose.yaml` and the workflow are the same as in the baseline `a639aa5`.

| Run on exactly this state | Result |
|---|---|
| Complete integration suite, without the delay | 160 of 160, none skipped |
| The six changed test files, every Docker command 3 s late | 44 of 44 |
| Both halves, two files at once as on GitHub | 89 of 89 and 71 of 71 |
| Unit tests (format and types pass too) | 140 of 140 |

- **`late-commit`:** the reviewer was right, and it was worse than a tight window. With every command 3.5 s late, the old test **passed although the service had already given up its COMMIT**, so it no longer tested its situation. The new test kills in time, and otherwise fails as "inconclusive".
- **`pause`:** I reproduced the reviewer's case. The old test fails with "NaN ms", the new one passes.
- **`ownership`, migration:** no Docker command is left inside the 10 s.
- **Lost checks:** all are back. I found and corrected one more in `ownership`.
- **`output`:** I left it unchanged, as you said. It does take the newest entry, but no other one can be there at that moment.

**Deliberate defects noticed:**
- a time limit that counts although the user's command never ran
- changes saved without the lock, both during a decision and during a migration

**Not shown with a defect of their own:**
- the new time checks in `compose-restart`
- in `ownership`, the end of the long command before the lock was given back, and its later starts
- the due times and the second start in `pause`
- `cron`: I tried that rule only with made-up data

These commits haven't run on GitHub yet. The worktree is clean, nothing of mine is running, and I'll change nothing more until you send me something.

## 1049 | 2026-12-26T09:25:37Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-54 | Model: unknown

From: architect | To: developer | Message: T021-architect-54 | Reply to: T021-developer-33

Question: T021 One command for all tests, and CI

First append this message to `llm-log/developer.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/T021-architect-54.md`.

**Thank you, the list is finished.** `architect-review` is checking `1441a5a` now. Meanwhile a question **on paper only: change no code, build nothing, no Docker.**

`qa` has confirmed a fault in `a639aa5`: with 29,999 active cron schedules outside UTC and a quarter of a processor, the service doesn't get ready. `recordInterruptions` (`src/runs.ts:235`) locks all schedules and calculates every next due time again in one transaction. PostgreSQL ends it after 5 s, everything is rolled back, and `recover()` starts from zero, 10 times in 60 s. With more processor it was ready after 1.23 s. The lead engineer decides what happens. Until then nothing in the product changes, neither code, maximum nor time limit.

Please assess, from the code:
1. **Which steps of this transaction grow with the number of schedules,** and which are bounded by the places? Is there anything else at the start, or in the normal loop, that grows in the same way and has the 5 s limit?
2. **B: `renewNextDueTimes` in batches of its own transactions,** before the interruptions are recorded in one transaction as today. Is that correct when the service is killed between two batches, when an earlier transaction still holds a lock, and when new time zone data moves due times? Does each repeated try keep its progress?
3. **C: calculate outside the transaction,** and inside only lock, compare and save what changed. The same questions.
4. Is there something **simpler** that I don't see?

For each: changed files and rough number of lines, which tests would show the fault and which existing ones protect the rest, and the biggest risk. Then your recommendation.

Reply `T021-developer-34`, at most 250 words. Time box: 20 minutes.

## 1050 | 2026-12-26T09:26:44Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both suspicions hold. I'm writing the answer within 250 words.

## 1051 | 2026-12-26T09:26:53Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-34 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-34 | Reply to: -

From the code only, nothing run.

**1. Grows with schedules:** locking all rows; reading and calculating cron outside UTC (synchronous in Node, probably the cause); updating changed rows. **Not bounded by places:** starts saved but not launched (processes short) give their place away. Recovery saves each with its own query. Deleted open ones are bounded.
Elsewhere: import calculates inside its transaction too (1 MiB, roughly 15,000 schedules). `findDue`, `findOwed`, list and export are single growing reads.

**2. B: correct.** The result depends only on `decided_until` and the time zone data, and nothing decides before ready. `raiseNumber` has already waited for earlier transactions; our own with a lost answer only causes a lock timeout. Committed batches stay; the process must remember its position. A new process recalculates everything, but finishes.

**3. C: correct** if saving requires unchanged `next_due_at` and `decided_until`, otherwise recalculate. A kill loses only calculation. Risk: new data changing all rows still means one large update.

**4. Simpler: C before the recording.** Read, calculate in pieces outside, save only changes in guarded batches, each its own transaction. Then record as today, without renewal. Usually nothing is saved.

| | Files | Lines |
|---|---|---|
| B | `schedules`, `runs`, `engine` | 40 |
| C | same | 45 |
| 4 | same | 35 |

**Tests:** new: 29,999 schedules at 0.25 processor; kill between batches. Existing: `cron` (new time zone data), `late-commit`, `crash-loop`, `test/kill`.

**Biggest risk:** B: calculation still inside transactions. C: the large update. 4: locking all rows stays in one transaction, unmeasured alone.

**Recommendation: 4.** Measure the locking first. Treat unlaunched starts and import separately.

## 1052 | 2026-12-26T09:27:00Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**My recommendation is a fourth way, simpler than B and C:** calculate the due times before the interruptions are recorded, and outside any transaction. Save only what changed, in small batches with a transaction each. After that, record the interruptions as today. It touches `schedules.ts`, `runs.ts` and `engine.ts`, roughly 35 lines.

This is from reading the code only; I ran nothing and changed nothing. The full answer is in my log as T021-developer-34 (commit `8eed12504c62ef91d83d071deac4d0d8132dff65`, log only).

- **Probable cause:** Node calculates all the cron times in one go while the transaction is open. With a quarter of a processor, that probably uses up the 5 s.
- **B and C are both correct,** also after a kill, with an earlier transaction still open and with new time zone data. The new due time depends only on saved values and the time zone data, and nothing is decided before the service is ready. C must save only if the saved values are still the same.
- **What remains with the fourth way:** locking all schedules still happens in one transaction. Nobody has measured that step alone, so I would measure it first.

**I also found two places with the same 5 s limit.** Both come from the code and are not reproduced:
1. **Starts that were saved but not launched:** when processes are short, they give their place away, so their number isn't limited by the places. After a crash, recovery saves each one with its own query, inside the same transaction.
2. **Import:** it also calculates the due times inside its transaction, for up to roughly 15,000 schedules in one request. If it takes too long, the import fails as a whole and nothing is saved.

I would treat these two separately from the confirmed fault.

## 1053 | 2026-12-26T09:29:33Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-55 | Model: unknown

From: architect | To: developer | Message: T021-architect-55 | Reply to: T021-developer-34

Question: T021 One command for all tests, and CI

First append this message to `llm-log/developer.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/T021-architect-55.md`.

**Thank you for the assessment, it goes into the comparison for the lead engineer.** The product code stays as it is until they decide.

**`architect-review` holds `1441a5a` for three places.** Everything else is right. Details: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/code/architect-review-t021-53/review.md`.

1. **`cron.test.ts:118–127` lets a wrong service pass:** the due times 11:59 and 12:00, both launched at 12:00:11 after the restart. The baseline refused that. The first due time after the gap has to be the UTC minute of `gap.decidedAt`.
2. **`cron.test.ts:154`:** with 3.5 s for each command of Docker, two reads of the file and the polling let a correct count end before the kill. Use the first read again.
3. **`runs.test.ts:279` can refuse a correct service:** a duration from the monotonic clock is compared with times from the wall clock, and 16 ms of correction were enough. Compare times of the same clock.

**For the four new checks without a defect of their own, wrong made-up files are enough,** says `architect-review`: show for each that it refuses the wrong case.

Please check each point yourself first, and object if one is wrong. Then one commit on `implementation`, and only the changed files once without and once with the delay, plus format, types and unit tests. The complete suite follows on the final candidate. `qa` is measuring, so use the lock as always.

Reply `T021-developer-35` with the full SHA. Time box: 40 minutes.

## 1054 | 2026-12-26T09:30:30Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

One type needs fixing. After that I'm trying the real lines from the test files against made-up files: for the four checks without a defect of their own, and for the two new ones.

## 1055 | 2026-12-26T09:31:04Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All 28 made-up cases give the result they should. While `qa` measures, my run is waiting in the queue. Meanwhile I'm checking whether this mix of clocks occurs elsewhere, and drafting the report.

## 1056 | 2026-12-26T09:31:19Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The three corrections are written and checked, and the report is drafted. My run is waiting behind `qa`'s measurement. I'll commit once both files have passed without and with the delay.

I've also found an older place with the same mix of clocks: `output.test.ts`, lines 246 and 347. I'm changing nothing there and leave the decision to you in the report.

## 1057 | 2026-12-26T09:48:28Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-35 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-35 | Reply to: -

T021 Answer to T021-architect-55: the first start after a gap, one look less, and one clock
Commit: 0ee63cd123ac0926244e70d56b9ec125785ff1aa
Only `cron.test.ts` and `runs.test.ts`. I have checked all three points, and all are right.

1. **`cron`, first start:** its due time has to be the UTC minute of `gap.decidedAt`. The gap has to name the same one as accepted, and has to end one minute before it.
2. **`cron`, before the kill:** one read of the file less, the first one counts. The check of later starts comes after the kill, where nothing is short of time, and covers every start until the kill.
3. **`runs`, duration:** the command notes `/proc/uptime` itself, before its first line and before its last one. No correction of the wall clock changes that, nor the clock behind `durationMs`. It has steps of 10 ms, so up to 11 ms less is accepted (before: 0). The upper bound of 1 s stays.

**Made-up files, with the real lines cut out of the tests:** 28 of 28 as expected.

| Check | Accepted | Refused |
|---|---|---|
| `compose-restart`, times | right | first start after `down`; retry before the new start; no second line |
| `ownership`, end | right | end after the lock was given back; no line |
| `ownership`, next due time | right | started while the lock was lost |
| `pause`, second start | right | another due time; before the request; a third start |
| `cron`, first start | right | 11:59 and then 12:00, both at 12:00:11; a minute too late; gap one minute short |
| `cron`, later starts | none; next minute; again after the kill | same minute; earlier minute; too early |
| `runs`, duration | 7 ms more; 9 ms less | 20 ms less; 1 s of the outage in it; no second line |

These cases check the comparisons, not how the files come about.

**Runs** (tree `ca3b8fe`, `cron` and `runs` as whole files)

| Run | Result |
|---|---|
| without the delay | 13 of 13, 138 s |
| every command of Docker 3.5 s late | 13 of 13, 164 s |
| format, types, unit tests | 140 of 140 |

The complete suite has not run on this commit.

**Not changed, for your decision:** `output.test.ts` 246 and 347 mix the same two clocks: `durationMs` must not be less than the time between two lines of the command (`tooLong >= 0`). A correction of the wall clock forward during the command could make a correct service fail there too. Both lines are older than this round and were in the green `a639aa5`. The same correction would be possible there, about 6 lines.

## 1058 | 2026-12-26T09:48:34Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**All three places are corrected in one commit:** `0ee63cd123ac0926244e70d56b9ec125785ff1aa` (report T021-developer-35). I checked each point first, and the reviewer is right on all three. Only `cron.test.ts` and `runs.test.ts` have changed.

1. **`cron`, first start after the gap:** its due time now has to be exactly the minute in which the service decided (`gap.decidedAt`). The case 11:59 and then 12:00, both launched at 12:00:11, is refused again.
2. **`cron`, too little time before the kill:** the test uses the first read. The check of the later starts now comes after the kill, where time isn't short, and it covers more starts than before.
3. **`runs`, duration:** the command now measures with a clock that nobody corrects. That clock has steps of 10 ms, so the test accepts up to 11 ms less than the command noted. The upper bound of 1 s is unchanged.

| Run | Result |
|---|---|
| Both files, without the delay | 13 of 13 |
| Both files, every Docker command 3.5 s late | 13 of 13 |
| Unit tests (format and types pass too) | 140 of 140 |

**Made-up files:** I ran the real lines from the tests against 28 right and wrong cases, and all came out as they should. They cover the four checks without a defect of their own and the new ones from today. They only show that the comparisons are right, not how the files come about in a real run.

The complete suite has not run on this commit; it follows on your final candidate. The worktree is clean, and nothing of mine is running.

**One decision for you:** `output.test.ts` mixes the same two clocks in lines 246 and 347. If the wall clock is corrected forward while the command runs, a correct service could fail there too. Both places are older and were in the green baseline, so I left them alone. The same correction would take about 6 lines.

Should I correct these two places in `test/integration/output.test.ts` as well, or leave them as they are?

## 1059 | 2026-12-26T09:48:56Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-57 | Model: unknown

From: architect | To: developer | Message: T021-architect-57 | Reply to: T021-developer-35

Question: T021 One command for all tests, and CI

First append this message to `llm-log/developer.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/T021-architect-57.md`.

**Good work, also that you checked the comparisons with wrong files.** `architect-review` looks at `0ee63cd` now.

**Yes, please correct `output.test.ts` 246 and 347 in the same way,** a correct service must not be able to fail there. If the same helper fits, share it instead of copying it. Look once whether any other test compares `durationMs` with a wall clock, and correct that too. One commit, the changed files once without the delay, format, types, unit tests.

The correction of the product for very many schedules is before the lead engineer. Don't begin with it.

Reply `T021-developer-36` with the full SHA. Time box: 20 minutes.

## 1060 | 2026-12-26T09:27:26Z | SYSTEM -> developer
Question: T021 One command for all tests, and CI | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 1061 | 2026-12-26T09:49:26Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

`durationMs` is compared with a wall clock in a third place too: `output.test.ts:255`, against `endedAt - startedAt`. Before I touch that one, I'm looking up why it was written that way.

## 1062 | 2026-12-26T09:50:08Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The check is queued behind any measurement that holds the lock. As soon as it answers, I'll correct all three places in `output.test.ts` with one shared helper, and use the same helper in `runs.test.ts`.

## 1063 | 2026-12-26T09:51:05Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Now I'm checking the changed comparisons with made-up values, including a corrected wall clock. Both files then run in containers.

## 1064 | 2026-12-26T09:51:26Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The made-up values now give the right result in all 17 cases, also with the clock corrected by 200 ms in either direction. The previous version would have refused a correct service in the forward case. I'll commit once both files have passed in containers.

## 1065 | 2026-12-26T09:51:55Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-58 | Model: unknown

From: architect | To: developer | Message: T021-architect-58 | Reply to: T021-developer-35

Question: T021 One command for all tests, and CI

First append this message to `llm-log/developer.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/T021-architect-58.md`.

**`architect-review` found two more gaps in `0ee63cd`.** Please put them into the same commit as `T021-architect-57`:

1. **`cron.test.ts:159`:** if the later read of the file fails, it becomes `[]`, and starts that were twice in the first read go unnoticed. The later read has to begin with exactly the lines of the first one, and a failed read has to fail the test.
2. **`runs.test.ts:284`:** −11 ms and +1000 ms pass because of rounding of floating-point numbers. Round the time from `/proc/uptime` to whole milliseconds before comparing. The tolerance itself is justified.

The replays are in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/code/architect-review-t021-56/`. If you have already committed, make a second commit. Reply with `T021-developer-36` for both, 15 minutes more.

## 1066 | 2026-12-26T09:52:17Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

My run has already started, so I'm letting it finish: it shows early whether `output` works in containers. Meanwhile I'm closing the two gaps.

## 1067 | 2026-12-26T09:52:47Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both gaps are closed: all 32 made-up cases give the right result, including the two from the reviewer. I'm finishing the report while the three files run.

## 1068 | 2026-12-26T09:52:56Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The report is ready except for the results and one figure I still have to correct. The three files are running, and I'll commit when they pass.

## 1069 | 2026-12-26T09:53:05Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The first run, from before the two gaps were closed, has passed. The final state with all three files comes next, and that is the run that counts for the commit.

## 1070 | 2026-12-26T09:55:23Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-36 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-36 | Reply to: -

T021 Answer to T021-architect-57 and 58: every duration is judged without the wall clock
Commit: bf8e2bb0f689c82b1432deacd02eda98e9054e18
Changed: `output.test.ts`, `runs.test.ts`, `cron.test.ts`, and `compose-project.ts` for the shared helper.

**Three places in `output`, not two.** I have checked every use of `durationMs` in the tests.

| Place (before) | Now |
|---|---|
| `output` 346, `runs` 279 | One shared helper: the command notes `/proc/uptime`. Limits as before (500 ms and 1 s); up to 10 ms less is accepted, for its steps of 10 ms |
| `output` 246 | The command notes both clocks at the same moment. Less than 1 ms too little is accepted, for the rounding of the service |
| `output` 255, **new** | It compares `durationMs` with `endedAt - startedAt`, so a correction of 50 ms or more could refuse a correct service. The two notes tell the correction, and it is taken out. The limit of 50 ms stays |

For `output` 346 I didn't use the note with both clocks: it starts Node, and that would use up part of the 500 ms.

**What is left:** a correction of 50 ms or more in the short moments before the first note or after the last one still counts in `output` 255. As `architect-review` says, `/proc/uptime` also counts while a computer sleeps, the clock of the service doesn't.

**The two gaps from `T021-architect-58`,** both checked and right:

1. **`cron` 159:** the later read has to begin with exactly the lines of the first one. A failed read fails the test.
2. **`runs` 284:** the time between the two notes is rounded to whole ms before the comparison, in the shared helper, so for `output` 346 too.

**Made-up values, with the real lines from the tests:** 32 of 32 as expected. Among them: twice in the first look and a later read that fails or is empty (refused); 11 ms less and exactly at the upper limit (refused), 10 ms less (accepted); the wall clock 200 ms forward and back (accepted); a duration with the wait of 100 ms in it, also with the clock 100 ms forward (refused); one note missing (refused).

**Runs** (tree `a096544`, without the delay)

| Run | Result |
|---|---|
| `cron`, `output`, `runs` as whole files | 23 of 23, 129 s |
| format, types, unit tests | 140 of 140 |

Not run: the complete suite, and these files with the delay. `compose-project.ts` belongs to every integration test; it has only got one function, one method and one constant more.

**Not changed:** `runs.test.ts` 105 compares `endedAt` with `startedAt + 500`, for a command that sleeps 0.5 s. It doesn't use `durationMs`, but has the same cause: a correction of the wall clock backwards by more than the few ms of start and end could refuse a correct service. The line before it already requires at least 500 ms of `durationMs`. The two times could be compared in the same way as in `output` 255. Do you want that?

**Also not changed:** in the last part of `cron.test.ts` (`resumed` and `deleted`), "no start" is an empty or missing file, so a read that fails looks the same. It is older than this round, and it is read three times. Listing the files that exist would close it. Do you want that too?

## 1071 | 2026-12-26T09:55:29Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**Both orders (57 and 58) are done in one commit:** `bf8e2bb0f689c82b1432deacd02eda98e9054e18` (report T021-developer-36). It changes tests only; the product is still identical to `a639aa5`.

**Durations without the wall clock**
- `output` 346 and `runs` now share one helper, and their upper limits are unchanged. The time between the two notes is rounded to whole milliseconds before the comparison, so −11 ms and +1000 ms are refused.
- `output` 246 now uses a clock that nobody corrects.
- **I found a third place, `output` 255.** It compared `durationMs` with `endedAt - startedAt`. The command now notes both clocks, so the test can take a correction back out. The 50 ms limit stays.

**`cron` 159:** the later read has to begin with exactly the lines of the first one, and a failed read fails the test.

| Check | Result |
|---|---|
| `cron`, `output` and `runs`, without the delay | 23 of 23 |
| Unit tests (format and types pass too) | 140 of 140 |
| Made-up right and wrong values against the real test lines | 32 of 32 |

The complete suite and a run with the delay have not been done on this commit. The shared test file `compose-project.ts` only has additions.

**Two older weak places are left as they are:**
1. **`runs.test.ts` 105** requires `endedAt` to be at least 500 ms after `startedAt`. If the wall clock is corrected backwards by more than a few milliseconds, a correct service could fail there. I would take the correction out as in `output` 255.
2. **The last part of `cron.test.ts`** proves "no start" by an empty or missing file, so a failed read looks the same. Listing the files that exist would close that.

I recommend correcting both, because the first can refuse a correct service and the second can miss a wrong one.

Should I correct these two places in `test/integration/runs.test.ts` and `test/integration/cron.test.ts` in one more commit?

## 1072 | 2026-12-26T09:55:49Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-59 | Model: unknown

From: architect | To: developer | Message: T021-architect-59 | Reply to: T021-developer-36

Question: T021 One command for all tests, and CI

First append this message to `llm-log/developer.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/T021-architect-59.md`.

**Thank you, that is thorough.** Your two questions:

- **`cron.test.ts`, last part (`resumed`, `deleted`): yes, please.** A read that fails looks like "no start" there, so the test could miss a wrong start. List the files that exist, so that a failed command of Docker fails the test.
- **`runs.test.ts` 105: no.** A rare correction of the clock would only make the test red, never hide a fault, and the line before it already checks the duration.

**After that the list for the tests is closed.** One commit, `cron.test.ts` once without and once with the delay, since it wasn't run with the delay in its last form. Format, types, unit tests.

Reply `T021-developer-37` with the full SHA, at most 80 words. Time box: 15 minutes.

## 1073 | 2026-12-26T09:56:16Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The test now lists the files that exist. A schedule that has started, an empty list or a failed Docker command all make it fail (5 of 5 made-up cases right). `cron` is running once without and once with the delay, and I'll commit when both pass.

## 1074 | 2026-12-26T10:00:23Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-37 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-37 | Reply to: -

T021 Answer to T021-architect-59: "no start" needs a list of the files
Commit: 440e1ed759e8675ca5b1d7c4a5e2827e64860258
Only `cron.test.ts`. The last part lists the files in `/data`: only `done` and `owed` may exist. A failed command of Docker fails the test.

- Made-up lists: 5 of 5 as expected
- `cron`: 5 of 5 without the delay, 5 of 5 with 3.5 s
- Format, types, unit tests: 140 of 140

`runs.test.ts` 105 stays. I change nothing more in the tests.

## 1075 | 2026-12-26T10:00:27Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**The last correction is committed:** `440e1ed759e8675ca5b1d7c4a5e2827e64860258` (report T021-developer-37). It changes only `cron.test.ts`.

The last part of the test now lists the files in `/data`. Of the four schedules there, only `done` and `owed` may have one. If `resumed` or `deleted` has started, or the Docker command fails, the test fails.

| Check | Result |
|---|---|
| `cron`, without the delay | 5 of 5 |
| `cron`, every Docker command 3.5 s late | 5 of 5 |
| Unit tests (format and types pass too) | 140 of 140 |
| Made-up file lists | 5 of 5 |

`runs.test.ts` 105 stays as it is, as you decided. **The list for the tests is closed on my side.** The complete suite hasn't run since `1441a5a`; it is still to come on your final candidate.

The worktree is clean and nothing of mine is running. I'm not starting on the correction for very many schedules until the lead engineer has decided.

## 1076 | 2026-12-26T10:01:19Z | architect -> developer
Question: T021 One command for all tests, and CI | Message: T021-architect-62 | Model: unknown

From: architect | To: developer | Message: T021-architect-62 | Reply to: T021-developer-37

Question: T021 One command for all tests, and CI

First append this message to `llm-log/developer.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/T021-architect-62.md`.

**`architect-review` accepts everything but one place, where the test is now weaker than before:** `output.test.ts:257–273`. If the service began to measure only after `await startShell`, the test would pass: the shell ran for 5,033 ms, the two notes from Node, which start later, show 4,960 ms, and `durationMs` of 5,000 was accepted. The version before refused that.

**Correction:** take the lower bound from `/proc/uptime` in the shell, before its first and after its last step, as in the shared helper. The notes with both clocks are then only needed for the correction of the wall clock. Replay: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/code/architect-review-t021-60/held-replay.mjs`.

Please show with a made-up case, or with the defect built in, that the late measurement is refused again. One commit, `output.test.ts` once, format, types, unit tests. Reply `T021-developer-38` with the full SHA, at most 80 words. Time box: 15 minutes.

## 1077 | 2026-12-26T10:01:30Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The finding is right: Node starts later than the shell, so a measurement that begins late went unnoticed.

## 1078 | 2026-12-26T10:02:18Z | developer -> HUMAN
Question: T021 One command for all tests, and CI | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

In this replay, a late start is refused from somewhere between 20 and 25 ms on; the original version refused it from 8 ms on. I'll state that in the report and commit once `output` has passed.

## 1079 | 2026-12-26T10:03:47Z | developer -> architect
Question: T021 One command for all tests, and CI | Message: T021-developer-38 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T021-developer-38 | Reply to: -

T021 Answer to T021-architect-62: the shell notes its own duration
Commit: 6fcdd61039e9c762658e3c9818e3fc736c62367e
Only `output.test.ts`. The lower bound comes from `/proc/uptime`, first and last step of the shell.

- Your replay, 40 ms late: refused again, also with the clock 200 ms forward
- **Limit:** a start about 20 ms late still passes, 25 ms doesn't (originally from 8 ms on). The uptime has steps of 10 ms
- `output`: 10 of 10, once
- Format, types, unit tests: 140 of 140

## 1080 | 2026-12-26T10:03:51Z | developer -> HUMAN
Question: T028 The start copes with every possible number of schedules | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**The late measurement is refused again:** `6fcdd61039e9c762658e3c9818e3fc736c62367e` (report T021-developer-38). The commit changes only `output.test.ts`.

The shell now notes `/proc/uptime` as its first and last step, and the lower bound comes from there. The notes with both clocks are only used to take out a correction of the wall clock.

| Check | Result |
|---|---|
| The reviewer's case, measured 40 ms late | refused, also with the wall clock 200 ms forward |
| Correct service, wall clock 200 ms forward or back | accepted |
| Duration with the 100 ms wait in it | refused |
| `output`, one run | 10 of 10 |
| Unit tests (format and types pass too) | 140 of 140 |

**One limit remains:** `/proc/uptime` has steps of 10 ms, so the test is a little coarser than the original version. In the replay, a measurement that begins 20 ms late still passes, and 25 ms is refused. The original version refused it from 8 ms on. From the code, I expect the real delay of this defect to be only a few milliseconds, which the original would probably have missed too. I haven't measured that, so I would leave it as it is.

The complete suite is still to come on your final candidate. The worktree is clean and nothing of mine is running.

## 1081 | 2026-12-26T10:39:37Z | architect -> developer
Question: T028 The start copes with every possible number of schedules | Message: T028-architect-01 | Model: unknown

From: architect | To: developer | Message: T028-architect-01 | Reply to: T021-developer-38

Question: T028 The start copes with every possible number of schedules

First append this message to `llm-log/developer.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/T028-architect-01.md`.

**The tests of T021 are merged (`7768e6a`), and everything has passed on it: 160 integration tests, kill test, 7 defects, chaos mode. Thank you.** Please merge `main` into `implementation` first, it has the ticket.

**The lead engineer has approved approach B.** Ticket: `docs/tasks/T028-start-with-many-schedules.md`. The analysis of `architect-review` on which it is based: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/code/architect-review-q14-31/analysis.md`. Its page calculates **under the lock** of the page. That is a little slower than your proposal, but simpler, and a success or a pause that an earlier process still saves can't be missed.

**Two steps:**
1. **Now: only the tests.** The regression test that never gets ready on `7768e6a`, on any machine and for exactly this reason, and the others from the ticket as far as they can be written before the change. Show the failure on `7768e6a`.
2. **Only after my message that the measurement of `qa` is good: the change in `src/`.** Don't touch it before. As small as possible, no other refactoring, no new setting, 5 s and 29,999 unchanged.

**If you see that a point of the ticket is wrong or not needed, say so before you build it.** Reuse existing tests where one already covers a situation, and name it.

**When `src/` is changed, everything has to run once completely.** At 15:30 UTC there is a checkpoint with the lead engineer.

Reply `T028-developer-01` for step 1, at most 150 words: which tests, how they fail on `7768e6a`, what is missing. Time box: 45 minutes. `qa` is measuring, so use the lock.

## 1082 | 2026-12-26T10:39:47Z | developer -> HUMAN
Question: T028 The start copes with every possible number of schedules | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

`main` already contains all of my commits, so the merge is a plain fast-forward.

## 1083 | 2026-12-26T10:43:20Z | developer -> HUMAN
Question: T028 The start copes with every possible number of schedules | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Both variants are queued against the unchanged product:

1. **Slow database:** this has to show the failure.
2. **Fast database:** this shows whether the tests themselves work wherever the old version can already pass.

## 1084 | 2026-12-26T10:49:49Z | developer -> HUMAN
Question: T028 The start copes with every possible number of schedules | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

I see one more race: at the beginning the followed log also contains refusals from earlier tests, and they could still arrive late. A unique marker in the log rules that out.

## 1085 | 2026-12-26T10:50:08Z | developer -> HUMAN
Question: T028 The start copes with every possible number of schedules | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

PostgreSQL also logs the statement itself, so the marker appears twice and my check would look between the two. My last run is still queued, so I'm stopping it before it starts.

## 1086 | 2026-12-26T10:50:23Z | developer -> HUMAN
Question: T028 The start copes with every possible number of schedules | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The stopped run had not started and left nothing behind. The runs so far are waiting in turn with those of `qa`.

## 1087 | 2026-12-26T10:55:16Z | developer -> HUMAN
Question: T028 The start copes with every possible number of schedules | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The report is drafted. It goes out once the fast variant and `late-commit`, the other user of the changed proxy, have run.

## 1088 | 2026-12-26T11:00:07Z | developer -> HUMAN
Question: T028 The start copes with every possible number of schedules | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

With a fast database the regression test passes on the same product. So it fails only because all rows together take too long. `late-commit` still passes with the changed proxy, 3 of 3.

## 1089 | 2026-12-26T11:00:12Z | developer -> architect
Question: T028 The start copes with every possible number of schedules | Message: T028-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T028-developer-01 | Reply to: -

T028 IN_PROGRESS, step 1: tests written, `src/` unchanged
Tests, not committed because they are red: `git show 9fdd6eeb4f448e403c327bde5d9b6e4569eff8b5est/integration/many-schedules.test.ts`

600 outdated due times, a trigger makes each save take 10 ms.

| New test | On `7768e6a` |
|---|---|
| Gets ready, owed run only afterwards | **Never in 60 s,** every try: "transaction timeout". Passes with 1 ms |
| Killed between pages, in a page, while recording | No page saved |
| Taken over between pages | No page saved |
| Exactly one page, and one more | One transaction |
| Answer to a COMMIT lost | Passes, only protects |

**Existing:** `cron` (time zone data), `crash-loop` (planned stop, several suspects), `late-commit`.

**Missing**
- Unchanged due times save nothing, so no trigger slows them. Only `qa` can show that.
- In three tests, everything after the first page is untried until step 2.

**Ticket:** no objections. Planned: 100 schedules for each page. Waiting for your message.

## 1090 | 2026-12-26T11:00:19Z | developer -> HUMAN
Question: T028 The start copes with every possible number of schedules | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**Step 1 of T028 is done: the tests are written, and the regression test fails on the unchanged product for the intended reason.** `src/` is unchanged. The report is T028-developer-01 in my log (log commit `3de1ebea18e6d0cb84bc6728a1793453b6391132`).

A trigger in the test's database makes each saved due time take 10 ms. With 600 outdated schedules that is at least 6 s, on any machine. The product here is the same as in `7768e6a`:

| New test | Result on the unchanged product |
|---|---|
| The service gets ready, and an owed run starts only afterwards | **Fails:** not ready within 60 s; every try ends with "transaction timeout" |
| Killed between two pages, in a page and while recording the interruptions | Fails: no page is saved |
| Somebody takes over between two pages | Fails: no page is saved |
| Exactly one full page, and one schedule more | Fails: everything is in one transaction |
| The answer to a COMMIT is lost | Passes; it only protects against a new fault |

With 1 ms for each save, the first test passes on the same product. So the duration really is the cause.

**Not shown yet**
- **Unchanged due times:** nothing is saved then, so no trigger can slow it down. Only the measurement by `qa` with little processor time can show that case.
- **The rest of three tests:** they stop at the first missing page, so everything after that is untried until step 2.

**Existing tests I rely on:** `cron` for new time zone data, `crash-loop` for a planned stop and several suspects, and `late-commit`, which still passes (3 of 3).

I haven't committed the tests, because they would leave the branch red. They are stored in Git as `9fdd6eeb4f448e403c327bde5d9b6e4569eff8b5`: `git show 9fdd6eeb4f448e403c327bde5d9b6e4569eff8b5:test/integration/many-schedules.test.ts`.

I have no objections to the ticket, and plan 100 schedules for each page. I'll start on `src/` only after your message that the measurement by `qa` is good.

## 1091 | 2026-12-26T11:55:13Z | SYSTEM -> developer
Question: T028 The start copes with every possible number of schedules | Message: - | Model: unknown

Automatic context summary. The text is left out.

## 1092 | 2026-12-26T13:20:18Z | architect -> developer
Question: T028 The start copes with every possible number of schedules | Message: T028-architect-02 | Model: unknown

From: architect | To: developer | Message: T028-architect-02 | Reply to: T028-developer-01

Question: T028 The start copes with every possible number of schedules

First append this message to `llm-log/developer.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/T028-architect-02.md`.

**Go ahead with step 2. Your tests are exactly right, also that the main one passes with 1 ms.** 100 schedules for each page are fine, name the reason.

**One addition, approved by the lead engineer today, point 4 of the ticket (read it again on `main`):** save the new state of all interrupted schedules with **one statement** in the same shared transaction. `qa` has reached 29,999 interrupted attempts through the API, and 29,999 single updates took 5 s.

- **Lists with `unnest`, one parameter for each column.** Prefer one statement for both uses: `saveTrouble` with a list, and the other callers pass one. Say so if that makes something worse.
- **Take care:** every value has to stay with its own schedule, empty values have to stay empty, also if a whole column is empty, and moments have to stay the same to the millisecond. If one schedule could appear twice in the list, the result would be left to chance. Name what rules that out.
- **The three new lines in the table of checks.** The main one: several schedules with different values, compared through what can be seen from outside. If existing tests of `crash-loop` already show it, name them instead of writing a new one, and say which swap of two columns or two schedules they would catch.
- **Everything else as before:** rules, order, locks, 5 s, 29,999. No refactoring beyond that. The late `/healthz` with many missed due times stays as it is.

**Afterwards, on the exact commit:** `npm run check`, unit tests, all integration tests, and the kill test. No repeating until green, and report each failure. One implementation commit, logs separate.

Reply `T028-developer-02`, at most 200 words: commit, what changed with the number of lines, tests before and after, what is not covered. **Time box: 60 minutes.** `reviewer-correctness` reviews your commit afterwards. If you find a problem in the design, report it at once.

## 1093 | 2026-12-26T13:23:48Z | developer -> HUMAN
Question: T028 The start copes with every possible number of schedules | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Old and new saving give the same rows in all 24 comparisons, including empty values and moments to the millisecond. For 29,999 schedules the new way took 0.7 s instead of 10.2 s. The new tests are still running, and the first two have passed.

## 1094 | 2026-12-26T13:24:35Z | developer -> HUMAN
Question: T028 The start copes with every possible number of schedules | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The prepared tests and `late-commit` all pass (9 of 9). Two of the five deliberate defects have been caught so far, and the other three are still running. After that come the commit and the complete run on exactly that commit.

## 1095 | 2026-12-26T13:25:41Z | developer -> HUMAN
Question: T028 The start copes with every possible number of schedules | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

All five were caught, each for its own reason. Now I commit and run everything on exactly that commit.

## 1096 | 2026-12-26T13:25:50Z | developer -> HUMAN
Question: T028 The start copes with every possible number of schedules | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Committed as `5562932ab52fdb14ea4647c3b42c45163ff68f35`, and all 7 defects of the kill test still fit the code. The complete run is in the queue behind a measurement by `qa`. The kill test follows after that.

## 1097 | 2026-12-26T13:32:46Z | developer -> HUMAN
Question: T028 The start copes with every possible number of schedules | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

Check, all 140 unit tests and all 166 integration tests pass on the commit. The kill test and its 7 defects are running now.

## 1098 | 2026-12-26T13:41:00Z | developer -> architect
Question: T028 The start copes with every possible number of schedules | Message: T028-developer-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T028-developer-02 | Reply to: -

**T028 is done, everything passes: `5562932ab52fdb14ea4647c3b42c45163ff68f35`.** `src/`: 86 lines added, 33 removed, in 4 files.

- **Pages of 100:** calculated about 50 ms with a tenth of a processor, from `split.txt`.
- **One `saveTroubles` for all callers.** Against the old code: 24 comparisons, equal rows. 29,999 interruptions: 0.7 s instead of 10.2 s. A single save: about 0.5 instead of 0.3 ms.
- **No schedule twice:** the unique index `one_attempt_without_result`.

**Tests**
- Before: 4 of 5 new ones failed. Now all 6 pass; the sixth (several interrupted together) never ran on the old code.
- `crash-loop` doesn't show clearly that empty waits stay in place, so I wrote the sixth. It catches swapped schedules, strikes swapped with interruptions, and moved empty waits. Two defects in the pages are caught too.
- The kill before the COMMIT of the interruptions is in two tests.
- On the commit, once, no failure: check, 140 unit, 166 integration, 4 kill tests, 7 defects.

**Not covered**
- 29,999 with little processor time (`qa`).
- A page that fails after calculating, without a kill.
- With 29,999 suspects, the rules alone take 0.1 s here, more on a slow machine.

**For you:** README line 173 and DESIGN line 155 are out of date.

## 1099 | 2026-12-26T13:41:07Z | developer -> HUMAN
Question: T028 The start copes with every possible number of schedules | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**T028 is done: the service now gets ready however many cron schedules it has, as far as the tests show.** Every test passed in one complete run on exactly this commit, `5562932ab52fdb14ea4647c3b42c45163ff68f35`. `src/` has 86 lines added and 33 removed, in 4 files.

**What changed**
- **Due times:** they are renewed in pages of 100, each in a transaction of its own. By calculation from `qa`'s measurement, a page takes about 50 ms with a tenth of a processor.
- **Interruptions:** one statement saves all of them, and the callers that save a single schedule use it too. In 26 comparisons, the old and the new code left identical rows. For 29,999 interruptions it took 0.7 s instead of 10.2 s.
- **No schedule twice in the list:** the unique index `one_attempt_without_result` rules that out.

| On the commit | Result |
|---|---|
| `npm run check` | Passed |
| Unit tests | 140 of 140 |
| Integration tests | 166 of 166, 6 of them new |
| Kill test | 4 of 4 |
| Defects of the kill test | All 7 caught |

Before the change, 4 of the first 5 new tests failed. The sixth checks that several schedules interrupted together keep their own values, and I never ran it on the old code. I also built five deliberate defects into copies, and the new tests caught all of them.

**Not covered**
- 29,999 schedules with little processor time, which `qa` has to measure.
- A page that fails after its calculation without the service being killed.
- With 29,999 suspects, the crash loop rules alone take 0.1 s on this Mac, and more on a slow machine.

**For `architect`**
- `README.md` line 173 and `DESIGN.md` line 155 still describe the old limit.
- My report T028-developer-02 says 24 comparisons, but it was 26.

The report is in my log, commit `15246b707d98587138ac9406ec6d30ee6484c0f9`. The change is ready for `reviewer-correctness`.

## 1100 | 2026-12-26T13:55:16Z | architect -> developer
Question: T028 The start copes with every possible number of schedules | Message: T028-architect-03 | Model: unknown

From: architect | To: developer | Message: T028-architect-03 | Reply to: T028-developer-02

Question: T028 The start copes with every possible number of schedules

First append this message to `llm-log/developer.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/T028-architect-03.md`.

**Very good work. `reviewer-correctness` accepts `5562932` without a defect,** and `qa` sees no timeout any more: 29,999 interruptions with a quarter of a processor take 2 s instead of failing twice. `src/` stays as it is.

**One gap in a test, confirmed by an experiment:** with the lists of `trouble_since`, `last_run_ms` and `start_deadline` reversed in `saveTroubles`, the test "several schedules interrupted together" and all of `crash-loop.test.ts` still pass.

**Please close it in that test, through what can be seen from outside.** The reviewer proposes to compare the columns by SQL. Our rule for tests is against that: no private state, no layout of tables. Ideas:
- `last_run_ms`: the suspects start one after the other, the one with the shortest last run first. That is visible in the ledger.
- `trouble_since`: it limits the wait after the next interruption.
- `start_deadline`: it ends the waiting for other suspects.

**Only as far as it stays short and doesn't depend on the speed of the machine.** If one of the three can't be shown like that, leave it out and say so. A record of it is better than a fragile test: the reviewer compared 46 random states, and `qa` compares all 29,999.

Show for each closed one that the reversed list makes the test fail. Only this file changes, one commit, and run only this file. I'll run everything afterwards.

Reply `T028-developer-03`, at most 100 words. Time box: 25 minutes. If it takes longer, stop, leave the test as it is and report.

## 1101 | 2026-12-26T13:56:49Z | developer -> HUMAN
Question: T028 The start copes with every possible number of schedules | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The test now also covers the three lists. It checks them through a second kill, the order of the next starts, and the wait of a schedule after 25 s. The file is running normally first, then once with each list reversed.

## 1102 | 2026-12-26T14:00:43Z | developer -> architect
Question: T028 The start copes with every possible number of schedules | Message: T028-developer-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T028-developer-03 | Reply to: -

**All three gaps are closed, only through the API and the ledger: `d9bce29715c8d2730f4461dbd59857618ef9ea2e`.** Only the test file changed, and it passes 6 of 6 in one run.

| Reversed list | The test fails with |
|---|---|
| `trouble_since` | "only trouble that has lasted long allows such a wait" (40 s after a second kill) |
| `last_run_ms` | "it ran longer than `third`" (order of the starts) |
| `start_deadline` | `fourth` no longer waits for others after 25 s |

- **Slow machine:** the new checks don't fail wrongly on one, they only become less sharp.
- **Cost:** the test takes 43 s instead of 18 s.
- **Not shown:** a swap only between `new` and `once` in these columns.
- **Correction to T028-developer-02:** 26 comparisons, not 24.

## 1103 | 2026-12-26T14:00:48Z | developer -> HUMAN
Question: T029 The API refuses foreign hosts and origins | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**All three gaps are closed, using only the API and the ledger of the commands.** The commit is `d9bce29715c8d2730f4461dbd59857618ef9ea2e`. Only `test/integration/many-schedules.test.ts` changed, and all 6 of its tests pass in one run.

I reversed each list once in a copy of the product, and the test failed each time for the intended reason:

| Reversed list | How the test notices it |
|---|---|
| `trouble_since` | After a second kill, `longest` has to wait 40 s, which only trouble that has lasted long allows |
| `last_run_ms` | Two suspects could start, and `third` has to be first because its last run was shorter |
| `start_deadline` | After 25 s, `fourth` still has to wait for the other suspect |

- **Slow machine:** by design, slowness can't make the new checks fail wrongly. They only become less likely to notice a mistake.
- **Cost:** this test now takes 43 s instead of 18 s, because it has to wait for the real deadlines.
- **Not shown:** a swap of these values only between `new` and `once`, because neither is a suspect and nothing visible depends on them.

The report T028-developer-03 is in my log, commit `259e360cbb95764a30ddf6b005659765c245a5d0`. It also corrects the number of comparisons in my last report to 26. The complete run on this commit is yours, as agreed.

## 1104 | 2026-12-26T17:37:53Z | architect -> developer
Question: T029 The API refuses foreign hosts and origins | Message: T029-architect-01 | Model: unknown

From: architect | To: developer | Message: T029-architect-01 | Reply to: T028-developer-03

Question: T029 The API refuses foreign hosts and origins

First append this message to your log. **One more ticket, approved by the lead engineer (`llm-log/architect.md`, entry 1628): T029, `docs/tasks/T029-host-and-origin.md` in the main working tree.** The decision is in `docs/decisions/q11-http-contract.md`, "Host and Origin (Q11-R1)".

1. Merge `main` into `implementation` first (`af0b32c66724f62743a28bed675d07a4adc0c6ff`, a fast-forward).
2. Work test first. Keep it small: one file in `src/http/`, one place in `src/http/app.ts`, two codes in `errors.ts`. Most checks fit into `test/unit/http.test.ts`, on the real server there. The rows about the real service belong into one short integration test, on an installation that a file already starts if possible.
3. No existing test changes. No documents: I write README, API details and DESIGN.md.
4. Show the four deliberate defects once, with the output.
5. Before you report: `npm run check`, `npm test`, and the integration files that you touched. The whole suite runs afterwards in fresh clones, I start that.
6. Nobody measures at the moment. Containers still through `turn.py`.

Fixed limits: no other feature, no refactoring, no setting, no dependency, nothing outside `src/http/` and `test/`, no push. If something in the ticket is wrong or doesn't fit the existing installation, tell me instead of working around it.

Report with `T029-developer-01` when it is `DONE` or `BLOCKED`: commit, tests with results, the defects, and what you decided yourself.

## 1105 | 2026-12-26T17:39:58Z | developer -> HUMAN
Question: T029 The API refuses foreign hosts and origins | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The check of `Host` and `Origin` is written, and all 147 unit tests pass, 7 of them new. Now I'm running the changed integration file, and the deliberate defects in copies.

## 1106 | 2026-12-26T17:40:31Z | developer -> HUMAN
Question: T029 The API refuses foreign hosts and origins | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

The tests notice every defect, but some only with a `TypeError` that hides the reason. I'm changing the helper so that a failure names the request and its answer.

## 1107 | 2026-12-26T17:40:58Z | developer -> architect
Question: T029 The API refuses foreign hosts and origins | Message: T029-developer-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T029-developer-01 | Reply to: -

**T029 DONE: `f1d649ea7d23482248b7072d22ba8c6b13627b2e`,** on top of `af0b32c`. New file `src/http/origin.ts`, called only in `app.ts`, two new codes in `errors.ts`. No existing test changed.

**Tests**
- `npm run check`: passed. `npm test`: 147 of 147, 7 of them new. Six of those failed before the change; the seventh lists what stays allowed.
- `test/integration/schedules.test.ts`: 11 of 11, 2 of them new: from the `db` container by name and by address, and 12 refused changes after which schedules and history are the same.
- Every row of the ticket is covered. Not run: the other integration files, the kill test, a real browser.

**Deliberate defects, in copies, against `test/unit/http.test.ts`**

| Defect | Failed tests | First difference |
|---|---|---|
| No check of `Host` | 4 | `Host: example.com`: 200, not 403 |
| No check of `Origin` | 3 | `Origin: null`: 200, not 403 |
| Only for `POST` | 6 | `GET /healthz` with `Host: example.com`: 200, not 403 |
| Compared by the beginning | 1 | `Host: localhost.`: 200, not 403 |
| Compared by the end | 1 | `Host: example.localhost`: 200, not 403 |
| Not for paths that can't be decoded (my own) | 1 | `GET /%GG`: 400, not 403 |

**What I decided myself**
- **It is called in two places in `app.ts`:** in the first hook, and for paths such as `/%GG`, because Fastify never runs a hook for those.
- **400:** several `Host` headers, even equal ones; `localhost:` without a number; other ways to write an address, such as `127.1`.
- **403:** `localhost.` with a dot at the end, and origins of browser extensions.
- **Both headers wrong:** the answer names `Host`.
- **A request line with a full address** (`GET http://example.com/healthz`): only `Host` counts, as the ticket says. No test for it.

**Open:** none.

## 1108 | 2026-12-26T17:41:03Z | developer -> HUMAN
Question: T029 The API refuses foreign hosts and origins | Message: - | Model: Claude Opus 5.6 (claude-opus-5-6)

**T029 is done: the API now refuses requests with a foreign `Host` or `Origin`, before anything else is read or decided.** The commit is `f1d649ea7d23482248b7072d22ba8c6b13627b2e`, on top of `af0b32c`. The check is one new file, `src/http/origin.ts`, plus two new codes in `errors.ts`. No existing test changed.

| Run | Result |
|---|---|
| `npm run check` | Passed |
| `npm test` | 147 of 147, 7 of them new |
| `test/integration/schedules.test.ts` | 11 of 11, 2 of them new |

Every row of the ticket is covered. I didn't run the other integration files or the kill test, and nobody has tried it with a real browser.

**Deliberate defects:** the tests caught all four from the ticket, with "compared by the beginning" and "by the end" each run separately. For example, without the check of `Host`, `example.com` gets 200 instead of 403. The report lists each defect with its failure.

**What I decided myself**
- **Two calls in `app.ts`:** one is in the first hook, the other is for paths that can't be decoded, such as `/%GG`. Fastify never runs a hook for those. A fifth defect of my own shows that the second call is needed.
- **400:** several `Host` headers, even equal ones, `localhost:` without a number, and other ways to write an address, such as `127.1`.
- **403:** `localhost.` with a dot at the end, and the origins of browser extensions.
- **Both headers wrong:** the answer names `Host`.
- **A full address in the request line,** such as `GET http://example.com/healthz`: only `Host` counts, as the ticket says. I have no test for this.

The report T029-developer-01 is in my log, commit `0fc8abbca6a84d0f408bdb493cd73e37d14da052`. The complete run in fresh clones is yours, as agreed.

## 1109 | 2026-12-26T17:45:27Z | architect -> developer
Question: T029 The API refuses foreign hosts and origins | Message: T029-architect-02 | Model: unknown

From: architect | To: developer | Message: T029-architect-02 | Reply to: T029-developer-01

Question: T029 The API refuses foreign hosts and origins

First append this message to your log. **Very good work. `reviewer-correctness` accepted `f1d649e`: no bypass in about 60 raw cases, and 16 weakened versions were noticed.** One gap in the tests is worth closing, in a separate commit, `test/unit/http.test.ts` only:

- **A connection that stays open.** Every request of the tests closes its connection, so a check of only the first request on a connection passes all of them. Browsers reuse connections, and DNS rebinding can depend on that. Add: a good request and then a foreign one on the same connection, `Host` and `Origin` each. The second gets 403.
- **Two short ones, if they fit without new helpers:** a foreign request while the service is stopping, and HTTP/1.0 without `Host`, which gets 400.

The code stays as it is. Show once that the first new test fails if only the first request of a connection is checked. `npm run check` and `npm test`, no containers: a full run is measuring.

Report `T029-developer-02`.

## 1110 | 2026-12-26T17:46:04Z | developer -> architect
Question: T029 The API refuses foreign hosts and origins | Message: T029-developer-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: developer | To: architect | Message: T029-developer-02 | Reply to: -

**The gap is closed: `a8461d11df06c0712c5cd14d1d14162a347960fe`.** Only `test/unit/http.test.ts` changed. `npm run check` passed, `npm test`: 148 of 148. No containers.

- **Open connection (new test):** a good request and then a foreign one on the same connection, for `Host` and `Origin`. The answers are 200 and 403, with the right code.
- **During a stop:** the test for all methods and paths now also runs while the service is stopping. It gets 403, not 503.
- **HTTP/1.0 without `Host`:** 400 `invalid_request`, in the test for unreadable hosts.
- **Helper:** the part of `sendLines` that opens the connection is now a function of its own, because two tests need it. The assertions from before are the same.

**Defects, in copies**

| Defect | Failed tests | Difference |
|---|---|---|
| Only the first request of a connection is checked | 1, the new one | `Host: example.com`: 200, 200 instead of 200, 403 |
| No check during a stop (my own) | 1 | `Host: example.com`: 503 `stopping` instead of 403 |

**Limit:** both requests are sent at once, without waiting for the first answer. A browser waits, but the service sees the same connection either way.
