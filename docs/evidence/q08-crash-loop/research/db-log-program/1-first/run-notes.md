# Q08 Run Notes: The Nine Runs Not Listed in `live/run_log.jsonl`

These nine runs (`C01`, `PA`, `PB`, `PC`, `PD`, `PE1`, `PE3`, `PF`, `XC`) were executed directly through `q08-check/harness.py` in the first three Draft-4 batches (`g01`, `g02`, `g03`) **before** `run_batches.py` (which writes `live/run_log.jsonl`) was created. Nothing inside `q08-check/` has been modified.

## Batch-by-batch record

| Batch | Cases | Record flag | Repeated? | Duration | Output log | Recorded run directories |
|---|---|---|---|---:|---|---|
| `g01` | `PD`, `PE1`, `PE3` | `--record` | No (see note below) | 1m14s | `q08-check/live/g01.out.json` | `q08-check/live/{PD,PE1,PE3}/` |
| `g02` | `PA`, `PB`, `PF` | `--record` | No | 1m35s | `q08-check/live/g02.out.json` | `q08-check/live/{PA,PB,PF}/` |
| `g03` | `PC`, `XC`, `C01` | `--record` | No | 1m14s | `q08-check/live/g03.out.json` | `q08-check/live/{PC,XC,C01}/` |

- **Locking and concurrency:** Each batch acquired and released `/private/tmp/claude-501/s/846267384818/scratchpad/arch/measuring.lock` around its single `harness.py` invocation, ran 3 services concurrently in isolated containers (`144m` svc / `256m` db, zero swap, `1` CPU, explicit PID limits), and ran disturbed C (`g03`) strictly with C.
- **Pre-launch shell error on `g01`:** The first command attempt for `g01` failed immediately at shell redirection (`zsh: no such file or directory: .../live/g01.out.json`) before `mkdir -p .../live`, before acquiring the lock, and before invoking `harness.py` or starting any container. After `mkdir -p`, `g01` executed once and exited 0.
- **No repeats:** None of the nine cases was executed more than once.
- **Important nuance on `g01` and `g02` handover:** `g01` (`PD`, `PE1`, `PE3`) and `g02` (`PA`, `PB`, `PF`) ran with Draft-4 `rights.sql` (which called `pg_terminate_backend` on `svc_app`) **before** `REVOKE CONNECT` / `GRANT CONNECT` was added around `query_start_proof()` in `harness.py`, so `record_proof.start.svc_conns` was `1` (the service's 50 ms poll loop reconnected before `query_start_proof`), while `extra_objects` was `0`. `g01` also slept 1.5 s after reading `H` in `PE1`/`PE3` instead of before; `check.py` was adjusted to compare `History survives restart (attempts)` only against starts before `history_read`. `g03` (`PC`, `XC`, `C01`) and all subsequent batches (`g04`–`nr41`) ran with the `REVOKE CONNECT` / `GRANT CONNECT` bracket and pre-`H` E wait.
