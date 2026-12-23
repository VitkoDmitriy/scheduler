# Scheduler

Runs registered commands when they are due and keeps a record of every run.

## Language

**Schedule**:
A registered command together with the rule that says when it is due.
_Avoid_: Job, task

**Occurrence**:
One **Schedule** at one due time. The execution guarantee is about occurrences.
_Avoid_: Slot, run

**Attempt**:
One try at running the command of an **Occurrence**. An occurrence can have several.
_Avoid_: Run, execution

**Completed**:
An **Attempt** whose command ended and whose result was saved, whether success or failure.
_Avoid_: Finished, succeeded

**Interrupted**:
An **Attempt** that was cut off because the service died before saving a result. Its outcome is unknown.
_Avoid_: Failed, crashed

**Not started**:
An **Attempt** whose command could not be launched for a reason we treat as permanent. It executed nothing.
_Avoid_: Failed

**Waiting to start**:
An **Attempt** whose command could not be launched yet for lack of resources. It has executed nothing so far.
_Avoid_: Pending, failed

**Recovery**:
A new **Attempt** after an **Interrupted** one. The guarantee requires it, and it has no limit.
_Avoid_: Retry

**Retry**:
A new **Attempt** after a confirmed failure, because the caller asked for it.
_Avoid_: Recovery, rerun

**Idempotency key**:
A value that is the same for every **Attempt** of one **Occurrence** and different for every other occurrence, so that a repeat can be recognized.
_Avoid_: Run ID, attempt ID
