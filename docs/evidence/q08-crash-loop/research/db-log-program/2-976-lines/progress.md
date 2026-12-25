# Q08-architect-59 Progress Log

Started: 2026-12-25 (directory `q08-check-2/`).
Status: **STOPPED AT HARD 850-LINE LIMIT (Task 4 / `conditions-q08-7.md` §5) — real measured count is 976 non-empty lines.**

## Status by Task / Finding
- [x] Entry 141 (`Q08-architect-59`) appended verbatim to `llm-log/architect-audit.md`
- [x] `changes-after-results.md` written (Finding 18)
- [x] `rights.sql` (18), `record.sql` (39), `export.sql` (40) written
- [x] `check.py` (709 lines: unified `WORKLOADS`/`COMMON`, Findings 1–12, unified `--record`/`--no-record` comparison, zero `review_benign.json`, 0 lines > 120, 0 `;`) written
- [x] `harness.py` (170 verdict-bearing lines + 658 orchestration lines: `REVOKE CONNECT FROM PUBLIC, svc_app`, `wait_svc_drained`, `connect_revoked`, raw unrounded times, `bind_die_events`, `CLK_JS` 4 Hz VM wall-vs-monotonic sampler, `saved_attempts`, `expected_tables`) written
- [x] Finding 1 (API saved results by attempt ID): implemented & verified (`S16`, `EmptySuccess`, `WrongEndCode`, `UnstartedWithHistory` all `failed`)
- [x] Finding 2 (Exact-once skip/gap accounting): implemented & verified (`S13` `failed`)
- [x] Finding 3 (Contextual messages, programmatic `'no place'`/`'paused'`/`until`, no auto-approval): implemented & verified (`WaitWithoutPlaces`, `M03`, `G02` `failed`; `M01`, `M06`, `PE1`, `PE3` `review open`)
- [x] Finding 4 (Intervening death for interruptions): implemented & verified (`PrematureInterruption`, `WrongRecovery`, old incoherent `X19` `failed`)
- [x] Finding 5 (Planned disturbance occurred + physical culprit interruptions): implemented & verified (`NoDisturbance`, `DropOneKill`, `S17` `inconclusive`)
- [x] Finding 6 (Raw times, actual container `die` outages, consistent 1 ms tick ordering): implemented & verified in canary live runs (`PD`, `PE1`, `PE3`)
- [x] Finding 7 (<= 2 ms quantization, VM monotonic-vs-wall sampler, no 50/100 ms deductions): implemented & verified (`PD` passed with 292 VM clock samples; `ShortTimer` `inconclusive`, never passes)
- [x] Finding 8 (First-death recovery wall delay, distinct start labels, `unbounded_saves`, unified `--no-record` summary): implemented
- [x] Finding 9 (Original eligibility, physical `S` required, two-sided `healed` reset): implemented
- [x] Finding 10 (End-of-tx invariants + full visibility DAG non-adjacent `incomp` check): implemented
- [x] Finding 11 (`REVOKE CONNECT FROM PUBLIC, svc_app` + `wait_svc_drained` + `connect_revoked` proof): implemented & verified live (`PD`, `PE1`, `PE3` all `svc_conns_start=0`, `connect_revoked=True`)
- [x] Finding 12 (Declared `expected_tables`, workload settings check, strict missing metadata, `NoClock`): implemented & verified (`Fifth`, `S06`, `NoClock` `inconclusive`)
- [x] Finding 13 (Single limit table, unified comparison, `MANIFEST.md` written): implemented; **measured 976 counted lines (> 850 hard limit)**
- [ ] Finding 14 (Rebuild `X16`, `X19`, `X25`, `X26`): deferred pending size-limit decision (not rebuilt since full 116-run re-recording paused at hard 850-line stop)
- [x] Offline regression run on 139 existing Round-1 runs + 26 unsealed (`adapted/` & `first/`) + 13 `targeted/` + 3 live `method-v5` canary runs (`PD`, `PE1`, `PE3`)
- [ ] Full 116-run live re-recording: paused at hard 850-line stop (`conditions-q08-7.md` §5, Task 4)
- [x] `MANIFEST.md` written
- [ ] `check.sha256` and reply `Q08-architect-audit-26` (next)
