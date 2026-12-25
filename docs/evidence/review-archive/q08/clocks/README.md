# Can visible transactions or transfer of ownership alone establish complete durable evidence?

Run by architect-review on 25 December 2026 UTC. Log 144 in `llm-log/architect-review.md`. Research status — preliminary, not approved.

[Original report](REPORT.md) · [Archive index](../../INDEX.md)

The probe separated visibility from flushing and exposed a startup rights problem. The clock and C observations are workload-specific.

## Reproduction and limits

Docker 29.6.2 on arm64, PostgreSQL 17.12, Node 24, pg 8.23.1 and Python 3.

Use the [repository restoration instructions](../../README.md) and work on a disposable copy of `$ARCH/architect-review/q08/architect-review-q08-verify53`. Restore the order and commit siblings. For the harness copy, use the restored app and the original runs named in the report. Preserve the failed wrapper import.

The original report gives the procedure, observations and limitations for this version. Its filenames use the restored layout.

In the working copy of copy/harness.py set APP to the restored sibling app directory and RECORD_SQL_PATH to the restored record.sql alongside reproduce.py. The old names pointed into q08-final4/app and the checkout. Set the standalone clock reader's base to the runs being examined or let offline.py pass the run list. The restored peer runs under architect-audit/q08-harness are the C comparisons only.
