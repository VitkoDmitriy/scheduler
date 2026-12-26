# Stopping, database outage and a second instance (Q08-2)

The protection against crash loops is a separate decision, see [Q08](q08-crash-loops.md).

## What was proposed

- **Stopping:** end at once, or give running commands a short time (chosen).
- **Database outage:** end the service, or stay alive and start nothing (chosen).
- **Second instance:** nothing, a lock in the database (chosen), or a lock on a file in a shared volume.

## What we will do

**There is one way of recovering.** Whatever has no saved result is interrupted and repeated with the same key ([Q02](q02-execution-guarantee.md)). Everything here only makes that rarer, or keeps it from being started twice.

### Stopping

From `SIGTERM` or `SIGINT` on:

1. Nothing new is accepted or started. A change over HTTP that has not begun gets 503, and one that has begun gets its true answer or "unknown whether it was saved".
2. **Running commands get 8 s in total,** from the signal, by a clock that can't jump. That includes the end of their output, the clean-up and saving the result.
3. Once nothing runs and everything is saved, the service ends immediately.
4. After 8 s it ends anyway and saves nothing more. Linux ends the remaining commands with it.

**A command that is cut off is interrupted, not failed.** It uses up no retry and is repeated after the next start. An occurrence with a saved success never runs again. Compose waits 15 s before it kills the service, so 7 s are left as a margin.

### While the database is away

