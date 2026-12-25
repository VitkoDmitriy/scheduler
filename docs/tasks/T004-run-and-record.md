# T004 Run due commands and record the result

**Objective:** the first complete path. A due command runs once, and its saved result can be read.

**Decisions:** [Q03 and Q03-R2](../decisions/q03-missed-and-overlapping-work.md), [COMMIT in doubt, "lock first"](../decisions/q04-retries.md#when-a-commit-is-in-doubt), [what a command is told](../decisions/q07-running-commands.md), [ADR 0004](../adr/0004-lock-the-schedule-first.md), [ADR 0008](../adr/0008-accept-before-there-is-an-attempt.md).

**Needs:** T003.

**Behavior**
1. When a schedule is free and a due time has passed, the service **accepts** the latest one. Older ones are skipped, with one entry per gap: first, last, number, and the due time accepted instead.
2. Directly before the launch it saves an **attempt**. The command starts only after that transaction is committed and its lock is released.
3. The command runs in `/bin/sh` with `SCHEDULER_IDEMPOTENCY_KEY` = `<id>/<due time>` and `SCHEDULER_DUE_TIME`, plus its own variables and working directory. It doesn't see the environment of the service.
4. At the end the service saves start, end, duration, exit code or signal, and success (exit code 0) or failure.
5. `GET /schedules/:id/history` shows occurrences with their attempts, and skipped ranges, newest first, with a page size and a cursor.

**Constraints**
- **Lock first:** every decision and every result is one short transaction. It locks the row of the schedule and waits for that answer before it sends anything else. The database ends a transaction that takes too long. Provisional limits: 500 ms for the lock, 5 s for the transaction, defined in one place (Q08 decides).
- **One turn at a time per schedule** in memory, for decisions, launches, results and later requests.
- **V2:** the database refuses a second open occurrence of a schedule and a second attempt without a result.
- Saving a result changes nothing if one is already saved. If saving fails while the service lives, it is repeated until it works. **The command is not repeated.**
- The end is the `exit` of the process, not `close`: a child process that keeps the output open must not delay it. The output is thrown away until T014, which adds a wait of at most 100 ms before saving. The duration ends at `exit` in any case.
- How the service looks for due work is in one place: a simple loop with a fixed interval. Confirmed with Q15, tests follow in T019.

**Acceptance criteria**
1. A command due every 2 s runs on time, once per due time, with the right key and due time in its own file.
2. Success, exit code 3 and end by a signal are shown correctly, with due time, start, duration and code.
3. A command longer than its interval never overlaps with itself. Afterwards the latest due time runs, and the ones between are one skipped range.
4. A slow schedule doesn't delay another one.
5. The history has the newest entry first. All pages together show every entry once, also if new ones arrive meanwhile.
6. If the database refuses the saving of a result for a few seconds, the result is saved afterwards, with one start in the file of the command.

**Tests:** against Compose. **The commands write their own file in `/data`** with start, end, key and due time, and the test compares it with the history. A missing file fails the test.

**Not included:** own users, clean-up of child processes and the check at the start (T005), recovery after a kill (T006), number of places (T009), circumstances of a gap (T008).

**Definition of Done:** as in T002. **Report this one clearly:** it is the milestone for the QA agent.
