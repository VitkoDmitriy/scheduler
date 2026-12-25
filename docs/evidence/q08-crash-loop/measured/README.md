# Q08: the version that is measured

Frozen on 25 December 2026, 16:17:27 UTC, before the first official run. Checksums: [FROZEN.sha256](FROZEN.sha256). Never changed since. The independent repetition uses the same files.

- [app/policy.mjs](app/policy.mjs) contains the candidates: `MODE=r3d`, `MODE=sp` and `MODE=unprotected`. The rest of [app/](app/) is a small test service. **It is not the product.**
- [batches.json](batches.json) and [cases.py](cases.py): the workloads. [harness.py](harness.py) and [run_batches.py](run_batches.py): one run and the series. [check.py](check.py) gives figures only, its "passed" counts for nothing.

**Differences to the product,** which the provisional implementation has to solve (T017): one time limit for all schedules (3,600 s, in workload F 20 s), boot times in a file in the container, and a heartbeat every 250 ms.

**A mistake found later, by `architect-review` in the product:** with one schedule that crashes the service and only time limits under 15 s, `policy.mjs` allows a wait of 30 s instead of the approved 25 s. The runs here had 3,600 s, and 20 s in workload F, so no result is affected. The frozen files stay as they are.

**How to read the number of crashes in `results/table-final.txt`:** it counts every end of the container, also two stops by the test program at the end of each run. In workload A, the crashes alone were 5 or 6 with R3d and 40 or 41 without protection (`kills` in `record.json`).

## Results

**R3d met every numerical limit in 90 valid runs. That says nothing about the execution guarantees,** which the real service has to show.

| | Runs | Result | Where |
|---|---|---|---|
| R3d, by `architect` | 45, five for each of nine workloads. Two of them repeated | All limits met. Every automatic "failed" is a false alarm | [table](results/table-final.txt), [repeated runs](results/table-repeat.txt), [each "failed" examined by hand](results/hand-checks.md) |
| R3d, by `architect-review` | 45 more, with its own evaluation | All limits met. Closest: 16.985 s, limit 17 s (A.6, medium) | [repetition](results/repetition/SERIES.md), [figures](results/repetition/runs.tsv) |
| `sp` | 45 | Failed in A.4, B.4, C.1, C.3 and C.4 | The same table |
| Unprotected | 45 | Failed in all runs of A, B and F | The same table |
| Memory score | 5 with and 5 without by `architect-audit`, 20 runs by `architect-review` | The service dies three times without it, never with it. A command can undo it, a healthy one can be hit | [memory](results/memory/README.md) |

**The two repeated runs** (F.3, E-pause-lost.3) had recorded nothing: a deadlock in the preparation of the measurement, before the first command. The raw data is in `series.tar.gz`, `repetition/raw.tar.gz` and `memory/*.tar.gz`.

**Conditions:** one Mac with Docker Desktop on arm64. Commands of 0.2 to 10 s. The longest restart in the series of `architect` took 0.78 s, in workload A 0.36 s.
