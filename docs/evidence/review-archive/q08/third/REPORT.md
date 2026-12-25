# Independent verification, Q08-39

Architect-review. Pinned final3, criterion v7.1, C at seven pending approval. Workload controls only. No change to the submitted checker. Python 3.9.6, Docker 29.6.2. No other reviewer designed or ran these independent probes. The supplied live recordings are preserved separately in archived/.

## Reproduce

Use a fresh directory outside the repository. Copy only source/, archived/, predictions/, original40/, original7/, boundaries/, added/, silence/, gap-cases/, final3.sha256, the top-level Python and shell files and disagreements.tsv (from final2). Exclude outputs and the previous runs/ directory. Set LOCK to the shared measurement lock path, without creating it. Inputs were copied once and only from the named submission or my earlier archive. The 48 files do not include the 32 recordings.

    (cd source && shasum -a 256 -c ../final3.sha256)
    python3 -B paired.py
    python3 -B edges.py
    python3 -B derived.py
    python3 -B quicklock.py "$LOCK" initial.py
    python3 -B quicklock.py "$LOCK" run_new.py
    python3 -B quicklock.py "$LOCK" run_new.py -edge
    python3 -B quicklock.py "$LOCK" run_new.py -derived
    shasum -a 256 forecast*.tsv paired*.gz > frozen.txt
    w=$(mktemp -d /private/tmp/architect-review-q08-XXXXXXXX)
    cp -R source "$w/master"
    w="$w" sh install.sh
    python3 -B live.py "$w" "$LOCK" > live.log 2>&1
    sh verify.sh "$w" > verified.txt

The forecast files have a digest of every canonical input. Gzip headers have generation times, so use the TSVs for comparisons across reproductions. Runs/ has the actual locked offline invocations interleaved between live suites. The program was always invoked on my own unmodified copy with no candidates. A client template had an escaping typo before setup and two exploratory data listings first assumed all records had the same keys. Those produced no verdict. The subsequent reads unwrap record and accommodate missing optional fields. Shell listings of files before the queued runs began found no outputs. No lost trials or hidden reruns.

Each Docker suite is isolated with one fresh copy and one unique prefix. Fixtures within the suite share a clock as submitted. At most 976 MiB, one CPU for each container, 1,000 service tasks, 200 database tasks, no extra swap. The wrapper bounds installation at 60 s, each suite at 200 s and offline judgments at 30 s. Check the archived copies before removing only the temporary directory created here. If reproducing later, a different measured C outcome is possible. The approved seven still applies.

## Independent predictions and outcomes

Seed 8039. The first 230 cases use full substitutions on complete eight-second slices, death-boundary replacements, repeated samples, opaque identifiers and absolute UTC shifts. I added 17 targeted text and timing cases, then seven examples derived directly from A and C recordings. Each input, expected verdict and rationale was written before the corresponding run. Generated inputs were separate from all archived facts. See decisions.tsv and new*.jsonl. The three sets have separate run summaries. Timing examples deliberately move whole events, including dependent timestamps, ledger lines, outcomes and polling intervals. The neutral controls matter as much as the broken ones.

- In 16 reserve cases, an eager planner accepts a new date while the previous physical command is still running. A-6-reserve accepts 8.000 before the previous exit at 8.099. There is no physical overlap. In 16 unsaved cases it releases the schedule on exit and saves in the background. A-6-unsaved starts the next command at 8.040 while the previous outcome is still absent at 8.620. Both errors pass. Require acceptance no earlier than the previous result, using its observed end and last absence as lower bounds. A bracket crossing an acceptance alone is not proof of a violation.
- In 16 stale cases an old queued date is accepted even though a newer date has passed. A-6-stale accepts 8 at 10.190, explains away 10 and still passes. The acceptance time and period disprove the choice. Compare with the latest date at acceptance, never at eventual launch. Counts alone cannot tell these apart.
- A fixed string search rejects “It is unknown who caused the crash” but accepts “this schedule crashed the service”. Both phrases can be returned in real status output. Check the agreed status meaning or inspect the unique messages rather than using an unqualified substring test.
- Arrival of the response is later than the state read. A wait sampled at 12.310, launched at 12.350, received at 12.430 or 12.540 triggers a failure despite the 400 ms request budget. The cutoff sample at 60.010 legitimately lists a date accepted only at 60.035. Reject staleness only if the acceptance precedes the read. Retain the request send and response times, and distinguish uncertainty from error. No tolerance alone orders concurrent events.
- The two valid A/F after cases assign fast 58 to the common interval despite no save at 60.060 and a first positive at 60.160. A real command ends at 59.920 and the database commits later. Distinguish physical finishes from saved results. Use the save interval for saved_count and delay summaries, report ambiguous counts as bounds, and keep physical S on their actual clock. The error matters even if the quota still passes.

## Earlier evidence

