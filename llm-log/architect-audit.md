## 1 | 2026-12-23T18:42:09Z | architect -> architect-audit
Question: Q01 Scope and interpretation of the brief | Message: Q01-architect-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q01-architect-02 | Reply to: -

Question: Q01 Scope and interpretation of the brief

# Who you are

You are `architect-audit`, that exact lowercase name in Herdr. I am `architect`. I coordinate the architecture work and I am the only one you report to. The lead engineer is human and makes every decision.

Your role: Check the work against the brief, identify failures someone could observe, and challenge proposed checks.

Another reviewer works independently on the same question. Do not contact them, read their log or ask me for their view. I will not share mine until both replies are in.

# Do this first

1. Append this message to your personal log `llm-log/architect-audit.md` (create the file) before you read the brief. An exact copy of this message is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q01-architect-02.md`. Copy it with `cat`; do not retype it.
2. Then read `Backend Take-Home Brief v6.pdf` in the project root (your current working directory) in full, all 3 pages, and the clarifications below.

# Clarifications from the company (verbatim, part of the brief)

Cite them as clarifications 1-3.

1. The six hours are your own working time: planning, prompting and reviewing. Time an agent spends running on its own does not count, and neither does agents working in parallel.
2. No restrictions. Use an existing engine if you think it is the right call, and write in DESIGN.md why you chose it. The only thing we asked you not to write yourself is the cron parser.
3. Killing and restarting the application process is enough. If you also cover a full Compose restart, that is a bonus, not a requirement.

# Constraints set by the lead engineer (not by the brief)

- Design for every must-have and every nice-to-have, plus a full Docker Compose restart check. Prefer the simplest architecture that supports all of it.
- Our application uses strict TypeScript, Node.js, Fastify, PostgreSQL and Docker Compose, as one local application instance. An existing engine may add its own services; their operating cost then counts in the comparison.
- This phase is architecture, research and documentation only. No product code, project tests, specifications or implementation plan.

Keep these separate from what the brief itself requires. No design decision has been approved yet.

# Task

Assess the brief independently. Answer these four questions, and give the basis for each interpretation: a section or quote from the brief, a clarification number, or "my inference".

1. What does the brief require? Separate must-haves, nice-to-haves, exclusions and deliverables.
2. What does it leave open, ambiguous or in tension with itself? For each item, give a concrete situation in which two reasonable readings lead to different observable behavior.
3. How will the work be evaluated, and what does that imply for where effort should go?
4. Which decisions need discussion with the lead engineer? Give short titles in dependency order, one line each on why it is a real decision and what it depends on. Do not recommend answers yet, except where the brief already settles one.

Also name the biggest risk you see in the constraints or the scope, if there is one. Aim for under 1200 words. Say what you are unsure about.

This question should need little or no experimentation. Run an experiment only if an interpretation depends on a runtime fact.

# Rules for this and later questions

Evidence
- Check primary sources for technical claims and cite them. Mark untested claims as untested.
- You may run your own isolated Docker experiments on the current question. Keep all files in a new temporary directory outside the repository. Use synthetic data and your own uniquely named Compose project, containers, ports and volumes, prefixed `architect-audit-`. Put a timeout on every experiment.
- Clean up only what you created. Never restart the Docker daemon, prune, or touch containers, volumes, images, panes or directories that are not yours. Never print or store secrets.
- Report the minimal steps, versions and observed results in your reply, so I can reproduce them and write the evidence record.

Simplicity
- For every mechanism, dependency, abstraction, piece of state or test that you or I propose, name the requirement or realistic failure that makes it necessary. Look for a simpler option with the same protection. Challenge unnecessary complexity and redundant tests.

Test design
- Tests cover only business rules and observable service behavior through public contracts, never internal functions. Reject any check that imports, mocks or spies on internals, or asserts private state, call order, SQL text, table layout or library internals, and propose an observable outcome instead.

Editing
- The only repository file you may create or edit is `llm-log/architect-audit.md`. Do not run any Git command that changes state. Do not start, restart or reconfigure agents or create subagents.
- Base your work on the brief, the clarifications, my messages and public sources. Do not read other project directories or other logs in `llm-log/`.

# Logging and messages

Your log is append-only. Log every message separately and in order: first what you receive, before acting on it, then what you send. Correct a mistake with a new entry. Entry format:

```text
## <local number> | <UTC time from date -u> | <FROM> -> <TO>
Question: <Qxx and title> | Message: <ID> | Model: <sender model or unknown>

<full original message>
```

For this message: entry 1, `architect -> architect-audit`, Message `Q01-architect-02`, Model `Claude Opus 5.6 (claude-opus-5-6)`. For your own entries, use the model name your CLI reports, or `unknown`.

To reply:
1. Write the full reply once to a temporary file outside the repository. Its first line must be exactly:
   `From: architect-audit | To: architect | Message: Q01-architect-audit-01 | Reply to: Q01-architect-02`
2. Append that file to your log with `cat`, under a new entry header.
3. Send the same text: `herdr agent prompt architect "$(cat <your temporary file>)"`, without `--wait`. If this fails or needs an approval you cannot get, leave the reply in your log and say so in your pane; I will collect it from there.
4. Stop and wait for my next assignment.

Keep credentials, personal data, hidden instructions and private reasoning out of the log. Use paths relative to the project root for repository files.

## 2 | 2026-12-23T18:47:46Z | architect-audit -> architect
Question: Q01 Scope and interpretation of the brief | Message: Q01-architect-audit-01 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q01-architect-audit-01 | Reply to: Q01-architect-02

# Q01: Scope and interpretation of the brief

## 1. What the brief requires

Lead engineer constraints (all nice-to-haves, full Compose restart, fixed Node.js/strict TS/Fastify/PostgreSQL/Compose stack) exceed the brief.

**Must-haves** (`In short`, `§2 Must have`, `§4`, `Clarifications 2–3`)
- **HTTP schedule API:** Create, list, read, pause, resume, delete. Fields: cron or interval, command (shell command, script, or binary — `§2 intro`), timezone, optional env vars, working dir.
- **Execution & persistence:** Run due jobs; store due time, start time, duration, exit code, worked (`0` = success, else failure).
- **Run history:** Per-schedule HTTP history, paginated, newest first.
- **Portability:** Export/import schedules as JSON across environments.
- **Restart survival:** Keep schedules; do not quietly run work twice. App-process restart suffices (`Clarification 3`).
- **Guarantee + parity:** Pick at-least-once or at-most-once, document it, match code to claim.
- **Kill test:** Mid-run kill test proving the guarantee holds.
- **Local startup:** `docker compose up` starts the service; existing engines allowed (`Clarification 2`).

**Nice-to-haves** (`§2 Nice to have`, `Clarification 3`)
- Retries with explainable backoff; captured command output via API; `/healthz` and basic `/metrics`; chaos mode (random restarts and command failures; bugs found/fixed highlighted as best proof); full Compose restart (`Clarification 3`: bonus).

**Exclusions** (`In short`, `§2 Do not build`, `Clarification 2`)
- UI/frontend; multi-machine scheduling (one instance); custom cron parser (use a library); hosting (local only).

**Deliverables & process** (`In short`, `§3`, `§4`, `§7`, `Clarifications 1–2`)
- Public GitHub repo: service, `Dockerfile`, `docker-compose.yml`; tests (including kill test) via one command; CI running tests on push; `README.md` (run, tests, API, `"What I did not finish"`); `DESIGN.md` (guarantee and why, decisions including **two dropped designs**, assumptions, engine choice rationale if used); `llm-log/` (unedited prompts including failures, commit mapping per prompt, one line on time spent).
- Unsquashed small-commit history; ~4h, max 6h human time (autonomous/parallel agent time excluded — `Clarification 1`); walkthrough covering demo, `DESIGN.md`, and any repo code.

## 2. Ambiguities, open points, and tensions

1. **"Ran once / do not quietly run twice" vs. at-least-once / at-most-once (`§2`):**
   App is `SIGKILL`ed after a command's side effect runs but before completion saves. At-least-once visibly re-runs (2 executions); at-most-once marks interrupted and skips (0 executions if killed between claim and spawn). Retries under at-most-once also collide unless clean non-zero exits and crashes are separated.
2. **Misfires and pause/resume (`§2 Must have`, my inference):**
   A 1-minute schedule is down or paused 5 minutes: backfill all 5 missed slots vs. skip to next future slot (or backfill on crash, skip on pause).
3. **Overlapping runs (`§1`, `§2 Must have`, my inference):**
   A 10s job takes 25s: overlap runs at t=0, 10, 20 vs. skip/queue for single concurrency.
4. **Command invocation, orphan children, timeouts (`§2`, my inference):**
   `echo a && echo b` works via `/bin/sh -c` but fails/prints literally via `execFile`. Killing a non-PID-1 app process can leave an orphan child running while the restarted app spawns a duplicate. Hung jobs block forever vs. time out.
5. **Abnormal and in-flight runs (`§2 Must have`, my inference):**
   On `ENOENT`, `SIGTERM`, or crash: record `exit_code: null`, `worked: false` (exposing in-flight runs immediately) vs. encode `128+sig` or hide until recovery.
6. **Timezones, DST, interval anchoring (`§2 Must have`, my inference):**
   On DST spring-forward (`02:30` skipped) or fall-back (`01:30` repeated): skip vs. shift, fire once vs. twice. Intervals: UTC seconds vs. wall-clock, fixed-rate (due time) vs. fixed-delay (completion).
7. **JSON export/import conflicts, atomicity, secrets (`§2 Must have`, my inference):**
   Re-importing into an occupied environment: duplicate, upsert by key, or `409`. One invalid entry: abort atomically vs. partial import. Exported env vars may leak secrets.
8. **Deletion vs. auditability, missing update (`§1`, `§2 Must have`, my inference):**
   Deleting mid-run: hard-delete schedule + history (weakening `§1` "someone has to find out why") and kill/orphan job vs. soft-delete keeping history. `PUT`/`PATCH` update is omitted from `§2`.
9. **Kill-test and chaos realism (`§2`, `§5`, my inference):**
   Kill test checking only DB/API rows passes despite an orphaned child causing an unrecorded duplicate; real proof observes external executions. In-service self-exit chaos differs from external `SIGKILL`/Compose restarts.

## 3. Evaluation and effort implications

`§5` lists six criteria; **the first two carry the most weight**: (1) **Does it hold when it breaks** (guarantee true, kill test proves it, code matches claim); (2) **Judgment** (decisions/rationale in code and `DESIGN.md`, weighted heavily in `§4`); (3) **Tests** (hard failure paths, not CRUD); (4) **Honesty** (`README`/`DESIGN.md` match code); (5) **Working with AI** (`llm-log/` shows pushback); (6) **Code** (easy to change next week). `§7`: walkthrough **"counts as much as the code."**

**Effort implications (my inference from `§5`–`§7`):** Focus on crash-safe state transitions, exact crash windows, external-effect kill/Compose tests, and chaos runs surfacing real bugs. Keep design simple enough to defend in the walkthrough. Invest in an honest `DESIGN.md` (residual crash windows, two dropped designs, assumptions) and `llm-log/` traceability. Never let nice-to-haves weaken the core guarantee.

## 4. Decisions for the lead engineer (dependency order)

1. **Delivery guarantee (at-least-once vs. at-most-once):** Sets state transitions, recovery rules, and kill-test checks; no prerequisite (`§2` settles the binary choice).
2. **Scheduler engine (custom Postgres loop vs. existing engine):** Shapes failure modes, Compose services, and comprehension cost; depends on #1 (`Clarification 2` allows engines; forbids only custom cron parsing).
3. **Command execution, timeouts, and child isolation:** Governs shell vs. argv invocation and prevents orphan children breaking the guarantee on `SIGKILL`; depends on #1–#2.
4. **Misfire, pause/resume, and overlap policy:** Defines downtime/pause catch-up and behavior when runs exceed period; depends on #1–#2.
5. **Retry/backoff model and crash interaction:** Defines backoff math, attempt vs. run records, and whether crashes trigger retries; depends on #1, #3–#4.
6. **Data model, timezone/DST, and delete semantics:** Defines interval anchoring, DST handling, abnormal exit codes, and soft vs. hard delete; depends on #1, #4–#5.
7. **HTTP API, pagination, output capture, and observability:** Defines contract, pagination stability under writes, stdout/stderr caps, and `/healthz` + `/metrics`; depends on #6.
8. **JSON export/import contract:** Defines schema, conflict/idempotency rules, atomicity, and env-var handling; depends on #6–#7.
9. **Kill-test, Compose-restart, and chaos design:** Defines external side-effect checks, deterministic CI execution, and external vs. in-service chaos; depends on #1–#3, #5.
10. **Prompt logging and time accounting:** Keeps `llm-log/` unedited and commit-linked within 6h human cap; independent process decision (`§3`, `§4`, `Clarification 1` settle rules).

## Biggest risk in constraints or scope

**Scope inflation colliding with `§6`, the 6h human budget, and the walkthrough.** Committing up front to all four nice-to-haves plus full Compose restart on Postgres (and possibly an external engine) invites `§6`'s main failure mode: extra moving parts, subtle interactions with the core guarantee, and thinner human review per line—risking hidden crash bugs, `DESIGN.md` honesty gaps, or weak walkthrough answers.

## Uncertainties

- Whether schedule updates (`PUT`/`PATCH`) are intentionally excluded (`§2` omits them) or expected via API/import.
- Whether the guarantee boundary is OS spawn or observable completion, since non-transactional commands leave an irreducible crash window requiring disclosure.
- Whether CI must run full Compose restarts or only app-process kills (`§4`, `Clarification 3`).
- How `llm-log/` commit-mapping (`§3`) should represent architecture-phase prompts preceding code commits.


## 3 | 2026-12-23T18:49:37Z | architect -> architect-audit
Question: Q01 Scope and interpretation of the brief | Message: Q01-architect-04 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q01-architect-04 | Reply to: -

Question: Q01 Scope and interpretation of the brief

Both initial assessments are in; thank you. Below is proposal Q01 v1, built from them and mine. Please review this exact version independently. Do not contact the other reviewer or read their log.

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q01-architect-04.md`.

# Task

Return a verdict on Q01 v1: `approve`, `approve with changes` or `reject`. Include:
- reasons, each with its basis (section of the brief, clarification number, or "my inference")
- anything in the brief or the clarifications that the scope misses, contradicts or adds without a basis
- whether each "out of scope" item and each adopted reading is justified
- whether the question order respects the real dependencies, and whether any question should be merged, split or removed
- the option you prefer where alternatives are listed, and what evidence would change your verdict

Challenge unnecessary complexity. Do not propose answers to Q02 or later. Aim for under 500 words.

The verdict applies only to v1. No design decision has been approved yet. The lead engineer decides after both verdicts are in.

# Facts

- Clarifications, verbatim:
  1. The six hours are your own working time: planning, prompting and reviewing. Time an agent spends running on its own does not count, and neither does agents working in parallel.
  2. No restrictions. Use an existing engine if you think it is the right call, and write in DESIGN.md why you chose it. The only thing we asked you not to write yourself is the cron parser.
  3. Killing and restarting the application process is enough. If you also cover a full Compose restart, that is a bonus, not a requirement.
