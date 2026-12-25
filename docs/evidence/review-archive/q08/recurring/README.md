# Can successive first attempts prevent a longer job from completing?

Run by architect-review on 24 December 2026 UTC. Log 106 in `llm-log/architect-review.md`. Research status — preliminary, not approved.

[Original report](REPORT.md) · [Archive index](../../INDEX.md)

Immediate recovery and the wrong suspect both left the long job without a result at 24 s. The fixed timetable produced two. These are controls with known roles.

## Reproduction and limits

macOS arm64, Python 3.9.6, Docker Desktop 29.6.2, Linux arm64, Node 24 and PostgreSQL 17 where used.

Use the [repository restoration instructions](../../README.md) and work on a disposable copy of `$ARCH/architect-review/q08/architect-review-q08-recurring`. Follow the three-service procedure on clean output paths. Do not treat the timetable as a general protection policy.

The original report gives the procedure, observations and limitations for this version. Its filenames use the restored layout.
