# Q10 preliminary run evidence

Architect-review, Q10-architect-01, 2026-12-25. No recommendation has been adopted. Q08 may introduce a further wait and reason, and will decide shutdown and outage policy. Neither was simulated. My original position and both experimental questions were written in position.md at 11:51:55 UTC before the runs.

## Reproduce the two experiments

The only dependencies are Python 3, Docker and the local node:24-bookworm-slim image. I used the Q07-places shell launch, rights check and kill as the schedule UID followed by checking /proc, adapted for this probe. No scheduler, database, host output file, database client or npm install. The command is real. The storage stall is a model in which no consumer takes any output during a run. All containers were fresh, isolated from the network and removed by the ID returned from create. The runner holds the shared lock during each run and releases it on exit. Docker commands have timeouts, including 55 seconds for the probe. The image ID, UTC times, limits, raw per-command observations, Docker exit state and removal receipts are in the four *-1.txt files.

Check the originals with `shasum -a 256 -c SHA256SUMS`. To reproduce separately on the shared machine from the evidence directory, use the following. The runner expects the directory depth shown, with measuring.lock three parents up. A busy lock means no trial started. On another machine point the runner at the agreed lock for that machine. Python report.py alone reads saved files.

```sh
base=/private/tmp/claude-501/s/846267384818/scratchpad/arch
mkdir -p "$base/reproduction/q10"
copy=$(mktemp -d "$base/reproduction/q10/architect-review-q10-repro.XXXXXX")
cp launch.py probe.mjs report.py "$copy"
cd "$copy"
docker image inspect node:24-bookworm-slim --format '{{.Id}}'
for m in queue4 ring4 ring32 ending; do
  rc=0
  python3 launch.py "$m" > "$m-1.txt" 2>&1 || rc=$?
  echo "exit $rc" >> "$m-1.txt"
  test "$rc" = 0 || break
done
python3 report.py
```

Node 24.24.0, Linux arm64, Docker Desktop, image ID `sha256:dae47219c5f0b6e73547db1bb45414cb7bf012464e28073cf81fbbe2261ad115`. Two CPUs, 384 MiB, no swap, 4,196 tasks (8 × 512 + 100), Docker init, read-only root filesystem, SETUID and SETGID only, no new privileges, group 20000. Checked the UID 59999 trial, command rights and per-user soft and hard process limits. The machine limits are experimental safety bounds. The approved Q07 setup supplies no per-command memory isolation.

## Experiment 1. Output faster than storage

Eight shells launched together on separate UIDs. Each wrote 4 or 32 MiB of zero bytes plus a unique 11-byte marker to each pipe, stdout then stderr. The control held every chunk in memory until all commands had exited. The other two runs retained only a circular buffer per pipe. All readers continued consuming both streams. One trial per row. All 24 commands returned 0 and the observed counts and final markers matched after the pipes closed. No OOM event reported by Docker. No failed runs or repetitions.

| Run | Total MiB plus 176 bytes | Retained payload bytes | Initial Node RSS MiB | Peak Node RSS MiB | Command missing its final marker at exit | Late stderr bytes |
|---|---:|---:|---:|---:|---|---:|
| queue4 | 64 | 67,109,040 | 45.99 | 116.87 | 0 | 16,395 |
| ring4 | 64 | 131,072 | 44.51 | 94.08 | 4 | 11 |
| ring32 | 512 | 131,072 | 46.54 | 127.59 | 5 | 11 |

