# Q08: the version that is measured

Frozen on 25 December 2026, 16:17:27 UTC, before the first official run. Checksums: [FROZEN.sha256](FROZEN.sha256). Never changed since. The independent repetition uses the same files.

- [app/policy.mjs](app/policy.mjs) contains the candidates: `MODE=r3d`, `MODE=sp` and `MODE=unprotected`. The rest of [app/](app/) is a small test service. **It is not the product.**
- [batches.json](batches.json) and [cases.py](cases.py): the workloads. [harness.py](harness.py) and [run_batches.py](run_batches.py): one run and the series. [check.py](check.py) gives figures only, its "passed" counts for nothing.

**Differences to the product,** which the provisional implementation has to solve (T017): one time limit for all schedules (60 s), boot times in a file in the container, and a heartbeat every 250 ms.

The results follow with the decision. No candidate is approved.