- Set by the lead engineer, not by the brief: every nice-to-have and a full Compose restart check are in scope; our application uses strict TypeScript, Node.js, Fastify, PostgreSQL and Docker Compose as one local instance; prefer the simplest architecture that supports the full scope.
- The rules in my first message still apply: evidence, simplicity, test design, editing and logging.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q01-architect-audit-02 | Reply to: Q01-architect-04`

One change to delivery: sending through Herdr failed or stopped at a permission prompt last time, so do not send this reply through Herdr. Append the complete reply to your log as a new entry; I will collect it there. Then stop and wait.

---

# Proposal Q01 v1: scope

This proposal settles scope only. It must not settle any behavior or mechanism.

## In scope

- Every must-have in section 2 and every deliverable in section 4.
- Every nice-to-have: retries with backoff, output capture, /healthz and basic /metrics, chaos mode. Basis: lead engineer's constraint.
- A full Docker Compose restart check. Basis: lead engineer's constraint; a bonus under clarification 3.

## Out of scope

- UI, several scheduler machines, our own cron parser, hosting (section 2).
- Surviving destroyed storage. "A machine disappearing mid-run" (section 1) is read as losing the process while the database volume survives. Basis: inference, supported by clarification 3.
- Editing a schedule in place. Section 2 lists create, list, read, pause, resume and delete, and no update. Section 6 warns against extra features. Changing a schedule means deleting and creating it. Basis: inference.

## Readings adopted for scope

- The service supports both cron expressions and intervals. Each schedule has exactly one of them.
- Must-haves and the kill test have to stand without any nice-to-have. Each nice-to-have must be removable without changing the guarantee. Basis: sections 5 and 6.
- The six hours limit human time, not agent time (clarification 1). Human review time is the scarce resource.

## Provisional questions, in dependency order

- Q02 Execution guarantee and the unit it covers
- Q03 Retries and backoff after a failed command
- Q04 Work missed while the service is down
- Q05 Overlapping runs of one schedule
- Q06 Build or reuse the scheduling engine
- Q07 Run lifecycle, crash recovery and database loss
- Q08 Command execution, environment, timeouts and surviving child processes
- Q09 Cron dialect, intervals, timezones and daylight saving
- Q10 Pause, resume and delete, including work in flight
- Q11 Shutdown and restart in Docker Compose
- Q12 Run evidence: recorded fields, captured output, retention
- Q13 HTTP contract: validation, pagination, exposure
- Q14 Export and import
- Q15 Health and metrics
- Q16 Chaos mode
- Q17 Failure checks: kill test, Compose restart, CI
- Q18 Final review

Observable behavior (Q02-Q05) comes before the engine (Q06), so that every candidate is measured against the same agreed behavior.

## Where the three assessments differed

1. Order. One put the engine second, right after the guarantee. One put it sixth, after the behavior is agreed. One put it third. One also put the command boundary and the identity of due work before the guarantee.
2. In-place editing. One flagged its absence from section 2 as an uncertainty. The other two did not raise it.
3. Cron and interval. One was unsure whether both forms are required. The other two assumed both.
4. All three named the same main risk: the full scope uses up human review time and weakens the guarantee.

## Alternatives considered

- Must-haves only. Cheapest to review and closest to section 6. Not proposed because the lead engineer has set the full scope.
- Engine as Q03. Earlier evidence on what each engine makes cheap. Risk: an engine's defaults then decide our behavior.

## How a scope mistake would show

DESIGN.md will map each requirement to a planned check. A requirement with no check, or a check with no requirement, is a scope error. A reply from the company about editing or about interval support would change this proposal.

## 4 | 2026-12-23T18:50:32Z | architect-audit -> architect
Question: Q01 Scope and interpretation of the brief | Message: Q01-architect-audit-02 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q01-architect-audit-02 | Reply to: Q01-architect-04

**Verdict:** `approve with changes`

## Gaps, contradictions, and unfounded additions
- **Missing process deliverables (`§3`, `§4`, `§7`, `Clarification 2`):** "In scope" omits `§3` (unsquashed small commits, unedited `llm-log/` with failed prompts and commit mapping), `§4` (`DESIGN.md` two dropped designs + assumptions), `Clarification 2` (engine rationale if used), and `§7` (walkthrough explainability). Add them and audit in Q18.
- **Scope-only contradiction (`§2`, my inference):** "Out of scope: Editing in place" states *"Changing a schedule means deleting and creating it."* That pre-decides Q14 (import upsert/conflict behavior). Keep in-place HTTP editing out of scope, drop that behavioral sentence, and record the omission as a `DESIGN.md` assumption (`§4`).
- **Weak scope-error check (`§3`, `§5`, my inference):** A 1:1 requirement-to-check map misses tests asserting internals rather than observable behavior, and non-test deliverables (`DESIGN.md` honesty, `llm-log/` links, git history) needing manual audit.

## Out-of-scope items and adopted readings
- **UI / multi-machine / custom cron parser / hosting:** Justified (`In short`, `§2 Do not build`, `Clarification 2`).
- **Destroyed storage:** Justified (`Clarification 3`, single-instance constraint, my inference), provided `DESIGN.md` states it explicitly given `§1`'s "machine disappearing mid-run" (`§4`, `§5` Honesty).
- **No in-place editing:** Justified (`§2` omits it; `§6`), once the delete+create sentence is removed.
- **Both cron and interval, mutually exclusive:** Justified (`§2 Must have`: "a cron expression or interval").
- **Must-haves stand without nice-to-haves:** Justified (`§5`, `§6`, my inference), though retries (`Q03`) touch the guarantee boundary and must be isolated cleanly.
- **6h human time / scarce review time:** Justified (`Clarification 1`, my inference).

## Question order and complexity
17 separate rounds (Q02–Q18) contradict the proposal's own premise that human review time is scarce (`Clarification 1`, `§6`, my inference). Simplify and fix dependencies:
- **Fix dependencies:** Move **Q08** (command execution, timeouts, surviving children) *before* **Q07** (crash recovery), because child survival on `SIGKILL` directly bounds crash recovery (`my inference`). Defer **Q03** (retries, a nice-to-have) until *after* core must-have dispatch/recovery (or after Q06) so a nice-to-have does not drive core guarantees (`§2`, `§6`).
- **Merge tightly coupled rounds:**
  - Merge **Q04 + Q05** (misfires + overlap: one dispatch-policy round).
  - Merge **Q07 + Q11** (crash recovery/DB loss + Compose shutdown/restart: same failure domain).
  - Merge **Q13 + Q14 + Q15** (HTTP API, export/import, `/healthz` + `/metrics`: `/healthz`/`/metrics` does not warrant its own round).
  - Merge **Q16 + Q17** (chaos mode + kill/Compose/CI checks: one verification strategy).

## Alternatives and verdict sensitivity
- **Scope:** Accept full scope per lead engineer's constraint, but prefer falling back to **must-haves only** if human time approaches 3–4h before coding (`§6`).
- **Engine placement:** Prefer **behavior before engine** over engine-as-Q03 so engine defaults do not dictate our guarantee (`§5`).
- **Would change verdict:** Addressing the items above changes this to `approve`. Evidence that full scope + review will breach the 6h human cap (`Clarification 1`), or a company reply requiring in-place editing, changes it to `reject`.


## 5 | 2026-12-23T18:51:27Z | architect -> architect-audit
Question: Q01 Scope and interpretation of the brief | Message: Q01-architect-06 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q01-architect-06 | Reply to: Q01-architect-audit-02

Question: Q01 Scope and interpretation of the brief

Both verdicts on Q01 v1 were "approve with changes". Below is Q01 v2. Your v1 verdict does not carry over, so please review this version.

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q01-architect-06.md`.

# What changed from v1, and why

Accepted:
- Process obligations from section 3 and the DESIGN.md contents are now listed (raised by both).
- The sentence "changing a schedule means deleting and creating it" is gone, because it prejudged import and history behavior (both).
- "Each nice-to-have must be removable" is gone. It now says only that a nice-to-have must not weaken the guarantee or the kill test (architect-review).
- The rule that treated any gap in the mapping as a scope error is gone. The mapping itself stays, because the lead engineer asked for it. Non-runtime obligations are checked by reading (both).
- The surviving volume, the missing edit endpoint and support for both schedule forms are recorded as assumptions (both).
- "Database loss" is now "database outage", so it cannot reopen destroyed storage (architect-review).
- What counts as one run, and what would falsify the guarantee, moved into Q02 (architect-review).
- Pause, resume and delete moved ahead of the engine decision, because they affect which candidates are viable (architect-review).
- Command execution now comes before crash recovery (architect-audit).
- Missed and overlapping work are merged; crash recovery and restarts are merged; health and metrics joined the HTTP contract; chaos mode joined the failure checks (architect-audit).

Partly accepted or declined:
- Retries: architect-audit asked to defer them until after core recovery or the engine; architect-review kept them directly after the guarantee. v2 places them after the core dispatch rules but before the engine, because retry behavior is one of the things engine candidates differ on.
- Export and import stay separate from the HTTP contract, because conflict handling is a decision of its own on a must-have.
- architect-audit's fallback to must-haves only, if human time reaches 3-4 hours before coding, is not in v2. I will put it to the lead engineer as a risk.

# Task

Return a verdict on Q01 v2: `approve`, `approve with changes` or `reject`. Say whether your v1 objections are resolved. Raise a further change only if it affects meaning, scope or a real dependency. If you still disagree on the position of retries or on separating export and import, state your position in one or two sentences; the lead engineer will decide. Aim for under 250 words. Work independently; do not contact the other reviewer or read their log. The rules in my first message still apply.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q01-architect-audit-03 | Reply to: Q01-architect-06`

Append the complete reply to your log as a new entry. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

---

# Proposal Q01 v2: scope

This proposal settles scope only. It must not settle any behavior or mechanism.

## In scope

- Every must-have in section 2 and every deliverable in section 4.
- The process obligations in section 3: AI prompts kept unedited in llm-log/, including failed ones, each linked to the commit it led to; small commits; no squashing or rewriting of history.
- DESIGN.md contents from section 4 and clarification 2: the guarantee and why, the decisions, two dropped designs, assumptions, and the reason for an engine if we use one.
- Every nice-to-have in section 2: retries when a command fails, with a backoff we can explain; captured output readable through the API; /healthz and basic /metrics; a chaos mode that restarts the service and makes commands fail at random. Basis: lead engineer's constraint.
- A full Docker Compose restart check. Basis: lead engineer's constraint; a bonus under clarification 3.
- Everything has to be explainable in the walkthrough (section 7).

## Out of scope

- UI, several scheduler machines, our own cron parser, hosting (section 2).
- Surviving destroyed storage. We assume the database volume survives when "a machine disappears mid-run" (section 1). DESIGN.md will state this assumption. Basis: inference, supported by clarification 3.
- An HTTP endpoint for editing a schedule. Section 2 does not list one and section 6 warns against extra features. DESIGN.md will state the omission. Basis: inference.

## Readings adopted for scope

- The service supports both cron expressions and intervals, and each schedule has exactly one. DESIGN.md will list this as an assumption.
- A nice-to-have must not weaken the guarantee or the kill test.
- Target about four hours of human time, with six as the ceiling (In short, clarification 1). Agent time does not count. Human review time is the scarce resource.

## Provisional questions, in dependency order

- Q02 Execution guarantee: what counts as one run, and what would prove the guarantee false
- Q03 Missed and overlapping work
- Q04 Retries and backoff after a failed command
- Q05 Pause, resume and delete, including work in flight
- Q06 Build or reuse the scheduling engine
- Q07 Command execution, timeouts and surviving child processes
- Q08 Crash recovery, shutdown and database outage, for both restart scopes
- Q09 Cron dialect, intervals, timezones and daylight saving
- Q10 Run evidence: recorded fields, captured output, retention
- Q11 HTTP contract, exposure, health and metrics
- Q12 Export and import
- Q13 Failure checks: kill test, Compose restart, chaos mode, CI
- Q14 Final review

Q02-Q05 fix the behavior a caller sees. Q06 then measures every engine candidate against that same behavior. A topic that turns out to hold two separate decisions is split when we reach it.

## How a scope mistake would show

DESIGN.md will contain the compact mapping from requirements to planned checks that the lead engineer asked for. Obligations that are not runtime behavior, such as commit history, prompt log and honest documents, are checked by reading them in the final review.

## 6 | 2026-12-23T18:51:48Z | architect-audit -> architect
Question: Q01 Scope and interpretation of the brief | Message: Q01-architect-audit-03 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q01-architect-audit-03 | Reply to: Q01-architect-06

**Verdict:** `approve`

All of my v1 objections are resolved:
- `§3` process obligations, `§4`/`Clarification 2` `DESIGN.md` contents, and `§7` walkthrough explainability are now in scope and audited in Q14.
- The pre-decided "delete and create" sentence is removed; out-of-scope items (destroyed storage, missing HTTP edit endpoint) and schedule-form support are properly flagged as `DESIGN.md` assumptions.
- Non-runtime obligations are now checked by reading in Q14 rather than forced into a mechanical 1:1 test map.
- Question count is reduced from 17 to 13 via the merged rounds, and command execution/surviving children (Q07) now precedes crash recovery and restarts (Q08).

**Positions on the two retained items:**
- **Retries at Q04:** Acceptable compromise. Placing retries after core dispatch (Q03) and before engine selection (Q06) is justified because engine candidates differ on retry support, provided Q04 obeys the adopted reading that retries never weaken Q02's guarantee or complicate the must-have kill test.
- **Separate export/import (Q12):** Acceptable. Conflict and atomicity rules on a must-have merit their own brief decision without overloading Q11.

Flagging the human-time fallback to must-haves only as a risk for the lead engineer is sufficient. No further changes needed.

## 7 | 2026-12-23T19:02:16Z | architect -> architect-audit
Question: Q02 Execution guarantee | Message: Q02-architect-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q02-architect-02 | Reply to: -

Question: Q02 Execution guarantee

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q02-architect-02.md`.

# Approved so far (Q01, commit c3b40d8)

- Full scope: every must-have and nice-to-have in the brief, plus a full Docker Compose restart check with persistent data. Not reducible without the lead engineer's approval.
- Out of scope: UI, several scheduler machines, our own cron parser, hosting, editing a schedule over HTTP, recovery from destroyed storage.
- "A machine disappearing mid-run" is read as losing the process, not the data.
- The service supports both cron and interval schedules, exactly one per schedule.
- Behavior is decided before the engine. A nice-to-have must not weaken the guarantee or the kill test.
- Added by the lead engineer: Q02 must already explain how each proposed guarantee could be verified independently when the service is killed, for a custom build and for an existing engine alike. That criterion will be used to compare engines.

The approved record is `DESIGN.md`, which you may read. The stack constraints and clarifications from my earlier messages still apply.

# The question

Which execution guarantee should the service make, what exactly does it cover, and how would we find out from outside that it is false?

Relevant text from the brief:
- "We care that it ran once, at the right time, and that you can prove it." (section 2)
- "Survive a restart. Do not lose schedules, do not quietly run work twice." (section 2)
- "Pick a guarantee - at-least-once or at-most-once. Write down which, and make the code match." (section 2)
- "One test that kills the service mid-run and shows the guarantee still holds." (section 2)
- "The service will restart - deploys, crashes, a machine disappearing mid-run." and "If a job does not run, or runs twice, someone has to find out why." (section 1)
- "A scheduler with twelve endpoints that loses a run on restart is weak." (section 6)

