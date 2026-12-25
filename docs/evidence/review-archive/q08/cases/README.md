# Which rules and database assumptions require a control?

Run by architect-review on 25 December 2026 UTC. Log 142 in `llm-log/architect-review.md`. Research status — preliminary, not approved.

[Original report](REPORT.md) · [Archive index](../../INDEX.md)

The 139-case specification maps past defects to expected observations. Snapshot order alone can misclassify legal writes. Fixture smoke tests do not establish full coverage.

## Reproduction and limits

Docker 29.6.2 on arm64, PostgreSQL 17.12, Node 24, pg 8.23.1 and Python 3.

Use the [repository restoration instructions](../../README.md) and work on a disposable copy of `$ARCH/architect-review/q08/architect-review-q08-cases`. Read cases.md, trace.md and method-review.md. Use app, edges and probe in the restored directory. Install the locked pg dependency before the original smoke and probe procedures.

The original report gives the procedure, observations and limitations for this version. Its filenames use the restored layout.
