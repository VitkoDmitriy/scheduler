# Q06 evidence: existing engines and our own under the same failures

**Question.** Which engine keeps the approved rules, how much code of ours does each one need for that, and what does it cost to run?

**Versions.** pg-boss 12.43.0, DBOS 5.9.0, BullMQ 6.9.1 with its PostgreSQL backend, Temporal TypeScript SDK 1.28.0 with server 1.33.0 (CLI 1.11.0), PostgreSQL 17, Node.js 24, Docker on macOS. Temporal ran in two configurations: its development server (1.33.0, state in SQLite), and server 1.32.4 with its state in PostgreSQL. The packages are the latest releases on 2026-12-24.

**Setup.** One container per case, with the same command and the same HTTP requests for every candidate. The command writes its starts and ends to a ledger outside the service. Due every 3 s, one retry after 2 s. The scenarios and what counts as proof were logged before the first run (`llm-log/architect.md`, entry 169).

**Run it.** Copy this directory to a place outside the repository and run `npm install --ignore-scripts` in `app/` with Node.js 24 on Linux, for example in the image `node:24-bookworm-slim`. Then, one after the other:

- `python3 native.py "$(mktemp -d)" my-prefix`: stage 1, about 1 minute
- `python3 full.py "$(mktemp -d)" my-prefix own pgboss` and `python3 full.py "$(mktemp -d)" my-prefix dbos temporal`: stage 2, about 1 minute each. With `TEMPORAL_PG=1` and only `temporal`, the server keeps its state in PostgreSQL
- `gaps.py`: the additional experiments, 1 to 2 minutes per group:
  - `python3 gaps.py "$(mktemp -d)" my-prefix 'pause;pause, then a failure;delete;start in doubt;result in doubt;engine record in doubt;result rolled back'`
  - `python3 gaps.py "$(mktemp -d)" my-prefix 'late delivery;down past a retry;delete while a retry waits;killed before a retry;ends while silent;silent before a retry;copy in doubt;engine record in doubt on PostgreSQL'`
  - `python3 gaps.py "$(mktemp -d)" my-prefix 'store frozen;slow launch;crash loop'`
- `bash cost.sh my-prefix "$(mktemp -d)"`: memory, CPU and database work, about 1.5 minutes

## Results at a glance

**The original twelve scenarios** were fixed before the first run. **The additional experiments** were added later, after reviews and questions of the lead engineer.

| | Own engine | pg-boss | DBOS | Temporal |
|---|---|---|---|---|
| **Original twelve scenarios** | 12 passed | 12 passed | 12 passed | 12 passed, in both configurations |
| *Additional:* saved start whose reply is lost, then a pause or deletion | Passed | Passed | Passed | Not tested |
| COMMIT of a start in doubt | Passed | Passed | Passed | Not tested |
| COMMIT of a result in doubt | Passed | Passed | Passed | Passed, on PostgreSQL |
| Result rolled back | Passed | Passed | Passed | Not tested |
| The engine's own record of a finished command in doubt | Inapplicable, no second record | Not tested | Passed | The same as the row "COMMIT of a result" |
| History copy in doubt | Inapplicable, no copy | Inapplicable | Inapplicable | Passed |
| Deletion while a retry waits | Passed | Passed | Passed after a correction | Passed |
| Planned time of a retry: kill, long downtime, silent store | Passed | Passed | Passed after a correction | Passed after a correction |
| Delayed launch and a recovery | Passed | Not tested | Not tested | Passed after a correction |
| Six freezes of the store | Passed | Passed | Passed | Passed, but once with a standstill of 12.5 s, see below |
| No launch after a confirmed pause, with a slow launch | Passed | Passed | Passed | Passed |
| **Healthy command next to a crash loop** | **Failed** | **Failed** | **Failed** | **Failed** |
| Full Compose restart | Not tested | Not tested | Not tested | Not tested |

"Not tested" means that the case applies, but nobody has shown what happens. It counts neither for nor against a candidate. "Inapplicable" means that the candidate has no such step.

## Stage 1: the engines as their documentation intends (`native.py`)

| | pg-boss | DBOS | BullMQ | Temporal |
|---|---|---|---|---|
| Killed while running | Starts again 8 to 12 s after the kill (the shortest heartbeat is 10 s) | After 2 s | After 2 s, **but a newer due time starts first** | After 2 s |
| Crashes the service six times | **Given up after 2 starts.** With a higher limit it goes on, but the same limit counts failures of the command | Completed | Completed, mixed with newer due times | Completed |
| Command runs across several due times | Later ones are dropped, the next regular one runs | **All are caught up** | The **first** waiting one runs | The **first** waiting one runs (`BUFFER_ONE`) |
| Interruption during a retry | **Uses up the retry** | Does not | Does not, but a newer due time starts first | Does not, because the workflow counts failures itself |
| Paused, killed, restarted | Nothing starts | **Recovery starts during the pause** | Nothing starts | **Recovery starts during the pause** |
| Skipped due times explained | No | No | No | Only a count |