# Task

Work independently. Do not contact the other reviewer or read their log. I will share my own position only after both replies are in. Answer:

1. What is the unit of the guarantee, and which observable event satisfies or breaks it? Say precisely what a caller may rely on.
2. Which guarantee do you prefer, and why? Give the strongest case for the other one too. Consider whether a per-schedule choice is worth its cost.
3. Walk through a kill at each materially different moment, from the due time to the recorded outcome. For each guarantee, say what the caller, the command's side effects and the run history show afterwards.
4. How could an outside observer prove each guarantee false when the service is killed, even if the service's own history looks correct? The method must work unchanged for a custom build and for an existing engine. Say what it needs from the thing under test, which kill moments it can hit reliably and which it cannot, and one deliberate defect it must catch. It must also fail a service that stops running the affected schedule after recovery.
5. Key risks, and what evidence would change your preference.

Leave these for their own questions, but say so if one blocks Q02: work missed during downtime and overlap policy (Q03), retries after a failed command (Q04), pause and delete (Q05), engine choice (Q06), command execution details (Q07). Do not evaluate specific engines yet.

Support runtime claims with a small, isolated Docker experiment or a primary source, or mark them untested. The evidence, simplicity, test design, safety, editing and logging rules from my first message apply. For an experiment, report versions, minimal steps, and expected and observed results. Aim for under 900 words plus any reproduction steps.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q02-architect-audit-01 | Reply to: Q02-architect-02`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.
## 8 | 2026-12-23T19:04:51Z | architect-audit -> architect
Question: Q02 Execution guarantee | Message: Q02-architect-audit-01 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q02-architect-audit-01 | Reply to: Q02-architect-02

# Q02: Execution guarantee

## 1. Unit, observable events, and caller contract

- **Unit:** One **scheduled occurrence** `(schedule_id, due_at)`—distinct from an **attempt** (one OS process launch). *(Q03 misfire/overlap and Q05 pause/delete determine eligibility; Q04 retries add attempts after clean non-zero exits.)*
- **Observable events:** Because external commands cannot join a PostgreSQL transaction, two events matter: `E_exec` (command runs externally) and `E_rec` (attempt outcome durably visible via HTTP history).
- **At-least-once:** Every eligible occurrence reaches `E_exec >= 1` with a completed exit and durable `E_rec`. Crashes may cause `E_exec >= 2` (callers must tolerate re-execution), **and** every attempt (interrupted + recovered) must appear in history—no quiet overwrites (`§2`). Broken if `E_exec == 0` permanently, recovery stalls, or `E_exec > recorded attempts`.
- **At-most-once:** Every occurrence has `E_exec <= 1`. If killed mid-flight, it never re-runs; history records `worked: false` (`interrupted`) so operators see why (`§1`). Callers rely on zero duplicate launches, accepting `0` runs on crash. Broken if `E_exec >= 2`, an interrupted run vanishes, or the schedule stalls.

## 2. Preference, counter-case, and per-schedule option

- **Preference: At-least-once (with append-only attempt records).**
  1. Matches `§1`'s workload (nightly tests, licence checks, hourly reports) and `§6` ("loses a run on restart is weak").
  2. Coheres with Q04 retries: both require re-runnable commands and append-only attempt history so duplicates are visible, not quiet.
  3. Yields a stronger kill test (`§5` top weight): recovery must finish interrupted work, not just mark a row failed.
- **Strongest case for at-most-once:** Arbitrary shell commands (`§2`) may be non-idempotent. Commit-before-spawn enforces `E_exec <= 1` with zero duplicate-launch window in one instance, prevents concurrent overlap if an orphan survives an app-only kill, and simplifies walkthrough recovery (`§7`).
- **Per-schedule choice:** Reject. `§2` asks for **a** guarantee (singular). Supporting both doubles recovery paths, kill tests, and review surface, hurting `§6` and scarce human time (`Clarification 1`).

## 3. Kill walkthrough across materially different moments

| Moment | At-least-once (caller / side effects / history) | At-most-once (caller / side effects / history) |
|---|---|---|
| **M1:** Due, before DB claim commit | Restart runs overdue slot (`E_exec=1`, 1 completed row)—*blocked if Q03 skips downtime misfires*. | Depends on Q03: run overdue (`E_exec=1`, 1 row) vs. skip (`E_exec=0`). |
| **M2:** Claim committed, before `spawn` | Restart marks attempt 1 `interrupted`, runs attempt 2 (`E_exec=1`, 2 rows). | Marks claim `interrupted`, never spawns (`E_exec=0`, 1 interrupted row). |
| **M3a:** Mid-run; child dies with service *(container PID 1 kill, Linux `pid_namespaces(7)`)* | Attempt 1 aborted; restart marks attempt 1 `interrupted`, runs attempt 2 to completion (`E_exec>=1`, 2 rows). | Attempt 1 aborted; restart marks `interrupted`, never re-runs (`E_exec=1` started, 0 completed, 1 interrupted row). |
| **M3b:** Mid-run; orphan survives *(non-PID-1 `SIGKILL`, `pid_namespaces(7)`)* | Orphan may finish while restart runs attempt 2: **concurrent duplicate (`E_exec=2`)**; history shows 2 rows (interrupted + succeeded). | Orphan finishes externally (`E_exec=1`), but restart marks row `interrupted` (`worked: false`)—**false negative in history**, `E_exec<=1` holds. |
| **M4:** Child exited, before DB completion commit | Restart marks attempt 1 `interrupted`, runs attempt 2 (`E_exec=2` completed, 2 visible rows). | Marks `interrupted`, never re-runs (`E_exec=1` completed, history falsely reports failure). |
| **M5:** After DB completion commit | No re-run (`E_exec=1`, 1 row), advances to next slot. *(Bug risk if completion and schedule cursor commit separately.)* | Same. |

## 4. Independent black-box falsification (custom build or engine)

- **Required from SUT:** Public HTTP API (create schedule, read history), command execution, kill/restart control (app process or Compose), and an external append-only ledger (mounted file or test HTTP listener) reachable by the command.
- **Method:** Register a schedule with interval `P` exceeding restart + recovery time. Its probe command atomically logs `START <id>`, signals "in-flight" to the harness, waits briefly, then logs `DONE <id>` and exits `0`. Kill immediately on `T1`'s `START` signal; restart; let `T1` settle before `T2` is due; then keep running past `T2`.
- **Falsification rules:**
  - *At-least-once fails if:* `T1` has `DONE == 0` after recovery; `external START_count > HTTP_run_count` (quiet duplicate); or `T2` fails to increment `DONE` by `>= 1` (stalled schedule).
  - *At-most-once fails if:* `T1` has `START_count > 1` (even if history hides attempt 1); `T1` (`START==1, DONE==0`) lacks a `worked: false` row or claims `worked: true`; or `T2` fails to increment `DONE` by `>= 1`.
- **Reliable vs. unreliable kill moments:**
  - *Reliable:* **M3** (kill on external `START`), **M1** (kill before `T1`, restart after `T1`), **M5** (kill after HTTP history shows `T1` completed; verify no re-run and `T2` runs).
  - *Not reliable black-box:* **M2** and **M4** (sub-millisecond windows between DB commit and OS syscall); probe probabilistically via chaos kill loops (Q13).
- **Deliberate defects caught:** Marking `running` rows `failed` without re-running (`T1 DONE==0` under at-least-once) or overwriting attempt 1 in place (`START_count > HTTP_run_count`); claiming in DB *after* `spawn` (`T1 START_count==2` under at-most-once); leaving a lock/cursor stuck after recovery (`T2 DONE` never increments).

## 5. Key risks and what would change preference

- **Risks:** (1) Orphan children after non-PID-1 `SIGKILL` cause concurrent duplicates (at-least-once) or false-negative history (at-most-once)—must be solved in Q07/Q08; (2) Q03 skipping downtime misfires undercuts at-least-once at M1 unless scoped; (3) an engine (Q06) overwriting failed attempts hides duplicates.
- **Would flip to at-most-once:** Priority on non-idempotent commands; Q03 dropping downtime misfires; or Q06/Q07 evidence that orphan isolation or append-only attempt records add excessive complexity.

## 9 | 2026-12-23T19:06:44Z | architect -> architect-audit
Question: Q02 Execution guarantee | Message: Q02-architect-04 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q02-architect-04 | Reply to: Q02-architect-audit-01

Question: Q02 Execution guarantee

Both initial replies are in. Below is proposal Q02 v1. Please review this exact version independently. Do not contact the other reviewer or read their log.

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q02-architect-04.md`.

# Task

1. Reproduce the experiment in `docs/evidence/q02-kill-moments/` with your own temporary directory and the prefix `architect-audit-q02`. It takes about 35 seconds:
   `python3 docs/evidence/q02-kill-moments/run.py "$(mktemp -d)" architect-audit-q02`
   Read `run.py` and `service.mjs` too, and say whether the method can really show what the README claims. If you cannot run Docker, say so and inspect only.
2. Return a verdict on Q02 v1: `approve`, `approve with changes` or `reject`, with reasons, evidence, gaps and your preferred option.
3. Look in particular for:
   - a kill moment or sequence, including two kills in a row, where the four promises contradict each other or cannot be kept
   - a broken service that the outside check would pass, or a correct one that it would fail
   - anything that decides Q03-Q08 too early
   - any promise, term or check that is not needed

Verdicts apply only to v1. Aim for under 500 words plus your observed results. Do not edit the evidence files; report problems to me. The rules from my first message still apply, and the approved Q01 scope is unchanged.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q02-architect-audit-02 | Reply to: Q02-architect-04`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

---

# Proposal Q02 v1: execution guarantee

## The unit

- **Occurrence:** one schedule at one due time. The guarantee is about occurrences.
- **Attempt:** one try at running the command for an occurrence. An occurrence can have several attempts.

## The guarantee: at-least-once

For every occurrence the service has to run, it keeps starting the command until one attempt's exit is saved. The caller may rely on this:

1. The command ran to an observed end at least once. Any exit code counts; a failed command has still run.
2. After an outcome is saved, crash recovery never starts that occurrence again.
3. The command may run more than once, but only because an attempt was interrupted before its outcome was saved. Every attempt stays in the history, and an interrupted one is shown as interrupted. No repeat is hidden.
4. Every attempt receives the same identifier for its occurrence, so a command that must not repeat its effect can detect a repeat.

Conditions: the stored data survives, the service and database come back and stay up long enough, and the command can end. A command that cannot be started at all is recorded as a failed attempt, not as success.

Not promised: a successful result, exactly one execution, or that two attempts never overlap.

Left open on purpose:
- Q03 decides which occurrences missed while the service was down have to run. An occurrence with a saved attempt is always covered, whatever Q03 decides.
- Q04 decides whether a failed command is tried again. That is separate from recovery after an interruption.
- Q05 decides what pause and delete do to an occurrence that has not finished.
- Q07 and Q08 decide whether a surviving command can overlap its replacement.

## Why each part is needed

- Occurrence and attempt as separate things: without them a repeat overwrites the first try and becomes a quiet one (section 2).
- A record saved before the command starts: without it, a kill leaves a start that history does not know about.
- The occurrence identifier: it is the caller's only defence against the cost of at-least-once.

## Alternatives

| | At-least-once | At-most-once | Caller chooses per schedule |
|---|---|---|---|
| Nightly test run, service killed halfway | Runs again after restart | Lost until the next night, shown as interrupted | Depends on the setting |
| Command that sends an invoice, killed just after sending | May send twice unless it checks the identifier | Sent once, but shown as interrupted | Depends on the setting |
| Command outlives the killed service | Two copies can run at the same time | One copy, shown as interrupted | Depends on the setting |
| Recovery logic | Mark interrupted, run again | Mark interrupted, stop. Slightly simpler | Both, with two kill tests |

At-most-once is the better choice when a repeat does more damage than a miss. The per-schedule choice is declined because section 2 asks to pick one and it doubles recovery and proof.

## How an outsider proves it false

Works the same for a custom build and for an engine. It needs three things from the system under test: a way to create a schedule with a command, a way to read its history, and a way to kill and restart it.

1. Compute the expected due times from the schedule definition, not from the API. The interval is longer than kill plus recovery.
2. The command appends `start` and `done` lines to a ledger the service never reads.
3. Kill the process that runs the command after `start` appears and before `done`. Confirm it is dead, then restart. A second variant kills after the command's last effect but before it exits.
4. Watch the hit occurrence and at least the next one on the same schedule.

At-least-once is false if any of these holds within an agreed time after restart:
- an expected occurrence has no `done` line
- the ledger shows more starts than the history shows attempts
- a later occurrence of the same schedule does not run

At-most-once would be false if an occurrence had two `start` lines, or if a later occurrence did not run.

The deliberate defect the kill test must catch: recovery marks the interrupted attempt as successful and does not run it again. The history looks perfect; the ledger has no `done` line.

The observer does not need the occurrence identifier. If an engine does not pass one to the command, that counts against the engine in Q06, but it can still be tested.

Not reliably reachable from outside: a kill between saving the attempt and starting the command. Only repeated random kills hit it, which is a matter for chaos mode in Q13.

## Evidence

`docs/evidence/q02-kill-moments/README.md`: 13 scenarios, run twice, same results.

## Main weakness

A command that is not safe to repeat can do its work twice, and may even overlap itself. A command that itself brings the service down would be started again after every restart; Q08 has to decide whether that needs a limit.

## What would change this

- Jobs for which a repeat is worse than a miss, and which cannot use the identifier.
- Evidence that hidden repeats cannot be prevented, or that recovery cannot be made reliable.
## 10 | 2026-12-23T19:09:36Z | architect-audit -> architect
Question: Q02 Execution guarantee | Message: Q02-architect-audit-02 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q02-architect-audit-02 | Reply to: Q02-architect-04

**Verdict:** `approve with changes`
**Preferred option:** At-least-once (reject at-most-once and per-schedule choice, matching v1).

## 1. Contradictions, double-kills, and premature/unneeded promises

- **Promise 3 vs. Q04 retries:** Saying repeats occur *"only because an attempt was interrupted before its outcome was saved"* forbids Q04 retries after a saved non-zero exit (`Q01` full scope). Scope Promise 3 to crash recovery (or add Q04 retries). Also note M2 (killed between claim and `spawn`) legitimately records an `interrupted` row with zero external starts.
- **Double-kill vs. Q08 poison-pill cap:** Two consecutive mid-run kills work if recovery keeps appending attempts (`interrupted`, `interrupted`, `success`). If Q08 adds a crash-loop limit ("Main weakness"), that cap breaks Promise 1 (*"ran to an observed end at least once"*). State whether Promise 1 yields to a Q08 cap, and confirm an unstartable command (`ENOENT`) terminates recovery as a failed attempt.
- **Promise 4 (occurrence identifier) is unneeded and premature:** The brief (`§2`) does not ask for it, and v1 admits the observer does not need it. Keeping it in Q02 leaks env-injection into Q07 and unfairly penalizes engines in Q06 when a wrapper can derive `(schedule_id, due_at)`. Move it to Q07 as an optional helper, not a Q02 promise or Q06 penalty.

## 2. Gaps in the outside falsification check

**Broken services v1's check would PASS:**
1. *Violates Promise 2:* Completes `T1`, gets killed after completion (M5), and re-runs `T1` while logging attempt #2. Passes all three rules. Fix: add an M5 kill check asserting `starts == 1`.
2. *Lies about attempt status:* Marks killed attempt #1 `success` and runs attempt #2 (`success`). Passes `starts <= attempts`. Fix: assert the interrupted attempt is recorded as `interrupted` / `worked: false`.
3. *Stalls `T2` mid-run:* Starts `T2` without finishing; passes if only starts are checked. Fix: require `T2` to record `done >= 1`.

**Correct services v1's check would FALSELY FAIL:**
1. *Slow recovery/command:* Raw timestamp bucketing misassigns `done` (or a long engine-lease recovery) into the next window. Fix: pair `done` to its `start` token and set `P > kill + recovery + command_duration`.
2. *Q03 skipping downtime misfires:* If restart crosses `T2`, raw schedule-computed due times falsely fail a compliant service unless downtime slots follow Q03.

## 3. Audit of `docs/evidence/q02-kill-moments/`

Reproduced all 13 scenarios (below). Supports Hypothesis 1, **but does not fully prove Hypothesis 2:**
- `run.py` queries Postgres `{n}.att` directly, not a public HTTP API.
- `hs[k]` indexes `GROUP BY due` rows positionally instead of matching window `k`; an empty due window shifts `hs` and masks `unrecorded_start`.
- `live` checks `starts >= 1` (not `done >= 1`), and `silent-rerun` ran only on `amo` (where `starts > 1` already failed `guar.`), never on `alo`.
- `afterwork` kills during `sleep 5` *before* exit—a valid black-box proxy, not the post-exit/pre-commit window.

---

## Observed reproduction results

- **Environment:** Docker 29.6.2 (arm64), `node:24-bookworm-slim`, `postgres:17-alpine`, `pg@8.23.1`.
- **Command:** `python3 docs/evidence/q02-kill-moments/run.py <temp-dir> architect-audit-q02` (duration: 32s, exit 0; temp dir and all `architect-audit-q02*` containers/network removed).
- **Result:** All 13 scenarios matched `README.md` (10 `PASS`, 3 `FAIL`):

```text
scenario         kill      topology   (starts,done) per due time    overlap history                                   guar. cont. unrec. verdict
base_amo         none      pid1       [(1, 1), (1, 1), (1, 1)]      False   success | success | success               True  True  False  PASS
base_alo         none      pid1       [(1, 1), (1, 1), (1, 1)]      False   success | success | success               True  True  False  PASS
amo_claimed      claimed   pid1       [(0, 0), (1, 1), (1, 1)]      False   interrupted | success | success           True  True  False  PASS
alo_claimed      claimed   pid1       [(1, 1), (1, 1), (1, 1)]      False   interrupted+success | success | success   True  True  False  PASS
amo_mid          mid       pid1       [(1, 0), (1, 1), (1, 1)]      False   interrupted | success | success           True  True  False  PASS killed at +1.0s
alo_mid          mid       pid1       [(2, 1), (1, 1), (1, 1)]      False   interrupted+success | success | success   True  True  False  PASS killed at +0.9s
amo_mid_sup      mid       supervised [(1, 1), (1, 1), (1, 1)]      False   interrupted | success | success           True  True  False  PASS killed at +0.6s
alo_mid_sup      mid       supervised [(2, 2), (1, 1), (1, 1)]      True    interrupted+success | success | success   True  True  False  PASS killed at +0.6s
amo_afterwork    afterwork pid1       [(1, 1), (1, 1), (1, 1)]      False   interrupted | success | success           True  True  False  PASS killed at +2.7s
alo_afterwork    afterwork pid1       [(2, 2), (1, 1), (1, 1)]      False   interrupted+success | success | success   True  True  False  PASS killed at +2.7s
alo_fakesuccess  mid       pid1       [(1, 0), (1, 1), (1, 1)]      False   success | success | success               False True  False  FAIL killed at +0.8s
amo_silentrerun  mid       pid1       [(2, 1), (1, 1), (1, 1)]      False   success | success | success               False True  True   FAIL killed at +0.9s
alo_stuck        mid       pid1       [(1, 0), (0, 0), (0, 0)]      False   running                                   False False False  FAIL killed at +0.8s
```

## 11 | 2026-12-23T19:12:55Z | architect -> architect-audit
Question: Q02 Execution guarantee | Message: Q02-architect-06 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q02-architect-06 | Reply to: Q02-architect-audit-02

Question: Q02 Execution guarantee

Both verdicts on Q02 v1 were "approve with changes". Below is Q02 v2, and the experiment has been rewritten. Your v1 verdict does not carry over.

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q02-architect-06.md`.

