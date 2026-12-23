# Design

A scheduling service: callers register commands over HTTP, the service runs them when they are due and keeps a record of every run. This document is for the engineer who picks it up next.

**Status:** architecture phase, no code yet. Decided: Q01 (scope), Q02 (execution guarantee). Next: Q03 (missed and overlapping work). The decision index is [llm-log/commits.md](llm-log/commits.md).

"The brief" is the company's take-home brief, version 6. The company also answered three questions in writing, cited here as clarifications 1-3:

1. The six hours are human working time. Agent run time and parallel agents do not count.
2. An existing engine is allowed if this document says why. Only the cron parser must not be our own.
3. Killing and restarting the application process is enough. A full Compose restart is a bonus.

## Scope (Q01)

### What was proposed

- **Full scope:** every must-have and nice-to-have, plus a full Compose restart check. More to review and explain within the time limit.
- **Must-haves only:** cheaper to review and closest to the brief's warning against extra features. The lead engineer had already set the full scope.
- **Order of decisions:** choose the engine right after the guarantee, or agree on behavior first and measure engines against it.

### What we will do

In scope:

- All must-haves and deliverables in the brief, and its process rules: unedited prompts linked to commits, small commits, no rewritten history.
- All nice-to-haves: retries with an explainable backoff, captured output readable through the API, `/healthz` and basic `/metrics`, and a chaos mode that restarts the service and makes commands fail at random.
- A full Docker Compose restart with persistent data, as an additional check.

Out of scope:

- UI, several scheduler machines, our own cron parser and hosting. The brief excludes these.
- Editing a schedule over HTTP.
- Recovery from destroyed storage.

A nice-to-have must not weaken the execution guarantee or the kill test. The scope is reduced only with the lead engineer's explicit approval.

Behavior is decided before the engine. Before an engine is chosen, any later assumption that could rule out a candidate is raised first.

### Why

The lead engineer's reasons:

- The brief lists create, list, read, pause, resume and delete, but no editing.
- The brief says "a machine disappearing mid-run" and "Assume one instance". Together with clarification 3, this means losing the process, not the data.
- Defining behavior first gives independent criteria for comparing existing engines with a custom solution.

The team's analysis: an engine chosen early would let its defaults decide our behavior. The cost of our order is learning later what an engine would provide for free. All three agents named the same main risk: the full scope takes human review time away from the guarantee. The lead engineer accepted this and manages that time budget.

## Execution guarantee (Q02)

Terms are defined in [GLOSSARY.md](GLOSSARY.md). The short form of this decision is [ADR 0001](docs/adr/0001-at-least-once-execution.md).

### What was proposed

- **At most once:** never start an occurrence again after a crash. Simple, and the history can show the interruption, but the work of a nightly run may be lost.
- **At least once** (chosen): start it again when the outcome is unknown. A command can run twice, so it needs a way to recognize a repeat.
- **Exactly once:** not offered. The service cannot save its record and cause the command's effect in one step, so a crash between the two always leaves a doubt.

