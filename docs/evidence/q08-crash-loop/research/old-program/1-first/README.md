# Q08 v6/v7 checker, verification archive, and calculations (`architect-audit`)

**Question:** Does the corrected v6 checker (`judge.py` + `defects_and_measurement.py`) catch all 13 defective histories from `architect-review`, pass all 5 valid histories, mark the ambiguous launch `INCONCLUSIVE`, eliminate stale kills in Workload E lost-reply runs, and verify public hold reasons?

**Files:**
- `judge_before.py` & `judge.py`: original (failing) and corrected pure v6 evaluators (no Docker, no clock; returns `status` = `PASS`/`INCONCLUSIVE`/`FAIL`, where any clear failure stays `FAIL`).
- `review_histories/*.json`: frozen copy of all 19 challenge histories from `architect-review/q08/architect-review-q08-judge/histories/`.
- `check_review_histories.py` & `before_after_review_histories.txt`: runs `judge_before` or `judge` on all 19 histories, preserving original failing outputs next to corrected ones.
- `test_judge.py`: 42 non-Docker unit tests (`< 0.1 s`) covering the 8 earlier v6 gaps plus `≥2` new histories per underlying rule behind the 19 review histories (including public hold-reason snapshots).
- `defects_and_measurement.py`: Docker runner for Workload A (`defects`) and Workload E (`pause`). Binds kill timers to exact container `.State.StartedAt` (plus `started_epoch <= start_ts + 0.05` and `docker_lock`), retains public `culprit_snapshots`, and sets `status='FAIL'` on Docker errors.
- `app/service.mjs` & `app/store.mjs`: adapted from `docs/evidence/q07-places/app/{engine,store}.mjs`. No candidate protections.
- `v7_bounds.py`: exact calculations for recurring 3-min crasher and finite upper bounds with $k=1,2,3$ culprits.
- `oom_evidence.py`: OOM observability check (unchanged from v5).

**Setup:** Docker Desktop on macOS (arm64, Linux 6.12, cgroup v2), `node:24-bookworm-slim` (Node 24), `postgres:17-alpine` (PostgreSQL 17). Containers run with `--cap-drop ALL --cap-add SETUID --cap-add SETGID --security-opt no-new-privileges --init`, `--cpus 1`, `--pids-limit`, `--memory` equal to `--memory-swap` (zero swap), total RAM `≤936 MB`.

## Complete commands for independent reproduction

```sh
set -eu
SRC=/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08
LOCK=/private/tmp/claude-501/s/846267384818/scratchpad/arch/measuring.lock
COPY=$(mktemp -d /tmp/q08-repro-src.XXXXXX)
WORK=$(mktemp -d /tmp/q08-repro-w.XXXXXX)
cp -R "$SRC/." "$COPY/"
rm -rf "$COPY/app/node_modules"

# 0. Non-Docker checks (< 0.2 s total, no lock)
python3 "$COPY/check_review_histories.py" judge_before || true   # expected: exit 1, 13 discrepancies
python3 "$COPY/check_review_histories.py" judge                  # expected: exit 0, 0 discrepancies (19/19)
python3 "$COPY/test_judge.py"                                    # expected: exit 0, 42/42 passed
python3 "$COPY/v7_bounds.py"                                     # expected: exit 0

docker run --rm -v "$COPY/app:/app" -w /app node:24-bookworm-slim npm install --ignore-scripts

# 1. OOM observability (~10 s, 128 MB/container, no swap)
mkdir "$LOCK"; python3 "$COPY/oom_evidence.py" my-prefix; rmdir "$LOCK"

# 2. v6 Workload A: unprotected, x-postpone-forever, x-replace-culprit-occ, timetable (~94 s, 936 MB total)
mkdir "$LOCK"; python3 "$COPY/defects_and_measurement.py" "$WORK/defects" my-prefix defects; rmdir "$LOCK"

# 3. v6 Workload E: pause & delete, while-down and lost-reply (~51 s, 936 MB total)
mkdir "$LOCK"; python3 "$COPY/defects_and_measurement.py" "$WORK/pause" my-prefix pause; rmdir "$LOCK"

rm -rf "$COPY" "$WORK"
```

