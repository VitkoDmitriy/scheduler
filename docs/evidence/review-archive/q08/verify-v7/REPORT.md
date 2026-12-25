# Independent verification of the corrected Q08 checks

Architect-review reproduced the supplied architect-audit A and E suite in source without modification. The 30 checksums supplied by architect matched. All 19 frozen histories were byte-identical to my earlier originals. I added the package lock checksum and verified the entire set on every fresh copy. No candidate or F implementation was run.

## Reproduction

Docker Desktop arm64 29.6.2, node:24-bookworm-slim, postgres:17-alpine and Python 3.9.6. In a fresh directory outside the repository copy source, source.sha256 and the Python files next to this document. Set LOCK to the shared arch/measuring.lock path. Install the dependencies once in the temporary master copy with a 60 s installation timeout. The wrapper takes the lock separately for each of the five runs and releases it after cleanup. It creates distinct project prefixes and enforces a 200 s timeout. The live suites each have a 256 MiB database and four 170 MiB Node containers, 936 MiB total, no swap, one CPU each, 200 database tasks and 1000 per service. The service containers have SETUID and SETGID with no-new-privileges. No other live workloads were measured simultaneously.

```sh
WORK=$(mktemp -d /private/tmp/architect-review-q08-XXXXXXXX)
cp -R source "$WORK/master"
docker run --rm --name "architect-review-q08-install-$(basename "$WORK")" --memory 256m --memory-swap 256m --pids-limit 100 --cpus 1 -v "$WORK/master/app:/app" -w /app node:24-bookworm-slim npm install --ignore-scripts
python3 reproduce.py "$WORK" "$LOCK"
python3 -B live.py > live.txt
python3 -B ledger_check.py defects2 pause3 pause4 > ledger_summary.txt
python3 -B counted.py > counted.txt
python3 -B offline.py "$LOCK"
```

Keep all run outputs and remove your own temporary working copies. The five run folders contain stdout, stderr, metadata and the command ledgers for the Docker cases. live.py compares lost-reply markers, command start times, confirmations and every injected kill. ledger_check.py checks UTC, keys and rhythm and reports start, additional start and distinct end counts from those same files. The readouts are observations of the commands, not proof of database commits. The runner still prints summaries rather than full snapshots.

## Arithmetic

One independent calculation with counted.py, exit 0, compares one source and a 1 s restart using counted uptime versus wall time, under the same launch and save assumptions. For lasting trouble, crashes at 1 and 28 span 26 seconds of uptime. The next crash falls at 56 instead of 57. In the one-week example the first save of a 3,595 s job is at 10,517.2 instead of 7,307.2 seconds. The day 1 and day 7 totals are unchanged for this example. Two independent event streams also allow crashes during downtime, for example at 1 and 1.5 with readiness only at 2. Both scripts must model a common restart if their numbers are to describe a single service.

## Original verification runs

Reproductions were sequential under measuring.lock. No changed source files were executed. All five supplied invocations exited 0 without stderr. No inconclusive live result was returned. Before-correction results remain in the sibling architect-review-q08-judge directory. Raw corrected reports are in live.txt and ledger_summary.txt.

| Run | Wall seconds | Result |
|---|---:|---|
| check_review_histories.py judge | 0.08 | 19/19 expected labels. Five valid, thirteen failures, one inconclusive |
| test_judge.py | 0.08 | 42/42 |
| defects | 93.25 | Unprotected failed with 42 kills and 12 healthy errors. Postponement failed with two kills. Replacement failed with four kills. Timetable passed with four kills |
| pause 1 | 50.97 | All passed. Pause down, pause lost, delete down, delete lost confirmed in 0.661, 0.483, 0.669 and 0.441 seconds |
| pause 2 | 50.65 | All passed in 0.661, 0.486, 0.654 and 0.434 seconds in the same order |

All eight E windows covered 40 s or more. In the four lost-reply cases the injected kills ended at 4.64, 4.52, 4.48 and 4.34 s. The four reply-loss markers appeared later at 5.054, 5.049, 5.030 and 5.016 s. There was no subsequent kill from a command timer in any of those cases. In the outage-only cases the later command started before confirmation and its timer correctly targeted that lifetime. No command wrote a new start after confirmation. The runner rechecks the Docker StartedAt value under the lock protecting Docker operations. This is direct evidence for these traces, not a proof for all interleavings.

## Five new negative histories

One run of five.py through offline.py under the measuring lock after the live runs, exit 1. The five expected FAIL outcomes all returned PASS. No Python error. Source checker and original 19 histories were unchanged. The new cases are constructed from two of my earlier valid synthetic records. To reproduce, run offline.py once in a clean copy as above. The files in five-histories contain each new record, expected outcome, reason and actual response. The controls call only the public judge on observations. They do not inspect scheduler internals.

| File stem | Defect accepted | Where to check |
|---|---|---|
| early-start | Medium due 18 launched at 17.04 with a valid key | judge.py 157–183 validates grid and key but does not compare actual time and due time |
| premature-success | A public success at 36.50 precedes the command end line at 38.04 | 212–255 checks persistence and counts, without ordering the end and first positive answer |
| swapped-outcomes | First killed attempt marked successful, surviving recovery marked interrupted | 212–241 counts rows for a due time, losing the order of attempts |
| wrong-held-occurrence | Every wait reports due 3 while only due 0 is open | 419–428 takes any reason in the interval without matching the occurrence |
| neighbour-gap-in-E | During E the unaffected schedule has no entry at all for second 22 | 257–274 checks coverage in A only |

The discrepancies concern measurement and should be addressed before candidates. None of the new cases by itself changes a reproduced live verdict. Use matching attempts and public time intervals rather than round-off comparisons near a deadline. The 19 frozen histories and supplied tests still reproduce unchanged.

## Limits of the ceiling

For fixed k sources, after transients and in a common uptime clock, a lower bound of k(T+15) on separation of actual crashes of each source gives an interval of at least T+15 among consecutive gaps. A wait ceiling does not imply that separation. With spare places a quiet interval must still cover delay to eligibility, launch, duration and saving. With T=20 one source can wait 35 counted seconds before its next one-second crash. A healthy 19-second command held 20 seconds after each crash cannot fit in those 36 seconds. The acceptance test should check opportunity to finish directly. The operator exception for a single resume leaves the long-term argument unchanged if repeated overrides are excluded. Withholding every new first launch after one completed recovery also defeats the intended recurrence workload without causing another interruption. A test of recurrence must actually observe distinct disrupted occurrences.
