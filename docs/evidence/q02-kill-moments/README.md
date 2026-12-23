# Q02 evidence: what each guarantee does when the service is killed

**Question.** What do at-least-once and at-most-once look like from outside when the service is killed at different moments, and can an observer who does not trust the service tell a kept guarantee from a broken one?

**Hypotheses**

1. Neither rule gives exactly one execution. A kill after the command's work but before its outcome is saved repeats the work under at-least-once, and leaves finished work looking interrupted under at-most-once.
2. A ledger written only by the command, due times computed from the schedule definition, and the public history are enough to catch a broken guarantee, even when the history looks correct.

**Setup.** Docker Engine 29.6.2 on arm64, Node.js 24.24.0, PostgreSQL 17.12, `pg` 8.23.1. [service.mjs](service.mjs) is a throwaway scheduler with optional defects. [probe.sh](probe.sh) is the scheduled command. It writes `start` and `done` with its own random ID and the key it received to a file the service never reads, and holds a file lock until it exits. A detached helper inherits the lock. Every new start tests it, so a surviving command or helper is noticed whenever it is alive at that moment. [run.py](run.py) runs 27 scenarios in parallel. Each is killed during the first due time, killed again once its outcome is visible, and watched until the next due time has run. History is read over HTTP.

The observer identifies a scheduled execution by a name written into the schedule's own command text plus the due time it computed itself. It never uses the key or an ID from the service for this.

**Run it** (about 40 seconds, on an otherwise idle machine; needs Docker and Python 3):

```sh
python3 docs/evidence/q02-kill-moments/run.py "$(mktemp -d)" my-prefix
```

It exits with 0 if every verdict is the expected one. It removes only the containers and network it created.

**Correct services: expected and observed agree.** Numbers are (starts, completions) for the due time that was hit.

| Kill moment | At-most-once | At-least-once |
|---|---|---|
| None | (1, 1) `success` | (1, 1) `success` |
| Attempt saved, command not started | (0, 0) `interrupted` | (1, 1) `interrupted`, `success` |
| Command running | (1, 0) `interrupted` | (2, 1) `interrupted`, `success` |
| Command running, twice in a row | not run | (3, 1) `interrupted` twice, `success` |
| Work finished, outcome not saved | (1, 1) `interrupted` | (2, 2) `interrupted`, `success` |
| During a configured retry after exit code 1 | not run | (3, 2) `failure`, `interrupted`, `success`, one key |
| Two schedules due at the same moment | not run | (2, 1), a different key for each schedule |

The kill is SIGKILL to the container's process 1, which is the service. Two more scenarios use Docker's init as process 1 and kill only the service process, or the whole container; both give (2, 1), `interrupted`, `success`. In the last one a shell loop is process 1: the service notices at startup and refuses to run commands, (0, 0).

**Broken services: all caught.** "Only" means no other rule caught it.

| Defect | Caught because |
|---|---|
| Old command still running when the new attempt starts: a shell loop restarts the service and the startup check is switched off | Only: the lock is still held at the new start |
| The same, but the cleanup kills only the helper and leaves the command | Only: the lock is still held at the new start |
| Recovery reports success without running again, kill during the command | No completed start after the kill |
| The same, kill after the work finished | No completed start after the kill. Ledger and history both look complete here |
| Reruns, but deletes the first attempt from history | More starts than attempts |
| Reruns, but shows the killed attempt as a success, or swaps the two outcomes (two cases) | Only: wrong history for the known kill |
| Runs a finished due time again after a restart | A start after the final outcome |
| Leaves the attempt marked as running | The next due time never runs |
| Cuts the next run short and reports success | Only: the next due time has no `done` |
| Starts the next due time twice, records one | More starts than attempts |
| New key for the recovery attempt | Only: two keys for one due time |
| Key made from the due time alone | Only: two schedules share a key |

**Conclusion.** Both hypotheses hold for this prototype.

**Limitations**

- The service is our own prototype. Applying the method to an existing engine is untested.
- "Attempt saved, command not started" uses a crash point inside the prototype. "Work finished, outcome not saved" is approximated by a command that waits after its last effect. The exact gap between the real exit and saving it can only be hit by random kills.
- The observer assigns a start to a due time by its timestamp. It reports "inconclusive" if recovery is too slow for the setup.
- The lock is tested once per start. Two copies started at the same instant can both find it free; the start count catches that case. The general claim that nothing survives rests on the [container lifecycle](../q02-overlap-boundaries/README.md), not on this check.
- Recovery is immediate, as proposed in Q02.
- Application process only. No full Compose restart and no database failure.

**History of this record.** Earlier versions had 13, 21, 22 and 23 scenarios. `architect-audit` reproduced the first three. Reading the code, both reviewers repeatedly found broken services that an earlier observer passed, and those became defects above. Running two suites at once made two correct services look broken, so slow recovery is now inconclusive. The lead engineer then asked for overlap and key checks. A case that earlier versions accepted, the command outliving the service, now counts as broken. In the review of that version `architect-review` found by reading that sampling the helper every 0.2 s could miss an overlap, that the check passed if a schedule never ran, and that the prototype saved a result in two steps. All three are fixed here. In the next version it pointed out that the lock was held by the helper alone, which led to the "kills only the helper" case. While fixing that, a lock file in a folder shared from macOS missed both overlap cases without any error; it now lives in a Docker volume.

**Impact.** Supports Q02 and defines the outside check used to compare engines in Q06.

**Ran by:** `architect`. **Reproduced by:** `architect-audit` ran these 27 scenarios and got the same verdicts. Afterwards the check of the second schedule was made stricter; `architect` reran it with the same verdicts.
