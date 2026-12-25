# Can acceptance precede a save in the C model?

Run by architect-review on 25 December 2026 UTC. Log 126 in `llm-log/architect-review.md`. Research status — preliminary, not approved.

[Original report](REPORT.md) · [Archive index](../../INDEX.md)

The seed-zero trace exposes acceptance before the preceding save. It does not estimate a rejection rate.

## Reproduction and limits

macOS arm64, Python 3.9.6. Offline work with the retained data and scripts.

Use the [repository restoration instructions](../../README.md) and work on a disposable copy of `$ARCH/architect-review/q08/architect-review-q08-floor-v3`. Run the verification from the restored capacity sibling as specified in the report.

The original report gives the procedure, observations and limitations for this version. Its filenames use the restored layout.
