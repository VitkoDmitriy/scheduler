# A schedule stays busy while a retry waits

A caller can ask for up to 5 retries per schedule, with waits of 10, 20, 40, 80 and 160 s. While a retry waits, the schedule accepts no newer due time, even if one passes. Otherwise a failure shortly before the next due time would silently cancel a retry the caller asked for, and a schedule with a short period would never retry at all.

## Considered options

- **A newer due time ends the wait:** always runs the freshest work, but drops requested retries, also when the service was down during the wait.
- **Run both side by side:** breaks the rule of one occurrence at a time ([ADR 0002](0002-latest-due-time-only.md)).

## Consequences

- A schedule with a short period can skip due times for more than 310 s with 5 retries. It should leave retries off, which is the default.
- Retries and recoveries are counted separately, so an occurrence can start more often than 1 + its retries.
