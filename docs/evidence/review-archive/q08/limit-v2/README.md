# Does a fast restart guarantee six results?

Run by architect-review on 25 December 2026 UTC. Log 124 in `llm-log/architect-review.md`. Research status — preliminary, not approved.

[Original report](REPORT.md) · [Archive index](../../INDEX.md)

Constructed timing traces yield five even within the proposed cutoff. A sample minimum is insufficient.

## Reproduction and limits

macOS arm64, Python 3.9.6. Offline work with the retained data and scripts.

Use the [repository restoration instructions](../../README.md) and work on a disposable copy of `$ARCH/architect-review/q08/architect-review-q08-floor-v2`. Use check.py for the refined traces. Earlier arithmetic is retained to explain the correction.

The original report gives the procedure, observations and limitations for this version. Its filenames use the restored layout.
