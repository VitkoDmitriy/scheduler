# Q03 and Q02-R1 evidence: do healthy schedules make progress next to a crashing command?

**Question.** Q08 needs an acceptance criterion that fits the Q03 rule, under which a delayed schedule skips due times. Which protections meet the original criterion, which meet the revised one, and does the revised one reject services that only seem to work?

**Setup.** As in [Q02 recovery rules](../q02-recovery-limits/README.md), from which the scripts are derived: the same commands, one container per situation, an immediate restart unless noted, 40 s from the first due time. New: a schedule runs one occurrence at a time, *latest* skips older due times and *all* runs them in order. Results count only once they are saved in the database, with the time of saving.

**Run it** (about 55 seconds, 23 situations in parallel, alone on the machine): `python3 docs/evidence/q03-late-recovery/run.py "$(mktemp -d)" my-prefix`

**Criteria.** *Old*: all six due times of the 2 s job up to 30 s complete, and the 10 s job completes. *New*, for every healthy schedule:

1. first saved result after at most 25 s
2. every accepted occurrence delayed by at most 25 s
3. no stretch without a saved result longer than 25 s
4. at least half of its due times in the window saved: 10 of 20, 4 of 7
5. from second 25 on, at most one due time without a saved result, counting those that can end by second 39
6. every skip has a reason
7. the 10 s job is saved, and no healthy schedule is suspended or given up

**Calculated from made-up timelines**, everything else on time:

| Timeline | New |
|---|---|
| 0.2 s job held back for 24 s, then 4 s per run: 4 of 20 saved. Found by `architect-review`, passed an earlier version | FAIL |
| 2 s job runs at 24 s and 32 s only. Found by `architect-audit`, passed an earlier version | FAIL |
| 0.2 s job skips every second due time | FAIL |
| One due time missed, 19 of 20 saved, a gap of 4.01 s. Found by `architect-review`, failed an earlier version | pass |
| 2 s job skips every second due time: 4 of 7 saved | **pass**, a known gap |

**Measured**

| Protection | Rule | 0.2 s job, every 2 s: saved, longest gap | 2 s job, every 6 s: saved, skipped, first result | 10 s job: saved after | Old | New |
|---|---|---|---|---|---|---|
| No crashing command | latest | 20/20, 2 s | 7/7, 0, 2 s | 10 s | pass | pass |
| None | latest, all | 20/20, 3 s | **0/7** | **never** | FAIL | **FAIL** |
| None, restarted by Docker's policy | latest | 11/20, 14 s | **0/7** | **never** | FAIL | **FAIL** |
| Give up after 3 | latest | 20/20, 3 s | 6/7, one given up | **given up** | FAIL | **FAIL** |
| Growing delay | latest | 20/20, 3 s | **0/7** | **never** | FAIL | **FAIL** |
| Queue | latest | 20/20, 3 s | 5/7, 2, 20 s | 18 s | FAIL | pass |
| Queue | all | 20/20, 3 s | 7/7, 0, 20 s | 18 s | pass | pass |
| Isolation, then suspension | latest | 14/20, 16 s | 5/7, 2, 20 s | 18 s | FAIL | pass |
| Isolation, then suspension | all | 20/20, 17 s | 7/7, 0, 19 s | 17 s | pass | pass |
| Isolation that ends once the culprit is found, culprit tried first | latest | 19/20, 5 s | 7/7, 0, 9 s | 17 s | pass | pass |
| The same, culprit tried last | latest | 14/20, 16 s | 5/7, 2, 18 s | 16 s | FAIL | pass |
| Queue or isolation, restarted by Docker's policy | latest | 20/20 or 13/20 | 5/7, 2, 20 s | 18 s | FAIL | pass |
| **Deliberately bad:** waits four periods after each result, then takes the latest due time, no crashes | latest | 5/20, 8 s | 2/7, 3, 2 s | 10 s | FAIL | **FAIL** |

A crashing command due every 3 s gives the same verdicts. With *three* crashing commands, isolation passes and the queue fails: 3 of 7 for the 2 s job.

