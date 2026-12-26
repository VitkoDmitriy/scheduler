# Failure checks (Q13)

## What was proposed

- **Chaos mode:** a switch inside the service, or a separate program that disturbs the real service from outside (chosen).
- **What proves the guarantees:** random runs, or fixed tests with random runs in addition (chosen).

## What we will do

**The fixed tests carry the guarantees.** They run on their own, without the chaos mode. `npm run test:all` runs everything that is required, including the kill test.

| Check | What it adds |
|---|---|
| **Kill test** (Q02) | The promise of the assignment, with evidence that the service can't influence |
| **Regression tests V1 to V4** | The four defects that the checking program of Q08 missed. [Which test finds which](../tasks/mandatory-checks.md#which-test-finds-which-defect) |
| **Three fixed failures** | A place becomes free after a pause or a deletion. A command ends by a signal and has to be retried. A start is saved, but the answer of the database never arrives |
| **Full Compose restart** | `down` and `up` of everything, with the volumes kept: schedules, history, owed work, planned retries and paused schedules are all still there and go on correctly |
| **Chaos mode** | Combinations that nobody thought of |

**Chaos mode** is a program of its own, `npm run chaos`. It starts the service with the Compose file of the product and disturbs it only through HTTP and Docker. The service contains nothing for it.

- It kills the service, makes commands fail, hang and leave processes behind, stops the database, and creates, pauses, resumes and deletes schedules.
- Seed, settings and a timeline of all events are always kept. The seed repeats the choices, not the exact timing.
- At the end, the definitions, states, histories and outputs that the API shows are compared with the database, but not what it works out for the moment, such as `blocked` or `isSuspect`. The comparison goes by schedule, due time and attempt number, never by due time alone. **Agreement of the two proves nothing about the commands.** That comes from the file which only the commands write.

| Result | Meaning | CI |
|---|---|---|
| **PASS** | The required situations occurred, and all rules held | Green |
| **FAIL** | A rule was broken | Red |
| **INCONCLUSIVE** | A required random situation didn't occur or can't be judged, although everything worked | Green, with a visible warning, seed and reason |
| **ERROR** | The program, Docker or the evidence didn't work | Red |

A broken rule always wins over everything else, and an error over "inconclusive". Nothing is repeated until it passes.

**CI** runs on every push: installation from the lockfile, format, types, build, all tests above and 60 s of chaos, on native Linux. What a failure needs for its explanation is kept, without variables of schedules and without the output of commands.

## Why

The lead engineer approved the separate program and required the four results, the comparison by identity, and fixed tests that don't depend on chance.

The team's analysis:

- A switch in the service would put dangerous code into the product.
- 60 random seconds rarely hit a moment of a few milliseconds, so they can't prove a guarantee.
- **The first draft would have accused a correct service.** Recoveries add attempts beyond the number of retries, a pause can be saved although its answer was lost, and a command can write its first line just after a pause was confirmed.
- `architect-review` built a service that forgets the retry after a signal, and no test noticed it. **The product doesn't have this defect,** and now it has a test for it.

**Limitations we accept:** an attempt that was saved but never started looks the same from outside, whatever the reason. Chance finds rare moments only sometimes. **Native Linux counts as tested once a run on GitHub has passed completely.** The [second run on GitHub](../evidence/q13-failure-checks/ci/README.md) ran there: the kill test and the deliberate defects passed, six integration tests failed. The logs point to tests that were too strict for a slower machine, for three of them as proven, for three as likely. All are corrected, but haven't run there again. A complete run covers process limits and user numbers, owners and rights of files, the clean-up of detached processes, and the kill test.

## How it will be checked

Each fixed test has to fail once with its defect built in. For the chaos mode, two defective services have to give FAIL, a missing evidence file ERROR, and a run without a required event INCONCLUSIVE. **All of that has been shown:** [results of the chaos mode](../evidence/q13-failure-checks/chaos.md).
