# Build or reuse the engine (Q06)

The short form of this decision is [ADR 0006](../adr/0006-small-engine-on-postgresql.md).

## What was proposed

- **Build** a small scheduler on PostgreSQL (chosen).
- **A queue in the same database:** pg-boss, or BullMQ with its PostgreSQL backend.
- **Durable workflows as a library** in the same database: DBOS.
- **Durable workflows as a separate server:** Temporal.

Left out without an experiment: schedulers that live only in memory, Graphile Worker, because a killed worker keeps its job locked for four hours by default, and Dkron, a clustered service with its own storage.

## What we will do

The service runs the schedules itself. PostgreSQL holds the only truth: schedules, occurrences, attempts and skipped due times. The service finds due work there and follows the rules of Q02 to Q05. How it finds the work is described in [Finding due work](q15-finding-due-work.md). A library reads cron expressions. It is chosen in Q09. Other supporting libraries stay possible.

**It stays specific to this assignment.** It is not a workflow engine, and it has no extension points for later needs. Each mechanism needs an approved requirement or a failure we have shown.

## Why

The lead engineer's reasons:

- There is one instance.
- Keeping scheduling state and execution history in our own PostgreSQL tables is simple to operate.
- Much of the behavior is specific to this application, and we must implement it either way.
- Temporal is a credible alternative. The responsibility for correct recovery is accepted in exchange for the simpler deployment and operation.

