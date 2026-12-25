# How can output remain bounded when descendants keep streams open?

Run by architect-review on 25 December 2026 UTC. Log 154 in `llm-log/architect-review.md`. Research status — preliminary, not approved.

[Original report](REPORT.md) · [Archive index](../../INDEX.md)

The probes support bounded tails and starting persistence and cleanup at command exit. The final bytes may still be incomplete.

## Reproduction and limits

Docker Desktop, Linux arm64, Node 24.24.0 and Python 3. See REPORT.md for the image and resource limits.

Use the [repository restoration instructions](../../README.md) and work on a disposable copy of `$ARCH/architect-review/q10/architect-review-q10-pre`. Use launch.py for the specified cases and report.py for the original outputs. The experiment did not simulate the pending outage policy.

The original report gives the procedure, observations and limitations for this version. Its filenames use the restored layout.
