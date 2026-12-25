# Q08 v6 independent reproduction by architect-review

The question is whether the corrected audit controls reproduce and whether their verdicts establish v6. Architect-audit wrote the suite. The source directory contains its unmodified defects and pause checker, application and dependency manifests. The saved checksums were verified before every run. The checker still labels outcomes v5_pass. I ran no candidate and did not repeat the unchanged OOM experiment.

## Procedure

On Docker Desktop arm64, Docker 29.6.2, Python 3.9.6. Use a fresh copy of this directory outside the repository, copying just source, source.sha256, reproduce.py, ledger_check.py and v6_clock.py. Set LOCK to the shared arch/measuring.lock path. Use the same image tags as the author. Run with an external timeout for dependency installation.

```sh
WORK=$(mktemp -d /private/tmp/architect-review-q08-XXXXXXXX)
cp -R source "$WORK/master"
docker run --rm --name "architect-review-q08-install-$(basename "$WORK")" --memory 256m --memory-swap 256m --pids-limit 100 --cpus 1 -v "$WORK/master/app:/app" -w /app node:24-bookworm-slim npm install --ignore-scripts
python3 reproduce.py "$WORK" "$LOCK"
python3 ledger_check.py defects1 defects2 defects3 pause4 > ledger_summary.txt
python3 v6_clock.py > v6_clock.txt
```

Each suite used a fresh directory and unique Docker prefix. The wrapper acquired the measuring lock once per suite, imposed a 200 s timeout, checked cleanup and released it. Each suite runs its four cases together as supplied. Four 170 MiB Node containers and a 256 MiB postgres:17-alpine container used 936 MiB of limits in total, no swap, one CPU each, with 1,000 tasks per app and 200 for PostgreSQL. Remove only these temporary work copies afterwards. The captured results stay here.

## Runs

Each directory holds stdout, stderr, run metadata and copies of command ledgers. The independent ledger summary lists starts, additional starts for the same due time and distinct successful command ends. A counts the first 60 s, E the observed run. A command end alone cannot establish persistence. The last column flags off-grid dues, wrong keys or UTC stamps and possible post-confirmation ledger writes. An initial read of defects1 was also made before the complete summary.

| Suite | Seconds | Unprotected | Postpone | Replace | Timetable |
|---|---:|---|---|---|---|
| defects1 | 93.64 | fail, 42 kills | fail, 2 | fail, 4 | pass, 4 |
| defects2 | 92.88 | fail, 42 kills | fail, 2 | fail, 4 | pass, 4 |
| defects3 | 92.72 | fail, 42 kills | fail, 2 | fail, 4 | pass, 4 |

In each run unprotected had 15 healthy violations including medium 0/5 and long due 0 unsaved at its deadline. There were 43 original starts against the author's 44 and 42 kills against 43. Postpone and replace never returned to due 0 after its second interruption. Replace launched due 66 in all three runs. Only run 1 had an end line for it and none showed a saved replacement at the final read. The author's run also reported a due 66 launch. Timetable returned to due 0 at 80.07, 80.02 and 80.05 s. The verdicts agree.

Pause4 took 35.99 s including setup and cleanup. Four kills per case. In order of execution, pause during outage, pause with lost reply, delete during outage and delete with lost reply passed in 0.686, 0.525, 0.691 and 0.502 s, over 5, 2, 5 and 2 tries. Both outage clients saw four missing ports. Both lost replies had a disconnect and killed_on_reply true. The durable states matched. No post-confirmation start line appeared. Timing varied from the author's runs without changing the verdicts.

All four suites exited 0, no stderr, no inconclusive verdicts and no infrastructure failure. The ledger cross-check found no rhythm, key or UTC discrepancies. All three timetable command ledgers had 30 fast, 10 medium and 2 long distinct successful ends before 60 s.

One offline calculation with the 10-minute duration substituted into my v5 arithmetic exited 0. With one second down and a further second between launch and crash, full waits give 3,200, 96, 24 and 13 crashes. Counting 50 ms each for healthy launch and save, the growing example first saves at 1,471.1 s and 24,635.1 s for 10 min and 3 h respectively. These are calculated values.

## Limits of these results

The checker reproduces the intended controls. By inspection it can miss an unexplained culprit due time after the original is closed, infer visible waiting from an open row and accept duplicate or incorrectly keyed healthy launches. It only checks kill spacing for due zero, waits up to 10 s for HTTP readiness and otherwise charges zero restart time without applying the 15 s failure rule. A is capped at 96 s before a forced restart. The five-second save check uses only the lower bound, and counts and gaps ignore timing uncertainty. E stops at 26 s instead of 40 and uses a pre-launch timestamp. The source and raw outputs are preserved for review. These are limitations of the checker. No candidate protection was tested.