Node [maxRSS](https://nodejs.org/api/process.html#processresourceusage) is in KiB. The retained column is the sum of bytes in the capture buffers, excluding temporary chunks, snapshots, allocation overhead, runtime, kernel, children and database driver. RSS includes shared pages. The separately recorded cgroup peak uses different accounting. The design bounds retained bytes by construction. It does not establish a constant RSS, guarantee progress under memory pressure or show a safe number of simultaneous unsaved results. Each additional unsaved pair can cost 16 KiB of payload even after a place is free. The control would retain another 16 MiB per additional MiB per stream. I did not deliberately exhaust memory. This test says nothing about PostgreSQL throughput.

## Experiment 2. When is output complete?

A short shell printed two final diagnostics and exited 7. Half the trials had a detached helper in a new session printing a ready marker and holding both streams open for up to eight seconds. Half simulated 32 ms of event-loop unavailability at the first stdout chunk. These groups crossed. The command waited 12 ms after setup before its final writes. Clean-up started on exit. I sampled both outputs at exit, at the next setImmediate, at clean-up confirmation and at close. The harness waited for close to observe the outcome only. The helper did not need to exit voluntarily.

| Detached helper | Busy ms | Both markers by exit | Both streams ended by exit | Both markers by close | Max close lag ms |
|---|---:|---:|---:|---:|---:|
| No | 0 | 8/8 | 8/8 | 8/8 | 0.786 |
| Yes | 0 | 8/8 | 0/8 | 8/8 | 0.810 |
| No | 32 | 8/8 | 0/8 | 8/8 | 0.997 |
| Yes | 32 | 8/8 | 0/8 | 8/8 | 0.931 |

One run with 32 commands. All expected exit codes, byte counts and final markers observed. Both intermediate samples included every final marker in these small examples. The longest clean-up confirmation took 1.057 ms after exit. Only experiment 1 exposed lost bytes at exit. Neither experiment justifies a fixed grace time. The Q07 result already shows a helper kept close from arriving within four seconds when clean-up waited for close (docs/evidence/q07-boundaries/README.md, exit and close). [Node child processes](https://nodejs.org/api/child_process.html#event-exit) can exit with streams still open and [undrained pipes](https://nodejs.org/api/child_process.html#child-process) can block writers.

## Recommendation and limits

The brief sections 2 and 6 require inspectable runs and favor a small service. Keep one attempt history, one occurrence per accepted due, and the existing skipped ranges. Read newest first, with bounded pages even for an occurrence interrupted arbitrarily many times. A cursor can use descending UTC due time and attempt number, placing a gap at its last due time. Show an accepted occurrence before it has any attempt. Serve output only on request by attempt. History survives deletion. Do not duplicate the schedule command, environment, computed delay, service uptime or a guessed cause of downtime.

* For an occurrence show due time in UTC, acceptance, key derived from ID and due, and outcome or why still owed. Per attempt show its identity, first/retry/recovery, recorded launch decision and actual launch only when established, end, monotonic elapsed duration, actual exit code or signal, outcome and known reason. Separate configured limit, whether reached, whether a kill was sent and command end. A timeout additionally requires observed life at the deadline, successful service kill and SIGKILL. Unknown is distinct from false or zero. The saved start preceding spawn cannot prove a launch. On interruption the result and duration are unknown. With this design no output was saved for it, regardless of what was printed. A known permanent launch failure has no process output. A lost commit reply is resolved per Q04 before recovery.
* Keep failures and end times even after later success. Show the planned retry number and time based on saved failures. Display current waits separately from facts about completed attempts, including pause, launch shortage, capacity, clean-up, unresolved transaction and any approved Q08 reason. Show since when known, without inventing a restart timestamp. Show due times awaiting a choice with the blocking occurrence. For skipped ranges show first, last, count or counting, rule and known circumstances, linking the later accepted due where applicable. Keep distinct pause and deletion reasons. Resume unfinished counts after restart.
* Drain bytes independently from launch. Keep up to 8 KiB of the most recent bytes per pipe. This fixed size is a judgment favoring final diagnostics, not an optimum. Begin clean-up and result saving independently on exit. My initial exact exit snapshot lost real diagnostics. Take the snapshot as late as possible when binding the result after the required lock, with no deliberate wait. Freeze that copy for idempotent retries. Discard later bytes while still consuming them. This timing is a recommendation, unmeasured. It may still lose a last write. Report independently whether older bytes were dropped and whether the end was unconfirmed or reading failed. An empty completed capture needs EOF and zero bytes. A pipe can include descendant output. Neither inter-stream ordering nor author is known. Never use output to infer success.
* Store binary bytes in PostgreSQL [bytea](https://www.postgresql.org/docs/current/datatype-binary.html). Ordinary text and [jsonb](https://www.postgresql.org/docs/current/datatype-json.html) cannot store a NUL character. Decode for display at read time with [UTF-8 replacement](https://nodejs.org/docs/latest-v24.x/api/buffer.html#buffers-and-character-encodings), including a split prefix. Keep control characters JSON-escaped. Callers should avoid printing secrets. No copy in service logs. No extra files or output queue.
* Keep run facts until the database is removed (Q02, Q04, Q05). I changed my initial preference for equally long output retention. At one full pair per second one schedule produces 1.32 GiB/day before compression. Keep only the latest 100 completed attempts' output per schedule, at most 1.5625 MiB in payload. This round number fits 16 complete six-attempt failures and costs under 2 MiB. In the result transaction, on the first successful write of that result only, clear just the 101st pair by indexed schedule and attempt order. Mark expired separately from empty or unavailable. No settings, expiry sweep or history deletion. This limits live output bytes per schedule, including a deleted one. It gives no bound on total database size, WAL, historical rows or how long secrets survive. Simpler alternative keeps each bounded tail alongside its result for the database lifetime. Reconsider that for demonstrably low volume. The 100-pair policy and database costs were not tested.
* Q06 still fits the existing attempt row and result transaction. If final diagnostics must survive any timing of exit, re-evaluate an independent, conditional output update after drain. That adds a crash window and another transaction and needs the Q06 review. Streaming partial output for interrupted attempts would be a different requirement.

Waiting for close before saving or cleaning would violate Q07 and warrants level 1 review. Dropping mandatory attempts would separately violate Q02. The lost final bytes themselves concern optional output, level 2. No change of guarantee proposed. Extend Q13's existing retry and kill tests with externally visible markers on both streams, binary bytes, a helper holding both pipes and a distinct recovery marker. Check the API cannot claim a complete tail where a known final marker is absent, reuse output across attempts, or show a missing result as empty success. No database assertions needed.
