# T006 Recovery after a kill, and the kill test

**Objective:** after the service is killed in the middle of a run, accepted work is completed, the history says what happened, and the schedule carries on. **This is the most important test of the assignment.**

**Decisions:** [Execution guarantee](../decisions/q02-execution-guarantee.md), including "How it will be checked", [after acceptance](../decisions/q03-missed-and-overlapping-work.md), [table for a COMMIT in doubt](../decisions/q04-retries.md#when-a-commit-is-in-doubt), [V2, V3 and V4](mandatory-checks.md).

**Needs:** T005.

**Behavior**
1. An attempt without a result from an earlier process is saved as **interrupted**, before the service answers questions about it.
2. The same occurrence gets a new attempt, with the same due time and key, before any newer due time.
3. Once a result is saved, the occurrence never runs again.
4. An accepted occurrence without an attempt just gets its first one. Nothing was interrupted.
5. The history shows an unfinished occurrence with what it waits for: first attempt or recovery, and why. **If the reason is not known, it says so.**

**Constraint:** Q08 will add a condition for when a recovery or a first attempt may start. Keep the question "may this occurrence start now, and if not, why?" in one function. Prepare nothing else for it.

**The kill test,** with one command to run it alone (`npm run test:kill`):
1. The command writes a start with its own random number, key and due time, does its work, and waits. A hidden child process holds a lock.
2. Kill only the service with SIGKILL while the command runs. Start it again.
3. When the success is visible, kill and start it again.
4. Wait until **the next due time of the same schedule** has completed.

The observer reads the file of the command from its own container, never through the service or its database. It calculates the due times itself from the schedule it created.

**Acceptance criteria**
1. The kill test passes. It fails if no new attempt completes, something of the old attempt is alive when the new one starts, the interruption isn't shown, starts and attempts don't match, the occurrence runs again after its result, a key or due time is wrong, or the next due time doesn't complete.
2. **It catches the named defect:** recovery marks the interrupted attempt as successful without running it again. Show the failing output in your report. Another person must be able to repeat this with one command, and the defect can't be reached in the product image.
3. V4: the first answer after the restart shows the attempt as interrupted.
4. V2: with 20 kills at random moments, starts and attempts match one to one, except for attempts that were interrupted before their command started. Never two attempts without a result. Print the seed.
5. A missing or unreadable file of the command fails the test.

6. **It doesn't trust the history** (added after the first report): recovery saves a successful second attempt without starting the command, so the history looks right. The test must fail because of the file of the command.

**Not included:** protection against crash loops, orderly shutdown and database outage (Q08), chaos mode and Compose restart (Q13).

**Definition of Done:** as in T002, plus the output of criterion 2. After this ticket the reviewers measure too, so the lock will be taken more often.