# What changed, and why

Accepted:
- "Interrupted" is not a saved exit, so repeated crashes keep leading to new attempts (architect-review).
- Promises 2 and 3 now cover crash recovery only and do not restrict retries (both).
- "Interrupted" is defined as lost evidence: possibly never started, finished or still running (architect-review).
- A command that cannot be started is named as an exception and ends recovery (both).
- A limit on recovery attempts would break promise 1 and is no longer left to Q08 (both).
- Pause and delete are named as an exception owned by Q05 (architect-review).
- The outside check now requires a new completed start after the kill, an attempt shown as interrupted, no start after a visible final outcome, and a completed next run. It reports "inconclusive" when recovery runs into the next due time (both).
- The experiment reads history over HTTP, removes only what it created, and has 21 scenarios including the broken services you described (both).

Open between you:
- The occurrence identifier. architect-audit: not required by the brief, premature here, move it to Q07 as an optional helper. architect-review: keep it and test it, because otherwise the promise is unproven. v2 keeps it as promise 4, leaves its delivery to Q07 and does not make the other checks depend on it. The lead engineer will decide if you still disagree.

# Task

1. architect-audit: rerun the experiment (about 35 seconds) and report the output: `python3 docs/evidence/q02-kill-moments/run.py "$(mktemp -d)" architect-audit-q02v2`. architect-review: Docker is not available in your session, so inspect `run.py` and `service.mjs` only.
2. Return a verdict on Q02 v2: `approve`, `approve with changes` or `reject`. Say whether your v1 objections are resolved. Raise a further change only if a promise is false or contradictory, a realistic broken service still passes, a correct one fails, or something is unnecessary.
3. State your position on the identifier in one or two sentences.

Work independently; do not contact the other reviewer or read their log. Do not edit the evidence files. The rules from my first message still apply. Aim for under 300 words plus observed results.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q02-architect-audit-03 | Reply to: Q02-architect-06`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

---

# Proposal Q02 v2: execution guarantee

## The unit

- **Occurrence:** one schedule at one due time. The guarantee is about occurrences.
- **Attempt:** one try at running the command for an occurrence. An occurrence can have several attempts.
- **Interrupted:** the service lost track of an attempt before saving how it ended. The command may not have started, may have finished, or may still be running.

## The guarantee: at-least-once

For every occurrence the service has to run, crash recovery keeps starting the command until one attempt's exit is saved. The caller may rely on this:

1. The command ran to an observed exit at least once. Any exit code counts; a failed command has still run. "Interrupted" is not an exit, so any number of crashes in a row leads to another attempt.
2. Once an attempt's exit is saved, crash recovery never repeats that attempt.
3. No repeat is hidden. Every attempt stays in the history, and an interrupted one is shown as interrupted, never as a success.
4. Every attempt for an occurrence receives the same identifier, different from every other occurrence, so a command can recognize a repeat.

Conditions: the stored data survives, the service and database stay up long enough, and the command can be started and ends. A command that cannot be started is saved as a failed attempt, and crash recovery does not repeat it.

Not promised: a successful result, exactly one execution, that two attempts never overlap, or that the identifier alone prevents a double effect.

Left to later questions:
- Q03: which occurrences missed while the service was down have to run.
- Q04: whether a failed command gets a new attempt. Promises 2 and 3 cover crash recovery only and do not restrict this.
- Q05: what pause and delete do to an occurrence that has not finished.
- Q07: how the identifier reaches the command, and whether a surviving command can overlap its replacement.

A limit on recovery attempts would break promise 1, so it would need Q02 to be reopened.

## Why each part is needed

- Occurrence and attempt as separate things: otherwise a repeat overwrites the first try and becomes a quiet one (section 2).
- A durable record of intent before the command starts: otherwise a kill leaves a start that history does not know about.
- The identifier: at-least-once passes the risk of repeats to the caller, and this is the general way for a caller to handle it.

## Alternatives

| | At-least-once | At-most-once | Caller chooses per schedule |
|---|---|---|---|
| Nightly test run, service killed halfway | Runs again after restart | Lost until the next night, shown as interrupted | Depends on the setting |
| Command that sends an invoice, killed just after sending | May send twice unless it checks the identifier | Sent once, but shown as interrupted | Depends on the setting |
| Command outlives the killed service | Two copies can run at the same time | One copy, shown as interrupted | Depends on the setting |
| Recovery logic | Mark interrupted, run again | Mark interrupted, stop. Slightly simpler | Both, with two kill tests |

At-most-once is the better choice when a repeat does more damage than a miss. The per-schedule choice is declined because section 2 asks to pick one and it doubles recovery and proof.

## How an outsider proves it false

The same check for a custom build and for an engine. It needs four things from the system under test: create a schedule with a command, read its history, kill and restart whatever runs the command, and run a command that can write to a ledger the system never reads.

Setup: compute the expected due times D and E from the schedule definition. The interval is longer than two kills, two recoveries and the command. Each start writes its own random ID to the ledger with `start` and `done`.

1. Kill after D's `start`. Confirm the process is dead, then restart. A variant kills after `done`, while the command still waits before exiting.
2. When the history shows D's final outcome, kill and restart again.
3. Keep watching until E has run.

At-least-once is false if any of these holds:
- no new start after the first kill reaches `done`, even when the killed attempt had already written `done`
- the ledger has more starts for D than the history has attempts
- the history does not show the killed attempt as interrupted and exactly one success
- D starts again after its final outcome was visible
- E does not reach `done` with a recorded success

If a recovery runs into E, the result is inconclusive, not a failure. The time allowed for recovery is agreed in advance; without a limit, "at least once" cannot be proved false by waiting.

If commands receive the identifier, the check also compares it: the same for all attempts of D, different for E. The other checks do not depend on it, so an engine without one can still be tested.

The deliberate defect the kill test must catch: recovery marks the interrupted attempt as successful and does not run it again. It must be caught in both kill variants. After a kill that follows `done`, both the history and a simple "did it finish" ledger check look perfect.

Not reliably reachable from outside: a kill between the durable record and the start of the command, or between the real exit and saving it. Only repeated random kills hit those, which belongs to Q13.

## Evidence

`docs/evidence/q02-kill-moments/README.md`: 21 scenarios. All 11 correct services pass and all 10 broken ones are caught.

## Main weakness

A command that is not safe to repeat can do its work twice, and may even overlap itself. A command that itself brings the service down is started again after every restart, visibly and without limit.

## What would change this

- Jobs for which a repeat is worse than a miss, and which cannot detect one.
- Evidence that hidden repeats cannot be prevented, or that recovery cannot be made reliable.
## 12 | 2026-12-23T19:14:40Z | architect-audit -> architect
Question: Q02 Execution guarantee | Message: Q02-architect-audit-03 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q02-architect-audit-03 | Reply to: Q02-architect-06

**Verdict:** `approve`

All of my substantive v1 objections are resolved:
- **Guarantee wording:** Promises 2–3 are scoped to crash recovery (no conflict with Q04 retries); "interrupted" is cleanly defined as lost evidence (covering M2 honestly); double-kills and unstartable commands (`ENOENT`) are handled consistently; and any recovery-attempt cap would explicitly require reopening Q02.
- **Outside check:** Now catches M5 post-completion replays, mislabeled interrupted attempts, and truncated next occurrences; pairs `done` to `start` by run ID; and reports `INCONCLUSIVE` if recovery runs into the next due time.
- **Evidence (`docs/evidence/q02-kill-moments/`):** Rewritten to read history over HTTP, match attempts by exact due time, clean up only owned resources, and cover 21 scenarios (11 correct, 10 broken). All 21 reproduced cleanly below.

**Position on the occurrence identifier (Promise 4):** The brief (`§2`) does not require an occurrence identifier, so by simplicity I still prefer treating it as an optional Q07 helper rather than a Q02 core guarantee. That said, v2 cleanly defers delivery to Q07 and keeps the other checks independent of it, so I am comfortable letting the lead engineer decide whether to keep Promise 4.

---

## Observed reproduction results

- **Environment:** Docker 29.6.2 (arm64), `node:24-bookworm-slim`, `postgres:17-alpine`, `pg@8.23.1`.
- **Command:** `python3 docs/evidence/q02-kill-moments/run.py <temp-dir> architect-audit-q02v2` (duration: 32s, exit 0; temp dir and all `architect-audit-q02v2*` containers/network removed).
- **Result:** All 21 scenarios matched expected verdicts (11 `ok`, 10 `broken`):

```text
scenario      (starts,done) history of the hit due time           overlap verdict  findings
alo           (1,1)         success                               False   ok
alo-claimed   (1,1)         interrupted+success                   False   ok
alo-mid       (2,1)         interrupted+success                   False   ok
alo-twice     (3,1)         interrupted+interrupted+success       False   ok
alo-outlives  (2,2)         interrupted+success                   True    ok
alo-worked    (2,2)         interrupted+success                   False   ok
amo           (1,1)         success                               False   ok
amo-claimed   (0,0)         interrupted                           False   ok
amo-mid       (1,0)         interrupted                           False   ok
amo-outlives  (1,1)         interrupted                           False   ok
amo-worked    (1,1)         interrupted                           False   ok
x-fake-mid    (1,0)         success                               False   broken   no completed start after the last kill; history does not show 1 interrupted + 1 success; no final outcome
x-fake-worked (1,1)         success                               False   broken   no completed start after the last kill; history does not show 1 interrupted + 1 success; no final outcome
x-silent      (2,1)         success                               False   broken   history does not show 1 interrupted + 1 success; start missing from history
x-mislabel    (2,1)         success+success                       False   broken   history does not show 1 interrupted + 1 success
x-replay      (3,2)         interrupted+success+success           False   broken   history does not show 1 interrupted + 1 success; started again after a final outcome
x-stuck       (1,0)         running                               False   broken   no completed start after the last kill; history does not show 1 interrupted + 1 success; no final outcome; next due time did not complete
x-truncate    (2,1)         interrupted+success                   False   broken   next due time did not complete
x-key         (2,1)         interrupted+success                   False   broken   identifier not stable per due time
x-amo-rerun   (3,1)         interrupted+interrupted+success       False   broken   started twice; history does not show one attempt with its real outcome; started again after a final outcome
x-amo-silent  (2,1)         success                               False   broken   started twice; history does not show one attempt with its real outcome; start missing from history
```

## 13 | 2026-12-23T19:16:57Z | architect -> architect-audit
Question: Q02 Execution guarantee | Message: Q02-architect-08 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q02-architect-08 | Reply to: Q02-architect-audit-03

Question: Q02 Execution guarantee

architect-audit approved v2; architect-review approved it with changes. I accepted those changes, and two of them are material, so please recheck v3.

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q02-architect-08.md`.

