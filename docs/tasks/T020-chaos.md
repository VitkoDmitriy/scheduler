# T020 Chaos mode

**Objective:** find failures that nobody thought of, and never accuse a correct service.

**Decisions:** [Failure checks](../decisions/q13-failure-checks.md).

**Needs:** T012, T014, T018, T026.

**A program of its own:** `npm run chaos -- --seconds 60 --seed 123`, in `test/chaos/`. It uses the tools of the kill test, its own Compose project made from the product's Compose file, HTTP and Docker. No code for it in `src/`, no new dependency of the product.

**What it does**
1. **Faults:** kills the process or the container of the service, commands that fail, hang until their limit or leave processes behind, and one outage of the database. Each kind once early on, then at random.
2. **Changes:** create with a request key, pause, resume, delete. For one schedule one after the other. After a lost answer or a 503 it repeats the request until it is confirmed, and only then judges by the new state.
3. **At the end** the faults stop. Every active schedule completes two more due times. At least one schedule has to be active then. Then all are paused, and when nothing runs, the API is compared with the database. At most one retry per schedule, so that the end takes a limited time.

**Rules**
- Those of the random kill test: every start has an attempt of its own, no overlap, own key and due time, no start after a visible success. **An interrupted attempt may have no line in the ledger,** because its command was perhaps never launched. Any other missing line counts as the kill test counts it.
- At most `retries + 1` saved failures. Interruptions don't count. **A retry that is owed comes,** at least 10 s after the saved end of the failed attempt. **An outage doesn't shorten that:** if the database is back after 4 s, 6 s are left. Only a retry whose time has passed meanwhile can start at once.
- **After a confirmed pause or deletion** the program waits until nothing of this schedule runs, or restarts the service, and only then notes the length of the ledger. Every later start is a violation, after a pause until the first request to resume. It never relies on times that the service reports. If the order is unclear, the case is inconclusive.
- The same request key gives one schedule. Every past due time appears exactly once: accepted, skipped or awaiting.

**Comparison with the database**
- Match by schedule ID, due time and attempt number. **Never by due time alone.**
- All pages, all saved facts, also of deleted schedules, gaps and their reasons, and what a paused schedule holds.
- Nothing changes meanwhile. If something did, compare again after it has settled. A difference that stays is a violation.
- It says nothing about whether commands ran. That comes only from the ledger.

**Results,** also as exit code:

| | When | Exit code |
|---|---|---|
| PASS | Interruption, failed command, retry, outage, confirmed pause and confirmed deletion were all **observed,** not only requested. All rules held | 0 |
| FAIL | A rule was broken, and that is proven. Wins over everything else, also over missing evidence and situations that didn't occur | 1 |
| ERROR | Docker, the program or the evidence didn't work, for example a missing or unreadable ledger | 2 |
| INCONCLUSIVE | Something required didn't occur or can't be judged, although all evidence is there and readable. With the reason | 3 |

**Kept after every run:** seed, settings, versions, timeline of all events and answers, ledger, log of the service. **No variables of schedules and no output of commands.** The seed repeats the choices, not the timing.

**Acceptance criteria**
1. Ten runs with different seeds on the finished service. Report all of them. Explain every result that isn't PASS. Don't repeat a run until it passes.
2. `replay.patch` of `architect-review` and the defect of F2 give FAIL, with the rule and the seed.
3. A ledger that was removed gives ERROR. A run of 1 second gives INCONCLUSIVE.
4. A bug found in the product gets a fixed test and its own commit. Note it in your report, the assignment values such finds.

**Definition of Done:** as in T002.
