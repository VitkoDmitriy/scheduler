# T023 Health and metrics

**Objective:** an operator sees whether the service works and whether work is piling up.

**Decisions:** [HTTP contract](../decisions/q11-http-contract.md).

**Needs:** T009, T010, T011.

**Behavior**
1. `/healthz`: 200 if the service is ready and the database answered within a second. Otherwise 503 with the error form of T016. It doesn't look at schedules. It isn't a health check of Docker that restarts the service.
2. `/metrics` in the Prometheus text format:

| Name | Type | Meaning |
|---|---|---|
| `scheduler_attempts_total{outcome}` | Counter | Ended attempts: `succeeded`, `failed`, `timed_out`, `interrupted`, `not_started`. Use the outcomes that the API has |
| `scheduler_recoveries_total`, `scheduler_retries_total` | Counter | Attempts started as a recovery or as a retry |
| `scheduler_skipped_due_times_total` | Counter | Skipped due times, once they are counted |
| `scheduler_places`, `scheduler_places_taken` | Gauge | Places in total, and taken |
| `scheduler_waiting_occurrences` | Gauge | Accepted and could start, but have no place |
| `scheduler_oldest_waiting_seconds` | Gauge | Age of the oldest of them, 0 if there is none |
| `scheduler_blocked_schedules` | Gauge | Clean-up not confirmed |
| `scheduler_suspects_waiting` | Gauge | Schedules that wait because they were interrupted repeatedly (T017) |
| `scheduler_oldest_interrupted_seconds` | Gauge | Age of the oldest unfinished occurrence with an interrupted attempt, counted from its acceptance, 0 if there is none |
| `scheduler_database_up` | Gauge | 1 or 0 |

**Constraints**
- **No label with an ID or a name of a schedule.** The only label is `outcome`, with fixed values.
- Counters may start at 0 with the service, as is usual for Prometheus. Say so in the help text.
- **Before the service owns the database for the first time,** `/metrics` answers 503 like every other path (T018).
- **After that, it answers without the database too,** with `scheduler_database_up 0`. Values that aren't known then are left out, not shown as 0.
- An attempt that reached its time limit counts once, as `timed_out`. The signal SIGKILL alone doesn't prove a time limit.
- Reading metrics never counts through the whole history.
- No library, unless writing the format by hand turns out longer than using one.

**Acceptance criteria,** on the real service
1. Database stopped: `/healthz` 503 within two seconds, `/metrics` answers. Database back: 200, without a restart.
2. A command that always fails: `/healthz` stays 200.
3. The numbers match what the test did: successes, failures, a retry, a recovery after a kill, a blocked schedule, waiting work with all places taken.
4. With 1 and with 50 schedules, `/metrics` has the same series: names and labels, not only the same number of lines.
5. The port answers on `127.0.0.1` and not on another address of the machine.

**Not included:** dashboards, alerts, a login.

**Definition of Done:** as in T002.