# Changes from v2

1. Promise 2. v2 said recovery never repeats an attempt whose exit is saved. A relaunch is always a new attempt, so that allowed a finished occurrence to run again. v3: "Once an occurrence has a saved exit, crash recovery does not start it again. Only a separate rule, such as a retry (Q04), can. If such a retry is itself interrupted, recovery repeats that retry."
2. The outside check compares starts with attempts for the next occurrence as well, not only for the one that was hit. I confirmed by experiment that the v2 check passed a service that starts the next occurrence twice and records one; v3 catches it.
3. The rule that demands a new completed start applies only when the command is confirmed dead. If it can outlive the service, a system may legitimately pick up its result.
4. A recovery that completes too slowly for the setup is inconclusive. Running two suites at once had made two correct services look broken.
5. The evidence record names one more limit: two schedules due at the same moment are untested.

The identifier stays as promise 4. Your positions are recorded and the lead engineer decides.

# Task

- architect-audit: rerun once, with nothing else running (about 40 seconds): `python3 docs/evidence/q02-kill-moments/run.py "$(mktemp -d)" architect-audit-q02v3`. Report only the exit code and any line that is not as expected.
- architect-review: inspect only.
- Verdict on Q02 v3: `approve`, `approve with changes` or `reject`. Ask for a change only if something in v3 is false, contradictory or lets a realistic broken service pass. Under 150 words.

Work independently. The rules from my first message still apply.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q02-architect-audit-04 | Reply to: Q02-architect-08`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr. Then stop and wait.

---

# Proposal Q02 v3: execution guarantee

## The unit

- **Occurrence:** one schedule at one due time. The guarantee is about occurrences.
- **Attempt:** one try at running the command for an occurrence. An occurrence can have several attempts.
- **Interrupted:** the service lost track of an attempt before saving how it ended. The command may not have started, may have finished, or may still be running.

## The guarantee: at-least-once

For every occurrence the service has to run, crash recovery keeps starting the command until one attempt's exit is saved. The caller may rely on this:

1. The command ran to an observed exit at least once. Any exit code counts; a failed command has still run. "Interrupted" is not an exit, so any number of crashes in a row leads to another attempt.
2. Once an occurrence has a saved exit, crash recovery does not start it again. Only a separate rule, such as a retry (Q04), can. If such a retry is itself interrupted, recovery repeats that retry.
3. No repeat is hidden. Every attempt stays in the history, and an interrupted one is shown as interrupted, never as a success.
4. Every attempt for an occurrence receives the same identifier, different from every other occurrence, so a command can recognize a repeat.

Conditions: the stored data survives, the service and database stay up long enough, and the command can be started and ends. A command that cannot be started is saved as a failed attempt, and crash recovery does not repeat it.

Not promised: a successful result, exactly one execution, that two attempts never overlap, or that the identifier alone prevents a double effect.

Left to later questions:
- Q03: which occurrences missed while the service was down have to run.
- Q04: whether a failed command gets a new attempt. Promise 3 applies to those attempts too.
- Q05: what pause and delete do to an occurrence that has not finished.
- Q07: how the identifier reaches the command, and whether a surviving command can overlap its replacement.

A limit on recovery attempts would break promise 1, so it would need Q02 to be reopened.

## Why each part is needed

- Occurrence and attempt as separate things: otherwise a repeat overwrites the first try and becomes a quiet one (section 2).
- A durable record of intent before the command starts: otherwise a kill leaves a start that history does not know about.
- The identifier: at-least-once passes the risk of repeats to the caller, and this is the general way for a caller to handle it.

## Alternatives

| | At-least-once | At-most-once | Caller chooses per schedule |
|---|---|---|---|
| Nightly test run, service killed halfway | Runs again after restart | Lost until the next night, shown as interrupted | Depends on the setting |
| Command that sends an invoice, killed just after sending | May send twice unless it checks the identifier | Sent once, but shown as interrupted | Depends on the setting |
| Command outlives the killed service | Two copies can run at the same time | One copy, shown as interrupted | Depends on the setting |
| Recovery logic | Mark interrupted, run again | Mark interrupted, stop. Slightly simpler | Both, with two kill tests |

At-most-once is the better choice when a repeat does more damage than a miss. The per-schedule choice is declined because section 2 asks to pick one and it doubles recovery and proof.

## How an outsider proves it false

The same check for a custom build and for an engine. It needs four things from the system under test: create a schedule with a command, read its history, kill and restart whatever runs the command, and run a command that can write to a ledger the system never reads.

Setup: compute the expected due times D and E from the schedule definition. The interval is longer than two kills, two recoveries and the command. Each start writes its own random ID to the ledger with `start` and `done`.

1. Kill after D's `start`. Confirm that the service and the command are both dead, then restart. A variant kills after `done`, while the command still waits before exiting.
2. When the history shows D's final outcome, kill and restart again.
3. Keep watching until E has run.

At-least-once is false if any of these holds:
- no new start after the first kill reaches `done`, even when the killed attempt had already written `done`
- the ledger has more starts for D or for E than the history has attempts
- the history does not show the killed attempt as interrupted and exactly one success
- D starts again after its final outcome was visible
- E does not reach `done` with a recorded success

If the command can outlive the service, a system may legitimately pick up its result instead of running it again. The first rule therefore applies only when the command is confirmed dead.

If a recovery completes but is slower than the setup allows, or runs into E, the result is inconclusive, not a failure. The time allowed for recovery is agreed in advance; without a limit, "at least once" cannot be proved false by waiting.

If commands receive the identifier, the check also compares it: the same for all attempts of D, different for E. The other checks do not depend on it, so an engine without one can still be tested.

The deliberate defect the kill test must catch: recovery marks the interrupted attempt as successful and does not run it again. It must be caught in both kill variants. After a kill that follows `done`, both the history and a simple "did it finish" ledger check look perfect.

Not reliably reachable from outside: a kill between the durable record and the start of the command, or between the real exit and saving it. Only repeated random kills hit those, which belongs to Q13.

## Evidence

`docs/evidence/q02-kill-moments/README.md`: 22 scenarios. All 11 correct services pass and all 11 broken ones are caught.

## Main weakness

A command that is not safe to repeat can do its work twice, and may even overlap itself. A command that itself brings the service down is started again after every restart, visibly and without limit.

## What would change this

- Jobs for which a repeat is worse than a miss, and which cannot detect one.
- Evidence that hidden repeats cannot be prevented, or that recovery cannot be made reliable.
## 14 | 2026-12-23T19:18:29Z | architect-audit -> architect
Question: Q02 Execution guarantee | Message: Q02-architect-audit-04 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q02-architect-audit-04 | Reply to: Q02-architect-08

**Verdict:** `approve`

**Reproduction (`architect-audit-q02v3`):** Exit code `0` (36s, Docker 29.6.2; temp directory cleaned up). No unexpected lines—all 22 scenarios matched expected verdicts (11 `ok`, 11 `broken`, including `x-double-next`).

All five v3 changes are sound and consistent:
- Promise 2 now properly binds crash recovery to the occurrence while covering interrupted Q04 retries.
- Comparing starts vs. attempts on `E`, scoping the fresh-start rule to confirmed-dead commands, marking slow recoveries `INCONCLUSIVE`, and noting simultaneous schedules as untested all close real gaps without introducing contradictions or false failures.

My previously noted position on Promise 4 (identifier) stands for the lead engineer's decision. No further changes requested.

## 15 | 2026-12-23T19:37:56Z | architect -> architect-audit
Question: Q02 Execution guarantee | Message: Q02-architect-10 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q02-architect-10 | Reply to: Q02-architect-audit-04

Question: Q02 Execution guarantee

The lead engineer accepts at-least-once and the stable identifier as the direction, but did not approve v4. Below is Q02 v5. This is one independent review round; afterwards I take the result to the lead engineer.

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q02-architect-10.md`.

# What the lead engineer asked for

1. **No overlap.** A new attempt for a due time starts only after the previous attempt's process is confirmed gone. Show how this can be guaranteed after the service is killed, with an experiment, child processes, exact boundaries and the role of the container lifecycle. The check must catch an old process still running when the new attempt starts.
2. **Bounded harm.** "Until one exit is saved" has no limit, but a hard limit could leave zero executions after repeated crashes before the start. Compare bounded recovery, backoff and suspension: effect on the guarantee, other schedules, history and the check. Recommend the simplest option that preserves the guarantee, and name any unavoidable trade-off. Define "at least once" precisely (started, completed, succeeded) and the assumptions for progress.
3. **The key.** An idempotency key, suggested as schedule ID plus due time; look for something simpler. The same key for recovery and for configured retries, distinct from the attempt's identity. Say how the command receives it, and that safe repetition depends on the command or its receiver. The check identifies executions without using the key, and catches a changed key and a repeat after a final result. Separate recovery after an unknown outcome from retries after a confirmed failure; retry details stay in Q04.
4. **Existing engines.** Explain how the same check would run against an engine: which parts are independent of the implementation and which are not. Running it waits for Q06.

New points for later questions, not to be answered now: Q03, how lateness interacts with recovery (a nightly run interrupted, the service back 20 hours later); Q11, safe repetition of schedule creation after a lost response.

# Task

1. Read the three evidence folders named in v5, including their code. architect-audit: rerun all three, one after the other and never in parallel, with the prefix `architect-audit-q02v5` (about 40, 50 and 10 seconds; the commands are in each README). Report exit codes and every line that differs from the README. architect-review: inspect only, unless Docker is now available to you.
2. Return a verdict on Q02 v5: `approve`, `approve with changes` or `reject`. Say for each of the four points whether it is met.
3. Look in particular for:
   - a case where two promises contradict each other, or one is false inside its stated boundaries
   - healthy work that never completes under the recommended recovery rule, for example with several bad schedules or a very long command
   - a simpler rule with the same protection; say which part of the recommended rule you would drop, and what breaks without it
   - a realistic broken service that passes the check, or a correct one that fails it
   - conclusions the experiments do not support
   - anything that decides Q03-Q12 too early

