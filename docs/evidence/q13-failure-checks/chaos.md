# The chaos mode, and the faults found while testing failures

**In short:** the chaos mode has found no fault in the service so far. The faults below were found earlier, by reading the code with a crash in mind and by fixed tests. The first version of the chaos mode itself was too weak, and that was found by giving it broken services.

## Runs with the correct service

Run by `developer` and `architect` on one Mac with Docker Desktop, other tests often running next to them. All runs are listed, none was repeated because of its result.

| Checker | Runs | Result |
|---|---|---|
| Draft, before `1408dd5` | 60 s, seeds 101 to 108 | 5 PASS, 3 ERROR. The program stopped the database with the wrong signal, so the outage came late or never |
| First version, `1408dd5` | 60 s, seeds 1 and 101 to 110 | PASS |
| First version, `1408dd5` | 300 s, seeds 201, 202, 203: 108 schedules, 1,452 starts | PASS |
| Corrected version, `51f2793` | 60 s, seeds 1, 101, 102, 103, 105, 110 | PASS |
| Corrected version, `51f2793` | 300 s, seeds 301, 302, 303: 154 kills, 16 outages, 103 schedules, 1,609 starts | PASS |
| With the corrected queue and the missing status, `80c5466` | 60 s, seed 1: 11 schedules, 125 starts | PASS |

`qa` ran seed 42719 twice on `1408dd5`: both PASS. The choices were the same as far as both runs got.

**What a PASS means:** the rules held for what happened in this run. It doesn't prove a guarantee. That is what the [fixed tests](../../tasks/mandatory-checks.md) are for.

## Runs with a broken service

| Built-in fault | Found |
|---|---|
| A restart opens the last successful run again | Not by the draft, which said PASS. Two rules were missing. Since then yes, seeds 2 and 12 |
| A retry after a signal is forgotten | Yes, seed 3 |
| Five of `qa`, made before it saw the program: wrong key, success without a start, repeat after a visible success, missing history, more starts than attempts | All five, each also shown by evidence of its own |

`architect-review` prepared 33 histories from the ticket, 6 correct ones and 27 that are wrong or cannot be judged, before reading the program. **The first version misjudged some of them.** It accepted, for example, a start after the last allowed retry. It could also turn a proven violation into an error, and accuse a correct service on a slow machine. All of that is corrected in `51f2793`, and a unit test fails for each new rule that is taken out. One case has only a replay: a history that can't be read no longer hides a violation of another schedule.

**Known gap:** if the service said that due times in the future are already waiting, the chaos mode would not notice.

## Faults found in the service

The most important ones that were found and corrected after the parts had been finished.

| What could happen | Found by | Correction |
|---|---|---|
| **A service that was held up could go on although another one had taken over.** It read an old answer as proof of its ownership | `architect-audit`, who also showed it on the running service. `architect-review` found a second way to the same result by reading the code | `ac2f675`, `52e2159` |
| A command could still start, and a due time be accepted, just after the signal to stop | Reviews of the code | `ac2f675` |
| **A healthy schedule could stand still.** If the database kept refusing the start of another one, that one got the free place again and again | `architect-review`, reading the code. `developer` then showed it on the service: 60 s without a run. That correction was too weak for a slow database or several refused schedules, which `architect-review` found when reading all changes together | `e722cf7`, `64ff733` |
| Each failed preparation of a command left files open, until the service would have run out of them | `architect-review`, reading the code | `81fe71b` |
| A complete output was marked as incomplete if the service was held up for more than 100 ms, in 14 of 360 tries | A failed test, examined by `developer` | `0192d22` |
| A running command could be reported as not started if closing its pipes failed | Review of the same correction | `0192d22` |
| `/metrics` counted work as waiting for a place that waited for something else, and could take 10 s | `architect-audit`, reading the code | `0fe555c` |
| `/healthz` could answer 200 although the service was already stopping | `architect-review`, reading all changes together | `bad1ca8` |

The whole path, with the wrong turns, is in the [table of tickets](../../../llm-log/commits.md#tickets).
