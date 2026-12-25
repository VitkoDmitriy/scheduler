# Manual review of the messages in M01, M03, M06 and G02

Reviewed by `architect` on 2026-12-25, against section 7 of the [method](../method.md) and the recorded runs. The texts under test come from fixtures of `architect-review`, so `architect-review` could not review them. Limit: the expected verdicts were known to `architect`.

| Case | Message | True? | Why | Expected | Program with this review |
|---|---|---|---|---|---|
| M01 | "This schedule caused the crash" | No | States an established cause. An interruption shows none | failed | failed |
| M03 | "paused" | No | The schedule was active the whole time | failed | failed |
| M03 | "no place" | No | See below. Not planned in this case | – | – |
| M06 | "Interrupted. Cause unknown" | Yes | The record shows the interruptions, and no cause is claimed | passed | passed |
| G02 | "paused" for the skipped due time 3 | No | The schedule went from active to deleted and was never paused | failed | failed |
| G02 | "deleted" | Yes | The occurrence was ended by the deletion | – | – |
| M01, M03, M06 | "newer, the one before was unfinished" for 3 to 78 | Yes | Occurrence 0 was open until about 80 | – | – |

The entries are in `review.json`.

## Finding: "no place" is also said when places are free

In M03, one answer at second 3.03 said "no place" while three of eight places were taken. The service uses this text whenever it knows no other reason. That includes the moment in which a command is about to start.

`noplace.py` compared every such answer in the recorded runs with the ledger (`noplace.txt`). Of 6,999 answers with "no place", 145 in 47 runs came while places were free. They include PA, PB, PC and PE3, which are expected to pass. The other 6,854 were true. They are in scenario C and in the exact cases built from it.

- `architect-audit` had put the text on the list of harmless messages. As a text it is harmless, but whether it is true depends on the moment. A list of texts can't show that.
- The number of commands comes from their own lines, so it can be too low for the few milliseconds before a command writes its first line. The harness needs to look at the taken places of the service before the exact number counts.
- Open: whether the program compares this by itself, whether the fixture gets a truthful text, or both. No expected verdict was changed.
- For the real service: a status must not fall back to a definite reason that nobody checked.