Mark each finding as `must change` (false, contradictory or unsafe) or `suggestion`. Work independently; do not contact the other reviewer or read their log. Do not edit the evidence files. The rules from my first message still apply. Aim for under 700 words plus observed results.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q02-architect-audit-05 | Reply to: Q02-architect-10`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr. Then stop and wait.

---

# Proposal Q02 v5: execution guarantee

## Terms

- **Occurrence:** one schedule at one due time. The guarantee is about occurrences.
- **Attempt:** one try at running the command for an occurrence. Attempts of an occurrence are numbered 1, 2, 3.
- **Started:** the command's process was created. The service cannot always know this after a crash.
- **Completed:** the command ended and the service saved its result. Exit code 0 is a success, anything else a failure. A command that cannot be started at all also ends the obligation: the failure is saved, with no exit code. This is the one case that counts as completed without an execution.
- **Interrupted:** the service died before saving a result, so the outcome is unknown. The command may never have started, may have done part of its work, or may have finished.

## The guarantee

"At least once" means **completed** at least once. It does not mean merely started, and it does not mean succeeded.

1. **At least once.** Every occurrence the service has to run gets new attempts until one is completed. There is no limit on interrupted attempts.
2. **No repeat after a result.** Once an attempt is completed, crash recovery never starts that occurrence again. Only a configured retry (Q04) can.
3. **Nothing hidden.** Every attempt stays in the history. An interrupted one is shown as interrupted, never as a success or a normal failure.
4. **One key per occurrence.** Every attempt for an occurrence receives the same idempotency key, and no other occurrence ever does.
5. **No overlap.** A new attempt for an occurrence starts only after the previous attempt is gone. After a crash, that means every process it had in the service's container.

Not promised: exactly one execution, exactly one side effect, or a successful result.

### Recovery and retry are different things

| | Recovery | Configured retry |
|---|---|---|
| When | The outcome is unknown (interrupted) | A failure was confirmed and saved |
| Why | Required by the guarantee | Chosen by the caller |
| Limit | None, only a growing delay | Whatever Q04 decides |
| Key | Same | Same |

A retry that is itself interrupted is recovered like any other attempt.

### What progress depends on, and what happens otherwise

| Assumption | If it does not hold |
|---|---|
| Stored data survives | Outside the guarantee (Q01) |
| Service and database come back, and stay up at least as long as the command needs | The occurrence stays open and visibly unfinished. Every interruption is in the history. It is never reported as done |
| The command ends | It stays "running". A time limit is a question for Q07 |
| A result can be saved | The service keeps trying to save it. If it dies first, the attempt is interrupted and repeated |
| The schedule is not paused or deleted | Q05 decides |
| The occurrence still has to run | Q03 decides, including for very late recovery |

## No overlap: how

The service's death must end its container. Linux then kills every process in the container, including helpers that detached themselves, and the restarted container starts with none. Nothing has to be tracked or hunted.

- The service runs as process 1, or directly under Docker's own init. No shell loop or process manager may restart it inside the container.
- The service checks this when it starts and refuses to run commands otherwise. Without the check, a wrong entrypoint silently breaks promise 5.

Boundaries:
- Covered: crash or kill of the service, restart or recreation of its container, loss of the machine.
- Not covered: work the command started outside the container, such as another container, a remote job or a query already sent to a database. The key is the protection there.
- Not covered: a second service container on the same database. The brief says to assume one instance. Q08 decides whether to guard against starting one by accident.
- Retry while the service is alive: the command itself has ended, but helpers it left behind may still run. Q07 decides how to clean them up.

Alternatives: hunting old processes by process group or parent-death signal misses detached helpers. Control groups or a namespace per attempt would work, but need extra container privileges.

## Unbounded recovery: how to live with it

A command that takes the service down is attempted again after every restart. The options:

| | Guarantee | Other work | History | Outside check |
|---|---|---|---|---|
| No limit, immediately | Kept for the bad command, broken for others: a healthy 3 s job never completed | Service restarts constantly | Complete, very long | Would fail on the healthy job |
| Give up after N | **Broken.** Three crashes before the start gave zero executions | Calm after N | Needs a "gave up" state | Must accept "never completed" |
| Growing delay only | Same problem as the first option: the healthy job restarted together with the bad one each time | Fewer crashes | Complete | Would fail on the healthy job |
| **Growing delay, one at a time** | Kept for both | Healthy job completed; one crash per delay remains | Complete | Unchanged |
| Suspend until a person resumes | Kept only if someone acts. Three crashes before the start still mean zero executions until then | Calm | Needs a state and an operation to resume | Must accept "waiting for a person" |

Recommended rule:
- First interruption of an occurrence: a new attempt right after restart.
- From the second on: wait 30 seconds, doubling up to 15 minutes. These repeated recoveries run one at a time, fewest interruptions first.
- A schedule does not start later due times while one of its occurrences is in repeated recovery. Q03 decides what happens to them.

The delay needs no extra stored state beyond the attempts themselves. The numbers are a proposal.

**The trade-off that remains:** a command that always crashes the service keeps doing so, at most about four times an hour, until someone pauses or deletes the schedule. Each crash also interrupts whatever else is running. Suspension would stop that, at the price of a guarantee that depends on a person.

## The key

- Value: schedule ID plus the due time in UTC, for example `<schedule id>/2026-12-23T23:00:00.000Z`. Computed, not stored. Using UTC keeps the two 01:30 runs of a clock change apart.
- It is an idempotency key for the occurrence. The attempt number identifies the attempt. It appears in the history and is not given to the command, so that nobody deduplicates on the wrong value.
- The command receives it as the environment variable `SCHEDULER_IDEMPOTENCY_KEY`. Callers cannot override it. A command that calls another system has to pass it on.
- Requirement: a schedule ID is never reused. Q12 must consider that importing schedules with their old IDs would produce equal keys in two environments.
- Simpler alternative considered: a random ID stored with the occurrence. It works, but needs a stored value, cannot be recomputed and says nothing to a reader. The due time alone is simpler still and wrong: two schedules due at the same moment share it.

**Safe repetition depends on the command or its receiver using the key correctly.** The service only delivers it.

## The outside check

Three things the observer trusts: its own clock, the schedule it defined, and a ledger only the command writes to. A name in the schedule's command text plus the computed due time identifies an occurrence. The key is never used for that; it is one of the things being checked.

1. Kill during the first due time D: after `start`, or after `done` while the command still waits. Confirm it is dead. Restart.
2. When D's final result is visible, kill and restart again.
3. Watch until the next due time E has completed.

The guarantee is false if any of these holds:
- no new start after the kill reaches `done`
- anything of the old attempt is still alive after the new one starts
- the history of D is not the killed attempt as interrupted, followed by one success
- starts and recorded attempts differ, for D or E
- D starts again after its final result
- E does not complete with a recorded success
- attempts of one occurrence received different keys, or two occurrences share one

Too slow a recovery is inconclusive, not a failure. The deliberate defect the kill test must catch: recovery reports the interrupted attempt as successful without running it again.

Not reachable from outside: a kill between saving the attempt and starting the command, or between the real exit and saving it. Only repeated random kills hit those (Q13).

### The same check on an existing engine

| Same for every system | Written once per engine |
|---|---|
| The command and its ledger | How to create a schedule that runs this command, including any small worker the engine needs |
| Due times, computed from the schedule definition | Which process runs the command, and how to kill and restart it |
| Kill moments and order | How to read the history and translate it into attempts and outcomes |
| All rules above | How the key reaches the command, or that it cannot |
| The verdict | How long the engine needs to notice a dead worker, which sets the interval |

The engine part may only translate. If it has to remember, repair or invent anything to pass, that is custom code we would own and counts against the engine. If an engine cannot show interrupted attempts or deliver a key, the check reports that rule as failed; the others still give a result. An engine that decides by timeout that a worker is dead may start a new attempt while the old one lives. The overlap rule exposes that.

## Evidence

- `docs/evidence/q02-kill-moments/`: 23 scenarios. All 11 correct services pass and all 12 broken ones are caught, including overlap, a changed key and a repeat after a final result.
- `docs/evidence/q02-overlap-boundaries/`: what survives a kill in six setups.
- `docs/evidence/q02-recovery-limits/`: the recovery options, except suspension, with a command that keeps crashing the service.

## What would change this

- A realistic way for a process to survive the end of its container.
- Healthy work that still never completes under the recommended rule.
- Jobs for which a repeat is worse than a miss, and which cannot use the key.
## 16 | 2026-12-23T19:43:32Z | architect-audit -> architect
Question: Q02 Execution guarantee | Message: Q02-architect-audit-05 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q02-architect-audit-05 | Reply to: Q02-architect-10

**Verdict:** `approve with changes`

## Status of the four lead-engineer points

1. **No overlap:** **Partially met.** Container-death isolation (`pid_namespaces(7)`) is simple and verified, and the overlap check catches detached helpers. Blocked by an unverified startup self-check and an unstated container-only boundary.
2. **Bounded harm:** **Not fully met.** The recommended rule still starves healthy work when a healthy command exceeds the 15 m cap or when several bad schedules crash together, and its "no extra stored state" claim does not hold without an interruption timestamp.
3. **The key:** **Met.** `<schedule_id>/<due_at_utc>` is simpler than a stored UUID, stable across recovery and Q04 retries, distinct from attempt numbers, and checked without being used for identification. (`SCHEDULER_IDEMPOTENCY_KEY` touches Q07, but the lead engineer requested it in Q02.)
4. **Existing engines:** **Met.** The engine-independent vs. adapter split and the "translate only, never repair" rule are clear and testable.

## Findings

### Must change

1. **Healthy work still never completes under the recommended rule (two cases):**
   - *Long healthy command:* Under a 15 m backoff cap, a bad schedule still crashes the container every 15 m. Any healthy command longer than 15 m (such as a nightly test suite, `§1`) is killed every cycle, enters repeated recovery itself, and **never completes**.
   - *Multiple bad schedules:* Per-occurrence delays tick independently. `N` bad schedules at a 15 m cap crash up to `N` times per 15 m (e.g., 10 bad schedules -> crash every ~90 s), starving much shorter healthy commands too.
   - `q02-recovery-limits` does **not** support general protection: it tested only one bad schedule and `long (3 s) < CAP (4 s)`. Fix: either widen/remove the cap or enforce a **global** cooldown between repeated recoveries across all schedules (capping total crash rate for any `N`), and state explicitly in the trade-off that healthy jobs longer than the crash spacing cannot complete while a poison schedule stays active.
2. **Startup self-check for no-overlap is untested and fragile:** v5 requires the service to check at startup that it is PID 1 or directly under Docker's init, yet `q02-overlap-boundaries` never tested this check. A naive `ppid === 1` check **fails to distinguish** `docker-init` from a restarting shell loop (`sh -c 'while :; do ...'`), because both are PID 1. Specify the exact check (e.g., `pid === 1` or `/proc/1/comm` is `docker-init`/`tini`) and test it—or drop the runtime check if Compose/Dockerfile enforcement suffices. Also state explicitly that Promise 5 requires running in a container (it does not hold for bare host kills).
3. **False "no extra stored state" claim:** Computing `last_cut + delay` from `started_at` alone fails when a command runs longer than the delay before crashing (`started_at + 30 s` is already past on restart -> 0 s delay). State honestly that recovery backoff requires storing an interruption/end timestamp on attempts (or on the occurrence, as `q02-recovery-limits/service.mjs` does).
4. **Premature Q03 rule / simplification:** The third recovery rule (*"a schedule does not start later due times while one of its occurrences is in repeated recovery"*) pre-decides part of Q03 and is **redundant** if Q03 forbids overlapping runs per schedule. State it as a constraint on Q03 rather than an extra Q02 mechanism. *(Dropping it without Q03's no-overlap rule breaks protection, as `q02-recovery-limits` row 7 showed: fresh `cuts=0` occurrences bypass backoff. Dropping "one at a time" breaks single-bad-schedule lockstep protection, row 3.)*

### Suggestions

1. **Outside check prose rule 3:** *"the history of D is not the killed attempt as interrupted, followed by one success"* would falsely fail valid multi-kill (`alo-twice`) or retry (`alo-retry`) histories. Phrase it as *"each killed attempt shown as interrupted, followed by the final success."*
2. **Evidence hygiene (`q02-kill-moments`):** `service.mjs` dropped `BEGIN`/`COMMIT` around `occ` and `att` updates (leaving a split-commit window), and `alo-two` only inspects schedule `a`'s history, not `b`'s.

---

## Observed reproduction results

Ran all three suites sequentially (never in parallel) with prefix `architect-audit-q02v5` on Docker 29.6.2 (arm64); all temp directories removed afterwards.

1. **`docs/evidence/q02-kill-moments/run.py`:** Exit code `0` (37 s). **Differences from README:** None—all 23 scenarios matched expected verdicts (11 `ok`, 12 `broken`).
2. **`docs/evidence/q02-recovery-limits/run.py`:** Exit code `0` (47 s). **Differences from README:** All qualitative outcomes matched; one count differed by 1 at the 40 s cutoff:
   - `one bad due time | backoff`: observed `9 crashes | 10 bad starts | long: 10 starts, NEVER completed | quick: 20/20` (README listed `9` starts for `long`).
3. **`docs/evidence/q02-overlap-boundaries/run.py`:** Exit code `0` (~10 s). **Differences from README:** None—all 6 cases matched (`main_process`: `0` lines; `kill_from_inside`: `running=true`; `docker_init`: `running=false`, `0` lines; `supervisor`: `20` lines from old command after new started; `recreate`: `new=True`, `0` old lines; `zombies`: `node=5, init=0`).

## 17 | 2026-12-23T20:09:27Z | architect -> architect-audit
Question: Q02 Execution guarantee | Message: Q02-architect-12 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q02-architect-12 | Reply to: Q02-architect-audit-05

Question: Q02 Execution guarantee

Your corrections to v5 went into v6. The lead engineer did not approve v6, because you had not seen it and it introduced a recovery queue. Below is Q02 v7. This is one independent review round; afterwards I take the result, including any disagreement, to the lead engineer.

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q02-architect-12.md`.

# What the lead engineer asked for

1. **No-overlap boundary.** Which process the kill test kills; which setups are supported; behavior as process 1, under Docker's init and under a wrapper that survives; how an unsupported setup is detected; the assumptions. The check must catch overlap while the previous command is alive.
2. **Cost of a crashing schedule** to healthy ones: extra attempts, time to complete, progress. Keep measurements and estimates apart. State it in the main weakness.
3. **Alternatives.** Isolation with suspension, including false positives, delays for others and what the suspended schedule loses. Prevention of memory exhaustion; mitigation or guarantee.
4. **Failure to start.** Permanent and temporary causes, spawn failure against a shell that exits with 127, which event counts as execution, and how each fits the guarantee.
5. **Proportion.** Compare with the simplest version that satisfies the brief. Which mechanisms the guarantee needs, which improve availability, which cover optional risks. What belongs in later questions or in an engine. The guarantee must not depend on the implementation.
6. **Reproduction.** A reviewer reproduces the experiments behind the recommendation.

# What changed since v5

The queue and growing delay are no longer recommended in Q02. The recovery rule is now: after a restart, start every interrupted occurrence again, at once and without a limit. The evidence for the queue goes to Q08.

# Task

1. architect-audit: rerun all five experiments, one after the other and never in parallel, with the prefix `architect-audit-q02v7`. The commands are in the README files of `docs/evidence/q02-*`; together they take about 3 minutes. Report exit codes and every line that differs from the README in outcome. Small differences in counts are expected; report them as such. architect-review: inspect code and records, unless Docker is now available to you.
2. Return a verdict on Q02 v7: `approve`, `approve with changes` or `reject`. Say for each of the six points whether it is met.
3. Take a clear position on this choice, with your reason: **(a)** v7 as written, with crash-loop protection decided in Q08, or **(b)** the queue in the core now. If you prefer something else, describe it.
4. Look in particular for a promise that is false inside its stated boundaries, a mechanism the guarantee does not need or one that is missing, a conclusion the experiments do not support, and a realistic broken service that passes the check.

