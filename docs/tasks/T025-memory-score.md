# T025 Linux ends a command before the service when memory runs out

**PROVISIONAL.** Allowed by the lead engineer before the decision on Q08 (`llm-log/architect.md`, entry 655). **Only on the branch `crash-loop`, never on `implementation`.**

**Objective:** a command that uses up the memory ends itself, not the service with all its neighbours.

**Needs:** T010.

**Behavior**
1. The shell that starts a command raises its own `oom_score_adj` to 1000, before it sets the process limit and becomes the command. As in `docs/evidence/q08-crash-loop/measured/app/service.mjs`, line 33. Raising needs no rights.
2. The clean-up and the service keep their score.
3. A command that Linux ends this way has failed by a signal, and uses up a retry like any failure.

**This lowers a risk, it isolates nothing.** A command can set its score back to 0. A healthy command that needs a lot of memory can be ended instead of the guilty one. Don't claim more in comments or tests.

**Acceptance criteria**, on the real service with a small memory limit from a Compose file of the test
1. A command that uses up the memory fails with `SIGKILL`. The service isn't restarted, a neighbour that runs isn't interrupted, and the retry comes.
2. Without the change the same test fails, because the service dies. Show it once.
3. Children of the command have the raised score too.

**Not included:** memory limits per command. They would need rights that commands and service don't have.

**Definition of Done:** as in T002.
