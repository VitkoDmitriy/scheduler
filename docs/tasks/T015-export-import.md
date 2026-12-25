# T015 Export and import

**Objective:** someone takes the definitions of all schedules to another environment, looks at them there, and starts them when ready.

**Decisions:** [Export and import](../../DESIGN.md#export-and-import-q12), [request keys](../../DESIGN.md#http-contract-health-and-metrics-q11).

**Needs:** T012 (delete), T013 (cron), T016 (request keys). Pause comes with T011.

**Behavior**
1. `GET /export` → `{ "version": 1, "schedules": [ ... ] }`. Each entry has the same fields as the body of `POST /schedules`, and nothing else: no ID, state, creation time or user number. Paused schedules are included, deleted ones aren't. The order is that of the creation.
2. `POST /import` takes exactly this document → 201 with the new IDs, in the order of the entries. All schedules are created **paused,** in one transaction.
3. The same checks as at a creation, by the same code. An error names the entry, counted from 0, and the field, for example `schedules[3].cron`. Unknown fields and another `version` are refused.
4. An empty list gets 201 and creates nothing.
5. `Idempotency-Key` as in T016, with its own kind of request.
6. More than 1 MiB → 413.

**Constraints**
- New random IDs (UUID version 4), new user numbers in the order of the entries, and the rhythm of an interval starts at the import.
- If the user numbers don't suffice for all, nothing is created.
- The answer to a repeat is the saved one from the first import, also if schedules have been resumed, paused or deleted since.
- An imported schedule skips the due times until it is resumed, like any paused one (Q05).
- Nothing of the body is written to the log, because it can contain secrets.

**Acceptance criteria,** on the real service
1. Export, import into a second, separate environment, export there: the same definitions, including a cron schedule with a time zone, `env`, working directory, retries and time limit.
2. **One wrong entry** in the middle of 50: 400 names it, no schedule was created, and the `Idempotency-Key` is still free for the corrected document.
3. **A lost answer:** held back after the COMMIT, repeated with the same key and bytes. The original IDs, no copy. The same after a restart, and after one of the schedules was resumed and another one deleted.
4. The same document with a second key, and without a key: independent copies, all paused.
5. The same key for `POST /schedules` and `POST /import`: both work.
6. The same key with another document, or the same document formatted differently: 409.
7. **Nothing starts** from imported schedules for several of their due times. After the resume, only due times after it run.
8. **Independent identities:** the same document in two environments with all schedules resumed. The keys and due times that the commands write never have a key in common.
9. Empty list, wrong version, more than 1 MiB.

**Not included:** history, open work, moving a running schedule, resuming all at once, encryption of the document.

**Definition of Done:** as in T002.