No engine keeps all rules by itself. For Temporal, the pre-release feature that pauses a single workflow did not hold back the recovery in our test either. I did not follow that up.

## Stage 2: all rules, with as little code of ours as possible (`full.py`)

DBOS and Temporal run one long-lived workflow per schedule or occurrence instead of their built-in schedules. pg-boss delivers prompts, and our tables decide. BullMQ was left out: it could play the same part as pg-boss, and it had mixed up the order. Our engine was written new for this comparison.

12 scenarios, each with a second, healthy schedule next to it: killed, six crashes, long command, interrupted retry, failure after a crash, two failures, pause with a kill, pause during a retry wait, end during a pause, deletion with a kill, a database or server that is silent for 6 s, and a connection that is cut for 5 s.

| | Own engine | pg-boss | DBOS | Temporal |
|---|---|---|---|---|
| Scenarios that pass this check | 12 of 12 | 12 of 12 | 12 of 12 | 12 of 12 |
| Our code in lines, without the shared runner and HTTP | 111 | 129 | 153 | 102 |
| Killed about 0.7 s after the start: the next start, counted from the first | 2.6 to 3.3 s | 3.5 to 4.1 s | 3.4 to 3.6 s | 4.3 to 5.0 s |
| Connection cut from second 2 to 7: the next start after the 9 s command | 9.1 s, on time | 9.6 to 10.2 s | 9.1 s, on time | 13.5 to 20.9 s with the development server, 11.1 to 19.6 s on PostgreSQL |
| Our own tables | 4 | 4 | 4 | 2 |
| What decides whether a command starts | Our tables | Our tables | Our tables. The progress of a run is in DBOS | Temporal. Our tables are a copy for the history |

**What the check looks at from outside:** the number and order of starts, no second start of a due time without a reason, the latest due time after a busy period, the wait before a retry, no start during a pause or after a deletion, the attempts and the end of each occurrence. For both schedules: the exact key, every due time counted once with the reason that applies, and history and ledger compared in both directions. Runs of the last 5 s, and results within a second of a kill, are not compared.

**What it does not look at:** a kill between the effect and the exit, helper processes that survive, a COMMIT in doubt, the launch next to a pause, the exact text of a reason, pauses shorter than a retry wait, and a full Compose restart. So 12 of 12 does not mean that a candidate keeps every approved rule. The next section goes through them.

**Fifteen broken versions of our own engine, each caught for the defect planted in it:** gives up after an interruption, stops after a recovery, counts a crash as a failure, recovers during a pause, passes a wrong key (in either schedule), skips a due time although it is free (in either schedule), gives a wrong, impossible or meaningless reason, records a success that never ran (with or without an attempt), records a wrong end, catches up every due time.

**DBOS and lost connections.** This is what we saw with our adapter. DBOS repeats a query only after errors on its own list. A timeout of the PostgreSQL driver and a server name that cannot be resolved are not on it. The workflow then ends in memory, but its row still says `PENDING`, so the schedule stays silent. Our adapter now marks both errors as a lost connection.

**Temporal and leases: a repeated command.** The server decides that an attempt is dead when it hears nothing for 2 s. In our first version, a command succeeded while the connection was cut, and was then started again.

- *What had ended, and what was saved:* the command had ended, and the service knew its result. No database had it yet, neither Temporal's nor ours.
- *Which rule applies:* the repeat stays within the at-least-once promise of Q02, because no result was saved. "No repeat after a result" speaks of saved results. But it broke Q04: a living service that knows a result saves it again and does not repeat the command. The history also said *interrupted*, although the service had not died.
- *Cause:* our code took every repeated delivery for an interruption, without asking whether this process had run the command. That is a mistake in our adapter. That a timeout can be wrong is how a lease works.
- *Now:* the service remembers the latest attempt of each schedule and reports its result. `gaps.py` contains the first behavior as a broken version (*ends while silent*). It started the command twice in three of four runs, the current version never. **This check is not reliable:** in the fourth run, the result arrived after the freeze before the timeout had passed, so there was no second delivery, and the broken version was not noticed. If the service itself dies before the result is saved, the command is still repeated, with every candidate. Q02 allows that.

