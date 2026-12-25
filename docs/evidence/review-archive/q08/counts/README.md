# How sensitive is the combined C threshold to timing?

Run by architect-review on 25 December 2026 UTC. Log 132 in `llm-log/architect-review.md`. Research status — preliminary, not approved.

[Original report](REPORT.md) · [Archive index](../../INDEX.md)

Ten fresh runs and a rejected order provide a comparison. The initial uniform timing model understates paired losses.

## Reproduction and limits

macOS arm64, Python 3.9.6, Docker Desktop 29.6.2, Linux arm64, Node 24 and PostgreSQL 17 where used. The timing model includes C++ sources. See the original build flags.

Use the [repository restoration instructions](../../README.md) and work on a disposable copy of `$ARCH/architect-review/q08/architect-review-q08-counts42`. Use the capacity sibling for the offline procedure and preserve the rejected-order run. Later calibration belongs to order and commit.

The original report gives the procedure, observations and limitations for this version. Its filenames use the restored layout.
