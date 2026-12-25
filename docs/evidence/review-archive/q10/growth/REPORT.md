# Q10. Cost of keeping the evidence

Preliminary research by architect-review for Q10-architect-02, 2026-12-25. Q08 remains open. The earlier recommendation keeps occurrence, attempt and skipped-range facts for the database lifetime and at most the latest 100 completed attempts' output pairs per schedule. No change to the execution guarantee is assumed. See plan.md for the question and decision criterion recorded before the experiment.

## One PostgreSQL 17 experiment

One trial, no failed runs or reruns. The runner held the shared lock for 5.596 s and removed its own container and anonymous volume. No repository files, existing databases or application containers were used. Docker Desktop, Linux arm64, postgres:17-alpine image ID in trial1.txt, PostgreSQL 17.12, 8 KiB pages, fsync and synchronous_commit on, 128 MiB shared buffers. Two CPUs, 512 MiB with no swap, 128 tasks, no external network or TCP listener. Autovacuum disabled in this experiment only to measure manual stages. Do not copy that choice or the disposable database's local authentication into a deployment.

Reproduce in a fresh copy of these files on the shared machine with Python 3, Docker and that image available locally. The runner has command and SQL timeouts, exits before creating a container if the lock is held and releases its own lock on exit. Give Q08 priority. For a different machine set the shared lock path in the copy. No packages required.

```sh
shasum -a 256 -c SHA256SUMS
python3 derive.py trial1.txt | cmp - figures.txt
python3 measure.py > reproduction.txt 2>&1
rc=$?
echo "exit $rc" >> reproduction.txt
if test "$rc" = 0; then python3 derive.py reproduction.txt; fi
```

measure.py prints the server version, raw sizes, query plans, checks, vacuum diagnostics and cleanup receipt. derive.py uses the unrounded allocated sizes. The logical dump stayed inside the disposable container. It is not a deployment backup.

## Measured row cost

schema.sql models the Q02–Q07 and proposed Q10 fields using UUIDs, UTC timestamps, integer counts, short status and reason text, nullable results and two binary output columns. The occurrence key is the schedule and UTC due time. Attempt number distinguishes retries and recoveries. Key text is derived. Primary indexes serve newest and cursor reads. The unique partial index for open work permits one unfinished occurrence per schedule. Other partial indexes cover gaps awaiting counting and captures awaiting eventual expiry. Empty captures use empty bytes. Expired captures use nulls. No assumption about Q15's schedule-discovery index. No extra schedule table, command, settings, logs or external storage in this estimate.

fill.sql inserts one schedule's mostly finished history ordered by due time, in two batches. A command due at t is accepted 50 ms later, launched at t+60 ms, ends at t+3.030 s after running for 2.970 s. By the next acceptance at t+3.050 s two due times were skipped. There is one unfinished occurrence at the end, and no gap before the first one. Larger numbers in this table are relation sizes per row at 100,000 occurrences before adding retained output. They include partially filled pages. [PostgreSQL size functions](https://www.postgresql.org/docs/17/functions-admin.html#FUNCTIONS-ADMIN-DBSIZE) separate the table including auxiliary storage from its attached indexes.

| Relation | Rows | Average composite bytes | Table B/row | Index B/row | Total B/row |
|---|---:|---:|---:|---:|---:|
| Occurrence | 100,000 | 72 | 76.92 | 40.96 | 117.88 |
| Attempt | 100,000 | 138 | 149.34 | 49.97 | 199.31 |
| Skipped range | 99,999 | 109 | 117.39 | 40.88 | 158.27 |

Total 45.34 MiB. Adding 100 pairs of low-compressibility synthetic 8 KiB tails increased the allocation by 1,777,664 B (1.70 MiB), including updates, TOAST and indexes, to 47.04 MiB. The logical payload is 1,638,400 bytes. Expiring old tails limits live bytes. It does not cap the size of storage files or the volume written. Compression, page reuse and update rate affect those. This test did not exercise ongoing expiry.

## Updates measured separately

The churn database starts with 10,000 distinct schedules, one open occurrence, one decided attempt and one gap awaiting counting each. One batch records launch, result with two empty streams, occurrence completion and gap count. It changes each attempt twice, each other row once. This models accumulated versions without interleaved reclamation. It is a stress illustration, not a claim about the product's transaction boundaries or steady write amplification.

| Stage | Occurrences B | Attempts B | Ranges B | Total MiB |
|---|---:|---:|---:|---:|
| Before updates | 1,581,056 | 1,671,168 | 2,228,224 | 5.23 |
| After updates | 2,539,520 | 5,292,032 | 3,596,288 | 10.90 |
| After VACUUM | 2,547,712 | 5,300,224 | 3,604,480 | 10.92 |
| After test-only rewrite | 1,212,416 | 2,531,328 | 1,613,824 | 5.11 |

