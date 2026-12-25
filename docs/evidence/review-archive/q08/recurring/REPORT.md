# Q08 recurring first-attempt crashes

Original research by architect-review for Q08 step 1. No candidate protection was run. Independent reproduction belongs to architect-audit. The controls and inspector are my own. I reused the pg 8.23.1 manifests from the earlier Q08 reproduction, the Q07 restricted shell launch convention, and the Q08 ledger format with a service lifetime added.

**Question.** Can the schedule whose every recovery succeeds keep a healthy occurrence from completing? Can two schedules affected by identical crashes have different prospects when the wrong one is held? See plan.md for the predictions fixed before the runs.

## Method

Two schedules and two places, with a finite arrival stream covering seconds 0 up to but excluding 24. X is due every 3 s and sleeps for 1 s. Y is due every 12 s and sleeps for 6 s. Identical input in all three controls. The observer kills the scheduler container about 350 ms after the first start of each accepted X. It waits for exit 137 and restarts the same container. Each new service process generates a fresh lifetime ID, used in HTTP responses and command output. The observer checks the live ID, never schedules more than one kill at once, and is the sole owner of restarts.

The service is a deliberately small fixture, using PostgreSQL with serialized snapshot updates, no cron, and two independent shell commands running as UIDs 31001 and 31002. Node is PID 1 in this test. Commands use a minimal environment. They append starts and successful ends independently of HTTP. The service accepts the latest due time when the preceding occurrence ends, and makes any wait visible. Its command launch is recorded before process creation. It exposes saved facts only after the database answers. Each command has one foreground sleep. The test does not exercise timeouts, contention, Q07 helper cleanup or loss of database connectivity.

Three controls run for 37 s from the first due time, then the observer kills and restarts once more and compares public history. This final kill tests persistence and is separate from the disturbance. No control infers a suspect. The two scripted controls already know the identities and times. They are existence and failure examples, unsuitable for use as candidate mechanisms.

- **immediate** starts all first attempts and recoveries as soon as they are ready.
- **wrong** allows X first attempts at 0, 3, 12, 21 and 30 s. It deliberately holds Y after the second scheduled crash to second 60, well past its deadline.
- **witness** gives X the identical timetable and leaves Y eligible. The difference isolates the cost of a wrong hold. In both scripted controls X recoveries are immediate.

## Reproduce outside the repository

Docker Desktop on macOS, arm64, Docker 29.6.2, Python 3.9.6. Node 24 bookworm slim and PostgreSQL 17 alpine. Use the experiment source directory as the current directory. Dependencies are installed in a new temporary directory. Only an ephemeral port bound to 127.0.0.1 exposes the fixture. No database port is published. Each run creates a private network and a random database password held only for the run. Both containers have 192 MiB memory with zero swap, 256 tasks and one CPU each. The service drops all capabilities except SETUID and SETGID and sets no-new-privileges. Each command has a 64 task limit. No other services are touched.

Set LOCK to the team's shared directory name below. The wrapper acquires it anew per run, waits if necessary, enforces an 85 s timeout, removes only resources carrying its unique label and releases the lock in a finally block. Use a fresh directory even when repeating a failed run. Retain all results.

```sh
set -eu
LOCK=/private/tmp/claude-501/s/846267384818/scratchpad/arch/measuring.lock
WORK=$(mktemp -d /private/tmp/architect-review-q08-XXXXXXXX)
cp -R app "$WORK/"
cp run.py trial.py inspect_history.py bounds.py "$WORK/"
cd "$WORK"
python3 - <<'PY'
import os,uuid,subprocess as sp
sp.run(['docker','run','--rm','--name','architect-review-q08-install-'+uuid.uuid4().hex[:12],
        '--memory','256m','--memory-swap','256m','--pids-limit','100','--cpus','1',
        '-v',os.getcwd()+'/app:/app','-w','/app','node:24-bookworm-slim','npm','install','--ignore-scripts'],
        timeout=60,check=True)
PY
for mode in immediate wrong witness
do
  python3 -B run.py "$LOCK" "$mode" 1
done
python3 -B inspect_history.py immediate-1 wrong-1 witness-1 > inspect.txt
python3 -B bounds.py > bounds.txt
cat inspect.txt bounds.txt
```

Retain the three result folders and text reports, then remove your own temporary directory. The observer records public snapshots on change in events.jsonl, a start and end ledger per schedule, stdout, stderr and run metadata. No internal state queries are made by the observer or inspector. A result time below is when first observed over HTTP, an upper bound on the save time. Raw observer times use milliseconds relative to the anchor, ledger times use Unix milliseconds. On a slow machine a missed injection or overlong restart can invalidate a trace. Report that separately.

