# Q05 evidence: pause, resume and delete with work in flight

**Question.** What happens to running, interrupted, planned and due work when a schedule is paused, resumed or deleted, and does anything start after the request was confirmed?

**Setup.** Docker Engine 29.6.2 on arm64, Node.js 24.24.0, PostgreSQL 17.12, `pg` 8.23.1. A throwaway scheduler, one schedule per container, due every 3 s from second 0, with one retry 2 s after a failure. The command writes its due time and start time to a ledger. The test sends the requests over HTTP and repeats each one until it is confirmed. If a request gets no answer, it reads the state before it repeats it. It calculates starts, history and passed-over due times itself. A start counts as a violation from 0.3 s after the confirmation, because a command writes its start a moment after its launch.

**Run it** (each about 35 seconds, up to 34 cases in parallel, alone on the machine, one after the other):

- `python3 docs/evidence/q05-pause-delete/run.py "$(mktemp -d)" my-prefix`: one request at a time next to work in flight
- `python3 docs/evidence/q05-pause-delete/races.py "$(mktemp -d)" my-prefix`: requests at the same moment, lost answers, missing resources

## Work in flight (`run.py`)

**Proposed rule, *hold*.** `3 @ 3.0` means that due time 3 started at second 3.0.

| Situation | Starts | Passed over |
|---|---|---|
| A retry waits. Paused at 1 s, again at 1.5 s, killed at 2 s, resumed at 7.5 s | 0 @ 0, **the retry at 7.6**, 9 @ 9 | 3 to 6 |
| A retry waits. Paused at 0.8 s, resumed at 1.4 s | 0 @ 0, the retry at 2.4 **as planned**, 3 @ 3 | None |
| Paused while the command runs, killed at 1.5 s, resumed at 7.5 s | 0 @ 0, **the recovery at 7.6**, 9 @ 9 | 3 to 6 |
| Paused at 1 s, the command ends at 2 s, resumed at 4 s | 0 @ 0, 6 @ 6 | 3 |
| Command of 4 s, so due time 3 waits. Paused at 3.5 s, resumed at 7 s | 0 @ 0, 9 @ 9 | 3, because 0 was unfinished and the pause came, and 6 because of the pause |
| Deleted while the command runs, then killed | 0 @ 0, nothing more. Occurrence 0 ends as unknown | None |
| Deleted while a retry waits, or while a command runs that then fails | 0 @ 0, nothing more. Occurrence 0 ends as failed | None |
| The first attempt fails. Deleted while the retry runs, then killed | 0 @ 0, 0 @ 2.4, nothing more. Occurrence 0 ends as failed, with the retry shown as interrupted | 3 |
| The command crashes the service 1 s after every start. Paused from 3.5 s on | 4 starts until the pause is confirmed at 3.7 s, **none after it** | 3 |
| Paused after a start was saved, 0.8 s before its command is launched | The pause is confirmed at 1.2 s, **after the launch** | 3 |
| A start is saved, but the reply is lost. Paused, resumed at 4.5 s | The saved start is launched only at 4.5 s, then 6 @ 6 | 3 |
| A start is saved, but the reply is lost. Deleted | **No start at all.** Occurrence 0 ends as not started | None |
| Paused while a transaction runs until 3.8 s | The pause is confirmed at 3.9 s, not before | 3 and 6 |
| The service dies after saving the pause, before it answers | The pause survives. The repeated request confirms it | 3 to 6 |

**Alternatives**

| Rule | Situation | Result |
|---|---|---|
| A pause cancels waiting retries | A retry waits | The retry is lost, occurrence 0 has failed |
| A pause stops only new due times | A retry waits | The retry starts during the pause |
| A pause stops only new due times | The command crashes the service | **The crash loop goes on:** 12 starts by 12.7 s |
| After the resume, the latest due time is caught up | Due time 3 was waiting | Due time 6 starts at 7.1 s, right after the resume |

**Broken versions of *hold*, all caught:** a pause kept only in memory, a repeated pause that moves its time, passed-over due times without a record, a wait that starts again after the resume, a resume that shifts the rhythm, recovery during the pause, recovery after a deletion, a retry after a deletion, an occurrence shown as "not started" although it may have run, a pause confirmed between the saved start and the launch (**the command started 0.8 s after the confirmation**), the same with one last look at the state right before the launch (**also 0.8 s after it**), a pause confirmed although its transaction was not final, and a saved start that is launched although the schedule was paused or deleted meanwhile.

