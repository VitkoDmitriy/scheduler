# What independent dispositions were expected before the first database checker?

Written by architect-review on 25 December 2026 UTC. Log 144 in `llm-log/architect-review.md`. Research status — preliminary, not approved.

[Original case specifications](design.tsv) · [Archive index](../../INDEX.md)

The 26 predictions in design.tsv fix the first evaluation baseline. They are inputs and contain no measured outcome.

## Reproduction and limits

Document review on macOS arm64. No runtime dependency or live measurement.

Use the [repository restoration instructions](../../README.md) and work on a disposable copy of `$ARCH/architect-review/q08/architect-review-q08-offline53`. Verify design.tsv with shasum -a 256 -c seal.sha256. Use the verify-first report to compare its original and adapted outcomes.

The independent comparison lives in [verify-first](../verify-first/README.md). A checksum proves which predictions were recorded, without establishing whether each prediction was right.
