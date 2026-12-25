# Do cron libraries agree with local transition rules in both directions?

Run by architect-review on 25 December 2026 UTC. Log 152 in `llm-log/architect-review.md`. Research status — preliminary, not approved.

[Original report](REPORT.md) · [Archive index](../../INDEX.md)

Zone-derived expectations support a restricted Croner dialect. The match check limits what can be assumed about membership.

## Reproduction and limits

Darwin arm64, Node 24.19.0, ICU 78.3, tz 2026b and system zone dump 2026f-rearguard. The lockfile fixes all three library versions.

Use the [repository restoration instructions](../../README.md) and work on a disposable copy of `$ARCH/architect-review/q09/architect-review-q09-pre`. Use the locked deps folder, versions.txt and the original timezone instructions. Preserve the zone dump for comparisons across data releases.

The original report gives the procedure, observations and limitations for this version. Its filenames use the restored layout.
