# T005 Own user, clean-up and check at the start

**Objective:** nothing of a command is left when the next attempt of its schedule starts, and commands have no special rights.

**Decisions:** [From the end of a command to the next start](../decisions/q07-running-commands.md), [Rights and limits](../decisions/q07-running-commands.md#rights-and-limits), [ADR 0007](../adr/0007-one-user-number-per-schedule.md).

**Needs:** T004.

**Constraints**
- The command runs with the user number of its schedule and the only group 20000, and with at most 512 processes. The shell that starts it sets the limit. The clean-up has no such limit.
- At `exit` the clean-up begins at once. It waits neither for saving the result nor, from T014 on, for the output.
- A schedule without `workingDirectory` runs in `/data`, because its user can't write to `/`. *Added after T004.*
- The clean-up is confirmed when a kill has worked **and** no process of this user is left. Only then can the next attempt start. After one second without confirmation the schedule is shown as blocked, with the reason and since when.
- At the start the service checks: it is directly under Docker's init, not process 1 itself, no other process exists, the container has room for places × limit + 100 processes, and a trial command as user 59999 has no rights. Otherwise it doesn't start and says why.
- `docs/evidence/q07-places/app/engine.mjs` is a tested prototype of the kill, the search for remaining processes and the check. Use what it shows about Linux. It is dense and not a template for product code.

**Acceptance criteria**
1. A command leaves a process in a new session, without the environment variables, that holds a lock on a file. When the next attempt starts, the lock is free.
2. A command that kills everything it can reach ends neither the service nor a command of another schedule.
3. A command can't get rights, and can't read the environment of the service.
4. A command that starts processes without end stays within its limit, and a neighbour runs on time.
5. Started with a wrapper in between, with too little room for processes or without `SETUID`, the service refuses to start and names the reason.

**Tests:** one for each criterion, from outside, with the files of the commands.

**Not included:** the time limit (T009), a test of a blocked clean-up (Q13 decides; the state itself is needed).

**Definition of Done:** as in T002.
