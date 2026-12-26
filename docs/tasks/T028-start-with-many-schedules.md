# T028 The start copes with every possible number of schedules

**Status:** DONE. Approved by the lead engineer on 26 December 2026 (`llm-log/architect.md`, entry 1554, and entry 1570 for step 4)

**Finding:** QA-14-01, ENG-10. [Measurements](../evidence/q14-many-schedules/README.md)

**Now:** `recordInterruptions` (`src/runs.ts`) locks all schedules, calculates the next due times again and records the interruptions in one transaction. PostgreSQL ends it after 5 s, nothing stays, and `recover()` begins from zero.

## What to build

1. **First renew the next due times, in pages.** Each page is a `Database.transaction` of its own: lock the next schedules by ID with `for update` (cron, not UTC, not deleted, paused ones too), and only then calculate from the locked rows, strictly after `decided_until`. Save only what differs, commit.
2. **Go on after the last processed ID,** also if nothing of the page changed, but only once the COMMIT is confirmed. A page that fails, or whose answer is lost, is repeated. The ones before it are not. A new process begins with the first page.
3. **Then record the interruptions as today,** in one transaction with the lock on all schedules, without the renewal. If it fails, only this is repeated.
4. **In that transaction, save the new state of all interrupted schedules with one statement** instead of one for each. All values as lists with `unnest`, like in `renewNextDueTimes`: that is one parameter for each column, whatever the number, so the limit of PostgreSQL (65,535) plays no role. If the same statement also serves the places that save a single schedule, the list of columns exists only once. The rules in `src/crash-loops.ts` don't change.
5. **Nothing else changes:** 503 until both are done, no start, no acceptance, no sign of life before. The 5 s, the maximum and the decisions about interruptions stay. No new setting, no saved progress, no new dependency.

**Size of a page:** so that a page takes well under a second with a tenth of a processor. Name the measurement.

## Why this order

- The renewal comes before the new life of the service, so its duration doesn't use up a wait that begins with this start. A wait from an earlier crash has a fixed end and goes on meanwhile, as before.
- All interruptions are judged together. In pages, two suspects would both be charged, instead of sparing the one that ran longer.
- Reading only after the lock: a success that an earlier process is still saving must be seen.

## Checks

| Situation | Expected |
|---|---|
| 29,999 schedules, a quarter of a processor for the service, nothing changed | Ready. On `7768e6a` it isn't |
| The same, every next due time has to be changed | Ready, all due times right |
| The service is killed between two pages, and in a page | Ready after the next start, no schedule left out, no key changed |
| The answer to the COMMIT of a page is lost | Repeated without effect |
| New time zone data, the changed schedules lie on different pages | As `cron.test.ts` requires today, paused schedules too |
| Interrupted runs, also with a planned stop before | Judged as before, no strike counted twice |
| Ownership lost between two pages | The old service saves nothing more |
| Killed several times during the recovery | Ready in the end. No interruption and no skipped range counted twice, no owed work lost, no success repeated |
| A command is due during the recovery | It starts only after both steps are done |
| Schedules on both sides of a page boundary: the last one of a page, the first one of the next, and exactly one full page | All due times right |

| Several interrupted schedules saved together, each with other values: with and without a wait, with earlier interruptions, spared and charged | Each keeps exactly its own values, as if saved one by one. No value lands at another schedule, empty stays empty |
| No interrupted schedule, exactly one, and 29,999 (`qa`) | All saved, or nothing to do |
| The service is killed before the COMMIT of the interruptions | None of them is saved, and the next start saves all of them once |

**The regression test must not depend on how fast the machine is.** For example: a trigger in the database of the test makes each saved row take a fixed time, so that all rows together need more than 5 s, and one page far less. The old version then never gets ready, on any machine. It has to fail on `7768e6a` for exactly this reason. The large measurement with little processor time is done by `qa`, not in CI.

Existing tests that must stay unchanged: `cron`, `crash-loop`, `late-commit`, `ownership`, `test/kill`.

## Result

- **Commits:** `5562932` the change, `d9bce29` a stronger test. Pages of 100 schedules.
- **Review:** `reviewer-correctness`, no defect. It found that the test for several interrupted schedules didn't notice swapped values in three columns. That is what the second commit closes.
- **Measured by `qa`:** ten starts with 29,999 schedules, two of them killed on purpose. PostgreSQL ended no transaction, and the other eight got ready at the first try. [Before and after](../evidence/q14-many-schedules/README.md#before-and-after-the-correction).
- **Not reached:** the goal of well under a second for a page. The slowest took 0.9 s with `qa` and 1.2 s with `reviewer-correctness`, both with a tenth of a processor for service and database. Half of the pages took about 0.1 s or less.
- **Left as it is:** deleted schedules whose commands were interrupted are still finished one by one, and `/healthz` can answer late after many missed due times. Both are in the known limits.
