# Recording Format (`q08-harness`, method.md draft 1)

Each case writes one directory `<work_dir>/<idx>-<mode>-<kind>[-calm]/` containing:

1. **`record.json`** — single JSON object with all run metadata and external observations:
   - `format_version`: `"method-v1"`
   - `mode`, `kind`, `no_kills`, `record_enabled` (`bool`): candidate mode, workload (`A`..`F`, `E-*`), disturbance flag, and whether `record.sql` was installed.
   - `anchor_s`: integer UTC epoch seconds (`A`) passed to the service (`ANCHOR = A * 1000`).
   - `container_name`: Docker container name of the service (`<prefix>-<idx>`).
   - `places`, `time_limit_s`, `k_culprits`, `window_end_s`: workload settings and observation cutoff (seconds relative to `anchor_s` on host clock).
   - `db_settings`: `{version, fsync, synchronous_commit, track_commit_timestamp, full_page_writes, wal_sync_method, default_transaction_isolation}`.
   - `record_proof`:
     - When `record_enabled=true`:
       - `start`: `{installed: true, tables: [...], triggers: [{table, trigger, enabled}], sched_rows_before: 0, at_vm_ms}`
       - `end`: `{tables: [...], triggers: [{table, trigger, enabled}], open_transactions: 0, snapshot_xmin: str, at_vm_ms}`
       - `removed`: `{dropped: true, remaining_triggers: 0}`
     - When `record_enabled=false`: `{installed: false, triggers_at_start: 0, triggers_at_end: 0}`.
   - `clock_probes`: list of `{phase: "start"|"during"|"end", t_host_send_ms, t_host_recv_ms, t_vm_ms, rtt_ms, offset_mid_ms, half_rtt_ms}` measured against the PostgreSQL container (`clock_timestamp()` over a persistent pipe), where `offset_mid_ms = t_vm_ms - (t_host_send_ms + t_host_recv_ms)/2` and true `t_vm - t_host` lies in `[t_vm_ms - t_host_recv_ms, t_vm_ms - t_host_send_ms]`.
   - `kills`: list of `{t_s, trigger, running: {sched: due_s}}` (host clock relative to `anchor_s`).
   - `extra_kill_ts_s`: list of post-window / lost-reply kill timestamps (host clock relative to `anchor_s`).
   - `outages`: list of `[down_s, up_s, timed_out]` (host clock relative to `anchor_s`).
   - `container_events`: list of `{time_vm_ms, action: "start"|"die", container}` from `docker events` (Docker VM clock, epoch ms).
   - `http_polls`: list of `{sched, t_send_ms, t_recv_ms, status, state, waiting, awaiting, saved_dues}` sampled at 1 Hz during the run (host clock epoch ms; `saved_dues` = sorted list of `due_ms` with `attempt.state == 'success'`).
   - `history`: final post-restart HTTP `GET /<sched>` payload per schedule.
   - `history_read`: `{sched: [t_send_ms, t_recv_ms]}` (host clock epoch ms).
   - `e_stats`: workload E client confirmation stats (or `null`).
   - `ledger`: `{sched: [[tag, due_ms_str, ts_ms_str, ...], ...]}` parsed from raw ledger files on disk.
   - `kill_errors`: list of harness errors (empty on a clean run).

2. **`change.jsonl`** (present iff `record_enabled=true`):
   - One JSON object per line ordered by `seq`:
     `{"seq": int, "tx": str, "seen": "xmin:xmax:xips", "at_ms": float, "commit_ms": float, "tbl": str, "op": "INSERT"|"UPDATE"|"DELETE", "old": obj|null, "new": obj|null}`
   - `at_ms` is trigger `clock_timestamp()` (VM clock, epoch ms); `commit_ms` is `pg_xact_commit_timestamp(tx::xid)` (VM clock, epoch ms). `tx` is visible in `seen` (`xmin:xmax:xips`) iff `int(tx) < xmin` or (`int(tx) < xmax` and `int(tx) not in xips`).

3. **`final_tables.json`**:
   - Exact post-settlement dump of all `public` tables (`sched`, `occ`, `attempt`, `gap`) as `{table_name: [row_dict, ...]}` after the service container is stopped and `open_transactions == 0`.

4. **Raw ledger files** (`<sched>`): untouched lines written by commands (`S <due_ms> <ts_ms> <key> <due_iso>` and `E <due_ms> <ts_ms> <code>`).
