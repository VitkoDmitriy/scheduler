# Lock the schedule and wait for the confirmation before reading or writing

After a crash or a lost connection, the last transaction may still be running in the database. So every decision about a schedule, and every saved result, is one short transaction that locks the schedule before it reads or changes anything about it. It sends nothing else until the lock is confirmed. Only the row of the owner is locked before, for share, so that a service that has been replaced can't change anything ([Q08-2](../decisions/q08-2-stopping-and-outages.md)). The next decision then waits for earlier transactions, and a late request of the old process can at most ask for the lock, but never write. The required behavior does not depend on the engine. This mechanism does, and is detailed in Q08.

## Considered options

- **Read the saved state without waiting, or go on after a timeout:** starts a command again although its result is saved a moment later.
- **Send lock and write together:** saves a round trip, but a late message can still write.
- **Mark each schedule with its owning process:** works, but needs an extra field, which must also change when the same process reconnects.
- **End all old database sessions first:** one session that does not end holds up every schedule.

## Consequences

- Every decision costs a lock and a round trip, and a stuck transaction delays its own schedule until the server ends it.
- No transaction is held while a command runs, and no lock on a schedule. Only the lock of the owner stays, on a connection of its own.
- A saved start whose reply was lost is launched only after a new look at the state under the lock, so never after a confirmed pause or deletion (Q04-R1, see [ADR 0005](0005-pause-holds-owed-work-delete-ends-it.md)).
- It relies on a single service instance. The lock of the owner keeps a second one from changing anything, but while the owner changes, a command can still run twice at the same time ([Q08-2](../decisions/q08-2-stopping-and-outages.md#only-one-instance-owns-the-installation)).