## All original runs

| Run | Wall seconds | Injected deaths | X results by 24 s / total | Y interruptions | Y results by 24 s / total | First HTTP evidence of Y successes |
|---|---:|---:|---:|---:|---:|---|
| immediate-1 | 42.31 | 8 | 8 / 8 | 8 | 0 / 2 | 27.844 and 33.859 s |
| wrong-1 | 42.85 | 5 | 4 / 5 | 2 | 0 / 0 | None at 37 s |
| witness-1 | 42.90 | 5 | 4 / 5 | 3 | 2 / 2 | 9.842 and 18.802 s |

Each live run exited 0. Every accepted X was interrupted exactly once and then completed. In both scripts, X accepted seconds 0, 3, 6, 12 and 21 and skipped 9, 15 and 18 with reasons. In immediate, Y due 0 was interrupted eight times while each X occurrence had only one interruption. After releasing no more input, the last forced crash was at 21.381 s. The held Y run in wrong left due 12 behind due 0. The healthy results, when present, were still visible after the final restart. No unexpected live result.

The original offline inspection exited 1. It demanded acceptance or a skip for every due time, including Y due 12 when Y due 0 was still open in wrong. See inspect_history_v1.py, inspect_v1.err, and inspect_v1.txt. The corrected inspector explicitly requires that Y only accepted 0, has skipped nothing, that its next due time is 12, and that 0 is open and visibly held. One run against the same three captures exited 0, see inspect.txt. A matching negative control means its expected failure was seen. It does not mean the defective service is acceptable. There was no live rerun.

## Interpretation

Applying the existing 15 s plus duration budget to Y gives deadlines of 21 and 33 s. Only the witness meets both. These controls shorten the workload to exhibit the failure and are separate from A to E. They establish finite failures and feasibility for this trace only. With the first start of every 3-minute occurrence interrupted, successful recovery before the next due time, and negligible scheduling jitter, 480 deaths per day leave no 10-minute interval. The short load used a duration to period ratio of 2 rather than 10/3. Both exceed one. The 480 figure assumes all first starts happen and is calculated, not measured.

bounds.py ran once, exit 0. With matured sources spaced 3,600 service-up seconds apart individually, two phases 1,800 s apart leave at most 1,800 s, even though 3,599 s of recovery delay fits a 3,615 s ceiling. See bounds.txt for 1, 2, 3, 4 and 6 equally spaced sources. The second calculation enumerates integer phases with 1 through 4 sources for a required quiet time of 6. It illustrates why strict slack matters.

**Conditional proof.** Let W bound the time for a pending healthy attempt to be launched, finish and save in a crash-free interval, including possible mistaken delay, residual work, dispatch and cleanup. With m recurrent sources, if each causes crashes more than mW counted seconds apart after a transient, then in any m+1 consecutive deaths one source occurs twice. The span exceeds mW, so at least one of the m gaps exceeds W. This applies repeatedly and to arbitrary phases. Few or no further crashes are easier. It is a sufficient condition on actual behavior. A ceiling on permitted delay alone supplies no such spacing. If W includes a mistaken delay equal to the ceiling, this argument cannot justify the ceiling. A candidate would have to show effective opportunities for healthy launches separately.

For a fixed set of N active schedules on P available places, take R to bound one service round including dispatch, the maximum of their configured timeouts, saving and cleanup. Assume bounded ordinary resource delays, fair work-conserving dispatch as in Q07, no repeated operator intervention, and a functioning database. If a target is continuously owed and independently needs at most F before being eligible in a quiet interval, at most N−1 other schedules may take a turn ahead of it once. Floor((N−1)/P) full rounds can delay the target while it is eligible, followed by its own round. Hence W = F + (1 + floor((N−1)/P))R. This deliberately overestimates the time for short jobs. A full-kill restart eliminates prior processes. A command with no upper bound on its cleanup or a target which cannot get resources violates the assumptions. A sufficient mature ceiling allowing these spacings is max(25 s, mW + 1 s). This example does not establish that the service can infer who caused a crash or achieve these spacings. A ceiling alone, even a large one, allows frequent crashes.

The additional scoring proposal uses the existing B+D arithmetic. Y deadlines are 21 s and 33 s. The controls show failure, failure and feasibility in that order. These numbers judge the tests only. A long-running steady-state claim also needs the calculation for arbitrary phases and repeated first attempts. The wrong control is deliberately defective. The deadline violation is observed, while indefinite starvation would require the pattern to continue.
