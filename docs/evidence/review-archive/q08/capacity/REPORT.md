# Q08-31. Can an unprotected control reliably save seven results in C?

Independent investigation by architect-review. The question is whether two correct longest-waiting-first runs can land on opposite sides of the same fixed count. The primary unit is one complete C run. Six schedules in one run share the same machine, restarts and places. The original two runs motivated this question and are kept separate from the ten prospective repeats. No candidate and no corrected checker was consulted. No change made to the workload, approval status, order or criterion.

See [all measured counts and times](measured.md). No failures in ten additional trials. One clear failure in the original two. The saved rank order predicts all 504 short turns, including the only two missed turns. The oldest accepted priority and the recorded launch times around the 12-second due date swap order without changing the service. That is enough to reject seven as an unconditional test of the approved ordering rule.

## Evidence and counting

- Original controls in original/ come from architect-review-q08-mutations/observations. C and C-repeat1 contain the first failure and its unchanged repeat. A, B, D and F have the complete HTTP intervals, command ledgers and durable history. B is the alternating control. Earlier summaries without HTTP data cannot time a save.
- Ten additional C executions use the same observer, unprotected service, PostgreSQL and runner from the same archive. source.sha256 covers the observer, specification, application and dependency manifests. The runner verifies each fresh copy. No retries selected by outcome.
- The history gives the recorded start used for priority. S and E are independent lines written by the command. A short success is counted once per distinct occurrence, cross-checked by key, due time, successful end, positive HTTP observation and persistence through the final restart. The end line alone cannot date a save.
- A save is between the send of the last successful query without it and receipt of the first reply with it. The command must also have ended. The final/sevenths.tsv columns preserve both raw bounds and the stricter lower bound. The next acceptance is an independent ordering check. A table of first positive reply times gives conservative upper bounds, never exact commit times.
- Scheduled kill times are 5, 10, …, 35 seconds. The Docker timestamp is when kill returned. The recorded readiness timestamp is when an HTTP reply was observed, so the first command can precede it. The physical instant of a signal is unknown. Both sides of the count boundary are checked. The first 40 seconds govern the short counts, the trial continues through 62, and both long occurrences due at zero must have saved results by 59.
- final/counts.tsv lists six short counts and six seventh-result upper bounds in numeric schedule order. final/order.tsv lists the launches around each kill. final/timeline.tsv includes every due acceptance, launch decision, physical start and end, observation interval, kill and readiness reply. final/priority.tsv reconstructs eligibility per restart from the public history. These analyses inspect no service internals. The archived source establishes what the timestamp means.

## Where the two originals diverge

Q07, Places in DESIGN.md, gives interrupted work the start of the interrupted attempt. Newly accepted work waits from the later of its due time and the prior end. In the archived application these are the begun, due and ended times (capture/app/service.mjs lines 224 to 233). The timestamp of acceptance and the ledger line have different purposes.

1. Both controls launch both long commands before the first kill. After the 5 and 10 second kills all six short commands finish once per round. The last pair after 10 determines the next order.
2. Original failure. Short 5 and 6 end at 11.976 and 11.978. Both longs restart at 11.989. Short 6 and 5 accept due 12 at 12.041 and 12.042. Their rank is 12.000. After the kill at 15 (Docker returned 15.251), 1 and 3 start at 15.416, 2 and 4 at 15.939. Both older long recoveries take the places at 16.476, ahead of 5 and 6 by 11 ms of seniority. Both are killed again. Short 5 and 6 keep due 12, start at 20.450, and also run after 25, 30 and 35. The seventh physical launches are 45.991 and 45.992, after the longs exit. Both lines E say 46.496. The first successful HTTP replies arrive at 46.561960 and 46.564039.
3. Original repeat. The corresponding last pair is 3 and 4. They end at 11.981 and 11.982. Due 12 is accepted at 12.001, both longs also begin at 12.001. The short pair is older by 1 ms. After the kill at 15 (Docker returned 15.256), 1 and 6 start at 15.433, 2 and 5 at 15.951, 3 and 4 at 16.477, then both longs at 17.001. All six have seven by 37.016886.
4. No ambiguous save straddles second 40 in either original. The result does not depend on reconstructing a millisecond order between the Docker and service clocks. Both priority inputs are saved by the same application clock.

## Calculated limits and assumptions

With two always eligible long schedules and no place shortage other than the two places in use, each short schedule gets at most one completion in any interval between kills. A second turn would rank from at least its previous end, after both long ranks at the beginning of that interval. Each long either outranks that second turn or is occupying one place for the rest of the interval. Its nine seconds exceed the five seconds available. With both long commands first, as recorded, there are only seven remaining intervals to 40. The ceiling of seven is attained.

