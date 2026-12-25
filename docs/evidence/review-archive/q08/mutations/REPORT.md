# Q08-30 independent mutation histories

Architect-review. I expected a checker that compares counts alone to miss wrong owners, wrong attempts and wrong dates. A checker that fails indiscriminately would reject honest interruptions, harmless observations and intervals too wide for a decision. Predictions were written from criterion-v7.1.md and the eight limits in q02-r1.txt. No corrected checker inspected or run. No protection candidate. Results here are input checks and predictions only.

## Reproduce from the recorded inputs

Copy this directory outside the repository. Use Python 3.9.6 and the common lock path. The wrappers use a 30 s timeout, keep logs and remove only their own lock.
 
    LOCK=/private/tmp/claude-501/s/846267384818/scratchpad/arch/measuring.lock
    shasum -a 256 -c manifest.sha256
    python3 -B under_lock.py "$LOCK" generate.py regenerated
    diff -rq frozen regenerated
    python3 -B under_lock.py "$LOCK" audit_inputs.py regenerated
    python3 -B under_lock.py "$LOCK" verify_stream.py regenerated

No network, packages, Docker or checker are needed for these commands. The fixed seed is 8030. For a future adapter, invoke generate.py frozen --stream under the same lock and a timeout. Its JSON lines contain id, scope, expected, reason and record. Pass only record to the supplied program. First establish the unchanged positives. A rejected baseline invalidates interpretation of its derivatives. The stream compares regenerated inputs and predictions with the frozen set before emitting anything.

## Reading the predictions

The frozen directory contains 33 bases, a compact cases.jsonl with before values, a readable expected.tsv and a field and operation inventory in coverage.tsv. Remove, duplicate, insert, replace, exchange and transfer each act once on a clean copy. An exchange is one mistaken association across two attempts. A transfer changes the owner of one row. An interval represents one observed save. Repeated snapshot representations, elapsed time from two timestamps and the observer roster implied by an extra physical start are dependent views. The generator keeps these views synchronized. It never edits an input in place. The two B insertions distinguish an interrupted committed attempt with no line from an extra physical attempt with a line before the same death. Both are allowed.

| Scope | Fail | Inconclusive | Pass | Interpretation |
|---|---:|---:|---:|---|
| history | 1346 | 11 | 55 | Check the service record and required workload behavior. Includes one control that demands alternation from a nonalternating B run. Ordinary B is allowed to have one trigger. |
| collection | 0 | 167 | 22 | Check observation quality. A missing trigger, impossible client trace or missing restart interval cannot by itself establish service failure. Treat as incomplete or reject the fixture before judging. Redundant observations of one event can be collapsed. |
| contract | 50 | 0 | 11 | Auxiliary public record consistency, including opaque attempt ID changes and impossible durations. These are not extra v7.1 acceptance thresholds. |

A removed ledger event means the independent file was read fully and the event is absent. Losing the observer record is different. Missing facts in the collection group call for another observation if independent evidence cannot recover them. Where the same observation is provable independently, validation upstream or recovery of the fact is acceptable. Do not count a different treatment of malformed input as a candidate defect. A clear failure takes precedence over uncertainty.

Seeded selections sample attempts across workloads and roles, including interrupted runs and later recoveries. Structural mutations cover identities, due grids and environment timestamps, acceptance, results, status, ownership, order, physical starts and ends, skips, visible backlog, holds, triggers, restart evidence, E retries and receipt. The interval probes isolate the five-second settlement rule, first start after the preceding save in F, the seventh save at 40 in C, the last-kill deadline in D and confirmation order in E. In particular, edge-A/launch-range is undecidable for launch 79.990 to 80.000 with save 84.970 to 84.998. In F-first-saved/wait-edge, the previous save can fall on either side of 43.60. A trigger exchange keeps totals constant. Mutations may break several consistency checks at once, so a failure alone does not prove the intended check caught it.

## Inputs and provenance

My earlier live archive retained verdict summaries and ledgers but lacked the HTTP histories. The original positive ledgers in previous supply real stale identities, with the source run in source.json. For lost-answer pause the earlier positive is from final7 because final71 had a read race. No reconstructed HTTP evidence was attached to any old run. I recaptured nine positives using the old archived public observer and unchanged control applications from my own final71 archive. The observer saves facts before judging and samples the ledger on both sides of the final HTTP read. These are new observations. The static fixtures include twelve positives from my forty v7.1 histories and two earlier F positives. The older later-full fixture now has explicit restart metadata and a closing interruption for its final unfinished command. Five of my earlier boundary inputs were narrowed to provably good intervals before mutation. Six more positives cover commitment, receipt and restart timing. Only the generated input format normalizes the B name, kill records and wait samples. Original data stay intact.

