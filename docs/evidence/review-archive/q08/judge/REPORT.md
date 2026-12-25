# Q08 v6 final verification by architect-review

## Scope

I reproduced architect-audit's corrected A and E checks and wrote a separate set of synthetic public observations. The hypothesis was that a service could meet the numerical thresholds while losing identity, durability, interruption evidence or the work held by a pause. No candidate protection was evaluated. The OOM check and workloads B to D were outside this assignment.

## Reproduction

Python 3.9.6, Docker Desktop 29.6.2 arm64, node:24-bookworm-slim and postgres:17-alpine. The source directory preserves the original checker, services, dependency manifests and upstream instructions. The architect's check.sha256 matched all eight source files. I also checked package-lock.json. The installed dependencies were temporary.

Copy only source, the two checksum files and the Python scripts beside this README to a fresh directory outside the repository. Set LOCK to the shared arch/measuring.lock path. Use a 60 s timeout for installation. The wrapper makes a fresh copy and verifies checksums before each invocation. It holds the lock per invocation with a 200 s timeout. It verifies removal by project prefix. Each Docker suite runs its four services together as supplied, with each suite separate. The app containers use 170 MiB and 1,000 tasks each, the database 256 MiB and 200 tasks. Each has one CPU and no swap. The total memory limit is 936 MiB. Only the app containers have the reduced capabilities and init flags.

```sh
WORK=$(mktemp -d /private/tmp/architect-review-q08-XXXXXXXX)
cp -R source "$WORK/master"
docker run --rm --name "architect-review-q08-install-$(basename "$WORK")" --memory 256m --memory-swap 256m --pids-limit 100 --cpus 1 -v "$WORK/master/app:/app" -w /app node:24-bookworm-slim npm install --ignore-scripts
python3 reproduce.py "$WORK" "$LOCK"
python3 ledger_check.py defects1 defects2 defects3 pause4 > ledger_summary.txt
python3 offline.py "$LOCK"
```

The original invocations of test_judge.py and defects_and_measurement.py are unchanged. The unit and live suite directories keep stdout, stderr and metadata. Each Docker run also includes the command ledgers. ledger_summary.txt reports starts, additional starts and distinct successful ends for each schedule before second 60 in A and throughout the observation in E. The last column lists any off-grid dues, unexpected UTC or key, and possible late writes. A command end alone cannot prove a durable save.

## Independent challenge

I constructed the histories directly in challenge.py, without importing any test fixture. For each case it gives the unmodified public judge the HTTP history, ledger, saved-result intervals and observed events. The expected verdict and reason are declared before evaluation. The offline wrapper also takes the lock. It exits 1 if any expected verdict differs. Each JSON file records the expectation, full input and output. These are logical counterexamples, not executions of an alternative scheduler.

### Offline results

One invocation of offline.py ran between the second and third Docker suites after acquiring the lock. The process exited 1 with 13 discrepancies, no Python error. All 19 results are recorded individually in challenge.txt and histories/. Five expected passes, 13 expected failures and one expected inconclusive case were set in advance.

- All five valid histories passed. They cover exactly 25 counted seconds, completion across the repair boundary, a sequence of four restarts, retaining an interrupted occurrence on pause, and a deletion correctly reporting unknown.
- One of 13 negative cases failed as intended. Waiting 26 counted seconds after the first restart is caught even with a later timely recovery.
- Twelve received false passes. The table below groups the examples. The last two are about the quality of the measurement, including whether the planned disturbance happened.
- One ambiguous launch was rejected outright. The start was saved at 26.49 s and the line written at 26.53 s. The time limit was 26.50 s. A launch on either side fits those observations. The judge should return inconclusive when that ambiguity determines the verdict. The first launch was in time in all five valid histories.