There is no general positive lower bound from the order. For example, at 4.7 seconds from each kill to dispatch, only 0.3 seconds remain in each five-second interval. Each short needs 0.5 seconds. Both long commands can still finish by 49.230 after the last kill. Every restart can answer inside the 15-second allowance. This is a calculated counterexample about the order, not an acceptable C score and not the measured speed. If also freeing the initial tie, eight is possible in eight intervals. A separate arithmetic example has all work first dispatched at 2.050, the short pairs first and both longs at 3.610, behind all short ranks before restart. The archived controls consistently give the initial tie to the long commands.

A narrower result applies with prompt service. bounds.py checks the following conditions on the observations. They are analysis assumptions, not additional thresholds proposed for acceptance.

- At each restart all six short dates are already accepted. Both longs are eligible, two places suffice for everyone ahead of the later long to finish before the next kill, and all short turns that start save in that round. Each new acceptance is less than half a second after the end and before the third second of the round. Both longs start in every round. The latest long start follows all short ends. Unequal long ranks matter. A short ahead of only one long can still use the other place.
- A short that misses a round retains its existing rank. It goes before the new long starts on the following restart. A just-completed short can fall behind both only if a new due time is reached between the later long start (inclusive for a tie) and its next acceptance. At most two short schedules can do that at one boundary. They would have to have ended within less than 0.5 seconds before that boundary, one per place.
- After kills at 5 and 20 the next grid point is one second away. All six were ahead of at least one long, so the later long cannot start by that grid point. After 15 and 30 the next grid point is three seconds away, too late. Thus only 12 and 27 can change the order at the next kill. The last round at 35 has no later kill inside the count.
- Any short losing its turn after 15 has rank 12. It goes in the first pair after 20. That pair finishes before the others, whose ends are later than 21. So it ranks ahead again after 25 and obtains its next acceptance before 27. It cannot lose twice. Consequently six to seven per short schedule under these conditions, with both extremes witnessed. This is conditional on timing, not a guarantee from Q07.
- The paired examples in bounds.py change only the timing assumptions in arithmetic. A 520 ms separation between launches includes a 500 ms command. At 10.420, 10.940, 11.460 the three pairs begin. The last ends at 11.960. Both long starts are at 11.980. A save and acceptance lag of 10 ms gives the last pair due 9, while 60 ms gives it due 12. The latter loses the next turn legitimately. Crossing at 27 as well can affect a different pair. No application is run by this calculation.

## Other fixed numbers

margins.py reads the original A, B, D and F records. margins.txt gives per-schedule details. It uses the first positive HTTP reply to bound delays, the earlier of the launch bounds for the five-second save check, and the later bound for a wait. Restart exclusions are the recorded outages. For D the nominal 9-second reference is slightly stricter than using the later Docker return. For F the preceding completion is bounded below by the last absence and by the command end. The 25-second floor and the cap both apply. No statistic here is a universal bound.

| Control | Minimum healthy deadline spare, s | Steady fast saved / required | Medium | Last counted result spare to close, s | Tightest culprit wait spare, s | Post-repair save spare, s |
|---|---:|---:|---:|---:|---:|---:|
| A | 10.422 | 17/14 | 5/4 | 1.641 | 1.555 | 2.894 |
| B alternating | 22.486 | 17/14 | 6/5 | 0.860 | 1.604 | 2.872 |
| D | 14.460 | 17/17 | 5/5 | 1.712 | n/a | n/a |
| F | 13.437 | 17/14 | 5/4 | 1.687 | 2.982 | 3.364 |

All counted long dates saved too. No consecutive losses. The fifth B medium result had 6.943 seconds left. D tolerates no missed steady date, but there are no more disturbances after 9 and every healthy command is shorter than its period. The A first 40 seconds had 20 and 7 against 10 and 4 plus the first long. The worst recurring gap had at least 17.365 seconds to spare. A and F showed four interruptions each, B showed four and four with seven alternating triggers. All observed restart intervals were under 0.231 seconds. None of these controls saturates the two-place execution order that constrains C. One observation per other workload cannot measure a failure rate or exclude timing failures on a slower host.

## Choices for the lead engineer

