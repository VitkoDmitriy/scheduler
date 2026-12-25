# Pause, resume and delete (Q05)

The short form of this decision is [ADR 0005](../adr/0005-pause-holds-owed-work-delete-ends-it.md).

## What was proposed

- **What a pause stops:** only new due times, or everything that has not been launched yet (chosen).
- **What happens to a waiting retry during a pause:** it is cancelled, or it is kept (chosen).
- **What a resume catches up:** the latest due time that passed, or nothing (chosen).
- **What a deletion does to work in flight:** refuse it while a command runs, end the command, or let the command continue and start nothing more (chosen).

## What we will do

- **Pause.** Once it is confirmed, no command of this schedule is launched until someone resumes it. A command that is already running may continue.
- **Resume.** Work that the pause held back continues first. Then the schedule runs again from its next due time. Nothing is caught up.
- **Delete.** Once it is confirmed, no command of this schedule is ever launched again. A running command may continue. The schedule is gone from the list, its history stays readable. A deletion cannot be undone, and the ID is never used again.

*Confirmed* means that the caller received a success answer. The change is then saved, and holds until an opposite request is saved.

| At that moment | Pause | Delete |
|---|---|---|
| The command runs and succeeds | Success is saved | Success is saved |
| The command runs and fails | The failure is saved, with the time of the next retry if one is left. The retry is held back | The failure is saved. No retry |
| The command runs and the service dies | Interrupted. Recovered after the resume | Interrupted. Not recovered |
| Accepted, no attempt yet (Q03-R2) | Held. Gets its first attempt after the resume, with its original due time | Never launched, ends as *not started* |
| Interrupted before | Eligible for recovery at once after the resume | Not recovered |
| A retry is planned | Keeps its time. If that has passed, it is eligible at once after the resume | Dropped |
| Waiting for resources, or a start that was saved but never launched | The same attempt is launched after the resume | Never launched |
| Due, but not accepted | Skipped, because of the pause | Skipped, because of the deletion |

**How an occurrence ends after a deletion.** A known result is kept. Otherwise it ends as in [Q02-R2](q02-execution-guarantee.md): *failed* if a failure was saved, *unknown* if there were only interrupted attempts, *not started* if nothing was executed. The history names the deletion as the reason why nothing followed. If nothing is running, this happens in the same step as the deletion.

**Due times after a resume.** The schedule keeps its original rhythm. Every 10 minutes, with 10:00 done, paused at 10:03 and resumed at 10:26:

| | Original rhythm (chosen) | Counted from the resume |
|---|---|---|
| Next due time | 10:30 | 10:36, then 10:46 |
| Predictable | Yes, no matter how often someone pauses | Only if you know the last resume |
| Skipped | 10:10 and 10:20, one entry | The old rhythm ends in the middle, and the history has to explain two |
| Keys | `.../10:30:00.000Z`, as if there had been no pause | Different ones after each pause |
| Cron schedules | The same rule | Not possible, so two rules would be needed |

A due time belongs to what applied at its exact moment. **So a resume at exactly 10:30:00.000 skips 10:30, and 10:40 is next.** In the same way, a due time that was not accepted before a pause at the same moment is skipped. That is one comparison for all three requests, and every due time is counted exactly once.

Skipped due times are recorded as in [Q03](q03-missed-and-overlapping-work.md), one entry per gap. Here the rule is "the schedule was paused from 10:03 to 10:26", instead of "a newer due time was accepted". Due times that had passed before the pause have their own entry, because their circumstances differ. A long count may follow later and does not hold up the request.

### No launch after the confirmation

A command counts as **started** when the operating system has created its process. The service learns this from Node.js at once. If it cannot be created, nothing has started.

**The mechanism: one turn at a time per schedule, in the memory of the service.** Decisions, saved results and requests for the same schedule take turns.

1. A decision takes its turn, locks the schedule, reads that it is active, saves the start and commits. The lock is released.
2. In the same turn, it launches the command. The turn ends when the process exists or could not be created. The command then runs without a turn, a lock or a transaction.
3. A pause or deletion that arrives meanwhile waits for its turn. Then it locks the schedule, saves the change and commits. Only then is it confirmed.

So there are two cases. If the request is first, the decision finds the schedule paused or deleted and saves no start. If the decision is first, the command has already started when the request is confirmed, and the caller sees it as running. **Arriving is not enough:** until the confirmation, a launch may still happen.

