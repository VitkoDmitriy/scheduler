# T007 Commands that cannot be started

**Objective:** the history tells "ran and failed", "was never started" and "may have run" apart.

**Decisions:** [When a command cannot be started, Q02-R2](../../DESIGN.md#execution-guarantee-q02), [V3](mandatory-checks.md).

**Needs:** T006.

**Behavior**
- Program missing (127) or not executable (126): the shell ran, so this is a normal failure.
- **Permanent** (working directory or shell missing, no permission, arguments too large): the attempt is "not started", with the reason. The occurrence ends as *not started* without earlier attempts, as *failed* after a saved failure, as *unknown* if there were only interrupted ones.
- **Shortage or unknown reason:** the same attempt is tried again after a short wait, and is shown as waiting to start, with the reason. It is no failure.
- Every new try makes a fresh decision and reads the state again.

**Acceptance criteria**
1. A missing working directory leads to "not started" with the reason. The next due time is accepted as usual.
2. Killed during a run, and the working directory is gone after the restart: attempt 1 interrupted, attempt 2 not started, occurrence unknown.
3. While processes are short, the occurrence is shown as waiting to start. When there is room again, the command runs once, with one attempt in the history.
4. **V3:** no start in the file of a command belongs to an attempt that is "not started".

**Tests:** criteria 1 to 4 from outside. Show once that the test for V3 catches a built-in defect.

**Not included:** other reasons for waiting.

**Definition of Done:** as in T002.
