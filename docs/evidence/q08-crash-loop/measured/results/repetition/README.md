# Q08 R3d independent repetition, preparation only

Prepared by architect-review on 2026-12-25 UTC in response to T004-architect-04. No new R3d run started or queued. Frozen sources and installed dependencies were copied from q8final. All 13 manifest entries match. The code of check.py and the architect's results were excluded from the analysis. Sample input is solely raw data from D.r3d.1.

## Offline

Run `python3 -B prepare.py` to regenerate plan.json. The 18 batches each have three or two runs from exactly one workload, repetitions 6 to 10. The first five workloads are A, B, C, D, F. The four E variants each have their own pair of batches. `python3 -B evaluate.py sample/D.r3d.1` reads the original D test inputs without Docker. `python3 -B selftest.py` checks preparation, independently groups the command records, compares distinct completed due times to database commits, and checks the absence case.

sample-read.json is the initial offline reading. sample-final.json adds restart intervals and waiting dates and uses the observed last kill for D. Both give identical healthy figures. Counts below are inside [0,60) seconds from the due-zero anchor. Starts from the final restart and dates due at second 60 are outside.

| D | Physical starts | Distinct saved | Extra | Skips | Longest due to durable save in seconds |
|---|---:|---:|---:|---:|---|
| fast | 30 | 30 | 0 | 0 | 0.285869 to 0.337333 |
| medium | 11 | 10 | 1 | 0 | 3.748690 to 3.793096 |
| long | 5 | 2 | 3 | 0 | 24.739953 to 24.768366 |

## How to read the figures

- The source is criterion-v7.1.md, including the C combined rule, the Q02-R1 limits for the first 40 seconds of A, and section 1 of checking/method.md. No value comes from a checker verdict. The script reads the independent files alongside the database change log, its digest and flush samples, final rows and HTTP history after the last restart. The left endpoint is the later commit of attempt and occurrence success. For the upper endpoint each transaction must be visible in a snapshot and the WAL insert position at that reading must subsequently be covered by the flush position. The result needs both. Times in output are seconds relative to the anchor, delays are seconds since due.
- Each saved count gives the number certainly inside the window and the number possibly inside. The longest interval refers to fully proven saves in the window. The edge list names results requiring individual review at a boundary. Additional starts count actual S lines beyond the first per schedule and due time. Skipped dates come from expanding recorded gap ranges by the actual period and filtering by due date. Still awaiting dates are separate. C also reports its first 40 seconds. Every C count below seven needs its timing explained from the raw command order before reporting.
- A, B and F list next real starts for interrupted work, excluding measured restarts, and distinguish a start from a saved completion. The elapsed limit follows the schedule's first to latest interruption, with the 25 s floor and k times (T + 15 s) cap. A successful first attempt followed by a reset and renewed trouble is outside these short injected workloads. First starts of later occurrences count from the later of due and previous save. The settlement extension never increases healthy counts. E uses request-to-confirmation elapsed time including outages. Where the command marker follows confirmation, inspect launch evidence manually.
- This is an independent numerical reading. It cannot certify all execution guarantees or long-term availability. No automatic pass. Inspect every numerical exception, unclear observation, clock discontinuity and relevant window edge. D alone has been exercised offline. No earlier live run of another workload was consulted. The mock missing path in missing.json yields inconclusive even when a batch command would have exited normally.

## Later, only on instruction

one_batch.py expects an explicit batch name from plan.json and an explicit authorization flag. It checks the frozen files, refuses to replace raw directories or logs, and queues one harness call via turn.py alone. The bundled batch wrapper has its own locking and evaluation and is left unused. The frozen harness itself imports workload definitions. Standard output and errors of each call will be retained under logs/, recordings under live/. Record a missing record.json separately even if the other cases of the same batch complete. No automated repeat. The plan has no active scheduler.
