# Q08-architect-45 | Independent offline review

No service, candidate, Docker run or new measurement on the shared machine. Python 3.9.6, exact enumeration, no Monte Carlo seed. Inputs and adaptations remain separate. The three instrumented services were run by architect. I replayed the recordings and constructed the two offline counterexamples. The final estimates below come from grouped.py and verifygroup.py. The other methods remain here so the selection and sensitivity are visible.

## Replay and adversarial examples

orderchecks.py calls the submitted order.py with a five-second timeout per file. Recorded outcomes are 0, 0, 58. The original HTTP report flagged two early admissions. The time samples called end-to-save are command E to the attempt trigger. Across 58, 16 and 58 successes the median extra interval before even the occurrence trigger was 1.19, 1.31 and 0.96 ms. There is still no upper bound on the rest of the commit. Extra inserts, JSON, WAL and longer lock holding may move a poll. Comparing one run to many different historical ones cannot isolate that effect. The instrumented correct run is the pair +197/+253 in the 35, including the largest first offset.

- duplicate-launch reuses the recorded first long1 start and emits another 10 ms later in the same lifetime, as a double dispatch would. Neither completes before the kill. One recorded attempt matches both S lines under the existential test in order.py. Zero errors. The proposed full check promises more. It needs one-to-one consumption by lifetime, including after the last restart.
- delayed-statement holds the occurrence insert until 48.100 after the service chose 45 under the lock at 47.850. Its actual next start is much later. I moved the trigger in sequence order and omitted the wait sample that would no longer be present. One stale-date error even though 45 was the latest when chosen. A short database stall before INSERT fits the tested transaction limit.
- A driver could send COMMIT, launch before confirmation and have the commit succeed later. The record and ledger can then look right. A rollback loses all transactional trigger rows, including for a service crash before commit. An uncertain outcome requires waiting for transactions to settle and re-reading after reacquiring the lock or quiescence. A gap in the sequence is not evidence of a missing attempt. No global ordering across schedules is implied. An insert/update trigger also misses a deletion. A single transaction with several changes must be judged at its atomic boundary. A temporal ordering of trigger calls is not itself a visibility order.
- At 39.900 a trigger can precede a 40.100 commit. Calling that result saved in the first 40 s is wrong even with a 50 ms exclusion. A save witnessed at 39.990 without contrary evidence can be decisive despite that exclusion. Apply uncertainty only to a verdict-changing interval. Use the last applicable trigger, observed process end and last confirmed absence as lower bounds, the first independent successful read as an upper bound, and account for clock alignment. A final read alone does not give a 110 ms interval. Sample actual joint HTTP state at changes and cutoff to expose contradictions even if the service eventually stores the correct rows.

