# Q08 step 1 — feasibility and a real crash after Q07

Original research by architect-review. One Docker trial and synthetic calculations. Independent reproduction pending. No protection candidate was implemented or evaluated. Files below are in `architect-review-q08-lab/`.

## Questions and design

Can a useful parallel report interrupt the scheduler and a healthy command despite Q07? Can a service hide abandonment in a short observation? Can one short recovery deadline apply to arbitrarily long jobs?

`run.py` uses the unchanged Q07 engine, store and manifest (`q07.sha256`). `report.sh` runs 24 parallel awk membership counts on identical synthetic monthly partitions. Each reads a 160,000-user index and scans 640,000 events. Commands recur every 3 s. The neighbours take 0.2 and 2 s. No configured retries. Keep the large input through three spontaneous application exits, then replace just the index with 1,000 users and restart the application. No injected kill. The script records the ledger, Docker events and exit state, public HTTP history and actual command context.

## Reproduce outside the repository

Run from the repository root with `LAB` pointing to an external copy of the lab and `LOCK` to the shared measuring.lock path. Use preinstalled images matching the digests in `run1.jsonl`. The script acquires the lock by mkdir, exits 75 if occupied, and releases it in finally. Run serially. New output goes to the new work directory. Retain your own results before deleting it.

```sh
set -eu
W=$(mktemp -d /private/tmp/architect-review-q08-XXXXXXXX)
mkdir "$W/app"
cp docs/evidence/q07-places/app/{engine.mjs,store.mjs,package.json} "$W/app/"
cp "$LAB/package-lock.json" "$W/app/"
(cd "$W/app" && shasum -a 256 -c "$LAB/q07.sha256" && npm ci --ignore-scripts --no-audit --no-fund)
python3 -u "$LAB/run.py" "$W" "$LOCK" >"$W/result.jsonl" 2>"$W/result.err"
python3 "$LAB/inspect_run.py" "$W/result.jsonl"
python3 "$LAB/bounds.py"
```

Original preparation used npm install --offline --ignore-scripts --no-audit --no-fund in a fresh copy to generate the lock. Python 3.9.6, Docker Desktop 29.6.2 arm64, Linux 6.12.76, cgroup v2, Node 24.24.0, pg 8.23.1, PostgreSQL 17.12. Two containers, each 192 MiB with [swap disabled](https://docs.docker.com/engine/containers/resource_constraints/), app 1.5 CPUs and 4,196 tasks, database 1 CPU and 128 tasks. Total 384 MiB. Run timeout 180 s plus bounded cleanup. Unique run labels, isolated network, only app HTTP published to loopback. Synthetic data only.

## Observed

The only measurement (`run1.jsonl`, empty `run1.err`, `inspected.txt`) exited 0 after 17.76 s plus cleanup. All three application generations ended spontaneously. Each recorded [Docker oom then die](https://docs.docker.com/reference/cli/docker/system/events/), OOMKilled true, exit 137. No kill event. Node was the main child of [Docker init](https://github.com/krallin/tini#remapping-exit-codes). The report ran as UID 30000, group 20000, zero effective capabilities, NoNewPrivs 1, process limit 512. The result shows scheduler loss during a container OOM. The exact kernel victim PID was not traced.

The report and 2 s neighbour each recorded three interruptions then success on their original UTC due time and key. The latter skipped two subsequent due times. The short neighbour had two saves before the third exit and four by the final observation. All three original successes were visible within 3.06 s of the post-repair restart request. Each of 24 counts was 4,000. This is one incident with repeated exposure, not three independent trials. Machine, workload, memory pressure and choice of victim can differ. No estimate of prevalence. The HTTP sample after repair tests progress, not v3 durability after an additional restart.

## Calculated

`bounds.py` takes fixed launch histories, without a dispatch algorithm for the culprits. It uses the archived identity in `run1.jsonl` for synthetic negative controls. Times after the injected fault ends are invented. Launch and save each cost 50 ms, restart 1 s, places are available in A/B/D. The calculation tests compatibility of timing and counts **if deferral is expressly permitted**. The first calculation (`bounds-1.py`, `calculation-1.txt`) rejected an impossible start at 4.25 during recovery until 4.60. The correction uses 4.65. `calculation-2.txt` passed. The C example uses paired launches and 0.6 s per pair after each restart. It checks the seven-result and long completion times only. These are witnesses, not an online implementation, measurement, or proof of all safety properties.

In the synthetic extension, an open occurrence postponed forever, a late launch, a new key and a substitution all fail. An invisible repair immediately after a crash is indistinguishable from continued failure until the next physical start. A universal next-start bound of 25 s after each crash therefore implies at most 26 s between crashes for a persistent 1 s fault with spare capacity. That cannot accommodate a 3 h command. The proposed short bound applies only to the specified workload.

## Q08 v5 correction

The corrected inspect_run.py accepts one or more Docker OOM events between each start and die. It rejects kill or stop events and missing evidence. Run `python3 check_inspection.py` in the lab for offline checks using the existing run and modified copies in temporary files. One run, exit 0. The archived trace and four multiple-event cases passed. Thirteen negative cases failed as intended. All outputs are in check_inspection.txt. There was no Docker rerun.

One arithmetic run of `python3 v5_clock.py`, exit 0, saved in v5_clock.txt. Assuming a 1 s outage excluded from every recovery wait, 25 s of uptime, then 1 s until the next crash means 3,200 crashes per day. The previous figures measured wall time. With 3,600 s uptime before the culprit starts, a healthy one-hour command can finish if launch and save together take less than a second and its configured timeout is longer.
