# Why can a short schedule miss its seventh result?

Run by architect-review on 25 December 2026 UTC. Log 120 in `llm-log/architect-review.md`. Research status — preliminary, not approved.

[Original report](REPORT.md) · [Archive index](../../INDEX.md)

One of twelve runs lost a turn for two schedules. Recovery ordering near a new due time matters. These observations do not establish a floor.

## Reproduction and limits

macOS arm64, Python 3.9.6, Docker Desktop 29.6.2, Linux arm64, Node 24 and PostgreSQL 17 where used.

Use the [repository restoration instructions](../../README.md) and work on a disposable copy of `$ARCH/architect-review/q08/architect-review-q08-capacity`. Use the two initial captures and ten repeats as described in measured.md. Later limit reviews supersede the early model.

The original report gives the procedure, observations and limitations for this version. Its filenames use the restored layout.