PostgreSQL 17 primary references for these conclusions are [trigger behavior](https://www.postgresql.org/docs/17/trigger-definition.html), [row locks](https://www.postgresql.org/docs/17/explicit-locking.html), [sequence gaps](https://www.postgresql.org/docs/17/functions-sequence.html) and [clock_timestamp](https://www.postgresql.org/docs/17/functions-datetime.html). The approved lock and release order is in DESIGN.md, “When a COMMIT is in doubt”.

## Workload C data, model and assumptions

I extracted only unprotected C evidence, deduplicated the eight ledgers exactly as c-moments.py does, and compared every pair and all six counts against c-moments.txt. All 35 matched. The observer captured full public histories for 33. Two legacy files supplied ledger times alone. sample.json includes the normalized data and no hidden scheduler state. The ledger E counts agreed with positive reads by 40 for all dates so counted in the full traces. Replaying priorities in 198 full transitions reproduced exactly 196 with no loss and two with a pair missed. In 396 critical observations the service noticed exit 0–4 ms after E, median 1 ms. No extra polling lag is added. The median 504 ms in fit.txt is S to observed end, not E to observed end.

Let B be 12 or 27 s and M the later long decision (begun) in that round. The time of S in the ledger is not M. For each short, use its measured actual end X and next acceptance N. Its next priority is max(X, floor(N/3 s) × 3 s). A short loses if that value is later than M. Since all X precede M for these blocks, the condition near the boundary is M < B ≤ N. Exact ties were also tested with longs first. The near miss at +9 ms is a ledger time. The service actually stamped both long decisions and the last two admissions at 27.006. A common shift cannot put a boundary strictly between equal timestamps. The first loss in that run has M=11.991 and N=12.042.

checkrank.py verifies the quick timing assumptions for the other rounds. Missed short jobs rank first after the intervening lost turn. At 20 they run in the first pair and their next priorities remain ahead of every later pair at 25. Only the last pair can lose at 27. Accordingly under these measured bounds the same job cannot lose twice. That gives zero individual rejections throughout this sensitivity grid. The argument does not cover a slower environment, changing the cadence of every command independently or other loss moments. All calculations shift post-restart activity in each round together, including the first launch, by a constant number of milliseconds against unchanged due dates and kill targets. They do not add a delay at each successive fork. This is a phase sensitivity analysis, not a claim that changing code produces that shift unchanged.

## Calibration before sensitivity

The first model, fit.py and model.py, spliced the measured joint first-start offsets with complete service-time blocks. It retained common effects, but underestimated the left tail at 12 (6.9% early versus 14.3%). Its paired model reproduced correlation 0.451, its conditionally independent timing blocks 0.269. Those estimates are sensitivity checks, not my final rates. It estimated 0.042% today, 0.367% at −50 ms, 0.596% there if every exact tie favors the longs. See fit.txt, calibration.txt, model.txt and stress.txt.

The anchored model holds the entire joint empirical distribution of later long S times fixed. Medians +54/+58 ms, SD 49/174 ms, correlation 0.438, including all three late second rounds. Reproduction of that distribution is by construction, not independent validation. The unstratified version in anchored.txt can move the acceptance pattern of a serial round into a simultaneous round. That overstates the support for a late next admission in a paired round. Its 0.580% at −75 ms is not the preferred estimate.

The final grouped version distinguishes three runs in which the 27 s long starts were over a second apart and the later long was more than 500 ms late. They cannot lose that second turn on this grid. In the other 32 runs each pair was separated by at most 2 ms. Among them 31 have full data. Taking all 35 as timing anchors, recombine the measured offsets of the entire short group and long decisions from a donor round, relative to its later S. This preserves the command group, end recognition and the actual interval from dispatch to readmission. One cannot estimate the joint tail reliably with only one large second gap in those 31. The main calculation takes separate donors for the two rounds conditional on the paired anchor. It assumes the residual wave shape can be reused at another nearby phase. This assumption is unverified. The two extra methods preserve the same donor in both rounds, or align the most damaging residuals while preserving marginal frequencies. The latter is a stress test, not a confidence bound.

The ordinary paired rounds have an extra admission gap over 1 ms in 10/31 first and 1/31 second rounds. The main model produces at least one loss in about 5% and 0.1% respectively in those rounds at baseline. Actual frequencies are 2/32 and 0/32. Baseline fit is approximate on outcomes. The two measured displacements are reproduced exactly with their own observed offsets. The paired donor model gives zero combined rejections at every shift. The fully recombined conditional rates and stress case follow, in percent. A negative shift means faster. The denominator 35 × 31² is the weight of a finite sum, never a claim of that many independent runs.

| Shift ms | Minimum | Combined | Longs win ties | Align largest losses |
|---:|---:|---:|---:|---:|
|−100|0|0.152|0.152|0.553|
|−75|0|0.333|0.345|1.014|
|−50|0|0.119|0.119|0.369|
|−25|0|0.089|0.089|0.276|
|0|0|0.030|0.030|0.092|
|+25, +50, +75, +100|0|0|0|0|

verifygroup.py independently recomputes the priorities after moving the whole wave and checks every main rate. The 95% one-sided upper limit after zero rejections in 35 independent homogeneous runs is 8.2%. Even those assumptions are uncertain here. No general 0.5% guarantee follows. I would retain the approved rule for the present setup, recheck calibration with the chosen observer before measuring a candidate, and take a materially different timing distribution to the lead.

## Reproduction

Use Python 3.9 or later in a fresh copy. The input sample.json is sufficient for the timing calculations. The separate extraction step used extract.py ARCH_ROOT followed by prepare.py ARCH_ROOT C_MOMENTS_TXT. paths.txt marks only the six files initially containing inline record.json. prepare.py also reads sibling out.jsonl to reach 33 full histories. Run these in order.

```sh
python3 -B diagnostic.py
python3 -B fit.py
python3 -B model.py
python3 -B model.py sensitivity
python3 -B checkrank.py
python3 -B stress.py
python3 -B anchored.py
python3 -B anchored.py all
python3 -B grouped.py
python3 -B grouped.py all
python3 -B verifygroup.py
```

For the proposal replay, use an empty directory and run orderchecks.py with the run-log directory of q8log and the path to checking/order.py as its two arguments. The replay and all enumerations completed without a runtime failure. The two adverse examples, calibration shortfalls and discarded estimates above remain in the evidence. No live measurements were taken.