For recovery after a crash we compared five rules: start again at once, give up after three interruptions, a growing delay, a growing delay with a queue, and isolation followed by suspension. The results are [below](#cost-to-healthy-schedules).

### What we will do

"At least once" means *completed* at least once, not merely started, and not necessarily successful.

1. **At least once.** Every occurrence the service has to run gets new attempts until one is completed. Interrupted attempts have no limit, and after a restart a new attempt may start immediately. The one exception is a permanent launch failure.
2. **No repeat after a result.** Once an attempt is completed, or saved as not started, recovery never starts that occurrence again. Only a configured retry can.
3. **Nothing hidden.** Every attempt stays in the history. An interrupted attempt is shown as interrupted, never as a success or an ordinary failure.
4. **One key per occurrence.** All attempts for an occurrence, recovery and retry alike, receive the same idempotency key. No other occurrence ever does. The key is the schedule ID plus the due time in UTC, for example `<schedule id>/2026-12-23T23:00:00.000Z`, passed as the environment variable `SCHEDULER_IDEMPOTENCY_KEY`.
5. **No overlap.** A new attempt for an occurrence starts only after every process of the previous attempt in the service's container is gone. This covers recovery and configured retries. If the service cannot confirm it, it waits and shows why.

We do not promise a single execution, a single side effect or a successful result. Safe repetition depends on the command, or whatever receives its effects, using the key.

**What promise 1 covers.** Every occurrence that the service has to run. Which occurrences those are after downtime or lateness is decided in Q03, and after a pause or deletion in Q05. Progress needs all of the following. If one does not hold, the occurrence stays open and visibly unfinished; it is never reported as done.

- Stored data survives (Q01).
- The service and database come back, and stay up long enough to finish the command and save its result.
- There are enough resources to start the command.
- The command ends. Q07 decides on a time limit.
- The processes of the previous attempt are gone (promise 5).

**When a command cannot be started**

| What happens | Executed? | Recorded as |
|---|---|---|
| The shell starts, the program is missing (exit 127) or not executable (126) | Yes, the shell ran | Completed, failure |
| The shell starts but cannot create more processes (exit 2) | Yes, looks like any other failure | Completed, failure |
| Permanent: working directory or shell missing, no permission, arguments too large | No | **Not started**, with the reason. Ends the obligation |
| Shortage of processes, memory or open files, or an unknown reason | No | **Waiting to start**, with the reason. The same attempt is tried again |

"Permanent" is a policy: a missing directory could appear later, but waiting forever would hide a configuration error. "Not started" is a state of its own, so it cannot be confused with a command that ran and failed.

**Where "no overlap" holds.** The service must be process 1 of its container, or be started directly by Docker's init. Linux then ends every command when the service dies. Under a wrapper that restarts the service, the old command keeps running next to the new attempt. The service therefore checks its position at startup, and that no other process exists in the container. Otherwise it refuses to run commands. This assumes one service container per database and commands that do their work inside the container.

### Why

The lead engineer's reasons:

- The execution guarantee should remain independent of the recovery mechanism.
- We should understand what an existing engine provides before committing to a custom recovery queue.

The team's analysis: a lost run stays lost until a person notices the interruption and repeats it, while a repeated run can be recognized by its key. Starting again at once is the only rule we tested that never gives up on work and needs no extra state. Both reviewers preferred it to a queue in Q02. `architect-audit` wanted promise 5 to cover crash recovery only, because a leftover helper process could block a retry forever. The lead engineer kept it for both and made process cleanup a requirement for Q07.

### Cost to healthy schedules

One command crashes the service every time it runs, 1 s after it starts. Observed for 40 s next to healthy schedules. "Extra" counts additional attempts, "late" is the longest delay. A job counts as completed here when the command itself wrote that it was done within the 40 s; the saved result was not checked in this experiment.

| Rule | Crashes | 0.2 s job, every 2 s | 2 s job, every 6 s | 10 s job, once |
|---|---|---|---|---|
| No crashing command | 0 | 19/19 | 6/6 | 1/1 |
| **Start again at once (chosen)** | 23 | 19/19, 3 extra | **0/6** | **0/1**, 24 starts |
| The same, restarted by Docker's policy | 8 | 19/19, 13 s late | **0/6** | **0/1**, 9 starts |
| Give up after 3 | 3 | 19/19 | 5/6 | 0/1, given up |
| Growing delay | 9 | 19/19 | 5/6 | 0/1 |
| Growing delay and queue | 7 | 19/19 | 6/6, 3 extra, 18 s late | 1/1, 2 extra, 8 s late |
| Isolation, then suspension | 3 | 19/19, 15 s late | 6/6, 2 extra, 17 s late | 1/1, 2 extra, 7 s late |

**Main weakness we accept for now:** if a command crashes the service every time, healthy commands that need longer than the time between crashes never complete, and side effects they had already caused can be repeated after each restart. This lasts until someone pauses or deletes the schedule. Q08 must close this gap; see [requirements for later decisions](#requirements-for-later-decisions).

**Limits of the experiment:** one crash signal we made up, one machine, and delays scaled down to 1-4 s. The numbers are from one run by `architect`. Both reviewers repeated it with the same outcomes; most counts and delays differed by one or two. Isolation also suspended a healthy job after three unrelated kills. How often a real command takes the service down was not measured. Two causes we did test, exhausted memory and a command that kills the service, could be prevented in all five runs each, which is a mitigation and not a guarantee.

Evidence: [kill moments](docs/evidence/q02-kill-moments/README.md), [overlap boundaries](docs/evidence/q02-overlap-boundaries/README.md), [recovery rules](docs/evidence/q02-recovery-limits/README.md), [crash prevention](docs/evidence/q02-crash-prevention/README.md), [launch failures](docs/evidence/q02-launch-failures/README.md).

### How it will be checked

The kill test trusts its own clock, the schedule it created and a ledger that only the command writes to. A name in the command identifies the occurrence, never the key.

1. Kill the service while a command runs, or after its work is done but before it exits. Restart.
2. When the result is visible, kill and restart again.
3. Watch until the schedule's next due time has completed.

It fails if no new attempt completes, if anything of an earlier attempt is alive when a new one starts, if the history does not show the interruption, if starts and recorded attempts differ (except for an attempt interrupted before its command started), if the occurrence runs again after its result, if keys are wrong, or if the next due time does not complete. It must catch this deliberate defect: recovery reports the interrupted attempt as a success without running it again. The same test works for our own code and for an engine; only the adapter that creates schedules, kills, and reads the history differs.

A prototype of this check accepted 13 correct services and caught 13 broken ones. A kill between saving an attempt and starting its command cannot be aimed from outside; repeated random kills cover it (Q13).

## Project constraints

Set by the lead engineer, not by the brief: strict TypeScript, Node.js, Fastify, PostgreSQL and Docker Compose, as one local application instance. An existing engine may add its own services; their operating cost then counts in the comparison.

## Assumptions

Things the brief does not say, and how we read them.

| Assumption | Decision |
|---|---|
| The service supports both cron and interval schedules. Each schedule has exactly one of them. | Q01 |
| Persistent storage survives any crash we design for. | Q01 |
| Callers do not need to edit a schedule. | Q01 |
| A command, or whatever receives its effects, can recognize a repeat by its key or tolerate it. | Q02 |
| Commands do their work inside the service's container. | Q02 |
| One service container uses the database. | Q02 |

## Requirements for later decisions

Set by the lead engineer with Q02. The mechanisms are open, and an existing engine may provide them.

**Q07, process cleanup**

- After a command exits, its remaining processes are cleaned up before another attempt starts.
- Children that ignore termination signals, and children in their own process group or session, are investigated.
- Cleanup never ends commands of other schedules.
- If cleanup cannot be confirmed, no new attempt starts. The blocked execution and its reason are visible, and it is explained how progress can be restored.
- All of this is shown by experiment. If it cannot be done reliably within our constraints, the trade-off goes back to the lead engineer.

**Q08, crash-loop protection**

- Protecting healthy schedules from starvation is a requirement, not an optional improvement.
- Acceptance: under the conditions of the [Q02 experiment](docs/evidence/q02-recovery-limits/README.md) with one crashing command, all six runs of the healthy 2 s job complete, and so does the healthy 10 s job. It does not matter whether the mechanism tolerates the crashes or stops the crashing schedule.
- No healthy schedule is suspended or given up. If the crashing schedule is stopped, its status and reason are visible in the history.
- Observation window: 40 s from the first due time, as in Q02. Extra attempts and delays of healthy schedules are recorded.
- If a schedule can be suspended, the proposal explains the effect on the guarantee, how false positives are handled and how execution resumes. Weakening the guarantee needs the lead engineer's explicit approval.

**Q03 and Q05:** how promise 1 applies to missed and late occurrences (Q03), and to paused and deleted schedules (Q05).

**Q13:** the crash-loop scenario is part of the kill test suite or the chaos mode.
