# T010 Retries with backoff

**Objective:** a failed command is tried again as often as its schedule asks for, also across a restart.

**Decisions:** [Retries and backoff](../../DESIGN.md#retries-and-backoff-q04), [ADR 0003](../adr/0003-schedule-stays-busy-while-a-retry-waits.md), [S4](mandatory-checks.md).

**Needs:** T007, T009.

**Constraints**
- Waits of 10, 20, 40, 80, 160 s, counted from the saved end of the failed attempt. No setting for shorter waits.
- The plan follows from what is saved: time and number of failures. No timer is saved.
- An interruption uses up no retry. A permanent launch failure ends the occurrence, even if retries are left.
- The schedule stays busy until the occurrence has ended. A planned retry takes no place.
- The history shows which retry is next and when. The entry of a gap names a retry that was planned.

**Acceptance criteria**
1. Two retries, the command always fails, killed during the first wait and again during the first retry: four starts, one key, waits of at least 10 and 20 s, "failed", then the next due time on time.
2. One retry, the service is down past the planned time and two more due times: the retry first, then the latest due time, the rest skipped with the planned retry named. A neighbour without retries is not repeated.
3. A retry that succeeds ends the occurrence as a success.
4. Before a retry, nothing of the failed attempt is left.

**Tests:** criteria from outside, with the real waits. Let tests that only wait run side by side.

**Not included:** checks of a COMMIT in doubt from outside (Q13).

**Definition of Done:** as in T002.