The late start after the cut appears in both configurations. We did not isolate the cause.

## Rules that the twelve scenarios do not reach (`gaps.py`)

| Approved rule | Could it change the choice? | What we know |
|---|---|---|
| Uncertain COMMIT of a start or a result (Q04) | **Yes** | Tested below. For Temporal only the result. No difference |
| No launch after a confirmed pause (Q05) | **Yes** | Tested below. No difference |
| A saved start whose reply was lost, then a pause or deletion (Q04-R1) | **Yes** | Tested below for our engine, pg-boss and DBOS |
| A retry keeps its planned time (Q04) | **Yes** | Tested below. Two of our adapters broke it |
| Deletion while a retry waits (Q05) | **Yes** | Tested below. One adapter broke it |
| Never two commands of one schedule at once (Q02) | **Yes**, where a timeout decides that a run is dead | Tested below for Temporal. Our adapter broke it |
| Healthy schedules next to a crash loop (Q02-R1, criterion open until Q08) | **Yes** | Tested below. None protects them |
| Full Compose restart (Q02) | Hardly. PostgreSQL holds the state of every candidate. Temporal would need its permanent server | Not tested for the candidates |
| Kill between the effect and the exit (Q02) | No. No engine can see the effect | [Q02](../q02-kill-moments/README.md) |
| Surviving helper processes (Q02) | No. All use the same code to start commands | [Q02](../q02-overlap-boundaries/README.md) |
| Permanent and temporary launch failures (Q02, Q04) | No. Our code decides what they mean | [Q02](../q02-launch-failures/README.md), [Q05](../q05-pause-delete/README.md) |
| Circumstances and long counts of skipped due times (Q03) | No. Ours in every candidate | [Q03](../q03-skip-records/README.md) |
| Short pause during a retry wait, resume at an exact due time, repeated and simultaneous requests (Q05) | No. Ours in every candidate | [Q05](../q05-pause-delete/README.md) |

**A saved start whose reply is lost.** The test withholds the reply to the COMMIT of the first start. Before the pause, the history shows a running attempt, but the ledger is empty. The pause is confirmed at 1.5 s, the resume comes at 5 s. The whole interval is checked.

| | Corrected engine | Before the correction |
|---|---|---|
| Starts during the pause | None | None |
| After the resume | One start, with exactly the original key | The same |
| History | `success` | **`interrupted`, `success`**, although nothing was interrupted |
| The command then fails once | `failed`, `success`: the one retry was still available | **`interrupted`, `failed`, `success`** |
| Deletion instead of a pause | No start, *not started* | No start, but **unknown** |

pg-boss and DBOS, with the corrected rule, behave like the corrected engine.

**A COMMIT in doubt.** PostgreSQL itself holds back one COMMIT until second 5 (`synchronous_commit` waiting for a standby that does not exist). It is saved, but neither visible nor answered, and its lock stays. Our engine, pg-boss and DBOS behave the same:

| What is in doubt | Observed |
|---|---|
| The start | No launch and no confirmed pause until the outcome is known. Then one start with the original key |
| The result, committed in the end | Not repeated. The neighbour runs on time |
| The result, rolled back in the end | Saved again. The command is not repeated. A broken version repeats it and is caught |
| DBOS only: its own record of the finished command | Not repeated |
| Temporal only: its own record of the finished command, and the copy for our history | Not repeated |

**Temporal and the COMMIT in doubt.** An earlier version said that this could not be tested. That was a limit of our setup, not of the scenario: the development server keeps its state in SQLite, where we cannot hold a COMMIT back. The scenario applies to Temporal at several places:

| Where the outcome can be unknown | Status |
|---|---|
| The server saves in its own database that the command has finished | Tested on PostgreSQL. The command ended at 1.3 s, the COMMIT was held until 5.2 s. One start, history correct, the schedule went on. In two of three runs the healthy schedule next to it also waited until then. We did not isolate why |
| Our service copies the history into our own database | Tested. No repeat |
| The server saves the decision to start, or its COMMIT is rolled back | **Not tested** |
| The answer between server and service is lost | Only hit by chance, through freezes and cuts |

**Mistakes in our adapters, found by `architect-review` by reading, then reproduced.** They are ours, not limits of the engines. Our own engine did not have them.

