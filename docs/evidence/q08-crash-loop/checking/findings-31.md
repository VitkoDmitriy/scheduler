# Findings of the first verification and where they go

Source: `Q08-architect-review-31`, its files, and three findings of `architect`. The lead engineer approved one correction round (`llm-log/architect.md`, entry 443). "Now" means in this round. A finding that could change a verdict, a criterion or a comparison is always "now".

| No. | Finding | Goes to |
|---|---|---|
| 1 | The API can show a success that never happened, or a wrong exit code, because results are matched by due time and not by attempt (S16, EmptySuccess, WrongEndCode, UnstartedWithHistory) | Now, for saved results: by attempt, with state, exit code and end |
| 2 | A due time that is skipped twice, or accepted and skipped, passes and is counted twice (S13) | Now |
| 3 | Messages are approved by their text, without the situation. "no place" is said while places are free | Now: every use with its situation. No automatic approval |
| 4 | An interruption passes if any crash follows later, even if it was recorded before the crash | Now |
| 5 | Planned crashes that never happened are not noticed (NoDisturbance, S17) | Now: inconclusive |
| 6 | Times are rounded before they are compared (15.0004 s becomes 15.000), and the crash time is taken from Docker's answer and not from the end of the container | Now |
| 7 | Deductions of 50 and 100 ms without justification. A correct run can fail (R07), a wrong duration can pass (ShortTimer) | Now: at most 2 ms for rounding, launch delay and clock changes measured |
| 8 | Recovery time is measured from a crash that did not end the attempt (27.8 s instead of 30.3 s). The comparison tool counts command ends as saved results | Now |
| 9 | A late acceptance hides waiting time. A saved attempt counts as a start although no command started. A possible reset is judged by one end of the interval only | Now |
| 10 | Two open due times created in one transaction pass. Not every relevant order of concurrent changes is considered | Now: checked at the end of each transaction. An order that can't be proven is inconclusive |
| 11 | The service was connected again at the handover, and the rule against it had been removed after the first runs failed it ([explanation](handover/README.md)) | Now |
| 12 | The program knows only four tables. Missing metadata can look like an empty list (Fifth, S06). Without clock measurements the difference counts as zero (NoClock) | Now: tables are declared per candidate, and missing evidence is inconclusive |
| 13 | `limits.py` was missing in the list of files, and the limits exist twice | Now: one table, complete list with line counts |
| 14 | The built cases X16, X19, X25 and X26 contradict themselves in time | Now: rebuilt. Originals and expected verdicts stay |
| 15 | The API can leave out skipped due times or differ in other fields, and one answer can mix two moments (SilentApiGap) | **Q13**, general comparison of API and database |
| 16 | `architect-review` withdraws its predictions for S02 and S24 | No correction. Original predictions stay on record |
| 17 | The first runs with and without the record ran up to three at once (`architect`) | Done: repeated one at a time by `architect-review` |
| 18 | Nine runs are missing in the run log, g01 and g02 used an older harness, and the program was changed after results were known (`architect`) | Now: list of all such changes. g01 and g02 stay as history and prove nothing about the corrected program |

**Shutdown, database outage or second instance:** none of these findings belongs there.

**About 15:** it can't change a Q08 verdict, because skipped due times are counted from the database, and results, waits, reasons and the confirmation of a pause or deletion stay in Q08.