**How much depends on the 25 s?** One crashing command, rule *latest*, ten runs. The first result of the 2 s job, in seconds after the first due time:

| Run | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Queue | 18.9 | 19.4 | 19.4 | 19.8 | 20.5 | 20.7 | 20.5 | 20.3 | 21.6 | 21.7 |
| Isolation | 18.2 | 18.6 | 18.8 | 19.5 | 19.7 | 20.1 | 19.6 | 19.5 | 21.0 | 21.1 |

The new criterion, with a different bound in place of 25 s:

| Bound | Queue passes | Isolation passes |
|---|---|---|
| 20 s | 4 of 10 | 7 of 10 |
| 25 s | 10 of 10 | 10 of 10 |
| 30 s | 10 of 10 | 10 of 10 |

- At 20 s the outcome varied between runs. We did not establish why.
- The first result came after about 19 to 22 s in the queue. In the slowest case that leaves only 3 s of margin below 25 s. **This is a known weakness of the provisional criterion.**
- The queue saved 5 of 7 in nine runs and 4 of 7 in one, which is the minimum.
- The times in both tables are command completions, recalculated from the ledgers the commands wrote. Runs 1 to 3 used an earlier version of the script that did not record when a result was saved. An earlier version of this record said that the queue fails at 20 s. That was true only for the later runs.

## Why the queue shows 6 of 6, 4 of 6 and 5 of 7

The same 2 s job, the same crashing command and the same 40 s window were reported with three different numbers:

| | Q02 v9 | Q03 v3 | Q03 v6 |
|---|---|---|---|
| When a schedule is late | Every due time runs, even at the same time | Only the latest runs, older ones are skipped | As in Q03 v3 |
| Due times counted | The 6 from 0 to 30 s. The one at 36 s was left out, because it had less than 3 s to spare | The same 6 | All 7 in the window, 0 to 36 s |
| What counts | The command wrote that it was done | The same | The service saved the result by second 40 |
| Queue | 6 of 6 | 4 of 6 | 5 of 7 |

Two changes, measured in one run by counting it both ways:

| Queue | Counted as in Q02 | Counted as in Q03 v6 |
|---|---|---|
| Every due time runs, as in Q02 | 6 of 6 | 7 of 7 |
| Only the latest runs | 4 of 6 | 5 of 7 |

- **From 6 to 4: the rule.** The occurrence due at 0 s completes after about 20 s. The due times at 6 s and 12 s pass meanwhile and are skipped.
- **From 4 of 6 to 5 of 7: the counting.** The due time at 36 s is added and completes. The skipped ones are the same two.
- **Command completion or saved result** made no difference: both counts were equal for every healthy schedule in all 23 situations, in two runs. They can differ if the service dies between the two, so Q08 has to check both.

In the run recorded for Q02, the due time at 36 s finished at 40.2 s. It would be 6 of 7 by today's count. Q02 never counted it, so its table stays correct.

**Conclusion.** The original criterion rejects both protections from Q02 only because a delayed schedule skips due times, which Q03 wants. The revised one accepts them, and still rejects every rule under which healthy work does not complete or is given up.

**Limitations.** Delays of the protections are scaled down to 1-4 s. The time of saving is taken inside the statement that saves the result, a few milliseconds before the commit. The script reads the database of the prototype, so these verdicts are provisional: the check in Q08 must use the public history and the ledger. The bounds were set after the first measurements and are provisional. The table of protections shows one run; values vary by one or two between runs.

**Impact.** Q02-R1, and the comparison of protections in Q08. That comparison uses fresh runs and follows the method in [DESIGN.md](../../../DESIGN.md#requirements-for-later-decisions).

**Ran by:** `architect`. **Reproduced by:** `architect-audit`, all timelines and the first 20 situations with the same verdicts. **Not yet independently reproduced:** runs 9 and 10, the three situations with overlap, and the recalculation over ten runs. `architect` did these alone. Afterwards one made-up timeline was corrected to the exact times `architect-review` had given.
