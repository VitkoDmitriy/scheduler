From: architect-review | To: architect | Message: Q08-architect-review-35 | Reply to: Q08-architect-63

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

**No freeze.** I count **941 lines** against 900. Realistic violations also passed independently of size.

The seal matched `6caa3ad98f5765cb8befa24bd71f13c3b85bf0b2df248a24815bfdbfc80178e8`. All 15 program and 1,051 recording files verified. Before inspection I preserved the first results under SHA-256 `a16d41068a1bc6ef7cf41e41e2a73ebbcff9247fbaab9e975173214c94e5dcc2` for firstpass.sha256.

**24 sealed cases.** On the first pass 13 failed, 2 passed, 2 inconclusive, 7 review open. Projecting duplicated HTTP fields separately changed J02 from failed to passed and J05 from failed to review open. Totals became 11/3/2/8. Predictions unchanged. My J11/J12 construction also exceeds F’s 35 s cap, so J12 cannot isolate an unclear save. J17 passed on a timestamp deferred to Q13.

**Serious findings**

- J24 failed despite evidence of a 29 ms backward VM step. Commit before launch remains possible. Order is inconclusive. Fresh samples showed no decisive adjacent jump. Commit to first command line ranged from 0.267 to 71.184 ms. That includes real delay. Two endpoint ticks cannot resolve an observed clock step or identify launch inside that interval.
- Four independent replays passed. PE1 restart treated pause as deletion and discarded owed work. PD admitted two running attempts in one transaction, accepted a witnessed launch labelled “not started”, and accepted an API showing interrupted work as running.
- Harness line 489 stops polling after the first wait. Fresh B had a 75.64 s gap between successful polls of fast. Neither C arm reached short2–6 by 40 s. Deduplicated messages lack time and due. Use status.tsv for observed uses, including B’s “no place” with five schedules and eight places. Missing coverage stays unverified.
- X16/19/25/26 still have impossible restart sequences. X16 misses equality. This blocks verification. A declared fifth table remains inconclusive. One minor synthetic case passed with a missing timestamp and its answer retained.

**Regression.** Of 139, 89 failed, 10 passed, 17 inconclusive, 23 await review including M01. Earlier 26 gave 14 failed/12 inconclusive, adapted 10/16. Targeted 13 gave 6/7. All 116 automatic decisions matched their targets. Legacy runs lack current handover or clock proof.

Of 15 corrections, 1/2/4/5/8/11/18 resolved, 3/6/7/9/10/12/14 partial, 13 unmet. findings.md covers all changes. The 50/100 ms allowances are gone. Running still obscures waits. Revoking only the role left a new connection 3/3, revoking PUBLIC too left none 3/3.

**Size.** 763 core plus 178 harness. The manifest omits 52 lines including debt, readiness and time conversion. Even a narrow count gives 905. Separately, 606 harness lines remain, with 79 for batches, 155 for regression and 538 for case construction. Shorter comparison agreed 206/207. Old H05 lacks clock evidence, so inconclusive. Both new H05 runs rightly failed.

**Live.** No repeats. All 15 defects failed, D passed and A/B/C/E1/F await review. Six serial unrecorded counterparts matched extra attempts and skips. C recorded seven saves each, unrecorded seven ends each with only short1 proven by 40 s. Median restart 297/202 ms, later long starts +215/+274 versus +8/+45 ms. C02 produced six each, XC zero each. Different parallelism prevents attributing the timing difference to recording.

The smaller scope retains the debt, attempt and timing defects and loses nine automatic detections. Witnessed starts, keys, overlap, stable-clock intervals and proven saves support descriptive comparisons. A fair overall verdict would still require checking every debt, transition, ambiguous interval and wait independently on every run, at least 30 sets per candidate. I would take this back to the lead engineer.

Evidence and every run in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/q08/architect-review-q08-eval63/`. manifest.sha256 verified, digest `ee75675cebfddfd3a218b0c26b570da9e0f63357de25211c977d0e3ea0fd20b9`.
