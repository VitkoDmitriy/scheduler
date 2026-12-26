# T026 Fixed failures and the full Compose restart

**Objective:** the failures that chance hits rarely have a test of their own.

**Decisions:** [Failure checks](../decisions/q13-failure-checks.md), [F1 to F4 and the table about retries](mandatory-checks.md#fixed-failures-q13).

**Needs:** T011, T012, T014. F4 also T018 and T024.

**Work:** one test each for F1, F3 and F4, on the real service. F2 comes with T010. Look first whether an existing test covers a part, and extend that one instead of repeating it. F1 is close to `places.test.ts` and `pause.test.ts`, F3 to `late-commit.test.ts`.

**Constraints**
- F3: the answer is withheld by a proxy between service and database, as in the existing tests. No code for the test in the service.
- F4: `docker compose down` without `--volumes`, then `up`. Containers and network are new, the volumes are the same. The database gets ready after the service: `/healthz` first answers 503, and 200 only once the database is ready.
- F4 compares every schedule and the complete history before and after, with pages. The time without the service is **one** gap only on a schedule for which nothing else changed. A different reason starts a gap of its own.
- When F4 stops the service, the long command still has clearly more than 8 s to go. The test checks that, so that the command is really cut off.

**Acceptance criteria:** the table. Each test fails once with its defect built in. For F2 that is `&& (end.exitCode !== null || end.limitReached)` in the condition for a retry in `saveResult`.

**Not included:** chaos mode (T020).

**Definition of Done:** as in T002.