## Requests at the same moment, lost answers, missing resources (`races.py`)

This prototype can also create no process at all, because the container's process limit is used up. The attempt then waits, and is tried again. In every case, each due time must be accounted for exactly once, as accepted or as passed over.

| Situation | Result |
|---|---|
| Pause and resume at the same moment, 8 rounds in each of 3 containers | Both always confirmed. Which one was saved last varied. Nothing started after a round that ended paused, and the schedule went on after one that ended active |
| One deletion among 25 resumes within a second, 3 containers | Always deleted in the end. 3 or 4 resumes were saved before it and confirmed, the rest were refused. Nothing started after the confirmation |
| Deletion from 30 ms before to 60 ms after the end of a command | One start, and the real result, success or failure. No retry |
| No process can be created. Paused at 1 s, resources back at 2 s, resumed at 4.5 s | The same attempt starts at 4.5 s. The same if the service is killed during the pause |
| No process can be created. Deleted at 1 s, resources back at 2 s | No start. Occurrence 0 ends as not started |
| The command fails during the pause, which ends before the retry is due | The retry starts at 4.1 s as planned |
| The COMMIT of the pause takes 2.5 s | The first request is not confirmed, a repeated one is, at 3.6 s. **A read at 2.8 s still says "active".** Nothing starts meanwhile. One entry for what is passed over |
| The same, and the service is killed during that COMMIT | The same after the restart |
| The COMMIT of the resume takes 2.5 s, and the service is killed during it | Confirmed at 6.5 s, one entry, and due time 6 runs once |
| Deleted while the resume is still being saved | Deleted in the end. If the resume is saved first, due time 3 may start in between, always before the deletion is confirmed |
| Paused twice, or resumed twice while a due time waits | The second request changes nothing. The waiting due time still runs |
| Resumed exactly at due time 6 | 6 is passed over, 9 is next |

**Broken versions, all caught:** a waiting start that ignores the pause or the deletion, a due time at the exact moment of the resume that is started and passed over by different comparisons, a repeated request that is treated as a new one (**it splits the entry, or skips a due time that was waiting**), and requests that decide on what they read before they had the lock (**due times counted twice, and in one of five runs a deleted schedule became active again and ran**).

**Conclusion.** Holding back everything that has not been launched is the only one of the tested rules that both stops a crash loop and keeps the work the service owes. If a decision counts as finished only when its command is launched, and every launch depends on the current state of the schedule, no command starts after the confirmation. Requests at the same moment need no further rule: the lock and the turns put them in order. This needs no saved state.

**Limitations.** The prototype treats every launch error as permanent. It explains a due time from before the pause by what is unfinished when the pause arrives, so a command that ended a moment earlier is not named. The test would accept a refused pause or deletion as an answer, which did not occur in the recorded cases with a working rule. One run per case each time, intervals only, scaled-down times. The gap before the launch and the long transaction are artificial. The exact due time of a resume was set by the test, because it cannot be hit by chance. The turns are taken in the memory of one instance. Not tested: a command that can never be launched, the later count of a long gap, a pause during which the service is down for the whole time, and how likely a pause gets through if the service crashes faster than once a second.

**Impact.** The rules in Q05.

**History of this experiment.** `architect-audit` reproduced a first version with 27 cases, without a difference. Then both reviewers found the same error in it by inspection: a start that was saved without an answer was launched after a confirmed deletion. They also found that the test took a timeout for a confirmation, and that repeating a lost request could hide its loss. This version corrects all three and adds six cases. Its first run ended with exit 1, because the test looked for a ledger that nobody had written. `architect-audit` reproduced those 33 cases.

`races.py` answers questions the lead engineer asked with the approval. Its first run missed two broken versions: one of them had no effect, and the other depended on timing. The next two runs failed in one case, because the expectation allowed only one of two correct orders of a resume and a deletion. All three were mistakes in the test. For `races.py` the prototype learned to wait for resources, and `run.py` was run again with it, with one more broken version.

**Ran by:** `architect`: `run.py` with the final prototype once, `races.py` in its final form twice. **Reproduced by:** `architect-audit`, `run.py` with the previous prototype once. `races.py` was **not** reproduced by a reviewer. `architect-review` inspected the previous version and ran nothing.
