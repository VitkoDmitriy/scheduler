# At-least-once execution with unlimited recovery

The service cannot save its record and cause a command's effect in one step, so after a crash it may not know whether a command finished. We start such an occurrence again, without a limit, until one attempt is completed. A repeated run is visible in the history and carries the same idempotency key, while a lost run stays lost until a person notices and repeats it.

## Considered options

- **At most once:** no repeats, but a crash can lose the work of a run.
- **Give up after three interruptions:** in our experiment it gave up on a healthy job because another command kept crashing the service.
- **Queue or isolation as part of the guarantee:** they protect healthy schedules, but the guarantee should not depend on the recovery mechanism, and an engine may provide one. Decided in Q08.

## Consequences

- Commands can run more than once and must use the key, or tolerate repetition.
- A new attempt waits until every process of the previous one is gone, for recovery and for retries. Leftover processes can therefore block an occurrence, so cleanup is a requirement (Q07).
- A command that crashes the service every time can starve longer healthy commands until Q08 adds protection.
- A command that can never be launched is the only exception. The occurrence ends as "not started" if nothing was attempted before. If an earlier attempt was interrupted, it ends as "unknown", because that one may have run (changed in Q02-R2; before, both were called "not started").