**The experiments do not name a winner.** Used as their documentation intends, none of the four engines kept all our rules. With code of ours around them, pg-boss, DBOS and Temporal passed the same twelve failure scenarios as our own prototype. Additional experiments cover rules that those did not reach. The [evidence](../evidence/q06-engines/README.md#results-at-a-glance) shows for each candidate what passed, failed, was not tested or does not apply.

**The mistakes we found were ours.** They sat between the saved state and the running command. Our own prototype recorded an interruption that never happened. Our DBOS adapter refused a deletion, our DBOS and Temporal adapters lost the planned time of a retry, and our Temporal adapter started a second command next to the first. All are corrected. Planted in our own engine, the mistakes of the adapters are noticed by the tests too. So an engine does not remove the mistakes at its border with our code, and building does not avoid them.

### What each engine takes over, and what stays with us

| | Own | pg-boss | DBOS | Temporal |
|---|---|---|---|---|
| Waiting for a due time or a retry | We | Engine | Engine | Engine |
| Noticing an interrupted run | We, at the start | We, at the start | Engine, at the start | Engine, by a timeout |
| Saving the progress of a run | We | We | Both | Engine |
| Order of decisions for one schedule | We, by a lock | We, by a lock | We, by a lock, and one workflow at a time | Engine, one workflow per schedule |
| Latest due time only, reasons for skips, what a failure is, pause and delete | We | We | We | We, as workflow code |
| No launch after a confirmed pause | We | We | We | We |
| Starting commands, their output and cleanup | We | We | We | We |
| Second start while the first still runs | Cannot happen by a timeout | Cannot happen, our tables decide | Cannot happen by a timeout | We, because a timeout can be wrong and an old delivery can arrive late |

### Temporal

- **It removes** our locks, the search for due work, the saved waiting times, the detection of interrupted runs, and the repeated saving of state and results.
- **We would keep** the rows marked "We" above, and a table for the history, because Temporal deletes finished workflows after a configurable time.
- **It adds** a server with 43 tables and its own setup and upgrades, a timeout that has to fit our commands, and rules for changing workflow code: a running workflow must replay the same way after an update.
- **Where the truth lives:** in Temporal. Our history table would be a copy that is written a moment later. In our prototype, the schedule waits until the copy is saved.
- **A missing or repeated run:** we would read the event history of the workflow in Temporal's interface and compare it with our table and the service log. With our own engine, it is the tables and the service log.

**"Temporal handles uncertain commits" means only its own state.** If the reply to a saved step is lost, Temporal finds out by itself whether the step was saved. We tested this with a held-back COMMIT in its PostgreSQL: the command was not repeated. It cannot know the outcome of anything outside:

- *A command whose result was never reported* may have finished. Temporal starts it again, as we do. The [documentation](https://docs.temporal.io/develop/python/best-practices/error-handling) calls this at-least-once, and DBOS says the same of its steps. The promise of Q02 would not get stronger, and commands would still need the key. In our first version, Temporal even repeated a command whose result the living service already knew, because its timeout had passed. Q02 allows a repeat without a saved result, but Q04 does not if the service knows it. The mistake was in our code and is corrected.
- *A transaction in our own database,* such as the one for the history table, can still have an unknown outcome. It has to be safe to repeat.

### pg-boss and DBOS

In our versions both keep all four tables of our own engine and the rules in them.

- **pg-boss** adds its job tables. A job is only a prompt to look at our tables. Prompts for a due time or a retry are saved in the same transaction as our decision. The others are sent afterwards, and at the start every schedule gets one. A surplus prompt starts nothing twice, because our tables decide. So the two cannot disagree about a run, but a lost prompt would leave a schedule silent until the next one.
- **DBOS** adds the saved steps of its workflows. A step and our tables are saved one after the other, so after a crash a step can run again, and our code first looks up what it has already done. In our integration, a schedule once stood still because DBOS did not repeat a query after an error that is not on its list. A small wrapper solved it.

### Why BullMQ left before the second stage

In our configuration, a newer due time started while an interrupted one was still open. That could be corrected, with our tables deciding and BullMQ only delivering. But this is the part pg-boss already plays in the comparison. pg-boss needed no such correction, and a second queue would not have told us more. This is a reason not to test it further, not a judgment that BullMQ cannot do it.

### Measurements

Prototypes on one laptop, due every 3 s. Conditions and limits are in the [evidence](../evidence/q06-engines/README.md#cost-costsh).

| | Own | pg-boss | DBOS | Temporal |
|---|---|---|---|---|
| Killed 0.7 s after a start: next start, counted from the first | 2.6 to 3.3 s | 3.5 to 4.1 s | 3.4 to 3.6 s | 4.3 to 5.1 s |
| Connection cut from second 2 to 7: next start after a command of 9 s | 9.1 s, on time | 9.6 to 10.2 s | 9.1 s, on time | 11.1 to 20.9 s |
| Memory of all containers, five schedules | 78 to 136 MB | Not measured | Not measured | 416 to 473 MB |
| CPU of PostgreSQL, in % of one core | **47** (first measurement 53 to 61) | Not measured | Not measured | 4, plus 7 for the server |
| Lines of our code | 111 | 129 | 153 | 102 |

- **Polling is the price of this prototype.** It looks for work every 50 ms and opens a new connection for each schedule each time. With 500 ms, PostgreSQL needs 6 to 7 %, but commands typically start 0.2 to 0.4 s late. This is not the inherent cost of building, but it has to be solved (Q15).
- **Temporal ran in two configurations.** The failure scenarios ran on its development server, the cost was measured with PostgreSQL. The second one has now passed the twelve scenarios too.
- **Times depend on settings,** for example a timeout of 2 s for Temporal. We did not isolate why it starts late after a cut, or once stood still for 12.5 s when its server was frozen repeatedly.
- **Line counts** come from small prototypes and are only supporting information. They would grow with every option.

**Our experience may favor building.** We had written similar prototypes for three questions, and none with the other engines.

**Limitations we accept**

- Every mistake between database, process and restart is ours to find.
- **None of these four protects healthy schedules from a command that crashes the service every time.** Next to one, a healthy 2 s command never finished within 42 s, with ours, pg-boss, DBOS and Temporal alike. [Q08](q08-crash-loops.md) deals with that.
- Not tested: a full Compose restart, for Temporal the COMMIT of a start in doubt and a rollback in its database, and two gaps in our DBOS adapter. None of them counts for or against a candidate.

## When we would decide again

The decision rests on the sum of what we have to build, not on each part. **From Q07 on, every decision that adds something an engine could provide ends with a look at the whole list,** at its complexity and at its measured cost, recorded in the [decision index](../../llm-log/commits.md#cumulative-complexity). Q06 is reopened if one of these happens:

| Finding | Question |
|---|---|
| Processes cannot be supervised or cleaned up reliably from the service, so commands need a separate worker | Q07: did not happen |
| Protection against crash loops needs a second process, or a queue with its own state and timing | Q08: did not happen |
| Pausing or deleting during a crash loop needs a coordinator outside the service | Q08: did not happen |
| The rules for locks and uncertain transactions need more than one kind of transaction, or a guard against a second instance that is a protocol of its own | Q08: did not happen |
| The state needed for history, output, export or metrics no longer fits into the same tables and transactions | Q10 to Q12 |
| The kill test or the chaos mode finds a violation whose correction needs a new coordination mechanism | Q13 |
| Several machines or schedules made of several steps become a requirement | Any |
| Finding due work costs clearly more than an engine would, at the delay we need | Q15: did not happen |
| **None of the above alone, but** an engine could now replace a substantial part of our code for coordination, recovery and waiting together, and keep the guarantee and the history | Any, from the whole list |

**After Q07** the decision stands. Q07 added two kinds of work:

| Ours with any engine | An engine could simplify it |
|---|---|
| User numbers and rights, clean-up, blocked state, process limit, the cause of an end, the check at the start | The number of places, who is next, the timer of the limit |

The right column is about 20 lines of the prototype. The left column would not get smaller, because the worker of an engine would have to run in the same container and its own timeout would have to fit our clean-up.

Two mechanisms that are reasonable alone can be too much together. That is why the whole list is looked at each time. An engine counts as an alternative only for what it really takes over. A change of engine needs the lead engineer's explicit approval.

## How it will be checked

No test of its own. The kill test and the failure tests of Q02 to Q05 see only the HTTP interface and the ledger that the commands write. They know nothing about the engine, so any alternative can be judged by the same behavior and the same guarantee.