The submitted program now accepts all 33 unmodified positives, the 47 original items, all 24 further historical controls, 33 permanent cases and 122 program tests as expected. I agree about all eleven negative durations. My earlier ruling grouped an explicitly impossible elapsed time with an omitted field. The former contradicts Q07. Old-review.tsv keeps the initial forecast, my previous assessment and the revised one. History matches 1,412/1,412, contract 61/61, collection 188/189 when either rejection or inconclusive excludes a damaged recording. Exactly 94 invalid stimuli return FAIL instead of INCONCLUSIVE. These are not evidence against the candidate. D-last-kill/missing-durability-restart still passes, a fixture-only note since the live recorder supplies this timestamp. The live campaign is not testing an absent Docker witness.

## Independent raw checks

Replayed.jsonl contains the new verdicts from all 32 archived records. Only the initial C control changed status, from FAIL to PASS. Its short5 and short6 received wait samples at 6.534 and 6.535, then began at 6.577 and 6.578 respectively. These were first attempts. All six have seven upper bounds by 40. The remaining records include the two initial B and two initial C recordings, not just the reruns. Both B unprotected cases fail for healthy work. A missing pre-kill snapshot in the earlier B also remains a recording problem.

Manual sample by schedule from archived/A/4-timetable-A. The culprit wrote S at 0.053, 3.050, 18.008, 43.020. That is four starts, three repeats and zero saves by 60. Missed dates 3 through 60 give 20. The same key at 80.036 completes at 82.037. Polls bound the save at 81.947–82.058 and the physical end tightens the lower bound. The next key starts at 82.076. Two settlement starts, one repeat, one result and six extra skipped dates 63 through 78. A later line at 83.916 is outside the observation.

B2 on the alternating timetable has triggers 1, 2, 1, 2, 1, 2, 1. Each culprit starts four times before 75, then recovers at 76.042 and runs a new occurrence at 78.103 or 78.104. Neither recorded 79.9 start belongs in the comparison. Both E batches have durable requested states with no later culprit launches. Confirmations calculated from the endpoints span 0.449–0.668 and 0.415–0.655 s.

metrics.py independently groups by time of physical event and date, counts uncertain decisions per life, checks the saved rows against successful exits and computes actual save-time bounds separately. It checks keys and UTC timestamps against the grid, every gap against its dates, repeated launches across the cutoff, and latency endpoints from the raw polls. It compares each raw ledger against the command file, allowing only extra lines after the observation. This is an audit of figures, not a reimplementation of the verdict. A match for an exit cohort does not establish the interval in which the result became durable. Archive has 150 schedules across 32 cases, 249 phase rows, 2,365 starts and 826 additional physical starts, zero arithmetic disagreements with the exit-cohort formula. Two phase counts are uncertain by persistence time. Late file tails occurred on 46 schedules and only after the observation.

## Direct checks using copies of recordings

The combined 254 input set has 122 forecast passes and 132 forecast failures. Of these 113 and 80 respectively matched. The 52 false passes comprise 16 early reservations, 17 releases before persistence, 16 stale admissions and three explicit accusations. The nine false failures comprise four delayed HTTP receipts, two receipt/acceptance races at cutoff, and three denials of proven causation. Three accepted cases also misallocate a known late save.

Seven of the inputs change copies of genuine A or C records. The originals are still in archived/. In C-delay-125 and C-delay-215 only the time taken to deliver short6's response changed. The state was read before the same first launch, and 125 or 215 ms extra is within the 400 ms timeout. The recorder stores only receipt time. There is no previous physical attempt to recover. In A-async-False the previous date's save can be held up in the database while a mistaken service launches the next occurrence using in-memory state. Moving the next launch and acceptance after that commit gives the positive pair A-async-True. Both pass. In A-split-True a real exit at 59.939 and an absence observed by the request sent at 60.014 mean only 29 fast saves by 60, with the last one settled during extension. A-split-False has all 30 confirmed before 60. Both get the same 30/12. Moving the preceding commit alone without the dependent subsequent acceptance would have been an invalid positive. The test moves both.

## Fresh results and cleanup

All eight suites exited zero. Expected and observed labels agree for all 28 cases. A and F each failed four defective services and passed the timetable. In B, 52 triggers by the first source only and seven alternating matched Docker lifetimes and the command clocks exactly. C shorts each had seven by 40 and both long results were visible by 46.172. Started-first gave six zeroes. D passed the ordinary control and rejected automatic pause. E passed 4/4 twice, with confirmations in 0.437–0.665 s. All four calm controls passed, including three results for each C short by 40. See all-results.txt for every outcome and live.log for durations. No repeats or omitted runs.

Live had 124 schedules in 28 cases, 227 phase rows, 1,932 physical starts and 574 repeats. No arithmetic mismatches by exit cohort. Two phase counts were uncertain by persistence time. Fifty ledger files picked up later lines after the observation. Combined totals across archived and fresh runs were 274 schedule records, 476 phase comparisons, 4,297 physical starts and 1,400 repeats. The tests above expose cases these totals miss. The additional 11 cases where a duration was explicitly negative now fail correctly. All eight separate copies and the master passed their 48 checksums and ledger copies were verified before removing only my disposable working directory.
