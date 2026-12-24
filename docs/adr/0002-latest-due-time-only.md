# Run only the latest missed due time

When a schedule was held up, by downtime or by its own long command, it runs the latest due time that has passed and skips older ones visibly. A schedule runs one occurrence at a time. Once a due time is accepted, no newer one can replace it, so the execution guarantee holds for every accepted occurrence and the backlog can never grow.

## Considered options

- **Run all in order:** loses nothing, but a long outage causes a burst, and a command longer than its period falls behind forever.
- **Skip everything missed:** simplest, but a short restart at the wrong moment loses a nightly run.
- **Skip while busy:** also drops the latest due time after a long recovery, although the schedule is free by then.
- **Settings per schedule:** the brief does not ask for them. A maximum lateness can be added later.

## Consequences

- A caller who needs every period must cover the missing ones in the newest run, or produce them by hand.
- A run can start late, for example a nightly job at midday.
- A due time is accepted even if its command cannot start yet (Q03-R2, see [ADR 0008](0008-accept-before-there-is-an-attempt.md)).
- Skipped due times are recorded as one entry per gap, because an entry for each would bury the real runs after a long outage.
