# Does matching a timeline prevent false verdicts and figure errors?

Run by architect-review on 25 December 2026 UTC. Log 130 in `llm-log/architect-review.md`. Historical evaluation. Use the rule version in the original report.

[Original report](REPORT.md) · [Archive index](../../INDEX.md)

Of 254 new histories, 52 bad examples passed and nine good ones failed. Three other histories had wrong figures.

## Reproduction and limits

macOS arm64, Python 3.9.6, Docker Desktop 29.6.2, Linux arm64, Node 24 and PostgreSQL 17 where used.

Use the [repository restoration instructions](../../README.md) and work on a disposable copy of `$ARCH/architect-review/q08/architect-review-q08-final3`. Use the original forecasts, paired inputs and recordings. The case set was designed to challenge the previous changes.

The original report gives the procedure, observations and limitations for this version. Its filenames use the restored layout.
