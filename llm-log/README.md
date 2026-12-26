# Working with AI

This project was designed, implemented and tested by AI agents under the direction of one person, the **lead engineer**, who is the author of this submission. The agents researched, proposed, programmed and reviewed. The lead engineer made every architectural decision; routine implementation choices were delegated.

This page is the entry point. It shows eight decisions in which the lead engineer rejected, changed or added to a recommendation, with links to the original messages. The logs are append-only and include failed attempts and corrections. The few [known gaps](commits.md#q14) are listed in the index.

## Reading the logs

- Every message has a numbered heading, `## <number> | <UTC time> | <from> -> <to>`. The numbers below are entry numbers in [architect.md](architect.md), unless another file is named. The file is too large for GitHub to render, so clone the repository and search for a heading, for example:

  ```sh
  grep -n -A 40 '^## 224 |' llm-log/architect.md
  ```

- `HUMAN` marks what the lead engineer sent, copied as sent. **It does not mean that every word was written by hand.** Prompts may contain wording drafted with an AI model, and the logs do not mark which. What can be traced to the lead engineer is the decision, not the authorship of a sentence.
- [commits.md](commits.md) is the index: every decision with its prompts, reviews, evidence and commits, a list of the agents and their models, and the known gaps of the logs.

## Selected decisions

### 1. Crash recovery without overlap, and without a limit on attempts

- **Problem:** after a crash, nobody knows whether a command has done its work.
- **AI recommendation (43):** at-least-once execution with four promises. The overlap of two copies after a crash was listed as a known drawback, and nothing prevented it.
- **Decision (44):** at-least-once accepted as the preferred direction, the proposal not approved yet. "I want a new attempt for a due time to start only after the previous attempt's process is confirmed gone." Unlimited recovery was questioned too, and so was the obvious remedy: with a limit of three attempts, three crashes before the command starts "could leave us with zero actual executions".
- **Next round (50, 51):** the revised proposal added a recovery queue. It was not approved either: "Do not introduce additional mechanisms without demonstrating why a simpler approach is insufficient."
- **Outcome (61, 62):** approved with conditions: the simplest rule, no overlap and no limit. Protection against crash loops became a separate question with acceptance criteria of its own. [Decision Q02](../docs/decisions/q02-execution-guarantee.md), commit `8705d3e`.

### 2. Skipping missed runs must not contradict the guarantee

- **Problem:** which due times run after downtime.
- **AI recommendation (82):** run only the latest missed due time and skip the older ones. An existing acceptance criterion conflicted with this rule, and the recommendation was to leave the criterion unchanged for the time being.
- **Decision (83):** the rule approved in principle, with a contradiction to resolve first. The guarantee was worded as if each due time got attempts, although under the new rule most missed ones would never start. The lead engineer asked to "define the point at which the service takes responsibility for an occurrence". The conflicting criterion had to be revised immediately, since it "could force us to implement behavior we have explicitly rejected".
- **Outcome (95, 96):** the notion of an *accepted* due time, on which the whole guarantee now rests. [Decision Q03](../docs/decisions/q03-missed-and-overlapping-work.md), commits `bd1a18e` and `8022b23`.

### 3. A commit without confirmation is not a rollback

- **Problem:** the service can die, or lose its connection, while PostgreSQL is still committing.
- **AI recommendation (122):** a retry policy with 0 to 5 retries. It did not say what happens when the outcome of a transaction is unknown.
- **Decision (123):** the retry policy approved, and the gap named: "An unconfirmed COMMIT must never be treated as proof of rollback." and "A timeout must never authorize another execution while the previous transaction may still commit."
- **Outcome (138, 139):** the check exposed a missing rule. Every decision now locks the schedule first and only then reads its state. [Decision Q04](../docs/decisions/q04-retries.md), commit `2bd0c98`.

### 4. Building the engine, although the experiments named no winner

- **Problem:** use an existing engine, or build a small one.
- **AI recommendation (181):** build. The team's own prototype, pg-boss, DBOS and Temporal had all passed the same twelve failure scenarios.
- **Decision (182):** building approved conditionally, but not on the strength of the tests: "The experimental results alone do not establish a winner." The final comparison had to be verified independently, and conditions for reopening the decision had to be written down.
- **Outcome (193, 195):** the verification found three mistakes in the prototypes for DBOS and Temporal. They were corrected and attributed to the team's own code, not to the engines. The lead engineer confirmed the decision for operational reasons: a single instance, state in our own tables, and many scheduling rules that have to be written either way. [Decision Q06](../docs/decisions/q06-engine.md), commit `86c6fdb`.

### 5. Good latency figures that hid skipped work

- **Problem:** what happens to due times while all places for running commands are taken.
- **AI recommendation (223):** accept a due time only once a place is free. In its test, starts were then at most 2.6 seconds late instead of 6 to 9, measured from the due time that was chosen.
- **Decision (224):** the direction supported, the proposal not approved. Choosing the latest due time after the wait "can make measured launch latency appear smaller simply because older due times were skipped". Both policies had to be compared under the same load, with separate figures for waiting, skipped and completed work. For the default time limit, neither the recommended six hours nor the alternative of 30 minutes was considered sufficiently justified.
- **Outcome (240, 241):** the longest wait for a start was practically the same, and the recommended policy could lose waiting work in a crash. Due times are now accepted immediately, and an attempt is created only when a place is free. The time limit became one hour. [Decision Q07](../docs/decisions/q07-running-commands.md), commits `833a53a` and `b69a83e`.

### 6. An acceptance criterion that a harmful service would have passed

- **Problem:** when is protection against crash loops good enough? The criterion was to be fixed before any mechanism was measured.
- **AI recommendation (274):** limits on delay and progress for the healthy schedules.
- **Decision (275):** not final. "A protection mechanism must not pass the evaluation simply by indefinitely postponing problematic work". A deliberately defective service had to prove that the criterion notices this.
- **Next round (301, 302):** two such services confirmed the gap, and the criterion was corrected. The lead engineer then pointed out that it still missed a pattern which the analysis had already described: a schedule that is due every three minutes, crashes the service on each first attempt and succeeds on recovery. That would allow about 480 crashes a day, while a healthy ten-minute command never completes.
- **Outcome:** [Q08-1](commits.md#q08-1), commit `7a7166d`. The protection that was finally chosen has a [known exception](../docs/decisions/q08-crash-loops.md), which the lead engineer accepted explicitly (741).

### 7. A missed performance target as a warning, with hard limits next to it

- **Problem:** the real service missed a 17-second target once under load, after an incorrect estimate by `architect`.
- **AI recommendation (819):** keep the target, and show a miss as a warning in CI instead of a failure.
- **Decision (860):** approved, with conditions that prevent the warning from hiding a real regression: a separate hard limit, every correctness check still mandatory, and a negative test which proves that disabled protection fails the build. "Do not invent a comfortable threshold merely to obtain a green build."
- **Outcome (865, 882):** 25 seconds and 5 to 10 crashes as hard limits, chosen and justified by the team. [Decision Q08](../docs/decisions/q08-crash-loops.md), commit `51ca8a4`.

### 8. Protecting the local API from websites

- **Problem:** the API has no authentication and accepted every `Host` header. A website might have used that through DNS rebinding; whether a browser allows it was not tested.
- **AI recommendation (1627):** `architect` recommended a check of `Host` only. `architect-review` had also asked for a check of `Origin`.
- **Decision (1628):** both checks, without new configuration, and proof that rejected requests change nothing. The access that commands have to the database was accepted as a documented limitation of this version.
- **Outcome:** [Decision Q11-R1](../docs/decisions/q11-http-contract.md#host-and-origin-q11-r1), commits `af0b32c`, `f1d649e` and `a8461d1`.

## What did not work

Failed attempts are part of the logs. The most instructive ones:

- **A checking program for the crash-loop experiments failed its own verification repeatedly.** In the end, only its figures were used. Its positive verdicts were ignored, and reported failures were checked by hand (394, 460, 487, 488).
- **The first three runs on GitHub failed.** No fault of the service was found, but several tests had assumed a fast machine ([record](../docs/evidence/q13-failure-checks/ci/README.md)).
- **A late review found that the service could not start with very many schedules** and little processor time. The lead engineer approved the fix on the condition that a critical transaction was measured first. The measurement showed that it could exceed its time limit, and a second change was approved for that (1554, 1562 to 1570).

[commits.md](commits.md#where-to-start) lists more of them.