| | Before | After |
|---|---|---|
| DBOS: deletion while a retry waits | Answered with 503. The retry still ran, and the deletion was confirmed after 8.4 s | Confirmed at once, no retry |
| DBOS: killed after the failure was saved, before DBOS recorded it | Retry after 13.5 s instead of 8 s | 8.0 s |
| Temporal: server frozen while the command failed | Retry after 12 to 13 s instead of 8 s | 8.0 s |
| Temporal: the first delivery of a start arrives 5 s late | **Two commands at the same time** | One. The late delivery is refused |

The delays at these places are built in by the test, except for the frozen server and the deletion. "After" holds for these sequences only.

**The same mistakes planted in our own engine.** Each check has to notice them there too:

| Planted in our engine | What the check saw | Correct engine |
|---|---|---|
| Refuses a deletion while a retry waits | Deletion confirmed only after 8.4 to 8.5 s, and the retry ran | Confirmed at once, no retry |
| Counts the wait from the restart, or from the moment the failure was saved | Retry after 12.2 to 13.1 s, or 11.4 s | After 8.0 s |
| Decides by a 2 s timeout that a launch is dead, although it is only delayed | **Two commands at the same time** | One start, after 5 s |

**A wrong planned time is not the same as a late retry.** If the service is down when the planned time passes, the retry has to be late. In *down past a retry* it is planned for 8.3 to 9.0 s, and the service comes back at 12 s. All four candidates start it 0.3 to 1.9 s after that. The versions that wait again start it at 20.3 to 20.5 s and at 21.9 s, and are caught.

**Two gaps in the DBOS adapter remain,** known from reading and not tested:

| Gap | Possible effect | Could it change the comparison? |
|---|---|---|
| It accepts a due time and saves the first attempt in two steps | After a crash in between, the history shows an accepted occurrence without an attempt until the recovery starts it. It is not lost | No. One transaction, as in our engine, closes it |
| If DBOS cannot save the beginning of a wait at the first try, it repeats the saving with the full wait | A retry can start later than planned, if the connection breaks at that moment. It is neither lost nor started twice | No. The planned time is in our table, so our code can check it again after the wait |

Both are in our code or in how we use DBOS. They do not count against DBOS.

**Store frozen.** The database, or the Temporal server, is frozen six times for 2.2 s, around the start and around the end of a command. Every candidate started each due time once, its history matched the ledger, and every due time was accounted for. A broken version that forgets a result it could not save repeats three or four commands and is caught. From outside we cannot see which freeze really hit a COMMIT.

In the final verification, Temporal stood still for 12.5 s between two freezes and executed 18 due times. The script demands 19 and reported a failure. Nothing was started twice, and every due time was accounted for. The late start after a cut connection looks similar. We did not isolate the cause.

**Slow launch.** 0.4 s pass between the decision and the launch, and twelve pauses arrive at different moments. No candidate launched after a confirmation. Without the turn in our engine, and without the guard in the Temporal workflow, commands started up to 0.39 s after it. Both are caught. A start less than 0.15 s after the confirmation would not be noticed. So Temporal needs this protection too.

**Crash loop: an unresolved problem.** One command crashes the service each time, next to a healthy one that takes 2 s and is due every 3 s. In 42 s, **the healthy command never finished with any candidate.** The crashing one was started 27 to 29 times with our engine, 19 to 21 with pg-boss, 15 to 16 with DBOS and 9 with Temporal. The candidates had no protection here. The script only counts in this case and does not apply the criterion of Q08, so its `ok` is no verdict. Q08 has to solve this.

## Cost (`cost.sh`)

Five schedules, each due every 3 s with a command of 0.3 s, no failures. Every candidate has its own PostgreSQL. CPU is read from the counters of each container over 15 s, memory once at the end. Four runs with the final code, one of them by `architect-audit`.

| | Own engine, looks every 50 ms | Own engine, every 500 ms | Temporal on PostgreSQL |
|---|---|---|---|
| CPU of PostgreSQL, in % of one core | **47** | 6 to 7 | 4 |
| CPU of the service | 19 to 21 | 4 | 4 to 5 |
| CPU of the Temporal server | | | 7 |
| Transactions per second | 189 to 192 | 25 to 26 | 132 to 135 |
| New connections per second | 85 to 87 | 12 | 0 |
| Start after the due time, median | 0.03 s | 0.23 to 0.38 s | 0.04 s |

An idle PostgreSQL uses 0.3 to 0.4 %.

**The first measurements were higher: 53 to 61 % for PostgreSQL** at 50 ms, with an earlier version of the prototype and a single sample of `docker stats`. The baseline was not measured then.

