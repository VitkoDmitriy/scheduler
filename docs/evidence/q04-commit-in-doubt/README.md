# Q04 evidence: a COMMIT is in doubt

**Question.** The service dies, or loses its connection, while the database may still be working on its last transaction. What must happen before anything is decided about that schedule?

**Setup.** Docker Engine 29.6.2 on arm64, Node.js 24.24.0, PostgreSQL 17.12, `pg` 8.23.1. A throwaway scheduler, one container per case. The command of schedule *a* fails after 1.5 s, and its one retry is planned 3 s after the failure. Schedule *b* is healthy and due every second. A trigger in the database stretches a COMMIT. For late requests, the test stops the database session of the old process and lets it continue after the takeover. The service kills itself with a real SIGKILL at the planned moment and is started again at 2.9 s.

**Run it** (about 30 seconds, 26 cases in parallel, alone on the machine): `python3 docs/evidence/q04-commit-in-doubt/run.py "$(mktemp -d)" my-prefix`

**Proposed approach, *lock first*.** Every decision about a schedule and every result is one transaction. It first locks the schedule and waits for the confirmation. Only then it reads what is saved, decides and writes. So each decision waits for the earlier transaction and never uses old state. A command starts only after its own transaction is confirmed. Each try has a limit: 0.5 s for the lock on the server, and 1.5 s in the service for everything from connecting to the last reply. After that the connection is thrown away and the check is repeated on a new one. The server ends any transaction after 5 s.

| What happens | Starts of *a* | Attempts in the history |
|---|---|---|
| The failure is committed, but the service dies before it learns of it | 0 s, retry at 4.6 s as planned | First failure, retry failure |
| Killed before COMMIT | 0 s, recovery at 3.6 s, retry at 8.1 s | First interrupted, recovery failure, retry failure |
| COMMIT still running after the restart, succeeds at 6.1 s | 0 s, **nothing until 6.2 s**, then the retry | First failure, retry failure |
| COMMIT hangs, the server ends it at 6.5 s | 0 s, **nothing until 6.6 s**, then recovery, retry at 11.1 s | First interrupted, recovery failure, retry failure |
| The old process's save reaches the database after the next decision | 0 s, recovery at 3.9 s, retry at 8.4 s | First interrupted, recovery failure, retry failure. **The late request changes nothing** |
| The old process's acceptance of a due time arrives after the next decision | The newer due time at 3.8 s, retry at 8.3 s | First failure, retry failure. **The late request accepts nothing** |
| The start of the recovery is saved, but the reply is lost | 0 s, recovery at 5.1 s, retry at 9.6 s | First interrupted, recovery failure, retry failure. **The saved start is launched, once** |
| The service stays alive, COMMIT succeeds late | 0 s, retry at 6.2 s | First failure, retry failure |
| The service stays alive, the server ends the COMMIT | 0 s, retry at 6.6 s | First failure, retry failure. **The known result is saved again, the command is not repeated** |
| The service stays alive, the reply to a read is lost while it saves the failure | 0 s, retry at 4.6 s as planned | First failure, retry failure |
| A newer due time passes just before the decision asks for the lock (due at 0 s and 0.5 s) | **Only the one of 0.5 s**, at 0.9 s, retry at 5.4 s | First failure, retry failure |
| The command runs for 7 s, longer than the server's limit of 5 s | 0 s, retry at 10.1 s, 3 s after the command ended | First failure, retry failure. **Another transaction gets the lock at once while the command runs** |

*b* ran every due time once and on time in every case, from the first one after the service was back. Where a COMMIT was still running, the doubt about *a* was visible over HTTP. A setup that is not ready in time is reported as an error, not as a caught defect.

**Broken versions, all caught:**