- The service stays alive, however long it takes. Once it has noticed that its connection is lost, nothing is accepted or started, because that has to be saved first. An attempt that was saved just before can still be launched, see [below](#how-long-a-proof-of-ownership-counts).
- Running commands finish. Their time limit and clean-up don't need the database.
- A known result stays in memory, at most one for each schedule with its last 16 KiB of output, and is saved when the database is back. The command isn't repeated.
- This is never a failure of a command and uses up no retry.
- **If the service dies during the outage, the results in memory are lost.** The commands then run again with the same key, although they had finished.

### Only one instance owns the installation

The owner holds one advisory lock of PostgreSQL, on a connection of its own.

| Situation | What happens |
|---|---|
| **Start** | The service waits for the database as long as needed, then up to 10 s for the lock. Before it has the lock it changes nothing, not even the schema, and answers 503 to everything. `/healthz` says why |
| **Somebody else has the lock** | It ends with a clear message and has touched nothing |
| **The connection with the lock breaks, or doesn't answer for 2 s** | The service no longer knows whether it is the owner. It launches nothing and begins no change until that is proven again, and changes over HTTP get 503. Commands go on, with time limit and clean-up. [Its last proof counts for 2 s](#how-long-a-proof-of-ownership-counts) |
| **The database is back** | It takes the lock again. Then **each schedule** goes on as soon as its own known result is saved and its own state is read, if that was in doubt ([Q04](q04-retries.md#when-a-commit-is-in-doubt)). There is no common moment for all. Only the [protection against crash loops](q08-crash-loops.md) can still let a schedule wait for a suspected one |
| **Somebody else was the owner in the meantime** | It ends immediately and saves nothing, because the other one has already taken over its work. Its commands end with it. Each new owner raises a number in the database, so this is noticed even if the other one is gone again |

**How the service proves it.** An answer on the connection with the lock counts for 2 s from the moment its question was sent, because it may be read much later, for example after the machine was asleep. In addition, every transaction that changes something first reads the number of the owner and keeps it locked until its end. **So the database itself refuses every change of an owner that has been replaced.** Added on 26 December 2026, after the reviews had shown that an old answer was taken as proof and that a replaced service could still save something. The decision has not changed.

#### How long a proof of ownership counts

**The service can lose its lock without knowing it yet (Q08-2-R2, 26 December 2026).** The first version promised that nothing starts "until the lock is back". That was too strong, because the service only knows what the last answer told it. It asks every second.

| What happens | What the service does |
|---|---|
| **The end of the connection is reported,** the normal case | From the moment it handles that, no command is launched and no COMMIT of a change is sent any more. One that is already on its way can still be carried out |
| **The loss isn't reported,** for example because the network swallows the message | Its last proof counts until 2 s after that question was sent. So long it can still launch and save. After that it can't, although it may recognize and log the loss only after 3 s or more. A change can wait in the meantime |
| **The process is suspended and wakes up later** | The 2 s go on meanwhile. Directly before each launch it looks once more whether they are over, and then launches nothing. After a short suspension the proof can still count. **One gap remains:** if it is suspended exactly between this look and the launch, the command starts when it wakes up, however late that is |
| **The whole machine sleeps** | Linux stops the clock of the 2 s, so an old proof can count for longer. Not tested |

**What that means depends on whether a second service competes for the work:**

- **No second service:** the early launch is the attempt that was already saved. It starts once, with its own key, and the service goes on with it afterwards. Changes are saved as usual in that time, because a session that only holds the lock doesn't raise the number. **If the service has reached the database again, but doesn't get the lock from such a session within 10 s, it ends,** and its unfinished work is repeated with the same key, as after any crash.
- **A second service, which isn't supported:** it raises the number before it touches any schedule, and from then on the database refuses every change of the old one. But the database can't stop a launch. In the worst order, the old one starts a run whose success the new one has already saved. It carries the same key.

**Decision of the lead engineer:** correct the promise, and leave the service as it is. The condition was that harm needs a second service, and that a single one keeps every promise during its recovery.

- **Observed by QA** on `c6d4ed2`, with one service and a plain session that took the lock: with the message held back, the first line of a command came 133 ms after the other session had the lock. With a loss that was reported, a kill, a restart of the database, or a suspension beyond the 2 s, nothing was launched early. Nothing was repeated or lost in any case. [Record](../evidence/q08-shutdown/README.md#a-lock-that-is-lost-unnoticed).
- **Only from reading the code,** by `architect-review` and `architect`, never observed: the harm with a second service, and the gap of a suspended process.

**Each schedule on its own (Q08-2-R1, 26 December 2026).** The first version said that the service saves all known results and "only after that does it go on". It was built for each schedule, and `architect-review` noticed the difference. The lead engineer has decided to keep what was built.

- **What it gives:** one result that can't be saved holds up only its own schedule.
- **What it costs:** right after an outage, schedule B can start before the known result of A is saved. If B then crashes the service, that result is lost, and A runs again with the same key, although its command had finished. That is the limit of an outage from above, for a moment longer. A saved result is never repeated.

`architect-review` also prefers this, if the possible repeat is written down.

**What Docker does then:** `restart: unless-stopped` starts a service that has ended again. A second one therefore keeps trying, and takes over when the first one is gone. Measured by `developer` on `4d1f35e`, on a Mac with Docker Desktop: Docker started the second one again every 10.6 to 10.7 s. Meanwhile, `/healthz` answered 503 `another_owner`. It was ready 0.3 s after the first one had stopped.

**This protects against a second start by mistake, not more.** Several instances on purpose are not supported.

**When the owner changes, two commands of one schedule can overlap.** The new owner sees the unfinished work and repeats it, as after any crash. It can't reach the processes in the container of the old one, and a lost lock doesn't stop them. They end with the old service. How long that takes depends on what the old one can still see:

| The old service | Its commands end |
|---|---|
| Has died | With its container, before or while the new one takes over. PostgreSQL releases the lock a moment later |
| **Reaches the database again** | As soon as it reads the other number or finds the lock taken. A matter of seconds. Measured by `developer` on `4d1f35e`: commands of both ran at the same time for 113 to 484 ms if the old one reached the database again at once, and for 20.1 to 21.5 s if it was away for 20 s while the new one worked. When the database restarted while a second service waited (O10), `developer` saw no overlap and QA at least 371 ms. After a long isolation, QA saw 21.8 s. These are observations, not limits |
| **Doesn't reach the database, but the new one does** | **Only when they are finished, at the latest at their time limit** (1 hour by default, 24 at most). It can't know that somebody else has taken over |

The last case needs a second instance and a broken network at the same time. We accept it: ending all commands at every outage would repeat work that is about to finish. Only both starts with the same key let the receiver of the work notice it.

**Two different promises:**

| Kept | Not kept |
|---|---|
| A second service that starts by mistake changes nothing while the first one has its lock | "Never two at the same time." That would need the old commands to stop at the moment the lock is lost, wherever they run |

**To replace an instance on purpose:** stop the old one, wait until its container is gone, then start the new one. Never start the new one first. The [Operations](../operations.md#stopping-updates-and-outages) has the steps.

### The start with many schedules

**Approved on 26 December 2026 (Q08-2-R3).** Before, one transaction locked all schedules, calculated the next due times again and recorded the interruptions. PostgreSQL ends a transaction after 5 s. With very many schedules and little processor time that was too short, every try began from zero, and the service didn't get ready. Nothing was lost or repeated.

| Option | Result |
|---|---|
| Allow fewer schedules | Rejected. No number is safe on every machine, and user numbers are never used twice |
| Allow more than 5 s | Rejected. It only moves the limit, and the limit protects against a transaction that hangs |
| Record the interruptions in small transactions too | Rejected. They have to be judged together: of two suspects, the one that ran longer is spared |
| **Renew the due times in small transactions, then record all interruptions in one** (chosen) | What takes long is saved step by step |

1. **First the next due times, a limited number of schedules in each transaction.** Each one locks its schedules, and only then calculates from what it reads. A success or a pause that an earlier process was still saving is therefore seen. If the database doesn't answer or ends a transaction, only that one is repeated, not the ones before it. Any other error ends the service, as before.
2. **Then the interruptions, all in one transaction,** with the lock on all schedules, as before. The new state of all interrupted schedules is saved with one statement instead of one for each.
3. **Only then does the service start anything and answer requests.** Until then it answers with 503.

If the service dies in between, the next start begins with step 1 again. That is harmless: calculating a due time again from the same data gives the same answer. The interruptions are saved completely or not at all.

**What we accept:** the time of step 2 still grows with the number of schedules and of interrupted attempts. It was 2.1 s with 29,999 interrupted attempts and a quarter of a processor, and 4.1 s in the case that came closest. The start itself takes longer the more schedules there are. The measurements are in [the evidence](../evidence/q14-many-schedules/README.md).

### Time limits

| Limit | Value | Ends |
|---|---|---|
| Waiting for the lock of a schedule | 500 ms | PostgreSQL |
| One transaction | 5 s | PostgreSQL 17 or newer |
| Waiting for an answer | 10 s | The service. It closes the connection |
| `/healthz` | 1 s | The service |

**A limit that expires decides nothing.** The next decision takes the lock and reads what is saved.

### A clean-up that hangs

The API shows the schedule as blocked, with the reason and since when, one second after the clean-up began. **Time alone never allows a new start.** If the process that ends the others hangs itself, the service starts another one after 5 s. That one also ends the first, because it belongs to the same user. Only a clean-up that has worked releases the schedule. Other schedules go on.

## Why

The lead engineer approved the 8 s, staying alive during an outage and the lock in the database. Their conditions: keep the lock until the end of the shutdown, do nothing while ownership is uncertain, answer nothing before it is certain, and claim no more than protection against a start by mistake.

The team's analysis, from single runs of `architect-audit` with commit `5570a36`:

| | Before this decision |
|---|---|
| Stop | A command of 4 s was cut off and repeated |
| 20 s without a database | Result saved afterwards, nothing repeated |
| **Second container on the same database** | The same command ran twice at the same time for 4.59 s, and the real result was thrown away |

- After a kill, PostgreSQL released the lock within 150 ms. After a lost network it still held it after 6 s, so the connection needs its own short checks.
- `architect-review` preferred the lock on a file. It would also work during an outage, but needs another volume and doesn't see an instance that has its own.

**Limitations we accept:** a command without a saved result is repeated after every planned stop. A pause only delays that until the resume, and a deletion ends it. Whoever wants to avoid the repeat pauses the schedule and waits for the saved result before the stop. The two gaps above: results in memory, and two instances for a moment.

Evidence: [live runs and review](../evidence/q08-shutdown/README.md).

## How it will be checked

On the real service with the Compose file of the product, judged by the file of the commands and not by the history alone: the scenarios O1 to O13 in the [mandatory checks](../tasks/mandatory-checks.md#stopping-outage-and-ownership).
