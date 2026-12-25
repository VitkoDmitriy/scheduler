# T024 Stopping in order

**Objective:** a planned stop repeats as little work as possible, and never counts as a failure of a command.

**Decisions:** [Stopping](../decisions/q08-2-stopping-and-outages.md#stopping), [the end of the output](../decisions/q10-history-and-output.md#the-end-of-the-output-q07-r1).

**Needs:** T014, T018.

**Behavior**
1. `SIGTERM` and `SIGINT` start the stop. A further signal changes nothing.
2. At once: no acceptance, no start, also not for a start that is already saved. New changes over HTTP get 503. Those that have begun get their true answer. `/healthz` 503 with a code of its own.
3. One deadline, 8 s after the signal, by a monotonic clock. Until then commands, time limits, clean-up, end of the output and saving go on as always.
4. Nothing runs, every clean-up is confirmed and every result is saved: close connections and end with code 0.
5. **At the deadline:** end the process at once, code 0. No signal to the commands, no further saving. So no end caused by the stop can be saved as a failure.
6. The lock of T018 is kept until the process ends. It is never released earlier.
7. `stop_grace_period: 15s` in `compose.yaml`.

**Constraints**
- A blocked clean-up or a database that is away doesn't extend the deadline.
- Ownership uncertain during the stop: nothing is saved (T018), and the deadline stays.

**Acceptance criteria:** O1 to O3 in the [mandatory checks](mandatory-checks.md#stopping-outage-and-ownership), with `docker compose stop`, `restart` and `down`, so that the signal takes the real way through Docker's init. In addition:
1. Without running commands the service ends within a second.
2. A schedule with 1 retry whose command is cut off by the stop still has its retry afterwards.
3. A pause that was sent just before the signal: its answer is true.
4. After `docker compose stop`, no process of a command is left.

**Definition of Done:** as in T002.
