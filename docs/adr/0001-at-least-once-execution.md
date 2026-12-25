# At-least-once execution with unlimited recovery

The service cannot save its record and cause a command's effect in one step, so after a crash it may not know whether a command finished. We start such an occurrence again, without a limit, until one attempt is completed. A repeated run is visible in the history and carries the same idempotency key, while a lost run stays lost until a person notices and repeats it.

## Considered options

- **At most once:** no repeats, but a crash can lose the work of a run.
- **Give up after three interruptions:** in our experiment it gave up on a healthy job because another command kept crashing the service.
- **Queue or isolation as part of the guarantee:** they protect healthy schedules, but the guarantee should not depend on the recovery mechanism, and an engine may provide one. Q08 later added growing waits for schedules that keep being interrupted, outside of the guarantee.

## Consequences

- Commands can run more than once and must use the key, or tolerate repetition.
- A new attempt is allowed at once, except after repeated crashes. Then it can wait for a limited time (Q08). It starts when it gets a place (made precise in Q03-R2, see [ADR 0008](0008-accept-before-there-is-an-attempt.md)).
- A new attempt waits until every process of the previous one is gone, for recovery and for retries. Leftover processes can therefore block an occurrence, so cleanup is a requirement (Q07).
- A command that crashes the service every time can starve healthy commands. The protection of Q08 helped in all measured cases, but how often it fails in practice is unknown. As long as the crashes go on, there are proven cases in which a healthy command never finishes. The guarantee says that work stays owed, not that it completes during an endless crash loop.
- Three things limit the promise. While a schedule is paused, the work stays owed, but nothing starts. A deletion ends the obligation (both added in Q02-R3, see [ADR 0005](0005-pause-holds-owed-work-delete-ends-it.md)). And a command that can never be launched ends it. In that case the occurrence ends as "not started" if nothing was attempted before. If an earlier failure was saved, it ends as "failed". If there were only interrupted attempts, it ends as "unknown", because one of them may have run (changed in Q02-R2; before, both were called "not started").
