Q13 v3, proposal of `architect`. Nothing here is decided. Contains the corrections of `architect-audit` (`Q13-architect-audit-01`, to v1) and `architect-review` (`Q13-architect-review-02`, to v2). Both approved with these corrections.

**What exists already:** the kill test (T006, `6596052`) with fixed and 20 random kills, a printed seed, a ledger that only the commands write, and five deliberate defects. The orderly stop, outages and a second instance are O1 to O12 (Q08-2). Q13 adds only what is missing.

**1. Chaos mode: a program outside the service,** `npm run chaos -- --seconds 60 --seed 123`, in its own Compose project made from the product's Compose file. The service has no chaos switch.
- **Faults:** kills of the service process and of its container, **one** outage of the database per run, commands that fail, exceed their time limit or leave processes behind.
- **Changes:** create with a request key, pause, resume and delete. For one schedule always one after the other. Simultaneous opposite requests stay in the integration tests.
- **After an answer that was lost or a 503** the program repeats the request until it is confirmed. Only then does it judge that schedule by the new state.
- **Rules:** those of the kill test, and in addition:
  - At most `retries + 1` saved failures. Interruptions don't count.
  - **A retry that is owed comes,** also after a command that ended by a signal. Its wait counts from the saved failure. After an outage an overdue one can start at once.
  - After a confirmed pause or delete the program waits until nothing of this schedule runs, or restarts the service, and only then notes the length of the ledger. Every later start is a violation, after a pause until the first request to resume. It never relies on the times that the service reports. Where the order is unclear, the case is inconclusive.
  - The same request key gives the same schedule, never two.
  - Every past due time appears exactly once: accepted, skipped or awaiting.
- **Each kind of fault is caused once early on,** then at random. If a run saw no interruption, failed command, retry, outage, confirmed pause and confirmed delete, it is **inconclusive, not passed.**
- **At the end** the faults stop, and every active schedule has to complete two more due times. Then all are paused, so that the comparison with the database sees a quiet service. At most one retry per schedule, so the end takes a limited time. Longer retries have their own test (T010).
- On a failure the ledger, answers, service log and actions are kept. The seed repeats the choices, not the exact timing. A bug found this way gets a fixed test.

**2. Complete Compose restart: one test.** `down` and `up` with the volumes kept, away for three due times. A command of 3 s has finished and is never repeated. A command of more than 12 s with retries is interrupted, not failed, and repeated with the same key. The service starts before the database is ready. One explained gap, same rhythm, everything from before is still there.

**3. Three fixed tests for what chance hits rarely.**
- *Places:* all are taken, a waiting schedule is paused or deleted, then a place becomes free. Its command never starts.
- *Signal:* a command ends itself with `SIGTERM` once. Its retry comes, with the same key.
- *COMMIT in doubt, with the service alive:* the database saves a start, but the answer never arrives. The command has to run exactly once, as the same attempt. The variant in which the service dies exists already (T006).

**4. API compared with the database: one function,** called at the end of the chaos run while nothing changes. All pages, all stored facts, also deleted schedules. States that exist only for a moment (running, waiting, ended but not saved, blocked) are checked against the ledger by the existing integration tests, not against the database, which doesn't know them.

**5. Crash loop:** one fixed scenario in CI, as soon as the protection is decided (T017).

**6. CI on every push,** GitHub Actions, `ubuntu-latest`: format, types, unit, integration, kill test, Compose restart, 60 s of chaos with a fixed seed. The image is built once. Estimate 10 to 15 minutes one after the other, limit 20. If it takes longer than 10, independent suites run at the same time. On a failure the evidence is uploaded. Deliberate defects and longer chaos runs are started by hand.

**7. Native Linux:** the first CI run is also the first on native Linux. Until it has passed, README says that only Docker Desktop was tested. That needs a push, which the lead engineer decides separately.

**Left out on purpose:** a chaos switch in the service, a second checking program, an own suite for the engine, every restart combined with every fault.

**Main weakness:** a short random run proves little by itself. Moments of a few milliseconds are hit rarely, and an attempt that was saved but never launched looks the same from outside, whatever the reason. The fixed tests carry the guarantee.