## All measurements

Docker 29.6.2, node:24-bookworm-slim and postgres:17-alpine. Fresh copies with an exclusive lock for each suite and a 200 s timeout. The E suite runs four isolated fixtures together on the same clock. Per service 144 MiB and 1000 tasks, database 256 MiB and 200 tasks. One CPU per container, no swap, at most 832 MiB in a suite. No concurrent suites. All seven invocations exited 0 and container and network cleanup passed. Capture order and exact seconds are in capture.log and repeat.log. Every original record, including the failing one, is retained under observations.

| Invocation | Seconds | Direct observations |
|---|---:|---|
| A | 93.25 | Four kills. First 40 s gave 20 fast, 7 medium and 1 long result. |
| B alternating | 88.76 | Seven triggers, 1 2 1 2 1 2 1. |
| C | 71.38 | Failed. The six short schedules saved 7, 7, 7, 7, 6, 6 by 40. Bounds agree. Keep as a negative control only. |
| D | 69.63 | Three kills. All steady dates saved. |
| E | 50.54 | Pause during outage and with lost answer took 0.650 and 0.446 s. Deletion took 0.667 and 0.425 s by subtraction of recorded endpoints. All confirmed. |
| C repeat | 71.71 | Same code. Seven each. Both long saved by 46.014. Use this positive. |
| F | 86.78 | Four kills on different due times. Long due 0 and 30 saved by 15.582 and 40.115. |

The C difference is real for these samples. It shows why a control needs an independent baseline check on each capture. It gives no estimate of frequency. Exact HTTP bounds stay in out.jsonl. For E, subtracting individually rounded endpoints can differ by 1 ms from the raw elapsed time. No late answer is credited inside a measurement window.

Offline runs are in runs/01 through 06. Initial generation validated 1802 distinct edits. Review removed ambiguous reassignments between identical waits, reduced repetitions and added targeted cases. Run 02 stopped on two labels describing the same missing in-flight attempt. Deduplicating identical patches with identical predictions resolved it. Run 03 generated 1662 in 2.75 s. Run 04 caught my incorrect assumption that no poll can finish after polling stops. Two E answers arrived about 10 ms later. Run 05 verified the evidence before the actual restart, leaving counting windows unchanged. Run 06 regenerated and read 1695 JSON records including all unchanged positives in 2.71 s. The initial generator and failed versions are in first/. During source inspection one JSON read mistakenly read only the first line of an indented fixture. Reading the whole file resolved it before generation.

## Limits

This is a sample of observable fields and boundaries. A change to one fact cannot independently exercise every aggregate threshold. In particular it does not isolate all A first-40 quotas and gaps, all 80 percent and consecutive-miss cutoffs, a coherent alternative multi-crash timeline, a long quiet reset, three independent culprits, or a true lost poll stream. No repeated candidate campaigns, proofs of eventual completion, week-long bounds, false-suspect frequency, preference between tied candidates, real OOM, prevention, Docker restart policy, repeated operator resumes or physical process isolation. The record has aggregated client errors and no individual send times for every retry. It cannot prove retry cadence, process identity, real kill causation or actual polling cadence from these fields. Workload settings and the 24-hour arithmetic are not service observations. The later checker has not been timed.

## Optional fresh observation

The archived inputs above are sufficient and deterministic. For a new live sample use a fresh directory outside the repository containing only capture/, collect.py, repeat.py and source.sha256. Use the same lock. Dependencies and generated artifacts must stay outside the repository. Do not replace the archived observations or reroll a failed control silently.

    WORK=$(mktemp -d /private/tmp/architect-review-q08-XXXXXXXX)
    cp -R capture "$WORK/master"
    python3 - "$WORK" <<'PY'
    import subprocess,sys,os
    w=sys.argv[1]
    name='architect-review-q08-install-'+os.path.basename(w)
    try:
        subprocess.run(['docker','run','--rm','--name',name,'--memory','256m','--memory-swap','256m','--pids-limit','100','--cpus','1','-v',w+'/master/app:/app','-w','/app','node:24-bookworm-slim','npm','ci','--ignore-scripts'],check=True,timeout=60)
    except subprocess.TimeoutExpired:
        subprocess.run(['docker','rm','-f',name],timeout=10)
        raise
    PY
    python3 -B collect.py "$WORK" "$LOCK" > capture.log
    python3 -B repeat.py "$WORK" "$LOCK" C 1 > repeat.log

After checking the archived ledgers remove only the disposable WORK directory you created. A new capture will differ in absolute timestamps, identifiers and timing. The fixed expected set always uses the saved inputs.