| Option | What still fails | What it misses or costs |
|---|---|---|
| Leave seven as a hard threshold | Any loss of one of seven possible turns, including starvation | It also rejects the original legitimate order. Rerunning clear failures until green would break the agreed repetition rule. |
| Lower the floor to six for everyone | Started work first, persistent starvation and any second lost turn | A single preventable lost turn can pass. |
| Keep seven as target, allow one documented deferral per short | Reject any count below six. At six, require public evidence of one round lost to two older eligible long recoveries, then progress on the next available turn. No waiver for artificial holds or losing to younger work. | A narrow exception needs eligibility evidence. Missing evidence cannot justify it. An equal recorded time can leave the true order unresolved. Slow hosts may still fail. |
| Extend the counting window past the long completions | A persistent stall, and a sufficiently large shortfall such as zero in the first 40 and too few catch-up turns | Web-visible recovery after the last kill can conceal poor progress during contention. The original 40 s comparison is lost. |
| Change the phase or period | A fixed started-work-first control can still starve the short jobs | Moves a timing boundary, changes the approved workload and needs new controls. |

I favor the narrow exception. Require seven unless the missed turn is directly explained by the saved ranks and occupied places. Retain the 40-second window, individual counts, both long results, existing independent rules and every trial. A tie is not affirmative proof that both long ranks were older. The weakness is the extra evidence needed near a tie. This is a proposed criterion change for explicit approval. It was not applied to any verdict.

## Reproduction

Python 3.9.6 and Docker 29.6.2 on the shared machine. The old service and observer are copied byte for byte. All times are relative to the observer's common anchor. From a fresh copy of this directory outside the repository, reproduce analysis only with the following commands. Use fresh output paths. No dependencies beyond Python are needed for analysis.

    LOCK=/private/tmp/claude-501/s/846267384818/scratchpad/arch/measuring.lock
    shasum -a 256 -c manifest.sha256
    python3 -B under_lock.py "$LOCK" analyse_c.py regenerated
    diff -rq final regenerated
    python3 -B bounds.py
    python3 -B margins.py

The two latter commands only perform arithmetic on already saved observations. To repeat live, copy capture/, source.sha256, repeat.py, run.sh, original/, under_lock.py, analyse_c.py, bounds.py and margins.py to a new directory outside the repository. Run from there. Do not combine observations from different series under identical trial numbers.

    WORK=$(mktemp -d /private/tmp/architect-review-q08-XXXXXXXX)
    sh run.sh "$WORK" "$LOCK" > live.log 2>&1
    python3 -B under_lock.py "$LOCK" analyse_c.py final
    python3 -B bounds.py > bounds.txt
    python3 -B margins.py > margins.txt

Check all runs including errors. Timing assumptions are assertions for the archived sample, not filters for new data. If they fail, retain the data and inspect the difference. The wrapper releases the lock on exit, including failure and timeout, checks cleanup and leaves the lock free between runs. Remove only your own disposable WORK directory once you have verified the copied ledgers. The permanent evidence contains no installed packages. Docker limits were one CPU per container, 144 MiB and 1,000 tasks on the application, 256 MiB and 200 tasks on PostgreSQL, no swap. Application node:24-bookworm-slim, database postgres:17-alpine. Each trial has a 200 s outer timeout. The dependency install uses a separate bounded container with a 60 s timeout.

## Run log and limitations

The release and reacquisition of measuring.lock are separate on each execution. live.log records start times, unique prefixes, durations and exit status. The wrappers compare hashes before acquiring the lock, verify the containers and network are gone before release and wait between runs. The observer waits for the post-restart history using a stable ledger interval. Code and data are outside the repository. No attempts were made to read the corrected checker or run candidate mechanisms.

The first intermediate reconstruction (runs/01.txt) included both originals and the first three new records. All 210 priority comparisons agreed. The first arithmetic version (versions/bounds-01.py, bounds-interim.txt) wrongly asserted that the slow-restart example had to save before a kill at 40. There is no kill at 40. It stopped on that assertion. The corrected version allows completion after 40 in the final interval while excluding that completion from the count. It checked the original pair with the first five additions and then the first eight additions. See bounds-interim2.txt and bounds-eight.txt. This affected no live runs, thresholds or observers.

The full reconstruction is in runs/02.txt. The final arithmetic checks in bounds.txt use all twelve traces. All ten additional runs exited zero with empty stderr and cleanup confirmed. Original and additional observations were never merged within a run. Run seven shows why a long start before the 12-second boundary is not enough to lose priority. Its longs began at 11.991, but the last short pair had accepted due 9 at 11.992. Their ranks remained their prior ends at 11.973 and 11.976.

The comparison of the other fixed limits is arithmetic on archived observations. In particular, B's positive control demonstrates feasibility only for its prescribed timetable. We cannot extrapolate these margins to ordinary two-culprit recovery. The saved rank times do not reveal why a decision reached a particular side of a millisecond boundary, or the exact duration of any unobserved database or host delay. No causal claim about such implementation details is needed.
