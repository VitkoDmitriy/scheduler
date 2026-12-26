# History and output (Q10)

## What was proposed

- **History:** keep everything (chosen), or a number of runs or days.
- **Output:** all of it, none, or the last part of the latest runs (chosen).
- **End of the output:** save at `exit`, wait for the end without a limit, or wait for a short time (chosen).

## What we will do

**Every occurrence, attempt and skipped range stays as long as the database exists,** also after the schedule is deleted.

**For each attempt,** each as a fact of its own: kind (first, retry, recovery), start, end, duration, exit code or signal, time limit and whether it was reached, outcome and reason. Unknown stays unknown: an interrupted attempt has no end.

**Output:** the last 8 KiB of stdout and of stderr, separately, saved as raw bytes and returned as text. Bytes that are no valid UTF-8 are replaced there. They are saved in the same transaction as the result. They are kept for the latest 100 [completed](../../GLOSSARY.md) attempts of a schedule, and the transaction that adds a new one clears everything beyond.

**What the API says about the output of an attempt**

| State | Meaning | For |
|---|---|---|
| Available, and possibly **empty** | Everything was read. Empty means that the command wrote nothing | Each stream |
| **Truncated** | There was more, and only the last 8 KiB are kept | Each stream |
| **Incomplete** | The end of the stream was not seen, or reading failed. Something at the end may be missing | Each stream, also together with truncated |
| **Expired** | No longer kept, because 100 newer attempts have completed | The attempt |
| **Unavailable** | The attempt still runs, was interrupted, or never started a command | The attempt, with the reason |

**Memory is bounded.** The service reads both streams all the time and keeps only the last 8 KiB of each, so a command that writes without end neither fills the memory nor hangs. A result that can't be saved yet holds at most 16 KiB. There is at most one per schedule.

### The end of the output (Q07-R1)

A command can end before the service has read its last lines. After `exit` the service therefore waits for the end of both streams:

- **At most 100 ms for both together,** measured from `exit` with a clock that can't jump. If both have ended, it goes on immediately. There is no fixed delay. After the limit, the service looks at most twice whether something has already arrived, without waiting for it: it may itself have been held up.
- **The clean-up starts at `exit` and doesn't wait,** except for up to 100 ms after a `SIGKILL` at the time limit ([Q07](q07-running-commands.md)). It also ends the processes that still hold a stream open.
- **No transaction and no lock is open** during the wait.
- **At the limit** the service closes its side of the streams and saves what it has, marked as incomplete.
- **What is saved is fixed at that moment,** also if saving has to be repeated.
- **Output decides nothing.** An error while reading never prevents the result from being saved and has no influence on success, failure or a retry.
- The duration ends at `exit`. The next attempt of this schedule can start only after the result is saved, so up to 100 ms later than before. Other schedules don't wait.

**What it costs: a longer moment in which a finished command is repeated.** Between the end of a command and the saved result, a crash has always meant that the attempt counts as interrupted and is repeated with the same key. That is at-least-once ([Q02](q02-execution-guarantee.md)). This moment is now longer by the wait: usually a few milliseconds, at most 100. The history then shows an interrupted attempt without end or output, although the command had finished. Nothing else changes in the guarantee, the COMMIT in doubt, the clean-up or the protection from overlap.

### How much space the history needs

| One schedule | Per year |
|---|---|
| Every hour, one retry and one recovery a day | 2.8 MiB |
| Every second, each run ends before the next | **9.3 GiB** |
| Every second, but each run takes 3 seconds | 4.7 GiB |

Output added about 1.7 MiB for each schedule in total, measured with full streams that hardly compress. That is a measured size, no upper limit for the disk.

These are **calculations** from one measurement: 100,000 occurrences in PostgreSQL 17, 118 bytes for an occurrence, 199 for an attempt and 158 for a gap, with their indexes. They don't contain the write-ahead log, backups, space of old row versions until PostgreSQL reuses it, longer error messages, or what Q08 may add. The measurement was not reproduced. Our final tables will differ a little.

**When the disk is full,** PostgreSQL refuses to save. Nothing new starts then, and a known result is saved once there is space again. Nothing deletes old history automatically, so whoever runs frequent schedules has to watch the disk.

## Why

The lead engineer approved the permanent history, the limits for the output and the wait, and set its rules.

The team's analysis:

- Whoever removes old runs can no longer explain a repeat or a gap. That would weaken promise 3 of Q02.
- The last line of an error message usually explains the failure. Without the wait it was missing in 0 to 83 % of the runs, depending on timing. With it, never, and the longest wait was 7.89 ms.
- 100 attempts cover 16 occurrences that used all 5 retries.
- `architect-review` recommended to save without waiting, before the newer measurements, which it hasn't seen.

**Limitations we accept:** nothing deletes old history. The output of an interrupted attempt is lost. The 100 ms are a judgment. The experiments for this decision never reached them, the real service did under load: it then took complete output for incomplete. Two more looks after the limit make that rarer (`0192d22`). Commands should not print secrets, because the output is readable through the API.

Evidence: [end of the output](../evidence/q10-output/README.md), [growth of the history](../evidence/review-archive/q10/growth/README.md).

## How it will be checked

On the real service, with commands whose last line is known:

| Scenario | Expected |
|---|---|
| Fails with a last line on stderr, many times | The line is always there |
| 64 MiB on both streams | The last 8 KiB, truncated. The memory of the service stays bounded |
| Leaves a process that holds the streams open | Result in time, the process is gone, the last line is there |
| Something outside the clean-up holds a stream open | Saved after about 100 ms, incomplete. Success and retry unchanged |
| The service is killed during the wait | Attempt interrupted, output unavailable, a new attempt with the same key |
| 101 completed attempts | The oldest is expired, all others and the whole history are there |
