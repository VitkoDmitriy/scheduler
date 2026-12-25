# T009 Places, order and time limit

**Objective:** at most 8 commands at once, whoever has waited longest is next, and no command runs forever.

**Decisions:** [Places](../decisions/q07-running-commands.md#places), [Time limit](../decisions/q07-running-commands.md), [S2 and S3](mandatory-checks.md).

**Needs:** T006.

**Constraints**
- The operator can change the number of places. A place is taken from the launch until the clean-up is confirmed.
- "Waits since" follows the table in `DESIGN.md` and comes from saved data, so it survives a restart. Only eligible work takes part in the choice.
- Due times are accepted without a place. An attempt is saved only with one.
- The time limit counts from the launch, for each attempt again. At the limit everything is killed at once.
- "Time limit" is shown only if the limit was reached, the command was still alive, the kill of the service worked, and the command ended by SIGKILL.
- "No place" is shown only while all places are taken.

**Acceptance criteria**
1. More schedules than places, with a kill in between: every one makes progress, never more than the limit at once, and no attempt in the history that never started.
2. With 2 places and long commands, waiting work starts in the order of the table.
3. A command that hangs ends at its limit and is shown as "time limit". A command that kills itself with SIGKILL is not. A child process that ignores signals is gone too.
4. After a kill, the new attempt has the full time limit again.
5. S3: every answer "no place" is compared with the commands that run at that moment.

**Tests:** criteria 1 to 5 from outside.

**Not included:** protection against crash loops (Q08), metrics about places (Q11).

**Definition of Done:** as in T002.
