# Method of the new checking program

**Status: draft 1 of `architect`.** The lead engineer approved the way with the database record. This file fixes the rules before `architect-review` writes the cases and `architect-audit` writes the program. Tested with PostgreSQL 17.12 on Docker 29.6.2, `fsync=on`, `synchronous_commit=on`, `wal_sync_method=fdatasync`, `track_commit_timestamp=on`, isolation *read committed* ([commit-time/](commit-time/out.txt)).

## 1. What "saved" means

Five moments follow each other. In 300 commits, measured from the recorded commit time:

| Moment | How it is seen | Median | Largest |
|---|---|---|---|
| Commit time is recorded | `pg_xact_commit_timestamp` | 0 | 0 |
| Durable: the log of the database is on disk | Not seen directly. It lies before the next two | | |
| Visible to other transactions | Another session reads it | 0.3 ms | 2.0 ms |
| The service has the confirmation | Its COMMIT returns | 0.3 ms | 1.7 ms |
| Readable over HTTP | The next answer | As often as somebody asks | |

**The commit time comes before the write to disk.** With that write held back by 100 ms, all ten results became visible 101 to 106 ms after their recorded commit time. So the commit time is only the earliest moment.

**A result counts as saved in an interval:**
- *Not before* its recorded commit time, and not before the last answer over HTTP without it.
- *At the latest* when the first later change of any schedule was made by a transaction that could already see it, or when the first answer over HTTP showed it. In the case with the held-back write, this upper bound was 110 ms after the commit time.

A result counts for a deadline only if the whole interval lies before it. If the interval contains the deadline and that decides the verdict, the run is inconclusive. **If the service dies in between, a visible change survives. One that was never visible to anybody counts only if it is still there after the restart.**

Whether a service waits for the confirmation cannot be seen in the record. The [Q04 check](../../q04-commit-in-doubt/README.md) that holds the confirmation back stays separate.

## 2. The record

[record.sql](commit-time/record.sql) is installed **by the test harness**, after the service has created its tables and before the first schedule exists, and is removed afterwards. The service, its image and its settings are the same with and without it. It puts one trigger on every table of the service and notes for each change: a running number, the transaction, **the snapshot (which transactions this change could already see),** the time, and the row before and after.

| Case | Result in the record | Tested |
|---|---|---|
| Several changes in one transaction | One commit time. The running number gives the order inside | Yes |
| Rolled back | No row. The running number has a gap, which proves nothing | Yes |
| Still open | No row. The harness reads the record only when no transaction of the service is open | Yes |
| Connection lost after COMMIT was sent | The row appears if the commit succeeded | Yes |

**Complete or inconclusive.** The final rows of all tables are rebuilt from the record and must match the tables. The trigger must be there at the beginning and at the end. If the record is missing, incomplete or not settled, no check that needs it can pass.

## 3. Order

**The order never comes from times.** Transaction A is before B if A is visible in the snapshot of B's first change of this schedule. This was tested for three situations:

| Two transactions of one schedule | Order |
|---|---|
| Overlap, the second waits for the lock | Clear. Not a violation |
| Overlap without a lock, the second writes after the first is over | Clear |
| Both have written before either commits | **None.** Not serialized: a violation |

**Decisions on old data:** a service can read, wait and then decide on what it read before. The order is then clear and the decision still wrong. This is found by its effect: each change must be allowed in the state that all earlier transactions left behind. Examples: a start after a confirmed pause, a second open due time, an outdated due time, a second attempt.

## 4. Who proves what

| Property | From outside: lines of the commands, kills, HTTP | Database record | Separate experiment |
|---|---|---|---|
| Real starts, additional attempts, overlap, key, due time | **Yes, decides** | Must agree | |
| Result readable, still there after the restart | **Yes, decides** | Must agree | |
| Command ended before its result was saved | Yes | Gives the time | |
| Deadlines, counts, delays, waits of the culprit | Real starts and ends | Time of saving | |
| Restart time, pause and deletion confirmed | **Yes, decides** | | |
| Next due time only after the last result, latest one, one decision at a time | | **Yes, decides** | |
| Reasons for skipped due times and waits | Text | State at that moment | A reviewer reads the messages |
| Service waits for the confirmation of a COMMIT | | Cannot show it | Q04 |
| Loss of memory in the container | | | Q08, step 2 |

**Both sides have to agree.** A correct record with a wrong command fails, and a correct command with a wrong record fails. The kill test and the failure tests of the product (Q06, Q13) use only the left column.

**Another engine** has no such tables. Then the left column can be compared, the middle one needs its own check for that engine, and until then those properties are "not verified". That is neither passed nor a point against it.

## 5. Clocks

- The commands, the service, the database and the times of container ends use the clock of the Docker VM. They differ in **precision**: PostgreSQL gives microseconds, the commands and the service whole milliseconds.
- The observer runs on the host. Its times are only used for HTTP answers.
- **Margin.** The proposal said 50 ms. Because results now have real intervals, a margin is needed only between two clocks. It will be fixed from measurements under load, as small as they allow, before any candidate. A violation that is shown by order alone (section 3) has no margin. **A margin can only turn a verdict into "inconclusive", never into "passed".** The number of events and runs affected by it is reported.

## 6. Three outcomes

**Failed:** a violation is shown, whatever else is unclear. **Inconclusive:** no violation is shown, but some evidence is missing or an interval decides the verdict. **Passed:** every rule is shown to hold.

## 7. Messages

The program lists every different message and reason, each with the state of its schedule. A reviewer who did not write the candidate checks for each:
1. *Observed interruption* ("interrupted by a crash"): does the record show that interruption?
2. *Suspected cause* ("may be connected"): is it clearly marked as a suspicion?
3. *Established cause* ("this schedule crashed the service"): never allowed, because nothing in our evidence can establish it.
4. Does the stated reason fit the state at that moment, for example no "paused" for a deletion?

The result is saved with the evidence. The API stays as it is. `architect-audit` prefers a fixed code for the reason next to the text, because a program could then check it. That is recorded for the question about the API.

## 8. Size

Counted together: everything that decides a verdict, so the SQL of the record, the queries, the rules and the table of limits. Counted separately: the harness that starts containers, the services with defects, and the tests. **Above 400 lines, or with serious mistakes after one correction, it goes back to the lead engineer.**
