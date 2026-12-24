# A pause holds back all launches, a deletion ends the obligation

Once a pause is confirmed, nothing of that schedule is launched until the resume, not even a recovery or a retry. Otherwise a command that crashes the service would keep doing so although someone paused it. The held work stays owed and continues after the resume. A deletion ends the obligation, but keeps the history. To make "confirmed" reliable, decisions and requests for one schedule take turns in the memory of the service, and a turn ends only when the command is launched.

## Considered options

- **A pause stops only new due times:** does not stop a crash loop.
- **A pause cancels waiting retries:** even a short pause silently drops what the caller asked for.
- **Catch up the latest due time after a resume:** can start a nightly job at midday.
- **Check the state once more right before the launch, without taking turns:** a pause can still be confirmed between the check and the launch.

## Consequences

- Held work can start days later, right after the resume. Only a deletion drops it.
- Due times during a pause are skipped, and the rhythm does not change.
- A running command is not ended by either request.
- Taking turns in memory relies on a single service instance.
