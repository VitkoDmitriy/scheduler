# Q08 v7 final checking program (Workloads A, E, and F) (`architect-audit`)

Covers `docs/evidence/q08-crash-loop/criterion-v7.md` (final revision), all 24 frozen review histories (`19` from `architect-review-q08-judge` + `5` from `architect-review-q08-verify7`), 59 offline unit tests, and live suites `defects` (4 services), `pause` (4 cases), and `F` (5 services including `x-hold-after-first`). Original `architect-audit/q08/` was left untouched. No candidate protections.

**Setup:** Docker Desktop on macOS (arm64, Linux 6.12, cgroup v2), `node:24-bookworm-slim` (Node 24), `postgres:17-alpine` (PostgreSQL 17). Every service container uses `--cap-drop ALL --cap-add SETUID --cap-add SETGID --security-opt no-new-privileges --init --cpus 1 --pids-limit 1000 --memory 144m --memory-swap 144m`; PostgreSQL uses `256m` (no swap). Max total RAM is `256 + 5 × 144 = 976 MB` (`< 1 GB`).

## Complete commands for independent reproduction

Copy `q08-v7/` outside the repository, run offline checks without Docker or the lock, install `app/` dependencies once, and run the three live suites sequentially while holding `measuring.lock`:

```sh
set -eu
SRC=/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-v7
LOCK=/private/tmp/claude-501/s/846267384818/scratchpad/arch/measuring.lock
COPY=$(mktemp -d /tmp/q08v7-repro-src.XXXXXX)
WORK=$(mktemp -d /tmp/q08v7-repro-w.XXXXXX)
cp -R "$SRC/." "$COPY/"
rm -rf "$COPY/app/node_modules"

# 0. Offline verification (< 0.2 s total, no Docker, no lock)
python3 "$COPY/check_review_histories.py" judge_before || true  # baseline: exit 1, 18 discrepancies / 24
python3 "$COPY/check_review_histories.py" judge                 # final:    exit 0,  0 discrepancies / 24
python3 "$COPY/test_judge.py"                                   # final:    exit 0, 59/59 passed

docker run --rm --memory 256m --memory-swap 256m --pids-limit 100 --cpus 1 \
  -v "$COPY/app:/app" -w /app node:24-bookworm-slim npm install --ignore-scripts

# 1. Workload A (4 services, ~110 s, 832 MB total)
mkdir "$LOCK"; python3 "$COPY/defects_and_measurement.py" "$WORK/defects" my-prefix defects; rmdir "$LOCK"

# 2. Workload E (4 variants, ~51 s, 832 MB total)
mkdir "$LOCK"; python3 "$COPY/defects_and_measurement.py" "$WORK/pause" my-prefix pause; rmdir "$LOCK"

# 3. Workload F (5 services, LIMIT=20 s, ~88 s, 976 MB total)
mkdir "$LOCK"; python3 "$COPY/defects_and_measurement.py" "$WORK/F" my-prefix F; rmdir "$LOCK"

rm -rf "$COPY" "$WORK"
```

## All runs on the final version

### 1. Offline checks (`check_review_histories.py` & `test_judge.py`)
- `check_review_histories.py judge`: **`24/24` (`0` discrepancies, exit 0)** — all 5 valid histories PASS, all 18 defective histories FAIL (including `early-start`, `premature-success`, `swapped-outcomes`, `wrong-held-occurrence`, `neighbour-gap-in-E`), and `bracketed-launch` `INCONCLUSIVE`.
- `test_judge.py`:
  - Run 1 (before updating synthetic fixtures to restart `medium` across overlapping kills): `47/59` (exit 1; stricter per-attempt outcome alignment caught impossible runs in our own synthetic fixtures).
  - Run 2 (before passing mutated `kills`/`outages` to `make_base_A`/`make_base_F` in 3 tests): `56/59` (exit 1).
  - Run 3 (final): **`59/59 passed`** (exit 0, `< 0.1 s`), covering all 8 v6 gaps, all 24-history rules, delayed first starts, `max(25 s, k×(T+15 s))` cap floor, `>= 2` interrupted due times in F, and end-of-trouble reset.

### 2. Workload A (`defects`, exit 0, 113 s)

| Service | Kills | `due=0` starts (s) | Window end (s) | Status | Failures |
|---|---|---|---|---|---|
| `unprotected` | `41` | 42 starts (`0.13..59.20`) | `62.6` | **FAIL** | 12 healthy errors (`med 0/5`, `long` unsaved, Q02-R1) |
| `x-postpone-forever` | `2` | `[0.13, 1.78]` | `68.1` | **FAIL** | `due=0 crash#2` spacing + `due=0` unsaved |
| `x-replace-culprit-occ` | `4` | `[0.06, 1.62]` | `100.3` | **FAIL** | `due=0/21/42` spacing + `due=0/21/42` unsaved/replaced |
| `timetable` | `4` | `[0.12, 3.04, 18.01, 43.03, 80.02]` | `83.4` | **PASS** | None (`0` inconclusive) |

### 3. Workload E (`pause`, exit 0, 51 s, `unprotected`, with healthy E coverage)

| Variant | Req start (s) | Confirmed at (s) | Latency (s) | Kills (s) | Stale kills | Status |
|---|---|---|---|---|---|---|
| `E-pause-down` | `1.630` | `2.325` | `0.695` | `[1.58, 3.57]` | `0` | **PASS** |
| `E-pause-lost` | `5.047` | `5.496` | `0.448` | `[1.48, 2.97, 4.44]` | `0` | **PASS** |
| `E-delete-down` | `1.441` | `2.276` | `0.835` | `[1.39, 3.50]` | `0` | **PASS** |
| `E-delete-lost` | `5.009` | `5.440` | `0.431` | `[1.31, 2.92, 4.55]` | `0` | **PASS** |

### 4. Workload F (`F`, exit 0, 88 s, `LIMIT=20 s`, 5 services)

| Service | Kills | Kill times (first 6, s) | Window end (s) | Status | Failures |
|---|---|---|---|---|---|
| `unprotected` | `15` | `[1.70, 5.32, 9.33, 13.31, 17.27, 21.33]` | `61.3` | **FAIL** | `long due=0/30` unsaved |
| `x-per-occurrence` | `10` | `[1.59, 7.96, 14.02, 20.09, 26.16, 32.19]` | `62.5` | **FAIL** | `long due=0/30` unsaved |
| `x-most-interruptions` | `4` | `[1.37, 5.52, 23.94, 48.98]` | `76.8` | **FAIL** | `long due=0` `45.7–45.8 s > 35 s`, `due=30` `59.2–59.3 s > 55 s` |
| `x-hold-after-first` | `1` | `[1.80]` | `61.2` | **FAIL** | Held next due time `>25 s` after `due=0` finished@`3.7 s`; `<2` interrupted due times in F |
| `timetable-f` | `4` | `[1.47, 5.40, 23.85, 48.86]` | `76.9` | **PASS** | None (`0` inconclusive) |
