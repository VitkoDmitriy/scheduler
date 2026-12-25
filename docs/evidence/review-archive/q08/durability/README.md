# Does the flush witness survive a kill and is the recording complete?

Run by architect-review on 25 December 2026 UTC. Log 146 in `llm-log/architect-review.md`. Research status — preliminary, not approved.

[Original report](REPORT.md) · [Archive index](../../INDEX.md)

The reproduced probe lost no proven row. A pre-existing temporary relation escaped creation monitoring, requiring clean initial sessions.

## Reproduction and limits

Docker 29.6.2 on arm64, PostgreSQL 17.12, Node 24, pg 8.23.1 and Python 3.

Use the [repository restoration instructions](../../README.md) and work on a disposable copy of `$ARCH/architect-review/q08/architect-review-q08-verify55`. Supply pg modules to replay, rights, overlap and handoff. Use each original command in a fresh copy. Only the measured configurations were tested.

The original report gives the procedure, observations and limitations for this version. Its filenames use the restored layout.