**This is the cost of this prototype, not of building.** It asks for every schedule separately, 20 times per second, and opens a new connection each time. A tenth of the frequency needs about a seventh of the CPU, but starts later. Other ways to find due work were not measured. At 50 ms, our prototype needs more CPU than Temporal with its server.

| | Own engine | Temporal |
|---|---|---|
| Containers | Service, PostgreSQL | Service, PostgreSQL, Temporal server, and one-off jobs for its schema and namespace |
| Memory, eight measurements, our engine at 50 ms | 78 to 136 MB in total | 416 to 473 MB in total, of which the server takes 118 to 137 MB |
| Tables of the engine | 0 | 43 |
| Installed packages | `pg` 1 MB | 271 MB. pg-boss 11 MB, DBOS 13 MB |

**Does the cost belong to the configuration that passed?** At first it did not: the scenarios ran on the development server, the cost was measured on PostgreSQL. Now the configuration of the cost measurement has passed the twelve scenarios too, three times in its final form. What still differs: the scenarios have two schedules instead of five, and they include failures. The cost during failures was not measured. CPU and memory of pg-boss and DBOS were not measured either.

**What went wrong on the way.** The adapters needed several rounds, and the first results were wrong in places:

- Mistakes in our adapters: BullMQ, pg-boss and Temporal in stage 1. In stage 2, DBOS started two chains after a restart, Temporal took 13 s to recover until a cache timeout was shortened, and pg-boss drowned in its own prompts after a change of ours.
- Mistakes in our own engine, found by `architect-review` by reading: a saved start whose reply was lost counted as interrupted if a pause followed, and transactions had no time limit. Both are corrected. In the correction, a deletion could still read an outdated value while it waited for its turn. It is read during the turn now.
- `gaps.py` found one more: our engine queued a new decision every 50 ms, so a pause had to wait behind them. Now at most one waits. The first run therefore did not reach the planned sequence, and two later checks ended too early for pg-boss and Temporal.
- Temporal's signal "launched" could reach the wrong run of a workflow. It names the run now. We never saw this happen.
- The check first accepted a due time that ran twice, and did not look at keys and reasons. In one of the last runs, one broken version was not caught, because its defect depended on the time of day. It no longer does.
- The checks were too weak in several places until the last review: the key and the reasons of the second schedule, a success without a start, the exact key after a resume, the end of later occurrences, and broken versions that counted as caught for any complaint.
- When Temporal ran on PostgreSQL for the first time, the cut connection failed twice. The server reached its database over the network that the test cuts. After the reconnect it had another address, and its calls hung until the end of the observation. With a separate path to the database it passes. So a Temporal server that is cut off from its own database for 5 s and gets a new address may need more than 30 s. We did not examine this further, and it is not used in the comparison.
- The first version of this document said that DBOS fails one scenario. After the correction it passes.

**Our experience favors our own engine.** We had built similar ones for three questions.

**Limitations.** Small prototypes with fixed 3 s intervals, no cron, no output, no API, no launch errors, no missing resources. A real service needs these with every candidate. What was not tested is listed in the table at the top. Lines of code are a rough measure. The additional experiments with Temporal ran on the development server, except for the COMMIT in doubt. An update of a running workflow's code was not tested.

**Who is to blame for what**

| Kind | Examples |
|---|---|
| Mistakes in our own engine | A saved start whose reply was lost counted as interrupted. No time limit for transactions. An outdated value during a deletion. A pause that waited behind queued decisions |
| Mistakes in our adapters | DBOS: refused deletion, retry too late, two chains after a restart. Temporal: retry too late, two commands at once, a repeated command. pg-boss: too many prompts |
| Properties of the engines, as we observed them | Temporal decides by a timeout that a run is dead. DBOS repeats queries only after errors on its own list. pg-boss counts interruptions and failures together, and its shortest heartbeat is 10 s |
| Limits of our setup | No COMMIT can be held back with the development server. The cut connection also hit the server's own database |

**Conclusion.** With code of ours around them, all candidates keep the rules we tested, and that code is about as long as a small engine. pg-boss and DBOS need more of it. Temporal needs slightly less and takes over locking, waiting and recovery. In return it brings another server, a timeout that needs its own protection, and rules for changing workflow code. The additional experiments do not favor any of them, and none solves the crash loop.

**Ran by:** `architect`, each at least once with the final code, except stage 1, which ran once in its final form. **Reproduced by** `architect-audit`: stage 1, and with exactly this code stage 2 in both configurations, all three groups of `gaps.py` and `cost.sh`. All verdicts were the same except two, both with Temporal: the broken version with the repeated command was not noticed, and the frozen server stood still for longer. The code was not changed after that, only this text.