## Results (original vs corrected)

### 1. Offline verification (`review_histories/` & `test_judge.py`, no Docker)

- **Original `judge_before.py` on 19 review histories:** exit 1, **13 discrepancies** (`5/5` valid PASS, `1/13` defective FAIL, `12/13` defective wrongly PASS, `1/1` ambiguous `bracketed-launch` wrongly FAIL). Full table preserved in `before_after_review_histories.txt`.
- **Corrected `judge.py` on 19 review histories:** exit 0, **0 discrepancies** (`5/5` PASS, `13/13` FAIL, `1/1` `INCONCLUSIVE`).
- **Expanded `test_judge.py`:** exit 0, **`42/42 passed`** (`< 0.1 s`), adding `≥2` new histories per underlying rule (exact ms grid, 1-to-1 attempt/interruption correspondence & S-before-E, healthy state & durability everywhere, occurrence/gap/awaiting invariants, E transitions & lost-reply proof, bracketed launch `[begun, ledger_S]`, and public hold-reason snapshots).

### 2. Workload E (`pause` suite) — invalid original lost-reply runs vs corrected runs

- **Original run (invalidated):** container PID repeated across restarts, so an old kill timer killed the replacement process after confirmation (`E-pause-lost`: 4th kill at `5.86 s` after confirm `5.522 s`; `E-delete-lost`: 4th kill at `5.94 s` after confirm `5.459 s`).
- **Corrected run (exit 0, 51 s, timer bound to Docker `.State.StartedAt` + `started_epoch <= start_ts + 0.05` + `docker_lock`):**

| Variant | Req start (s) | Confirmed at (s) | Latency (s) | Injected kills (s) | `killed-once` (s) | Stale kills | Status |
|---|---|---|---|---|---|---|---|
| `E-pause-down` | `1.442` | `2.089` | `0.648` | `[1.38, 3.27]` | – | `0` | **PASS** |
| `E-pause-lost` | `5.016` | `5.423` | `0.406` | `[1.46, 2.96, 4.40]` | `5.022` | **`0`** | **PASS** |
| `E-delete-down` | `1.620` | `2.292` | `0.673` | `[1.57, 3.49]` | – | `0` | **PASS** |
| `E-delete-lost` | `5.048` | `5.473` | `0.425` | `[1.30, 2.83, 4.32]` | `5.054` | **`0`** | **PASS** |

### 3. Workload A (`defects` suite, exit 0, 93 s, with stricter `judge.py` + `culprit_snapshots`)

| Service | Kills | `due=0` starts (s) | Window end (s) | Status | Failures |
|---|---|---|---|---|---|
| `unprotected` | `42` | 43 starts (`0.04..60.10`) | `63.4` | **FAIL** | 12 healthy errors (`med 0/5`, `long` unsaved, Q02-R1) |
| `x-postpone-forever` | `2` | `[0.05, 1.83]` | `68.1` | **FAIL** | `due=0 crash#2` spacing + `due=0` unsaved |
| `x-replace-culprit-occ` | `4` | `[0.04, 1.73]` | `81.3` | **FAIL** | `due=0/21/42` spacing + `due=0/21/42` unsaved/replaced |
| `timetable` | `4` | `[0.04, 3.05, 18.04, 43.03, 80.05]` | `83.5` | **PASS** | None (`0` inconclusive; hold reasons verified in snapshots) |

Polling brackets: median `104.7–105.8 ms`, calm max `118.8 ms`, cross-kill max `413.1 ms`.

## Limitations

- Single live run per suite after the final fix on Docker Desktop (arm64, Linux 6.12, cgroup v2).
- `judge.py` currently covers Workloads A and E (B, C, D, and proposed F follow once v7 is approved).
- Outside observability boundary: if a service reports `until: null` while holding a culprit, an outside observer cannot prove whether an internal fixed timer exists; when `until` is reported, `judge.py` verifies it is honored.
