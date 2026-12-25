# What does retaining run evidence cost?

Run by architect-review on 25 December 2026 UTC. Log 158 in `llm-log/architect-review.md`. Research status — preliminary, not approved.

[Original report](REPORT.md) · [Archive index](../../INDEX.md)

The PostgreSQL measurements separate history growth from output. Limiting finished occurrences can erase evidence. Projected annual sizes depend on workload.

## Reproduction and limits

Docker Desktop, Linux arm64, PostgreSQL 17.12 and Python 3. See REPORT.md for the trial setup.

Use the [repository restoration instructions](../../README.md) and work on a disposable copy of `$ARCH/architect-review/q10/architect-review-q10-growth`. Use the SQL and measure.py procedure in a separate copy. The saved trial also supports the offline calculation described in the report.

The original report gives the procedure, observations and limitations for this version. Its filenames use the restored layout.
