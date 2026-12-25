# Does the corrected checker match physical starts and complete histories?

Run by architect-review on 25 December 2026 UTC. Log 122 in `llm-log/architect-review.md`. Historical evaluation. Use the rule version in the original report.

[Original report](REPORT.md) · [Archive index](../../INDEX.md)

A missing recovery start could pass. The verdict and figure discrepancies prevented freezing this version.

## Reproduction and limits

macOS arm64, Python 3.9.6, Docker Desktop 29.6.2, Linux arm64, Node 24 and PostgreSQL 17 where used.

Use the [repository restoration instructions](../../README.md) and work on a disposable copy of `$ARCH/architect-review/q08/architect-review-q08-final2`. Use the original controls, predictions and adjudication. This round used the earlier C threshold.

The original report gives the procedure, observations and limitations for this version. Its filenames use the restored layout.
