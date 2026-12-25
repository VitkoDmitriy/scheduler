# Q08 candidate readiness, independent reproduction of v7.1

Architect-review, Q08-architect-28. No candidate protection measured. No supplied program altered. Raw records, execution times, stdout and stderr are retained by suite. numbers.md compares the effective settings to criterion-v7.1.md. The runtime is Python 3.9.6, Docker Desktop 29.6.2 arm64, node:24-bookworm-slim and postgres:17-alpine.

## Reproduction

Use a fresh directory outside the repository. Copy source/ with source.sha256, reproduce.py, readouts.py, b_events.py, e_check.py and ledger.py. For the separate diagnostics, include supplement.py and diagnostics/{predictions.txt,predictions.sha256,new_cases.py,read.py} in the same structure. Set LOCK to the shared scratchpad/arch/measuring.lock. This wrapper waits for the lock before each invocation and gives it back after cleanup, enforcing 200 seconds per measurement. All six live suites run one after another, with only the services in the prescribed suite side by side. Every live container has one CPU, no swap, 144 MiB and 1000 tasks per service or 256 MiB and 200 tasks for PostgreSQL, at most 976 MiB together. Install dependencies once in the disposable master with a 60 second timeout.

```sh
WORK=$(mktemp -d /private/tmp/architect-review-q08-XXXXXXXX)
cp -R source "$WORK/master"
docker run --rm --name "architect-review-q08-install-$(basename "$WORK")" --memory 256m --memory-swap 256m --pids-limit 100 --cpus 1 -v "$WORK/master/app:/app" -w /app node:24-bookworm-slim npm install --ignore-scripts
python3 -B reproduce.py "$WORK" "$LOCK" | tee runlog.txt
python3 -B b_events.py > B-compare.txt
python3 -B readouts.py > all_live.txt
python3 -B e_check.py > E-compare.txt
python3 -B ledger.py > ledger.txt
python3 -B supplement.py "$WORK" "$LOCK" | tee supplemental.txt
```

The wrapper verifies a fresh copy before each run and archives all live command ledgers. Remove only the disposable copies you created. The B Docker event reader is a passive observer. It captures event time, action and exact names of the two test containers for that run. b_events.py reconstructs the active commands between each container start and kill, computes their independent deadlines from the S lines plus 1 and 1.5 seconds, then compares the earliest pending trigger to the reported sequence. It excludes the separate restart at the end. ledger.py counts distinct due times with command exit lines in the original window. Only the HTTP observer can establish saved results.

## Original inputs and results

All 41 supplied checksums matched. The 26 permanent histories also match my previous originals byte for byte. All 40 blind histories and their prediction index matched histories.sha256. source/original40.py is my format adapter. In B, culprit becomes culprit1 throughout the public identifiers and corresponding keys. The two separate records of kills and who was running become the single structured kills list, and status samples are flattened. Only B-settled asks the judge to enforce alternation. The 40 input files and their expected verdicts are unchanged.