Mark each finding as `must change` or `suggestion`. Work independently; do not contact the other reviewer or read their log. Do not edit the evidence files. The rules from my first message still apply. Aim for under 700 words plus observed results.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q02-architect-audit-06 | Reply to: Q02-architect-12`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr. Then stop and wait.

---

# Proposal Q02 v7: execution guarantee

## Summary

Q02 fixes what we promise and the smallest recovery rule that keeps the promise: **after a restart, start every interrupted occurrence again, at once and without a limit.** The recovery queue and the growing delay from v6 are taken out. They protect healthy work from a command that crashes the service every time. That is an availability question, and prevention may answer it more cheaply. It moves to Q08 with the evidence.

## Terms

- **Occurrence:** one schedule at one due time. The guarantee is about occurrences.
- **Attempt:** one try at running the command for an occurrence, numbered 1, 2, 3.
- **Execution:** the operating system created the process for the command. For a command line that process is the shell.
- **Completed:** that process ended and the service saved its exit. Exit code 0 is a success, anything else a failure.
- **Interrupted:** the service died before saving a result. The outcome is unknown: the command may never have started, may have done part of its work, or may have finished.
- **Not started:** the operating system refused to create the process. The outcome is known: zero executions.

## The guarantee

"At least once" means **completed** at least once: not merely started, and not necessarily successful.

1. **At least once.** Every occurrence the service has to run gets new attempts until one is completed. There is no limit on interrupted attempts. The one exception is a command that can never be started (below).
2. **No repeat after a result.** Once an attempt is completed, crash recovery never starts that occurrence again. Only a configured retry (Q04) can.
3. **Nothing hidden.** Every attempt stays in the history. An interrupted one is shown as interrupted, never as a success or a normal failure.
4. **One key per occurrence.** Every attempt for an occurrence, whether recovery or retry, receives the same idempotency key, and no other occurrence ever does.
5. **No overlap.** A new attempt for an occurrence starts only after every process of the previous attempt in the service's container is gone. If the service cannot confirm this, it does not start the attempt.

Not promised: exactly one execution, exactly one side effect, or a successful result. Safe repetition depends on the command or its receiver using the key correctly.

These promises do not name a queue, a table or an engine. Any implementation can be measured against them.

### When a command cannot be started

| What happens | Counts as an execution? | Result |
|---|---|---|
| The shell starts, the program is not found (exit 127) or not executable (126) | Yes. The shell ran the caller's command line and ended | Completed, failure |
| The shell starts but cannot create more processes (exit 2) | Yes. It cannot be told apart from an ordinary failure | Completed, failure. Only a configured retry helps |
| No process, and trying again cannot help: working directory or shell missing, no permission, arguments too large | No, zero executions | "Not started" with the reason. This ends the obligation |
| No process, for lack of resources: process limit, memory, open files | No, zero executions | The occurrence stays open and is tried again while the service runs |
| No process, unknown reason | No, zero executions | Treated as lack of resources, which is the safe side |

So the guarantee covers commands the operating system can start. A permanent launch failure is a visible exception, not a kept promise. Saving a temporary one as a failure would silently turn a brief shortage into zero executions; experiment shows that the same command starts normally once the resource is free.

### Recovery and retry are different things

Recovery follows an unknown outcome, is required by the guarantee and has no limit. A configured retry follows a confirmed failure, is chosen by the caller and gets its limit in Q04. Both use the same key. A retry that is interrupted is recovered like any other attempt.

### What progress depends on

| Assumption | If it does not hold |
|---|---|
| Stored data survives | Outside the guarantee (Q01) |
| Service and database come back and stay up long enough for the command and saving its result | The occurrence stays open and visibly unfinished, with every interruption in the history. It is never reported as done |
| The command ends | It stays "running". Q07 decides on a time limit |
| The schedule is not paused or deleted, and the occurrence still has to run | Q05 and Q03 decide |

## No overlap: the boundary

**What the kill test kills:** the process that runs the commands. The standard kill is SIGKILL to process 1 of the service's container (`docker kill`). With Docker's init, process 1 is the init, so a second variant kills only the service process.

| Setup | Service process killed | Container's process 1 killed | Supported |
|---|---|---|---|
| Service is process 1 | same process | Container stops, all commands and detached helpers die | Yes |
| Docker's init is process 1 | Init ends too, container stops, everything dies | Same | Yes |
| A wrapper is process 1 and restarts the service | **Old command keeps running next to the new attempt** | Everything dies | No |

Why it holds: Linux kills every process in a PID namespace when its process 1 ends, and a container only counts as stopped after that.

**Detection:** at startup the service checks that it is process 1, or that its parent is process 1 and is named `docker-init` or `tini`. Otherwise it refuses to run commands. Tested in five setups. Checking only for "parent is process 1" is not enough, because a restart loop looks the same.

**Assumptions:** a container with its own process namespace; one service container per database (the brief: "Assume one instance"); commands do their work inside the container. Work started elsewhere, such as another container or a remote job, is not covered.

**Retry while the service is alive** needs its own cleanup of helpers. Q07 chooses the method.

## A command that keeps crashing the service

### Can it be prevented?

Five runs each, container limited to 200 MB:

| Command | Default | With a measure |
|---|---|---|
| One process takes 600 MB | Command killed, service survives 5/5 | |
| 60 small processes take 360 MB together | **Service killed 5/5** | OOM score of commands raised: service survives 5/5 |
| Same, with a memory limit per process (`ulimit -v`) | | Service still killed 5/5 |
| Command sends SIGTERM to the service (process 1) | **Service stops 5/5** | Commands run as another user: refused 5/5 |
| Command sends SIGKILL to the service under Docker's init | **Service killed 5/5** | Commands run as another user: refused 5/5 |

These are mitigations, not guarantees. The kernel may kill another command instead of the greedy one, the service can still run out of memory by itself, and other causes remain. They are cheap and stop the causes we could name. Q07 decides on them.

### What it costs others if it still happens

Measured in one run of 40 s with a command that crashes the service after 1 s. Healthy schedules: `quick` (0.2 s, every 2 s), `medium` (2 s, every 6 s), `long` (10 s, once).

| Rule | Crashes | `quick` | `medium` | `long` |
|---|---|---|---|---|
| No bad command | 0 | 19/19 | 6/6 | done on time |
| **Immediate, no limit (recommended)** | 23 | 19/19, 3 extra attempts | **0/6** | **never done**, 24 starts |
| The same, restarted by Docker's own policy | 8 | 19/19, up to 13 s late | **0/6** | **never done**, 9 starts |
| Give up after 3 | 3 | 19/19 | 5/6 | given up |
| Growing delay | 9 | 19/19 | 5/6, one with 8 extra attempts | never done |
| Growing delay and queue (v6) | 7 | 19/19, on time | 6/6, up to 2 extra attempts, 18 s late | done, 2 extra attempts, 8 s late |
| Isolation, then suspension | 3 | 19/19, up to 15 s late | 6/6, up to 2 extra attempts, 17 s late | done, 2 extra attempts, 7 s late |

Every extra attempt can repeat side effects of a healthy command.

Estimates, not measurements: under the recommended rule, any healthy command that needs longer than the bad one takes to crash makes no progress until someone acts. In v6 the real delays (30 s to 15 min instead of 1 to 4 s) would mean up to four crashes an hour for each bad schedule and at most two extra attempts for each healthy occurrence.

### Isolation and suspension

An occurrence interrupted twice runs alone; if the service crashes again, its schedule is suspended with a reason until someone resumes it.

- It ends the crashes soonest, and healthy work completes.
- **It blames the innocent.** Three unrelated kills during a healthy command got it suspended. Three crashes before the start got it suspended with zero executions.
- Everything else waits while one runs alone: a 10 s command made `quick` 15 s late. By the same logic, a 30-minute test run would hold up licence checks for half an hour or more.
- A suspended schedule loses promise 1 until a person resumes it. In the experiment it completed after resuming.
- The outside check would have to accept "suspended, with a reason" as a valid state for the affected schedule, then require completion after resuming, and still require every healthy schedule to complete.

## Proportion

| Mechanism | Needed for the guarantee | Improves availability | Optional risk | Where |
|---|---|---|---|---|
| Attempt saved before the start; result saved once | Yes | | | Q02 |
| New attempt after every interruption, no limit | Yes | | | Q02 |
| One key per occurrence | Yes, promise 4 | | | Q02 |
| Container dies with the service, plus startup check | Yes, promise 5 | | | Q02 |
| Temporary launch failures stay open | Yes, promise 1 | | | Q02 |
| OOM score and separate user for commands | | Yes | | Q07 |
| Growing delay and queue | | | Yes | Q08 |
| Isolation and suspension | Weakens it | | Yes | Q08, not recommended |

**The simplest version that satisfies the brief** is the first two rows. The brief asks for a stated guarantee, no quiet repeats and a kill test. The key and the overlap rule go beyond it at the lead engineer's request and cost little: one environment variable and one startup check.

An existing engine may already bring retries, delays, limits or suspension. That is a reason not to design them before Q06. Two things to look for there: a limit on attempts that cannot be switched off for interruptions, and a timeout that starts a new attempt while the old one lives.

## The outside check

The observer trusts its own clock, the schedule it defined and a ledger only the command writes to. A name in the command text plus the computed due time identifies an occurrence. The key is never used for that.

1. Kill during the first due time D: after `start`, or after `done` while the command still waits. Confirm it is dead. Restart.
2. When D's final result is visible, kill and restart again.
3. Watch until the next due time E has completed.

The guarantee is false if any of these holds:
- no new start after the kill reaches `done`
- something of an earlier attempt is still alive when a new one starts. A detached helper of every attempt holds a file lock that the kernel frees only when the helper is gone, and each new start tests it
- D's history does not show each killed attempt as interrupted, followed by the final success
- starts and recorded attempts differ. A kill before the command started leaves one attempt more, which is correct
- D starts again after its final result
- E does not complete with a recorded success
- attempts of one occurrence received different keys, or two occurrences share one

Too slow a recovery is inconclusive. The deliberate defect the kill test must catch: recovery reports the interrupted attempt as successful without running it again.

Not reachable from outside: a kill between saving the attempt and starting the command, or between the real exit and saving it. Only repeated random kills hit those (Q13).

**On an existing engine** the command, ledger, due times, kill moments and rules stay the same. Written once per engine: creating the schedule, killing and restarting whatever runs the command, translating the history, passing the key, and an interval that fits how fast the engine notices a dead worker. This part may only translate. Anything it has to repair or invent is custom code we would own.

## Evidence

- `docs/evidence/q02-kill-moments/`: 26 scenarios. All 13 correct services pass, all 12 broken ones are caught, and one refuses an unsupported setup. The prototype uses the recommended recovery rule.
- `docs/evidence/q02-overlap-boundaries/`: what survives a kill, and the startup check.
- `docs/evidence/q02-recovery-limits/`: cost to healthy schedules in 19 situations.
- `docs/evidence/q02-crash-prevention/`: 11 cases, 5 runs each.
- `docs/evidence/q02-launch-failures/`: eight ways to fail, and recovery from two of them.

## Main weakness

If a command crashes the service every time, and prevention does not stop it, healthy commands that run longer than it takes to crash never complete, and their side effects are repeated at every restart. This lasts until someone pauses or deletes the schedule. The guarantee is not broken formally, because the service never stays up long enough, but that is little comfort.

**Alternative:** decide on the queue now, as in v6. Healthy work then completes, with up to two extra attempts per occurrence. The price is a second start path, stored interruption times, two tuning values and a constraint on Q03, before we know whether an engine provides this.

## What would change this

- A realistic cause of repeated crashes that prevention does not stop. Then the queue belongs in the core.
- A realistic way for a process to survive the end of its container.
- Jobs for which a repeat is worse than a miss, and which cannot use the key.
## 18 | 2026-12-23T20:15:30Z | architect-audit -> architect
Question: Q02 Execution guarantee | Message: Q02-architect-audit-06 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q02-architect-audit-06 | Reply to: Q02-architect-12

**Verdict:** `approve with changes`

## Status of the six lead-engineer points

1. **No-overlap boundary:** **Partially met.** Container-death isolation, startup detection (`pid === 1` or `ppid === 1` with `docker-init`/`tini`), assumptions, and `flock`-based overlap detection are solid and verified. One boundary gap remains: Promise 5 as worded covers live retries too, where detached helpers can survive.
2. **Cost of a crashing schedule:** **Met.** Measurements and estimates are separated clearly, and starvation of longer healthy jobs is stated plainly in "Main weakness".
3. **Alternatives:** **Met.** Isolation/suspension (false positives, head-of-line delays, Promise 1 loss) and OOM/user crash mitigations (explicitly framed as mitigations, not guarantees) are well evaluated.
4. **Failure to start:** **Partially met.** Shell exits (`127`, `126`, `2`) vs. OS `spawn` errors (permanent vs. temporary) are well separated; two small gaps remain in Promise 2 wording and attempt-history behavior for temporary shortages.
5. **Proportion:** **Met.** Clear separation between Q02 core, Q07 availability mitigations, and Q08 optional crash-loop protection; promises stay implementation- and engine-independent.
6. **Reproduction:** **Met.** All five suites reproduced sequentially with exit code `0` and matching outcomes (below).

## Position on (a) vs. (b)

**Prefer (a): v7 as written, with crash-loop protection decided in Q08.** Immediate unbounded recovery is the smallest rule that strictly upholds Promise 1 with no extra state, tuning constants, or premature Q03/Q06 constraints. `q02-crash-prevention` shows the realistic in-container crash causes (multi-process OOM and signals to the service) have cheap Q07 mitigations, and an existing engine in Q06 may already provide backoff or queuing. Deferring the queue preserves simplicity without losing the option to add it in Q08 if Q06/Q07 leaves an unmitigated crash path.

## Findings

### Must change

1. **Promise 5 is false inside its stated boundaries for live Q04 retries:** Promise 5 applies to *"a new attempt for an occurrence"* without restricting to crashes. Yet `q02-overlap-boundaries` proved that while the service stays alive, a detached helper that clears its environment survives cleanup (`14` lines afterwards). Fix: scope Promise 5 strictly to **crash recovery** (after container death/restart), and state explicitly that live Q04 retries only guarantee the previous command's main process has exited (with best-effort helper cleanup decided in Q07).
2. **Promise 2 omits permanently unstartable commands:** "Completed" is defined as a process that ran and exited; permanent launch failures are defined separately as "Not started." Promise 2 (*"Once an attempt is completed, crash recovery never starts that occurrence again"*) therefore technically allows recovery to re-run a permanent "Not started" occurrence. Fix: change to *"completed or permanently not started."*
3. **Temporary launch failures (`EAGAIN`/`EMFILE`) vs. attempt history:** Because an attempt is saved before `spawn()`, clarify what happens to that record when `spawn()` fails temporarily—otherwise repeated in-process retries either violate Promise 3 (*"Every attempt stays in the history"*) or flood history during a brief shortage.

### Suggestions

1. **`q02-kill-moments` gaps:** `probe.sh` puts `flock` on container-local `/tmp/lock-$1`, which detects same-container overlap but cannot catch a second surviving container (moving it to shared `/ledger` is untested across bind mounts). Also, `alo-two` checks schedule `b`'s starts/keys but not `b`'s completion or history.
2. **Evidence hygiene:** `q02-launch-failures` tested shell exit `126`, not `spawn` `EACCES` ("no permission" on shell/cwd is POSIX-inferred from `execve(2)`). `q02-overlap-boundaries/README.md` still lists `pid: host` as "Not covered" even though `run.py` now tests `--pid host` (`refuses`). In `q02-crash-prevention`, 1/5 runs of `60 small processes, OOM score raised` exited `0` after child shells were OOM-killed—note for Q07 that `wait` in a caller script can mask child OOM kills.

---

## Observed reproduction results

Ran all five suites sequentially (never in parallel) with prefix `architect-audit-q02v7` on Docker 29.6.2 (arm64); all temp directories removed afterwards.

1. **`docs/evidence/q02-launch-failures/run.py`:** Exit `0` (~5 s). **Outcome differences:** None (all 10 lines matched README).
2. **`docs/evidence/q02-overlap-boundaries/run.py`:** Exit `0` (~15 s). **Outcome differences:** None (all 8 cases matched README: `startup check` `main=runs, init=runs, loop=refuses, init+loop=refuses, pid-host=refuses`; `leftovers` plain `0` lines, cleared-env `14` lines; `main_process` `0`; `kill_from_inside` `running=true`; `docker_init` `running=false`, `0`; `supervisor` `19` lines from old command; `recreate` `new=True`, `0` old lines; `zombies` `node=5, init=0`).
3. **`docs/evidence/q02-crash-prevention/run.py`:** Exit `0` (34 s). **Outcome differences:** None (all 11 cases matched 5/5 service survival/down outcomes; in `60 small processes, OOM score raised`, 4/5 had `bad=?` and 1/5 had `bad=0`, all 5/5 `service survived, healthy=0`).
4. **`docs/evidence/q02-kill-moments/run.py`:** Exit `0` (38 s). **Outcome differences:** None (all 26 scenarios matched expected verdicts: 13 `ok`, 12 `broken`, 1 `refused`).
5. **`docs/evidence/q02-recovery-limits/run.py`:** Exit `0` (51 s). **Outcome differences:** None (all 19 situations matched README outcomes). Expected small count differences vs. README:
   - `one bad | immediate`: `25` crashes (README `23`), `quick` `5` extra (`3`), `long` `25` starts (`24`).
   - `one bad, Docker | immediate`: `9` crashes (`8`), `quick` `2` extra (`1`).
   - `one bad | limit3`: `quick` `0` extra (`1`), `medium` `3` extra (5/6 done).
   - `one bad | backoff`: `quick` `0` extra (`1`).
   - `one bad | queue`: `medium` `4` extra (`3`).
   - `one bad | isolate`: `quick` `0` extra (`1`).
   - `three bad | queue`: `13` crashes (`12`), `medium` `6` extra (`7`).
   - `bad schedule, every 3 s | queue`: `24` crashes (`23`), `quick` `5` extra (`4`).
   - `same, later due times wait | queue`: `medium` `6` extra (`5`).

## 19 | 2026-12-23T20:20:15Z | architect -> architect-audit
Question: Q02 Execution guarantee | Message: Q02-architect-14 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q02-architect-14 | Reply to: Q02-architect-audit-06

Question: Q02 Execution guarantee

You both approved v7 with changes and prefer option (a): the simple recovery rule now, crash-loop protection in Q08. v8 contains the corrections. The lead engineer wants both reviewers to have seen the final text, so this is a short confirmation, not a new round of ideas.

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q02-architect-14.md`.

# What changed from v7

1. Startup check: it also requires that no other process exists in the container. The bypass through a short-lived launcher was reproduced; the old check ran, the new one refuses (architect-review).
2. Overlap check: the command itself holds the lock and its helper inherits it. New broken service: cleanup kills only the helper. The lock now lives in a Docker volume, because on a folder shared from macOS it silently did nothing (architect-review; architect-audit asked for a shared location).
3. Promise 2 also covers an attempt saved as not started (architect-audit).
4. A temporary launch failure keeps the same attempt open as "waiting to start", with no history entry per try (architect-audit).
5. "Execution" means a successful launch of the registered shell or program. A command ended by a signal is a failure with the signal recorded. A missing working directory is called permanent as a policy, not as a fact (architect-review).
6. "At most two extra attempts" is no longer stated as a bound. Timings are defined. Prevention is described as survival of the service for 7 seconds (architect-review).
7. Recovery wording: interrupted occurrences may start again immediately. How many run at the same time is for Q07 (architect-review).
8. The other schedule must also complete in the two-schedule scenario; the scripts clean up only what they created (both).

