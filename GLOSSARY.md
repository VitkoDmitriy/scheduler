# Scheduler

Runs registered commands when they are due and keeps a record of every run.

## Language

**Schedule**:
A registered command together with the rule that says when it is due.
_Avoid_: Job, task

**Due time**:
A moment at which a **Schedule** should run.
_Avoid_: Slot, tick

**Accepted**:
Said of a **Due time** for which the service has taken responsibility. It then becomes an **Occurrence**, and no newer due time can replace it.
_Avoid_: Chosen, claimed

**Occurrence**:
An **Accepted** due time of a **Schedule**. The execution guarantee is about occurrences.
_Avoid_: Slot, run

**Skipped**:
Said of a **Due time** that was never accepted, because a newer one was accepted instead. Its command never starts.
_Avoid_: Missed, dropped, failed

**Awaiting**:
Said of a past **Due time** that is neither **Accepted** nor **Skipped** yet.
_Avoid_: Pending, queued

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

**Unknown**:
Said of an **Occurrence** that can get no further **Attempt**, although only **Interrupted** ones came before. Its command may have run.
_Avoid_: Not started, failed

**Waiting to start**:
An **Attempt** whose command could not be launched yet for lack of resources. It has executed nothing so far.
_Avoid_: Pending, failed

**Recovery**:
A new **Attempt** after an **Interrupted** one. The guarantee requires it, and it has no limit.
_Avoid_: Retry

**Retry**:
A new **Attempt** after a saved failure, because the caller asked for it. Each **Schedule** has its own limit.
_Avoid_: Recovery, rerun

**Planned retry**:
A **Retry** whose time is fixed but has not come yet. Its **Schedule** stays busy.
_Avoid_: Pending attempt, queued retry

**Failed**:
Said of an **Occurrence** that ended after at least one saved failure and gets no further **Attempt**.
_Avoid_: Interrupted, not started

**Idempotency key**:
A value that is the same for every **Attempt** of one **Occurrence** and different for every other occurrence, so that a repeat can be recognized.
_Avoid_: Run ID, attempt ID