| False pass | Observable violation |
|---|---|
| changed-recovery-identity | The final recovery changes the due time, UTC variable and key together by 1 ms. It still rounds to the original second. |
| lost-interruptions | Four starts cut short by four kills leave just one interrupted attempt in history. |
| failed-fast | The service marks the healthy command due at 58 as failed despite its zero exit. It still meets the aggregate count. |
| vanished-success | A success visible before restart becomes a skip afterwards. The total still passes. |
| impossible-gap | The schedule runs again under the same identity after supposedly being deleted. |
| stale-awaiting | Due 57 is still waiting behind a completed occurrence while 63 is already running. |
| two-open | Two occurrences of one schedule are open simultaneously. |
| pause-drops-owed | Pause permanently closes the interrupted occurrence. |
| deleted-not-started | Delete reports not started after a known start followed by interruption. |
| collateral-pause | Deleting one schedule also pauses a healthy schedule. |
| no-start | Long due 30 has an end with no preceding start in a ledger the command always writes in order. |
| ordinary-error-instead-of-lost | The lost-response test passes with a 503 and no evidence of a post-commit disconnect. |

### Scope of correction

These histories change the synthetic verdicts. Existing rules for keys, visibility, durability and suspension already require these checks. Compare exact due timestamps with the anchor and recurrence, bind attempts to ledger events and restarts, verify every previously observed success survives, and check conflicting due statuses and the state of accepted work after confirmation. Inspect the recorded evidence for the intended client fault. Carry the saved-start to first-line interval into timing verdicts. Before testing candidates, retain public snapshots of holds and their reasons, since the final snapshot alone cannot show what users saw during the wait. Keep the runner status consistent with its Boolean on a Docker error. The controls output verdict summaries rather than full HTTP traces, so fields omitted from the summaries cannot be independently replayed from these runs.

## Reproductions and discrepancies

All suite invocations used fresh copies and the measuring lock. The assignment required the unit run under the lock as well. The independent offline challenge used its own lock interval between defects2 and defects3. It is recorded separately above. No candidate runs or repeated attempts were discarded.

| Command | Duration in seconds | Outcome |
|---|---:|---|
| test_judge.py | 0.08 | 22/22 passed |
| defects 1 | 93.80 | FAIL, FAIL, FAIL, PASS |
| defects 2 | 93.73 | FAIL, FAIL, FAIL, PASS |
| defects 3 | 94.00 | FAIL, FAIL, FAIL, PASS |

In each defects run the order was unprotected (42 kills, medium 0/5, long missed its deadline, 12 healthy failures), postpone (2 kills, missing repeated attempt), replace (4 kills, original and two replacements due at 21 and 42 failed recovery), timetable (4 kills, resumed original at 80.04 s). Timetable windows ended at 83.5, 83.4, and 83.4. These agree with the final upstream controls. Capture details are in capture_report.txt, from python3 capture_report.py after the runs.

### E and a live discrepancy

Pause4 took 50.72 s, exit 0. The raw verdicts all said PASS. No start line followed confirmation. The client had one more attempt in the first case than in the original run because of an additional disconnect. Both outage variants met the deadline. Both lost-reply variants need a corrected run to count as evidence. The earlier notes on synthetic histories apply independently.

| E variant | Tries | Confirmed in seconds | Observed seconds | Raw verdict | Review |
|---|---:|---:|---:|---|---|
| Pause during outage | 6 | 0.663 | 40.0 | PASS | pass |
| Pause, reply lost | 2 | 0.468 | 40.0 | PASS | invalid injection |
| Delete during outage | 5 | 0.660 | 40.1 | PASS | pass |
| Delete, reply lost | 2 | 0.519 | 40.1 | PASS | invalid injection |

Run python3 e_sequence.py on the preserved files to reproduce e_sequence.txt. In each lost case the last start was before the deliberate process death. The test recorded a successful confirmation from the restarted service and then a later injected kill with no command start in that process. This violates the requirement that the observer target only the process in which the culprit started. The test uses the container-local PID as the process identity and also proceeds if it had no identity before waiting. A restart can reuse that PID. Bind the timer to a service lifetime, cancel on restart, and require evidence of the intended disturbance. Rerun both lost variants. This affects the validity of the measurement, not the service's observed response latency. The evidence does not prove a failure of pause or deletion.

The A controls and E outage cases require no verdict change on this evidence. No candidate thresholds need revision. In the calculated table of v6, the initial joint launch is cut short, so the 10-minute command with the longer fixed intervals finishes on its first recovery.