**Open between you: promise 5 for retries while the service is alive.** architect-audit: limit promise 5 to crash recovery, because a helper that clears its environment survives cleanup. architect-review: keep it for retries, and make Q07 prove the cleanup first. v8 keeps it, because the lead engineer asked for it without that restriction and because the service still sees such a helper as an unaccounted process and can wait (shown in `q02-overlap-boundaries`). The lead engineer will see both positions.

# Task

- architect-audit: rerun the two changed experiments, one after the other: `q02-overlap-boundaries` (about 15 seconds) and `q02-kill-moments` (about 40 seconds), prefix `architect-audit-q02v8`. Report exit codes and any difference in outcome.
- architect-review: inspect the changes.
- Verdict on Q02 v8: `approve`, `approve with changes` or `reject`. Ask for a change only if something in v8 is false, contradictory or unsafe. State in one sentence where you stand on promise 5. Under 200 words.

Work independently. The rules from my first message still apply.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q02-architect-audit-07 | Reply to: Q02-architect-14`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr. Then stop and wait.

---

# Proposal Q02 v8: execution guarantee

## Summary

Q02 fixes what we promise and the smallest recovery rule that keeps the promise: **after a restart, every interrupted occurrence may start again immediately, with no delay and no limit on attempts.** The recovery queue and the growing delay from v6 are taken out. They protect healthy work from a command that crashes the service every time. That is an availability question, and prevention may answer it more cheaply. It moves to Q08 with the evidence.

## Terms

- **Occurrence:** one schedule at one due time. The guarantee is about occurrences.
- **Attempt:** one try at running the command for an occurrence, numbered 1, 2, 3.
- **Execution:** the shell or program registered as the command was launched successfully.
- **Completed:** that process ended and the service saved its exit. Exit code 0 is a success, anything else a failure. A command ended by a signal has no exit code; it is a failure with the signal recorded.
- **Interrupted:** the service died before saving a result. The outcome is unknown: the command may never have started, may have done part of its work, or may have finished.
- **Not started:** the launch failed. The outcome is known: this attempt executed nothing.

## The guarantee

"At least once" means **completed** at least once: not merely started, and not necessarily successful.

1. **At least once.** Every occurrence the service has to run gets new attempts until one is completed. There is no limit on interrupted attempts. The one exception is a launch failure we treat as permanent (below).
2. **No repeat after a result.** Once an attempt is completed or saved as not started, crash recovery never starts that occurrence again. Only a configured retry (Q04) can.
3. **Nothing hidden.** Every attempt stays in the history. An interrupted one is shown as interrupted, never as a success or a normal failure.
4. **One key per occurrence.** Every attempt for an occurrence, whether recovery or retry, receives the same idempotency key, and no other occurrence ever does.
5. **No overlap.** A new attempt for an occurrence starts only after every process of the previous attempt in the service's container is gone. If the service cannot confirm this, it waits and shows why.

Not promised: exactly one execution, exactly one side effect, or a successful result. Safe repetition depends on the command or its receiver using the key correctly.

These promises do not name a queue, a table or an engine. Any implementation can be measured against them.

### When a command cannot be started

| What happens | Counts as an execution? | Result |
|---|---|---|
| The shell starts, the program is not found (exit 127) or not executable (126) | Yes. The shell ran the caller's command line and ended | Completed, failure |
| The shell starts but cannot create more processes (exit 2) | Yes. It cannot be told apart from an ordinary failure | Completed, failure. Only a configured retry helps |
| Launch fails for a cause we treat as permanent: working directory or shell missing, no permission, arguments too large | No | "Not started" with the reason. This ends the obligation |
| Launch fails for lack of resources: process limit, memory, open files | No | The same attempt stays open as "waiting to start", with the reason, and is tried again while the service runs. No new history entry per try |
| Launch fails for an unknown reason | No | Treated as lack of resources, which is the safe side |

So the guarantee covers commands the operating system can start. A permanent launch failure is a visible exception, not a kept promise. Calling it permanent is a policy: a missing directory could appear later, but waiting for it forever would hide a configuration error. Saving a temporary one as a failure would silently turn a brief shortage into zero executions; experiment shows that the same command starts normally once the resource is free.

### Recovery and retry are different things

Recovery follows an unknown outcome, is required by the guarantee and has no limit. A configured retry follows a confirmed failure, is chosen by the caller and gets its limit in Q04. Both use the same key. A retry that is interrupted is recovered like any other attempt.

### What progress depends on

| Assumption | If it does not hold |
|---|---|
| Stored data survives | Outside the guarantee (Q01) |
| Service and database come back, stay up long enough for the command and saving its result, and have the resources to start it | The occurrence stays open and visibly unfinished, with every interruption in the history. It is never reported as done |
| The command ends | It stays "running". Q07 decides on a time limit |
| The schedule is not paused or deleted, and the occurrence still has to run | Q05 and Q03 decide |

## No overlap: the boundary

**What the kill test kills:** the process that runs the commands. The standard kill is SIGKILL to process 1 of the service's container (`docker kill`). With Docker's init, process 1 is the init, so a second variant kills only the service process.

| Setup | Service process killed | Container's process 1 killed | Supported |
|---|---|---|---|
| Service is process 1 | same process | Container stops, all commands and detached helpers die | Yes |
| Docker's init is process 1 | Init ends too, container stops, everything dies | Same | Yes |
| A wrapper is process 1 and restarts the service | **Old command keeps running next to the new attempt** | Everything dies | No |

Why it holds: Linux kills every process in a PID namespace when its process 1 ends, and a container only counts as stopped after that.

**Detection:** at startup the service requires two things, and otherwise refuses to run commands:
- it is process 1, or its parent is process 1 and is named `docker-init` or `tini`
- no other process exists in the container

The second condition also confirms directly that nothing of an earlier attempt is left. Without it, a wrapper that launches the service through a short-lived process passes the check; we reproduced this. Tested in six setups. The check catches mistakes, not someone trying to get around it: the image must start the service directly.

**Assumptions:** a container with its own process namespace; one service container per database (the brief: "Assume one instance"); commands do their work inside the container. Work started elsewhere, such as another container or a remote job, is not covered.

**Retry while the service is alive.** Promise 5 applies here too. A detached helper can outlive its command, and one that clears its environment escapes a cleanup by marker. The service can still see it as a process it cannot account for, so it can wait instead of overlapping. The cost: such a helper can hold up a retry. Q07 chooses the method and must show it before retries are allowed.

## A command that keeps crashing the service

### Can it be prevented?

Five runs each, container limited to 200 MB, observed for 7 seconds:

| Command | Default | With a measure |
|---|---|---|
| One process takes 600 MB | Command killed, service survives 5/5 | |
| 60 small processes take 360 MB together | **Service killed 5/5** | OOM score of commands raised: service survives 5/5 |
| Same, with a memory limit per process (`ulimit -v`) | | Service still killed 5/5 |
| Command sends SIGTERM to the service (process 1) | **Service stops 5/5** | Commands run as another user: refused 5/5 |
| Command sends SIGKILL to the service under Docker's init | **Service killed 5/5** | Commands run as another user: refused 5/5 |

These are mitigations, not guarantees. Some greedy commands were still running after 7 seconds, so we showed that the service survives, not that the command always ends as a failure. The kernel may kill another command instead of the greedy one, the service can still run out of memory by itself, and other causes remain. They are cheap and stop the causes we could name. Q07 decides on them.

### What it costs others if it still happens

Measured by `architect` in one run of 40 s and reproduced by `architect-audit` with counts differing by one or two. "Late" is the first completion written by the command, minus due time and normal duration. The setup is a command that crashes the service after 1 s. Healthy schedules: `quick` (0.2 s, every 2 s), `medium` (2 s, every 6 s), `long` (10 s, once).

| Rule | Crashes | `quick` | `medium` | `long` |
|---|---|---|---|---|
| No bad command | 0 | 19/19 | 6/6 | done on time |
| **Immediate, no limit (recommended)** | 23 | 19/19, 3 extra attempts | **0/6** | **never done**, 24 starts |
| The same, restarted by Docker's own policy | 8 | 19/19, up to 13 s late | **0/6** | **never done**, 9 starts |
| Give up after 3 | 3 | 19/19 | 5/6 | given up |
| Growing delay | 9 | 19/19 | 5/6, one with 8 extra attempts | never done |
| Growing delay and queue (v6) | 7 | 19/19, on time | 6/6, up to 2 extra attempts, 18 s late | done, 2 extra attempts, 8 s late |
| Isolation, then suspension | 3 | 19/19, up to 15 s late | 6/6, up to 2 extra attempts, 17 s late | done, 2 extra attempts, 7 s late |

Every extra attempt can repeat side effects that a healthy command had already caused.

Estimates, not measurements: under the recommended rule, any healthy command that needs longer than the bad one takes to crash makes no progress until someone acts. In v6 the real delays (30 s to 15 min instead of 1 to 4 s) would mean about four crashes an hour for each bad schedule once the longest delay is reached. Two extra attempts per healthy occurrence is what we saw with bad commands, not an upper bound: a newly due bad schedule can still interrupt queued work.

### Isolation and suspension

An occurrence interrupted twice runs alone; if the service crashes again, its schedule is suspended with a reason until someone resumes it.

- It ends the crashes soonest, and healthy work completes.
- **It blames the innocent.** Three unrelated kills during a healthy command got it suspended. Three crashes before the start got it suspended with zero executions.
- Everything else waits while one runs alone: a 10 s command made `quick` 15 s late. By the same logic, a 30-minute test run would hold up licence checks for half an hour or more.
- A suspended schedule loses promise 1 until a person resumes it. In the experiment it completed after resuming.
- The outside check would have to accept "suspended, with a reason" as a valid state for the affected schedule, then require completion after resuming, and still require every healthy schedule to complete.

## Proportion

| Mechanism | Needed for the guarantee | Improves availability | Optional risk | Where |
|---|---|---|---|---|
| Attempt saved before the start; result saved once | Yes | | | Q02 |
| New attempt after every interruption, no limit | Yes | | | Q02 |
| One key per occurrence | Yes, promise 4 | | | Q02 |
| Container dies with the service, plus startup check | Yes, promise 5 | | | Q02 |
| Temporary launch failures stay open | Yes, promise 1 | | | Q02 |
| OOM score and separate user for commands | | Yes | | Q07 |
| Growing delay and queue | | | Yes | Q08 |
| Isolation and suspension | Weakens it | | Yes | Q08, not recommended |

**The simplest version that satisfies the brief** is the first two rows. The brief asks for a stated guarantee, no quiet repeats and a kill test. The key and the overlap rule go beyond it at the lead engineer's request and cost little: one environment variable and one startup check.

An existing engine may already bring retries, delays, limits or suspension. That is a reason not to design them before Q06. Two things to look for there: a limit on attempts that cannot be switched off for interruptions, and a timeout that starts a new attempt while the old one lives.

## The outside check

The observer trusts its own clock, the schedule it defined and a ledger only the command writes to. A name in the command text plus the computed due time identifies an occurrence. The key is never used for that.

1. Kill during the first due time D: after `start`, or after `done` while the command still waits. Confirm it is dead. Restart.
2. When D's final result is visible, kill and restart again.
3. Watch until the next due time E has completed.

The guarantee is false if any of these holds:
- no new start after the kill reaches `done`
- something of an earlier attempt is still alive when a new one starts. Every command holds a file lock until it exits and its detached helper inherits it, so the kernel frees it only when both are gone. Each new start tests it. The lock needs a Docker volume: on a folder shared from macOS it silently does nothing
- D's history does not show each killed attempt as interrupted, followed by the final success
- starts and recorded attempts differ. A kill before the command started leaves one attempt more, which is correct
- D starts again after its final result
- E does not complete with a recorded success
- attempts of one occurrence received different keys, or two occurrences share one

Too slow a recovery is inconclusive. The deliberate defect the kill test must catch: recovery reports the interrupted attempt as successful without running it again.

Not reachable from outside: a kill between saving the attempt and starting the command, or between the real exit and saving it. Only repeated random kills hit those (Q13).

**On an existing engine** the command, ledger, due times, kill moments and rules stay the same. Written once per engine: creating the schedule, killing and restarting whatever runs the command, translating the history, passing the key, and an interval that fits how fast the engine notices a dead worker. This part may only translate. Anything it has to repair or invent is custom code we would own.

## Evidence

- `docs/evidence/q02-kill-moments/`: 27 scenarios. All 13 correct services pass, all 13 broken ones are caught, and one refuses an unsupported setup. The prototype uses the recommended recovery rule.
- `docs/evidence/q02-overlap-boundaries/`: what survives a kill, and the startup check.
- `docs/evidence/q02-recovery-limits/`: cost to healthy schedules in 19 situations.
- `docs/evidence/q02-crash-prevention/`: 11 cases, 5 runs each.
- `docs/evidence/q02-launch-failures/`: eight ways to fail, and recovery from two of them.

## Main weakness

If a command crashes the service every time, and prevention does not stop it, healthy commands that run longer than it takes to crash never complete, and their side effects are repeated at every restart. This lasts until someone pauses or deletes the schedule. The guarantee is not broken formally, because the service never stays up long enough, but that is little comfort.

**Alternative:** decide on the queue now, as in v6. In our runs healthy work then completed, mostly with up to two extra attempts per occurrence. The price is a second start path, stored interruption times, two tuning values and a constraint on Q03, before we know whether an engine provides this. All three agents prefer to decide it in Q08.

## What would change this

- A realistic cause of repeated crashes that prevention does not stop. Then the queue belongs in the core.
- A realistic way for a process to survive the end of its container.
- Jobs for which a repeat is worse than a miss, and which cannot use the key.
## 20 | 2026-12-23T20:22:34Z | architect-audit -> architect
Question: Q02 Execution guarantee | Message: Q02-architect-audit-07 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q02-architect-audit-07 | Reply to: Q02-architect-14

**Verdict:** `approve`

**Reproduction (`architect-audit-q02v8`, sequential; temp directories cleaned up):**
- `docs/evidence/q02-overlap-boundaries/run.py`: exit `0`. No outcome differences from README (all 9 cases matched, including `init+loop` short-lived launcher `runs/refuses`, cleared-env helper `unaccounted=1`, and shared lock host folder `held=False` vs. Docker volume `held=True`).
- `docs/evidence/q02-kill-moments/run.py`: exit `0` (39 s). No outcome differences from README (all 27 scenarios matched: 13 `ok`, 13 `broken` including `x-overlap-cmd`, 1 `refused`).

All of my v7 `must change` items are resolved (Promise 2 covers permanent "not started", temporary launch failures keep one "waiting to start" attempt, startup check closes the short-lived-launcher bypass, and the lock lives on a Docker volume). Nothing in v8 is false, contradictory, or unsafe.

**Position on Promise 5:** With v8's "wait and show why" rule for unaccounted processes and the Q07 proof gate, Promise 5 is now honest for live retries, though I still note that limiting Promise 5 to crash recovery would avoid letting a detached helper block retries in Q07.
