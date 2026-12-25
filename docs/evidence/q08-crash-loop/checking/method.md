# Method of the new checking program

**Status: draft 4 of `architect`, used for the final program.** That program [did not pass its evaluation](fallback-assessment.md) and only supplies figures. The lead engineer approved the way with the database record. This file fixes the rules before `architect-audit` writes the program. The cases of `architect-review` were defined before. [What changed since draft 1](#changes-since-draft-1). Tested with PostgreSQL 17.12 on Docker 29.6.2, `fsync=on`, `synchronous_commit=on`, `wal_sync_method=fdatasync`, `track_commit_timestamp=on`, isolation *read committed* ([commit-time/](commit-time/out.txt)).

## 1. What "saved" means

The commit time comes first, then the write to disk, then the rest. The last three have no fixed order between them. In 300 commits, measured from the recorded commit time:

| Moment | How it is seen | Median | Largest |
|---|---|---|---|
| Commit time is recorded | `pg_xact_commit_timestamp` | 0 | 0 |
| Durable: the log of the database is on disk | Not seen directly. It lies before the next two | | |
| Visible to other transactions | The first time another session received it | 0.3 ms | 2.0 ms |
| The service has the confirmation | Its COMMIT returns | 0.3 ms | 1.7 ms |
| Readable over HTTP | The next answer | As often as somebody asks | |

`architect-review` repeated it: the same order, visible after 0.7 ms in the median and 27 ms at most.

**The commit time comes before the write to disk.** With that write held back by 100 ms, all ten results became visible 101 to 106 ms after their recorded commit time. So the commit time is only the earliest moment.

**A result counts as saved in an interval:**
- *Not before* its recorded commit time. An answer over HTTP without the result proves nothing here, because a result can be on disk before it is visible, and an answer can be old.
- *At the latest* when it is **proven on disk**. The harness reads three things about 20 times a second, without writing or locking: which transactions are visible, the end of the log of the database (`pg_current_wal_insert_lsn`), and how far it is on disk (`pg_current_wal_flush_lsn`). The first reading that sees the result fixes the end of the log as the target. The first reading at which the disk has reached that target is the proof. Its time is taken in the database by a separate query afterwards. An HTTP answer does not count, because a wrong service can invent it.

**Visible alone is not enough.** A service can switch off waiting for the disk (`synchronous_commit`) even after its last change, where no trigger notices it. So the proof does not rely on this setting. [Tested](flush/flush-out.txt), in ms from the recorded commit time:

| | Commits | First seen: 50 % / 95 % / largest | Proven on disk: 50 % / 95 % / largest |
|---|---|---|---|
| Normal | 200 | 31 / 54 / 57 | 31 / 55 / 88 |
| Setting switched off after the last change | 60 | 31 / 54 / 54 | 165 / 270 / 350 |
| Normal, another transaction stays open | 60 | 32 / 55 / 60 | 33 / 60 / 97 |
| Normal, another session rolls back all the time | 60 | 25 / 51 / 51 | 84 / 122 / 128 |

**Then the database was killed.** The normal result had been proven and was still there. The one with the setting switched off had been visible, was not proven, and was lost. The proof can come late, but in this test it was never wrong. The server settings `fsync=on` and permanent tables are checked by the harness, and the service cannot change them. Run once by `architect`. `architect-review` repeated it with the same result: 380 of 380 proven, largest values 102, 349, 80 and 254 ms, and after the kill only the proven result was there. In a further experiment with six commits at once, all 13 proven results survived and all six unproven ones were lost. The position that is only *written* would not have been enough there.

**A late proof has two sides.** It must not make a wait look shorter than it was. So every limit is checked with both ends of the interval.

A result counts for a deadline only if the whole interval lies before it. If the interval contains the deadline and that decides the verdict, the run is inconclusive. A result that was visible and is gone after the restart is a failure.

Whether a service waits for the confirmation cannot be seen in the record. The [Q04 check](../../q04-commit-in-doubt/README.md) that holds the confirmation back stays separate.

## 2. The record

[record.sql](commit-time/record.sql) is installed **by the test harness**, after the service has created its tables and before the first schedule exists, and is removed afterwards. The service, its image and its settings are the same with and without it. It puts one trigger on every table of the service and notes for each change: a running number, the transaction, **the snapshot (which transactions this change could already see),** the time, and the row before and after.

| Case | Result in the record | Tested |
|---|---|---|
| Several changes in one transaction | One commit time. The running number gives the order inside | Yes |
| Rolled back | No row. The running number has a gap, which proves nothing | Yes |
| Still open | No row. The harness reads the record only when no transaction of the service is open | Yes |
| Connection lost after COMMIT was sent | The row appears if the commit succeeded | Yes |

**Complete or inconclusive.** Comparing the beginning and the end is not enough: with the trigger switched off for a moment, two changes that cancel each other out went unnoticed (tested). So:
- After the tables exist, the harness takes over their ownership. The service keeps only the right to read and change rows and to use its number sequences. It cannot switch off the trigger, change or empty a table at once, or read or change the record. **The same rights apply in runs without the record.**
- **The service may still create objects,** because it runs `CREATE TABLE IF NOT EXISTS` at every start, and PostgreSQL refuses that without this right even if the table exists (tested by both reviewers). Changing the service for the test would be worse. Instead, a second trigger notes every object that is really created. If there is one after the start, the record is incomplete.
- **All connections of the service are closed when the rights change,** and the harness checks that only the expected objects exist. Otherwise a connection could keep a temporary table from before, and its changes would not be noted (tested by `architect-review`).
- The harness reads the record and the final tables in one snapshot, when no transaction of the service is open. The rows before and after each change must form an unbroken chain up to the final tables. Number and checksum of the record must match its export.
- If anything of this is missing, no check that needs the record can pass.

## 3. Order

**The unit is the whole transaction,** also with savepoints. The state in between is visible to nobody.

**The order never comes from times.** If a change could see transaction A, then A was before it. If neither of two transactions could see the other, **their order is unknown. That alone is not a violation:** with stricter isolation levels it also happens to services that lock correctly (tested).

**What decides is the effect.** Each transaction must be allowed in the state that the transactions before it left behind. Violations are, for example: a second open due time, an outdated due time at the moment of the decision, a second attempt, a new attempt after a committed pause, a saved success that is changed again. This also finds decisions on old data. The snapshot cannot show them: a statement can count zero rows although its trigger already sees the row (tested).

If two orders are possible and only one is allowed, the property is inconclusive. **Which lock a service used cannot be seen in the record.** A decision on old data without any effect stays unnoticed.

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
- **No general margin.** The proposal said 50 ms. Every time is now an interval instead, and the measurements give its width ([clock measurement](#clocks-measured)). A run is only inconclusive if an interval contains the limit and that decides the verdict:
  - whole milliseconds: the true time lies in the millisecond after the noted one,
  - times of the host: shifted by the offset measured in the same run, with its smallest and largest value,
  - saving: section 1.
- **Order on the same clock has no tolerance.** Accepting 4 ms before the end is a violation.
- The number of events and runs that become inconclusive is reported.

### Clocks, measured

By `architect-audit` with the record on, workloads A and C, all values in ms. 

| | Number | 50 % | 95 % | 99 % | Largest |
|---|---|---|---|---|---|
| VM minus host | 26 | -0.39 | 0.01 | 0.13 | 0.13, smallest -1.46 |
| Uncertainty of one such measurement (half the round trip) | 26 | 0.39 | 1.71 | 1.80 | 1.80 |
| Commit to the line of the started command | 358 | 1.92 | 3.75 | 6.62 | 8.71, smallest 0.41 |
| Line at the end of the command to the end seen by the service | 173 | 1 | 5 | 7 | 7, smallest 0 |
| Line at the end of the command to the commit of the result | 173 | 9.57 | 22.20 | 25.56 | 26.64 |
| Commit to the upper bound of draft 1, workload C | 74 | 8.4 | 50.3 | 51.1 | 51.1 |
| **The same in the quiet workload A** | 99 | **466** | 993 | 1,198 | **1,198** |

The last row is the reason for the 20 readings a second. **They do not guarantee 50 ms:** the true time of each reading counts, also when one comes late (section 1).

`architect-review` repeated all of it with one fresh run each. Largest values: commit to line 6.3, end to the service 7, end to commit 28.8, upper bound 53.5 in C and 1,320 in A. The possible difference between VM and host, including the uncertainty, was -3.5 to +1.4 ms. **Both agree that no general margin is needed.**

## 6. Three outcomes

**Failed:** a violation is shown, whatever else is unclear. **Inconclusive:** no violation is shown, but some evidence is missing or an interval decides the verdict. **Passed:** every rule is shown to hold.

## 7. Messages

The program lists every different message and reason, each with the state of its schedule. A reviewer who did not write the candidate checks for each:
1. *Observed interruption* ("interrupted by a crash"): does the record show that interruption?
2. *Suspected cause* ("may be connected"): is it clearly marked as a suspicion?
3. *Established cause* ("this schedule crashed the service"): never allowed, because nothing in our evidence can establish it.
4. Does the stated reason fit the state at that moment, for example no "paused" for a deletion?

**The verdict of a run needs both.** The program does not search for words. As long as a message has no entry in the saved review, the run is "review open" and cannot pass. With an entry, the program uses it. What it can compare by itself, it does: a time, a due time, or a state that contradicts the record.

The result is saved with the evidence. The API stays as it is. `architect-audit` prefers a fixed code for the reason next to the text, because a program could then check it. That is recorded for the question about the API.

## 8. Size

Counted together: everything that decides a verdict, so the SQL of the record, the queries, the rules and the table of limits. Counted separately: the harness that starts containers, the services with defects, and the tests. **Above 400 lines, or with serious mistakes after one correction, it goes back to the lead engineer.**

**First measurement of the size.** `architect-audit` [estimated 780 to 930 lines](size/estimate-audit.md) and stopped before writing. `architect` then wrote [a first version](size/check.py) with all groups of rules. It has 303 lines including the SQL, or about 380 with one statement per line and at most 120 characters. On two recorded runs, it gave the right verdict for the right reasons. It was not verified then. **The final program by `architect-audit` has 941 lines** (counted by `architect-review`). The limit was raised twice, to 850 and 900 lines, and the last version is an exception that the lead engineer accepted.

## Changes since draft 3

| Mistake in [draft 3](method-draft-3/method.md) | Found by |
|---|---|
| "Written" was ambiguous. The end of the log has to be used | `architect-review`, experiment |
| The time was taken in the same query as the positions, without a guaranteed order | `architect-review`, documentation |
| A temporary table from before the handover stayed usable | `architect-review`, experiment |

## Changes since draft 2

| Mistake in [draft 2](method-draft-2/method.md) | Found by | Now |
|---|---|---|
| The setting noted with each change does not show that it is switched off afterwards | Both, independently, each with an experiment | Proof on disk |
| The service could not start again without the right to create objects | Both, independently | It keeps the right, every creation is noted |
| Unclear who decides about messages | `architect-audit` | Section 7: program and reviewer together |

**A different opinion remains recorded:** `architect-review` preferred to take the right to create away and to skip the creation of tables at a restart. That would mean a service changed for the test.

## Changes since draft 1

[Draft 1](method-draft-1/method.md) had mistakes, all found before any program existed:

| Mistake | Found by | Shown by |
|---|---|---|
| Two transactions that do not see each other were a violation. That would have rejected correct services | `architect-review` | [Experiment](method-draft-1/edges/out.txt) with stricter isolation levels |
| A visible predecessor was enough for a correct order. That would have passed decisions on old data | `architect-review` | The same experiment |
| An HTTP answer without the result as lower bound | `architect-review` | Reasoning, PostgreSQL documentation |
| Trigger at the beginning and at the end as proof of a complete record | `architect-review` | The same experiment |
| Upper bound of saving up to 1.2 s wide when little happens | `architect-audit` | Measurement |
| `docker events` keeps only 256 events and lost the first 14 of 88 | `architect-audit` | Measurement. The harness now listens from the start |
