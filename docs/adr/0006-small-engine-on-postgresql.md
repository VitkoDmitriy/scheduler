# Build a small scheduler on PostgreSQL instead of using an engine

The service runs the schedules itself. Its PostgreSQL tables hold the only truth about schedules, occurrences, attempts and skipped due times. A library is used for cron expressions. There is one instance, one place to look when a run is missing, and most of the behavior is specific to this application with any engine. In return, correct recovery is our responsibility.

## Considered options

- **pg-boss:** delivers prompts in the same database. All our tables and rules stay, and one more dependency comes on top.
- **DBOS:** takes over waiting and recovery as a library. Our tables and rules stay, and the state of a run is in two places.
- **BullMQ:** would play the same part as pg-boss. In our configuration a newer due time started before an interrupted one was finished, so it was not adapted further.
- **Temporal:** the strongest alternative. It takes over locks, waiting, recovery and its own uncertain commits. It brings another server with its own storage, a timeout that can be wrong, and rules for changing workflow code. A result that nobody reported stays unknown with it too.

After adaptation, our own prototype, pg-boss, DBOS and Temporal passed the same twelve failure scenarios. The tests did not decide this.

## Consequences

- It stays a scheduler for this assignment, not a workflow engine.
- Protection against crash loops has to be built. No candidate had it.
- Finding due work must cost much less than in the prototype.
- The kill test and the failure tests do not know the engine, so an alternative can be judged by them.
- After every later decision that adds something an engine could provide, the whole list is looked at again. The findings that reopen this decision are in [DESIGN.md](../decisions/q06-engine.md#when-we-would-decide-again).
