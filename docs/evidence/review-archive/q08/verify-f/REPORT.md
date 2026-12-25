# Q08 v7 final independent verification

Architect-review reproduced architect-audit's checking program on the exact 38 inputs in check7f.sha256. The nine independently designed F cases came from architect-review-q08-criterion7/f-histories, created before seeing this checker. All hashes matched. The adapter run_f.py reads the existing record directly. No input or checker format changed. All 92 fixture expectations and 23 live outcomes are in expected.txt, recorded before the first invocation. This verification uses only controls and histories. It does not test a candidate protection.

## Reproduction

Python 3.9.6, Docker 29.6.2, arm64, node:24-bookworm-slim, postgres:17-alpine. Copy source, source.sha256, reproduce.py, live.py and ledger_check.py into a new directory outside the repo. Set LOCK to the shared measuring.lock path under scratchpad/arch. Use a clean directory so old evidence is never overwritten. Install dependencies once on the temporary master with a 60 s timeout. For each suite the wrapper creates a new copy, checks every hash, takes the lock, applies a 200 s timeout, checks cleanup and releases the lock. All suites run sequentially. Each Docker service gets one CPU, 144 MiB, no swap and 1000 tasks. PostgreSQL has one CPU, 256 MiB, no swap and 200 tasks. Five service containers plus the database use at most 976 MiB.

```sh
WORK=$(mktemp -d /private/tmp/architect-review-q08-XXXXXXXX)
cp -R source "$WORK/master"
docker run --rm --name "architect-review-q08-install-$(basename "$WORK")" --memory 256m --memory-swap 256m --pids-limit 100 --cpus 1 -v "$WORK/master/app:/app" -w /app node:24-bookworm-slim npm install --ignore-scripts
python3 reproduce.py "$WORK" "$LOCK" | tee runlog.txt
python3 -B live.py > live.txt
python3 -B ledger_check.py defects3 pause4 F5 F6 F7 > ledger_summary.txt
```

For the two supplemental offline diagnostics, copy supplement.py and only diagnostics/{make.py,diagnose.py,expected.txt,expected.sha256} alongside the above in the same directory structure. Run the following after all suites. Archive the results and remove only your own temporary copies.

```sh
python3 -B supplement.py "$WORK" "$LOCK" | tee supplemental.txt
```

The subdirectories history0, unit1 and frozen2 store the frozen checks, unit tests and independent F histories. The directories defects3, pause4, F5, F6 and F7 contain one set of case verdicts each, the experiment's outside command records, standard error and run metadata. The live runner exports summaries, not full HTTP samples. Ledger counts cannot establish a database commit. The two extra diagnostics have their own predictions, written after inspecting the runner and before either diagnostic ran. make.py reuses my original independent F history generator in a separate directory.

## Observations

All 24 review histories matched (18 FAIL, 5 PASS, bracketed-launch INCONCLUSIVE). All 59 unit verdicts matched (43 FAIL, 12 PASS, 4 INCONCLUSIVE). All 9 F histories matched (7 FAIL, 2 PASS). The seven detected defects were counting a restart toward trouble, delaying first launch through the extension, delaying an earlier first launch, late first and late second long results, exceeding the recovery cap and exercising only one interrupted due time. The valid histories exercise trouble across occurrences and a permitted late first long save with an extended recovery.

A took 109.88 s. Unprotected missed healthy deadlines (42 kills, 12 healthy failures). Postponement failed recovery (2 kills). Replacement lost due 0 (4 kills). The timetable passed (4 kills, observed through 83.5 s). One extra unprotected kill compared to the original 41 did not change its verdict.

E took 50.17 s. All four passed. Pause during outage took 0.665 s, pause with reply lost 0.488 s, delete during outage 0.649 s and delete with reply lost 0.470 s. In the outage cases, launches at 2.316 and 2.268 preceded confirmation at 2.357 and 2.302. Their scheduled kills after confirmation applied to those same launches. In the other two cases the last timers fired at 4.47 and 4.57 before the respective loss markers at 5.056 and 5.035. No stale timer killed a replacement. No ledger start followed confirmation.

F took 87.44 s, 86.68 s and 86.91 s. Each run gave the same outcomes. Unprotected and per-occurrence recovery failed with no long results (15 and 10 kills). Choosing the most interrupted failed both long deadlines (4 kills, saved within 45.58–45.76 s and 59.04–59.30 s). Holding later first attempts failed the 25 s bound and the two-interruption requirement (1 kill). Each timetable passed (4 kills). The due 44 recovery owed at 60 actually started at 74.043, 74.015 and 74.047 respectively and completed by 75.55 on the command ledger. All 23 summaries had their expected status. All eight requested commands exited 0, as did the live and ledger summary scripts. No runs discarded. No stale kills or key, rhythm or UTC discrepancies found. See all_live.txt (readouts.py), live.txt, ledger_summary.txt and cleanup.txt.

## Two additional diagnostic cases

Both were written following inspection of the F observer, with predeclared expectations in diagnostics/expected.txt. Each was evaluated once on the unchanged judge after the scheduled runs in a single lock interval. Generation and evaluation exited 0. Both actual verdicts differed from the predictions. The two records are in diagnostics/f-histories. Neither changes a reported control verdict.

1. short-observation. A first start for due 40 is owed when the observation at 60 ends. All three interrupted dates had already recovered by 43.12. The runner at defects_and_measurement.py 305–310 can stop around 61.25, where this trace ends. The judge at 519–524 returns PASS because the first-start deadline has yet to pass. The corresponding complete frozen trace bad-first-after-window actually starts at 79.50 and gets FAIL. Continue until launch or the deadline of each obligation at 60. A truncated record cannot support a pass. Report it as inconclusive.
2. save-before-ready. The prior command ends at 43.04 but the result is durably saved between 43.82 and 43.92. Q03-R2 precludes a launch before persistence. The launch interval 78.49–78.50 is at most 34.68 s later and satisfies 35 s. Lines 517–534 use the ledger end for eligibility and give FAIL by measuring 35.45 s. Derive the earliest and latest eligibility bounds from due time and the previous save interval, allowing for any independently observed delay required for cleanup. Bracket the launch as well. If the interval straddles a limit, report uncertainty as v7 requires. This does not allow arbitrary delay before accepting to extend the clock.

These are program defects. Both can be adjudicated from external observations as specified by v7. No protection was measured.
