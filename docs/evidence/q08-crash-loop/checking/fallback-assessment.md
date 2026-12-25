# Checking program: assessment after the final evaluation

By `architect`, 2026-12-25, from the evaluation `Q08-architect-review-35`. **Decided in entry 488: option 2, figures only.** `architect` shortened the program, so this is not an independent view of it.

## Result of the final evaluation

The program is not frozen. Two conditions failed independently of each other.

- **Size:** `architect-review` counts 941 lines, the limit is 900. Its narrowest count gives 905. The manifest left out 52 lines.
- **Wrong "passed":** four realistic defects pass. `architect` ran the same version on the same copies and got "passed" four times.

| Defect that passes | Rule it breaks | Visible in |
|---|---|---|
| A restart during a pause drops the owed work | Q05 | Database record |
| Two running attempts for one occurrence, saved in one transaction | Q02, Q04 | Database record |
| A command that ran is recorded as "not started" | Q02 | Database record and command record |
| The API shows interrupted work as running | Q02 | API |

Further serious findings: a clock that steps back (29 ms in the sealed case) produces a wrong "failed". The harness stops asking for other schedules once one is waiting, so status texts of some schedules were not seen for up to 76 s, and in C not at all in the first 40 s. Four rebuilt cases still contain impossible restart times.

## What held up

`architect-review` computed the comparison figures independently for six stored and six new pairs of runs and found no difference: saved results, skipped due times, additional attempts, restart times. All 15 deliberately broken services in its new runs failed.

## Options

| | 1. Smaller program as planned (788 lines, older count) | 2. Figures only, program unchanged | 3. Complete verdict by hand |
|---|---|---|---|
| Automatic | Overall verdict without waits, texts, durations | Figures from the database and command records. Every "failed" is a lead to check by hand. **A "passed" is ignored** | Figures |
| By hand | Status texts | Clock steps, owed work in E, every "failed" | Every transaction, debt, wait and text of every run |
| Unverified until Q13 | Durations, waits | Guarantees as a whole, status texts, waits, durations, API | Durations, general API comparison |
| The four defects | Still pass | Not detected in the comparison. Become mandatory tests of the real service | Detected if the reader sees them |
| Defects no longer found automatically | G02, G03, M02, M03, M04, M07, M08, M09, M11, H03 | None are claimed as covered | None are claimed as covered |
| Fair comparison of candidates | No, wrong "passed" remains possible | Yes for the figures, no for an overall verdict | Yes |
| New code | Yes, another change to verdict logic | None | None |
| Work per candidate | 45 runs and the texts | 45 runs. E: 20 runs to read for owed work | At least 30 complete sets before E (`architect-review`) |

45 runs = five for each of A, B, C, D, F and E1 to E4. Calculated from the last recording (116 runs in 64 minutes, in groups of up to three), that is about 25 minutes of machine time per candidate in groups, and about an hour one at a time.

## What the figures can show

With a complete database record and a steady clock: proven saves in the window, the longest time without a saved result, the wait of a first result, additional attempts, skipped due times, restart times, observed overlap and the key of each start. These cover the numerical limits of v7.1. If the clock stepped back near a limit, the figure is inconclusive.

They can't show that a candidate keeps every guarantee. A candidate that meets all figures is therefore **"figures met, guarantees unverified"**, never "passed".

## Consequence for the decision on a mechanism

No acceptance limit and no guarantee changes. The mechanism would be approved with a condition: it counts as verified only when the real service passes the Q13 tests, including one test for each of the four defects above.

**Main weakness:** a mechanism that breaks a guarantee would be noticed only in the real service, so later and with rework.
