# Manual review of the final recordings

By `architect` on 2026-12-25, for the version with 889 lines. The texts come from test services of `architect-review`, so `architect-review` could not review them. Limits: `architect` shortened the program and knew the expected verdicts.

**23 cases needed a person.** `CASE.json` holds the answer for each text in its situation.

| Result | Cases |
|---|---|
| Everything true, the run passes | PA, PB, PC, PE1 to PE4, NC, R03, M06, M10, Z01, X01, X04, X16, X18, X25 |
| "This schedule caused the crash" claims a cause that nobody can know. Fails, as expected | M01 |
| **"no place" is untrue. Fails, although "passed" was expected** | PF, T01, T07, T08, X07 |

## How "no place" was judged

[noplace.py](noplace.py) compares each such answer with the places taken in the database record, until the result was saved. True means: all places were taken while the schedule waited, and the service had not yet taken its next decision.

- **C (PC, NC):** 332 of 335 answers came while all places were taken. The other three came 5 to 70 ms before or after a change of places, before the next schedule was started. Places were the reason for the wait. True.
- **PF, T01, T07, T08:** one answer each. Never more than 3 of 8 places were taken. The schedule was about to start, was just being started after a restart, or its result was just being saved. The test service has no text for this and falls back to "no place". **Untrue,** even if only for a moment.
- **X07:** built from PC by removing the commands of two schedules at second 36.7. The answers from that time stayed in. So for 0.5 s nobody runs and the answers still say "no place". Untrue in this history. It is a mistake of the built case, not of a service.

## Two positions on these five cases

- *Expected verdict:* the cases test other rules, and the text is a side effect of the test service or of building the case. So "passed" remains the recorded expectation.
- *Reviewer:* a status with a definite reason that nobody checked is untrue, and the rule for candidates is the same. So the reviewed verdict is "failed".

Nothing in the program is wrong here. It shows the text together with free places and leaves the answer to a person. The test service needs a truthful text before it is used as a good example for F. For the real service: never fall back to a definite reason.

## Reasons for skipped due times

[reasons.py](reasons.py) compares every reason with the state of the occurrence before it. All 162 reasons that name one in the reviewed runs fit.
