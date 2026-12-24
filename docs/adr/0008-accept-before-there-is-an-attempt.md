# Accept a due time before there is an attempt

Only a limited number of commands run at the same time, so a due time can be ready long before its command can start. The service accepts it at once and is then responsible for it. An attempt is saved only directly before the launch. So an occurrence can exist without an attempt, and an attempt in the history means that a launch was at least about to happen. A schedule also accepts while the clean-up of its last, finished run is blocked. This revises how [ADR 0002](0002-latest-due-time-only.md) was first carried out (Q03-R2).

## Considered options

- **Save the first attempt with the acceptance** (first version): after a kill, ten attempts were recorded as interrupted that had never started.
- **Accept only when there is a place** (Q03-R1): starts with a newer due time, but not sooner. A due time that waits has no promise yet and can be lost in a crash or a pause.
- **Accept only after the clean-up of the last run:** avoids very late work, but makes the promise depend on something other than the schedule.

## Consequences

- A command can start hours after its due time. It receives the original due time and can decide whether the work is still useful. The service has no expiry.
- At most one accepted and unfinished occurrence exists per schedule, so waiting never creates a backlog.
- A kill between saving an attempt and launching it still shows an interruption for a command that never started. Normally that is a moment. It is longer while a launch waits for resources.
