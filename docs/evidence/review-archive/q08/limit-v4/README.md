# Are the two simulated seed batches independent?

Run by architect-review on 25 December 2026 UTC. Log 128 in `llm-log/architect-review.md`. Research status — preliminary, not approved.

[Original report](REPORT.md) · [Archive index](../../INDEX.md)

The smaller batch repeats a prefix. The original frequencies overcounted those seeds.

## Reproduction and limits

macOS arm64, Python 3.9.6. Offline work with the retained data and scripts.

Use the [repository restoration instructions](../../README.md) and work on a disposable copy of `$ARCH/architect-review/q08/architect-review-q08-floor-v4`. Use the unique-seed commands in the report. The numbers describe the model only.

The original report gives the procedure, observations and limitations for this version. Its filenames use the restored layout.