The vacuum log reports 10,000, 20,000 and 10,000 dead item identifiers removed respectively. Some pruning had already happened during scans. Other differences come from changed row widths, partial indexes, space maps and page utilization. Allocation after the burst was 2.13 times a compact rewrite of the same final rows. Do not multiply annual growth by that ratio. [Routine vacuuming](https://www.postgresql.org/docs/17/routine-vacuuming.html) makes space reusable. A rewrite requires additional space and an exclusive lock, so it is a poor emergency response when storage is already full.

## Calculated growth per schedule

Daily compact bytes = 117.88288 × accepted + 199.31136 × attempts + (15,826,944 / 99,999) × skipped ranges. Annual figures multiply by 365. These are estimates assuming similar page utilization and row widths, not capacity guarantees. Failures can have longer messages, interruptions fewer populated fields. Calculations exclude dead space, ordinary database overhead, WAL, backups, output and any Q08 additions. The examples are steady rates. A range spanning a day boundary is charged when decided.

| Assumption | Due/day | Accepted/day | Attempts/day | Skipped due/day | Ranges/day | Compact/day | Compact/year |
|---|---:|---:|---:|---:|---:|---:|---:|
| Every second, finishes before next due | 86,400 | 86,400 | 86,400 | 0 | 0 | 26.14 MiB | 9.32 GiB |
| Every second, three-second cycle above | 86,400 | 28,800 | 28,800 | 57,600 | 28,800 | 13.06 MiB | 4.65 GiB |
| Hourly, one saved failure retried and one other interruption recovered daily | 24 | 24 | 26 | 0 | 0 | 7.82 KiB | 2.79 MiB |

The hourly example finishes both extra attempts before the next due times. There are 25 completed attempts and one interruption per day. The latter adds evidence without captured output. Every additional recovery or retry contributes an attempt. Neither creates another occurrence. A due time skipped in a wider existing gap costs no further row. Split ranges if the circumstances change.

| If both streams always reach the cap | Output payload written daily | Retained after first day | Retained after year |
|---|---:|---:|---:|
| Fast | 1,350 MiB | 1.5625 MiB | 1.5625 MiB |
| Slower | 450 MiB | 1.5625 MiB | 1.5625 MiB |
| Hourly | 0.390625 MiB | 0.390625 MiB | 1.5625 MiB |

These are logical output bytes churned through the limit. They are neither extra permanent daily growth nor estimates of physical writes. At high output rates TOAST and index reclamation need attention even though the latest 100 pairs fit in memory.

## Query work measured in the warm database

One EXPLAIN ANALYZE per query and size. These are execution buffer hits at the top plan node, excluding planning. Hits can revisit a block. The 25-row history queries project metadata, with deep pages starting 90% down. Timings are single observations. Both sizes fit in shared buffers.

| Query | Hits at 1,000 | Hits at 100,000 | Execution ms at 1,000 / 100,000 |
|---|---:|---:|---|
| Latest occurrence | 3 | 4 | 0.024 / 0.040 |
| Open occurrence | 2 | 2 | 0.021 / 0.018 |
| Latest attempt of that occurrence | 3 | 4 | 0.028 / 0.049 |
| Newest attempts | 4 | 5 | 0.048 / 0.022 |
| Deep attempts by (due, number) | 3 | 4 | 0.049 / 0.039 |
| Same page by offset | 25 | 2,725 | 0.251 / 10.182 |
| Deep ranges by last due | 3 | 4 | 0.015 / 0.034 |

An [ordered index](https://www.postgresql.org/docs/17/indexes-ordering.html) and stable cursor stop after the page. At the large size [OFFSET](https://www.postgresql.org/docs/17/queries-limit.html) read 90,025 index rows. At the small size the planner scanned and sorted. Use bounded reads per type and merge in order, without a full total on every page. The combined API, multiple interleaved schedules, cold storage, long recovery chains, larger-than-memory data and contention were not measured. Old data can still deepen indexes, displace hot pages and increase maintenance, backup and restore work.

## Operations and position

A local uncompressed custom-format [pg_dump](https://www.postgresql.org/docs/17/backup-dump.html) of the populated history database was 51.29 MiB in 0.345 s. A single pg_restore into an empty database took 1.006 s including indexes, excluding database creation. Times include Docker exec overhead. Counts, skipped total, open work and a digest of ordered output pairs matched. No extrapolated recovery time is promised. Budget storage for the live database, retained versions, WAL and temporary work. Track remaining space against measured growth and time needed to add capacity. Keep backups off that disk and time actual restores at expected size.

[Full disk](https://www.postgresql.org/docs/17/diskusage.html) can stop writes and WAL exhaustion can stop PostgreSQL. Grow or safely free space outside database files. Never delete WAL manually. Keep autovacuum working. Ordinary failed writes do not prove that already committed rows disappeared. Apply Q04 to uncertain transactions. No new launch on an unconfirmed start. Keep a known unsaved result in the living service and retry saving it. Clean-up still proceeds. With a service crash before a durable result, the occurrence may run again with the original key once progress conditions return. Do not treat storage unavailability as a command failure.

**Level 1 boundary.** A stale restore can omit an acceptance or roll back a saved completion. A receiver may already have acted. Replaying without reconciliation can violate Q02. A snapshot is only current as of its start. Q01 excludes loss of persistent storage. A stale restore is not an ordinary restart. Keep commands off until the restored state and external effects have been reconciled. If recovery from lost storage becomes required, specify the tolerated loss and test [WAL recovery](https://www.postgresql.org/docs/17/continuous-archiving.html) separately. No destructive test performed.

Keep the mandatory evidence under Q02 and Q05. An illustrative last 10,000 finished occurrences covers about 2 h 47 min, 8 h 20 min or 417 days respectively. It erases the ability to explain older retries, duplicates and skips. It cannot bound open work, unlimited recoveries or independent pause gaps. If capacity cannot be provisioned, ask the lead engineer to revise the promise explicitly, preserve all unresolved state and show the cutoff. Do not silently prune it. Only the output cap is recommended. The same tables suffice and this does not add an engine responsibility under Q06.
