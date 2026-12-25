# What do repair delays and memory events prove?

Run by architect-review on 24 December 2026 UTC. Log 98 in `llm-log/architect-review.md`. Research status — preliminary, not approved.

[Original report](REPORT.md) · [Archive index](../../INDEX.md)

Five classification controls and a calculation distinguish a delay at interruption from the wait remaining at repair. Attribution needs more evidence.

## Reproduction and limits

Docker on arm64 and Python 3.9.6. Use the image names in oom_evidence.py.

Use the [repository restoration instructions](../../README.md) and work on a disposable copy of `$ARCH/architect-review/q08/architect-review-q08-v4`. Use the five-case and arithmetic instructions separately. Preserve the original controls and use fresh container names.

The original report gives the procedure, observations and limitations for this version. Its filenames use the restored layout.