| Broken version | Result |
|---|---|
| Treats a COMMIT without a confirmation as rolled back | Runs again although the failure was saved |
| Reads the saved state without waiting | Runs again, then the old COMMIT succeeds. An unnecessary start |
| Waits, but goes ahead when the wait times out | Starts again, as a recovery, although the failure is saved a moment later |
| Holds up all schedules until every doubt is resolved | *b* is late |
| No time limit on the server | *a* is still blocked at the end |
| Saves a result without the confirmed lock and without checking that the attempt is still running | The late save overwrites an attempt that was already recovered, and the retry is lost |
| Accepts a due time without the confirmed lock | The old due time runs after the newer one, and both are unfinished at the same time |
| No limit in the service, only on the server (two cases) | A lost reply blocks *a* for good |
| Forgets that it saved a start itself | The history shows an interruption that never happened |
| Chooses the due time before it has the lock | The older due time runs as well |
| Saves a known result again without checking that it is already there | One failure counts twice. The occurrence ends as failed and the retry is lost |
| Keeps a transaction open while the command runs | The schedule is locked while the command runs |
| Repeats the command when saving a known result fails | An unnecessary start |

**Saving a known result twice.** In the case "the service stays alive, COMMIT succeeds late", the service gives up after 1.5 s and tries to save the same failure again while the first COMMIT is still running. Each try takes the lock first and writes only if the attempt has no result yet. After the first COMMIT succeeded at 6.1 s, the retry started at 6.2 s. The count had not gone up twice, or there would have been no retry. The planned time of 4.5 s was not recalculated, or the retry would have started after 9 s. There was no extra attempt.

**Conclusion.** Confirming the lock before reading and writing is enough: a late request can still take the lock, but it can no longer write. No owner field is needed. The limit on the server ends a hanging transaction, the limit in the service ends a lost reply. Both are needed.

**Limitations.** The test would miss a service that shows the doubt only briefly and hides it while the COMMIT is still running. The delays are artificial, and the late requests were made by stopping a database session, not by a faulty network. This relies on one application instance and on a service that never continues a transaction it has given up. A COMMIT stuck in a disk write was not tested. No time limit can end it, but then the database is not functioning normally. The 5 s limit on the server, the 1.5 s in the service and the 0.5 s for the lock are parameters of this experiment, not proposed values. Q08 decides and justifies the final ones. `transaction_timeout` needs PostgreSQL 17 or newer.

**Impact.** The rule for a COMMIT in doubt in Q04. Input for Q06 and Q08.

**History of this experiment.** A first version with 11 cases marked each schedule with its owner, the process. `architect-audit` reproduced it. Both reviewers found gaps: a service that stays alive, a lost reply, and a test that disabled two protections at once. The second version, with 18 cases, used *lock first*. Its first runs failed because of mistakes in the test, not in the rule: schedule *b* used the database session meant for *a*, one expected value was wrong, and Docker needed up to a second to kill the containers. `architect-audit` reproduced it after the correction. `architect-review` then found by inspection that reads had no limit, that the due time was chosen before the lock, that a saved but unlaunched start became an interruption, and that the test did not compare due times. The third version covered all four. `architect` ran it twice as expected, but **the run by `architect-audit` ended with exit 1**: in two cases the doubt was not visible at the one moment the test looked, and in one of them *b* was late. The starts and the history of *a* were as expected. A slow start of the containers is a hypothesis. It was not measured, so the cause is not established. The fourth version measures when the service is back, looks for the doubt continuously and keeps the COMMIT running longer. The service was not changed for it.

The fifth version adds the case with a 7 s command and two broken versions, one that counts a failure twice and one that keeps a transaction open, after questions from the lead engineer. Its first two runs ended with exit 1 because of a mistake in the new case: the retry took 7 s as well and was still running when the test stopped.

**Ran by:** `architect`, the final version twice. **Reproduced by:** `architect-audit`, the fourth version with 23 cases twice. All outcomes were the same. The three cases added after that were run by `architect` only. `architect-review` inspected the third version and ran nothing.
