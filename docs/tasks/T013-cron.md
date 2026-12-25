# T013 Cron expressions and time zones

**Objective:** a schedule can have a cron expression with a time zone, and it is due at the right moments, also when the clocks change.

**Decisions:** [Cron, intervals and time zones](../../DESIGN.md#cron-intervals-and-time-zones-q09). The table for clock changes and the known exception belong to the behavior.

**Needs:** T008.

**Behavior**
1. `POST /schedules` takes either `cron` or `intervalSeconds`, exactly one of them.
2. `cron`: five fields as described in the decision. Everything else answers 400 with a message that says what is allowed.
3. `timezone` belongs to `cron`, default `UTC`. **Corrects T003:** `EST`, `+02:00`, `Etc/GMT+2` and every other name without Area/Place are refused, except `UTC`. With an interval it is accepted and has no effect.
4. Everything else works as for intervals: acceptance of the latest due time, gaps, recovery, and later pause and retries.

**Constraints**
- `croner` 11.2.1, exact version, `mode: '5-part'`, `fixedTimeRule: 'no-wildcard'`. **No cron parser of our own.** Our check only refuses characters and combinations before the library reads the text.
- **The text is stored and passed on unchanged.** Rewriting `*/30` as `0,30` changes what happens at a clock change.
- Next, latest and count are answered by the existing module for due times. The latest one up to a moment is `previousRuns(1, moment + 1 ms)`. **Never `match()`,** also not in tests.
- An expression that never fires is refused: the library finds no next due time.
- **A long count is not on the way to a start.** The acceptance saves the gap with its first and last due time and without a number. The count runs afterwards in short pieces (about 10 ms, then other work gets its turn), and continues after a restart. Until then the history says that it is still being counted. A wrong or partial number is never shown.
- Saved due times and gaps are never calculated again.

**Acceptance criteria**
1. The examples of the decision are accepted or refused as described: `1foo`, `MON-FRI`, `@daily`, six fields, both day fields, 31 February, `EST`, `+02:00`, and `Europe/Kyiv` and `America/Nuuk` are fine.
2. Module of the due times, expected moments **written by hand in UTC**: spring gap and repeated hour in Berlin and New York for `30 2 * * *`, `0,30 2 * * *` and `*/30 2 * * *`, 30 minutes in `Australia/Lord_Howe`, the exception in Nuuk, and every due time exactly, 1 ms before and 1 ms after.
3. The sequence forwards and backwards is the same across each of these changes. The latest due time after an outage across the change is the last one of the sequence, also if it was moved to 03:00.
4. Two runs in a repeated hour have different keys.
5. On the service: a cron schedule due every minute runs on time with the right key, also after a kill.
6. A gap of a year with one due time a minute: the start isn't delayed, other schedules stay on time, requests are answered, and the right number appears later, also if the service is killed while it counts.

**How to test a long gap or a clock change on the service:** the service has no setting for that. For criterion 6 the test may move the creation and the next due time of a schedule into the past in the database, before the start of the service. That is preparation, not an assertion about the tables. Recovery across a change of the clocks is covered by criterion 3 and the same code on the service. If you find a simple way to give the container another time, use it and report it.

**Not included:** names, macros and seconds, on purpose. The final form of the messages (Q11).

**Definition of Done:** as in T002.
