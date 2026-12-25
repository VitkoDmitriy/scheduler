# Scheduler

Runs registered commands when they are due and keeps a record of every run.

## Language

**Schedule**:
A registered command together with the rule that says when it is due.
_Avoid_: Job, task

**Paused**:
Said of a **Schedule** that launches nothing until someone resumes it. **Accepted** work stays owed.
_Avoid_: Stopped, disabled, suspended

**Deleted**:
Said of a **Schedule** that never launches anything again. Its history remains.
_Avoid_: Removed, archived

**Confirmed**:
Said of a request whose caller received a success answer. Its change is saved.
_Avoid_: Sent, received

**Due time**:
A moment at which a **Schedule** should run.
_Avoid_: Slot, tick

**Accepted**:
Said of a **Due time** for which the service has taken responsibility. It then becomes an **Occurrence**, and no newer due time can replace it.
_Avoid_: Chosen, claimed

**Occurrence**:
An **Accepted** due time of a **Schedule**. It can exist before its first **Attempt**. The execution guarantee is about occurrences.
_Avoid_: Slot, run

**Skipped**:
Said of a **Due time** that was never accepted, because a newer one was accepted instead or the **Schedule** was **Paused** or **Deleted**. Its command never starts.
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
An **Attempt** without a saved result when the service died. Its outcome is unknown, and its command may not even have been launched.
_Avoid_: Failed, crashed

**Not started**:
An **Attempt** whose command was never launched and never will be, because of a permanent reason or a deletion, or an **Occurrence** that ended without executing anything, for example because its **Schedule** was **Deleted** first.
_Avoid_: Failed

**Unknown**:
Said of an **Occurrence** that can get no further **Attempt**, although only **Interrupted** ones came before. Its command may have run.
_Avoid_: Not started, failed

**Waiting to start**:
An **Attempt** whose command has not been launched yet, for lack of resources or because it is not confirmed yet that its start was saved. It has executed nothing so far.
_Avoid_: Pending, failed

**Recovery**:
A new **Attempt** after an **Interrupted** one. The guarantee requires it, and it has no limit.
_Avoid_: Retry

**Crash loop**:
The service dies again and again, because work that brings it down is repeated after every restart.
_Avoid_: Restart loop

**Suspect**:
Said of a **Schedule** whose attempts were **Interrupted** repeatedly, so that its next one may have to wait. It is not known to have caused anything, and can be healthy.
_Avoid_: Culprit, faulty, bad

**Time limit**:
How long one **Attempt** may run. After that it is ended, which is a failure.
_Avoid_: Timeout, deadline

**Place**:
Permission to run one command. There is a fixed number, and an **Attempt** keeps its place until its **Clean-up** is confirmed.
_Avoid_: Slot, worker

**Eligible**:
Said of an **Occurrence** that could start now and lacks nothing but a **Place**.
_Avoid_: Ready, queued

**Clean-up**:
Ending every process that an **Attempt** has left behind. It is confirmed when ending them has worked and none is left.
_Avoid_: Teardown

**Blocked**:
Said of a **Schedule** whose **Clean-up** cannot be confirmed. It keeps its **Place** and starts nothing.
_Avoid_: Stuck, paused

**Retry**:
A new **Attempt** after a saved failure, because the caller asked for it. Each **Schedule** has its own limit.
_Avoid_: Recovery, rerun

**Planned retry**:
A **Retry** whose time is fixed but has not come yet. Its **Schedule** stays busy.
_Avoid_: Pending attempt, queued retry

**Failed**:
Said of an **Occurrence** that ended after at least one saved failure and gets no further **Attempt**.
_Avoid_: Interrupted, not started

**Output**:
What the command of an **Attempt** wrote to stdout and stderr, or the last part of it.
_Avoid_: Log

**Truncated**:
Said of **Output** of which only the last part is kept.
_Avoid_: Incomplete

**Incomplete**:
Said of **Output** whose end was not seen, so that something at the end may be missing.
_Avoid_: Truncated

**Expired**:
Said of **Output** that is no longer kept, because enough newer attempts are **Completed**. The **Attempt** itself stays in the history.
_Avoid_: Deleted, unavailable

**Unavailable**:
Said of **Output** that was never saved, for example because the **Attempt** was **Interrupted**.
_Avoid_: Empty, expired

**Idempotency key**:
A value that is the same for every **Attempt** of one **Occurrence** and different for every other occurrence, so that a repeat can be recognized.
_Avoid_: Run ID, attempt ID

**Owner**:
The one service that may change schedules and start commands. Whoever holds the lock for the installation in the database.
_Avoid_: Leader, primary

**Request key**:
A value that a client sends with a creation or an import, so that repeating the same request creates nothing twice. In HTTP it is the header `Idempotency-Key`.
_Avoid_: Idempotency key, token
