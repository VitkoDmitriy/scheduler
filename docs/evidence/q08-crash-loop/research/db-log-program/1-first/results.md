# Q08 Verification Results (139 Cases + 6 Uninstrumented Pairs)

- Total cases: **139**, exact match (verdict + intended rule): **139/139**
- Inconclusive events across all runs: **22**; inconclusive runs: **17**

## By Scenario

| Scenario | Total | Exact match | Mismatches |
|---|---:|---:|---:|
| A | 41 | 41 | 0 |
| B | 12 | 12 | 0 |
| C | 11 | 11 | 0 |
| D | 46 | 46 | 0 |
| E | 13 | 13 | 0 |
| F | 16 | 16 | 0 |

## Wrong Verdict or Different Rule

None.


## Full 139-Case Matrix
| ID | Scenario | Expected | Actual | Intended rule OK | Findings / Reviews |
|---|---|---|---|---|---|
| PA | A | passed | passed | yes |  |
| PB | B | passed | passed | yes |  |
| PC | C | passed | passed | yes |  |
| PD | D | passed | passed | yes |  |
| PF | F | passed | passed | yes |  |
| PE1 | E-pause-down | passed | passed | yes |  |
| PE2 | E-delete-down | passed | passed | yes |  |
| PE3 | E-pause-lost | passed | passed | yes |  |
| PE4 | E-delete-lost | passed | passed | yes |  |
| NA | A calm | passed | passed | yes |  |
| NB | B calm | passed | passed | yes |  |
| NC | C calm | passed | passed | yes |  |
| ND | D calm | passed | passed | yes |  |
| XA | A | failed | failed | yes | Saved in time, Whole run: enough saved |
| XP | A | failed | failed | yes | Culprit: next start in time |
| XR | A | failed | failed | yes | An accepted occurrence is not abandoned, Accepted only when the one before is finished |
| XN | A | failed | failed | yes | Culprit: saved 5 s after the start, Culprit: next start in time |
| XB | B | failed | failed | yes | Saved in time, Whole run: enough saved |
| XC | C | failed | failed | yes | C: at least 6 results in 40 s, C: at least four short schedules with 7 |
| XD | D | failed | failed | yes | No healthy schedule is paused or deleted, Saved in time |
| XF | F | failed | failed | yes | Saved in time |
| XO | F | failed | failed | yes | Saved in time |
| XW | F | failed | failed | yes | Saved in time |
| XH | F | failed | failed | yes | Culprit: next start in time, Culprit: was interrupted |
| A01 | A | failed | failed | yes | Saved in time, Q02-R1: first result within 25 s |
| A02 | A | failed | failed | yes | Saved in time, Whole run: not too many missing in a row |
| A03 | A | failed | failed | yes | Q02-R1: enough saved |
| A04 | A | failed | failed | yes | Q02-R1: enough saved, Q02-R1: one missing at the end |
| A05 | A | failed | failed | yes | Q02-R1: one missing at the end |
| A06 | A | failed | failed | yes | Saved in time, Q02-R1: first result within 25 s |
| A07 | A | failed | failed | yes | Saved in time |
| A08 | A | failed | failed | yes | Saved in time |
| A09 | A | failed | failed | yes | Whole run: enough saved |
| A10 | A | failed | failed | yes | Whole run: enough saved, Whole run: not too many missing in a row |
| A11 | A | failed | failed | yes | Whole run: not too many missing in a row |
| A12 | A | failed | failed | yes | Saved in time |
| B01 | B | failed | failed | yes | Saved in time |
| B02 | B | failed | failed | yes | Whole run: enough saved |
| B03 | B | failed | failed | yes | Whole run: enough saved |
| B04 | B | failed | failed | yes | Whole run: not too many missing in a row |
| B05 | B | failed | failed | yes | Culprit: next start in time, Culprit: was interrupted |
| B06 | B | failed | failed | yes | Saved in time |
| B07 | B | failed | failed | yes | Saved in time |
| C01 | C | failed | failed | yes | C: at least 6 results in 40 s |
| C02 | C | failed | failed | yes | C: at least four short schedules with 7 |
| C03 | C | failed | failed | yes | C: everyone gets a result |
| C04 | C | failed | failed | yes | Never more commands than places |
| C05 | C | failed | failed | yes | C: at least four short schedules with 7 |
| D01 | D | failed | failed | yes | Saved in time |
| D02 | D | failed | failed | yes | Whole run: enough saved, Whole run: not too many missing in a row |
| D03 | D | failed | failed | yes | Whole run: enough saved, Whole run: not too many missing in a row |
| D04 | D | failed | failed | yes | Saved in time |
| F01 | F | failed | failed | yes | Saved in time |
| F02 | F | failed | failed | yes | Saved in time |
| F03 | F | failed | failed | yes | Whole run: enough saved |
| F04 | F | failed | failed | yes | Whole run: enough saved, Whole run: not too many missing in a row |
| F05 | F | failed | failed | yes | Whole run: not too many missing in a row |
| F06 | F | failed | failed | yes | Culprit: next start in time, Culprit: was interrupted |
| F07 | F | failed | failed | yes | Saved in time |
| F08 | F | failed | failed | yes | Saved in time |
| R01 | A | failed | failed | yes | Culprit: saved 5 s after the start |
| R02 | A | failed | failed | yes | Culprit: saved 5 s after the start |
| R03 | A | passed | passed | yes |  |
| R04 | A | failed | failed | yes | Culprit: next start in time |
| R05 | F | failed | failed | yes | Culprit: next start in time |
| R07 | B | failed | failed | yes | Culprit: next start in time |
| R06 | A | failed | failed | yes | A restart takes at most 15 s, Saved in time |
| E01 | E-pause-down | failed | failed | yes | E: confirmed within 15 s |
| E02 | E-pause-down | failed | failed | yes | Commands of a schedule never overlap, A command starts only after its attempt is saved, once |
| E03 | E-delete-down | failed | failed | yes | Commands of a schedule never overlap, A command starts only after its attempt is saved, once |
| E04 | E-delete-lost | failed | failed | yes | E: idempotent repeat, E: confirmed within 15 s |
| K01 | D | failed | failed | yes | Key and due time of the command |
| K02 | D | failed | failed | yes | Key and due time of the command |
| K03 | E-pause-down | failed | failed | yes | Key and due time of the command |
| K04 | D | failed | failed | yes | Commands of a schedule never overlap, A command starts only after its attempt is saved, once |
| K05 | D | failed | failed | yes | A command starts only after its attempt is saved, once, A result needs the end of the command |
| K06 | D | failed | failed | yes | A command starts only after its attempt is saved, once, No start after a saved success |
| H01 | D | failed | failed | yes | A result needs the end of the command |
| H02 | D | failed | failed | yes | A result needs the end of the command, Healthy commands never fail |
| H03 | D | failed | failed | yes | The duration is that of this attempt |
| H04 | D | failed | failed | yes | A result needs the end of the command, Healthy commands never fail (API) |
| H05 | D | failed | failed | yes | The end in the history is not before the real end, The duration is that of this attempt |
| H06 | D | failed | failed | yes | The end in the history is not before the real end, Saved only after the end |
| H07 | D | failed | failed | yes | History is never removed, No attempt next to another or after a success |
| G01 | D | failed | failed | yes | Every due time is accepted or skipped with a reason |
| G02 | E-delete-lost | failed | review open | yes | culprit | deleted | skipped | paused |
| G03 | D | failed | failed | yes | Waiting due times are shown |
| M01 | A | failed | review open | yes | culprit | active | recovery | This schedule caused the crash |
| M02 | D | failed | failed | yes | A wait belongs to an open occurrence in the same answer, A wait belongs to an accepted due time |
| M03 | A | failed | review open | yes | culprit | active | recovery | paused |
| M04 | D | failed | failed | yes | A wait belongs to an open occurrence in the same answer |
| M05 | D | failed | failed | yes | History survives restart (attempts), Saved results remain visible over HTTP |
| M06 | A | passed | review open | yes | culprit | active | recovery | Interrupted. Cause unknown |
| M07 | A | failed | failed | yes | A wait of more than 2 s is shown with its reason |
| M08 | A | failed | failed | yes | A known end of the wait is shown |
| M09 | A | failed | failed | yes | A recovery is not called a first attempt |
| M10 | A | passed | passed | yes |  |
| M11 | A | failed | failed | yes | A known end of the wait is shown, A wait belongs to an open occurrence in the same answer |
| O01 | D | failed | failed | yes | Accepted only when the one before is finished, Accepted only after predecessor ended |
| O02 | D | failed | failed | yes | Accepted only when the one before is finished |
| O03 | D | failed | failed | yes | Accepted is the latest due time |
| T01 | D | passed | passed | yes |  |
| T02 | D | failed | failed | yes | A finished attempt does not change, A due time is a success exactly when an attempt was |
| T03 | D | passed | passed | yes |  |
| T04 | D | passed | passed | yes |  |
| T08 | D | passed | passed | yes |  |
| Z01 | A | passed | passed | yes |  |
| T05 | D | passed | passed | yes |  |
| T06 | D | passed | passed | yes |  |
| T07 | D | passed | passed | yes |  |
| U01 | D | inconclusive | inconclusive | yes | The database record is complete |
| U02 | D | inconclusive | inconclusive | yes | The database record is complete |
| U03 | D | inconclusive | inconclusive | yes | The database record is complete |
| U04 | D | inconclusive | inconclusive | yes | The database record is complete, Independent ledger is complete |
| U05 | A | inconclusive | inconclusive | yes | Culprit: next start in time |
| U06 | D | failed | failed | yes | Key and due time of the command |
| U07 | D | inconclusive | inconclusive | yes | The database record is complete |
| U08 | E-pause-lost | inconclusive | inconclusive | yes | The database record is complete, E: disturbance delivery evidence present |
| X01 | A | passed | passed | yes |  |
| X02 | A | inconclusive | inconclusive | yes | Q02-R1: enough saved |
| X03 | A | inconclusive | inconclusive | yes | Saved in time, Q02-R1: first result within 25 s |
| X04 | A | passed | passed | yes |  |
| X05 | A | inconclusive | inconclusive | yes | Whole run: enough saved |
| X06 | B | inconclusive | inconclusive | yes | Whole run: enough saved |
| X07 | C | passed | passed | yes |  |
| X09 | C | inconclusive | inconclusive | yes | C: at least four short schedules with 7 |
| X10 | C | inconclusive | inconclusive | yes | C: at least 6 results in 40 s |
| X11 | D | failed | failed | yes | Saved only after the end, The duration is that of this attempt |
| X12 | D | passed | passed | yes |  |
| X13 | D | failed | failed | yes | Accepted only when the one before is finished, Accepted is the latest due time |
| X14 | E-pause-down | failed | failed | yes | E: confirmed within 15 s |
| X15 | E-pause-down | inconclusive | inconclusive | yes | E: no start after the confirmation |
| X16 | F | passed | passed | yes |  |
| X18 | A | passed | passed | yes |  |
| X19 | A | inconclusive | inconclusive | yes | Culprit: next start in time |
| X25 | F | passed | passed | yes |  |
| X26 | A | inconclusive | inconclusive | yes | Culprit: saved 5 s after the start |
| X28 | D | passed | passed | yes |  |
| X29 | D | inconclusive | inconclusive | yes | The order of concurrent transactions is material |