*Every launch needs a fresh decision.* If the reply to a saved start is lost, or resources are missing, the turn ends without a launch. The next try takes a new turn and reads the state again. This limits the rule of Q04 that a live service launches such a start once ([below](q04-retries.md#when-a-commit-is-in-doubt)).

*Why in memory:* the order only matters while the service lives. If it dies, no launch is left waiting, and what is saved decides. There is one instance, and decisions already have to run one at a time per schedule (Q04), so nothing is added. A last look at the state before the launch is not enough: in our test the pause was confirmed between the look and the launch. Holding the lock across the launch would work too, but breaks the rule of Q04 that no lock is held once a command starts.

### Requests at the same moment

They take effect in the order in which they are saved, not in the order in which they were sent or answered.

| At the same moment | Result | What the callers see |
|---|---|---|
| Pause and resume | The one saved last holds. Both orders are correct | Both are confirmed. Reading the schedule shows which one holds |
| Delete and resume | Always deleted. A resume saved before it is undone by it, one that comes after it is refused | The deletion is confirmed. The resume is confirmed or refused |
| Delete, and the command ends | One start, and the real result. Never a retry | The deletion is confirmed |
| Pause or delete, and a start waits for resources | Held back or never launched, see above | Confirmed at once |

**Lost answers.** All three requests follow the rule for a [COMMIT in doubt](q04-retries.md#when-a-commit-is-in-doubt).

- **A missing answer means unknown.** Reading the schedule does not settle it: while the earlier transaction is still running, the service can only show what was saved before.
- **Repeating the request settles it.** The repeat waits for the lock, and so for the earlier transaction. If the change was saved, the repeat finds it and changes nothing: no second entry, no new time, no due time skipped, no start.
- **If the outcome stays open too long,** the caller is told that the request is not confirmed, never that it succeeded.
- **After someone else's opposite request, a repeat is a new request.** Repeating an old resume can start a schedule that a colleague has paused since.

## Why

The lead engineer's reasons:

- A confirmed pause must prevent further launches, including recovery. Otherwise a command could go on crashing the service although someone asked to stop it.
- Keeping accepted work and pending retries during a pause preserves what the caller wanted.
- A deletion explicitly ends that responsibility, while the history stays to explain what happened.

The team's analysis:

- Whoever pauses on purpose expects the time to be left out. Catching up could start a nightly job in the middle of the day.
- Even a short pause would silently drop a retry if pauses cancelled them. `architect-audit` first preferred that, and that one saved start may still follow a confirmation. The experiment changed its mind on both.
- Refusing to delete while a command runs would leave no way to get rid of a command that hangs. Ending the command needs the rules of Q07.

**Limitations we accept**

- Held work is eligible right after the resume, even if it is days old. Only a deletion drops it.
- Due times during a pause are skipped, so a short pause at the wrong moment costs a nightly run, visibly.
- A pause does not end a command that hangs. Its [time limit](q07-running-commands.md) does.
- During a crash loop, a request must be saved while the service is up. If it crashes too fast, nobody can pause or delete the schedule (Q08).

Evidence: [pause, resume and delete](../evidence/q05-pause-delete/README.md).

## How it will be checked

The observer trusts the ledger that the command writes and the moment at which it received a confirmation. A start in the ledger after that moment, and before the next resume is sent, is a violation. A command writes its line a moment after its launch, so a line that follows the confirmation within a fraction of a second proves nothing.

| Scenario | Expected | Defects it catches |
|---|---|---|
| Extends the Q04 check: a short pause while a retry waits. Then a long one, requested twice, with a restart and two due times in it | The retry as planned. Then no start until the resume, the retry with the same key, the next due time on time, the skipped ones explained by the pause | A pause forgotten after a restart, a lost retry, catching up, a shifted rhythm, a repeat that changes something |
| Extends the kill test: pause while the command runs, then kill. The same with a deletion. Next to it, a command that fails after the deletion | No start until the resume, then the recovery. After the deletion no start ever, "unknown" or "failed" in a readable history, and a resume is refused | Recovery or retry in spite of the request, lost history, a wrong ending, a deleted schedule that comes back |
| Random and simultaneous requests in the chaos mode (Q13) | No violation. Every due time exactly once, as accepted or skipped | Late launches, due times counted twice or not at all |

The gap between a saved start and its launch cannot be aimed at from outside. Random requests can find a violation there, but not prove that there is none.
