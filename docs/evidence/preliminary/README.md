# Preliminary research

**Nothing here is approved.** These are findings from before the questions were opened. They can be overtaken by later decisions. Q09 and Q10 are decided since: [Q09](../../../DESIGN.md#cron-intervals-and-time-zones-q09), [Q10](../../../DESIGN.md#history-and-output-q10), [Q11](../../../DESIGN.md#http-contract-health-and-metrics-q11), [Q12](../../../DESIGN.md#export-and-import-q12).

| Question | Material | By |
|---|---|---|
| Q09 | [Comparison of cron libraries](q09-library-comparison/report.md): daylight saving, speed, parsing. To run it, use Node 24, `npm ci` in `pkg/`, then `node exp1_dst.mjs` and `node exp2_perf.mjs` | `architect-audit` |
| Q09 | [Independent check with other expected times](../review-archive/q09/dst/README.md) | `architect-review` |
| Q10 | [Output and saving](../review-archive/q10/output/README.md), [growth of the history](../review-archive/q10/growth/README.md) | `architect-review` |
| Q11 | [Repeating a creation](../review-archive/q11/create/README.md) | `architect-review` |
| Q12 | [Importing](../review-archive/q12/import/README.md) | `architect-review` |
| Q08, later part | [Shutdown, database outage, limits, second instance](q08-shutdown-outage/notes.md), on paper | `architect-review` |
| Q13 | [Failure checks](q13-failure-checks/notes.md), on paper | `architect-review` |

The first positions of `architect` are in `llm-log/architect.md`, entries 420, 434, 438, 448, 466 and 469.
