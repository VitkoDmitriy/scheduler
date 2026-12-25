# T018 One owner, and a database that is away

**Objective:** a second service started by mistake changes nothing, and an outage of the database neither repeats known work nor loses it.

**Decisions:** [Stopping, database outage and a second instance](../../DESIGN.md#stopping-database-outage-and-a-second-instance-q08-2). **Its tables are part of this ticket.** Also [When a COMMIT is in doubt](../../DESIGN.md#when-a-commit-is-in-doubt).

**Needs:** T012.

**Behavior**
1. **Start:** wait for the database without a limit. Then up to 10 s for one session advisory lock on a connection of its own. Only then migrations, recovery and HTTP. Until then every path answers 503, and `/healthz` says what it is waiting for.
2. **Lock taken for 10 s:** end with exit code 1 and a message that says what is wrong and what to do.
3. **Watching the connection:** an own short query every second, answered within 2 s, otherwise the connection is closed and ownership is uncertain. On this connection PostgreSQL notices a dead client within about 8 s (`tcp_keepalives_idle`, `_interval` and `_count` can be set per session).
4. **Uncertain:** no acceptance, no start, no saved result, no counting, 503 for every change. Reading stays possible. Commands, time limits and clean-up go on. `/healthz` 503 with a code of its own.
5. **Own number:** the first acquisition after a start raises a number in the database, in one transaction. When the lock is taken again, the number must still be the own one.
6. **Taken again and same number:** save known results, read what was in doubt, then go on. A running command keeps its attempt.
7. **Another number, or the lock is still taken 10 s after the database is back:** end immediately, save nothing. Read the number before waiting for the lock, so this is noticed early.

**Constraints**
- **One place decides whether a change is allowed.** Every transaction that changes something goes through it, so that a new feature can't forget it.
- Check ownership again directly before the launch. An attempt that was saved but not launched is used again, as today.
- What was sent before ownership was lost can still take effect. That is the normal case of a COMMIT in doubt.
- Known results: at most one for each schedule, 16 KiB of output each.
- No leases, no election, no further services.

**Acceptance criteria:** O4 to O10 and O13 in the [mandatory checks](mandatory-checks.md#stopping-outage-and-ownership), on the real service with the Compose file of the product. In addition:
1. `docker compose run` and a second Compose project on the same database: report what Docker does after the service has ended, how often it tries again and what the log says. `architect` puts that into DESIGN.md.
2. All tests of T004 about lost answers still pass.
3. **O13, required by the lead engineer:** look at the processes themselves after the old service has ended, not only at the history. Report the longest overlap, also for the case that the old one doesn't reach the database for 20 s while the new one works.

**Show once** that O5 fails without the lock.

**Not included:** stopping in order (T024), several instances on purpose.

**Definition of Done:** as in T002.
