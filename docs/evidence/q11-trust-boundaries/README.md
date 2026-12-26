# What can reach the API and the database?

**On `778e001`, a request with a foreign `Host` could create schedules and read the export, and a command could change the execution history.** The first is closed since [Q11-R1](../../decisions/q11-http-contract.md#host-and-origin-q11-r1). The second is a [documented limitation](../../decisions/q11-http-contract.md#commands-and-the-database).

| | |
|---|---|
| Raised by | A separate audit that the lead engineer had started (`llm-log/independent-audit.md`, entry 3) |
| Tested by | `architect-review` ([notes](check.md), [program](check.py), [output](check.out)) and `architect-audit` ([program](verify_boundaries.mjs), [output](verify_boundaries.out)), separately, on 26 December 2026 |
| Version | `778e001853f17e812815748a5fd660fe05859361`, each in a fresh installation with its own Compose project |

| Observation | Result | Kind |
|---|---|---|
| A foreign `Host` is accepted, also with a matching `Origin` | `GET /export` 200, `POST /schedules` 201 | Confirmed at the service |
| A website uses this through DNS rebinding | Not tried. It depends on the browser and its protection of local addresses | Theoretical risk |
| A cross-site request without preflight, foreign `Origin` | Creation and import: 400 or 415. Pause and resume: 200, but the ID has to be known | Confirmed at the service |
| A command logs in to PostgreSQL with the login from `compose.yaml` | Superuser. It added a false entry to the history and changed the number of the owner, after which the service restarted | Confirmed, a deliberate limitation: commands are trusted |
| A command finds the login in its environment or in that of the service | No | Confirmed |

**To repeat it:** export the version with `git archive`, for `verify_boundaries.mjs` into the folder `app` next to it and for `check.py` into `tree`. The only change to the saved programs is that two absolute paths in `verify_boundaries.mjs` became relative ones.

**After the correction** (`f1d649e`), the tests of [T029](../../tasks/T029-host-and-origin.md) cover the first and the third row, and `reviewer-correctness` found no bypass with about 60 raw requests (`llm-log/architect.md`, entry 1632).