- frozen0 ran 40 independent examples, 12 PASS, 19 FAIL and 9 INCONCLUSIVE as expected. Every ordered B trigger list matched, including the case in which the second source is repeatedly interrupted without ever triggering. The intended defects were caught.
- history1 ran check_review_histories.py judge. All 26 matched, including both prior diagnostic regressions.
- unit2 ran test_judge.py. All 75 matched.
- defects3 took 110.8 s. Unprotected failed healthy progress, postponement failed recovery, replacement lost the original occurrence, and absent persistence failed after a timely launch at 80.06. The timetable passed. Kills in order were 41, 2, 4, 4 and 4.
- B4 took 89.07 s. Unprotected failed with 52 kills by the first source and none by the second. The control passed with seven triggers alternating 1,2,1,2,1,2,1. In the latter, both ran for the first kill and each ran solo three times. All 59 physical disturbance events matched the calculated timer owners. No other timer was already due at any of them. B-compare.txt gives each time and alarm, measured in ms from the anchor. The runner's times are recorded after the kill command returns and are correspondingly later than the event times.
- C5 took 72.64 s. Default longest-waiting-first passed. Started-work-first failed, all six short jobs had zero results by 40. Seven kills each.
- D6 took 69.39 s. Unprotected passed. Automatic pause failed on a healthy long schedule. Three kills each.
- pause7 took 50.32 s. The live lost-answer pause is a discrepancy. The service confirmed in 0.457 s, the last culprit start was 4.676 before the 5.044 loss and 5.493 confirmation, and the final timer kill was at 4.49. The verdict was FAIL solely because fast due 40 had two S lines and one attempt in the sampled history. The fast ledger has starts at 40.047 and 40.774, ending at 40.976. This is consistent with interruption at the final durability restart followed by recovery. The observer reads HTTP history after restart and then reads a still-growing ledger (defects_and_measurement.py lines 385–410). It compares those reads even for work that occurs after the measurement window. The supplied output retains neither HTTP snapshots nor the timestamp of that final probed kill. It cannot prove loss of the second attempt. A correct service can acquire a second launch between the reads. Compare the same prefix and validate saved results across the restart. If ordering remains ambiguous the program cannot claim a definite failure. The pause-during-outage, delete-during-outage and delete-with-lost-answer variants passed at 0.658, 0.664 and 0.491 s. No observed culprit launch after confirmation, no timer kill of a replacement, and no rerun.
- F8 took 87.49 s. Unprotected and per-occurrence missed both long saves (15 and 10 kills). Wrong suspect missed both long deadlines, saves between 45.69–45.80 and 59.12–59.24 (4 kills). Holding every subsequent occurrence failed the first-start limit and distinct due requirement (1 kill). Timetable passed (4 kills).
- The three history suites and six live suites exited 0. Live verdicts were eight PASS and twelve FAIL. Nineteen of twenty matched predictions. All runs reported. No repeat of the disputed E result. All live ledgers were archived byte for byte. Script exit 0 does not certify the cases.

## Additional diagnostics, separate from the requested reproductions

I wrote predictions before the diagnostic run. diagnostics/new_cases.py uses the independent F generator from my earlier controls and creates additional variants of copies of my v7.1 histories. Originals are untouched. Generation and evaluation both exited 0 in one additional lock interval, with seven one-time offline records, no service. The results are in diagnostics/out.jsonl. Test program changes are needed. No criterion change is implied.

- live-old-attempt expected FAIL, got PASS. A recovery killed at 4 is displayed as running even after a subsequent success. Lines 257–269 in judge.py subtract all running attempts rather than reconciling every interrupted one with kills. One interrupted attempt elsewhere on the schedule is enough to pass the check at 575. Correlate each attempt on each side of a crash.
- no-first-reason expected FAIL, got PASS. F's first attempt due 40 was held for 34.7 seconds with no wait explanation. Lines 620–631 only look for explanations on recovery intervals over five seconds. Check observed protective waits for first starts as well as recoveries. If there was no successful observation during a wait, distinguish that from observed absence.
- launch-bracket expected INCONCLUSIVE, got PASS. A recovery launched in [79.990,80.000]. The save observation is [84.960,84.998]. It can exceed launch plus five when the launch is early in the bracket. judge.py:689–704 uses the command line alone as the launch time. Compare the save interval against both possible deadline endpoints.
- pre-cutoff-save expected PASS, got FAIL. F due 0 recovered at 2, exited at 3.5 and was saved in [7.46,7.56]. The occurrence was already settled at 60. Lines 672–695 impose a post-repair five-second limit on earlier completed work, contrary to the definition of owed in v7.1. Keep its earlier recovery-start and identity checks.
- abandoned-first expected FAIL, got PASS. The public cutoff view lists due 60 awaiting the outcome of due 0. It vanishes without explanation when due 81 is accepted. judge.py:305–322 tests coverage strictly before 60 and never reconciles visibly pending work at cutoff with the subsequent outcome. This is coverage, not a proposal to count an extra healthy result.
- later-cut expected INCONCLUSIVE, got INCONCLUSIVE. later-full expected PASS, got PASS. Both use the same F timetable. The last restart ends at 28.875 with 27 counted seconds of trouble. Recovery starts at 54.875 and saves at 56.415. Due 56 is owed at 60, eligible for another 27 s. A launch at 79 and save at 80.54 fit. Yet defects_and_measurement.py:347–378 cuts at max(68,28.875+27+10) = 68. This can make a valid service permanently unjudgeable. Terminate against actual outstanding starts and saves, recording cutoff obligations once. A missing HTTP response cannot establish settlement. Retain the original counting windows.
