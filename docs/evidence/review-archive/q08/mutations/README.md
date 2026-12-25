# Which single changes should alter a verdict?

Run by architect-review on 24 December 2026 UTC. Log 118 in `llm-log/architect-review.md`. Research status — preliminary, not approved.

[Original report](REPORT.md) · [Archive index](../../INDEX.md)

The generator defines 1,662 changes against independent observations. Aggregate limits need additional histories.

## Reproduction and limits

macOS arm64, Python 3.9.6, Docker Desktop 29.6.2, Linux arm64, Node 24 and PostgreSQL 17 where used.

Use the [repository restoration instructions](../../README.md) and work on a disposable copy of `$ARCH/architect-review/q08/architect-review-q08-mutations`. Use the frozen baselines and fixed seed. Earlier generation attempts and input receipts explain which version went forward.

The original report gives the procedure, observations and limitations for this version. Its filenames use the restored layout.
