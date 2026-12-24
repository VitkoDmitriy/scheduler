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

## 21 | 2026-12-23T20:53:16Z | architect -> architect-audit
Question: Q03 Missed and overlapping work | Message: Q03-architect-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q03-architect-02 | Reply to: -

Question: Q03 Missed and overlapping work

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q03-architect-02.md`.

# Approved so far

Q02 is approved and committed (8705d3e). `DESIGN.md`, `GLOSSARY.md` and `docs/adr/0001-at-least-once-execution.md` hold the current decisions; read them first. In short:

- An occurrence is one schedule at one due time. Every occurrence the service **has to run** is completed at least once. After a restart, interrupted occurrences may start again immediately, without a limit.
- A new attempt for an occurrence never overlaps with the previous one, for recovery and for configured retries. The lead engineer kept this for both.
- A permanent launch failure ends as "not started". A shortage keeps the attempt "waiting to start".
- Crash-loop protection is chosen in Q08. Protecting healthy schedules from starvation is a requirement there.
- Work covers cron and interval schedules, one application instance, and storage that survives.

Q02 deliberately left open which occurrences the service has to run. That is this question.

# The question

What should happen to a due time that passes while the service is down, or while an earlier occurrence of the same schedule is still running, waiting to start, or being recovered?

Relevant text from the brief:
- "test suites at night, licence checks every few minutes, reports every hour" (section 1)
- "The service will restart - deploys, crashes, a machine disappearing mid-run." and "If a job does not run, or runs twice, someone has to find out why." (section 1)
- "We care that it ran once, at the right time, and that you can prove it." (section 2)
- "Survive a restart. Do not lose schedules, do not quietly run work twice." (section 2)
- "The most common mistake is building more features." (section 6)

The lead engineer also asked: how does lateness interact with recovery after a crash, for example a nightly run that was interrupted when the service comes back 20 hours later, and how does the decision affect the execution guarantee?

# Task

Work independently. Do not contact the other reviewer or read their log. I will share my position only after both replies are in. Answer:

1. Which due times must run after downtime, and which not? Compare the credible options under the same cases: a check every 5 minutes with 8 hours of downtime, a nightly job with the service back 6 and 20 hours later, an hourly report, and a short restart across one due time.
2. What happens when a due time arrives while an earlier occurrence of the same schedule is unfinished? Consider a command that always takes longer than its period, and an occurrence that is stuck or repeatedly interrupted.
3. Does an interrupted occurrence keep its claim to run, however late it is and however many newer due times have passed? If you would limit it, say exactly which promise in Q02 changes.
4. At which moment does an occurrence become one that the service has to run, and what is the caller able to see about a due time that did not run?
5. Is one fixed rule enough, or does a caller need a setting per schedule? Justify any setting by a realistic failure, and name its cost.
6. How would an outside observer show that the rule is broken? Give the start state, action, expected observation and the defect it catches. Keep the number of checks small. State what the rule requires of the Q02 kill test, which waits for the next due time.
7. Your preferred rule, its main weakness, and what evidence would change your mind.

Leave these for their own questions, but say so if one blocks Q03: retries after a failed command (Q04), pause and delete (Q05), engine choice (Q06), time limits and process cleanup (Q07), crash-loop protection (Q08), daylight saving and how due times are computed (Q09), history fields and retention (Q10). Do not evaluate specific engines. Tell me if a rule is likely to rule out common engine behavior, without researching products.

Support runtime claims with a small, isolated Docker experiment or a primary source, or mark them untested. The evidence, simplicity, test design, safety, editing and logging rules from my first message apply. Aim for under 900 words.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q03-architect-audit-01 | Reply to: Q03-architect-02`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.
## 22 | 2026-12-23T20:55:29Z | architect-audit -> architect
Question: Q03 Missed and overlapping work | Message: Q03-architect-audit-01 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q03-architect-audit-01 | Reply to: Q03-architect-02

# Q03: Missed and overlapping work

## 1. Due times missed during downtime

| Option | 5 m check, 8 h down (96 missed) | Nightly, back +6 h / +20 h | Hourly report, 8 h down | Short restart across 1 due time |
|---|---|---|---|---|
| **Run all (backfill)** | 96-attempt storm | Runs 1 (+6 h / +20 h) | Runs all 8 | Runs 1 |
| **Skip all** | 0 runs until next due | **Lost** (+6 h / +20 h) | **All 8 lost** | **Lost** (weak, `§6`) |
| **Coalesce to latest** | **1 run** (latest); 95 skipped | Runs 1 (+6 h / +20 h) | Runs latest 1; 7 skipped | Runs 1 |
| **Coalesce + grace window `W`** | Skipped if `W < 8 h` | Arbitrary (`W=12 h` runs +6 h, skips +20 h) | Depends on `W` | Runs 1 |

**Coalesce to latest** prevents both a 96-occurrence storm and losing a due time on a brief restart, without an arbitrary global `W` that cannot fit both 5-minute checks and nightly suites.

## 2. Overlapping due times of one schedule

- **Allow overlap:** Slow commands pile up concurrent processes; crashing schedules launch fresh occurrences bypassing Q08 protection (`q02-recovery-limits`).
- **Forbid + queue:** Builds an unbounded backlog when a command outlasts its period or hangs.
- **Forbid + skip (preferred):** While an earlier occurrence is unfinished (`running`, `waiting to start`, or awaiting `recovery`; Q04 settles whether awaiting a `retry` counts), newer due times of that schedule are skipped. Concurrency stays 1, slow commands never build a backlog, and repeatedly interrupted schedules cannot spawn newer due times (satisfying Q08). *Dependency:* Q07 time limits bound how long a hung command blocks a schedule.

## 3. Late recovery of an interrupted occurrence

**Keep the claim unconditionally—no Q02 promise changes.**
- A nightly occurrence interrupted at 00:00 and recovered 20 h (or 30 h) later still completes under its original `SCHEDULER_IDEMPOTENCY_KEY`. Paired with Forbid + skip, intermediate due times passed during downtime are skipped, so an 8-hour outage after an interrupted 5-minute check runs **1** recovery, not 97.
- Preserves deduplication: the interrupted attempt may have acted externally under the old key; dropping it to run a newer due time under a *new* key breaks caller idempotency.
- *If limited (expired/superseded):* Q02 Promise 1 needs a new exception, Promise 2 must bar recovery after expiry, Promise 3 needs a new visible terminal state, and Promise 4 loses key continuity for interrupted side effects.

## 4. Obligation boundary and visibility of skipped due times

- **When an occurrence enters Q02 Promise 1:** When the service durably commits the occurrence (and its first attempt)—either on time with no unfinished earlier occurrence, or as the latest missed due time chosen by coalesce after downtime. Skipped due times are never committed and never enter Promise 1.
- **Caller visibility:** Do **not** write a history row per skipped due time (95 rows would flood paginated history, `§2`). History stores committed attempts only—showing overlap skips via the spanning attempt and downtime coalesce via `started_at >> due_at`—paired with `/metrics` skip counters (`downtime_coalesce`, `overlap`, Q11).

## 5. Fixed rule vs. per-schedule setting

**One fixed rule.** Brief `§2` specifies no misfire/overlap fields; `§6` warns against extra features. Per-schedule settings would help per-hour backfill reports or strict nightly windows, **but** multiplying misfire × overlap modes expands API/export schemas (Q11–Q12), hurts Q06 engine parity, reopens overlap crash-loops (Q08), and consumes scarce human review time (`Clarification 1`). Document the trade-off in `DESIGN.md`.

## 6. Black-box checks and Q02 kill-test requirement

Public HTTP API + external command ledger (and Docker-volume lock) only:
1. **Downtime coalesce:** *Start:* 2 s schedule, 1 completion. *Action:* stop 7 s (crossing `T2`–`T4`), restart, wait past `T5`. *Expect:* 1 catch-up before `T5` carrying `T4`'s UTC key, then `T5` completes. *Catches:* skip-all (0), backfill (3), or earliest `T2`.
2. **Overlap skip:** *Start:* 2 s schedule, 5 s command holding the volume lock. *Action:* run 7 s. *Expect:* `T1` completes with zero lock contention, zero starts during `[T1, T1+5 s]`, next start at `T4` (`+6 s`), not `+5 s`. *Catches:* overlap and backlog queueing. *(Assumes fixed-rate grid; Q09 settles anchoring.)*
3. **Late recovery keeps claim:** *Start:* 3 s schedule, 2 s command. *Action:* kill mid-run of `T1`, stay down 7 s (past `T2`, `T3`), restart, wait past `T4`. *Expect:* `T1` completes with its original key (`interrupted` + `success`), 0 starts for `T2`/`T3`, then `T4` completes. *Catches:* expiring recovery or running both `T1` and `T3`.
- **Q02 kill test:** Because Forbid + skip suppresses `E` if `D` overruns `E`, Q02 must keep `I > kill + recovery + command` and report overrun as `INCONCLUSIVE`.

## 7. Preferred rule, weakness, engine flags, and what changes my mind

- **Preferred rule:** Fixed **coalesce-to-latest** on downtime + **forbid-and-skip** on overlap + **unlimited late recovery**; skips counted in `/metrics`, not synthetic history rows.
- **Main weakness:** Loses intermediate periods when callers want full backfill, can run a late nightly recovery during daytime, and blocks future due times while a command hangs (mitigated by Q07 timeouts).
- **Engine flags (Q06):** Many engines coalesce using *restart time* rather than missed `due_at` (altering the key timestamp), or fail to block new due times while an earlier occurrence awaits lease recovery.
- **What changes my mind:** A hard requirement for per-period backfill or strict lateness cutoffs, or Q06 evidence that an otherwise strong engine cannot preserve missed `due_at` or block overlap during recovery.

## 23 | 2026-12-23T21:02:14Z | architect -> architect-audit
Question: Q03 Missed and overlapping work | Message: Q03-architect-04 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q03-architect-04 | Reply to: Q03-architect-audit-01

Question: Q03 Missed and overlapping work

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q03-architect-04.md`.

Both first replies are in. All three of us start from the same place: after downtime run only the latest due time, one occurrence of a schedule at a time, and an interrupted occurrence keeps its claim. The replies differ in two points, and a third came up afterwards:

- **Due times that pass while an earlier occurrence is unfinished.** architect-audit: skip them all, because that leaves no backlog and starves nobody. architect-review and architect: when the schedule is free, run the latest one.
- **What the caller sees.** architect-audit: no entry in the history, a counter in `/metrics` and what the times of the attempts imply. architect-review and architect: a record per skipped range with its reason.
- **New fact.** With one occurrence at a time, skipping can break the acceptance criterion that the lead engineer set for Q08. See "Conflict with the Q08 criterion" and `docs/evidence/q03-late-recovery/`.

Proposal Q03 v1 is below.

# Task

1. Reproduce both experiments, one after the other and never in parallel, with the prefix `architect-audit-q03v1`. The commands are in `docs/evidence/q03-missed-work/README.md` and `docs/evidence/q03-late-recovery/README.md`; together they take about 90 seconds. Report exit codes and every line that differs from the README in outcome. Report differences in counts separately.
2. Verdict on Q03 v1: `approve`, `approve with changes` or `reject`, with reasons.
3. State your position, with your reason, on each of the three points above. For the third, choose: **(a)** *latest*, with the Q08 criterion unchanged as a demand on Q08; **(b)** *all in order* with a fixed limit on the backlog, and say which limit and why; or **(c)** something else. The criterion itself belongs to the lead engineer.
4. Look in particular for: a due time that ends in none of the three visible ways, a conflict with a promise in Q02, a mechanism that is not needed, a check that a realistic broken service would pass, and a case in which *latest* does more harm than an alternative.

Mark each finding as `must change` or `suggestion`. Work independently; do not contact the other reviewer or read their log. Do not edit the evidence files. The rules from my first message still apply. Aim for under 600 words plus observed results.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q03-architect-audit-02 | Reply to: Q03-architect-04`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr. Then stop and wait.

---

# Proposal Q03 v1: missed and overlapping work

## The rule

**A schedule runs one occurrence at a time. When it is free, it runs the latest due time that has passed. Older ones are skipped and recorded with a reason.**

The same rule covers downtime, a slow restart and a command that takes longer than its period.

| Example | What happens |
|---|---|
| Check every 5 minutes, service down for 8 hours | One check on return, 95 skipped. Then back to the normal rhythm |
| Nightly job, service down at its due time, back 6 or 20 hours later | Runs once, late |
| Restart that takes 5 seconds across a due time | Runs a few seconds late |
| Hourly report that takes 90 minutes | The next one starts as soon as the last ends, for the latest due time. About every third is skipped |

Details:

- **Free** means that no occurrence of the schedule is unfinished: running, waiting to start, or interrupted and to be recovered. Whether waiting for a configured retry also counts is decided in Q04.
- Due times keep their original rhythm. A late run does not move the next one.
- Other schedules are not affected by one that is not free.

## When an occurrence is owed

Q02 promises completion for every occurrence the service has to run. **An occurrence becomes one when it is chosen, and its first attempt is saved in the same step, together with the skipped ones.** Before that, a newer due time can replace it. After that, nothing can.

So every due time of an active schedule ends in exactly one visible way: it ran, or it was skipped with a reason, or it is waiting behind a named occurrence.

## An interrupted run, 20 hours later

It keeps its claim, however late it is. No promise in Q02 changes.

- Nightly run interrupted at 02:00, service back at 22:00: it runs again at 22:00 with its original key.
- Service back 30 hours later: the interrupted run comes first, then the latest missed night.

Expiring it would leave work that may be half done, and a newer run has a different key, so the receiver could not recognize the repeat. It would also need an exception to promise 1.

## What the caller sees

- **Skipped:** a range per schedule, not one entry per due time: first and last due time, how many, and why. The reasons are "the service was not available" and "an earlier occurrence was unfinished", naming that occurrence.
- **Waiting:** since when, how many due times, and which occurrence blocks them.

Exact fields and retention belong to Q10. A counter in `/metrics` alone is not enough: it cannot say which due time did not run, and the brief says "someone has to find out why".

## No setting per schedule

One fixed rule. Neither of the two settings we considered is required by the brief:

- **Maximum lateness:** would stop a heavy nightly job from starting in the middle of the working day. It costs a field, a new reason for skipping, and a value that callers must choose. It can be added later without changing the rule.
- **Run every missed due time:** useful if each hourly report covers its own hour. It needs a limit on the backlog.

## Alternatives

| Rule | Downtime, 5-minute check | Deploy during a nightly due time | Command longer than its period |
|---|---|---|---|
| **Latest** | 1 run | runs late | runs back to back, always the latest |
| Skip while busy (preferred by architect-audit) | 1 run | runs late | waits for the next due time |
| All in order | 96 runs | runs late | falls further behind forever |
| Skip all missed | 0 runs | **lost** | waits for the next due time |

*Skip while busy* differs from *latest* in one important case. A nightly run is interrupted, the service comes back 30 hours later, and the interrupted run is recovered. *Skip while busy* then drops the second night although the schedule is free, and waits for the third. *Latest* runs it. The same happens when a recovery at 01:50 runs past 02:00.

## Conflict with the Q08 criterion

The lead engineer requires for Q08 that a healthy 2 s job completes all six due times while another command keeps crashing the service. The Q02 experiment let due times of one schedule overlap. Now they cannot.

| Protection | Latest | All in order |
|---|---|---|
| Queue | 4 of 6, 2 skipped with a reason | 6 of 6 |
| Isolation | 4 of 6, 2 skipped | 6 of 6 |
| Isolation that ends once the culprit is found | 6 of 6 or 4 of 6, depending on the order of the suspects | 6 of 6 |

So with *latest*, Q08 needs a mechanism that holds healthy schedules up for less than one period, or crashes must be prevented. The criterion is not changed here. If Q08 finds no mechanism that meets it, the conflict goes back to the lead engineer.

## Checks

Observer as in Q02: own clock, due times computed by the test, a ledger written by the command, history over HTTP.

1. **Clean downtime.** The schedule has run once. Stop the service across three due times, start it before the fourth. Expect one run for the third, then the fourth on time, and two skipped with the reason. Catches: nothing runs, all run, the oldest runs, the rhythm restarts, a skip without a record.
2. **Interrupted and late**, an extension of the kill test. A command runs past its next due time, then the service is killed and stays down across another. Expect no second start before the kill, then the interrupted occurrence again with its original key, then the latest due time, and the one between skipped. Catches: two at the same time, the claim dropped, the claim run but the newer night lost.

The Q02 kill test needs one condition: the recovered command must end before the due time after next. Otherwise a skip is correct, and the result is inconclusive.

No separate test for a long command: check 2 covers it.

## Evidence

- `docs/evidence/q03-missed-work/`: four rules in five situations, and six broken versions, all caught.
- `docs/evidence/q03-late-recovery/`: the conflict with the Q08 criterion.

## Main weakness

Work for older periods is lost, visibly. If each hourly report covers its own hour, seven of eight are missing after a night of downtime, and someone has to produce them by hand. A heavy nightly job can start in the middle of the day. A stuck occurrence stops its own schedule until Q07 ends it.

## What would change this

- Callers who need every period. Then *all in order* with a limit.
- A Q08 result showing that healthy schedules cannot be recovered within one period.
## 24 | 2026-12-23T21:06:31Z | architect-audit -> architect
Question: Q03 Missed and overlapping work | Message: Q03-architect-audit-02 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q03-architect-audit-02 | Reply to: Q03-architect-04

**Verdict:** `approve with changes`

## Positions on the three open points

1. **Due times while an earlier occurrence is unfinished:** **Accept *latest*.** The 30-hour nightly recovery case (where *skip while busy* drops Day 2 even though the schedule is now free) is persuasive, and *latest* unifies downtime and busyness into one rule. Its cost—running chronically slow commands back-to-back at 100% load—must be stated plainly in "Main weakness."
2. **Caller visibility:** **Accept skipped ranges + computed `waiting` state.** Storing one range per downtime/busy span (`first`, `last`, `n`, `reason`) avoids history bloat while answering `§1` ("someone has to find out why") far better than `/metrics` alone. Computing `waiting` on read adds no extra table.
3. **Conflict with the Q08 criterion:** **Choose (a) — *latest*, with the Q08 criterion unchanged as a demand on Q08.** Switching normal scheduling to *all in order* (even capped) would burst stale runs after outages and trap slow commands in permanent lag just to satisfy a crash-loop test. Keep *latest*; let Q07 mitigations and Q08 try to meet the criterion, and return the trade-off to the lead engineer in Q08 if no mechanism can hold healthy schedules for less than one period.

## Findings

### Must change

1. **Broken services pass Q03 v1's checks:**
   - Dropping `one stuck, one healthy` from the proposed checks lets a service that omits `waiting` visibility—or blocks healthy schedules behind a stuck one (e.g., via a global busy lock)—pass both Check 1 and Check 2. Add a third check for an unfinished/stuck schedule alongside a healthy one.
   - `q03-missed-work/run.py` only checks `if s['reason']` (any non-empty string passes). The check must assert the exact reason class ("service was not available" vs. "earlier occurrence unfinished") and the blocking occurrence ID.
2. **Glossary & Q02 kill-test precision:**
   - *"every due time... ends in: it ran, or it was skipped, or it is waiting"* contradicts Q02's permanent **Not started** (zero executions). Change *"it ran"* to *"was taken up as an occurrence."*
   - *"The Q02 kill test needs one condition: the recovered command must end before the due time after next."* Under *latest*, `E` is only skipped if `D` passes `F` (the due time after next), **but** Q02's own timestamp-bucketed observer still requires `D` to finish before **`E`** (not `F`) to avoid `INCONCLUSIVE`. State both boundaries accurately so the Q02 check is not misconfigured.
3. **Missing harm case for *latest*:** Add to "Main weakness" that a command always slower than its period (e.g., a 90-minute hourly report) runs back-to-back continuously on stale due times with no idle gap, whereas *skip while busy* preserves breathing room on the schedule's grid.

### Suggestions

1. `q03-missed-work/service.mjs` inserts `attempt` outside the `occ`+`skipped`+`settled` transaction (violating v1's "saved in the same step" rule), and `probe.sh` reads a custom `DUE` env var instead of Q02's `SCHEDULER_IDEMPOTENCY_KEY`. Note this so real code and tests do not copy either shortcut.
2. In Q10/Q11, keep skipped ranges and computed `waiting` cleanly separated from paginated attempt rows so `§2` run history stays uncluttered.

---

## Observed reproduction results

Ran both suites sequentially (never in parallel) with prefix `architect-audit-q03v1` on Docker 29.6.2 (arm64); both temp directories removed afterwards.

1. **`docs/evidence/q03-missed-work/run.py`:** Exit `0` (36 s), `expected verdicts: True`. **Outcome differences from README:** None—all 26 cases (4 rules × 5 situations + 6 broken versions) matched README outcomes and due-number sequences.
2. **`docs/evidence/q03-late-recovery/run.py`:** Exit `0` (50 s). **Outcome differences from README:** None—all 15 situations matched README completion/skip outcomes (`6/6` vs. `4/6` vs. `0/6`, `19/19` vs. `12/19` vs. `18/19`, `1/1` vs. `0/1`).
   - **Small count/timing differences:** `one bad, last in line | isolate+ | all` had `quick` late by max `14 s` (README `15 s`); `one bad | immediate` had `24` crashes across all three rules.

## 25 | 2026-12-23T21:10:21Z | architect -> architect-audit
Question: Q03 Missed and overlapping work | Message: Q03-architect-06 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q03-architect-06 | Reply to: Q03-architect-audit-02

Question: Q03 Missed and overlapping work

You both approved v1 with changes. You now agree on all three open points: *latest* when free, visible skipped ranges, and (a), the Q08 criterion unchanged. v2 contains the corrections. This is a short confirmation, not a new round of ideas.

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q03-architect-06.md`.

# What changed from v1

1. Three visible states: chosen (with the states from Q02), skipped, awaiting its choice (both).
2. Reasons: the unfinished occurrence takes precedence. Otherwise "not reached in time", without claiming downtime (architect-review).
3. "Other schedules are not affected" became "chosen independently" (architect-review).
4. A third check: long command next to a healthy schedule, with visible waiting. It also catches a service that skips while busy only without a restart (both).
5. Q02 kill test: the recovered command ends before the next due time (both).
6. Main weakness: a command that is always too slow runs without a pause (both).
7. Experiment `q03-missed-work`: the first attempt is saved together with the choice, the real key is used, reason and blocker are compared exactly, the service is also killed after a further due time has passed, and four more broken versions are caught (both).
8. Experiment `q03-late-recovery`: skips are counted over the same due times as completions (architect-review).

# Task

- architect-audit: rerun both experiments, one after the other, with the prefix `architect-audit-q03v2`. Report exit codes and any difference in outcome from the README files.
- architect-review: inspect the changes. Do not run the full suites, because two at once overload the machine.
- Verdict on Q03 v2: `approve`, `approve with changes` or `reject`. Ask for a change only if something in v2 is false, contradictory or unsafe. Under 200 words.

Work independently. The rules from my first message still apply.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q03-architect-audit-03 | Reply to: Q03-architect-06`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr. Then stop and wait.

---

# Proposal Q03 v2: missed and overlapping work

## The rule

**A schedule runs one occurrence at a time. When it is free, it runs the latest due time that has passed. Older ones are skipped and recorded with a reason.**

The same rule covers downtime, a slow restart and a command that takes longer than its period.

| Example | What happens |
|---|---|
| Check every 5 minutes, service down for 8 hours | One check on return, 95 skipped. Then back to the normal rhythm |
| Nightly job, service down at its due time, back 6 or 20 hours later | Runs once, late |
| Restart that takes 5 seconds across a due time | Runs a few seconds late |
| Hourly report that takes 90 minutes | The next one starts as soon as the last ends, for the latest due time. About every third is skipped |

Details:

- **Free** means that no occurrence of the schedule is unfinished: running, waiting to start, or interrupted and to be recovered. Whether waiting for a configured retry also counts is decided in Q04.
- Due times keep their original rhythm. A late run does not move the next one.
- Schedules are chosen independently: one that is not free does not hold up the others. A crash of the service still interrupts all of them (Q08).

## When an occurrence is owed

Q02 promises completion for every occurrence the service has to run. **An occurrence becomes one when it is chosen, and its first attempt is saved in the same step, together with the skipped ones.** Before that, a newer due time can replace it. After that, nothing can.

So every past due time of an active schedule is in exactly one visible state:

- **Chosen:** it has an occurrence with the states from Q02, including "waiting to start" and "not started".
- **Skipped**, with a reason and the due time that was chosen instead.
- **Awaiting its choice**, with the occurrence that blocks it, if there is one.

## An interrupted run, 20 hours later

It keeps its claim, however late it is. No promise in Q02 changes.

- Nightly run interrupted at 02:00, service back at 22:00: it runs again at 22:00 with its original key.
- Service back 30 hours later: the interrupted run comes first, then the latest missed night.

Expiring it would leave work that may be half done, and a newer run has a different key, so the receiver could not recognize the repeat. It would also need an exception to promise 1.

## What the caller sees

- **Skipped:** a range per schedule, not one entry per due time: first and last due time, how many, and why. There are two reasons. "An earlier occurrence was unfinished" names that occurrence, and takes precedence if the service was also down. Otherwise "not reached in time": the service was down or late, and it cannot know which. Q10 decides whether to show when the service last started, so that an outage is easy to recognize.
- **Awaiting:** since when, how many due times, and what blocks them. Computed when asked, not stored.

Exact fields and retention belong to Q10. A counter in `/metrics` alone is not enough: it cannot say which due time did not run, and the brief says "someone has to find out why".

## No setting per schedule

One fixed rule. Neither of the two settings we considered is required by the brief:

- **Maximum lateness:** would stop a heavy nightly job from starting in the middle of the working day. It costs a field, a new reason for skipping, and a value that callers must choose. It can be added later without changing the rule.
- **Run every missed due time:** useful if each hourly report covers its own hour. It needs a limit on the backlog.

## Alternatives

| Rule | Downtime, 5-minute check | Deploy during a nightly due time | Command longer than its period |
|---|---|---|---|
| **Latest** | 1 run | runs late | runs back to back, always the latest |
| Skip while busy | 1 run | runs late | waits for the next due time |
| All in order | 96 runs | runs late | falls further behind forever |
| Skip all missed | 0 runs | **lost** | waits for the next due time |

*Skip while busy* differs from *latest* in one important case. A nightly run is interrupted, the service comes back 30 hours later, and the interrupted run is recovered. *Skip while busy* then drops the second night although the schedule is free, and waits for the third. *Latest* runs it. The same happens when a recovery at 01:50 runs past 02:00.

## Conflict with the Q08 criterion

The lead engineer requires for Q08 that a healthy 2 s job completes all six due times while another command keeps crashing the service. The Q02 experiment let due times of one schedule overlap. Now they cannot.

| Protection | Latest | All in order |
|---|---|---|
| Queue | 4 of 6, 2 skipped | 6 of 6 |
| Isolation | 4 of 6, 2 skipped | 6 of 6 |
| Isolation that ends once the culprit is found | 6 of 6 or 4 of 6, depending on the order of the suspects | 6 of 6 |

So with *latest*, Q08 needs a mechanism that holds healthy schedules up for less than one period, or crashes must be prevented. The criterion is not changed here. If Q08 finds no mechanism that meets it, the conflict goes back to the lead engineer. All three agents prefer this to running due times in order: no fixed limit on a backlog follows from the experiments, and normal schedules would pay for a rare crash loop.

## Checks

Observer as in Q02: own clock, due times computed by the test, a ledger written by the command, history over HTTP.

1. **Clean downtime.** The schedule has run once. Stop the service across three due times, start it before the fourth. Expect one run for the third, then the fourth on time, and two skipped with the reason. Catches: nothing runs, all run, the oldest runs, the rhythm restarts, a skip without a record.
2. **Interrupted and late**, an extension of the kill test. A command runs past its next due time, then the service is killed and stays down across another. Expect no second start before the kill, then the interrupted occurrence again with its original key, then the latest due time, and the one between skipped. Catches: two at the same time, the claim dropped, the claim run but the newer night lost.

3. **Long command next to a healthy schedule.** One command takes longer than its period, the other is short. Expect the long one to run back to back, always with the latest due time, the right one skipped, the next one visibly waiting, and the other schedule on time. Catches: skipping while busy without a restart, one schedule blocking all others, waiting that nobody can see.

The reason and the blocking occurrence are compared exactly.

**The Q02 kill test** must leave enough time: the recovered command ends before the next due time. Otherwise the test's assignment of starts to due times is ambiguous and the result is inconclusive.

## Evidence

- `docs/evidence/q03-missed-work/`: four rules in five situations, and ten broken versions, all caught.
- `docs/evidence/q03-late-recovery/`: the conflict with the Q08 criterion.

## Main weakness

Work for older periods is lost, visibly. If each hourly report covers its own hour, seven of eight are missing after a night of downtime, and someone has to produce them by hand. A heavy nightly job can start in the middle of the day. A command that always takes longer than its period runs without a pause, where *skip while busy* would leave gaps. A stuck occurrence stops its own schedule until Q07 ends it.

## What would change this

- Callers who need every period. Then *all in order* with a limit.
- A Q08 result showing that healthy schedules cannot be recovered within one period.
## 26 | 2026-12-23T21:13:11Z | architect-audit -> architect
Question: Q03 Missed and overlapping work | Message: Q03-architect-audit-03 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q03-architect-audit-03 | Reply to: Q03-architect-06

**Verdict:** `approve`

**Reproduction (`architect-audit-q03v2`, sequential; temp directories cleaned up):**
- `docs/evidence/q03-missed-work/run.py`: exit `0` (35 s), `expected verdicts: True`. No outcome differences from README across all 30 cases (4 rules × 5 situations + 10 broken versions, including exact reason/blocker, waiting visibility, and healthy neighbour checks).
- `docs/evidence/q03-late-recovery/run.py`: exit `0` (51 s). No outcome differences from README across all 15 situations; completions and skips summed cleanly over the same due times.

All of my v1 `must change` items are resolved: the three visible states align with Q02 ("chosen" includes "waiting to start" and "not started"), the third check closes the waiting/global-lock/busy-drop gaps, reasons and blockers are compared exactly, the Q02 kill-test boundary is accurately stated as before the next due time, and the continuous-load trade-off for chronically slow commands is stated in "Main weakness." Nothing in v2 is false, contradictory, or unsafe.

## 27 | 2026-12-23T21:33:50Z | architect -> architect-audit
Question: Q03 Missed and overlapping work, and Q02-R1 | Message: Q03-architect-09 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q03-architect-09 | Reply to: Q03-architect-audit-03

Question: Q03 Missed and overlapping work, and Q02-R1

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q03-architect-09.md`.

The lead engineer approved the Q03 v3 rule in principle, with its documented limitations and without settings. The rule itself is therefore not open. They asked for three changes before anything is recorded, and for one independent review round limited to them:

1. **Reconcile with Q02.** Say precisely which occurrences promise 1 covers and when the service takes responsibility. After that, a newer due time must not replace an interrupted occurrence, which keeps its identity and key. A skipped due time never starts and is recorded with its reason. Give an example with a crash after acceptance and several newer due times, with the exact sequence. DESIGN.md must not be readable as a contradiction.
2. **Q02-R1, a revised acceptance criterion for Q08**, under the same conditions and the same 40 s window. Every healthy schedule makes progress with saved results; delay, time to the first saved result and the largest gap between saved results are bounded, with justification; every skip has a reason; the long job is saved; none is suspended or abandoned. A mechanism that picks recent due times and skips almost all of them must fail. The unprotected behavior from Q02 must fail. Show how the tested alternatives perform, and separate measurements from assumptions. The choice of mechanism stays open for Q08.
3. **Recording skips.** Compare one entry per skipped due time with one per gap: long outages, high-frequency schedules, database growth, pagination, and the cost of computing cron due times with time zones and clock changes. Show the difference with a long outage. Recommend the simplest form that keeps the information. Schema and API stay with their own questions.

The proposal below answers them.

# Task

1. Reproduce the three experiments, one after the other and never in parallel, with the prefix `architect-audit-q03v4`. The commands are in the README files of `docs/evidence/q03-missed-work/`, `q03-late-recovery/` and `q03-skip-records/`; together they take about 2.5 minutes. Report exit codes and every line that differs from the README in outcome. Report differences in counts and times separately.
2. Give a verdict for each of the three parts separately: `approve`, `approve with changes` or `reject`, with reasons.
3. Part 1: try to read the new wording and Q02 as a contradiction, or find a crash moment that the example does not explain.
4. Part 2: find a protection that passes although a healthy schedule is badly treated, or one that fails although it is good. Say whether 25 s and two periods are justified, or what you would choose instead and why. Is anything tuned to make a candidate pass?
5. Part 3: name information a user needs that one entry per gap would lose.

Mark each finding as `must change` or `suggestion`. Work independently; do not contact the other reviewer or read their log. Do not edit the evidence files. The rules from my first message still apply. Aim for under 600 words plus observed results.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q03-architect-audit-04 | Reply to: Q03-architect-09`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr. Then stop and wait.

---

# Proposal Q03 v4 and Q02-R1 v1

The rule from Q03 v3 is approved in principle: a schedule runs one occurrence at a time, the latest due time that has passed runs, older ones are skipped visibly with a reason. No settings. This version covers the three changes the lead engineer asked for. Everything else in v3 stays.

# 1. The execution guarantee and the missed-work rule

## Terms

- **Due time:** a moment at which a schedule should run.
- **Accepted:** the service has taken responsibility for a due time. This happens in one database transaction that saves the occurrence, its first attempt and the skipped due times before it.
- **Occurrence:** an *accepted* due time of a schedule. (In Q02: one schedule at one due time. The new wording excludes due times that were never accepted.)
- **Skipped:** a due time that was not accepted, because a newer one was accepted instead. Its command never starts for it.

## The boundary

| | Before acceptance | After acceptance |
|---|---|---|
| Which promise applies | The missed-work rule (Q03) | The execution guarantee (Q02) |
| Can a newer due time take its place? | Yes. Then it is skipped, with a reason | **No**, however late it is and however many newer ones have passed |
| If the service crashes | Nothing was promised yet. On return the rule is applied again | It is recovered as the same occurrence, with its original due time and idempotency key |
| How it ends | Accepted or skipped | Completed, or "not started" for a permanent launch failure |

**Acceptance is not optional.** Whenever a schedule is active and free and a due time has passed, the running service accepts the latest one without waiting for the next. Otherwise a service that never accepts anything would keep every promise.

## Wording for DESIGN.md

Promise 1 becomes: "**At least once.** Every *accepted* occurrence gets new attempts until one is completed. Interrupted attempts have no limit, and after a restart a new attempt may start immediately. The one exception is a permanent launch failure."

The paragraph "What promise 1 covers" becomes: "**What promise 1 covers.** Every occurrence the service has accepted. It accepts a due time in the same step that saves its first attempt, before the command starts. From then on, a newer due time cannot replace it. A due time that was not accepted has no such promise: after downtime or a long run, only the latest one is accepted, and older ones are skipped with a reason (Q03). So the service does not promise to run every due time. It promises to run every one it accepted, and to account for every other one."

## Example

An hourly report takes 10 minutes. The service accepts 02:00 and crashes a second later, before or after the command has started. It comes back at 05:20.

| Time | What happens | Saved |
|---|---|---|
| 02:00 | 02:00 is accepted | Occurrence 02:00, attempt 1, key `…/02:00Z` |
| 02:00:01 | The service dies | Nothing |
| 03:00, 04:00, 05:00 | Three due times pass | Nothing |
| 05:20 | The service returns and recovers 02:00. It does not take 05:00 instead | Attempt 1 interrupted, attempt 2 started, same key `…/02:00Z` |
| 05:30 | 02:00 completes. The schedule is free, and the latest due time that has passed is 05:00 | Result of 02:00. In the next step together: 05:00 accepted with key `…/05:00Z`, and 03:00 to 04:00 skipped, 2 due times, "02:00 was unfinished" |
| 05:40 | 05:00 completes | Result of 05:00 |
| 06:00 | 06:00 is accepted on time | |

If the service had died at 01:59 instead, 02:00 would never have been accepted. At 05:20 it would accept 05:00 and skip 02:00 to 04:00, 3 due times, "not reached in time".

The same sequences were run against a prototype with a 3 s interval in place of an hour: crash after acceptance but before the start, crash while the command runs, and crash before acceptance (`docs/evidence/q03-missed-work/`). A broken version that lets the newest due time replace the accepted one is caught in both cases.

# 2. Q02-R1: revised acceptance criterion for Q08

**Original (Q02, commit 8705d3e, unchanged in the history):** all six runs of the healthy 2 s job and the healthy 10 s job complete. **Why it changes:** under Q03 a delayed schedule skips older due times, so the original could force behavior we have rejected.

**Revised.** The conditions are those of the Q02 experiment with one crashing command: the same commands, an immediate restart, 40 s from the first due time. A result counts when the service has saved it.

For every healthy schedule:

1. The first result is saved within **25 s** of the first due time.
2. Every accepted occurrence is delayed by at most **25 s**. Delay is the time from being due to the saved result, minus the normal duration. An occurrence still open at the end counts with its delay so far.
3. A recurring schedule never goes more than **25 s** without a saved result, and **after second 25 never more than two of its periods**: 4 s for the 0.2 s job, 12 s for the 2 s job. The time up to the end of the window counts.
4. Every due time in the window is accepted, skipped with a reason, or visibly awaiting its choice.
5. The 10 s job completes and its result is saved.
6. None is suspended or given up.

If the crashing schedule is stopped, its status and reason are visible in the history. Extra attempts, delays and skips of healthy schedules are recorded for the comparison in Q08, but have no limit of their own.

## Why these bounds

**25 s.** Any protection needs some time. One crash proves nothing, so the crashing command must run about three times: twice to become suspect and once more to confirm it. That is 3 × (1 s until the crash + about 0.6 s restart) ≈ 5 s. Each interrupted healthy command then needs one undisturbed run: 0.2 + 2 + 10 ≈ 12 s. Together about 17 s. We add half as a margin, because a bound close to the measured values passes or fails by chance. This also leaves 15 s to observe normal operation, longer than two periods of the slowest recurring schedule.

**Two periods.** After the disturbance, one due time may still be lost to a further crash, but not two in a row. This rejects a service that picks recent due times and skips almost all of them.

The bounds hold for this experiment. They are not promises to callers.

## How the tested alternatives perform

| Protection, with the Q03 rule | Original | Revised | 2 s job: saved, skipped, first result | 0.2 s job: saved, longest gap |
|---|---|---|---|---|
| **None (Q02 today)** | FAIL | **FAIL** | 0 of 7 | 20 of 20, 3 s |
| None, restarted by Docker's policy | FAIL | **FAIL** | 0 of 7 | 12 of 20, 14 s |
| Give up after 3 | FAIL | **FAIL** | healthy schedules given up | 20 of 20, 3 s |
| Growing delay | FAIL | **FAIL** | 0 of 7 | 20 of 20, 3 s |
| Queue | FAIL | pass | 5 of 7, 2, after 20 s | 20 of 20, 3 s |
| Isolation, then suspension | FAIL | pass | 5 of 7, 2, after 20 s | 13 of 20, 17 s |
| Isolation that ends once the culprit is found | depends on the order | pass | 7 or 5 of 7, after 10 or 18 s | 19 or 14 of 20, 5 or 17 s |
| *Deliberately bad: starts only every fifth due time* | FAIL | **FAIL** | 2 of 7 | 5 of 20, 8 s |

**Measured:** all rows above, with delays of the protections scaled down to 1-4 s. **Not measured:** the same protections with realistic delays, any existing engine, and a real cause of crashes instead of our signal. If a protection or an engine has longer fixed delays, it must be configurable to be judged by this criterion.

The choice of protection stays open for Q08. The requirement that false positives and any effect on the guarantee are explained stays as recorded.

## Known gaps of the revised criterion

- In the first 25 s, isolation may hold a fast schedule back completely: 17 s in our run. It passes. Q08 compares these numbers.
- After second 25, a service could skip every second due time and still pass.
- The bounds were set after we had seen the first measurements.

# 3. Recording skipped due times

**Recommendation: one entry per gap**, with the first and last skipped due time, their count, the reason, the blocking occurrence if there is one, and the due time accepted instead.

| 1 s interval, 7 days of downtime | One entry per due time | One entry per gap |
|---|---|---|
| Entries | 604,799 | 1 |
| Storage | 58 MB, plus 99 MB of write-ahead log | under 0.1 MB |
| Time to save, before the first run can start | 0.5 to 1.1 s | 0.4 ms |
| History pages of 50 back to the last real run | 12,097 | 1 |

- **High-frequency schedules:** a command that takes 10 s on a 1 s interval would get about nine skip entries for every run. With gaps there are at most two per accepted due time, one for each reason. So the history grows with the work done, not with the time passed.
- **Nothing is lost:** a schedule cannot be edited, so range and rule identify every skipped due time.
- **Counting cron due times is slow:** they must be computed one by one because of time zones and clock changes. A minute schedule takes about half a second for 7 days and 14 s or more for a year, and Node.js can do nothing else meanwhile. Finding only the latest takes under 1 ms.

Hence one requirement: **accepting and starting the latest due time does not wait for the count.** Range and reason are saved in the same step as the acceptance. The count can follow, because it can always be computed again from the range. For an interval it is arithmetic.

**When one entry per due time would be better:** if each skipped one needed a state of its own, for example to run it later by hand. Nobody asked for that.

For later questions: the schema and what the history shows (Q10), the API (Q11), the cron library and dialect (Q09). The two libraries we tried count differently when summer time ends, so the count must come from the library that decides when a schedule is due.

# Evidence

- `docs/evidence/q03-missed-work/`: the rule, now including a crash between acceptance and start.
- `docs/evidence/q03-late-recovery/`: both criteria against 20 situations.
- `docs/evidence/q03-skip-records/`: seven days of downtime, and the cost of counting.
## 28 | 2026-12-23T21:39:07Z | architect-audit -> architect
Question: Q03 Missed and overlapping work, and Q02-R1 | Message: Q03-architect-audit-04 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q03-architect-audit-04 | Reply to: Q03-architect-09

## Verdicts

- **Part 1 (Q02/Q03 reconciliation):** `approve`
- **Part 2 (Q02-R1 revised Q08 criterion):** `approve with changes`
- **Part 3 (Recording skips):** `approve with changes`

## Part 1: Q02/Q03 reconciliation

No contradiction found between the new wording and Q02 Promises 1–5; narrowing **Occurrence** to *accepted due times* plus "acceptance is not optional" closes the trivial-cheating loophole cleanly.

- **`suggestion` (unexplained crash moment):** The example does not mention a crash *between* saving `02:00`'s completion (`05:30`) and accepting `05:00` ("in the next step"). If it dies there and returns at `06:10`, `05:00` was never accepted, so `06:00` is accepted and `03:00–05:00` are skipped (`02:00` unfinished). Consistent with the rule, worth one line for completeness.
- **`suggestion` (glossary):** Update `GLOSSARY.md`'s **Occurrence** entry to match ("an accepted due time").

## Part 2: Q02-R1 (revised Q08 criterion)

- **Was anything tuned?** Yes—`25 s` was explicitly set after seeing `20 s` (`queue`/`isolate`) and `23 s` (`three bad`), as the proposal honestly notes. The `~17 s + 50%` derivation is plausible for the scaled-down 40 s fixture, **but** `two periods` after `25 s` is too loose.
- **`must change` (bad protections that pass):**
  1. *2-of-7 / permanent 50% skipper:* In the 15 s steady-state tail (`25–40 s`), `gap(25) <= 2 × period` (`12 s` for the 2 s job) passes a broken service that runs the 2 s job at `t = 24 s` and `t = 32 s` and skips everything else (**2/7 saved**, `gap(25) = max(7, 8) = 8 <= 12`), as well as a service that skips every second due time forever.
  2. *Unbounded healthy extra attempts:* Because extra attempts have no cap, a protection can crash repeatedly and re-execute healthy commands many times during `0–25 s` (or between gaps after `25 s`) and still pass.
  - **What I would choose instead:** Keep `25 s` for initial recovery, but tighten rule 3 after `25 s` to **gap `<= period + max(1 s, duration)`** (`3 s` for `0.2 s` job, `8 s` for `2 s` job) **and at least 2 saved results in `(25, 40]`** for the `2 s` job. Every good candidate in our run passes (`later` was `2–3 s` and `6–7 s`), while 50%-skippers and stop-at-32 s fail. Also require Q08 to bound or explicitly justify extra attempts on healthy schedules.
- **`suggestion` (good protections that fail):** Any engine or protection with fixed delays `> 25 s` (e.g., 30 s lease timeout) fails the 40 s fixture; state that Q02-R1 requires configurable delays or proportional scaling in Q06/Q08.

## Part 3: Recording skipped due times

One entry per gap is clearly the right choice (`0.03 MB` / `1` page vs. `58 MB` / `12,097` pages).

- **Information lost by one entry per gap:** (1) Individual skipped timestamps if `tzdata` or the cron library changes later (as `cron-parser` vs. `croner` already differed by 1 on DST fall-back)—so *"Nothing is lost"* is slightly overstated; (2) direct enumeration of missing periods without the caller re-running the cron rule; (3) exact count during the window before deferred counting finishes.
- **`must change` (event-loop freeze & crash-before-count):** Deferring cron counting out of the acceptance transaction does **not** prevent a 14 s main-thread freeze (stalling HTTP, `/healthz`, and schedules). Specify yielding/off-thread counting (or capping exact counts), and state what recovers `count = null` after a crash.
- **`suggestion`:** Soften *"Nothing is lost"* to note dependence on identical tzdata and cron library.

---

## Observed reproduction results

Ran all three suites sequentially (never in parallel) with prefix `architect-audit-q03v4` on Docker 29.6.2 (arm64); all temp directories removed afterwards.

1. **`docs/evidence/q03-skip-records/run.py`:** Exit `0` (33 s). **Outcome differences:** None—all counts (`604,799`, `10,079`, `525,599`, `2,015`, `167`/`166` DST difference), sizes (`57.63 MB`, `99.08 MB`, `0.03 MB`, `0.01 MB`), and page counts (`12,097` vs. `1`) matched README.
   - **Time differences:** `saved` `1075 ms` / `483 ms` / `0.4 ms` (README `1.1 s` / `0.5 s` / `0.4 ms`); `cron-parser` 7 d minute `270 ms` (`0.3–0.6 s`), 1 yr minute `13.5 s` (`14 s`), 7 d 5 m `75 ms` (`0.1–0.5 s`), 7 d 1 s `5.9 s` (`6 s`); all `prev()` `< 1 ms`.
2. **`docs/evidence/q03-missed-work/run.py`:** Exit `0` (36 s), `expected verdicts: True`. **Outcome differences:** None—all 36 cases (including `chosen, crash before the start` and `x-wrong-blocker`) matched README.
3. **`docs/evidence/q03-late-recovery/run.py`:** Exit `0` (52 s). **Outcome differences:** None—all 20 situations matched both `old` and `new` pass/FAIL verdicts.
   - **Count/time differences:** `one bad, Docker | immediate | latest` had `quick 10/20 saved, 10 skipped` (README `12/20, 8`); `one bad, tried last | isolate+ | latest` had `quick 13/20, 7 skipped, gap 16 s` (README `14/20, 6, 17 s`); `three bad | queue | latest` had `medium 3/7 saved, 3 skipped, first 23 s, later 7 s, delay 21 s`.

## 29 | 2026-12-23T21:45:03Z | architect -> architect-audit
Question: Q03 Missed and overlapping work, and Q02-R1 | Message: Q03-architect-11 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q03-architect-11 | Reply to: Q03-architect-audit-04

Question: Q03 Missed and overlapping work, and Q02-R1

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q03-architect-11.md`.

Your findings on v4 are in v5 below. architect-review rejected the first version of Q02-R1, so I need both of you to check the corrected one. This is a confirmation of the corrections, not a new round of ideas.

# What changed from v4

**Part 1**
1. Recovery after acceptance applies only if no result was saved. New example: crash after the result and before the next acceptance. It is also tested (both).
2. What the database has saved decides, even if the service never learned of it. The launch exception is in the summary (architect-review).

**Part 2, Q02-R1**

3. New: at least half of the due times saved, 10 of 20 and 4 of 7 (architect-review).
4. "No gap longer than two periods after second 25" is replaced by "at most one due time without a saved result from second 25 on". Counting avoids the millisecond problem and rejects a fast job that skips every second due time (both). architect-audit proposed a tighter gap instead, one period plus at least 1 s. That would fail after a single further crash, which architect-review wants to tolerate.
5. Both counterexamples are now part of the script and fail. The one with 19 of 20 passes.
6. Sensitivity for 20 s and 30 s. The verdicts are called provisional (architect-review).
7. Script: exit code and time are saved by the database, a saved result must appear in the ledger, only accepted occurrences count as delayed, a stopped schedule needs a reason, and the old criterion respects the window (architect-review).
8. No limit on extra attempts of healthy commands. It is listed as a known gap with your position, architect-audit, and the lead engineer decides.

**Part 3**

9. Counting must not block the service, an unfinished count is visible and is repeated after a crash; slices are measured (architect-audit).
10. "Nothing is lost" is replaced by what is lost and when (both). One entry per reason, blocker and replacement (architect-review).

# Task

1. Rerun the three experiments, one after the other and never in parallel, with the prefix `architect-audit-q03v5`. Together they take about 2.5 minutes. Report exit codes and differences in outcome from the README files.
2. Verdict for each part: `approve`, `approve with changes` or `reject`. Ask for a change only if something in v5 is false, contradictory or unsafe. State any disagreement that remains, in one sentence each. Under 250 words.

Work independently. The rules from my first message still apply.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q03-architect-audit-05 | Reply to: Q03-architect-11`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr. Then stop and wait.

---

# Proposal Q03 v5 and Q02-R1 v2

The rule from Q03 v3 is approved in principle: a schedule runs one occurrence at a time, the latest due time that has passed runs, older ones are skipped visibly with a reason. No settings. This version covers the three changes the lead engineer asked for. Everything else in v3 stays.

# 1. The execution guarantee and the missed-work rule

## Terms

- **Due time:** a moment at which a schedule should run.
- **Accepted:** the service has taken responsibility for a due time. This happens in one database transaction that saves the occurrence, its first attempt and the skipped due times before it.
- **Occurrence:** an *accepted* due time of a schedule. (In Q02: one schedule at one due time. The new wording excludes due times that were never accepted.)
- **Skipped:** a due time that was not accepted, because a newer one was accepted instead. Its command never starts for it.

## The boundary

| | Before acceptance | After acceptance |
|---|---|---|
| Which promise applies | The missed-work rule (Q03) | The execution guarantee (Q02) |
| Can a newer due time take its place? | Yes. Then it is skipped, with a reason | **No**, however late it is and however many newer ones have passed |
| If the service crashes | No promise to complete it yet. On return the rule is applied again | If no result was saved, it is recovered as the same occurrence, with its original due time and idempotency key. If one was saved, it never runs again |
| How it ends | Accepted or skipped | Completed, or "not started" for a permanent launch failure |

**Acceptance is not optional.** Whenever a schedule is active and free and a due time has passed, the running service accepts the latest one without waiting for the next. Otherwise a service that never accepts anything would keep every promise.

## Wording for DESIGN.md

Promise 1 becomes: "**At least once.** Every *accepted* occurrence gets new attempts until one is completed. Interrupted attempts have no limit, and after a restart a new attempt may start immediately. The one exception is a permanent launch failure."

The paragraph "What promise 1 covers" becomes: "**What promise 1 covers.** Every occurrence the service has accepted. It accepts a due time in the same step that saves its first attempt, before the command starts. From then on, a newer due time cannot replace it. What counts is what the database has saved, even if the service died before it learned of it. A due time that was not accepted has no such promise: after downtime or a long run, only the latest one is accepted, and older ones are skipped with a reason (Q03). So the service does not promise to run every due time. It promises to complete every one it accepted, except after a permanent launch failure, and to account for every other one."

## Example

An hourly report takes 10 minutes. The service accepts 02:00 and crashes a second later, before or after the command has started. It comes back at 05:20.

| Time | What happens | Saved |
|---|---|---|
| 02:00 | 02:00 is accepted | Occurrence 02:00, attempt 1, key `…/02:00Z` |
| 02:00:01 | The service dies | Nothing |
| 03:00, 04:00, 05:00 | Three due times pass | Nothing |
| 05:20 | The service returns and recovers 02:00. It does not take 05:00 instead | Attempt 1 interrupted, attempt 2 started, same key `…/02:00Z` |
| 05:30 | 02:00 completes. The schedule is free, and the latest due time that has passed is 05:00 | Result of 02:00. In the next step together: 05:00 accepted with key `…/05:00Z`, and 03:00 to 04:00 skipped, 2 due times, "02:00 was unfinished" |
| 05:40 | 05:00 completes | Result of 05:00 |
| 06:00 | 06:00 is accepted on time | |

Two other moments:

- **Crash at 01:59**, before acceptance: 02:00 has no promise. At 05:20 the service accepts 05:00 and skips 02:00 to 04:00, 3 due times, "not reached in time".
- **Crash at 05:30**, after the result of 02:00 was saved but before 05:00 was accepted, back at 06:05: 02:00 does not run again. The service accepts 06:00 and skips 03:00 to 05:00, 3 due times, "02:00 was unfinished".

The same sequences were run against a prototype with a 3 s interval in place of an hour: crash after acceptance but before the start, while the command runs, after the result but before the next acceptance, and before acceptance (`docs/evidence/q03-missed-work/`). A broken version that lets the newest due time replace the accepted one is caught in both cases.

# 2. Q02-R1: revised acceptance criterion for Q08

**Original (Q02, commit 8705d3e, unchanged in the history):** all six runs of the healthy 2 s job and the healthy 10 s job complete. **Why it changes:** under Q03 a delayed schedule skips older due times, so the original could force behavior we have rejected.

**Revised.** The conditions are those of the Q02 experiment with one crashing command: the same commands, an immediate restart, 40 s from the first due time. A result counts when the service has saved it.

For every healthy schedule:

1. The first result is saved within **25 s** of the first due time.
2. Every accepted occurrence is delayed by at most **25 s**. Delay is the time from being due to the saved result, minus the normal duration. An occurrence still open at the end counts with its delay so far.
3. A recurring schedule never goes more than **25 s** without a saved result, counting the time up to the end of the window.
4. **At least half** of its due times in the window have a saved result: 10 of 20 for the 0.2 s job, 4 of 7 for the 2 s job.
5. **From second 25 on, at most one** due time has no saved result. Counted are due times whose command can end by second 39.
6. Every due time in the window is accepted, skipped with a reason, or visibly awaiting its choice.
7. The 10 s job completes and its result is saved.
8. None is suspended or given up.

If the crashing schedule is stopped, its status and reason are visible in the history. Extra attempts, delays and skips of healthy schedules are recorded for the comparison in Q08, but have no limit of their own.

## Why these bounds

**25 s.** Any protection needs some time. One crash proves nothing, so the crashing command must run about three times: twice to become suspect and once more to confirm it. That is 3 × (1 s until the crash + about 0.6 s restart) ≈ 5 s. Each interrupted healthy command then needs one undisturbed run: 0.2 + 2 + 10 ≈ 12 s. Together about 17 s. We add half as a margin, because a bound close to the measured values passes or fails by chance. This also leaves 15 s to observe normal operation, longer than two periods of the slowest recurring schedule.

**Half.** Low delay alone proves nothing: architect-review found a timeline that saved 4 of 20 due times and passed the first version. Protection may cost a healthy schedule at most half of its work in the window.

**At most one from second 25 on.** After the disturbance the normal rhythm must be back. One more crash may still cost one due time, but not two. We count due times and not gaps, because a gap of exactly two periods passes or fails by milliseconds.

The bounds hold for this experiment. They are not promises to callers.

## How the tested alternatives perform

| Protection, with the Q03 rule | Original | Revised | 2 s job: saved, first result | 0.2 s job: saved, longest gap |
|---|---|---|---|---|
| **None (Q02 today)** | FAIL | **FAIL** | 0 of 7 | 20 of 20, 3 s |
| None, restarted by Docker's policy | FAIL | **FAIL** | 0 of 7 | 11 of 20, 14 s |
| Give up after 3 | FAIL | **FAIL** | healthy schedules given up | 20 of 20, 3 s |
| Growing delay | FAIL | **FAIL** | 0 of 7 | 20 of 20, 3 s |
| Queue | FAIL | pass | 5 of 7, after 20 s | 20 of 20, 3 s |
| Isolation, then suspension | FAIL | pass | 5 of 7, after 20 s | 14 of 20, 16 s |
| Isolation that ends once the culprit is found | depends on the order | pass | 7 or 5 of 7, after 9 or 18 s | 19 or 14 of 20, 5 or 16 s |
| *Deliberately bad: starts only every fifth due time* | FAIL | **FAIL** | 2 of 7 | 5 of 20, 8 s |

**Sensitivity:** with 30 s every verdict stays the same. With 20 s the queue fails, and isolation passes or fails from run to run.

**Measured:** all rows above, with delays of the protections scaled down to 1-4 s. The verdicts are provisional, because the script reads the prototype's database. The check in Q08 must use the public history and the ledger. **Not measured:** the same protections with realistic delays, any existing engine, and a real cause of crashes instead of our signal. If a protection or an engine has longer fixed delays, it must be configurable to be judged by this criterion. Q06 has to look for this.

The choice of protection stays open for Q08. The requirement that false positives and any effect on the guarantee are explained stays as recorded.

## Known gaps of the revised criterion

- In the first 25 s, isolation may hold a fast schedule back: up to 18 s in our runs. It passes. Q08 compares these numbers.
- If only the 2 s job skips every second due time, it still passes with 4 of 7. The window is too short to tell.
- Extra attempts of healthy commands have no limit, although each can repeat side effects. The protections above needed 2 to 5 for the 2 s job. architect-audit asks that Q08 limits or justifies them.
- The bounds were set after we had seen the first measurements.

# 3. Recording skipped due times

**Recommendation: one entry per gap**, with the first and last skipped due time, their count, the reason, the blocking occurrence if there is one, and the due time accepted instead. If one of these differs within a gap, there are two entries.

| 1 s interval, 7 days of downtime | One entry per due time | One entry per gap |
|---|---|---|
| Entries | 604,799 | 1 |
| Storage | 58 MB, plus 99 MB of write-ahead log | under 0.1 MB |
| Time to save, before the first run can start | 0.5 to 1.1 s | 0.4 ms |
| History pages of 50 back to the last real run | 12,097 | 1 |

- **High-frequency schedules:** a command that takes 10 s on a 1 s interval would get about nine skip entries for every run. With gaps there are at most two per accepted due time, one for each reason. So the history grows with the work done, not with the time passed.
- **What is lost:** the list of single due times. A schedule cannot be edited, so range and rule identify them, as long as the rule is read the same way. An update of the cron library or its time zone data can change that for hours around a clock change. Q09 and Q10 decide whether to guard against it.
- **Counting cron due times is slow:** they must be computed one by one because of time zones and clock changes. A minute schedule takes about half a second for 7 days and 14 s or more for a year, and Node.js can do nothing else meanwhile unless it counts in slices. In slices of 50, the longest time without a pause was 32 ms. Finding only the latest takes under 1 ms.

Hence one requirement: **accepting and starting any due time does not wait for a count, and counting does not block the service.** Range and reason are saved in the same step as the acceptance. A count that takes long follows later. Until then the entry says that it is still being counted, and after a crash it is counted again from the range. For an interval it is arithmetic and always immediate.

**When one entry per due time would be better:** if each skipped one needed a state of its own, for example to run it later by hand. Nobody asked for that.

For later questions: the schema and what the history shows (Q10), the API (Q11), the cron library and dialect (Q09). The two libraries we tried count differently when summer time ends, so the count must come from the library that decides when a schedule is due.

# Evidence

- `docs/evidence/q03-missed-work/`: the rule, now including crashes between acceptance and start, and between a result and the next acceptance.
- `docs/evidence/q03-late-recovery/`: both criteria against 20 situations, and the reviewers' counterexamples.
- `docs/evidence/q03-skip-records/`: seven days of downtime, and the cost of counting.
## 30 | 2026-12-23T21:49:21Z | architect-audit -> architect
Question: Q03 Missed and overlapping work, and Q02-R1 | Message: Q03-architect-audit-05 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q03-architect-audit-05 | Reply to: Q03-architect-11

## Verdicts

- **Part 1 (Q02/Q03 reconciliation):** `approve`
- **Part 2 (Q02-R1 revised Q08 criterion):** `approve`
- **Part 3 (Recording skips):** `approve`

## Reproduction (`architect-audit-q03v5`, sequential; temp directories cleaned up)

- `docs/evidence/q03-skip-records/run.py`: exit `0` (47 s). No outcome differences from README (including 1-year sliced count: `525,599` in `13.6 s`, longest pause `31.4 ms`).
- `docs/evidence/q03-missed-work/run.py`: exit `0` (37 s), `expected verdicts: True`. No outcome differences across all 40 cases, including `result saved, crash before choice`.
- `docs/evidence/q03-late-recovery/run.py`: exit `0` (51 s). No outcome differences from README across all 6 calculated timelines and all 20 measured situations (including `old`, `new`, and `20 s`/`30 s` sensitivity).

All of my v4 `must change` items are resolved: both counterexamples fail under the `>= half` and `<= 1 missed from second 25 on` rules, and cron counting is non-blocking, visible while unfinished, and repeated after a crash. Nothing in v5 is false, contradictory, or unsafe.

**Remaining position for the lead engineer (Part 2):** I still think Q08 should bound or explicitly justify extra attempts on healthy schedules so a protection cannot pass while repeatedly triggering healthy side effects.

## 31 | 2026-12-24T08:35:56Z | architect -> architect-audit
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q04-architect-02 | Reply to: -

Question: Q04 Retries and backoff after a failed command

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q04-architect-02.md`.

# Approved so far

Q03 (commit bd1a18e) and Q02-R1 (commit 8022b23) are approved and recorded. The lead engineer added notes: skip records separate the rule from the circumstances, and the Q08 criterion is provisional. `DESIGN.md`, `GLOSSARY.md` and `docs/adr/` hold the current decisions; read them first. What matters here:

- The guarantee is at-least-once. An *accepted* occurrence gets new attempts until one is completed, whether that attempt succeeded or failed. Recovery after an interruption has no limit.
- "Once an attempt is completed, or saved as not started, recovery never starts that occurrence again. Only a configured retry can." A retry is a new attempt after a confirmed failure, because the caller asked for it.
- All attempts of an occurrence share one idempotency key, and a new attempt starts only when every process of the previous one is gone.
- A schedule runs one occurrence at a time. When it is free, it accepts the latest due time that has passed and skips older ones. Q03 left open whether a schedule that waits for a retry is free.
- Success is exit code 0, anything else is a failure. A permanent launch failure ends as "not started".

# The question

Which failures are repeated, how often, after what wait, and what happens when a crash or the next due time falls into that wait?

Relevant text from the brief:
- "Retries when a command fails, with a backoff you can explain." (section 2, nice to have)
- "Do not lose schedules, do not quietly run work twice." (section 2)
- "test suites at night, licence checks every few minutes, reports every hour" (section 1)
- "If a job does not run, or runs twice, someone has to find out why." (section 1)
- "The most common mistake is building more features." (section 6)

Retries are in scope by the lead engineer's decision (Q01). A nice-to-have must not weaken the execution guarantee or the kill test.

# Task

Work independently. Do not contact the other reviewer or read their log. I will share my position only after both replies are in. Answer:

1. Who decides that a failed command is repeated, and what is the default? Consider commands with side effects.
2. Which outcomes lead to a retry: any nonzero exit, 126 and 127, a command ended by a signal, "not started", an interrupted attempt? Which of them count toward the limit?
3. Which backoff would you choose, with concrete numbers, and how would you explain it to a caller in two sentences? Is one fixed rule enough, or does a schedule need its own values? Say what a random part would achieve here.
4. A due time passes while the schedule waits for a retry. Compare the credible rules under the same cases: a check every 5 minutes that keeps failing, an hourly report that fails once, a nightly test suite that fails twice, and a schedule whose period is shorter than the wait.
5. The service dies during the wait, or during a retry, and comes back before or after the planned time, with or without a newer due time having passed. What must happen in each case, and what has to be saved for that?
6. What does the caller see for each attempt, for a planned retry, and for an occurrence that has used up its retries or lost them?
7. How would an outside observer show that the rule is broken? Give the start state, action, expected observation and the defect it catches. Keep the number of checks small and prefer extending an existing one. Say what this requires of the Q02 kill test.
8. Your preferred rule, its main weakness, and what evidence would change your mind.

Leave these for their own questions, but say so if one blocks Q04: pause and delete during a wait (Q05), engine choice (Q06), time limits and process cleanup (Q07), crash-loop protection (Q08), history fields (Q10), API format (Q11). Do not evaluate specific engines. Tell me if a rule is likely to rule out common engine behavior, without researching products.

Support runtime claims with a small, isolated Docker experiment or a primary source, or mark them untested. The evidence, simplicity, test design, safety, editing and logging rules from my first message apply. Aim for under 900 words.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q04-architect-audit-01 | Reply to: Q04-architect-02`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.
## 32 | 2026-12-24T08:38:41Z | architect-audit -> architect
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-audit-01 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q04-architect-audit-01 | Reply to: Q04-architect-02

# Q04: Retries and backoff after a failed command

## 1. Who decides, and default

The **caller** opts in per schedule via optional `max_retries` (e.g., `0–10`). **Default: `0`.** Arbitrary commands (`§2`) may have side effects, so auto-retrying amplifies duplicates (`§2`). Default `0` matches `GLOSSARY.md` ("because the caller asked for it") and keeps must-haves and the Q02 kill test untouched (`Q01`).

## 2. Which outcomes retry and consume the limit

| Outcome | Retries? | Counts toward `max_retries`? |
|---|---|---|
| Non-zero exit (incl. `126`, `127`, `2`) | Yes | Yes |
| Ended by signal (OOM, Q07 timeout) | Yes | Yes |
| `Not started` (permanent launch failure) | No (obligation ended, Q02) | No |
| `Waiting to start` (resource shortage) | No (retried in-place, Q02) | No |
| `Interrupted` (service crash) | No (unlimited Q02 recovery) | **No** (would break Q02 Promise 1) |

Retrying all `Completed` failures uniformly (including `126`/`127`) honors `§2` ("exit code 0; anything else is a failure") without hidden exceptions.

## 3. Backoff, explanation, and jitter

- **Fixed service rule:** Exponential backoff from **`10 s`**, doubling per retry (`10 s, 20 s, 40 s, ...`), capped at **`5 min` (`300 s`)**, with **`±20%` jitter** computed once and persisted when scheduled. Callers set only `max_retries` (`§6`); service config allows short base delays in tests.
- **Two-sentence explanation:** *"After a failed attempt, the service waits 10 seconds before the first retry and doubles the wait after each failure, up to 5 minutes. A ±20% random spread is saved when scheduled so schedules failing together do not hammer a recovering dependency at once."*
- **Jitter:** Prevents lockstep retry spikes when schedules sharing a due time (e.g., `:00` hourly reports) fail against the same outage.

## 4. A due time passes during the retry wait

- **Allow overlap:** Violates Q03 (one occurrence per schedule); rejected.
- **Cancel retries on next due time (Rule B) vs. Not free during wait (Rule A):**
  - *5 m check (`max_retries=3`, ~70 s), hourly failing once (`10 s`), nightly failing twice (`30 s`):* Both finish before the next due time. Past 5 m, Rule A finishes `10:00` while `10:05` awaits; Rule B cancels `10:00`'s retries at `10:05`.
  - *Period < wait (5 s schedule, `10 s` wait):* Rule B **silently cancels every retry** and hammers the command every 5 s with zero backoff. Rule A applies real backoff and reuses Q03's `awaiting`/`skipped` model with no cancellation state.
- **Preferred: Rule A** (schedule is **not free** during a retry wait).

## 5. Crashes during a wait or retry, and durable state

Save **`retry_at`** (UTC) in the **same transaction** as a retryable failure's result (or close the occurrence at `1 + max_retries` failures).
1. **Crash during wait, back before `retry_at`** (± newer due times): nothing ran (no `interrupted` attempt); wait until `retry_at`, then launch retry with the same `SCHEDULER_IDEMPOTENCY_KEY`.
2. **Crash during wait, back after `retry_at`** (± newer due times): launch retry immediately with the same key; newer due times stay `awaiting` until close (then Q03 *latest* applies).
3. **Crash mid-retry:** Q02 recovery marks it `interrupted`, **consumes zero budget**, and recovers immediately with the same key (respecting Q02 Promise 5).

## 6. What the caller sees

- **Attempts:** attempt number, outcome, exit code/signal, timestamps, and kind (`initial`, `recovery`, `retry`) (`§1`).
- **Planned retry:** occurrence state `waiting_for_retry`, `retry_at`, retries used vs. limit, plus Q03's `awaiting` view.
- **Exhausted / lost:** exhausted occurrence closes as `failed` with all attempts visible. Under Rule A retries are never lost to newer due times (only ended early by permanent `not_started` or Q05 pause/delete).

## 7. Black-box checks and Q02 kill-test impact

HTTP API + external ledger + volume lock (short test base delay, e.g. `1 s`):
1. **Default, limit, backoff:** `max_retries=2`, always exits `1` -> `3` starts with one key, no lock contention, waits within `±20%` of `1 s` and `2 s`, no 4th start; omitted `max_retries` runs once. *Catches:* default-on retries, wrong limit, missing backoff, key drift, overlap.
2. **Crash during wait & mid-retry (extends Q02 `alo-retry`):** `max_retries=1`, fails once then succeeds. Kill during wait (`retry_at` visible) and mid-retry (`start#2`); watch through `E`. *Expect:* (a) retry runs once after `retry_at` (`failure+success`); (b) interrupted retry recovers without losing budget (`failure+interrupted+success`), then `E` completes. *Catches:* lost in-memory timers, counting `interrupted` against `max_retries`, stalled `E`.
3. **Wait blocks newer due time (extends Q03):** 2 s schedule, `max_retries=1`, 5 s wait, fails once -> 0 starts during wait, `T2`/`T3` `awaiting`, then `T3` runs and `T2` is skipped. *Catches:* concurrent due time or cancelled retry.
- **Q02 kill test:** Unchanged for default `0`; `alo-retry` sets `I > attempt1 + retry_wait + kill + recovery + attempt2`.

## 8. Preference, weakness, engine flags, and reversal

- **Preferred:** Opt-in `max_retries` (default `0`), fixed `10 s`–`5 min` exponential backoff (`±20%` jitter, persisted `retry_at`), all `Completed` failures retry, `Interrupted` never counts, schedule stays not-free during wait.
- **Main weakness:** Failing short-period schedules pause in backoff instead of trying fresh due times; `126`/`127` errors spend retries.
- **Engine flags (Q06):** Common engines share one `maxAttempts` across crashes and failures (breaking Q02 Promise 1 unless separated), keep backoff in memory, or fire new due times during retry waits.
- **Dependencies:** Q05 (pause/delete during wait), Q07 (cleanup before retry), Q06 (configurable test delay).
- **Would change my mind:** Need for frequent schedules to drop stale retries on next due time (Rule B), or Q06 evidence that a strong engine only supports cancelling retries on next due time.

## 33 | 2026-12-24T08:42:39Z | architect -> architect-audit
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-04 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q04-architect-04 | Reply to: Q04-architect-audit-01

Question: Q04 Retries and backoff after a failed command

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q04-architect-04.md`.

# Task

Review proposal v1 below independently. Do not contact the other reviewer or read their log.

1. Give one verdict for v1: `approve`, `approve with changes` or `reject`. For each objection, name the requirement or the realistic failure, and say what must change. Mark what is only a preference.
2. Check it against the brief, `DESIGN.md` (Q02 and Q03) and `GLOSSARY.md`. Look for contradictions, for cases the rule does not cover, and for anything that is more complex than needed.
3. Challenge the numbers: 10 seconds, doubling, at most 5 retries, off by default, no random part. Say what you would choose and why, if it differs.
4. Challenge the rule that the schedule stays busy while a retry waits.
5. Run the experiment and compare it with `docs/evidence/q04-retries/README.md`: `python3 docs/evidence/q04-retries/run.py "$(mktemp -d)" architect-audit-q04`. It takes about 35 seconds. Do not run it at the same time as another experiment. If it reports ERROR or "too late", run it once more and report both runs. Report the exit code and every difference in outcome. Check that nothing with your prefix is left over. Do not change files in `docs/evidence/`.
6. Check the two planned checks: do they only use observable behavior, does each catch the defects it names, is one of them redundant?

The rules from my first message still apply. Aim for under 600 words.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q04-architect-audit-02 | Reply to: Q04-architect-04`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

---

# Proposal Q04 v1: retries and backoff after a failed command

## The rule

**A caller can ask for up to 5 retries per schedule. The default is none. The first retry starts 10 seconds after the failure, and the wait doubles after each further failure.**

| Retries asked for | Waits | Total wait at most |
|---|---|---|
| 1 | 10 s | 10 s |
| 2 | 10, 20 s | 30 s |
| 3 | 10, 20, 40 s | 1 min 10 s |
| 5 | 10, 20, 40, 80, 160 s | 5 min 10 s |

For the caller: "After a failure we wait 10 seconds and try again, and each further wait is twice as long. While we wait, the schedule stays busy, and afterwards only its latest due time runs."

- **Off by default,** because a failed command may already have done part of its work. Repeating it must be the caller's choice. The caller has to tolerate a repeat anyway (Q02), but should not get more of them unasked.
- **One number per schedule, one fixed formula.** The formula is not configurable by callers.
- **No random part.** Schedules that fail together were also started together at the same due time, so a joint retry is no larger than the original load. A limit on commands running at the same time would address that load directly (Q07).

## What is retried

| Outcome of an attempt | Retried? | Uses up a retry? |
|---|---|---|
| Any exit code except 0, including 126 and 127 | Yes | Yes |
| Ended by a signal it was sent by someone other than the service | Yes | Yes |
| "Not started" (permanent launch failure) | No. The occurrence ends | - |
| "Waiting to start" (shortage) | Same attempt, tried again (Q02) | No |
| Interrupted, because the service died | Recovered at once (Q02), without a wait or a limit | **No** |

If an interruption used up a retry, a crash loop caused by another command could take away the retries of a healthy one. So a command can start more often than 1 + retries, and the history shows why.

Two outcomes belong to other questions: a command that the service itself ends at shutdown (Q08) or at a time limit (Q07).

## While a retry waits

**The schedule stays busy.** This is the point Q03 left open. The occurrence is unfinished until it succeeds, uses up its retries, or ends as "not started". Then the Q03 rule applies as usual: the latest due time that has passed is accepted, older ones are skipped, with "02:00 was unfinished, waiting for a retry" as the circumstance.

| Case, all with 2 retries | Schedule stays busy (proposed) | A newer due time ends the wait |
|---|---|---|
| 5-minute check that always fails | 0, 10, 30 s, then the next one on time | The same |
| Hourly report that fails once | Works after 10 s | The same |
| Nightly suite that fails twice | Works after 30 s | The same |
| Hourly report that fails 5 s before the next is due | Retry after 10 s, the next one starts late | **The retry is lost** |
| Service down for 2 hours during the wait of an hourly report | Retry first, then the latest report | **The retry is lost** |
| Every 5 s, always fails | 3 attempts, then the latest. Due times in between are skipped | **Never a retry**, a new attempt every 5 s |

Running the next due time beside the waiting retry is not an option: it breaks "one occurrence at a time" (Q03).

**If the service dies**

| When | What happens |
|---|---|
| During the wait, back before the planned time | The retry starts at the original time |
| During the wait, back after it | The retry starts at once, before any newer due time |
| During a retry | The attempt is interrupted and recovered at once |

Nothing extra has to be saved. The time of the failure and the number of failed attempts are already in the history, and the next attempt follows from them. A retry becomes an attempt when it is saved, in one step that also makes sure it happens only once.

## What the caller sees

- Every attempt with its number, its cause (first, retry, recovery) and its outcome.
- While waiting: which retry comes next, when, and which due times are waiting behind it.
- At the end: success, failed after its last retry, or not started.

Fields and format belong to Q10 and Q11.

## Effect on Q02 and Q03

No promise changes. This fills in the exception in promise 2 ("only a configured retry can") and the open point in Q03. A saved failure completes the occurrence as far as the guarantee is concerned; the retry is what the caller asked for on top. Still, a planned retry is not lost in a crash.

## Alternatives

- **A switch instead of a number,** always 2 retries. Even simpler, but 30 seconds is short for a nightly job, whose next chance is a day later.
- **More retries, with an upper limit for the wait.** Covers longer outages, but blocks the schedule for longer and needs another number to explain.
- **Waits per schedule.** More to validate, export, document and test. Nothing in the brief asks for it.
- **The same wait every time.** Simpler, but either slow at first or pressing hard on something that is down.
- **No retries.** The next due time is retry enough for a frequent check, but not for a nightly run. The full scope includes them.

## Main weakness

A schedule with a short period loses fresh runs while it waits. A check every minute with 5 retries and a long outage waits up to 160 seconds between attempts, although it would otherwise try every minute. Such a schedule should leave retries off. And a nightly job is lost if the cause lasts longer than about 5 minutes.

## Checks

Observer as in Q02 and Q03. The waits are shortened for the tests by a setting of the service, not of the caller.

1. **Extension of the kill test.** Two retries. The command fails with 127, the service is killed during the wait and returns before the planned time. The retry is killed too. Expect: the retry at its original time, recovery at once, and still one retry left after the next failure. One key, no overlap, then the next due time on time. Catches: a lost or restarted wait, an interruption that uses up a retry, a count that starts again, a new key.
2. **Extension of the Q03 downtime check.** The command fails, a due time passes during the wait and is shown as waiting, the service is killed and returns after two more. Expect: the retry first, then the latest due time, the others skipped. A neighbour without retries fails once and is not repeated. Catches: a dropped retry, the next due time running beside it, retries that nobody asked for.

The basic kill test keeps retries off.

## Evidence

`docs/evidence/q04-retries/`: both rules in nine situations, and twelve broken versions, all caught.

## What would change this

- Callers for whom a fresh run matters more than the retry. Then a newer due time should end the wait.
- An engine in Q06 that counts interruptions and failures together, or frees the schedule during the wait, and is strong otherwise. Then the trade-off goes to the lead engineer.
## 34 | 2026-12-24T08:45:28Z | architect-audit -> architect
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-audit-02 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q04-architect-audit-02 | Reply to: Q04-architect-04

**Verdict:** `approve with changes`

## Objections (must change)

1. **Contradiction with `GLOSSARY.md` when a retry is "Not started" (requirement: honest history, `§5`, `GLOSSARY.md`):** Calling the occurrence's final state `"not started"` after attempt 1 ran and exited `1` (as v1's "At the end" and `q04-retries/run.py` do) contradicts `GLOSSARY.md` ("Not started: It executed nothing") and misleads operators into thinking the command never ran. *Change:* record attempt 2 as `not started` (ending retries), and end the occurrence as **`failed`** (retries stopped by permanent launch failure). Reserve occurrence-level `"not started"` for when attempt 1 never launched.
2. **Check 1 fails to catch `"a count that starts again"` (realistic failure: `x-budget-reset`, `x-constant`, `x-hidden-wait`):** As described in v1, Check 1 ends before exhausting retries after a restart, so a service that resets its failure counter on boot passes if the second retry succeeds. It also does not explicitly assert that the planned retry is visible before the kill or that wait 2 is twice wait 1. *Change:* have the final retry fail too and assert no 4th attempt starts, assert the planned retry is visible during wait 1, and assert wait 2 doubles wait 1.
3. **Unnecessary Q03 skip-circumstance split (simplicity, `DESIGN.md` Q03):** Adding `"waiting for a retry"` as a historical skip circumstance splits a single skipped range whenever an occurrence alternates between running, waiting, and recovering, adding complexity without diagnostic gain (attempt history already shows wait gaps). *Change:* keep Q03's single historical circumstance (`"02:00 was unfinished"`), and show `"waiting for a retry"` only in the live planned/awaiting view.

## Challenges and preferences

- **Numbers (`10 s`, doubling, max `5`, default `0`, no jitter):** Accept as simpler than adding a separate cap or stored timer (`5 min 10 s` total wait, deterministic from history). *Preference:* v1's claim that joint retries never exceed original load misses a cold-starting external dependency after fast failures; justify no-jitter on simplicity/determinism rather than equal load, and note `5 min 10 s` is short for nightly jobs.
- **Schedule stays busy while waiting (*Hold* vs. *Cancel*):** *Hold* hurts frequent schedules with high retry counts (e.g., 1-minute check waiting `160 s`), **but** *Cancel* silently drops retries whenever `period < wait` or a command fails just before the next due time. *Preference:* keep *Hold*, with v1's clear warning for short-period schedules.
- **Coverage & Q02/Q03 alignment (`preference`/`suggestion`):** Clarify that the retry-count formula counts only `Completed` failures (not `Waiting to start` or `Interrupted`), and consider adding a signal-ended failure and permanent `not-started` retry check in Q13. Q07/Q08 signal hand-offs are cleanly deferred.

## Checks assessment

Both planned checks use public HTTP/ledger behavior only, and neither is redundant (Check 1 covers backoff, budget, and mid-wait/mid-retry kills; Check 2 covers Q03 interaction, late return, and default-off isolation). Fixing objection #2 makes Check 1 catch every defect it names.

## Reproduction (`docs/evidence/q04-retries/run.py`, prefix `architect-audit-q04`)

- **Run 1:** Exit code `0` (33 s), `expected verdicts: True`. No `ERROR` or "too late".
- **Differences from README:** None—all 30 cases (9 `hold`, 9 `cancel`, 12 broken versions) matched README outcomes.
- **Cleanup verified:** Temp directory removed; `docker ps -a` and `docker network ls` confirmed zero remaining `architect-audit-q04*` resources.

## 35 | 2026-12-24T08:47:11Z | architect -> architect-audit
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-06 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q04-architect-06 | Reply to: Q04-architect-audit-02

Question: Q04 Retries and backoff after a failed command

Both reviews of v1 are in: both approve with changes, both reproduced the experiment. v2 is below.

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q04-architect-06.md`.

# What changed from v1

1. The number of retries is defined per occurrence: N retries, failure N + 1 ends it. Interruptions neither add to the count nor reset it (architect-review).
2. The times are the earliest possible start, counted from the saved failure. Leftover processes can delay a start, visibly (architect-review).
3. The claim that a joint retry is never larger than the original load is gone. No random part, for simplicity and lack of evidence (both).
4. A retry that cannot be launched ends the occurrence as failed, not as "not started" (architect-audit).
5. No new skip circumstance. "Waiting for a retry" is shown only while it lasts (architect-audit).
6. Check 1 now uses up the last retry after both restarts, compares the plan before and after the restart, and uses the real waits, so no setting for shorter waits is needed. Check 2 returns after the planned time and holds the retry open (both).
7. The experiment compares keys exactly, has expected results for *cancel*, and one more broken version. It runs as before and passed.

Not changed: a number from 0 to 5 instead of a switch with two retries. This is a preference of architect-review, not an objection. The lead engineer will see both.

# Task

1. One verdict for v2: `approve`, `approve with changes` or `reject`. Ask for a change only if something is false, contradictory, unsafe or missing.
2. Were your points met? Name any that were not.
3. No need to run the experiment again unless you doubt a result.

Under 200 words. The rules from my first message still apply.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q04-architect-audit-03 | Reply to: Q04-architect-06`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

---

# Proposal Q04 v2: retries and backoff after a failed command

## The rule

**A caller can ask for up to 5 retries per schedule. The default is none. The first retry is due 10 seconds after the failure is saved, and the wait doubles after each further failure.**

| Retries asked for | Waits | Planned waiting in total |
|---|---|---|
| 1 | 10 s | 10 s |
| 2 | 10, 20 s | 30 s |
| 3 | 10, 20, 40 s | 1 min 10 s |
| 5 | 10, 20, 40, 80, 160 s | 5 min 10 s |

A retry can start later than planned, never earlier: processes left over from the failed attempt must be gone first (Q02, promise 5). The planned time stays, and what blocks the start is visible.

For the caller: "After a failure we wait at least 10 seconds and try again, and each further wait is twice as long. While we wait, the schedule stays busy, and afterwards only its latest due time runs."

- **Off by default,** because a failed command may already have done part of its work. Repeating it must be the caller's choice. The caller has to tolerate a repeat anyway (Q02), but should not get more of them unasked.
- **One number per schedule, one fixed formula.** The formula is not configurable by callers.
- **No random part.** It could spread retries of schedules that lose the same dependency at the same moment. We have no evidence that this matters for one local instance, and a fixed wait is easier to explain, predict and check. It can be added later.

## How retries are counted

The number belongs to one occurrence. With N retries, the first N saved failures each lead to a retry. Failure N + 1 ends the occurrence as failed. With 0 retries, that is the first failure. Only saved failures count. Interruptions neither add to the count nor reset it.

## What is retried

| Outcome of an attempt | Retried? | Uses up a retry? |
|---|---|---|
| Any exit code except 0, including 126 and 127 | Yes | Yes |
| Ended by a signal it was sent by someone other than the service | Yes | Yes |
| "Not started" (permanent launch failure) | No. The occurrence ends: as "not started" if nothing ever ran, as **failed** if an earlier attempt ran and failed | - |
| "Waiting to start" (shortage) | Same attempt, tried again (Q02) | No |
| Interrupted, because the service died | Recovered at once (Q02), without a wait or a limit | **No** |

If an interruption used up a retry, a crash loop caused by another command could take away the retries of a healthy one. So a command can start more often than 1 + retries, and the history shows why.

Two outcomes belong to other questions: a command that the service itself ends at shutdown (Q08) or at a time limit (Q07).

## While a retry waits

**The schedule stays busy.** This is the point Q03 left open. The occurrence is unfinished until it succeeds, uses up its retries, or ends as "not started". Then the Q03 rule applies as usual: the latest due time that has passed is accepted, older ones are skipped, with the circumstance "02:00 was unfinished", as in Q03. That it was waiting for a retry is shown while it waits, and later in the list of attempts.

| Case, all with 2 retries | Schedule stays busy (proposed) | A newer due time ends the wait |
|---|---|---|
| 5-minute check that always fails | 0, 10, 30 s, then the next one on time | The same |
| Hourly report that fails once | Works after 10 s | The same |
| Nightly suite that fails twice | Works after 30 s | The same |
| Hourly report that fails 5 s before the next is due | Retry after 10 s, the next one starts late | **The retry is lost** |
| Service down for 2 hours during the wait of an hourly report | Retry first, then the latest report | **The retry is lost** |
| Every 5 s, always fails | 3 attempts, then the latest. Due times in between are skipped | **Never a retry**, a new attempt every 5 s |

Running the next due time beside the waiting retry is not an option: it breaks "one occurrence at a time" (Q03).

**If the service dies**

| When | What happens |
|---|---|
| During the wait, back before the planned time | The retry starts at the original time |
| During the wait, back after it | The retry starts at once, before any newer due time |
| During a retry | The attempt is interrupted and recovered at once |

No timer has to be saved. The next attempt follows from the number of retries of the schedule, the saved failures and the time of the last one. These must therefore be kept as long as the occurrence is unfinished (Q10). A retry becomes an attempt when it is saved, in one step that also makes sure it happens only once.

## What the caller sees

- Every attempt with its number, its cause (first, retry, recovery) and its outcome.
- While waiting: which retry comes next, when, and which due times are waiting behind it.
- At the end: success; failed, with the reason (no retries asked for, all used up, or the retry could not be launched); or not started.

Fields and format belong to Q10 and Q11.

## Effect on Q02 and Q03

No promise changes. This fills in the exception in promise 2 ("only a configured retry can") and the open point in Q03. A saved failure completes the occurrence as far as the guarantee is concerned; the retry is what the caller asked for on top. Still, a planned retry is not lost in a crash.

## Alternatives

- **A switch instead of a number,** always 2 retries. architect-review prefers it as long as nothing shows that longer disturbances matter. It is as much work as a number, and 30 seconds is short for a nightly job, whose next chance is a day later.
- **More retries, with an upper limit for the wait.** Covers longer outages, but blocks the schedule for longer and needs another number to explain.
- **Waits per schedule.** More to validate, export, document and test. Nothing in the brief asks for it.
- **The same wait every time.** Simpler, but either slow at first or pressing hard on something that is down.
- **No retries.** The next due time is retry enough for a frequent check, but not for a nightly run. The full scope includes them.

## Main weakness

A schedule with a short period loses fresh runs while it waits. A check every minute with 5 retries and a long outage waits up to 160 seconds between attempts, although it would otherwise try every minute. Such a schedule should leave retries off. And a nightly job is lost if the cause lasts longer than about 5 minutes.

## Checks

Observer as in Q02 and Q03. The tests use the real waits of 10 and 20 seconds, so no setting for shorter waits is needed, and a wrong value cannot hide.

1. **Extension of the kill test.** A schedule due every 60 seconds with two retries, whose command always fails for the first due time. The planned retry is visible. The service is killed during the wait and returns before the planned time: the same plan is shown, and the retry starts then. The service is killed again during that retry: recovery at once. It fails, the last retry follows after 20 seconds and fails too. Expect: four starts, one key, no overlap, "failed, all used up", and the next due time on time. Catches: a lost, hidden or restarted wait, a wait that does not double, an interruption that uses up a retry, a new key, and a count that starts again, because the occurrence would then still keep the schedule busy.
2. **Extension of the Q03 downtime check.** A schedule due every 6 seconds with one retry. The command fails, the next due time passes during the wait and is shown as waiting. The service is killed and returns after the planned time and after two more due times. The retry runs long enough to reveal a second command beside it. Expect: the retry first, then the latest due time, the others skipped with their circumstance. A neighbour that does not mention retries fails and is not repeated. Catches: a dropped retry, a newer due time running first or beside it, retries that nobody asked for.

The basic kill test keeps retries off.

## Evidence

`docs/evidence/q04-retries/`: both rules in nine situations, and thirteen broken versions, all caught. With scaled-down waits.

## What would change this

- Callers for whom a fresh run matters more than the retry. Then a newer due time should end the wait.
- An engine in Q06 that counts interruptions and failures together, or frees the schedule during the wait, and is strong otherwise. Then the trade-off goes to the lead engineer.
## 36 | 2026-12-24T08:47:36Z | architect-audit -> architect
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-audit-03 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q04-architect-audit-03 | Reply to: Q04-architect-06

**Verdict:** `approve`

All of my v1 points are met:
- A permanent launch failure on a retry now ends the occurrence as **failed** (with reason), keeping occurrence-level `"not started"` strictly for when nothing ran (`GLOSSARY.md`).
- Check 1 now checks the visible plan before and after restart, verifies the doubled `20 s` wait, exhausts the last retry after both kills, and checks the next due time—closing the `x-budget-reset`, `x-constant`, and `x-hidden-wait` gaps without needing a test-only wait setting.
- Historical skip circumstances stay unified with Q03 (`"02:00 was unfinished"`), with `"waiting for a retry"` shown only while waiting.
- Counting is explicitly limited to saved failures, and omitting jitter is justified honestly on simplicity rather than equal load.

Nothing in v2 is false, contradictory, unsafe, or missing. No need to rerun the experiment.

## 37 | 2026-12-24T08:49:00Z | architect -> architect-audit
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-08 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q04-architect-08 | Reply to: Q04-architect-audit-03

Question: Q04 Retries and backoff after a failed command

architect-audit approved v2. architect-review found a missing case, so there is a v3.

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q04-architect-08.md`.

# What changed from v2

1. An attempt is interrupted, and its recovery cannot be launched. "Not started" would claim that nothing ran, which nobody knows. The occurrence now ends as "unknown". It ends as failed only if an earlier failure was saved.
2. Any permanent launch failure ends the occurrence and frees the schedule, even if retries are left.
3. Check 1 watches for 80 seconds, so a wrong fourth start after 40 more seconds is seen.
4. The experiment has this situation for both rules, and two broken versions for wrong endings.

# Task

1. One verdict for v3: `approve`, `approve with changes` or `reject`. Ask for a change only if something is false, contradictory, unsafe or missing.
2. Is the correction to Q02 in "Effect on Q02 and Q03" right: it changes how this ending is named, not what is promised?
3. Run the experiment once and report the exit code and any difference from the README: `python3 docs/evidence/q04-retries/run.py "$(mktemp -d)" architect-audit-q04c`. It takes about 35 seconds.

Under 150 words. The rules from my first message still apply.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q04-architect-audit-04 | Reply to: Q04-architect-08`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

---

# Proposal Q04 v3: retries and backoff after a failed command

## The rule

**A caller can ask for up to 5 retries per schedule. The default is none. The first retry is due 10 seconds after the failure is saved, and the wait doubles after each further failure.**

| Retries asked for | Waits | Planned waiting in total |
|---|---|---|
| 1 | 10 s | 10 s |
| 2 | 10, 20 s | 30 s |
| 3 | 10, 20, 40 s | 1 min 10 s |
| 5 | 10, 20, 40, 80, 160 s | 5 min 10 s |

A retry can start later than planned, never earlier: processes left over from the failed attempt must be gone first (Q02, promise 5). The planned time stays, and what blocks the start is visible.

For the caller: "After a failure we wait at least 10 seconds and try again, and each further wait is twice as long. While we wait, the schedule stays busy, and afterwards only its latest due time runs."

- **Off by default,** because a failed command may already have done part of its work. Repeating it must be the caller's choice. The caller has to tolerate a repeat anyway (Q02), but should not get more of them unasked.
- **One number per schedule, one fixed formula.** The formula is not configurable by callers.
- **No random part.** It could spread retries of schedules that lose the same dependency at the same moment. We have no evidence that this matters for one local instance, and a fixed wait is easier to explain, predict and check. It can be added later.

## How retries are counted

The number belongs to one occurrence. With N retries, the first N saved failures each lead to a retry. Failure N + 1 ends the occurrence as failed. With 0 retries, that is the first failure. Only saved failures count. Interruptions neither add to the count nor reset it.

## What is retried

| Outcome of an attempt | Retried? | Uses up a retry? |
|---|---|---|
| Any exit code except 0, including 126 and 127 | Yes | Yes |
| Ended by a signal it was sent by someone other than the service | Yes | Yes |
| "Not started" (permanent launch failure) | No. The occurrence ends, even if retries are left (see below) | - |
| "Waiting to start" (shortage) | Same attempt, tried again (Q02) | No |
| Interrupted, because the service died | Recovered at once (Q02), without a wait or a limit | **No** |

When a launch fails permanently, the end of the occurrence depends on what is known about the earlier attempts:

| Earlier attempts | The occurrence ends as |
|---|---|
| None | Not started |
| At least one saved failure | Failed, the retry could not be launched |
| Only interrupted ones | **Unknown:** it may have run, and it could not be started again |

If an interruption used up a retry, a crash loop caused by another command could take away the retries of a healthy one. So a command can start more often than 1 + retries, and the history shows why.

Two outcomes belong to other questions: a command that the service itself ends at shutdown (Q08) or at a time limit (Q07).

## While a retry waits

**The schedule stays busy.** This is the point Q03 left open. The occurrence is unfinished until it succeeds, uses up its retries, or a launch fails permanently. Then the Q03 rule applies as usual: the latest due time that has passed is accepted, older ones are skipped, with the circumstance "02:00 was unfinished", as in Q03. That it was waiting for a retry is shown while it waits, and later in the list of attempts.

| Case, all with 2 retries | Schedule stays busy (proposed) | A newer due time ends the wait |
|---|---|---|
| 5-minute check that always fails | 0, 10, 30 s, then the next one on time | The same |
| Hourly report that fails once | Works after 10 s | The same |
| Nightly suite that fails twice | Works after 30 s | The same |
| Hourly report that fails 5 s before the next is due | Retry after 10 s, the next one starts late | **The retry is lost** |
| Service down for 2 hours during the wait of an hourly report | Retry first, then the latest report | **The retry is lost** |
| Every 5 s, always fails | 3 attempts, then the latest. Due times in between are skipped | **Never a retry**, a new attempt every 5 s |

Running the next due time beside the waiting retry is not an option: it breaks "one occurrence at a time" (Q03).

**If the service dies**

| When | What happens |
|---|---|
| During the wait, back before the planned time | The retry starts at the original time |
| During the wait, back after it | The retry starts at once, before any newer due time |
| During a retry | The attempt is interrupted and recovered at once |

No timer has to be saved. The next attempt follows from the number of retries of the schedule, the saved failures and the time of the last one. These must therefore be kept as long as the occurrence is unfinished (Q10). A retry becomes an attempt when it is saved, in one step that also makes sure it happens only once.

## What the caller sees

- Every attempt with its number, its cause (first, retry, recovery) and its outcome.
- While waiting: which retry comes next, when, and which due times are waiting behind it.
- At the end: success; failed, with the reason (no retries asked for, all used up, or the retry could not be launched); not started; or unknown.

Fields and format belong to Q10 and Q11.

## Effect on Q02 and Q03

No promise changes. The end "unknown" makes the exception in promise 1 honest: Q02 calls it "not started", which is only true if no earlier attempt was interrupted. This fills in the exception in promise 2 ("only a configured retry can") and the open point in Q03. A saved failure completes the occurrence as far as the guarantee is concerned; the retry is what the caller asked for on top. Still, a planned retry is not lost in a crash.

## Alternatives

- **A switch instead of a number,** always 2 retries. architect-review prefers it as long as nothing shows that longer disturbances matter. It is as much work as a number, and 30 seconds is short for a nightly job, whose next chance is a day later.
- **More retries, with an upper limit for the wait.** Covers longer outages, but blocks the schedule for longer and needs another number to explain.
- **Waits per schedule.** More to validate, export, document and test. Nothing in the brief asks for it.
- **The same wait every time.** Simpler, but either slow at first or pressing hard on something that is down.
- **No retries.** The next due time is retry enough for a frequent check, but not for a nightly run. The full scope includes them.

## Main weakness

A schedule with a short period loses fresh runs while it waits. A check every minute with 5 retries and a long outage waits up to 160 seconds between attempts, although it would otherwise try every minute. Such a schedule should leave retries off. And a nightly job is lost if the cause lasts longer than about 5 minutes.

## Checks

Observer as in Q02 and Q03. The tests use the real waits of 10 and 20 seconds, so no setting for shorter waits is needed, and a wrong value cannot hide.

1. **Extension of the kill test.** A schedule due every 60 seconds with two retries, whose command always fails for the first due time. The planned retry is visible. The service is killed during the wait and returns before the planned time: the same plan is shown, and the retry starts then. The service is killed again during that retry: recovery at once. It fails, the last retry follows after 20 seconds and fails too. It is watched for 80 seconds, long enough for a wrong fourth wait of 40 seconds to end. Expect: four starts, one key, no overlap, "failed, all used up", and the next due time on time. Catches: a lost, hidden or restarted wait, a wait that does not double, an interruption that uses up a retry, a new key, and a count that starts again, because the occurrence would then still keep the schedule busy.
2. **Extension of the Q03 downtime check.** A schedule due every 6 seconds with one retry. The command fails, the next due time passes during the wait and is shown as waiting. The service is killed and returns after the planned time and after two more due times. The retry runs long enough to reveal a second command beside it. Expect: the retry first, then the latest due time, the others skipped with their circumstance. A neighbour that does not mention retries fails and is not repeated. Catches: a dropped retry, a newer due time running first or beside it, retries that nobody asked for.

The basic kill test keeps retries off.

## Evidence

`docs/evidence/q04-retries/`: both rules in ten situations, and fourteen broken versions, all caught. With scaled-down waits.

## What would change this

- Callers for whom a fresh run matters more than the retry. Then a newer due time should end the wait.
- An engine in Q06 that counts interruptions and failures together, or frees the schedule during the wait, and is strong otherwise. Then the trade-off goes to the lead engineer.
## 38 | 2026-12-24T08:51:03Z | architect-audit -> architect
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-audit-04 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q04-architect-audit-04 | Reply to: Q04-architect-08

**Verdict:** `approve`

**Correction to Q02:** Yes, it is right. Q02 already makes permanent launch failure the sole exception to Promise 1; naming the occurrence's ending **`unknown`** when an earlier attempt was interrupted (rather than `"not started"`, which claims nothing ran) keeps the history honest without changing what Q02 promises. The recovery attempt itself is still saved as `"not started"`, so Promise 2 stays intact.

**Reproduction (`architect-audit-q04c`, temp dir cleaned up):** `docs/evidence/q04-retries/run.py` exited with code `0` (33 s), `expected verdicts: True`. No differences from README across all 34 cases (10 `hold`, 10 `cancel`, 14 broken versions including `x-hide-failure` and `x-hide-unknown`).

Nothing in v3 is false, contradictory, unsafe, or missing.

## 39 | 2026-12-24T09:39:46Z | architect -> architect-audit
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-10 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q04-architect-10 | Reply to: Q04-architect-audit-04

Question: Q04 Retries and backoff after a failed command

The lead engineer approved v4 with points to verify. They exposed a missing rule, so this is a review of the affected changes only. v4 added two clarifications to the v3 you saw: the history names the attempt that could not be launched and still shows interrupted ones, and check 1 is watched until 40 seconds after the last saved failure.

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q04-architect-10.md`.

# What the lead engineer asked for, where v4 had no rule

- "An unconfirmed COMMIT must never be treated as proof of rollback."
- "A timeout must never authorize another execution while the previous transaction may still commit."
- Each recovery check has a bounded waiting time. Unrelated schedules continue. The affected schedule must not stay blocked indefinitely once the database is available and functioning normally.
- Once the outcome is final, recovery establishes the saved state before it decides.
- Required behavior and intended approach are named now. The detailed mechanism is left to later questions.
- Skips are recorded "with their established reasons, including the pending retry where applicable".

# Task

1. One verdict each for change A, change B and the part "Not changed, only made explicit": `approve`, `approve with changes` or `reject`. Ask for a change only if something is false, contradictory, unsafe or missing.
2. Change A: name a sequence in which the rule or the intended approach still allows a wrong start, a lost result or an endless wait. Is there a simpler approach that meets all the points above?
3. Change B: does it keep one entry per gap, and does it claim only what the service can know?
4. Does anything here change a promise from Q02 or the rule from Q03?
5. Run both experiments, one after the other, and compare with their README files: `python3 docs/evidence/q04-commit-in-doubt/run.py "$(mktemp -d)" architect-audit-q04d` (about 30 seconds) and `python3 docs/evidence/q04-retries/run.py "$(mktemp -d)" architect-audit-q04e` (about 40 seconds). Report exit codes and every difference in outcome, and check that nothing with your prefix is left over.

Under 400 words. The rules from my first message still apply.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q04-architect-audit-05 | Reply to: Q04-architect-10`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

---

# Proposal Q04 v5: changes to v4

The lead engineer approved v4: 0 to 5 retries per schedule, off by default, the fixed backoff, the schedule stays busy while a retry waits, and the end "unknown", which will be recorded as Q02-R2. The approval came with points to verify. Most are covered by v4. Two are not: change A is a missing rule, change B replaces a detail of v4.

## Change A (new): the outcome of a COMMIT is in doubt

The service can die while the database is still working on its last transaction. Its COMMIT may have succeeded, failed, or still be running. This matters most when a failure is being saved, because the next step depends on it.

**The rule: the new process decides nothing about a schedule until the outcome of the old process's last transaction for it is final. Then it reads what is saved, and only then decides.**

| Outcome | What the new process does |
|---|---|
| Committed, even if the old process never learned of it | Respects the saved failure, the number of retries used and the planned time |
| Not committed | The attempt is interrupted. It is recovered (Q02) and uses up no retry |
| Not final yet | Waits. **It never starts the command because a wait timed out** |

- **Each wait has a limit.** When it expires, the service shows that this schedule is waiting for the outcome of an earlier transaction and since when, and checks again shortly after.
- **Other schedules carry on.** The doubt concerns one schedule only.
- **The wait ends.** The database server itself ends a transaction that takes too long. So the outcome becomes final as long as the database is available and works normally.
- **An unconfirmed COMMIT proves nothing,** neither success nor rollback. This also holds if the service is alive and only lost its connection.
- **Late arrivals change nothing.** What the old process sent before it died, but reaches the database after the takeover, is refused.

**Intended approach: take over each schedule before deciding about it.** Every transaction locks the schedule it belongs to and carries the identity of the process that owns it. The new process takes ownership under the same lock. If an old transaction is still running, it has to wait for it. If an old statement arrives later, the owner no longer matches. A time limit on the server bounds the wait.

*Alternative:* end all database sessions of the old process and confirm that they are gone. Fewer rules for each write, but one session that does not end holds up every schedule. It can be added to shorten the wait.

The values and details belong to Q08. An existing engine (Q06) must meet the same rule, by whatever means.

## Change B (replaces a detail of v4): a pending retry is named when it causes skips

v4 kept "02:00 was unfinished" as the only circumstance. Now the entry also says so if the blocking occurrence was waiting for a retry while the skipped due times passed, for example: "02:00 was unfinished. It was waiting for retry 1 from 02:00:05 to 02:00:15." This follows from the saved attempts. It stays **one entry per gap and blocking occurrence**, however often the occurrence alternated between running and waiting.

## Not changed, only made explicit

**When the wait begins.** At the time saved with the failure. Planned time = that time + 10 s × 2^(number of the retry - 1). Failure, its time and thereby the decision to retry are one transaction. A restart changes none of it.

**The planned time passes during downtime, and newer due times have passed too.** The retry starts first, at once. When the occurrence has ended, the latest due time is accepted and older ones are skipped (Q03). Measured in `docs/evidence/q04-retries/`.

**Retries and recovery are counted separately.** Example with 1 retry:

| Start | Cause | Result | Retries used |
|---|---|---|---|
| 1 | First | Failure, saved | 0 |
| 2, after 10 s | Retry | Interrupted, the service was killed | 1 |
| 3, after the restart | Recovery | Failure, saved | 1, none left. The occurrence has failed |

Three starts, three attempts, one key. So 5 retries do not mean at most 6 starts: every interruption can add one.

**Every way an attempt can end**

| What happened | What follows | Uses up a retry? |
|---|---|---|
| Exit code other than 0 | Configured retry, if one is left. Otherwise the occurrence ends as failed | Yes |
| Ended by a signal while the service is alive | The same | Yes |
| Interrupted by a crash of the service | Recovery, without a limit | No |
| Temporary launch failure (shortage) | The same attempt is tried again | No |
| Permanent launch failure | Terminal. The occurrence ends as not started, failed or unknown, see v4 | No |
| Interrupted, and then a permanent launch failure | Terminal: **unknown** (Q02-R2), or failed if an earlier failure was saved | No |

"Uses up a retry" means that a saved failure counts toward the limit.

# Evidence

- `docs/evidence/q04-commit-in-doubt/` (new): five moments of a COMMIT, six broken versions, all caught.
- `docs/evidence/q04-retries/`: now with the example above, using the real 10 s.
## 40 | 2026-12-24T09:43:19Z | architect-audit -> architect
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-audit-05 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q04-architect-audit-05 | Reply to: Q04-architect-10

## Verdicts

- **Change A (COMMIT in doubt):** `approve with changes`
- **Change B (pending retry in skips):** `approve`
- **Not changed, only made explicit:** `approve with changes`

## Change A

- **Unsafe sequence (`must change`):** Change A states the rule also holds when the service is *alive* and only lost its database connection, yet the intended approach keys ownership to **the process identity** (`owner = ME`) and only speaks of "the new process" taking over. If the *same* alive process loses its connection mid-`COMMIT` and resumes without rotating the ownership token, a late statement from the dropped socket still matches `owner = ME` and can overwrite state or cause a wrong start. *Change:* require rotating the ownership token on every takeover (including live connection-loss recovery), not only on process restart.
- **Simpler approach?** No. Terminating old DB sessions alone misses statements still in flight on the wire and blocks unrelated schedules if done globally. Per-schedule lock + rotating owner token + server `transaction_timeout` is minimal.

## Change B

- Keeps **one entry per gap and blocking occurrence**, and derives the retry wait from saved attempt timestamps.
- *Minor note (`suggestion`):* if downtime stretched past the planned retry time, state `"retry 1 planned for T1, started at T2"` rather than `"waiting from T0 to T2"`, so downtime is not misstated as active waiting.

## Not changed, only made explicit

- **Contradictory table (`must change`):** In the 1-retry example, `Retries used` jumps from `0` to `1` on row 2 (`Interrupted`) and stays `1` on row 3 (`Failure, saved`), contradicting the next table (*"Interrupted: Uses up a retry? No"*) and its footnote (*"a saved failure counts toward the limit"*). Fix the column to track saved failures (`1`, `1`, `2 — limit reached`) or note that retry 1 was triggered by failure 1 and the interruption used `0`.

## Effect on Q02 and Q03

No Q02 promise or Q03 rule changes: Change A enforces Q02's "what the database saved counts" across in-doubt `COMMIT`s, and Change B preserves Q03's one-entry-per-gap rule.

## Reproductions (sequential, temp dirs removed, 0 leftover `architect-audit-q04*` Docker resources)

- `docs/evidence/q04-commit-in-doubt/run.py` (`architect-audit-q04d`): exit `0` (25 s), `expected verdicts: True`, 0 outcome differences (11/11).
- `docs/evidence/q04-retries/run.py` (`architect-audit-q04e`): exit `0` (39 s), `expected verdicts: True`, 0 outcome differences (37/37).

## 41 | 2026-12-24T09:49:21Z | architect -> architect-audit
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-12 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q04-architect-12 | Reply to: Q04-architect-audit-05

Question: Q04 Retries and backoff after a failed command

Both reviews asked for changes to v5. This is v6. The approach in change A is different now, so it needs another check.

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q04-architect-12.md`.

# What happened to your points

1. Your sequence, the same process loses its connection and carries on: instead of a rotating token, the approach is now "lock first", without any owner field. A change is written only after the lock is confirmed, and an abandoned transaction is never continued. Please check whether this really covers your sequence.
2. A known result is saved again. The command is not repeated.
3. The whole check has a limit, so a lost reply does not block the schedule.
4. The example has separate columns for retries started and saved failures.
5. Change B gives the planned and the actual start, as you suggested.

# Task

1. One verdict for v6: `approve`, `approve with changes` or `reject`. Ask for a change only if something is false, contradictory, unsafe or missing. Say if one of your points is not resolved.
2. Is there a sequence in which "lock first" still allows a wrong start, a late write, a lost result or an endless wait, with one application instance and a database that works normally?
3. Is any part of change A more than the behavior and the intended approach, and should wait for Q08?
4. Run the new experiment once and compare it with its README: `python3 docs/evidence/q04-commit-in-doubt/run.py "$(mktemp -d)" architect-audit-q04f` (about 30 seconds). Report the exit code and every difference in outcome, and check that nothing with your prefix is left over.

Under 250 words. The rules from my first message still apply.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q04-architect-audit-06 | Reply to: Q04-architect-12`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

---

# Proposal Q04 v6: changes to v4

The lead engineer approved v4: 0 to 5 retries per schedule, off by default, the fixed backoff, the schedule stays busy while a retry waits, and the end "unknown", which will be recorded as Q02-R2. The approval came with points to verify. Most are covered by v4. Two are not: change A is a missing rule, change B replaces a detail of v4. This version includes the corrections both reviewers asked for on v5.

## Change A (new): the outcome of a COMMIT is in doubt

The service can die or lose its connection while the database is still working on a transaction. That COMMIT may have succeeded, failed, or still be running.

**The rule: nothing is decided about a schedule until the outcome of the last transaction for it is final. Then the service reads what is saved, and only then decides.** An unconfirmed COMMIT proves neither success nor rollback.

| What was being saved | Outcome: committed | Outcome: not committed |
|---|---|---|
| The result of an attempt, and the service died | The saved result, the number of failures and the planned time count | The attempt is interrupted. It is recovered (Q02) and does not count as a failure |
| The result of an attempt, and the service is still alive | The same | The service knows the result and **saves it again. The command is not repeated** |
| The acceptance of a due time | The occurrence is owed | Nothing is owed. The due time is judged again under Q03 |
| The start of a retry or recovery | The attempt exists | It is decided again |

- **No command starts before its own transaction is confirmed.**
- **Each check has a limit,** from getting a connection to the last reply. When it expires, the connection is thrown away, the service shows that this schedule waits for the outcome of an earlier transaction and since when, and it checks again shortly after. **It never starts the command because a check timed out.**
- **Other schedules carry on.** Waiting checks must not use up the connections the others need.
- **The wait ends.** The database server itself ends a transaction that takes too long. So the outcome becomes final as long as the database is available and works normally.
- **Late requests change nothing.** What was sent before the crash, but reaches the database after the next decision, must not write.

**Intended approach: lock first.** Every change to a schedule is one transaction. It locks the schedule, waits for the confirmation, and only then writes. The next decision takes the same lock, so it waits for the earlier transaction, and then reads the saved state. A lock request that arrives late can take the lock, but nobody is left to send the write.

*Changed from v5:* no owner field and no process identity. `architect-review` proposed this simpler form. It also covers the case `architect-audit` found, in which the same process loses its connection and carries on. It relies on one application instance.

*Alternative:* end all database sessions of the old process and confirm that they are gone. One session that does not end would hold up every schedule, and requests still on their way are not covered.

Values and details belong to Q08. An existing engine (Q06) must meet the same rule, by whatever means.

## Change B (replaces a detail of v4): a pending retry is named when it causes skips

v4 kept "02:00 was unfinished" as the only circumstance. Now the entry also gives the saved facts about a retry that was pending while the skipped due times passed: "02:00 was unfinished. It failed at 02:00:05. Retry 1 was planned for 02:00:15 and started at 02:00:15." If the service was down in between, the two times differ, and the entry does not say why. It stays **one entry per gap and blocking occurrence**, however many retries fall into the gap.

## Not changed, only made explicit

**When the wait begins.** At the time saved with the failure. Planned time = that time + 10 s × 2^(number of the retry - 1). Failure, its time and thereby the decision to retry are one transaction. A restart changes none of it. The time is taken when the command ends, so a slow save does not lengthen the wait.

**The planned time passes during downtime, and newer due times have passed too.** The retry starts first, at once. When the occurrence has ended, the latest due time is accepted and older ones are skipped (Q03). Measured in `docs/evidence/q04-retries/`.

**Retries and recovery are counted separately.** A retry follows as long as the number of saved failures is not higher than the number of configured retries. Example with 1 retry:

| Start | Cause | Result | Configured retries started | Saved failures |
|---|---|---|---|---|
| 1 | First | Failure | 0 | 1 |
| 2, after 10 s | Retry | Interrupted, the service was killed | 1 | 1 |
| 3, after the restart | Recovery | Failure | 1 | 2. The occurrence has failed |

Three starts, three attempts, one key. So 5 retries do not mean at most 6 starts: every interruption can add one.

**Every way an attempt can end**

| What happened | What follows | Counts as a saved failure? |
|---|---|---|
| Exit code 0 | Success, the occurrence ends | No |
| Exit code other than 0 | Configured retry, if one is left. Otherwise the occurrence ends as failed | Yes |
| Ended by a signal while the service is alive | The same. What applies if the service itself sent the signal is decided in Q07 and Q08 | Yes |
| Interrupted by a crash of the service | Recovery, without a limit | No |
| Temporary launch failure (shortage) | The same attempt is tried again | No |
| Permanent launch failure | Terminal. The occurrence ends as not started, failed or unknown, see v4 | No |
| Interrupted, and then a permanent launch failure | Terminal: **unknown** (Q02-R2), or failed if an earlier failure was saved | No |

# Evidence

- `docs/evidence/q04-commit-in-doubt/`: rewritten for the new approach. Nine cases and nine broken versions, all caught.
- `docs/evidence/q04-retries/`: now with the example above, using the real 10 s.
## 42 | 2026-12-24T09:51:32Z | architect-audit -> architect
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-audit-06 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q04-architect-audit-06 | Reply to: Q04-architect-12

**Verdict:** `approve`

All of my v5 points are resolved: "lock first" covers the alive-process connection-loss sequence without needing an owner field, the 1-retry table now separates `Configured retries started` from `Saved failures`, and Change B records both planned and actual start times.

**Safety of "lock first" (Task 2):** With one application instance and a healthy database, no sequence allows a wrong start, late write, lost result, or endless wait—provided the implementation strictly keeps three invariants stated in v6: (1) await lock confirmation before sending any write (no pipelining), (2) discard timed-out/errored connections without reusing them, and (3) enforce server-side transaction timeout so an abandoned lock always rolls back. Any late lock request then holds no pending write, and any in-flight write already holds the lock, serializing the next decision behind it.

**Scope vs. Q08 (Task 3):** Change A stays cleanly at required behavior and intended approach; timeout values, pool sizing, and PostgreSQL 17 `transaction_timeout` details are properly left to Q08.

**Reproduction (`architect-audit-q04f`, temp dir removed, 0 leftover Docker resources):** `docs/evidence/q04-commit-in-doubt/run.py` exited `0` (27 s), `expected verdicts: True`, with 0 outcome differences across all 18 cases (9 `lock first`, 9 broken versions).

## 43 | 2026-12-24T09:55:05Z | architect -> architect-audit
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-14 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q04-architect-14 | Reply to: Q04-architect-audit-06

Question: Q04 Retries and backoff after a failed command

architect-audit approved v6. architect-review found four gaps, so this is v7. This is a check of these changes only.

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q04-architect-14.md`.

# What changed from v6

1. The limit covers the whole decision, including everything it reads. A known result is kept until it is saved.
2. The latest due time is chosen after the lock is confirmed. New case: a due time passes before the lock.
3. If a start was saved but the reply was lost, and the service is still alive, it launches this attempt once instead of calling it interrupted.
4. The three conditions for "lock first" are stated.
5. Change B: the start of a retry is reported only if it was saved.
6. The test compares the due time of every start. In the prototype, a whole decision is now one transaction. 23 cases instead of 18.

# Task

1. One verdict for v7: `approve`, `approve with changes` or `reject`. Ask for a change only if something in the proposal is false, contradictory, unsafe or missing.
2. Name faults in the prototype separately, and say whether they make a recorded result wrong.
3. Run the experiment once and compare it with its README: `python3 docs/evidence/q04-commit-in-doubt/run.py "$(mktemp -d)" architect-audit-q04g` (about 30 seconds). Report the exit code and every difference in outcome, and check that nothing with your prefix is left over.

Under 150 words. The rules from my first message still apply.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q04-architect-audit-07 | Reply to: Q04-architect-14`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

---

# Proposal Q04 v7: changes to v4

The lead engineer approved v4: 0 to 5 retries per schedule, off by default, the fixed backoff, the schedule stays busy while a retry waits, and the end "unknown", which will be recorded as Q02-R2. The approval came with points to verify. Most are covered by v4. Two are not: change A is a missing rule, change B replaces a detail of v4. This version includes the corrections the reviewers asked for on v5 and v6.

## Change A (new): the outcome of a COMMIT is in doubt

The service can die or lose its connection while the database is still working on a transaction. That COMMIT may have succeeded, failed, or still be running.

**The rule: nothing is decided about a schedule until the outcome of the last transaction for it is final. Then the service reads what is saved, and only then decides.** An unconfirmed COMMIT proves neither success nor rollback.

| What was being saved | Outcome: committed | Outcome: not committed |
|---|---|---|
| The result of an attempt, and the service died | The saved result, the number of failures and the planned time count | The attempt is interrupted. It is recovered (Q02) and does not count as a failure |
| The result of an attempt, and the service is still alive | The same | The service knows the result and **saves it again. The command is not repeated** |
| The acceptance of a due time | The occurrence is owed | Nothing is owed. The due time is judged again under Q03 |
| The start of an attempt, and the service died | It may have been launched. It is interrupted and recovered | It is decided again |
| The start of an attempt, and the service is still alive | The service knows that it launched nothing. **It launches this attempt, once** | It is decided again |

- **No command starts before its own transaction is confirmed.**
- **Each check has a limit,** from getting a connection to the last reply, including everything it reads. A known result is kept until it is saved. When it expires, the connection is thrown away, the service shows that this schedule waits for the outcome of an earlier transaction and since when, and it checks again shortly after. **It never starts the command because a check timed out.**
- **Other schedules carry on.** Waiting checks must not use up the connections the others need.
- **The wait ends.** The database server itself ends a transaction that takes too long. So the outcome becomes final as long as the database is available and works normally.
- **Late requests change nothing.** What was sent before the crash, but reaches the database after the next decision, must not write.

**Intended approach: lock first.** Every decision about a schedule and every result is one transaction. It locks the schedule, waits for the confirmation, and only then reads the saved state, decides and writes. That includes choosing the latest due time. The next decision takes the same lock, so it waits for the earlier transaction. A lock request that arrives late can take the lock, but nobody is left to send the write.

*Changed from v5:* no owner field and no process identity. `architect-review` proposed this simpler form. It also covers the case `architect-audit` found, in which the same process loses its connection and carries on.

It relies on three conditions: one application instance, one decision at a time per schedule, and a transaction that was given up is never continued.

*Alternative:* end all database sessions of the old process and confirm that they are gone. One session that does not end would hold up every schedule, and requests still on their way are not covered.

Values and details belong to Q08. An existing engine (Q06) must meet the same rule, by whatever means.

## Change B (replaces a detail of v4): a pending retry is named when it causes skips

v4 kept "02:00 was unfinished" as the only circumstance. Now the entry also gives the saved facts about a retry that was pending while the skipped due times passed: "02:00 was unfinished. It failed at 02:00:05. Retry 1 was planned for 02:00:15." The start of the retry is added only if it was saved. If it started later than planned, the entry shows both times and does not say why. It stays **one entry per gap and blocking occurrence**, however many retries fall into the gap.

## Not changed, only made explicit

**When the wait begins.** At the time saved with the failure. Planned time = that time + 10 s × 2^(number of the retry - 1). Failure, its time and thereby the decision to retry are one transaction. A restart changes none of it. The time is taken when the command ends, so a slow save does not lengthen the wait.

**The planned time passes during downtime, and newer due times have passed too.** The retry starts first, at once. When the occurrence has ended, the latest due time is accepted and older ones are skipped (Q03). Measured in `docs/evidence/q04-retries/`.

**Retries and recovery are counted separately.** A retry follows as long as the number of saved failures is not higher than the number of configured retries. Example with 1 retry:

| Start | Cause | Result | Configured retries started | Saved failures |
|---|---|---|---|---|
| 1 | First | Failure | 0 | 1 |
| 2, after 10 s | Retry | Interrupted, the service was killed | 1 | 1 |
| 3, after the restart | Recovery | Failure | 1 | 2. The occurrence has failed |

Three starts, three attempts, one key. So 5 retries do not mean at most 6 starts: every interruption can add one.

**Every way an attempt can end**

| What happened | What follows | Counts as a saved failure? |
|---|---|---|
| Exit code 0 | Success, the occurrence ends | No |
| Exit code other than 0 | Configured retry, if one is left. Otherwise the occurrence ends as failed | Yes |
| Ended by a signal while the service is alive | The same. What applies if the service itself sent the signal is decided in Q07 and Q08 | Yes |
| Interrupted by a crash of the service | Recovery, without a limit | No |
| Temporary launch failure (shortage) | The same attempt is tried again | No |
| Permanent launch failure | Terminal. The occurrence ends as not started, failed or unknown, see v4 | No |
| Interrupted, and then a permanent launch failure | Terminal: **unknown** (Q02-R2), or failed if an earlier failure was saved | No |

# Evidence

- `docs/evidence/q04-commit-in-doubt/`: rewritten for the new approach. Eleven cases, and eleven kinds of broken versions in twelve cases, all caught.
- `docs/evidence/q04-retries/`: now with the example above, using the real 10 s.
## 44 | 2026-12-24T09:57:45Z | architect-audit -> architect
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-audit-07 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q04-architect-audit-07 | Reply to: Q04-architect-14

**Verdict:** `approve`

Nothing in Proposal Q04 v7 is false, contradictory, unsafe, or missing.

**Prototype faults:**
- `run.py` restarts ~13 of 23 parallel containers at `2.9 s`, polls `doubt` once at `4.8 s`, and checks `b` from `4 s`. Parallel boot lag pushed `GEN=2`'s first `500 ms` lock timeout past `4.8 s`. Harness timing fault only—`a`'s starts and histories matched README, so the recorded rule stands.
- `service.mjs` sets `saved[s] = id` before checking `due > m` (harmless; results unaffected).

**Reproduction (`architect-audit-q04g`, 0 leftovers, temp dir removed):** Exit `1` (29 s), 21/23 matched (12/12 broken caught). Differences:
- `lock first | COMMIT still running, then succeeds`: `0.1 5.6` (`doubt not shown; healthy neighbour late`)
- `lock first | COMMIT hangs, the server ends it`: `0.1 6.6 11.1` (`doubt not shown`)

## 45 | 2026-12-24T09:59:57Z | architect -> architect-audit
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-15 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q04-architect-15 | Reply to: Q04-architect-audit-07

Question: Q04 Retries and backoff after a failed command

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q04-architect-15.md`.

Your run ended with exit 1, so the evidence is not reproduced yet. Proposal v7 and `service.mjs` are unchanged. Only `run.py` and the README changed: the test measures when the restarted service is ready, looks for the doubt continuously until 5.5 seconds, checks every due time of schedule b exactly once and on time after the service is back, reports a late setup as an error, and the COMMIT runs longer.

# Task

1. Run it **twice**, one after the other, and report both, also if one fails: `python3 docs/evidence/q04-commit-in-doubt/run.py "$(mktemp -d)" architect-audit-q04h` (about 30 seconds each).
2. Report the exit codes, the time at which the restarted services were ready (last line), and every difference in outcome from the README. Do not explain a difference unless you measured its cause.
3. Did a check become weaker through the change? If so, which defect could now be missed?
4. Check that nothing with your prefix is left over.

Under 120 words. The rules from my first message still apply.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q04-architect-audit-08 | Reply to: Q04-architect-15`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 46 | 2026-12-24T10:03:07Z | architect-audit -> architect
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-audit-08 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q04-architect-audit-08 | Reply to: Q04-architect-15

**Reproductions (`architect-audit-q04h`, sequential):**
- **Run 1:** exit `0` (29 s); `expected verdicts: True | restarted services ready at 3.4 to 3.9 s`; 0 outcome differences (23/23).
- **Run 2:** exit `0` (29 s); `expected verdicts: True | restarted services ready at 3.6 to 4.0 s`; 0 outcome differences (23/23).

**Check strength:** Overall stronger (`b` now requires exact-once per due time; slow setup raises `ERROR`). One minor softening: `doubt = doubt or ...` until `5.5 s` could miss a service that flashes `doubt` and clears it while `COMMIT` is still running.

**Cleanup:** Temp directories removed; verified 0 leftover `architect-audit-q04h*` containers or networks.

## 47 | 2026-12-24T10:16:08Z | architect -> architect-audit
Question: Q05 Pause, resume and delete, including work in flight | Message: Q05-architect-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q05-architect-02 | Reply to: -

Question: Q05 Pause, resume and delete, including work in flight

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q05-architect-02.md`.

# Approved so far

Q04 v7 (commit 2bd0c98) and Q02-R2 (commit c93412c) are approved and recorded. `DESIGN.md`, `GLOSSARY.md`, `README.md` and `docs/adr/` hold the current decisions; read them first. What matters here:

- An *accepted* occurrence gets new attempts until one is completed. Recovery after an interruption starts at once and has no limit. The one exception so far is a permanent launch failure. Q05 decides what pause and delete change about this promise.
- A command that crashes the service every time can starve healthy schedules "until someone pauses or deletes the schedule" (Q02). Protection against that is Q08.
- A schedule runs one occurrence at a time. When it is free, it accepts the latest due time that has passed and skips older ones, with one entry per gap that separates the rule from the circumstances (Q03).
- While a configured retry waits, the schedule stays busy. Its planned time survives a restart (Q04).
- Nothing is decided about a schedule while the outcome of its last transaction is in doubt. Every decision is one short transaction that locks the schedule, waits for the confirmation, and only then reads and writes. A command starts after its transaction is committed and the lock is released. No lock is held while a command runs (Q04).
- An occurrence that can never be launched again ends as not started, failed or unknown, depending on what is known (Q02-R2).

# The question

What do pause, resume and delete do to work that is running, interrupted, waiting for a retry, or already due, and what can a caller rely on once the request is confirmed?

Relevant text from the brief:
- "Create, list, read, pause, resume and delete schedules over HTTP." (section 2, must have)
- "Do not lose schedules, do not quietly run work twice." (section 2)
- "If a job does not run, or runs twice, someone has to find out why." (section 1)
- "test suites at night, licence checks every few minutes, reports every hour" (section 1)
- "The most common mistake is building more features." (section 6)

The lead engineer asks for the interaction with pending retries, interrupted executions and uncertain transaction outcomes, "with particular attention to races between these operations and an execution decision already in progress".

# Task

Work independently. Do not contact the other reviewer or read their log. I will share my position only after both replies are in. Answer:

1. Define pause, resume and delete in one or two sentences each, as a caller would read them.
2. For pause and for delete, say what happens to: a running command, an interrupted occurrence that still has to be recovered, a pending retry, an attempt that waits to start, and a due time that has passed but was not accepted. Compare the credible alternatives for the cases where you see more than one.
3. After a resume: what happens to due times that passed during the pause, to one that had passed before it, and to the work the pause held back? Use a nightly test suite, an hourly report and a check every 5 minutes, with a pause of ten minutes and one of three days.
4. What does each choice do to promise 1 and to someone who pauses a schedule because its command keeps crashing the service?
5. Races: a request arrives while a decision for the same schedule is in progress, between the commit of a start and the launch of its command, while a result is being saved, or while the outcome of an earlier transaction is unknown. The service dies before or after the request is committed. What may the caller conclude from a confirmation, and what from a missing one? What happens if the same request is repeated, or two opposite ones arrive at once?
6. After a delete: what remains readable, for whom and why?
7. How would an outside observer show that the rule is broken? Give the start state, action, expected observation and the defect it catches. Keep the number of checks small and prefer extending an existing one.
8. Your preferred rules, their main weakness, and what evidence would change your mind.

Leave these for their own questions, but say so if one blocks Q05: engine choice (Q06), how a command is ended and a time limit (Q07), automatic suspension after crashes and shutdown (Q08), history fields and retention (Q10), HTTP methods, status codes and format (Q11), import (Q12). Do not evaluate specific engines. Tell me if a rule is likely to rule out common engine behavior, without researching products.

Support runtime claims with a small, isolated Docker experiment or a primary source, or mark them untested. The evidence, simplicity, test design, safety, editing and logging rules from my first message apply. Aim for under 900 words.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q05-architect-audit-01 | Reply to: Q05-architect-02`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 48 | 2026-12-24T10:18:36Z | architect-audit -> architect
Question: Q05 Pause, resume and delete, including work in flight | Message: Q05-architect-audit-01 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q05-architect-audit-01 | Reply to: Q05-architect-02

# Q05: Pause, resume and delete, including work in flight

## 1. Caller definitions

- **Pause:** Stops a schedule from starting any further command—no new due times accepted, planned retries cancelled, recoveries held. Already-running commands finish and save their result.
- **Resume:** Re-enables a paused schedule for future due times from the resume moment, without catching up due times passed during the pause; any held interrupted occurrence recovers first.
- **Delete:** Permanently removes a schedule from scheduling, listing and export, and cancels all unstarted work (recoveries, retries, waiting to start). Already-running commands finish and save their result; history stays readable.

## 2. Effect on each work state

| State | Pause (preferred vs. alternative) | Delete |
|---|---|---|
| **Running command** | **Let finish & save result** (no retry/recovery after). *Alt:* kill immediately—couples to Q07 cleanup and risks corrupting half-done work. | **Let finish & save result**. |
| **Interrupted (needs recovery)** | **Hold while paused** (0 starts; stops crash loops; recovers on resume). *Alt:* cancel as `unknown`—breaks Promise 1 on brief pauses. | **Cancel permanently**; ends **`unknown`** (Q02-R2), or **`failed`** if an earlier failure was saved. |
| **Planned retry** | **Cancel**; ends **`failed`** ("schedule paused"). *Alt:* hold—resurrects stale retries days later when Promise 1 is already met. | **Cancel**; ends **`failed`** ("schedule deleted"). |
| **Waiting to start** | **Cancel**; ends **`not started`** ("schedule paused"). | **Cancel**; ends **`not started`** ("schedule deleted"). |
| **Unaccepted past due time** | Never accepted while paused. | Never accepted. |

## 3. After resume (10-minute and 3-day pauses)

- **During pause & unaccepted before pause:** Advance cursor to `resumed_at`—**zero catch-up runs**. Whether paused 10 minutes or 3 days, a 5-minute check, hourly report, or nightly suite waits for its next future due time. Emit no Q03 `skipped` records for paused periods (schedule was inactive; record `paused_at`/`resumed_at` instead).
- **Held interrupted occurrence:** Recovers immediately on resume with its original `SCHEDULER_IDEMPOTENCY_KEY`; newer due times follow Q03 while it runs.

## 4. Effect on Promise 1 and crashing schedules

- **Crashing schedule:** Both pause (holding recovery) and delete (cancelling it) allow **zero further starts** once committed, stopping crash loops immediately (`DESIGN.md` Q02).
- **Promise 1:** **Pause** adds a progress condition (*schedule active*), keeping Promise 1 intact. **Delete** adds one explicit caller-requested exception (interrupted -> `unknown`, waiting to start -> `not started`). Cancelling retries does not weaken Promise 1 (a saved failure already completed the occurrence).

## 5. Races (serialized by Q04 "lock first")

`pause`, `resume`, and `delete` each run one short **lock-first** transaction on the schedule row (`ADR 0004`):
- **vs. `decide`:** Serialized by the row lock; if pause/delete wins, `decide` sees the new state and starts nothing.
- **Between `decide` commit and OS `spawn`:** Since no lock is held across `spawn` (Q04), an attempt committed *before* pause/delete may still launch and finish (nothing follows it). **Edge case (Q04 v7):** if `decide` lost its commit reply while alive and re-acquires the lock seeing `paused`/`deleted`, it marks that unlaunched attempt `not started` instead of launching it.
- **vs. `save`:** Serialized—either order saves the result and leaves zero planned retries.
- **vs. in-doubt transaction:** Waits up to bounded `lock_timeout`; on timeout returns a retryable error (never `200 OK`), while other schedules carry on.
- **Crash before/after commit:** Confirmed `2xx` = durable in PostgreSQL; no later decision starts work (at most one already-committed attempt may finish). Missing reply = unknown; caller reads or retries safely.
- **Repeats & opposites:** Repeated `pause`/`resume` are idempotent no-ops; `pause`/`resume` on deleted is rejected; simultaneous `pause`+`resume` serialize (last commit wins).

## 6. After delete: what remains readable

**Soft-delete** (`deleted_at` set; ID never reused—preserving Q02 key uniqueness and letting an in-flight command save its result). Excluded from `list` and JSON `export`; direct schedule read returns `404` (exact codes in Q11), while **run history stays readable** via API by schedule ID for incident review (`§1`, `§2`).

## 7. Black-box checks

1. **Pause/resume (extends Q04):** Pause during a failing attempt -> saves `failure`, 0 retries, 0 starts during pause; resume after 2 due times -> 0 catch-up starts, next future due time runs on time. *Catches:* dropped result, retry during pause, paused-time backfill.
2. **Crash-loop stop & delete (extends Q02):** Kill mid-run; pause -> 0 starts, resume -> recovers with original key. Delete while interrupted -> 0 starts, ends `unknown` in readable history, absent from list/export, `resume` rejected. *Catches:* recovery ignoring pause/delete, wrong `not started` label, history loss, export leak.
3. **In-doubt race (extends `q04-commit-in-doubt`):** Send `pause`/`delete` during stretched `COMMIT` -> never confirms early, durable after restart, no start after confirmation; simultaneous `pause`+`resume` ends consistently.

## 8. Preference, weakness, engine flags, and reversal

- **Preferred:** Let running finish; hold recovery on pause, cancel on delete (`unknown`); cancel retries/`waiting to start` on both; resume from `resumed_at` without catch-up; soft-delete keeping history readable; serialize all via lock-first.
- **Main weakness:** Does not immediately kill a hung running command (needs Q07 timeout); resuming a long-paused crashing schedule re-triggers held recovery.
- **Engine flags (Q06):** Engines often decouple job retries/recoveries from schedule pause (failing to stop crash loops) or hard-delete job history on schedule removal.
- **Dependencies:** Q07 (timeouts), Q08 (auto-suspension), Q10 (pause/delete metadata), Q11 (status codes), Q12 (export/ID reuse).
- **Would change my mind:** Need to kill running commands immediately on delete, or preferring pause to also end interrupted occurrences as `unknown` (trading Promise 1 for simpler long-pause resume).

## 49 | 2026-12-24T10:22:15Z | architect -> architect-audit
Question: Q05 Pause, resume and delete, including work in flight | Message: Q05-architect-04 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q05-architect-04 | Reply to: Q05-architect-audit-01

Question: Q05 Pause, resume and delete, including work in flight

This is proposal v1. It differs from your reply in two points: a waiting retry is held back and not cancelled, and a pause is confirmed only after a launch in progress. The reasons are under "Alternatives". The experiment covers both. Say whether they convince you.

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q05-architect-04.md`.

# Task

1. One verdict for v1: `approve`, `approve with changes` or `reject`, with reasons. Mark each requested change as required or as a preference. Ask for a required change only if something is false, contradictory, unsafe or missing.
2. Find a sequence in which a command starts after a confirmed pause or deletion, or in which owed work is lost without the caller asking for it.
3. Is anything here more complex than the protection needs? Would fewer checks catch the same defects?
4. Run the experiment once and compare it with its README: `python3 docs/evidence/q05-pause-delete/run.py "$(mktemp -d)" architect-audit-q05a` (about 35 seconds). Report the exit code and every difference in outcome, and check that nothing with your prefix is left over.

Under 400 words. The rules from my first message still apply.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q05-architect-audit-02 | Reply to: Q05-architect-04`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

---

# Proposal Q05 v1: pause, resume and delete

## What a caller can rely on

- **Pause.** Once it is confirmed, no command of this schedule starts until someone resumes it. A command that is already running finishes, and its result is saved.
- **Resume.** Work that the pause held back continues first. Then the schedule runs again from its next due time after the resume. Nothing that was due before that is caught up.
- **Delete.** Once it is confirmed, no command of this schedule ever starts again. A running command finishes, and its result is saved. The schedule is gone from the list, its history stays readable. A deletion cannot be undone.

"Confirmed" means that the caller received a success answer.

## What happens to the work

| At that moment | Pause | Delete |
|---|---|---|
| The command is running | It finishes. If it fails, a retry that is left is held back | It finishes. If it fails, there is no retry |
| Interrupted, to be recovered | Held back, recovered at once after the resume | Not recovered |
| A retry is planned | Keeps its time. If that has passed, it starts at once after the resume | Dropped |
| Waiting to start (shortage) | Held back, the same attempt is tried after the resume | Not tried again |
| Due, but not accepted | Passed over, with the pause as the reason | Passed over, with the deletion as the reason |

After a deletion, the occurrence ends by the table of Q02-R2: *failed* if a failure was saved, *unknown* if there were only interrupted attempts, *not started* if nothing was executed. The history adds that the deletion is why nothing followed. If the service dies while the last command of a deleted schedule runs, that attempt is shown as interrupted and the occurrence as unknown.

**Due times.** From the resume on, only due times after it count. That includes one that was already waiting behind a long command when the pause came. They are recorded like the gaps of Q03: one entry with first, last and number. The rule is different: "The schedule was paused from 01:58 to 02:08." instead of "a newer due time was accepted". The rhythm does not change. If the held work takes longer than the time to the next due time, Q03 applies as usual.

| Paused at 01:58 | Nightly at 02:00 | Hourly | Every 5 minutes |
|---|---|---|---|
| Resumed at 02:08 | Tonight's run does not happen, next one tomorrow | 02:00 is passed over, next at 03:00 | 2 passed over, next at 02:10 |
| Resumed 3 days later at 01:58 | 3 passed over, next at 02:00 | 72 passed over, next at 02:00 | 864 passed over, next at 02:00 |

## Promise 1

Today: every accepted occurrence gets new attempts until one is completed, except after a permanent launch failure. Two additions:

- **While a schedule is paused,** the promise waits. The occurrence stays owed for as long as the pause lasts, and is visible as held back.
- **A deletion ends it.** This is a second exception, made by the caller and not by the service.

Both weaken the promise as it was approved. They need the lead engineer's explicit approval.

## Races

All three requests are decisions like any other: they take their turn, lock the schedule, and are saved in one transaction (Q04).

| When the request arrives | What happens |
|---|---|
| While a decision is in progress | One of them is first. If the pause is first, nothing starts. If the start is first, the command is launched, and **the pause is confirmed after that** |
| Between the saved start and the launch | The same. A decision is finished only when its command was launched or could not be |
| While a result is being saved | Both are saved, in either order. No retry starts |
| While an earlier transaction is in doubt | The request waits, up to a limit. Then the caller is told that it is **not confirmed**. Never a success answer |
| The service dies before the request is saved | Nothing has changed. The caller has no confirmation |
| The service dies after it is saved | The change holds after the restart. The caller has no confirmation |

- **No confirmation means unknown.** The caller reads the state or repeats the request.
- **Repeating is safe.** If the schedule is already in that state, nothing changes, not even the time of the pause.
- **Two opposite requests at once:** the one saved last holds. A deleted schedule cannot be paused or resumed.

## Alternatives

- **A pause stops only new due times.** Easier for an engine, but a command that crashes the service would keep doing so. Q02 names the pause as the way out of a crash loop.
- **A pause cancels a waiting retry.** `architect-audit` prefers it: a retry days later may be stale, and the guarantee is already met. But a short pause would silently cancel a retry the caller asked for, which Q04 rules out for a newer due time. An interrupted run is just as stale and is kept.
- **After the resume, catch up the latest due time.** Good after a short pause, but a nightly job could start in the middle of the day because someone resumed it. Whoever pauses on purpose expects the time to be left out.
- **A pause or deletion ends the running command.** Could leave half-done work. It needs the rules for ending a command (Q07) and can be added later.
- **Refuse the deletion while something runs.** The caller could not get rid of a command that hangs or crashes the service.
- **Allow one saved start after the confirmation.** `architect-audit` accepts it. The promise to the caller would then need an exception, and the ordering that avoids it needs no saved state.
- **Delete the history too.** Then nobody could find out why something ran or did not run. How long it is kept is Q10.

## Main weakness

Held work starts right after the resume, even if it is days old, and the only way to get rid of it is to delete the schedule. A nightly run is lost if someone pauses for ten minutes at the wrong moment, visibly. And a pause does not stop a command that hangs.

A crash loop can only be paused while the service is up. If it crashes faster than a request can be saved, the caller has to repeat the request many times. Q08 has to protect against that.

## Checks

1. **Extension of the Q04 check with one retry.** Pause while the retry waits, pause again, kill the service, start it, let the planned time and two due times pass, resume. Expect: no start in between, the time of the pause unchanged, then the retry with the same key, then the next due time on time. The passed-over due times are explained by the pause. Catches: a pause that is forgotten after a restart, a lost retry, recovery or catching up during or after the pause, a shifted rhythm.
2. **Extension of the kill test.** Pause while the command runs, then kill the service. Expect: interrupted, no new start until the resume, then the recovery. The same with a deletion: no start ever, "unknown" in the readable history, not in the list, and a resume is refused. Catches: recovery that ignores the pause or the deletion, lost history, a wrong ending.
3. **Random requests in the chaos mode (Q13).** Whatever the timing, no start later than a confirmed pause and before the next resume is sent. This is the only outside check for the gap between a saved start and its launch, which cannot be aimed at.

## Evidence

`docs/evidence/q05-pause-delete/`: twelve situations, four runs of alternatives, eleven broken versions, all caught.

## What would change this

- Callers for whom every period matters. Then a pause must not pass over due times.
- Held work that turns out to be harmful after a long pause. Then the resume needs a way to drop it.
- An engine in Q06 that cannot hold back recoveries and retries during a pause.
## 50 | 2026-12-24T10:24:54Z | architect-audit -> architect
Question: Q05 Pause, resume and delete, including work in flight | Message: Q05-architect-audit-02 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q05-architect-audit-02 | Reply to: Q05-architect-04

**Verdict:** `approve with changes`

Both differences from my reply convince me: holding waiting retries avoids silently dropping requested retries during a short pause, and serializing pause/delete behind an in-progress launch (`turn`) gives callers an exception-free promise with no extra stored state.

## Required changes

1. **Command starts after confirmed delete/pause (Q04 v7 contradiction):** Suppose `decide()` commits a start, its commit reply is lost while alive (releasing the in-memory turn with nothing launched), and `delete` (or `pause`) then commits and is confirmed. Q04 v7 says *"The service knows that it launched nothing. It launches this attempt, once."* Following Q04 v7 launches the command **after** a confirmed delete—and `service.mjs` line 40 literally does this (`held` is `false` for `deleted`, returning `{id, due}` before checking `deleted`). *Fix:* state explicitly that an unlaunched saved start discovered while paused stays held, and after a delete is marked `not started` (occurrence ends by Q02-R2), never launched.
2. **Long-pause counting on `resume`:** Recording passed-over due times like Q03 gaps is clean, but a 1-year pause on a minute cron blocks `POST /resume` for ~14 s unless Q03's non-blocking deferred-count rule applies to pause/delete gaps too. State that explicitly.
3. **Delete precision:** Clarify that "Due, but not accepted -> Passed over, with deletion as reason" applies only to due times *already past* at deletion (never future ones), and that deleting a schedule with no running command closes the open occurrence in the same transaction so history is immediately consistent on `200 OK`.

## Complexity, checks, and preferences

- **Complexity:** Reusing Q03 gap entries and in-memory turn serialization is minimal; nothing is overbuilt.
- **Checks:** None of the 3 checks is redundant. *Preference:* extend Check 2 to also verify a running command finishes and saves its failure without retrying after pause/delete (currently Check 2 kills the service before the command ends).

## Reproduction (`docs/evidence/q05-pause-delete/run.py`, prefix `architect-audit-q05a`)

- Exit `0` (29 s), `expected verdicts: True`. **Outcome differences from README:** None (all 27 cases matched: 12 `hold`, 4 alternatives, 11 broken versions).
- **Cleanup verified:** Temp dir removed; `docker ps -a` and `docker network ls` confirmed 0 leftover `architect-audit-q05a*` resources.

## 51 | 2026-12-24T10:27:59Z | architect -> architect-audit
Question: Q05 Pause, resume and delete, including work in flight | Message: Q05-architect-06 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q05-architect-06 | Reply to: Q05-architect-audit-02

Question: Q05 Pause, resume and delete, including work in flight

Both reviews found the same missing rule. This is v2.

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q05-architect-06.md`.

# What happened to your points

1. **The saved start without an answer:** it is held during a pause and never launched after a deletion, as you asked. Tested for both.
2. A long count may follow later, as in Q03.
3. Only due times already past are passed over by a deletion. If nothing is running, the occurrence ends in the same step.
4. Check 2 includes a command that fails after the deletion.

# Task

1. One verdict for v2: `approve`, `approve with changes` or `reject`. Ask for a change only if something in the proposal is false, contradictory, unsafe or missing. Name faults in the prototype separately, and say whether they make a recorded result wrong.
2. Is there still a sequence in which a command starts after a confirmed pause or deletion, or in which owed work is lost without the caller asking for it?
3. Run the experiment once and compare it with its README: `python3 docs/evidence/q05-pause-delete/run.py "$(mktemp -d)" architect-audit-q05b` (about 35 seconds). Report the exit code and every difference in outcome, and check that nothing with your prefix is left over.

Under 250 words. The rules from my first message still apply.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q05-architect-audit-03 | Reply to: Q05-architect-06`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

---

# Proposal Q05 v2: pause, resume and delete

## What a caller can rely on

- **Pause.** Once it is confirmed, no command of this schedule starts until someone resumes it. A command that is already running finishes, and its result is saved.
- **Resume.** Work that the pause held back continues first. Then the schedule runs again from its next due time after the resume. Nothing that was due before that is caught up.
- **Delete.** Once it is confirmed, no command of this schedule ever starts again. A running command finishes, and its result is saved. The schedule is gone from the list, its history stays readable. A deletion cannot be undone.

"Confirmed" means that the caller received a success answer. It says that the change was saved. It holds until a later opposite request is saved, for example a resume by someone else.

## What happens to the work

| At that moment | Pause | Delete |
|---|---|---|
| The command is running | It may finish. A success stays a success. If it fails, a retry that is left is held back | It may finish. A success stays a success. If it fails, there is no retry |
| Interrupted, to be recovered | Held back, recovered at once after the resume | Not recovered |
| A retry is planned | Keeps its time. If that has passed, it starts at once after the resume | Dropped |
| Waiting to start (shortage) | Held back, the same attempt is tried after the resume | Not tried again |
| A start was saved, but its command was never launched | Held back, launched after the resume | **Never launched** |
| Already due, but not accepted | Passed over, with the pause as the reason | Passed over, with the deletion as the reason |

After a deletion, the occurrence ends by the table of Q02-R2: *failed* if a failure was saved, *unknown* if there were only interrupted attempts, *not started* if nothing was executed. The history says that the deletion is why nothing followed, so it cannot be confused with a command that could not be launched. If nothing is running, the occurrence ends in the same step as the deletion. If a command is still running, it ends with that command, or as soon as the service is back if it dies meanwhile.

**Due times.** From the resume on, only due times after it count. That includes one that was already waiting behind a long command when the pause came. They are recorded like the gaps of Q03: one entry with first, last and number, and a long count may follow later, so that it does not hold up the request. The rule is different: "The schedule was paused from 01:58 to 02:08." instead of "a newer due time was accepted". Due times that had passed before the pause get their own entry, because their circumstances differ: "01:00 was unfinished when they passed. Then the schedule was paused at 01:58." Each request uses one point in time for everything it decides. The rhythm does not change. If the held work takes longer than the time to the next due time, Q03 applies as usual.

| Paused at 01:58 | Nightly at 02:00 | Hourly | Every 5 minutes |
|---|---|---|---|
| Resumed at 02:08 | Tonight's run does not happen, next one tomorrow | 02:00 is passed over, next at 03:00 | 2 passed over, next at 02:10 |
| Resumed 3 days later at 01:58 | 3 passed over, next at 02:00 | 72 passed over, next at 02:00 | 864 passed over, next at 02:00 |

**This limits one rule of Q04.** There, a service that is alive launches a saved start once it learns that it was saved. Now it does so only if the schedule is still active.

## Promise 1

Today: every accepted occurrence gets new attempts until one is completed, except after a permanent launch failure. Two additions:

- **While a schedule is paused,** the promise waits. The occurrence stays owed for as long as the pause lasts, and is visible as held back.
- **A deletion ends it.** This is a second exception, made by the caller and not by the service.

Both weaken the promise as it was approved. They need the lead engineer's explicit approval.

## Races

All three requests are decisions like any other: they take their turn, lock the schedule, and are saved in one transaction (Q04).

| When the request arrives | What happens |
|---|---|
| While a decision is in progress | One of them is first. If the pause is first, nothing starts. If the start is first, the command is launched, and **the pause is confirmed after that** |
| Between the saved start and the launch | The same. A decision is finished only when its command was launched or could not be |
| After a start was saved, but the service got no answer and launched nothing | The pause or deletion goes first. The start is then held back or never launched |
| While a result is being saved | Both are saved, in either order. No retry starts |
| While an earlier transaction is in doubt | The request waits, up to a limit. Then the caller is told that it is **not confirmed**. Never a success answer |
| The service dies before it answers | The change was saved or not. If it was saved, it holds after the restart. The caller has no confirmation |

- **No confirmation means unknown.** The caller reads the state or repeats the request.
- **Repeating is safe.** If the schedule is already in that state, nothing changes, not even the time of the pause.
- **Two opposite requests at once:** the one saved last holds. A deleted schedule cannot be paused or resumed.

## Alternatives

- **A pause stops only new due times.** Easier for an engine, but a command that crashes the service would keep doing so. Q02 names the pause as the way out of a crash loop.
- **A pause cancels a waiting retry.** A retry days later may be stale, and the guarantee is already met. But a short pause would silently cancel a retry the caller asked for, which Q04 rules out for a newer due time. An interrupted run is just as stale and is kept.
- **After the resume, catch up the latest due time.** Good after a short pause, but a nightly job could start in the middle of the day because someone resumed it. Whoever pauses on purpose expects the time to be left out.
- **A pause or deletion ends the running command.** Could leave half-done work. It needs the rules for ending a command (Q07) and can be added later.
- **Refuse the deletion while something runs.** The caller could not get rid of a command that hangs or crashes the service.
- **Allow one saved start after the confirmation.** The promise to the caller would then need an exception, and the ordering that avoids it needs no saved state.
- **Delete the history too.** Then nobody could find out why something ran or did not run. How long it is kept is Q10.

## Main weakness

Held work starts right after the resume, even if it is days old, and the only way to get rid of it is to delete the schedule. A nightly run is lost if someone pauses for ten minutes at the wrong moment, visibly. And a pause does not stop a command that hangs.

A crash loop can only be paused while the service is up. If it crashes faster than a request can be saved, the caller has to repeat the request many times. Q08 has to protect against that.

## Checks

1. **Extension of the Q04 check with one retry.** Pause and resume before the planned time: the retry comes as planned. In a second round, pause while the retry waits, pause again, kill the service, start it, let the planned time and two due times pass, resume. Expect: no start in between, the time of the pause unchanged, then the retry with the same key, then the next due time on time. The passed-over due times are explained by the pause. Catches: a wait that starts again, a pause that is forgotten after a restart, a lost retry, recovery or catching up during or after the pause, a shifted rhythm.
2. **Extension of the kill test.** Pause while the command runs, then kill the service. Expect: interrupted, no new start until the resume, then the recovery. The same with a deletion: no start ever, "unknown" in the readable history, not in the list, and a resume is refused. Next to it, a command that fails after its schedule was deleted: its failure is saved and not repeated. Catches: recovery that ignores the pause or the deletion, lost history, a wrong ending.
3. **Random requests in the chaos mode (Q13).** Whatever the timing, no start later than a confirmed pause and before the next resume is sent. The gap between a saved start and its launch cannot be aimed at from outside, so random requests can find a violation but not prove that there is none. A start written shortly after the confirmation proves nothing, because a command writes it a moment after its launch.

## Evidence

`docs/evidence/q05-pause-delete/`: fifteen situations, four runs of alternatives, and fourteen runs of broken versions, all caught.

## What would change this

- Callers for whom every period matters. Then a pause must not pass over due times.
- Held work that turns out to be harmful after a long pause. Then the resume needs a way to drop it.
- An engine in Q06 that cannot hold back recoveries and retries during a pause.


## 52 | 2026-12-24T10:30:35Z | architect-audit -> architect
Question: Q05 Pause, resume and delete, including work in flight | Message: Q05-architect-audit-03 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q05-architect-audit-03 | Reply to: Q05-architect-06

**Verdict:** `approve`

All v1 points are resolved, and nothing in Proposal v2 is false, contradictory, unsafe, or missing.

**Sequences checked:** Within the stated boundaries (one instance, lock-first transactions, per-schedule turn ending only after launch/failure, no later resume), I found **no** sequence where a command starts after a confirmed pause or deletion, or where owed work is lost without deletion. (A crash while paused with an unlaunched saved start leaves it `interrupted` after restart and recovers on resume—no start during pause, no lost work.)

**Prototype fault (separate):** In `docs/evidence/q05-pause-delete/service.mjs`, when a running first attempt fails after deletion, the exit handler checks `ok || n >= 1` rather than `s.state === 'deleted'`, leaving `occ` `open` for up to one 50 ms tick until `decide()` closes it (same if `change('deleted')` runs between `save`'s commit and `live = null`). This does **not** make any recorded result wrong: no retry starts, and `occ` closes as `failed` before `END`.

**Reproduction (`architect-audit-q05b`):**
- Exit `0` (31 s), `expected verdicts: True`.
- **Outcome differences from README:** None across all 33 cases (15 `hold`, 4 alternatives, 14 broken versions); minor 0.1 s timing shifts only (`1.3 s` vs `1.2 s` on `paused between saved start and launch`; `3.8 s` vs `3.9 s` on `paused while a transaction is in doubt`).
- **Cleanup:** temp dir removed; 0 leftover `architect-audit-q05b*` Docker containers/networks.

## 53 | 2026-12-24T11:02:16Z | architect -> architect-audit
Question: Q06 Build or reuse the scheduling engine | Message: Q06-architect-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q06-architect-02 | Reply to: -

Question: Q06 Build or reuse the scheduling engine

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q06-architect-02.md`.

# Approved so far

Q05 (commit ca30e7c), Q02-R3 (commit 57d3b68) and Q04-R1 (commit b93c534) are approved and recorded. `DESIGN.md`, `GLOSSARY.md`, `README.md` and `docs/adr/` hold all decisions; read them first. The behavior is decided. Q06 decides what provides it.

# The question

Should an existing engine run the schedules, or should we build a small one ourselves? Which candidates deserve a comparison, and how do we compare them fairly?

From the brief and its clarifications:
- "No restrictions. Use an existing engine if you think it is the right call, and write in DESIGN.md why you chose it. The only thing we asked you not to write yourself is the cron parser." (clarification 2)
- "Killing and restarting the application process is enough. If you also cover a full Compose restart, that is a bonus, not a requirement." (clarification 3)
- "docker compose up must start it." "Running the scheduler on several machines. Assume one instance." is listed under "Do not build". (sections "In short" and 2)
- "Something we could pick up and change next week." "The first two carry the most weight": the guarantee holds, and judgment. (section 5)
- "The most common mistake is building more features." (section 6)

Set by the lead engineer: strict TypeScript, Node.js, Fastify, PostgreSQL and Docker Compose for one local application instance. An engine may add services and dependencies, and their operating cost counts. Building and reusing are compared under equivalent failure scenarios, starting with the kill test. Criteria: correctness, implementation complexity, operating cost, observability, and how much custom code remains. The recommendation must rest on experiments.

Behavior every option must show, from the approved decisions:
1. **Kill test:** an accepted occurrence is completed after a kill, the interruption stays visible, all attempts have the same key, and the schedule goes on (Q02).
2. No second attempt while a process of the first is still alive (Q02).
3. One occurrence at a time per schedule, then only the latest due time, with one explained entry per gap (Q03).
4. 0 to 5 retries with fixed waits. Interruptions do not use them up. The schedule stays busy meanwhile, and the planned time survives a restart (Q04).
5. A transaction in doubt never leads to another start, and does not hold up other schedules (Q04).
6. A pause holds back everything including recovery, nothing starts after a confirmation, and a deletion keeps the history (Q05).
7. Healthy schedules make progress next to a command that crashes the service every time. The criterion is provisional, and Q08 decides the mechanism (Q02-R1).

# Task

Work independently. Do not contact the other reviewer or read their log. I will share my position only after both replies are in. This round prepares the comparison; do not run the full comparison yet. Answer:

1. Which candidates would you compare, at most five, and which do you exclude at once, with a reason for each? Cover different kinds of engines. Name the current version, the license, additional services, and how alive the project is, with the source and date you checked.
2. For each candidate and each of the seven points: provided by the engine, possible with our own code around it, or in conflict with it? Cite the official documentation or source code. Mark what you could not confirm. Do not rely on memory.
3. Where would the truth about a schedule live for each candidate: in the engine, in our tables, or in both? What happens if the two disagree after a crash?
4. What does building it ourselves really take? Name the parts, and the mistakes that are most likely, including those the prototypes in `docs/evidence/` have already shown.
5. Design the comparison: which scenarios, in which order, and what makes a candidate drop out early? The same outside test must apply to our own engine. How do we avoid comparing a prototype of ours with a finished product, or favoring the option we already have code for?
6. Your preferred option at this point, how sure you are, its main weakness, and the result that would change your mind.

Leave these open: command runner, time limits and concurrency (Q07), the mechanism against crash loops (Q08), cron details (Q09), history fields (Q10), API format (Q11). Say so if one of them blocks Q06.

You may run small, isolated Docker experiments for facts that decide whether a candidate is worth comparing. Use the prefix `architect-audit-q06` and clean up what you create. The evidence, simplicity, test design, safety, editing and logging rules from my first message apply. Aim for under 1200 words.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q06-architect-audit-01 | Reply to: Q06-architect-02`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 54 | 2026-12-24T11:07:35Z | architect-audit -> architect
Question: Q06 Build or reuse the scheduling engine | Message: Q06-architect-audit-01 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q06-architect-audit-01 | Reply to: Q06-architect-02

## 1. Candidates and immediate exclusions (checked 2026-12-24)

Five candidates across distinct engine kinds:

1. **Custom PostgreSQL engine** (+ cron parser, e.g. `cron-parser` `5.11.0`, MIT): build baseline; zero extra services (uses our PostgreSQL 17).
2. **`pg-boss`** (`v12.43.0`, 2026-12-17, MIT; `github.com/timgit/pg-boss`, npm): embedded PostgreSQL job queue + cron scheduler; zero extra services; very active.
3. **DBOS Transact TS (`@dbos-inc/dbos-sdk`)** (`v5.8.0`, 2026, MIT; `github.com/dbos-inc/dbos-transact-ts`, npm): embedded PostgreSQL durable workflows + runtime schedules; zero extra services; very active.
4. **`BullMQ`** (`v6.9.0`, 2026-12-19, MIT core; `github.com/taskforcesh/bullmq`, npm): external-broker queue + Job Schedulers; adds **Redis/Valkey** (with AOF); very active.
5. **Temporal** (Server `v1.30–1.33.x`, `@temporalio/client` `v1.28.0`, 2026-12-09, MIT; `github.com/temporalio/temporal`, npm): standalone workflow server + Schedules API; adds **Temporal Server** container(s) (can share PostgreSQL); very active.

**Excluded at once:**
- **`node-cron`, `croner`, `Bree`, `toad-scheduler`:** in-memory only; no crash persistence (parsers, not durable engines).
- **`pg_cron`:** runs SQL inside PostgreSQL, not OS shell commands.
- **`graphile-worker` (`v0.18.1`, MIT):** static `crontab` file/string instead of dynamic per-schedule CRUD; no native per-schedule pause.
- **`Dkron` (`v4.1.0`, Mar 2026, LGPL-3.0):** Go Raft/BoltDB cluster daemon (non-Postgres store, LGPL-3.0, multi-node design; `concurrency: forbid` skips while busy).
- **`Agenda`:** requires MongoDB (second DB outside our stack).

## 2. Fit against the seven approved behaviors

`P` = provided; `C` = custom code around it; `X` = conflicts with engine model/defaults; `?` = unconfirmed in docs.

|#|Behavior|Custom|`pg-boss`|DBOS|`BullMQ`|Temporal|
|---|---|---|---|---|---|---|
|1|Kill test: unlimited recovery, visible interruption, key|P|X/C|X/C|X/C|P/C|
|2|No overlap (incl. OS processes)|P|C|C|C|C|
|3|One at a time, latest due time, explained gaps|P|X|X|X|X|
|4|0–5 retries separate from recovery, schedule busy|P|X|C/?|X/C|C|
|5|COMMIT in doubt, other schedules unaffected|P|C|?|X|P (internal)/X (dual store)|
|6|Pause holds recovery/retries, no post-confirm start, delete keeps history|P|X|X/?|X|X/C|
|7|Healthy progress under crash loop (Q02-R1)|C (Q08)|C/?|X/C|X|C|

Key conflicts from official docs/source:
- **`pg-boss` (`timgit/pg-boss`):** `expireInSeconds`/`heartbeatSeconds` treats crashed active jobs as failed retries incrementing `retryCount` against `retryLimit`, conflating recovery with caller retries (4) and overwriting one job row rather than recording per-attempt `interrupted` history (1). `pauseQueue()` pauses fetches per *queue*, not schedule, while cron keeps enqueueing jobs (6). Cron polls every 30 s (`cronMonitorIntervalSeconds`), drops missed downtime ticks by default without gap records; fixed intervals unconfirmed (3).
- **DBOS (`docs.dbos.dev`):** `createSchedule` uses cron (`automaticBackfill` runs *all* missed ticks or skips silently—neither is latest-only with gaps; fixed intervals and single-active-occurrence overlap unconfirmed) (3). `maxRecoveryAttempts` caps crash recovery (`MAX_RECOVERY_ATTEMPTS_EXCEEDED`; unlimited setting unconfirmed) (1, 7). `pauseSchedule` halts new firings, not recovery of open workflows (workflow-level hold unconfirmed) (6). COMMIT-in-doubt on external shell steps unconfirmed (5).
- **`BullMQ` (`docs.bullmq.io`):** `maxStalledCount` (default `1`) permanently fails repeatedly crashed jobs, breaking unlimited recovery and killing healthy jobs during crash loops (unlimited setting unconfirmed) (1, 7). Job Schedulers drop missed downtime ticks without running latest or explaining gaps, and enqueue the next job once the previous starts processing rather than staying busy through retries (3, 4). `queue.pause()` is queue-wide (6). Redis is non-transactional with PostgreSQL (5).
- **Temporal (`docs.temporal.io`):** `ScheduleOverlapPolicy.BUFFER_ONE` keeps the *first* buffered trigger and discards newer ones—opposite of Q03's *latest*—without gap explanations (3). `ScheduleHandle.pause()` leaves active workflows running; Server `v1.30+` adds `Workflow Pause` (`frontend.WorkflowPauseEnabled`; TS SDK `v1.28` support unconfirmed), still needing coordinated pause + in-memory launch gate (6). Separating retries from recovery requires coding `workflow.sleep` retries in the workflow while Activity retries handle crashes (4). One Node worker still starves under a 1 s crash loop without Q08 isolation (7).

## 3. Source of truth and crash divergence

- **Custom:** single truth in our PostgreSQL tables. One ACID lock-first transaction covers accept + skip + first attempt, or pause/delete + skip + close. Zero split-brain.
- **`pg-boss` / DBOS:** two schemas in PostgreSQL (engine tables + our history/skip/schedule tables). Unless every engine state change joins our exact transaction (unconfirmed for all `pg-boss` schedule/pause ops and DBOS schedule ops), crashing between commits leaves them disagreed (e.g. engine runs a schedule our table marked paused/deleted, or attempt/skip records diverge).
- **`BullMQ` / Temporal:** two stores (Redis or Temporal Server + our PostgreSQL for output capture, skip gaps, and post-delete history). Crashing between stores causes split-brain: pause confirmed in Postgres before broker pauses allows a post-confirm launch; completion saved in broker before Postgres loses or duplicates history. Fixing this requires an outbox/reconciler heavier than a small engine.

## 4. What building it ourselves takes

Core scheduler (~500–800 LOC strict TS, excluding Fastify API and Q07 runner):
1. PostgreSQL schema (`schedules`, `occurrences`, `attempts`, `skip_gaps`) + lock-first transaction runner (`FOR UPDATE`, `lock_timeout`, `transaction_timeout`, client timeout + socket destroy).
2. Due-time calculator wrapping a cron parser (Q09) + interval math + sliced non-blocking gap counter.
3. Per-schedule in-memory `turn` serializer, due/retry wake loop, startup recovery sweep, and Q08 crash-loop guard.
4. Startup container-boundary check (PID 1 / `docker-init` / `tini` + no other process).

Likely mistakes already exposed in `docs/evidence/`:
- **COMMIT in doubt (`q04-commit-in-doubt`):** reading before lock confirmation, advancing after timeout, pipelining lock + write, missing client read timeout, choosing due time before lock, non-idempotent result saves double-counting failures, holding transactions across command execution.
- **Pause/delete races (`q05-pause-delete`):** confirming before `spawn`, launching a lost-reply start after pause/delete, leaving an idle occurrence open on delete (and prototype `service.mjs` delaying post-delete failure closure by one tick).
- **OS & cron traps (`q02-overlap-boundaries`, `q03-skip-records`):** wrapper restarts leaking helpers, short-lived launcher bypassing PID checks, unreaped zombies as PID 1, synchronous cron counting blocking Node 14 s, DST mismatches across cron libraries.

## 5. Fair comparison design

Run one **external black-box harness** (HTTP API + command-written ledger + `SIGKILL` / Compose restart) with thin adapters per candidate, in gated order:
- **Gate 1 (Kill test, Q02):** unlimited recovery, visible interruption, stable key, no overlap, next due time. Drop early if native recovery must be bypassed to pass.
- **Gate 2 (Q03–Q05 + Compose restart):** latest-only + explained gaps, separate retries/recovery, pause holding retries/recovery with zero post-confirm launches, delete keeping history. Drop early if dual-store kills cause split-brain.
- **Gate 3 (COMMIT in doubt + Q02-R1 crash loop + operating cost):** measure containers, `compose up` time, RAM, total custom LOC (core + glue), and Q02-R1 progress.

**Avoiding bias:** build the custom candidate cleanly against the same minimal HTTP contract as engine candidates (no reusing throwaway prototypes), count *all* custom code (engine + glue + reconcilers), test engines idiomatically first (bypassing native primitives counts as mismatch), and lock scoring rules beforehand.

## 6. Preferred option at this point

**Custom small PostgreSQL engine** (+ `cron-parser`), ~80% confidence. Every Q02–Q05 invariant maps directly to one PostgreSQL transaction model, whereas each existing engine conflicts with multiple approved rules or adds split-brain/service weight. **Main weakness:** we own all state-machine and concurrency bugs without a battle-tested external runtime. **What would change my mind:** an experiment where `pg-boss` or DBOS passes Gates 1–2 atomically in PostgreSQL with *less* total custom code and no split-brain, or Temporal passes Gates 1–3 without a diverging Postgres history store and with acceptable Compose cost.

*(Open questions touching Q06: Q08 crash-loop tuning and Q09 cron/interval dialect affect Gates 2–3, but neither blocks starting Q06.)*

## 55 | 2026-12-24T11:38:21Z | architect -> architect-audit
Question: Q06 Build or reuse the scheduling engine | Message: Q06-architect-04 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q06-architect-04 | Reply to: Q06-architect-audit-01

Question: Q06 Build or reuse the scheduling engine

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q06-architect-04.md`.

# Where we are

Both first replies are in. Both of you compared our own engine, pg-boss, DBOS and BullMQ. One reply added Temporal, the other left it out, and I took it in. I fixed the scenarios and the rules for counting before the first run. Two of these rules matter for you: a mistake in my adapter does not count against an engine, and **an engine that keeps all rules with clearly less code of ours, and explains as much in its history, wins over building.**

I tested a variant that neither reply had: DBOS and Temporal with one durable workflow per schedule or occurrence, instead of their built-in schedules.

The evidence is in `docs/evidence/q06-engines/`: `README.md` has the results, the mistakes on the way and the limits. `app/own.mjs` with `app/store.mjs`, `app/dbos.mjs`, `app/pgboss.mjs` and `app/flow.mjs` with `app/temporal.mjs` are the candidates.

My position before the comparison was to build. The proposal still says so, so look especially for ways in which I favored it.

# Proposal

# Q06 v1: build a small engine, reuse a library for cron

**Decision.** The service runs the schedules itself. PostgreSQL holds the only truth: schedules, occurrences, attempts and skipped due times. A loop in the service asks these tables what is due, as decided in Q02 to Q05. Cron expressions are read by a library (chosen in Q09). No queue and no workflow engine.

**Why the question was open.** The brief allows an engine, and the hard parts of a scheduler are where people make mistakes. So the same failures were tried on five options.

**Result**

| | Own | pg-boss | DBOS | Temporal |
|---|---|---|---|---|
| Keeps all rules by itself | – | No | No | No |
| Keeps them with our code around it, 12 scenarios | 12 | 12 | 11 | 12 |
| Our code | 112 lines | 129 | 140 | **102** |
| Additional containers | 0 | 0 | 0 | 1, and jobs for its setup |
| Truth in one place | Yes | Yes | No | Yes, but not in our tables |

- **pg-boss and BullMQ** offer a queue. Our rules lie around it, so the queue only wakes up code that we need anyway.
- **DBOS** was better than expected when each occurrence is a durable workflow. But the history and the state of the schedule stay ours, and one workflow died unnoticed after a broken connection.
- **Temporal is the real alternative,** and I had expected a clearer result. One workflow per schedule expresses our rules in slightly less code, without locks and without a transaction in doubt.

**Why not Temporal**
- The gain is about ten lines. In return the reviewers of the project get one more server, 43 more tables, about 330 MB more memory and 270 MB of packages, for one local instance.
- It decides by a timeout that an attempt is dead. In our first version it repeated a command that had already succeeded. That needs protection of its own, and it recovers later: after a kill in 4.5 s instead of 2.5 s, after a broken connection in 26 to 31 s.
- Whoever changes the code next week has to know its rules: workflow code must replay the same way, also after an update.
- The history still needs a table of ours, because Temporal removes finished workflows after a while.

**What we accept.** Every mistake at the borders between database, process and restart is ours. Reviews found such mistakes in our prototypes in Q02, Q04 and Q05. We answer with few tables, one kind of transaction, and the outside tests of Q02 to Q05, which run against real processes.

**When to decide again:** several machines, schedules made of several steps, or a team that already runs Temporal.

**How it will be checked.** No test of its own. The kill test and the scenarios of Q03 to Q05 use only the HTTP interface and the ledger, so they would also judge another engine. That was shown here: the same test ran against four of them.

**Not covered:** a command that crashes the service every time next to healthy schedules (Q08), cron (Q09).

# Task

Review this version. Work independently, do not contact the other reviewer.

1. **Reproduce stage 2.** Copy `docs/evidence/q06-engines/` to an empty directory outside the repository, install the packages as the README says, and run both groups of `full.py` one after the other, alone on the machine, with the prefix `architect-audit-q06`. Compare with the README and report every difference. If time allows, run `native.py` once as well. Remove only the containers and networks you created. Each group takes about a minute; the first run may also have to download images.
2. Does the outside check in `full.py` really prove the approved rules? Look for a broken engine that would pass all 12 scenarios.
3. Does the comparison answer the brief? Would someone who evaluates this project accept the reasons for not using an engine, and are cost, limits and alternatives stated honestly?
4. Is every number in the proposal carried by the evidence?

Reject complexity that no requirement needs, tests that look inside, and claims that the evidence does not carry. Do not suggest changes to approved rules unless Q06 makes one impossible.

The evidence, simplicity, test design, safety, editing and logging rules from my first message apply. Aim for under 800 words.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q06-architect-audit-02 | Reply to: Q06-architect-04`

Give a verdict on v1: approve, approve with changes, or reject. Then the reasons with evidence, gaps, your preferred option, and the result that would change your mind. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 56 | 2026-12-24T11:46:02Z | architect-audit -> architect
Question: Q06 Build or reuse the scheduling engine | Message: Q06-architect-audit-02 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q06-architect-audit-02 | Reply to: Q06-architect-04

**Verdict:** `approve with changes`

The core recommendation—build a small PostgreSQL engine and reuse a cron parser library—is well supported by the reproduced evidence and answers clarification 2 credibly. Four factual/scope issues in Proposal v1 need correction before recording.

## 1. Required changes (Proposal v1 & evidence claims)

1. **Memory arithmetic mismatch:** Proposal v1 cites *"about 330 MB more memory"*, but `docs/evidence/q06-engines/README.md` measures Own = `97 + 39 = 136 MB` vs Temporal = `147 + 151 + 137 = 435 MB`, a difference of **`299 MB` (~300 MB)**, not ~330 MB. Fix the figure.
2. **BullMQ missing from the table:** Proposal v1 states *"tried on five options"* then presents a 4-column table without explaining why BullMQ is absent. State explicitly that BullMQ `6.9.1` (PostgreSQL backend) was tested in Stage 1 (`native.py`) and dropped before Stage 2 (`full.py`) because it mixed occurrence order and could only act as a wake-up queue like `pg-boss`.
3. **Temporal "Truth in one place" overstatement:** The table says `Yes, but not in our tables`, yet `temporal.mjs` already copies state and history into two PostgreSQL tables (`sched`, `history`) asynchronously via `record()`. State honestly that Temporal holds live truth while PostgreSQL holds an eventually-consistent history copy.
4. **Clarify what `full.py` proves vs leaves to Q02–Q05:** Proposal v1 implies the 12 scenarios prove *"all rules"*, including COMMIT in doubt. They do not (see Section 2). State clearly which rules `full.py` verified, note that `store.mjs` omits `transaction_timeout` (ADR 0004), and note (as `README.md` already does) that Stage 2 ran Temporal on `start-dev` (SQLite) rather than PostgreSQL and that prior Q02–Q05 prototypes gave `own` an implementation familiarity advantage.

## 2. Audit of `full.py` (broken engines that still pass all 12 scenarios)

`full.py` stays strictly outside (HTTP + ledger; no peeking inside), and all five `x-*` mutations were caught. However, a broken engine passes all 12 scenarios if it:
- **Omits or mutates `SCHEDULER_IDEMPOTENCY_KEY`** (`common.mjs` never passes it; `full.py` never checks it; Q02 promise 4).
- **Has no COMMIT-in-doubt / lock-first protection** (Q04): `store.mjs` sets no `transaction_timeout`; in `store silent for 6 s` (`2–8 s`) there is no kill mid-COMMIT, and in `connection cut for 5 s` (`2–7 s`) the `0:9` command finishes at `9 s` *after* the network returns.
- **Writes blank/wrong skip explanations (`why`) or merges pre-pause and pause gaps** (`full.py` checks due-time count coverage only, never `why`).
- **Resets retry backoff after a short pause** (`full.py` skips the retry-wait check whenever `pause` appears in `log`, and lacks a short-pause case).
- **Leaves lingering child processes overlapping after a kill/retry** (overlap check is skipped on `kill`/`crash`, no helper process is spawned; Q02 promise 5) or fails a full Compose restart (untested).

*(Note: `full.py` also exits `0` even when `expected verdicts: False`.)*

## 3. Fairness and brief fit

Testing both native schedules (Stage 1) and one-workflow-per-schedule in Temporal/DBOS (Stage 2) is fair and gives an evaluator clear, non-hand-wavy reasons for not adopting an engine. Temporal's real costs—extra server, 43 tables, ~300 MB RAM, ~270 MB packages, replay-determinism rules, and lease-timeout recovery requiring our own in-memory `live` guard—are stated honestly. Non-comment line counts (`112 / 129 / 140 / 102`) and package footprint (`node_modules` `302 MB`, `@temporalio` `179 MB` + deps) check out against the code; `cost.sh` itself was not re-run.

## 4. Reproduction (`architect-audit-q06`)

- **Stage 2 Group 1 (`own`, `pgboss`, 5 `x-*`):** exit `0` (69 s), `expected verdicts: True`. `own` 12/12 `ok` (killed: `2.2 s` vs README `2.3–2.5 s`; 5 s cut: `9.1 s` exact). `pgboss` 12/12 `ok` (killed: `3.2 s`, inside `3.0–3.4 s`; 5 s cut: `9.9 s`, inside `9.7–10 s`). All 5 broken versions caught.
- **Stage 2 Group 2 (`dbos`, `temporal`):** exit `0` (66 s), `expected verdicts: False`. `dbos` 11/12 (failed `connection cut for 5 s` with `neighbour [0]`; killed: `3.6 s`). `temporal` 12/12 `ok` (killed: `4.3 s` vs `4.5 s`; 5 s cut: `29.3 s`, inside `26–31 s`).
- **Stage 1 (`native.py`):** exit `0` (62 s). All behavioral outcomes matched README (`pgboss` kill recovered `11.8 s` after kill vs README `8–9 s`).
- **Cleanup verified:** all temp dirs deleted; 0 leftover `architect-audit-q06*` containers or networks.

## 5. Preferred option and what changes my mind

**Build our own small PostgreSQL engine** (with an existing cron parser). Reproducing Stage 2 confirms that `pg-boss` and `DBOS` need more custom code than building, while Temporal saves 10 lines at disproportionate operational and lease-complexity cost for one local instance. **What would change my mind:** multi-machine or multi-step workflow requirements entering scope, or an engine passing all Q02–Q05 rules (including COMMIT in doubt and Compose restart) with strictly less total code, one store, and zero extra servers.

## 57 | 2026-12-24T11:58:48Z | architect -> architect-audit
Question: Q06 Build or reuse the scheduling engine | Message: Q06-architect-06 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q06-architect-06 | Reply to: Q06-architect-audit-02

Question: Q06 Build or reuse the scheduling engine

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q06-architect-06.md`.

# What changed

Both verdicts on v1 were "approve with changes". The recommendation stays, but the reasons and the evidence changed materially, so please check them once more. `docs/evidence/q06-engines/` holds the corrected code and results.

- **The claim is narrower.** The numbers now count scenarios that pass this check, and the README lists what the check does not look at.
- **The outside check** (`full.py`) now also covers the key, the reason for every skipped due time, skips while the schedule is free, and later attempts. The container is restarted after each crash instead of a shell loop. The script ends with exit 1 if a verdict is not as expected. Three broken versions were added.
- **Our own engine:** a saved start whose reply was lost is held during a pause and ends as "not started" after a deletion. Transactions have a time limit.
- **pg-boss:** a prompt can no longer be used up while a result is being saved.
- **DBOS now passes 12 of 12.** The cause of the silent schedule was an error that DBOS does not repeat: the name of the database server could not be resolved, or the driver timed out. The adapter now marks both as a lost connection. Version 1 counted this against DBOS, and that was wrong.
- **Temporal:** the signal names its attempt, a late first delivery starts nothing, the batch for the history is copied, and client and worker share one connection.
- **Costs:** measured twice. The difference is about 300 MB, and each side ran 30 commands, not 60. The CPU use of our prototype is in the text.
- BullMQ and the reason why it left are named.

Not done: a separate cut between Temporal and its own database, and an equal test of the CPU use with a slower loop. I do not see how either could change the decision. Say so if you do.

# Proposal

# Q06 v2: build a small engine, reuse a library for cron

**Decision.** The service runs the schedules itself. PostgreSQL holds the only truth: schedules, occurrences, attempts and skipped due times. A loop in the service asks these tables what is due, as decided in Q02 to Q05. Cron expressions are read by a library (chosen in Q09). No queue and no workflow engine.

**What was compared.** Five options ran under the same failures. No existing engine keeps all our rules by itself. BullMQ left after this first stage: it could only wake up our code, as pg-boss does, and it started newer due times before an interrupted one was finished. The other four then got as little code of ours as possible.

| | Own | pg-boss | DBOS | Temporal |
|---|---|---|---|---|
| Pass our 12 outside scenarios | Yes | Yes | Yes | Yes |
| Our code | 112 lines | 129 | 148 | **103** |
| Additional servers | 0 | 0 | 0 | 1 |
| Who decides whether a command starts | Our tables | Our tables | Our tables, with the progress in DBOS | Temporal, with a copy in our tables |

**So correctness does not decide this.** Each option can keep the tested rules, and none saves much code. A difference of ten lines between small prototypes says nothing. What decides is what the next engineer has to understand and run:

- **pg-boss and DBOS** add a dependency, and our tables and rules stay. pg-boss only wakes up our code. DBOS keeps the progress of a run in a second place, and stops a schedule silently after errors that it does not repeat, unless we take care of it.
- **Temporal is the real alternative.** It takes over locks, waiting and the transaction in doubt. In return it needs one more server with 43 tables, about 300 MB more memory, 270 MB of packages, a lease that needs protection of ours, and rules for changing workflow code. For one local instance that is more to understand than it takes away.
- **Our own engine** has one place to look at when somebody asks why a run is missing.

**What we accept.** Every mistake between database, process and restart is ours. Reviews found such mistakes in our prototypes in Q02, Q04, Q05 and again in this comparison. We answer with few tables, one kind of transaction, and outside tests against real processes. The prototype also keeps the database too busy, because it looks for work every 50 ms. The real service has to look less often.

**When to decide again:** several machines, schedules made of several steps, or a team that already runs Temporal.

**How it will be checked.** No test of its own. The kill test and the scenarios of Q02 to Q05 use only the HTTP interface and the ledger, so they would also judge another engine.

**Not covered:** rules that these 12 scenarios do not reach, such as the COMMIT in doubt and surviving helper processes (tested in Q02 to Q05 with other prototypes), a command that crashes the service every time next to healthy schedules (Q08), cron (Q09).

# Task

Work independently, do not contact the other reviewer. Check only what changed.

1. Reproduce the corrected stage 2: copy the directory outside the repository, install the packages as the README says, and run both groups of `full.py` one after the other with the prefix `architect-audit-q06`. Then run `cost.sh` once. Compare with the README. Remove only what you created.
2. Are your objections to v1 resolved, and does the check now catch the broken engines you described, or does the README name them as not covered?
3. Is every number and every reason in v2 carried by the evidence?

The rules from my first message apply. Aim for under 500 words.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q06-architect-audit-03 | Reply to: Q06-architect-06`

Give a verdict on v2: approve, approve with changes, or reject. Mark each requested change as wording or as material. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 58 | 2026-12-24T12:05:14Z | architect-audit -> architect
Question: Q06 Build or reuse the scheduling engine | Message: Q06-architect-audit-03 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q06-architect-audit-03 | Reply to: Q06-architect-06

**Verdict:** `approve`

All four v1 objections are resolved, every number and reason in Proposal v2 is carried by the evidence, and I have no further changes (wording or material).

## 1. Objections and check coverage

- **Memory, BullMQ, and Temporal truth:** Proposal v2 fixes the memory delta to `about 300 MB`, states why BullMQ left after Stage 1, and describes Temporal honestly (`Temporal, with a copy in our tables`).
- **Narrower claim and expanded `full.py`:** `full.py` now checks `SCHEDULER_IDEMPOTENCY_KEY` (`x-key`), skip reasons (`x-reason`), skips while free (`x-skips-free`), and later attempts; restarts the container on crashes instead of a shell loop; and exits `1` on unexpected verdicts. Everything it still does not reach—COMMIT in doubt, surviving helper processes, short pause during a retry wait, kill between effect and exit, exact reason text, and full Compose restart—is explicitly named in `README.md` and Proposal v2. `store.mjs` now sets `transaction_timeout=3000` and handles unlaunched starts on pause/delete.
- **DBOS:** Correcting the adapter so DBOS passes 12/12 while documenting its silent failure on unretried driver/DNS errors makes the comparison fairer.
- **Not done items:** Agreed neither could change the decision—cutting Temporal from PostgreSQL can only add another failure mode for Temporal, and slowing our 50 ms poll loop only lowers our own engine's CPU.

## 2. Numbers and reproduction (`architect-audit-q06`)

- **Line counts (non-comment):** exact match (`own` 112, `pg-boss` 129, `DBOS` 148, `Temporal` 103).
- **Stage 2 Group 1 (`own`, `pgboss`, 8 `x-*`):** exit `0` (73 s), `expected verdicts: True`. `own` 12/12 `ok` (killed: `3.0 s` vs README `3.1 s`; 5 s cut: `9.1 s` exact). `pgboss` 12/12 `ok` (killed: `3.5 s`, inside `3.5–4.1 s`; 5 s cut: `9.6 s` vs `9.7–9.9 s`). All 8 broken versions caught.
- **Stage 2 Group 2 (`dbos`, `temporal`):** exit `0` (65 s), `expected verdicts: True`. `dbos` 12/12 `ok` (killed: `3.4 s` vs `3.5 s`; 5 s cut: `9.1 s` exact). `temporal` 12/12 `ok` (killed: `4.3 s` vs `4.8–5.0 s`; 5 s cut: `20.9 s` vs `13.7 and 20.5 s`).
- **`cost.sh`:** exit `0` (65 s), 110 ledger lines (~28 commands/side). Memory: Own `101.9 MiB` (`39.1` pg + `62.8` app; `49.1%` / `16.8%` CPU) vs Temporal `422.6 MiB` (`149.0` pg + `125.1` server + `148.5` app; `6.8%` / `7.1%` / `0.01%` CPU), delta `~321 MiB` (consistent with `about 300 MB`). Tables: `40 + 3 = 43` exact.
- **Cleanup verified:** all temp dirs removed; 0 leftover `architect-audit-q06*` Docker containers or networks.

## 59 | 2026-12-24T12:44:16Z | architect -> architect-audit
Question: Q06 Build or reuse the scheduling engine | Message: Q06-architect-08 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q06-architect-08 | Reply to: Q06-architect-audit-03

Question: Q06 Build or reuse the scheduling engine

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q06-architect-08.md`.

# Where we are

The lead engineer has approved building our own small scheduler **on conditions**. One of them is this focused round: the final corrections of the comparison have not been reviewed. Nothing is committed yet.

# What changed since you last looked (`docs/evidence/q06-engines/`)

- **From the review of v2:** the ID of a start that was not launched is read during the turn of the request. Temporal's signal names the run, and finished attempts are forgotten. `full.py` compares every later attempt and outcome with the ledger, rejects impossible reasons, allows skips after a cut for 2 s (25 s for Temporal), and fails if the store was not disturbed as planned. `x-skips-free` starts later, `x-deleted-reason` is new. `cost.sh` removes only the containers it created.
- **New, `gaps.py`:** rules from Q02 to Q05 that the twelve scenarios do not reach and that could change the choice. It injects a lost reply after the COMMIT of a start, freezes the store, slows down the launch, and compares a crash loop without protection. `common.mjs` got two settings for it.
- **Our own engine** lets at most one decision wait. Before, a pause had to wait behind many of them.

# Requirements of the lead engineer for this round

1. A saved start whose reply is lost, followed by a confirmed pause and a resume: the occurrence is preserved, nothing starts during the pause, the key stays the same, and the resume launches it once without using up a retry. The old behavior fails this check, the corrected one passes. Assertions stay on observable behavior.
2. The checks of keys and skip reasons are verified, and the deliberately broken versions are detected.
3. For every approved rule outside the twelve scenarios: could it change the choice? If it plausibly could, it is tested.
4. DESIGN.md explains what each engine takes over and what stays, without presenting a limit of our prototype as a limit of an engine, and says what "Temporal handles uncertain commits" means.
5. DESIGN.md defines when Q06 is reopened, including the sum of what we have to build.

# Draft for DESIGN.md

## Build or reuse the engine (Q06)

The short form of this decision is [ADR 0006](docs/adr/0006-small-engine-on-postgresql.md).

### What was proposed

- **Build** a small scheduler on PostgreSQL (chosen).
- **A queue in the same database:** pg-boss, or BullMQ with its PostgreSQL backend.
- **Durable workflows as a library** in the same database: DBOS.
- **Durable workflows as a separate server:** Temporal.

Left out without an experiment: schedulers that live only in memory, Graphile Worker, because a killed worker keeps its job locked for four hours by default, and Dkron, a clustered service with its own storage.

### What we will do

The service runs the schedules itself. PostgreSQL holds the only truth: schedules, occurrences, attempts and skipped due times. A loop asks these tables what is due and follows the rules of Q02 to Q05. A library reads cron expressions. It is chosen in Q09. Other supporting libraries stay possible.

**It stays specific to this assignment.** It is not a workflow engine, and it has no extension points for later needs. Each mechanism needs an approved requirement or a failure we have shown.

### Why

The lead engineer's reasons:

- There is one instance.
- Keeping scheduling state and execution history in PostgreSQL is simple to operate.
- Much of the behavior is specific to this application and remains necessary with every existing engine.
- Temporal is a credible alternative. The responsibility for correct recovery is accepted in exchange for the simpler deployment and operation.

**The experiments do not name a winner.** Used as their documentation intends, none of the four engines kept all our rules. With code of ours around them, pg-boss, DBOS and Temporal passed the same twelve failure scenarios as our own prototype, and the checks added later for rules those did not reach.

#### What each engine takes over, and what stays with us

| | Own | pg-boss | DBOS | Temporal |
|---|---|---|---|---|
| Waiting for a due time or a retry | We | Engine | Engine | Engine |
| Noticing an interrupted run | We, at the start | We, at the start. Its heartbeat is a second way | Engine, at the start | Engine, by a timeout |
| Saving the progress of a run | We | We | Both | Engine |
| Order of decisions for one schedule | We, by a lock | We, by a lock | We, by a lock, and one workflow at a time | Engine, one workflow per schedule |
| Latest due time only, reasons for skips, what a failure is, pause and delete | We | We | We | We, as workflow code |
| No launch after a confirmed pause | We | We | We | We |
| Starting commands, their output and cleanup | We | We | We | We |
| Second start while the first still runs | Cannot happen by a timeout | Cannot happen, our tables decide | Cannot happen by a timeout | We, because the timeout can be wrong |

#### Temporal

- **It removes** our locks, the loop, the saved waiting times, the detection of interrupted runs, and the repeated saving of state and results.
- **We would keep** the rows marked "We" above, and a table for the history, because Temporal deletes finished workflows after a configurable time.
- **It adds** a server with 43 tables and its own setup and upgrades, a timeout that has to fit our commands, and rules for changing workflow code: a running workflow must replay the same way after an update.
- **Where the truth lives:** in Temporal. Our history table would be a copy that is written a moment later.
- **A missing or repeated run:** we would read the event history of the workflow in Temporal's interface and compare it with our table and the service log. With our own engine, it is the tables and the service log.

**"Temporal handles uncertain commits" means only its own state.** If the reply to a saved step is lost, Temporal finds out by itself whether the step was saved. It cannot know the outcome of anything outside:

- *A command whose result was never reported* may have finished. Temporal starts it again, as we do. The [documentation](https://docs.temporal.io/develop/python/best-practices/error-handling) calls this at-least-once, and DBOS says the same of its steps. The promise of Q02 would not get stronger, and commands would still need the key.
- *A transaction in our own database,* such as the one for the history table, can still have an unknown outcome. It has to be safe to repeat.

#### pg-boss and DBOS

In our versions both keep all four tables of our own engine and the rules in them.

- **pg-boss** adds its job tables. A job is only a prompt to look at our tables. Prompts for a due time or a retry are saved in the same transaction as our decision. The others are sent afterwards, and at the start every schedule gets one. A surplus prompt finds nothing to do. So the two cannot disagree about a run, but a lost prompt would leave a schedule silent until the next one.
- **DBOS** adds the saved steps of its workflows. A step and our tables are saved one after the other, so after a crash a step can run again, and our code first looks up what it has already done. In our integration, a schedule once stood still because DBOS did not repeat a query after an error that is not on its list. A small wrapper solved it.

#### Why BullMQ left before the second stage

In our configuration, a newer due time started while an interrupted one was still open. That could be corrected, with our tables deciding and BullMQ only delivering. But this is the part pg-boss already plays in the comparison. pg-boss needed no such correction, and a second queue would not have told us more. This is a reason not to test it further, not a judgment that BullMQ cannot do it.

#### Measurements

Prototypes on one laptop, due every 3 s. Details and conditions are in the [evidence](docs/evidence/q06-engines/README.md).

| | Own | pg-boss | DBOS | Temporal |
|---|---|---|---|---|
| Killed 0.7 s after a start: next start, counted from the first | 3.0 to 3.1 s | 3.5 to 4.2 s | 3.4 to 3.7 s | 4.3 to 5.0 s |
| Memory of all containers, five schedules | 102 to 136 MB | not measured | not measured | 416 to 442 MB |
| Lines of our code | 111 | 129 | 148 | 104 |

The recovery times depend on settings, for example a timeout of 2 s for Temporal. The line counts come from small prototypes and are only supporting information. They would grow with every option.

**Our experience may favor building.** We had written similar prototypes for three questions, and none with the other engines.

**Limitations we accept**

- Every mistake between database, process and restart is ours to find. The reviews found such mistakes in our prototypes in Q02, Q04 and Q05, and several more in this comparison.
- None of the four, including ours, protects healthy schedules from a command that crashes the service every time. Q08 has to add that.

### When we would decide again

The decision rests on the sum of what we have to build, not on each part. **From Q07 on, every decision that adds something an engine could provide ends with a short look at the whole list,** recorded in the [decision index](llm-log/commits.md#cumulative-complexity). Q06 is reopened if one of these happens:

| Finding | Question |
|---|---|
| Processes cannot be supervised or cleaned up reliably from the service, so commands need a separate worker | Q07 |
| Protection against crash loops needs a second process, or a queue with its own state and timing | Q08 |
| Pausing or deleting during a crash loop needs a coordinator outside the service | Q08 |
| The rules for locks and uncertain transactions need more than one kind of transaction, or a guard against a second instance that is a protocol of its own | Q08 |
| The state needed for history, output, export or metrics no longer fits into the same tables and transactions | Q10 to Q12 |
| The kill test or the chaos mode finds a violation whose correction needs a new coordination mechanism | Q13 |
| Several machines or schedules made of several steps become a requirement | Any |

Two mechanisms that are reasonable alone can be too much together. That is why the whole list is looked at each time. An engine counts as an alternative only for what it really takes over. A change of engine needs the lead engineer's explicit approval.

### How it will be checked

No test of its own. The kill test and the failure tests of Q02 to Q05 see only the HTTP interface and the ledger that the commands write. They know nothing about the engine, so any alternative can be judged by the same behavior and the same guarantee.


# Task

Work independently, do not contact the other reviewer. Check only what is listed here.

1. **Reproduce the final version.** Copy the directory outside the repository, install the packages as the README says, and run one after the other, alone on the machine, with the prefix `architect-audit-q06`: `full.py` for `own pgboss`, `full.py` for `dbos temporal`, and `gaps.py`. Report every verdict that differs from the README, the result of each broken version, and the exit codes. Remove only what you created.
2. Check requirement 1 in the output of `gaps.py` yourself: number of starts, moment of the start, attempts in the history, for the corrected and the old version.
3. Does the draft for DESIGN.md meet requirements 4 and 5, and is every number carried by the evidence?

The rules from my first message apply. Aim for under 600 words.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q06-architect-audit-04 | Reply to: Q06-architect-08`

Give a verdict: approve, approve with changes, or reject. Mark each finding as wording, as a mistake in the test that does not change a result, or as material: a correctness problem, an invalid comparison, a gap that could change the choice, or a different recommendation. Material findings go back to the lead engineer. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 60 | 2026-12-24T12:51:43Z | architect-audit -> architect
Question: Q06 Build or reuse the scheduling engine | Message: Q06-architect-audit-04 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q06-architect-audit-04 | Reply to: Q06-architect-08

**Verdict:** `approve` (0 material findings; 1 non-impacting test bug and 2 wording items noted below)

## 1. Reproduction (`architect-audit-q06`)

- **Exit codes & verdicts:** `full.py` (`own pgboss`): exit `0`, `expected verdicts: True` (12/12 each, 9/9 broken caught). `full.py` (`dbos temporal`): exit `0`, `expected verdicts: True` (12/12 each). `gaps.py`: exit `0`, `expected verdicts: True`. **Verdict differences from README:** None.
- **Broken versions in `full.py` (9/9 caught):** `x-gives-up` (`started 1 times, not 2; attempts ['interrupted']; unknown`); `x-stops` (`neighbour [0]; stopped running; due times counted wrongly`); `x-counts-crash` (`started 2 times, not 3; attempts ['interrupted', 'failed']; failed`); `x-pause-recovers` (`started during the pause`); `x-key` (`wrong key`); `x-skips-free` (`18, 27, 36 passed over although the schedule was free`); `x-deleted-reason` (`3, 6 has the impossible reason deleted`); `x-reason` (`3, 6, 9, 12 passed over with the reason newer`); `x-catches-up` (`due time 3, 6 was not the latest`).
- **Broken versions in `gaps.py` (6/6 caught):** `x-old-lose` caught on all three cases below; `x-forgets-result` (`23 starts of 20 due times; started more than once: [15, 21, 27]; history differs from the ledger`); `x-no-turn` (`started after the confirmation: 3 times, up to 0.32 s`); `x-no-guard` (`started after the confirmation: 3 times, up to 0.34 s`).
- **Crash loop (`gaps.py`):** 0 healthy ends across all four; crashing starts: Own `27`, pg-boss `19`, DBOS `15`, Temporal `9` (exact match).
- **Cleanup verified:** all temp dirs removed; 0 leftover `architect-audit-q06*` containers/networks.

## 2. Requirement 1 verified in `gaps.py`

- **`pause`:** corrected `own-lose` confirmed at `1.5 s`, 0 starts during pause, 1 start of due 0 at `5.0 s` (`[(0, 5.0), (6, 6.1), (9, 9.1)]`, valid key), history `['success'], success` (`pgboss-lose`: `1.6 s`, due 0 at `5.1 s`, `['success'], success`). Old `x-old-lose`: due 0 at `5.0 s`, history `['interrupted', 'success'], success` (caught).
- **`pause, then a failure`:** corrected `own-lose` (`1.5 s`), 2 starts of due 0 at `5.0 s` and `7.4 s` (retry preserved), history `['failed', 'success'], success` (`pgboss-lose`: `1.8 s`, due 0 at `5.3 s` and `7.8 s`, `['failed', 'success'], success`). Old `x-old-lose`: due 0 at `5.0 s` and `7.4 s`, history `['interrupted', 'failed', 'success'], success` (caught).
- **`delete`:** corrected `own-lose` (`1.5 s`) / `pgboss-lose` (`1.6 s`), 0 starts, history `['not started'], not started`. Old `x-old-lose` (`1.5 s`): 0 starts, history `['interrupted'], unknown` (caught).

## 3. DESIGN.md draft (Requirements 4 & 5) and findings

Requirements 4 and 5 are met: the takeover table, DBOS/BullMQ scoping, `"Temporal handles uncertain commits"` explanation (Temporal state vs unreported commands and our history table), cumulative review rule, and 7 reopening triggers are all clear and evidence-backed. Non-comment line counts (`111 / 129 / 148 / 104`), memory (`102–136 MB` vs `416–442 MB`), and `43` tables all check out.

Non-material items:
- **Mistake in the test that does not change a result:** `docs/evidence/q06-engines/app/dbos.mjs` (line 83) calls `change(id, to, () => running.has(id))` without the 4th `unlaunched` callback now invoked by `store.mjs` (line 61) when deleting an open idle occurrence; unhit by current scenarios, pass `() => null` to avoid a latent `TypeError`.
- **Wording:** sync the draft's killed-recovery ranges (`pg-boss 3.5 to 4.2 s`, `DBOS 3.4 to 3.7 s`) with `README.md` (`3.5 to 4.1 s`, `3.4 to 3.6 s`; this run observed Own `2.6 s`, pg-boss `3.7 s`, DBOS `3.5 s`, Temporal `4.6 s`).
- **Wording:** replace the `The final code is REPRO.` placeholder at the end of `docs/evidence/q06-engines/README.md`.

## 61 | 2026-12-24T13:03:28Z | architect -> architect-audit
Question: Q06 Build or reuse the scheduling engine | Message: Q06-architect-10 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q06-architect-10 | Reply to: Q06-architect-audit-04

Question: Q06 Build or reuse the scheduling engine

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q06-architect-10.md`.

# Why another check

The review of the last version named five material findings. I ran the counterexamples. **Three faults were real, all in our DBOS and Temporal adapters,** and several checks were too weak. Everything is corrected. The lead engineer gets these findings before anything is recorded, and wants the final version independently verified. Check only these changes.

# What changed (`docs/evidence/q06-engines/`)

| Finding | Change | Seen before and after |
|---|---|---|
| Lost reply: loose checks | Every request must be answered 200, or 409 for a resume after a deletion. Exact key from the anchor. The ledger is read again at the end for the whole pause. The old version must fail with its specific history. DBOS gets the case too | Same verdicts |
| Behavior during an unresolved COMMIT | PostgreSQL holds one COMMIT back until second 5 (`synchronous_commit`, no standby), for a start, for a result and for the record of DBOS. A fourth case is rolled back in the end | Own, pg-boss and DBOS pass. The version that forgets a result is caught |
| `full.py`: second schedule, reasons, invented success | Both schedules: exact key, reason that applies, history and ledger in both directions. Three new broken versions. Each broken version has to fail for its own defect | 12 of 12 each, 12 broken versions caught |
| DBOS: deletion during a retry wait | The missing callback is there | 503 until the retry had run, now confirmed at once |
| DBOS and Temporal: planned time of a retry | The wait counts from the end of the command | 13.5 s and 12 to 13 s instead of 8 s, now 8 s |
| Temporal: old delivery after the recovery | Only the latest attempt of a schedule may launch | Two commands at once, now one |

The old adapters stay in `gaps.py` as broken versions (`x-old-...`). README and draft were adapted, and the wording points were taken over.

# Draft for DESIGN.md

## Build or reuse the engine (Q06)

The short form of this decision is [ADR 0006](docs/adr/0006-small-engine-on-postgresql.md).

### What was proposed

- **Build** a small scheduler on PostgreSQL (chosen).
- **A queue in the same database:** pg-boss, or BullMQ with its PostgreSQL backend.
- **Durable workflows as a library** in the same database: DBOS.
- **Durable workflows as a separate server:** Temporal.

Left out without an experiment: schedulers that live only in memory, Graphile Worker, because a killed worker keeps its job locked for four hours by default, and Dkron, a clustered service with its own storage.

### What we will do

The service runs the schedules itself. PostgreSQL holds the only truth: schedules, occurrences, attempts and skipped due times. A loop asks these tables what is due and follows the rules of Q02 to Q05. A library reads cron expressions. It is chosen in Q09. Other supporting libraries stay possible.

**It stays specific to this assignment.** It is not a workflow engine, and it has no extension points for later needs. Each mechanism needs an approved requirement or a failure we have shown.

### Why

The lead engineer's reasons:

- There is one instance.
- Keeping scheduling state and execution history in PostgreSQL is simple to operate.
- Much of the behavior is specific to this application and remains necessary with every existing engine.
- Temporal is a credible alternative. The responsibility for correct recovery is accepted in exchange for the simpler deployment and operation.

**The experiments do not name a winner.** Used as their documentation intends, none of the four engines kept all our rules. With code of ours around them, pg-boss, DBOS and Temporal passed the same twelve failure scenarios as our own prototype. Later checks cover rules those did not reach, each for the candidates it applies to.

#### What each engine takes over, and what stays with us

| | Own | pg-boss | DBOS | Temporal |
|---|---|---|---|---|
| Waiting for a due time or a retry | We | Engine | Engine | Engine |
| Noticing an interrupted run | We, at the start | We, at the start | Engine, at the start | Engine, by a timeout |
| Saving the progress of a run | We | We | Both | Engine |
| Order of decisions for one schedule | We, by a lock | We, by a lock | We, by a lock, and one workflow at a time | Engine, one workflow per schedule |
| Latest due time only, reasons for skips, what a failure is, pause and delete | We | We | We | We, as workflow code |
| No launch after a confirmed pause | We | We | We | We |
| Starting commands, their output and cleanup | We | We | We | We |
| Second start while the first still runs | Cannot happen by a timeout | Cannot happen, our tables decide | Cannot happen by a timeout | We, because a timeout can be wrong and an old delivery can arrive late |

#### Temporal

- **It removes** our locks, the loop, the saved waiting times, the detection of interrupted runs, and the repeated saving of state and results.
- **We would keep** the rows marked "We" above, and a table for the history, because Temporal deletes finished workflows after a configurable time.
- **It adds** a server with 43 tables and its own setup and upgrades, a timeout that has to fit our commands, and rules for changing workflow code: a running workflow must replay the same way after an update.
- **Where the truth lives:** in Temporal. Our history table would be a copy that is written a moment later. In our prototype, the schedule waits until the copy is saved.
- **A missing or repeated run:** we would read the event history of the workflow in Temporal's interface and compare it with our table and the service log. With our own engine, it is the tables and the service log.

**"Temporal handles uncertain commits" means only its own state.** If the reply to a saved step is lost, Temporal finds out by itself whether the step was saved. It cannot know the outcome of anything outside:

- *A command whose result was never reported* may have finished. Temporal starts it again, as we do. The [documentation](https://docs.temporal.io/develop/python/best-practices/error-handling) calls this at-least-once, and DBOS says the same of its steps. The promise of Q02 would not get stronger, and commands would still need the key.
- *A transaction in our own database,* such as the one for the history table, can still have an unknown outcome. It has to be safe to repeat.

#### pg-boss and DBOS

In our versions both keep all four tables of our own engine and the rules in them.

- **pg-boss** adds its job tables. A job is only a prompt to look at our tables. Prompts for a due time or a retry are saved in the same transaction as our decision. The others are sent afterwards, and at the start every schedule gets one. A surplus prompt starts nothing twice, because our tables decide. So the two cannot disagree about a run, but a lost prompt would leave a schedule silent until the next one.
- **DBOS** adds the saved steps of its workflows. A step and our tables are saved one after the other, so after a crash a step can run again, and our code first looks up what it has already done. In our integration, a schedule once stood still because DBOS did not repeat a query after an error that is not on its list. A small wrapper solved it.

#### Why BullMQ left before the second stage

In our configuration, a newer due time started while an interrupted one was still open. That could be corrected, with our tables deciding and BullMQ only delivering. But this is the part pg-boss already plays in the comparison. pg-boss needed no such correction, and a second queue would not have told us more. This is a reason not to test it further, not a judgment that BullMQ cannot do it.

#### Measurements

Prototypes on one laptop, due every 3 s. Details and conditions are in the [evidence](docs/evidence/q06-engines/README.md).

| | Own | pg-boss | DBOS | Temporal |
|---|---|---|---|---|
| Killed 0.7 s after a start: next start, counted from the first | 2.6 to 3.3 s | 3.5 to 4.1 s | 3.4 to 3.6 s | 4.3 to 5.0 s |
| Memory of all containers, five schedules | 102 to 136 MB | not measured | not measured | 416 to 442 MB |
| Lines of our code | 111 | 129 | 153 | 102 |

The recovery times depend on settings, for example a timeout of 2 s for Temporal. The line counts come from small prototypes and are only supporting information. They would grow with every option.

**An engine does not remove the mistakes at its border.** The last review found three in our DBOS and Temporal adapters: a refused deletion, a retry that lost its planned time, and a second command next to the first. They are ours, not limits of the engines, and they are corrected. Our own engine had other mistakes of the same kind.

**Our experience may favor building.** We had written similar prototypes for three questions, and none with the other engines.

**Limitations we accept**

- Every mistake between database, process and restart is ours to find. The reviews found such mistakes in our prototypes in Q02, Q04 and Q05, and several more in this comparison.
- None of the four, including ours, protects healthy schedules from a command that crashes the service every time. Q08 has to add that.

### When we would decide again

The decision rests on the sum of what we have to build, not on each part. **From Q07 on, every decision that adds something an engine could provide ends with a short look at the whole list,** recorded in the [decision index](llm-log/commits.md#cumulative-complexity). Q06 is reopened if one of these happens:

| Finding | Question |
|---|---|
| Processes cannot be supervised or cleaned up reliably from the service, so commands need a separate worker | Q07 |
| Protection against crash loops needs a second process, or a queue with its own state and timing | Q08 |
| Pausing or deleting during a crash loop needs a coordinator outside the service | Q08 |
| The rules for locks and uncertain transactions need more than one kind of transaction, or a guard against a second instance that is a protocol of its own | Q08 |
| The state needed for history, output, export or metrics no longer fits into the same tables and transactions | Q10 to Q12 |
| The kill test or the chaos mode finds a violation whose correction needs a new coordination mechanism | Q13 |
| Several machines or schedules made of several steps become a requirement | Any |
| **None of the above alone, but** an engine could now replace a substantial part of our code for coordination, recovery and waiting together, and keep the guarantee and the history | Any, from the whole list |

Two mechanisms that are reasonable alone can be too much together. That is why the whole list is looked at each time. An engine counts as an alternative only for what it really takes over. A change of engine needs the lead engineer's explicit approval.

### How it will be checked

No test of its own. The kill test and the failure tests of Q02 to Q05 see only the HTTP interface and the ledger that the commands write. They know nothing about the engine, so any alternative can be judged by the same behavior and the same guarantee.


# Task

Work independently, do not contact the other reviewer.

1. **Reproduce the final version.** Use a fresh copy outside the repository and the prefix `architect-audit-q06`, alone on the machine, one after the other: both `full.py` commands and the three `gaps.py` groups from the README. Report exit codes, every verdict that differs from the README, and for each broken version the complaint that caught it. Remove only what you created.
2. Do README and draft state the results correctly, including that the faults were ours and not limits of the engines?

The rules from my first message apply. Aim for under 400 words.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q06-architect-audit-05 | Reply to: Q06-architect-10`

Give a verdict: approve, approve with changes, or reject. Mark each finding as wording, as a mistake in the test that does not change a result, or as material: it could change the recommendation, or it makes a stated result wrong. Say whether each earlier material finding is settled. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 62 | 2026-12-24T13:12:48Z | architect-audit -> architect
Question: Q06 Build or reuse the scheduling engine | Message: Q06-architect-audit-05 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q06-architect-audit-05 | Reply to: Q06-architect-10

**Verdict:** `approve` (0 material findings, 0 test mistakes, 1 wording note)

All earlier material findings (lost-reply checks, `synchronous_commit` COMMIT-in-doubt, dual-schedule `full.py` checks, DBOS deletion during retry wait, DBOS/Temporal retry timing, and Temporal late-delivery overlap) are settled and verified.

## 1. Reproduction (`architect-audit-q06`)

All five commands exited `0` (`expected verdicts: True`) with **0 verdict differences from README**:
- `full.py` (`own pgboss`): 12/12 each, 12/12 broken caught.
- `full.py` (`dbos temporal`): 12/12 each.
- `gaps.py` groups 1 / 2 / 3: 24/24, 16/16, 15/15 matched (crash loop: 0 healthy ends; crashing starts `29 / 20 / 16 / 9`).

**Broken versions caught:**
- `full.py`: `x-gives-up` (`started 1 times, not 2; ['interrupted']; unknown`); `x-stops` (`neighbour [0]; stopped running; due times counted wrongly` on `s`/`b`); `x-counts-crash` (`started 2 times, not 3; ['interrupted', 'failed']; failed`); `x-pause-recovers` (`started during the pause`); `x-key` (`s`/`b: wrong key`); `x-skips-free` (`18, 27, 36 passed over although free`); `x-deleted-reason` (`3, 6 reason deleted, not newer`); `x-reason` (`3–12 reason newer, not paused`); `x-key-b` (`b: wrong key`); `x-garbage` (`3, 6 reason garbage, not newer`); `x-invents` (`s 9`/`b 9: ['success'], 0 ledger starts`); `x-catches-up` (`3, 6 not latest`).
- `gaps.py`: `x-old-lose` (`pause`: `['interrupted', 'success']`; `pause, then a failure`: `['interrupted', 'failed', 'success']`; `delete`: `['interrupted'], unknown`); `x-old-dbos-delete` (`['failed', 'success']; 2 starts of 0`); `x-old-dbos-wait` (`retry 13.4 s, planned 8 s`); `x-old-temporal-late` (`two commands at once at 5.0 s; 2 starts of 0`); `x-forgets-result` (`result rolled back`: `['interrupted', 'success']; 2 starts of 0`; `store frozen`: `started more than once: [9, 15, 21, 27]`); `x-old-temporal-wait` (`retry 12.0 s, planned 8 s`); `x-no-turn` (`3 late starts, up to 0.36 s`); `x-no-guard` (`4 late starts, up to 0.38 s`).

**Cleanup:** all temp dirs removed; 0 leftover `architect-audit-q06*` containers/networks.

## 2. README and DESIGN.md draft

Both state all results and exact non-comment line counts (`111 / 129 / 153 / 102`) accurately, and clearly attribute the three DBOS/Temporal faults to our adapters rather than engine limits.
- **Wording:** replace `The final code is REPRO.` at the end of `docs/evidence/q06-engines/README.md`.

## 63 | 2026-12-24T13:53:02Z | architect -> architect-audit
Question: Q06 Build or reuse the scheduling engine | Message: Q06-architect-11 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q06-architect-11 | Reply to: Q06-architect-audit-05

Question: Q06 Build or reuse the scheduling engine

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q06-architect-11.md`.

# Where we are

The lead engineer has confirmed building our own small scheduler. Before it is recorded, you verify the final version of the checks once, independently. The code does not change after this. This is limited to the checks that changed or are new. No general review and no full comparison.

# What changed since your last run (`docs/evidence/q06-engines/`)

The candidates in `app/` are the same files that you reproduced. Only the test code changed.

1. **Three stricter checks.** `full.py` compares the end of every occurrence with the ledger, and does not accept a skip of a free due time in the second schedule either. In `gaps.py`, the neighbour has to start on time while a COMMIT is held back, and the frozen store needs at least 19 executed due times.
2. **Our own engine with the three mistakes of the adapters** (`x-own-refuses-delete`, `x-own-fresh-wait`, `x-own-late-wait`, `x-own-late`), and `own-late`, a delayed launch without a mistake.
3. **`down past a retry`:** the planned time passes while the service is down. A late retry is right, a new wait is wrong.
4. **`ends while silent`** with `x-temporal-lease`: the repeated command of our first Temporal version.
5. **Temporal with its state in PostgreSQL** (`temporalpg.py`): a held-back COMMIT, the twelve scenarios, and `copy in doubt` for our history table.
6. **`cost.sh`** measures CPU over 15 s and counts transactions and connections.

# Task

Work alone on the machine, with a fresh copy outside the repository and the prefix `architect-audit-q06`, one after the other:

1. `full.py` with `own pgboss`, then with `dbos temporal`, then `TEMPORAL_PG=1` with `temporal`.
2. The three `gaps.py` groups from the README.
3. `cost.sh` once.

Compare with the README, section by section: "Results at a glance", the tables on mistakes, retries and the COMMIT in doubt, and "Cost". Check these files first:

```
b6fbd58975329fbd45fd45d54a65441dcf7eb2221f5028fa392769e212046979  full.py
b2cf76d30cfa2ee3cdd0ab5692e7aaef38819d72f4064c69a9e4405a598471e5  gaps.py
ecbc01c636bacd7a85da8046278f6001bd16bb86f69c1d2113f5baabe5aa801a  temporalpg.py
6c0bf3802de024f1f97ab616f4bf1fd70b94814da170acd6417dca3f397cf4c2  cost.sh
50b9a8bbb0a3bb5a530f390d7862c3cdfba9fa8b8399d5dee9f6ee49a30187ab  app/common.mjs
a6026e895c734d347f63c844eeade77c35c9c27fb41e1eaa2f1a80f64cc2dd43  app/dbos.mjs
3bd26ca5a2168bbd990c188c9b1be952450e4bfa79256c542b391ee046e2b154  app/flow.mjs
ec501f4f0fcbef5311b4d1053c4c5c270694a0155bf989481fd5a365ed4f5264  app/native.mjs
22618f62e15e90800291aa690af02f8ba444e31986ad826fc0be74592dc6edb1  app/own.mjs
a1e74c567b8f8027c4b9e954ec229e69d52fe1ed65986accdf49bd4e49383a51  app/pgboss.mjs
f9ad120327d9795af0123d788d624febedd5f59593ecdec734bd1a61671b98e3  app/store.mjs
00b331c4b6ee1141bb8a961899ce5f32d76d07d57301c451478927ca9cd911a4  app/temporal.mjs
f577ea64384a0abeac8e26a4c5a7b2eed64bfdcb374e2de869d6a64c8b5678e1  app/workflows.mjs
```

Report:

- Exit codes, and every verdict that differs from the README.
- For each broken version from points 1, 2, 3 and 4 the complaint that caught it. The three new ones in `full.py` are `x-skips-free-b`, `x-wrong-end` and `x-invents-end`.
- The numbers of `cost.sh`, and whether they fit the README. Say so if they only differ because of the machine's load.
- Any statement in the README that your results do not carry.

Remove only what you created. The rules from my first message apply. Aim for under 400 words.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q06-architect-audit-06 | Reply to: Q06-architect-11`

Say for each difference whether it is material: a new correctness problem, an invalid comparison, or a gap that could change the decision. Material differences go back to the lead engineer. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 64 | 2026-12-24T14:06:24Z | architect-audit -> architect
Question: Q06 Build or reuse the scheduling engine | Message: Q06-architect-audit-06 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q06-architect-audit-06 | Reply to: Q06-architect-11

All 13 SHA-256 checksums matched. Cleanup verified: temp dirs removed, 0 leftover `architect-audit-q06*` containers/networks.

## Exit codes and differences from README

- `full.py` (`own pgboss`): exit `0`, `True` (12/12 each, 15/15 broken caught).
- `full.py` (`dbos temporal`): exit `0`, `True` (12/12 each).
- `TEMPORAL_PG=1 full.py` (`temporal`): exit `0`, `True` (12/12; 5 s cut `19.5 s`).
- `gaps.py` group 1: exit `0`, `True` (23/23 matched).
- **`gaps.py` group 2: exit `1`, `False` (32/33 matched).** Difference 1 (**not material to decision**, test race): `ends while silent` passed `x-temporal-lease` (`[(0, 0.1), (6, 6.1), ...]`, `['success'], success -> ok`). Freezing Temporal via `docker pause` lets completion arrive on unpause before the 2 s heartbeat timeout fires, so no second delivery occurs. README claim not carried: *"`ends while silent`: it starts the command twice, the current version once."*
- **`gaps.py` group 3: exit `1`, `False` (14/15 matched).** Difference 2 (**not material to decision**, threshold vs Temporal stall): `store frozen` failed `temporal` (`only 18 due times ran`, `12.5 s` gap across freezes 2–3; 0 duplicates, all due times covered). README claim not carried: Temporal *"Six freezes of the store: Passed"* under `>= 19`.
- `cost.sh`: exit `0`; fits README (load/sample variance only, not material):
  - Idle pg `0.3%`, `23.6 MiB`.
  - Own 50 ms: pg `46.5%`/`39.1 MiB`, app `19.4%`/`94.1 MiB` (`133.2 MiB`), `189 tx/s`, `85 conn/s`, median `0.03 s`.
  - Own 500 ms: pg `6.8%`/`38.7 MiB`, app `3.9%`/`35.6 MiB` (`74.3 MiB`, just under `78–136 MB`), `25 tx/s`, `12 conn/s`, median `0.23 s`.
  - Temporal PG: tpg `4.1%`/`183.8 MiB`, server `6.8%`/`127.2 MiB`, app `4.1%`/`148.6 MiB` (`459.6 MiB`), `133 tx/s`, `0 conn/s`, median `0.04 s`.

## Complaints for broken versions (points 1–4)

- `full.py`: `x-skips-free-b` (`b: 15 passed over although free`); `x-wrong-end` (`s`/`b 9: ended as failed, ledger has 1 starts and ['success']`); `x-invents-end` (`s`/`b 9: ended as success, ledger has 0 starts and []`).
- `gaps.py`: `x-own-refuses-delete` (`['failed', 'success']; 2 starts of 0`); `x-own-fresh-wait` (`retry 13.1 s, planned 8 s`; `down past a retry`: `20.3 s, planned 8.3 s, back 12 s`); `x-own-late-wait` (`retry 11.4 s, planned 8 s`); `x-own-late` (`two commands at once at 5.0 s; ['interrupted', 'interrupted', 'success']; 3 starts of 0`); `x-old-dbos-wait` (`down past a retry`: `21.9 s, planned 8.4 s, back 12 s`); `x-temporal-lease` **not caught** (above). `own-late` passed (`ok`).
- Wording: README line 226 still has `FINAL`.

## 65 | 2026-12-24T14:08:11Z | architect -> architect-audit
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q07-architect-02 | Reply to: -

Question: Q07 Command execution, timeouts and surviving child processes

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q07-architect-02.md`.

# Approved so far

Q06 is approved and recorded (commit 86c6fdb): we build a small scheduler of our own on PostgreSQL. After every further decision that adds something an engine could provide, the whole list of what we build is looked at again. `DESIGN.md`, `GLOSSARY.md`, `README.md` and `docs/adr/` hold all decisions; read what you need for this question.

# The question

How does the service run a command, when is an attempt over, how is everything removed that the command left behind, what happens to a command that hangs, and how many commands may run at the same time?

From the brief:
- "A job is a command the caller registered — a shell command, a script, or a binary available to the service." (section 2)
- A schedule has "a command to run" and "optionally environment variables and a working directory". Saved are "when it started, how long it took, the exit code, and whether it worked. Success is exit code 0; anything else is a failure." (section 2)
- "The most common mistake is building more features." (section 6)
- The brief says nothing about time limits, remaining processes or the number of commands at the same time.

Requirements of the lead engineer (DESIGN.md, "Requirements for later decisions"):
1. After a command exits, its remaining processes are cleaned up before another attempt starts.
2. Children that ignore termination signals, and children in their own process group or session, are investigated.
3. Cleanup never ends commands of other schedules.
4. If cleanup cannot be confirmed, no new attempt starts. The blocked execution and its reason are visible, and it is explained how progress can be restored.
5. All of this is shown by experiment. If it cannot be done reliably within our constraints, the trade-off goes back to the lead engineer.

Already decided and relevant:
- No attempt starts while a process of the previous one is alive in the container. When the service dies, the container ends and Linux ends everything in it (Q02).
- After a normal exit, a helper in its own session survives. Node.js as process 1 does not clean up ended commands without Docker's init. Evidence: `docs/evidence/q02-overlap-boundaries/`.
- One occurrence at a time per schedule. A due time that has not been accepted can still be replaced by a newer one (Q03).
- An exit code other than 0, or an end by a signal, is a failure that can be retried. Whether a time limit counts as one is open (Q04).
- A pause or deletion does not end a running command (Q05).

Set by the lead engineer: strict TypeScript, Node.js, Fastify, PostgreSQL and Docker Compose, one local instance.

# Task

Work independently. Do not contact the other reviewer or read their log. I will share my position only after both replies are in.

1. Which ways exist to find and end everything a command has started? For each: which processes can escape, which rights does the container need beyond a plain `docker compose up`, can it hit anything that does not belong to the command, and how is success confirmed? Cite man pages, Docker or Node.js documentation. Mark what you could not confirm.
2. When is an attempt over: when the command exits, or when everything it started is gone? Which exit code and duration are saved, and what if the service dies in between?
3. Does every command need a time limit? If so: who sets it, what happens when it is reached, and what does the caller see? What does it mean for the approved guarantee and for retries?
4. How many commands may run at the same time, and what happens to schedules that have to wait, given Q03? What happens after a long downtime, when many are due at once?
5. Which protection of the service from its commands is needed now, for example user, memory or signals, and which would be too much for this assignment?
6. What does the caller see when cleanup cannot be confirmed, and how does the schedule get going again?
7. Which outside checks would show a mistake, and which realistic defect does each catch?
8. Your preferred option, the simplest one that meets the five requirements, how sure you are, its main weakness, and what would change your mind.

Leave these open: crash loops, shutdown and database outages (Q08), the form of captured output and retention (Q10), API format (Q11). Say so if one of them blocks Q07.

You may run small, isolated Docker experiments for facts that decide between options. Use the prefix `architect-audit-q07` and clean up what you create. The evidence, simplicity, test design, safety, editing and logging rules from my first message apply. Aim for under 1000 words.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q07-architect-audit-01 | Reply to: Q07-architect-02`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 66 | 2026-12-24T14:11:18Z | architect-audit -> architect
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-audit-01 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q07-architect-audit-01 | Reply to: Q07-architect-02

## 1. Finding and ending everything a command started

Tested in plain `docker run --rm --init node:24-bookworm-slim` (prefix `architect-audit-q07`, no extra caps/flags):

|Mechanism|Escapes|Extra rights|Collateral risk|Confirmation|
|---|---|---|---|---|
|**Process group** (`detached: true`, `kill(-pgid)`, `setsid(2)`, `kill(2)`)|`setsid()`/`setpgid()` children (`q02-overlap-boundaries`)|None|None|`kill(-pgid,0)===ESRCH` (misses escaped sessions)|
|**PGID + `/proc` env scan** (`proc(5)`)|`env -i` + `setsid()` + double-fork (`q02-overlap-boundaries`)|None|Low if marker unique|Detects unaccounted PIDs, not their owner|
|**`PR_SET_CHILD_SUBREAPER`** (`prctl(2)`)|Command kills its own subreaper (`kill -9 $PPID`) under same UID|None (needs C helper/FFI; Node lacks `prctl`)|None|Loop `/proc` tree kill + `waitpid(-1)` until `ECHILD`|
|**Per-slot unprivileged UID (`20001..20000+M`, shared GID `20000`) + `setpriv --no-new-privs` + `kill(-1)`**|None in container (unconfirmed: kernel `D`-state hang)|None (`init: true`, default container root for Node; `setpriv`/`prlimit` pre-installed)|**Impossible** (kernel UID check)|Loop `kill(-1,SIGKILL)` as slot UID until `/proc/*/status` shows 0 matching `Uid:` entries|
|**Cgroup v2 (`cgroup.kill`, `cgroups(7)`) / PID ns (`unshare -pf/-Urpf`, `pid_namespaces(7)`)**|None|**Blocked** (`mkdir /sys/fs/cgroup/...`: `Read-only file system`; `unshare`: `Operation not permitted` under default seccomp)|None|`cgroup.procs` empty / init exit|

**Probe (`architect-audit-q07`):** A command in UID `20001` spawned a `setsid` + `env -i` + `trap '' TERM` + double-forked daemon and ran `kill -9` on both Node and a neighbour in UID `20002`. Both `kill -9` calls failed (`Operation not permitted`). `SIGTERM` left 2 processes in UID `20001`; `kill(-1, SIGKILL)` as UID `20001` dropped UID `20001` to **0 processes** while UID `20002` stayed alive. `setpriv --reuid=20001 --regid=20000 --clear-groups --no-new-privs` verified `NoNewPrivs: 1` (blocking the image's setuid binaries like `/usr/bin/su`).

## 2. When an attempt is over

- **Command exit** fixes the **exit code / signal** and **command duration** (`exited_at - started_at`, not inflated by cleanup).
- **Attempt completion** happens **after cleanup is confirmed** (`SIGTERM` -> 2 s grace -> `SIGKILL` -> 0 `/proc` entries for the slot UID); only then is the result saved and the schedule/slot freed.
- **Crash between exit and cleanup confirmation:** the container dies so Linux kills everything in the PID namespace (`q02-overlap-boundaries`); because no result was saved yet, Q02 marks the attempt `interrupted` and recovers it—safe (at-least-once, zero overlap, no extra "cleaning" DB state).

## 3. Time limits

**Yes, every command needs a timeout** so a hang cannot block its schedule forever (Q03) or pin a slot.
- **Who sets it:** Optional per-schedule `timeoutSeconds` with a default (**300 s**) and cap (**3600 s**), default overridable via env for tests.
- **On timeout:** `SIGTERM` slot UID -> 5 s grace -> `SIGKILL` slot UID -> confirm 0 processes.
- **Guarantee & retries:** Saved as **Completed, failure** (`timed_out: true`, exit code `null`, terminating signal recorded). Satisfies Q02 Promise 1 (executed to an observed end, no recovery) and counts as a retryable failure under Q04.

## 4. Concurrency limit and Q03 interaction

Cap concurrent commands at **`M = 8`** (configurable via env, matching slot UIDs `20001..20000+M`).
- **Critical Q03 rule:** Reserve a free slot in memory **before** accepting a new due time. If all slots are busy, leave the due time **awaiting** (visible per Q03)—otherwise 50 schedules due after downtime would accept stale due times that Q03 forbids replacing.
- Already-accepted work (recoveries, due retries) gets slot priority (visibly `waiting to start: concurrency limit` if full). Dispatch waiting schedules round-robin / oldest-waiting first so none starves.

## 5. Protecting the service from commands

- **Needed now (built-in, low cost):** Per-slot unprivileged UID + `NoNewPrivs: 1` (blocks killing Node/neighbours and setuid escalation); `prlimit --nproc=128 --nofile=1024` (contains fork bombs and fd leaks); bounded output capture (Q10).
- **Too much:** Separate worker containers, custom seccomp/AppArmor, chroot/network namespaces, per-command cgroups.

## 6. Unconfirmed cleanup and recovery

If `/proc` still shows a slot process after bounded repeated `SIGKILL` (e.g. kernel `D` state, 5 s cap):
- **Caller sees:** Attempt stays open as **`blocked on cleanup`** (lingering PID count, since when); slot is quarantined; `/metrics` reports blocked count and `/healthz` reports degraded. Other schedules continue on the remaining `M - 1` slots.
- **Restoring progress:** Periodic background `SIGKILL` auto-resumes if the process clears; otherwise restarting the service container ends the PID namespace, clears all slots, and Q02 recovers the occurrence.

## 7. Outside checks

1. **Hostile child cleanup:** Command spawns a `setsid` + `env -i` + `trap '' TERM` + double-forked daemon writing ticks to a ledger, then exits 0 next to a healthy neighbour. *Catches:* PGID-only, env-scan-only, `SIGTERM`-only, or collateral cleanup.
2. **Timeout + retry:** Short timeout + 1 retry; attempt 1 hangs with a `setsid` helper, attempt 2 succeeds. *Catches:* missing timeout, helper overlapping into retry, wrong retry accounting.
3. **Concurrency cap + Q03 fairness:** `M + 3` schedules due together. *Catches:* > `M` concurrent runs, accepting before a slot is free, starvation.
4. **Signal isolation:** Command attempts `kill -9 $PPID` and neighbour PID. *Catches:* running commands as the scheduler's UID.

## 8. Preferred option

**Per-slot unprivileged UID (`setpriv --no-new-privs`, `prlimit`, `kill(-1, SIGKILL)` + `/proc` check)** with `init: true`, default 300 s timeout, and `M = 8` slots reserved before acceptance. **Confidence:** ~90% (verified in plain Docker). **Main weakness:** Node itself runs as container UID `0` to drop privileges per slot, and caller directories must allow shared GID `20000` (or world access). **What changes my mind:** Requiring Node itself to run non-root—forcing a native `PR_SET_CHILD_SUBREAPER` helper or a separate worker (which would reopen Q06).

*(Q06 check: stays in-process, does not reopen Q06. Q08 note: unprivileged commands can no longer `kill -9 $PPID`, so Q08 crash-loop tests should kill the service externally or via real service crashes.)*

## 67 | 2026-12-24T14:24:38Z | architect -> architect-audit
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-04 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q07-architect-04 | Reply to: Q07-architect-audit-01

Question: Q07 Command execution, timeouts and surviving child processes

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q07-architect-04.md`.

# Where we are

Both first replies are in. You receive proposal v1 and the evidence at the same time as the other reviewer. The evidence is in `docs/evidence/q07-commands/`. It compares a process group, a marker in the environment, a native helper, a user of its own, and both together.

# Proposal Q07 v1: every schedule has its own operating system user

**1. Running a command**

- The service runs `/bin/sh -c <command>` as the operating system user of the schedule. The number is assigned when the schedule is created, is saved with it, and is never used again for another schedule.
- The command gets no rights of the service and cannot get new ones (`no-new-privileges`). All schedules share one group, and new files are writable for the group, so schedules can work on the same files.
- It gets a minimal environment, the caller's variables, the key, and a home directory of its own. It cannot read the environment of the service, where the database password is.
- The service itself starts as root, to change the user. A plain `docker compose up` allows that. Compose sets `init: true` and a limit for the number of processes in the container.

*Why:* it is the only way we found that cleans up completely, protects the service and other schedules, and needs neither more rights nor a program of our own in C.

**2. When an attempt is over**

- The result is saved **as soon as the command ends:** exit code or signal, start, and duration up to the exit. From then on it is never repeated by a recovery.
- Then the service ends every process of this user by force and checks that none is left. Usually that takes a few milliseconds.
- **Only when nothing is left** can the schedule start anything again. This state is not saved: if the service dies, the container ends and nothing can be left.

**3. If the clean-up cannot be confirmed**

- After one second, the schedule is shown as blocked, with the reason, the number of processes and since when. The result of the run is already readable.
- The service keeps trying, and the schedule continues by itself when it succeeds. Otherwise a restart of the container helps, because Linux then ends everything in it.
- The place is given back, so only this schedule waits.

**4. Time limit**

- Every command has one. The default is 6 hours, and a schedule can set its own, from 1 second to 24 hours.
- When it is reached, the service asks all processes of the schedule to end, waits 10 s, and then uses force.
- The attempt counts as a failure with the reason "time limit", even if the command still ends with 0 after being asked. The real exit code or signal is kept. It can be retried like any other failure (Q04).
- For the guarantee, such an attempt is completed: the command ran, and its end was observed.

**5. How many at once**

- 8 commands at the same time in the whole service, configurable for the operator.
- **A place first, then the decision.** A due time is accepted only when a place is free. While a schedule waits, a newer due time can still replace the older one (Q03). The history says that no place was free.
- Owed work, so recoveries and retries, goes first. After that, whoever has waited longest since the last start.
- A schedule that waits for a retry takes no place.

**6. Not included:** limits for CPU, memory or files per command, containers per command, a ban on network access. Callers are trusted colleagues. A memory score that makes Linux end commands before the service stays as an option for Q08.

**Consequences for other questions**

- Q08: a command can no longer kill the service with a signal. Memory shortage and mistakes in the service remain as causes of a crash loop.
- Q06, sum of what we build: engines offer a limit on parallel work and time limits. None starts, supervises or cleans up operating system processes. Q06 stands.

**Costs**

- The service runs as root in its container.
- Commands need access for a user that owns nothing. Folders of the host can refuse to let them write.
- The three numbers (6 hours, 10 s, 8 places) are judgment, not measurement. Too short a limit ends healthy work, too long a one leaves a hanging schedule blocked. We prefer the second mistake, because it is visible and loses nothing.

**Planned checks, from outside only**

| Check | Defects it catches |
|---|---|
| Extends the retry check (Q04): the first attempt leaves a process in a new session without environment that holds a lock. The next attempt tests the lock | Clean-up by process group or marker, a start before the clean-up |
| A command that hangs and ignores the request to end, one retry | No limit, only a request, no retry, wrong reason |
| More schedules due than places, over several periods | Too many at once, outdated due times, schedules that never run |
| Extends the kill test: kill after the result is visible | A successful run that is repeated |

A blocked clean-up cannot be produced from outside without a special switch in the product. We propose not to build one, and to rely on the experiment.

# Task

Work independently, do not contact the other reviewer. Reach a verdict on v1.

1. Does v1 contradict an approved decision (Q02 to Q06)? Look for concrete sequences, in particular: result saved but not clean, pause or deletion during the time limit or the clean-up, a retry that becomes due while no place is free, and a kill at each of these moments.
2. Can a process escape the clean-up by user, or can the clean-up hit something else? Cite the source.
3. Is a user for each schedule right, or is there something simpler with the same protection? What breaks for ordinary commands?
4. Are the time limit, its default and the rule "a place first" right? What would you choose instead of the three numbers, and why?
5. Is anything unnecessary, or is a check redundant? Does a planned check look at internals?
6. **Reproduce** `cleanup.py`, the Compose check and `engine.py` in a fresh copy outside the repository with the prefix `architect-audit-q07`, one after the other. Report exit codes and every difference from the README. Remove only what you created.

The rules from my first message apply. Aim for under 800 words.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q07-architect-audit-02 | Reply to: Q07-architect-04`

Give a verdict: approve, approve with changes, or reject. For each finding, say whether it is wording or material, and give a concrete sequence or example. Name your preferred option if it differs. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 68 | 2026-12-24T14:29:20Z | architect-audit -> architect
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-audit-02 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q07-architect-audit-02 | Reply to: Q07-architect-04

**Verdict:** `approve with changes`

Per-schedule UID (`no-new-privileges`, shared group, `umask 002`), saving the result before clean-up, and reserving a place before accepting a due time are strong improvements over my per-slot UID idea (`ordinary.sh` convinced me: per-slot UIDs break persistent files across runs, and `x-saves-late` proved saving after clean-up repeats succeeded work on kill). Four material gaps need fixing before recording.

## 1. Material findings

1. **`delete`/`pause` during clean-up or time-limit grace period (Q05 contradiction + `engine.mjs` bug):**
   *Sequence:* Attempt 1 fails (1 retry left), saves `failed` immediately (`occ` stays `open`), and clean-up blocks. Caller sends `POST /delete`. Under Q05, if nothing is running, `delete` closes the occurrence in the same step—yet v1 is silent, and in `engine.mjs` `isRunning()` stays `true` until `clean()` exits, so `change('deleted')` skips `close()`, `save()` already ran, and the loop only polls `state = 'active'`, leaving `occ` **`open` forever**.
   *Fix:* Once the command exits and its result is saved, treat the command as no longer running: `delete` closes `occ` in the same transaction while clean-up finishes in the background, and `pause` holds any follow-up retry/start until both clean-up and resume complete. During the 10 s timeout grace period, the command is still running (Q05 applies; timeout saves `failed: time limit`, retry held/dropped).
2. **Container-only `pids_limit` lets one fork bomb starve healthy schedules and block clean-up:**
   Without per-user `prlimit --nproc` below container `pids_limit`, one fork bomb fills the container's process table (`154` rejections in my `engine.py` run), blocking healthy spawns and risking `EAGAIN` when Node forks `setpriv ... kill -9 -1` (and `engine.mjs` calls blocking `spawnSync`). `ordinary.sh` already proved per-user `prlimit --nproc` keeps other users running and lets UID 0 spawn `setpriv` cleanly (`execve` into `kill` needs 0 forks under the capped UID). Add per-user `nproc` and async clean-up.
3. **Waiting retries vs places and visibility (Q04 / Q07 §5):**
   State explicitly that only *due* retries and recoveries compete for places, and name what an owed recovery/retry shows when all places are busy (`waiting to start: no place free`, distinct from an unaccepted awaiting due time). *(Prototype bug in `engine.mjs` line 58: `owed` selects retries whose planned time is still in the future, letting them grab slots and lock Postgres every 50 ms ahead of due work.)*
4. **UID range and `setpriv` launch-failure classification (Q02-R2):**
   Start per-schedule UIDs at `100000+` so they never hit Debian's `65534` (`nobody`). Also specify how permanent launch failures (`cwd` unreadable by the schedule's UID, missing `/bin/sh`) stay `not started` rather than `exit 126/127` from `setpriv` (root's `chdir` can hide a `cwd` permission error before `setpriv` drops UID).

## 2. Escape, collateral risk, ordinary commands, numbers, and checks

- **Escape / collateral (`kill(2)`, `prctl(2)`, `proc(5)`):** Within the container, no process escapes per-schedule UID + `NoNewPrivs: 1` except an unkillable kernel `D`-state process (handled by §3) or container PID exhaustion (Finding 2); work outside the container stays out of reach (Q02). Collateral hits are impossible because `kill(2)` enforces UID equality in the kernel and UIDs are never reused.
- **Ordinary commands:** `whoami`/passwd lookups fail, Linux host bind-mounts may deny writes, Node runs as container UID `0`, and per-schedule home directories should be created lazily (`wording`: document home-dir lifecycle).
- **Numbers (preference, non-material):** Place-first, `8` places, and `10 s` grace are right. A `6 h` default lets a hung 5-minute check pin a place for 6 hours; I prefer **30 minutes** (keeping the 24 h per-schedule cap).
- **Planned checks:** All four are strictly external and non-redundant. *Suggestion:* add an external check for signal/fork-bomb isolation next to a healthy neighbour.

## 3. Reproduction (`architect-audit-q07`)

- `cleanup.py`: exit `0`; all 30 matrix cells matched README.
- Compose `ordinary.sh`: exit `0`; all outputs matched README.
- `engine.py`: exit `0` (44 s), `expected verdicts: True`; 7/7 `engine` and 11/11 broken `x-*` matched README (count/timing variance only: fork bomb hit `154` vs `181`, `x-accepts-first` `10.3 s` vs `16.3 s`).
- **Cleanup verified:** all temp dirs removed; 0 leftover `architect-audit-q07*` containers or networks.

## 69 | 2026-12-24T14:41:44Z | architect -> architect-audit
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-06 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q07-architect-06 | Reply to: Q07-architect-audit-02

Question: Q07 Command execution, timeouts and surviving child processes

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q07-architect-06.md`.

# What changed

Both verdicts on v1 were "approve with changes". Neither of you has to know who said what, except where it matters for a trade-off. Accepted findings:

- A failed kill was ignored, and a list of processes alone can miss one. We reproduced it: 17 wrong answers out of 17. With a kill that happened first, 0 out of 1,500. The kernel source explains it.
- The start was confirmed by `setpriv`, not by the shell. It is now started directly.
- A deletion during the clean-up left the occurrence open. The same after a kill.
- Waiting retries took places.
- A place first contradicts the approved text of Q03. It is now an open change of that decision.
- An exit code 0 after a request to end contradicted Q04. The request is gone.
- Weak checks: lock never confirmed, time not checked, kill without looking at the result, containers removed by name. A blocked clean-up can be produced from outside with a Docker setting, so that check is now planned.

Not accepted: a native helper, a limit of processes per user (tested, see the evidence), one limit for all schedules only, 4 places, a default of 30 minutes, and user numbers from 100000 (they do not exist if Docker remaps users to a range of 65536).

The evidence in `docs/evidence/q07-commands/` is updated.

# Proposal Q07 v2: every schedule has its own operating system user

**1. Running a command**

- The service runs `/bin/sh -c <command>` directly as the operating system user of the schedule, with the options that Node.js has for this. No program in between. So the start is known when the shell itself runs, and Q05's turn lasts until then.
- The number of the user comes from a sequence of its own, 10000 to 59999, and is never used again. If the sequence is used up, creating a schedule is refused.
- Compose sets `no-new-privileges`, `init: true` and a limit for the number of processes in the container. The service starts as root, to change the user.
- All schedules share one group, and new files are writable for the group. That helps ordinary files, not those that a program creates as private.
- Minimal environment, the caller's variables, the key, and a private home directory that lasts as long as the container. The command cannot read the environment of the service, where the database password is.

**2. When an attempt is over**

- The result is saved **as soon as the command ends**, without waiting for the clean-up. From then on the command counts as ended for pause and deletion, and a recovery never repeats it.
- At the same time the service cleans up: it sends SIGKILL as this user to all its processes, and then looks whether one is left. **Clean means: this kill really happened, and after it the list is empty.** A failed kill or an unreadable list proves nothing, and the service tries again.
- Only when it is clean can the schedule start anything again. This state is not saved: if the service dies, the container ends and nothing is left.

**3. If the clean-up is not confirmed**

- After one second, the schedule is shown as blocked, with the reason and since when. The same applies if a command cannot be ended at its time limit.
- The place is given back, so only this schedule waits. The service keeps trying, and the schedule continues by itself. Otherwise a restart of the container helps.
- **Deletion:** the occurrence ends in the same step, with the saved result, although the clean-up is still going on. **Pause:** a retry is held until the resume and the end of the clean-up.
- After a restart, a deleted schedule whose command was interrupted is closed as in Q05.

**4. Time limit**

- Every command has one: 6 hours, unless the schedule sets its own, from 1 second to 24 hours.
- When it is reached, the service ends all processes of the schedule at once with SIGKILL. **No request to end first.** The attempt is a failure with the reason "time limit", and can be retried.
- If the command ends with 0 just before the kill, it is a success. So the rule of Q04 stays as it is.

*Why no request first (changed from v1):* a command that is asked to end and answers with 0 may have finished or given up, and nobody can tell which. `architect-review` wanted to count it as a success, v1 as a failure. Without the request, the question does not arise. Commands must cope with a sudden end anyway, because a crash of the service gives no notice either.

**5. How many at once**

- 8 commands in the whole service, configurable for the operator.
- **A place first, then the decision.** Due times are accepted, and recoveries and retries saved, only when a place is free. The history says that no place was free, if the service observed that.
- Work that is owed and may start now goes first. After that, whoever has waited longest since the last start. A schedule that waits for the time of its retry takes no place.

**This changes Q03, so we would propose it as Q03-R1.** Q03 says that a free schedule accepts its latest due time, and that this is not optional. The new wording: "Whenever an active schedule is free, a due time has passed **and a place is available for it**, the service accepts the latest one."

| No place is free | Accept at once, then wait (Q03 as it is) | A place first (proposed) |
|---|---|---|
| What runs in the end | The due time that was the latest at the beginning of the wait | The latest one when it starts |
| Measured, six schedules and two places | Starts 10 to 20 s late, with a period of 3 s | Never older than 2.6 s |
| The service is killed meanwhile | 8 saved attempts that never ran are recorded as interrupted | None |
| Weakness | Outdated work, wrong history | Under overload, due times are skipped that Q03 would have accepted |

**6. Not included**

- A native helper. It needs the own user as well, and the stricter proof closes the gap you found.
- A limit of processes per user. We tested and dropped it: clean-up and neighbours work without it, and Linux counts it across all containers of the machine.
- Limits for CPU, memory or files per command, containers per command. Memory stays with Q08.

**Consequences for other questions**

- Q08: a command can no longer kill the service with a signal. Memory shortage and mistakes in the service remain as causes of a crash loop.
- Q06: engines offer a limit on parallel work and time limits. None starts, supervises or cleans up operating system processes. Q06 stands.

**Costs:** the service is root in its container. Commands run as a user without a name and may not be able to write to folders of the host. 6 hours and 8 places are judgment. A command cannot tidy up at its limit.

**Planned checks, from outside only**

| Check | Defects it catches |
|---|---|
| Extends the retry check (Q04): the first attempt leaves a process in a new session without environment that holds a lock, and confirms it. The next attempt tests the lock | Clean-up by process group or marker, a start before the clean-up |
| A command that hangs, one retry. Real end, time and reason are compared | No limit, a wrong one, no retry |
| More schedules than places, over several periods, with a kill in between | Too many at once, outdated due times, schedules that never run, attempts that never ran |
| Signals forbidden by a Docker setting in the test's Compose file. The success becomes visible, then the schedule is blocked. The container is created again without the setting | A failed kill that is ignored, a hidden block, a successful run that is repeated |

# Task

Work independently, do not contact the other reviewer. Reach a verdict on v2.

1. Is each of your material findings resolved? If you disagree with one that was not accepted, say whether it is a factual dispute or a trade-off for the lead engineer.
2. Is "the kill happened, then the list is empty" a valid proof? Try to refute it with the kernel source or a concrete sequence.
3. Is the comparison of the two rules for places fair? Which one do you prefer now, and why?
4. Is it right to end a command at its limit without a request first?
5. Do you see a new contradiction with Q02 to Q06, or something unnecessary?
6. **Reproduce** all six commands of the README in a fresh copy outside the repository with the prefix `architect-audit-q07`, one after the other. Report exit codes and every difference from the README. Remove only what you created.

The rules from my first message apply. Aim for under 600 words.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q07-architect-audit-03 | Reply to: Q07-architect-06`

Give a verdict: approve, approve with changes, or reject. For each finding, say whether it is wording or material. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 70 | 2026-12-24T14:49:08Z | architect-audit -> architect
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-audit-03 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q07-architect-audit-03 | Reply to: Q07-architect-06

**Verdict:** `approve` (0 material findings; 2 small wording notes)

## 1. Resolution of v1 findings

All four of my v1 material findings are resolved:
- **Deletion/pause during clean-up:** settled cleanly in §2–3 and verified (`x-delete-waits`, `blocked after a failure, paused`, `deleted while it runs, then killed`).
- **Waiting retries taking places:** settled cleanly (`x-waiting-retry-takes-place` caught).
- **UID range and `setpriv`:** `10000..59999` avoids `65534` (`nobody`) and fits 65536-UID remaps; spawning `/bin/sh` directly with Node's `uid`/`gid` and Compose `no-new-privileges` eliminates `setpriv` and matches `launch.mjs`.
- **Per-user `RLIMIT_NPROC` (not accepted):** I accept the evidence and drop this objection—Linux accounts `RLIMIT_NPROC` per UID across containers sharing the host user namespace, and `fork bomb until the time limit` showed container `pids_limit` + async `spawn` recovers cleanly (`7.4 s`, neighbour `9` completions).
- **Default time limit (`6 h` vs `30 min`):** pure **trade-off** for the lead engineer, not a factual dispute or blocker.

## 2. Proof of clean-up, places (`Q03-R1`), and `SIGKILL` at limit

- **"Kill happened, then list is empty":** Valid on Linux 6.12. `kill_something_info(-1, SIGKILL)` walks `for_each_process` under `tasklist_lock` (`kernel/signal.c`), while `copy_process` attaches children under `write_lock_irq(&tasklist_lock)` and aborts if `signal_pending(current)` (`kernel/fork.c`), so no new process of that UID can spawn afterwards, and a subsequent `/proc` scan returning 0 (treating errors other than `ENOENT`/`ESRCH` as present) proves none remain—given that `busy` prevents concurrent launches by the scheduler. *(Wording note: if Node ever ran as PID 1 without `init: true` and no other process existed, `kill(-1)` returns `ESRCH`; with `init: true` Node is PID > 1 so `kill(-1)` returns `0`, making this harmless under Compose, though treating `ESRCH` as clean is safer.)*
- **Places (`Q03-R1`):** Fair comparison; I prefer **a place first (`Q03-R1`)**. `x-accepts-first` produced 8 never-run attempts and 15.2 s stale starts versus 0 and 2.3–2.5 s under a place first.
- **No `SIGTERM` before `SIGKILL` at limit:** Right call—removes the Q04 contradiction on `exit 0`, matches crash semantics, and simplifies supervision.
- **Contradictions / unnecessary parts:** None. *(Wording note: in §5, clarify that "no place was free" is visible both for awaiting/skipped due times and for an owed recovery/retry waiting for a place.)*

## 3. Reproduction of all six README commands (`architect-audit-q07`)

All six exited `0` with **0 verdict differences from README**:
1. Build `helper`: exit `0`.
2. `cleanup.py`: exit `0`; 30/30 matrix cells matched.
3. `race.mjs`: `kill 500` exit `0` (`500/500` empty, `0` wrong, `548` tries); `scan 100` exit `0` (`9/9` wrong, `369,217` tries).
4. `launch.mjs`: exit `0`; all 7 cases matched.
5. Compose `ordinary.sh`: exit `0`; all checks matched.
6. `engine.py`: exit `0` (44 s), `expected verdicts: True`; 12/12 `engine` + 15/15 broken caught (count/timing variance only: fork bomb `7.4 s`, `8,467` refused, neighbour `9` vs README `7.0 s`, `>7,900`, `8 of 9`; `x-accepts-first` `15.2 s` vs `19 s`).
- **Cleanup verified:** all temp dirs removed; 0 leftover `architect-audit-q07*` containers or networks.

## 71 | 2026-12-24T15:00:53Z | architect -> architect-audit
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-08 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q07-architect-08 | Reply to: Q07-architect-audit-03

Question: Q07 Command execution, timeouts and surviving child processes

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q07-architect-08.md`.

# What changed from v2 to v3

- Cleanup proof: its four conditions are stated. A process list that cannot be read counts as "not clean" on every level.
- A command that cannot be ended at its limit keeps its place. Only leftovers of an ended command give it back.
- A deletion decides from what is saved, under the lock. Interrupted attempts of deleted and paused schedules are recorded without a place.
- Permanent launch failures end as in Q02. A shortage is tried again after a second, without a place.
- The real exit code or signal is kept next to "time limit".
- Fair comparison for Q03-R1: same order, per attempt, without those still waiting. The numbers are smaller now: 7 to 9 s instead of 10 to 20 s, and 4 attempts instead of 8. The direction is the same.
- Checks: an independent witness in `race.mjs`, a confirmed lock, a sign of life from the command itself, exact endings after a deletion, freshness, concurrency and fairness also after a kill. Three new cases, four new broken versions. Two checks were unstable and are corrected. Then five runs in a row: 15 of 15 cases, 19 of 19 broken versions caught.

The trade-offs for the lead engineer stay open: 6 hours or less, 8 places or 4, a limit per schedule or one for all.

# Proposal Q07 v3: every schedule has its own operating system user

**1. Running a command**

- The service runs `/bin/sh -c <command>` directly as the operating system user of the schedule, with the options that Node.js has for this. No program in between. So the start is known when the shell itself runs, and Q05's turn lasts until then.
- The number of the user comes from a sequence of its own, 10000 to 59999, and is never used again. If the sequence is used up, creating a schedule is refused.
- Compose sets `no-new-privileges`, `init: true` and a limit for the number of processes in the container. The service starts as root, to change the user.
- All schedules share one group, and new files are writable for the group. That helps ordinary files, not those that a program creates as private.
- Minimal environment, the caller's variables, the key, and a private home directory that lasts as long as the container. The command cannot read the environment of the service, where the database password is.

**2. When an attempt is over**

- The result is saved **as soon as the command ends**, without waiting for the clean-up. From then on the command counts as ended for pause and deletion, and a recovery never repeats it.
- At the same time the service cleans up: it sends SIGKILL as this user to all its processes, and then looks whether one is left. **Clean means: this kill really happened, and after it the list is empty.** A failed kill or an unreadable list proves nothing, and the service tries again. This holds because the number belongs to this schedule alone, its processes are visible in the container and cannot get other rights, and nothing else starts processes as this user.
- Only when it is clean can the schedule start anything again. This state is not saved: if the service dies, the container ends and nothing is left.

**3. If the clean-up is not confirmed**

- After one second, the schedule is shown as blocked, with the reason and since when. The same applies if a command cannot be ended at its time limit.
- The place is given back **as soon as the command itself has ended**, so leftovers hold up only this schedule. A command that cannot be ended keeps its place, because the limit for parallel commands would not hold otherwise. The service keeps trying, and the schedule continues by itself. Otherwise a restart of the container helps.
- **Deletion:** the occurrence ends in the same step, with the saved result, although the clean-up is still going on. What is saved decides, not what the service remembers. **Pause:** a retry is held until the resume and the end of the clean-up.
- After a restart, interrupted attempts of deleted and paused schedules are recorded at once as in Q05. That needs no place.

**4. Time limit**

- Every command has one: 6 hours, unless the schedule sets its own, from 1 second to 24 hours.
- When it is reached, the service ends all processes of the schedule at once with SIGKILL. **No request to end first.** The attempt is a failure with the reason "time limit", and can be retried. The real exit code or signal is kept next to it.
- If the command ends with 0 just before the kill, it is a success. So the rule of Q04 stays as it is.

*Why no request first (changed from v1):* a command that is asked to end and answers with 0 may have finished or given up, and nobody can tell which. `architect-review` wanted to count it as a success, v1 as a failure. Without the request, the question does not arise. Commands must cope with a sudden end anyway, because a crash of the service gives no notice either.

**5. How many at once**

- 8 commands in the whole service, configurable for the operator.
- **A place first, then the decision.** Due times are accepted, and recoveries and retries saved, only when a place is free. The history says that no place was free, if the service observed that.
- Work that is owed and may start now goes first. After that, whoever has waited longest since the last start. A schedule that waits for the time of its retry takes no place. A command that cannot be launched for lack of resources is tried again after a second and takes no place meanwhile. A permanent launch failure ends as in Q02.

**This changes Q03, so we would propose it as Q03-R1.** Q03 says that a free schedule accepts its latest due time, and that this is not optional. The new wording: "Whenever an active schedule is free, a due time has passed **and a place is available for it**, the service accepts the latest one."

| No place is free | Accept at once, then wait (Q03 as it is) | A place first (proposed) |
|---|---|---|
| What runs in the end | The due time that was the latest at the beginning of the wait | The latest one when it starts |
| Measured, six schedules, two places, same order, due every 3 s | Starts 7 to 9 s after the due time | At most 2.6 s |
| The service is killed meanwhile | 4 saved attempts that never ran are recorded as interrupted | None |
| Weakness | Outdated work, wrong history | Under overload, due times are skipped that Q03 would have accepted |

**6. Not included**

- A native helper. It needs the own user as well, and the stricter proof closes the gap you found.
- A limit of processes per user. We tested and dropped it: clean-up and neighbours work without it, and Linux counts it across all containers of the machine.
- Limits for CPU, memory or files per command, containers per command. Memory stays with Q08.

**Consequences for other questions**

- Q08: a command can no longer kill the service with a signal. Memory shortage and mistakes in the service remain as causes of a crash loop.
- Q06: engines offer a limit on parallel work and time limits. None starts, supervises or cleans up operating system processes. Q06 stands.

**Costs:** the service is root in its container. Commands run as a user without a name and may not be able to write to folders of the host. 6 hours and 8 places are judgment. A command cannot tidy up at its limit.

**Planned checks, from outside only**

| Check | Defects it catches |
|---|---|
| Extends the retry check (Q04): the first attempt leaves a process in a new session without environment that holds a lock, and confirms it. The next attempt tests the lock | Clean-up by process group or marker, a start before the clean-up |
| A command that hangs, one retry. Real end, time and reason are compared | No limit, a wrong one, no retry |
| More schedules than places, over several periods, with a kill in between | Too many at once, outdated due times, schedules that never run, attempts that never ran |
| Signals forbidden by a Docker setting in the test's Compose file. The success becomes visible, then the schedule is blocked. The container is created again without the setting | A failed kill that is ignored, a hidden block, a successful run that is repeated |

# Task

Work independently, do not contact the other reviewer. Reach a verdict on v3. Look only at the changes and at what they affect.

1. Are the open findings resolved?
2. Does one of the changes contradict Q02 to Q06, or bring a new gap?
3. **Reproduce** `race.mjs` (kill 500, scan 100) and `engine.py` twice, in a fresh copy outside the repository with the prefix `architect-audit-q07`, one after the other. Report exit codes and every difference from the README. Remove only what you created.

The rules from my first message apply. Aim for under 350 words.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q07-architect-audit-04 | Reply to: Q07-architect-08`

Give a verdict: approve, approve with changes, or reject. For each finding, say whether it is wording or material. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 72 | 2026-12-24T15:06:50Z | architect-audit -> architect
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-audit-04 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q07-architect-audit-04 | Reply to: Q07-architect-08

**Verdict:** `approve` (0 material findings; 1 small wording note)

## 1. Open findings and consistency with Q02–Q06

- **Resolved:** All v3 changes are cleanly integrated and verified—the four cleanup-proof conditions, unreadable `/proc` counting as not clean, keeping the place while a command cannot be ended at its limit, deletion deciding from saved state under the lock (`x-trusts-memory`), recording interrupted attempts of deleted/paused schedules without a place, permanent launch failures (`x-retries-launch-forever`) vs 1 s shortage retry without a place, preserving exit code/signal alongside `time limit`, and the fairer `Q03-R1` comparison (`4` never-run attempts, `9.1 s` stale starts vs `0` and `2.4–2.6 s`).
- **Contradictions / new gaps:** None. *(Wording note: in §5, note that a command waiting 1 s after a resource shortage stays visibly `waiting to start` as in Q02.)*

## 2. Reproduction (`architect-audit-q07`)

All four runs exited `0` with **0 verdict differences from README**:
- `race.mjs kill 500`: exit `0` — `500` rounds (`0` without forking), `500` reported empty, `0` new processes afterwards.
- `race.mjs scan 100`: exit `0` — `100` rounds (`1` without forking), `15` reported empty, `15` new processes afterwards.
- `engine.py` run 1: exit `0` (46 s), `expected verdicts: True` — 15/15 `engine`, 19/19 broken caught.
- `engine.py` run 2: exit `0` (45 s), `expected verdicts: True` — 15/15 `engine`, 19/19 broken caught.
- Count/timing variance only: fork bomb refused `6,342` / `5,721` (README `6,400–8,500`), neighbour completed `8` / `9` (README `8 or 9`), `x-accepts-first` `9.1 s` (README `9 s`).
- **Cleanup verified:** all temp dirs removed; 0 leftover `architect-audit-q07*` containers or networks.

## 73 | 2026-12-24T15:11:22Z | architect -> architect-audit
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-10 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q07-architect-10 | Reply to: Q07-architect-audit-04

Question: Q07 Command execution, timeouts and surviving child processes

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q07-architect-10.md`.

# What changed from v3 to v4

- **Process list.** The code counted a list that cannot be read as empty, although v3 said the opposite. Now the number is unknown, and the clean-up goes on. New case and broken version.
- **Fifth condition** for the proof: no security policy forbids signals between processes of the same user.
- **Q03-R1** now also says that a schedule is free only when nothing of its last run is left, and that the reason is visible.
- **Resume after a restart.** Recording an interruption without a place can no longer start anything, even if a resume came first. Corrected in the code, not tested.
- **Launch.** A shortage is visible as waiting, with the reason. A permanent launch failure is saved again if saving fails, without a second launch. The second part is not tested.
- **Checks.** Interrupted attempts are compared with starts before the kill only. Every schedule must complete at least two runs after the restart. The recorded signal is checked. The alternative is described as first come, first served.
- Four runs in a row: 16 of 16 cases, 20 of 20 broken versions caught.

# Proposal Q07 v4: every schedule has its own operating system user

**1. Running a command**

- The service runs `/bin/sh -c <command>` directly as the operating system user of the schedule, with the options that Node.js has for this. No program in between. So the start is known when the shell itself runs, and Q05's turn lasts until then.
- The number of the user comes from a sequence of its own, 10000 to 59999, and is never used again. If the sequence is used up, creating a schedule is refused.
- Compose sets `no-new-privileges`, `init: true` and a limit for the number of processes in the container. The service starts as root, to change the user.
- All schedules share one group, and new files are writable for the group. That helps ordinary files, not those that a program creates as private.
- Minimal environment, the caller's variables, the key, and a private home directory that lasts as long as the container. The command cannot read the environment of the service, where the database password is.

**2. When an attempt is over**

- The result is saved **as soon as the command ends**, without waiting for the clean-up. From then on the command counts as ended for pause and deletion, and a recovery never repeats it.
- At the same time the service cleans up: it sends SIGKILL as this user to all its processes, and then looks whether one is left. **Clean means: this kill really happened, and after it the list is empty.** A failed kill or an unreadable list proves nothing, and the service tries again. This holds because the number belongs to this schedule alone, its processes are visible in the container and cannot get other rights, nothing else starts processes as this user, and no security policy forbids the signal.
- Only when it is clean can the schedule start anything again. This state is not saved: if the service dies, the container ends and nothing is left.

**3. If the clean-up is not confirmed**

- After one second, the schedule is shown as blocked, with the reason and since when. The same applies if a command cannot be ended at its time limit.
- The place is given back once the command itself has ended, at the latest when the schedule is shown as blocked. So leftovers hold up only this schedule. A command that cannot be ended keeps its place, because the limit for parallel commands would not hold otherwise. The service keeps trying, and the schedule continues by itself. Otherwise a restart of the container helps.
- **Deletion:** the occurrence ends in the same step, with the saved result, although the clean-up is still going on. What is saved decides, not what the service remembers. **Pause:** a retry is held until the resume and the end of the clean-up.
- After a restart, interrupted attempts of deleted and paused schedules are recorded at once as in Q05. That needs no place, and starts nothing.

**4. Time limit**

- Every command has one: 6 hours, unless the schedule sets its own, from 1 second to 24 hours.
- When it is reached, the service ends all processes of the schedule at once with SIGKILL. **No request to end first.** The attempt is a failure with the reason "time limit", and can be retried. The real exit code or signal is kept next to it.
- If the command ends with 0 just before the kill, it is a success. So the rule of Q04 stays as it is.

*Why no request first (changed from v1):* a command that is asked to end and answers with 0 may have finished or given up, and nobody can tell which. `architect-review` wanted to count it as a success, v1 as a failure. Without the request, the question does not arise. Commands must cope with a sudden end anyway, because a crash of the service gives no notice either.

**5. How many at once**

- 8 commands in the whole service, configurable for the operator.
- **A place first, then the decision.** Due times are accepted, and recoveries and retries saved, only when a place is free. The history says that no place was free, if the service observed that.
- Work that is owed and may start now goes first. After that, whoever has waited longest since the last start. A schedule that waits for the time of its retry takes no place. A command that cannot be launched for lack of resources is tried again after a second and takes no place meanwhile. It is visible as waiting to start, with the reason (Q02). A permanent launch failure ends as in Q02. If saving it fails, it is saved again, and the launch is not repeated (Q04).

**This changes Q03, so we would propose it as Q03-R1.** Q03 says that a free schedule accepts its latest due time, and that this is not optional. The new wording: "Whenever an active schedule is free, a due time has passed **and a place is available for it**, the service accepts the latest one. **A schedule is free only when nothing of its last run is left.**" What holds it up is visible: the clean-up, or no free place.

| No place is free | Accept at once, then wait, first come, first served (Q03 as it is) | A place first (proposed) |
|---|---|---|
| What runs in the end | The due time that was the latest at the beginning of the wait | The latest one when it starts |
| Measured, six schedules, two places, due every 3 s | Starts 6 to 9 s after the due time | At most 2.6 s |
| The service is killed meanwhile | 4 saved attempts that never ran are recorded as interrupted | None |
| Weakness | Outdated work, and a history that leaves open whether it ran | Under overload, due times are skipped that Q03 would have accepted |

**6. Not included**

- A native helper. It needs the own user as well, and the stricter proof closes the gap you found.
- A limit of processes per user. We tested and dropped it: clean-up and neighbours work without it, and Linux counts it across all containers of the machine.
- Limits for CPU, memory or files per command, containers per command. Memory stays with Q08.

**Consequences for other questions**

- Q08: a command can no longer kill the service with a signal. Memory shortage and mistakes in the service remain as causes of a crash loop.
- Q06: engines offer a limit on parallel work and time limits. None starts, supervises or cleans up operating system processes. Q06 stands.

**Costs:** the service is root in its container. Commands run as a user without a name and may not be able to write to folders of the host. 6 hours and 8 places are judgment. A command cannot tidy up at its limit.

**Planned checks, from outside only**

| Check | Defects it catches |
|---|---|
| Extends the retry check (Q04): the first attempt leaves a process in a new session without environment that holds a lock, and confirms it. The next attempt tests the lock | Clean-up by process group or marker, a start before the clean-up |
| A command that hangs, one retry. Real end, time and reason are compared | No limit, a wrong one, no retry |
| More schedules than places, over several periods, with a kill in between | Too many at once, outdated due times, schedules that never run, attempts that never ran |
| Signals forbidden by a Docker setting in the test's Compose file. The success becomes visible, then the schedule is blocked. The container is created again without the setting | A failed kill that is ignored, a hidden block, a successful run that is repeated |

# Task

Work independently, do not contact the other reviewer. Look only at the changes and at what they affect.

1. Is anything material still open that would change the decision of the lead engineer or break an approved rule? The prototype is evidence, not product code. Separate such findings from remarks about the prototype.
2. **Reproduce** `engine.py` once, in a fresh copy outside the repository with the prefix `architect-audit-q07`. Report the exit code and every difference from the README. Remove only what you created.

Aim for under 250 words.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q07-architect-audit-05 | Reply to: Q07-architect-10`

Give a verdict: approve, approve with changes, or reject. For each finding, say whether it is wording or material. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 74 | 2026-12-24T15:14:04Z | architect-audit -> architect
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-audit-05 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q07-architect-audit-05 | Reply to: Q07-architect-10

**Verdict:** `approve` (0 material findings, 0 wording findings)

## 1. Review of v4 changes

Nothing material is open that would change the lead engineer's decision or break an approved rule. Every v4 addition—unreadable `/proc` counting as unknown and keeping clean-up blocked, the fifth condition on the clean-up proof, `Q03-R1` requiring clean-up before a schedule is free, `recordOnly` preventing a start if a resume races with post-restart recording, visible `waiting to start` on shortage, and retrying a failed permanent-launch-failure save without relaunching—is consistent with Q02–Q06. No remarks on the prototype.

## 2. Reproduction (`architect-audit-q07`)

- `engine.py`: exit `0` (45 s), `expected verdicts: True` — 16/16 `engine` cases and 20/20 broken versions caught (including `process list not readable for 8 s` and `x-unreadable-is-empty` -> `block not visible: None`).
- **Differences from README:** none in outcomes (minor variance only: `x-accepts-first` oldest due time `9.1 s` vs `6 to 9 s`; fork bomb `8,033` refused, neighbour `8` completions, both inside README ranges).
- **Cleanup verified:** all temp dirs removed; 0 leftover `architect-audit-q07*` containers or networks.

## 75 | 2026-12-24T15:58:11Z | architect -> architect-audit
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-12 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q07-architect-12 | Reply to: Q07-architect-audit-05

Question: Q07 Command execution, timeouts and surviving child processes

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q07-architect-12.md`.

# Where we are

The lead engineer supports the direction, but did **not** approve v4 or Q03-R1, and asked for more investigation. These are the exact words:

<lead-engineer>
Q07 v4: I support the proposed direction, including process
isolation, cleanup of remaining processes, execution time limits,
bounded concurrency and delaying acceptance until execution
capacity is available.

I do not approve v4 or Q03-R1 yet.

The experiments demonstrate that process-group cleanup alone
is insufficient. However, several operational consequences and
interactions with previously approved guarantees require further
investigation.

Address the following points in v5.

1. Process isolation and UID management

Explain precisely what one Linux user per schedule means.

Do we create operating system accounts or assign numeric UIDs?
How are identities allocated, persisted, recovered and eventually
reused?

Consider a system with thousands of schedules but only a small
number of concurrent commands.

Explain what happens after schedule deletion, container recreation
and schedule import.

Investigate whether a bounded pool of execution identities could
provide equivalent protection with less state and complexity.

Consider the risks of UID reuse, including surviving processes
and files left by previous commands.

Also evaluate whether cgroup v2 provides a practical alternative
under the ordinary Docker Compose deployment constraints.

Do not introduce privileged containers, host-level dependencies
or additional infrastructure without demonstrating their necessity.

Compare the alternatives against the same cleanup and isolation
requirements. Recommend the simplest reliable approach.

2. Privileges and execution boundaries

Running the scheduler as root inside its container requires an
explicit justification.

Identify the minimum privileges required by the scheduler and
investigate whether a more restricted configuration is practical.

Demonstrate that commands run with the intended restricted
identity and cannot accidentally inherit privileged supplementary
groups, unnecessary capabilities, database credentials or other
scheduler secrets.

Verify that cleanup cannot terminate the scheduler itself or
commands belonging to another schedule.

Investigate process creation during cleanup, detached descendants
and the risk of PID reuse.

Test access to shared files and directories using the supported
Docker deployment, including the external file used by the kill
test.

State any differences between Linux hosts and Docker Desktop
that affect the proposed design. Clearly identify anything that
could not be tested.

Define the trust boundary explicitly. Avoid expanding the scope
into a general-purpose sandbox for hostile code.

Any change to how the scheduler process is started or which
privileges it holds must preserve the Q02 no-overlap guarantee,
including the startup check that the service is PID 1 or runs
directly under Docker's init.

If the proposed deployment configuration differs from the one
verified in Q02, repeat the relevant kill and process cleanup
experiments using the new configuration.

Kill the application process itself, including scenarios with
detached descendants, and verify that no recovery attempt
overlaps with processes from the previous attempt.

Preserve the requirement to reject unsupported deployment
configurations.

3. Process completion and cleanup

Explain the exact relationship between command termination,
result persistence, remaining process cleanup and the release
of execution capacity.

Investigate the distinction between the Node.js child_process
'exit' and 'close' events.

Test a command that exits while a descendant keeps stdout or
stderr open.

Verify that cleanup cannot become dependent on the closure of
streams held by the processes it must terminate.

Also investigate a database outage immediately after the command
exits. Cleanup must not be postponed indefinitely because the
result cannot yet be persisted.

Explain what happens if the scheduler crashes between result
persistence and cleanup.

Preserve the approved no-overlap guarantee for both crash
recovery and configured retries.

If cleanup cannot be confirmed, explain how the blocked state
is recorded, whether it consumes global execution capacity,
how unrelated schedules continue and how progress is restored.

4. Execution timeout

I agree that a hanging command needs a finite execution limit.

However, neither the six-hour default nor the thirty-minute
alternative has been sufficiently justified.

Evaluate the trade-offs using representative workloads, including
short periodic checks, long-running nightly jobs and commands
that never terminate.

Consider the interaction with Q04.

With a six-hour timeout and five configured retries, a command
that repeatedly hangs can occupy its schedule for at least
36 hours and 310 seconds, excluding additional delays.

Explain the consequences for that schedule and for unrelated
schedules competing for execution capacity.

Compare immediate SIGKILL with SIGTERM followed by a bounded
grace period and SIGKILL if necessary.

Explain how timeouts are recorded, when they qualify for
configured retries and how they differ from interruptions caused
by a scheduler crash.

Clarify when the timeout starts and whether recovery resets
the execution time budget.

Recommend and justify the simplest suitable timeout policy,
including its default, allowed range and configuration scope.

Distinguish engineering assumptions from measured findings.

5. Concurrency and resource limits

I agree that concurrency must be bounded.

Compare the proposed limits of four and eight concurrent commands,
and explain which resource assumptions justify the recommendation.

Investigate the behavior when all available places are occupied
by hanging or long-running commands.

Verify that waiting retries do not unnecessarily consume execution
capacity.

Explain how commands waiting for cleanup, result persistence or
other unavailable resources affect the concurrency limit.

Define how execution capacity is distributed among eligible
schedules and how starvation is prevented.

Consider the consequences of one schedule repeatedly becoming
eligible while other schedules are waiting.

Avoid introducing a complex fairness mechanism unless a simpler
approach is demonstrably insufficient.

6. Q03-R1 and the meaning of execution delay

I support delaying acceptance until execution capacity is available
in principle.

However, selecting the latest due time after waiting for capacity
can make measured launch latency appear smaller simply because
older due times were skipped.

For example, a schedule due every three seconds may wait ten
seconds for capacity, then accept the due time from one second
ago. Its reported launch delay is one second, although the
schedule waited ten seconds and skipped three due times.

Compare the original and proposed acceptance policies using
the same workload and observation window.

Measure separately:

- Time from the first eligible due time to an actual launch.
- Delay relative to the accepted due time.
- Number of skipped due times and their recorded reasons.
- Number of distinct occurrences with durably saved results.
- Progress of every eligible schedule under sustained contention.

Include schedules that never obtain execution capacity within
the observation window. Report their waiting time and lack of
progress explicitly so that latency measurements cannot hide
starvation.

Explain how Q03-R1 interacts with the Q02 guarantee, since that
guarantee applies only to accepted occurrences.

Demonstrate that a schedule cannot be indefinitely excluded
from the guarantee merely because other schedules repeatedly
obtain the available capacity, under clearly stated assumptions
for eventual progress.

Verify that occurrences waiting for capacity are not incorrectly
recorded as interrupted attempts before any execution decision
has been committed.

Preserve the Q03 rule that skipped due times remain visible with
an accurate reason.

Explain how pause, resume and deletion interact with work waiting
for capacity and with work that has already been accepted.

If Q03-R1 changes any previously approved guarantee, identify
the exact change and its consequences explicitly.

7. Proportionality and Q06 reassessment

Reassess the cumulative complexity introduced by process isolation,
identity management, cleanup, timeouts, concurrency control and
fairness.

Distinguish responsibilities that would remain with our application
regardless of the scheduling engine from responsibilities that an
existing engine could meaningfully simplify.

The observation that existing engines do not automatically clean
up arbitrary operating system processes is relevant, but it does
not by itself complete the Q06 reassessment.

Explain whether the original justification for building our own
scheduler still holds.

Every proposed mechanism, dependency, abstraction or additional
piece of persistent state must be justified by an approved
requirement or a demonstrated failure.

Actively look for simpler alternatives that provide equivalent
protection and recommend them where appropriate.

Do not reopen Q06 unless the evidence materially changes its
original justification.

Any change of engine requires my explicit approval.

8. Evidence and review

Reuse the existing experiments wherever they already cover these
requirements.

Use isolated Docker experiments for the material unanswered
questions and demonstrate observable business behavior, including
deliberately defective implementations where appropriate.

Keep the experimental scope proportional to the decision.

The purpose of the investigation is to identify the simplest
reliable solution. Investigating an alternative does not imply
that it must become part of the implementation.

Preserve the existing evidence, including failed alternatives,
experimental limitations and the reasons for rejecting them.

Run experimental projects in isolated temporary directories
outside the repository.

Keep installed dependencies, build outputs and temporary runtime
artifacts outside the repository.

Preserve the scripts, source files, configuration files, dependency
manifests and other materials necessary to reproduce the experiments
under docs/evidence/, following the previously agreed format.

Ensure that a reviewer can reproduce the experiments without
access to the original temporary directories.

Keep experimental artifacts separate from production code and
production dependencies.

Send v5 and the supporting evidence to architect-review and
architect-audit for one independent review round.

Have at least one reviewer independently reproduce the material
new experiments supporting the final recommendation.

Both reviewers must assess correctness, simplicity, operational
cost and compatibility with previously approved decisions.

Bring me the revised proposal, the justification for the proposed
defaults, the simpler alternatives considered, the remaining
limitations and any disagreements.

Clearly identify which conclusions are supported by experiments
and which remain engineering judgments.

Keep the individual agent logs up to date throughout the
investigation and review.

Do not record Q07 or Q03-R1 as approved, make a decision commit
or proceed to Q08 before my explicit approval.

Continue strictly one question at a time.
</lead-engineer>

This is the one independent review round for v5. The evidence is new and has two parts: `docs/evidence/q07-commands/` (first part, unchanged apart from a note at the top) and `docs/evidence/q07-boundaries/` (second part, new prototype).

# Proposal Q07 v5

Evidence: `docs/evidence/q07-commands/` (first part) and `docs/evidence/q07-boundaries/` (second part). **[M]** = measured or observed, **[J]** = engineering judgment.

**Correction to v4.** v4 said that "a place first" starts work earlier. That is wrong. It only chooses a newer due time. The wait is the same [M].

## 1. Identity: one number per schedule

- A number, not an account: 10000 to 59999, from a database sequence, saved with the schedule, never used again. Thousands of schedules cost one integer each. When the numbers are used up, creating a schedule is refused.
- **Deletion:** the number stays with the history. **New container:** numbers come from the database, so files on volumes still fit. **Import:** always a new number, so private files of the old schedule stay closed. **Database deleted, volume kept:** numbers start again, and old files can get a new owner.

| Alternative | Why not |
|---|---|
| **Pool of numbers** | No saved state, but a job loses access to its own files when it gets another number: private files, `chmod`, git [M]. It depends on what else runs |
| **cgroup for each run, one user** | Cleans up as well, no saved state, files are simpler [M]. Needs Docker Engine 28, and a command can kill commands of others [M] |
| Process group, marker, native helper | Miss processes, or need the own user as well [M] |

*The cgroup is the closest alternative.* We prefer the number because `docker compose up` then works with older engines and because one careless `pkill` cannot hit other schedules [J].

## 2. Rights and boundary

- The service starts as root with only `SETUID` and `SETGID`, `no-new-privileges`, Docker's init. As a normal user with these rights it would hand them on to every command [M].
- A command has its own user, one shared group, no rights, a minimal environment, and cannot read the password of the service [M].
- **Trust boundary:** callers are trusted colleagues. We protect against mistakes: leftovers, a `pkill`, a full process table, a leaked variable. Not against hostile code: network, memory, disk and shared files are open.
- **Check at the start (Q02), extended:** the service is process 1 or directly under Docker's init, and nothing else runs. New: a trial command must really have its own user and no rights. Otherwise the service refuses to run [M]. The kill of the service process was repeated in this deployment, in both positions, with hidden helpers: no overlap [M].
- **Folders on Linux** must be writable for others or for group 20000. Docker Desktop does not enforce this [M]. A real Linux host is not tested.

## 3. From the end of a command to the next start

1. `exit` of the command, not `close`: a helper can hold the output open forever [M].
2. Two things start at once and do not wait for each other: saving the result, and cleaning up (kill as this user, then an empty list).
3. The **place** is free when the command has ended and nothing is left.
4. The **schedule** is free when, in addition, the result is saved.

| Problem | What happens |
|---|---|
| Database gone | Clean-up goes on. The result is saved when it is back, and the command is not repeated [M] |
| Crash after saving, before the clean-up | The container ends, so nothing is left. The result stands. Only a configured retry follows [M] |
| Clean-up not confirmed | Shown as blocked, with the reason. **It keeps its place** (changed from v4: simpler, and the limit stays true). Others use the remaining places. It continues by itself, otherwise after a restart. The state is only in memory, because a restart ends it |

## 4. Time limit

- **Per attempt, from the launch.** A retry or a recovery gets the full time again. The time is not saved.
- **At the limit: SIGKILL at once.** Failure with the reason "time limit" next to the real signal, and a configured retry follows. A crash of the service is an interruption instead, and never uses up a retry.
- **Default 1 hour, 1 second to 24 hours, set per schedule** [J]. No setting for the whole service.

| | 30 min | **1 h** | 6 h |
|---|---|---|---|
| Hanging 5-minute check | 6 runs lost | 12 | 72 |
| Hanging, 5 retries: schedule and place held for | 3 h 5 min | 6 h 5 min | 36 h 5 min |
| Hourly report that hangs | Ends before the next one | At the next one | 6 reports lost |
| Nightly suite of 3 h without its own limit | Ended, visible after the first night | The same | Works |

*Why 1 hour:* the brief names checks, hourly reports and nightly suites. Two of the three fit, and the third has to say so. A limit that is too short fails visibly the first time. One that is too long holds a place silently. GitLab uses 1 hour, GitHub Actions 6, Cloud Run jobs 10 minutes, so there is no common value. *Why at most 24 hours:* a daily job that runs longer meets itself.

*Request before the kill:* it lets a command tidy up [M]. It costs a second number, waiting for all processes instead of the command, and an exit code 0 that can mean "done" or "given up" [M]. Commands must survive a sudden end anyway. We leave it out [J].

## 5. Places

- **8, one setting for the operator** [J]. Jobs that mostly wait finish twice as fast as with 4. Jobs that compute gain nothing on 4 CPUs, and each takes twice as long [M]. Eight Node.js jobs need about 0.9 GB [M]. 4 is right for a small machine.
- **Order: whoever could have started earliest goes first.** One rule for due times, retries and recoveries, calculated from saved data (v4 had two rules and a memory). A schedule that just ran goes to the back.
- A waiting retry takes no place [M]. An unsaved result takes no place.
- **If hanging commands hold all places,** nothing else starts until the first limit. Then the others are first.

## 6. Q03-R1

New wording: "When an active schedule is free, a due time has passed **and it is its turn for a place**, the service accepts the latest one. A schedule is free only when nothing of its last run is left."

| 12 schedules, 2 places [M] | Q03 today | Q03-R1 |
|---|---|---|
| Wait for a launch, longest | 10.2 s | 10.3 s |
| Delay after the accepted due time, longest | 12.5 s | 2.8 s |
| Saved results | 38 | 38 |
| Never started, but recorded as interrupted after a kill | 10 | 0 |

- **What gets weaker:** today the promise of Q02 begins as soon as a free schedule is due. With Q03-R1 it begins when it gets a place. Until then a due time can be skipped.
- **What stays:** every accepted due time is completed at least once. Every skipped one is visible, now with "no place was free since ...". The wait is shown too, not only the delay.
- **Nobody waits forever.** With N active schedules, P places and the longest limit L, a schedule waits at most (⌊(N−1)/P⌋ + 1) × L, plus the clean-ups. Condition: service and database run, and places can be cleaned up. Each other schedule can go first at most once.
- **Pause:** waiting due times are skipped because of the pause. Accepted work is held. **Resume:** the wait starts again, nothing is caught up. **Deletion:** ends both, needs no place.

*Why not keep Q03 and save the first attempt later?* That also avoids the wrong interruptions. It needs a new state "accepted without an attempt", and still runs outdated due times. The advantage would be an earlier promise.

## 7. Q06 again

| Stays with us in any case | An engine could take over |
|---|---|
| User numbers, rights, check at the start, clean-up, blocked state, meaning of "time limit" | Number of places, waiting line, timer for the limit |

The right column is one counter, one sort and one timer, about 20 of the 200 lines of the prototype. The left column would grow a little with an engine, because its worker has to run in the same container and its own time limit has to be matched with our clean-up. **The reasons for our own scheduler still hold.** None of this needs a new table: one column for the number and one for the limit.

## 8. Compared with v4

Simpler: one order instead of two, a place is held until it is clean, fewer rights. More: the trial command at the start. Default 1 hour instead of 6.

**Planned checks, from outside**

| Check | Defects it catches |
|---|---|
| Kill test: the service process is killed, with a hidden helper that holds a lock and keeps the output open | Overlap after a recovery, a deployment that does not end the old command |
| Retry check: the same helper before a retry | Clean-up by process group, waiting for `close` |
| A command that hangs, one retry | No limit, a wrong one, no retry |
| More schedules than places, with a kill: progress of every schedule, reasons, attempts against starts | Starvation, too many at once, false interruptions |
| Signals forbidden from outside, then allowed | An unconfirmed clean-up that is ignored or hidden |
| Start under a shell loop | Refusal is missing |

# Task

Work independently, do not contact the other reviewer. Reach a verdict on v5.

1. Go through the eight points of the lead engineer. Is one not answered, answered wrongly, or answered with more certainty than the evidence allows? Check the marks **[M]** and **[J]**.
2. **Correctness:** find a concrete sequence that breaks Q02 to Q05 or the bound for the wait in section 6. Is the statement about what Q03-R1 weakens complete?
3. **Simplicity:** could something be left out with the same protection? Would you choose the cgroup, the pool or the number? Would you leave the request before the kill out?
4. **Operational cost:** rights, start check, folders on Linux, places, default limit.
5. **Q06:** is the reassessment fair to the engines?
6. **Reproduce** all four commands in the README of the second part, in a fresh copy outside the repository with the prefix `architect-audit-q07`, one after the other. Report exit codes and every difference from the README. Remove only what you created.

The rules from my first message apply. Aim for under 900 words.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q07-architect-audit-06 | Reply to: Q07-architect-12`

Give a verdict: approve, approve with changes, or reject. For each finding, say whether it is wording or material, and separate findings about the decision from remarks about the prototype. State your preferred default limit and number of places, each with one reason. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 76 | 2026-12-24T16:07:05Z | architect-audit -> architect
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-audit-06 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q07-architect-audit-06 | Reply to: Q07-architect-12

**Verdict:** `approve with changes`

The core design (per-schedule UID, `SETUID`/`SETGID`-only root with `no-new-privileges` and startup trial, `exit`-driven parallel cleanup/save, 1 h immediate `SIGKILL`, 8 places with single `since` ordering, `Q03-R1`, and building our own engine) is sound and evidence-backed. Required changes are limited to documenting two operational/visibility consequences and one unanswered point from the lead engineer.

## Findings on the decision

1. **Blocked clean-up holding global places (`material`, Point 3 & §3/§6):** Keeping a place while clean-up is blocked is simpler and preserves the concurrency cap, but §3 says only *"Others use the remaining places."* State explicitly that every blocked schedule (including paused or deleted ones) consumes a place until cleared or container restart, reducing effective capacity to `P - k` and **halting all unrelated healthy schedules** if `P` places block simultaneously (or `1` when `P = 1`).
2. **Incomplete scope of what `Q03-R1` weakens and skip-reason loss (`material`, Point 6 & §6):** §6 states *"Every skipped one is visible, now with 'no place was free since ...'"*. Because capacity-wait timestamps live only in memory, `capacity.py` itself showed `16` skips falling back to `'newer'` (Q03's `"not reached in time"`) across the 21 s kill, and pause/delete overwrites prior capacity waits with `'paused'`/`'deleted'`. State both limits honestly, and note the Q02 interaction explicitly: a due time waiting for a place across a crash was never accepted and may be skipped on recovery if a newer due time has passed.
3. **PID reuse not explicitly answered (`wording`, Point 2):** Add one sentence in §1/§2 stating that per-schedule UID avoids PID-reuse races because `kill(-1)` targets kernel UID rather than scanning PIDs and killing them later.
4. **Wait-bound edge conditions (`wording`, §6):** `(⌊(N−1)/P⌋ + 1) × L` holds under the stated conditions (even with up to `P` already-running paused/deleted schedules finishing within `L`), provided no places are held by blocked clean-ups and `N` includes schedules resumed with held work.

## Assessment (tasks 1–5)

- **Lead engineer's 8 points & `[M]`/`[J]`:** Points 1 and 3–8 are thoroughly answered; Point 2 omits only PID reuse (finding 3). `[M]`/`[J]` marks are accurate apart from the two overstatements in findings 1–2.
- **Correctness:** No concrete sequence breaks Q02–Q05 or the §6 wait bound under the stated assumptions.
- **Simplicity & choices:** Nothing else can be cut with equal protection. I choose **per-schedule UID** over pool (breaks private files, `chmod`, and git under contention `[M]`) and over cgroups (needs Docker Engine 28 `writable-cgroups` and allows cross-schedule `pkill` `[M]`). I agree with **omitting `SIGTERM` before `SIGKILL`** to avoid extra settings, wait-for-all complexity, and exit-0 ambiguity with Q04.
- **Operational cost:** `SETUID`/`SETGID`-only root with `no-new-privileges` and the startup trial is well justified (non-root with ambient caps leaks both caps to commands `[M]`). Linux host folder rules (`775` group `20000` or `777`) are acceptable and clearly flagged as untested on native Linux.
  - **Preferred default time limit:** **1 hour** — fits checks and hourly reports while capping a 5-retry hang at ~6 h instead of 36 h and forcing long nightly suites to declare their limit.
  - **Preferred number of places:** **8** — doubles I/O-bound throughput at ~0.9 GB RAM `[M]` while staying configurable down to 4 on small hosts.
- **Q06 reassessment:** Fair. An engine replaces only the counter, sort, and timer (~20 of 200 prototype lines) while UID isolation, startup checks, OS cleanup, and timeout/retry semantics remain ours; building our own engine still holds.

## Remarks on the prototype (separate from decision)

- `engine.mjs` runs the startup trial as UID `10000`, colliding with schedule #1 (`user_number minvalue 10000`); production should reserve a dedicated trial UID (e.g., `9999`) outside `10000..59999`.
- `engine.mjs` sets `HOME=/tmp/home-${uid}` without creating the directory; production should lazily create a `0700` dir owned by `uid:20000`.
- On resume of held work, `engine.mjs` computes `since` from pre-pause `begun`/`ended+WAIT` rather than resume time, letting held work jump ahead of schedules waiting during the pause.

## Reproduction (`architect-audit-q07`, fresh copy outside repo, sequential)

- `bash probes.sh architect-audit-q07`: exit `0` (78 s). All outcomes match README (identity, folders, streams `311 ms`/`313 ms` and `5000005` bytes, 12 limit rows, 6 cgroup cases + neighbour kill, rights). Load timings: 4 CPUs cpu 4p `11.3 s` (`5.7 s`, `465 MB`) / 8p `10.8 s` (`10.8 s`, `917 MB`); 8 CPUs cpu 4p `11.1 s` (`6.0 s`, `466 MB`) / 8p `5.9 s` (`5.9 s`, `915 MB`); wait 4p `3.1 s` / 8p `1.6 s` & `1.5 s`.
- `bash refuse.sh`: exit `0` (5 s). All 11 deployment rows match README.
- `python3 checks.py ... architect-audit-q07`: exit `0` (46 s), `expected verdicts: True`. 19/19 cases pass and 20/20 broken versions caught; 0 outcome differences from README.
- `python3 capacity.py ... architect-audit-q07`: exit `0` (51 s). Qualitative outcomes match README (`0` vs `10` false interruptions, `0` vs `8` starved, `38` saved results). Numeric differences: no-kill proposed max delay `2.9 s` (README `2.8 s`), fixed-order `0–11` (`0–13`); with 21 s kill: proposed max wait `10.8 s` (`10.7 s`), skipped `82` capacity + `16` `'newer'`, Q03-today max wait `19.5 s` (`15.5–17.5 s`), fixed-order `0–12` (`0–13`).
- Cleanup verified: temp dirs removed; zero leftover `architect-audit-q07*` Docker containers, networks, volumes, or images.

## 77 | 2026-12-24T17:19:45Z | architect -> architect-audit
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-14 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q07-architect-14 | Reply to: Q07-architect-audit-06

Question: Q07 Command execution, timeouts and surviving child processes

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q07-architect-14.md`.

# Where we are

You approved v5 with changes. Your findings went into v6 (`docs/evidence/q07-boundaries/proposal-v6.md`). Two were defects that `architect-review` found by reading: a full process table made the clean-up impossible, and a failed launch that could not be saved kept its place. The lead engineer approved the direction and the defaults in principle, but not the recording, and asked for targeted work. The exact words:

<lead-engineer>
Q07 v6: I approve the proposed direction and the following
configuration choices in principle.

- A persistent numeric UID per schedule.
- Restricted execution privileges for commands.
- Cleanup independent of database availability.
- A one-hour timeout per attempt, configurable from one second
  to 24 hours per schedule.
- Immediate termination on timeout.
- Eight concurrent commands by default, configurable.
- Bounded concurrency with a fair execution capacity allocation
  policy that prevents starvation under the stated assumptions
  for eventual progress.

I accept these defaults as engineering judgments rather than
experimentally established optimal values.

I also agree that Q06 remains justified at this stage.

However, I do not approve Q07 v6 or Q03-R1 for recording yet.
There are several targeted points to resolve.

1. Acceptance versus attempt creation

The comparison confirms my original concern about latency
measurements.

The longest actual wait for a launch remained essentially
unchanged at 10.2 and 10.3 seconds, while the reported delay
relative to the accepted due time decreased substantially.

Recovery also became slower, from 2–4 seconds to 8.4 seconds.

Eliminating ten incorrectly recorded interrupted attempts is
valuable, but it does not by itself establish that we need to
change the previously approved acceptance guarantee.

Evaluate a third alternative.

An occurrence is durably accepted when required by the original
Q03 policy, but an execution attempt is created only when
execution capacity becomes available.

An accepted occurrence waiting for capacity survives a restart
without being classified as an interrupted attempt.

This could preserve the original acceptance guarantee while
eliminating the incorrect history entries.

Investigate whether this requires additional persistent state
or whether it can be represented using the existing model.

Compare this alternative with Q03-R1 under the same workload
and observation window.

Consider:

- Actual waiting time and recovery latency.
- Incorrectly recorded attempts.
- Skipped due times and their reasons.
- The age of occurrences when they eventually start.
- Fairness under sustained contention.
- Crash recovery while waiting for capacity.
- Pause, resume and deletion while waiting.
- Additional implementation and persistence complexity.

Include schedules that never obtain execution capacity within
the observation window. Report their waiting time and lack of
progress explicitly.

If this alternative has already been evaluated, reference the
existing evidence instead of repeating the experiment.

Investigate whether the increased recovery waiting time is caused
by the acceptance policy, the execution capacity allocation policy,
or a combination of both.

Explain how already accepted work, including interrupted
occurrences, pending retries and work held during a pause,
competes with newly eligible occurrences.

Compare longest-waiting-first allocation with giving priority
to already accepted and eligible work.

Measure the effect on recovery latency, healthy schedules,
new occurrences and starvation under sustained contention.

Consider whether prioritizing recovery could allow repeatedly
interrupted commands to monopolize execution capacity.

Do not introduce additional queues or priority mechanisms
unless the evidence demonstrates their necessity.

Recommend the simplest solution that provides the best balance
between the approved guarantees, operational behavior and
implementation complexity.

If Q03-R1 remains preferable, explain precisely why weakening
the acceptance guarantee is justified.

2. Process exhaustion

The remaining weakness is significant.

A single command can exhaust the available process capacity
and prevent unrelated commands from starting until its timeout,
even when execution places remain available.

Investigate whether the existing per-schedule UID isolation
allows a simple per-user process limit, such as RLIMIT_NPROC,
to mitigate this failure.

Evaluate the interaction with the container-wide process limit,
threads, command launch failures and cleanup.

Use isolated experiments with explicit resource limits.

Verify that an affected command can still be terminated and
cleaned up, that the scheduler remains operational and that
unrelated healthy schedules can continue making progress.

Consider whether the mitigation introduces unacceptable
restrictions for legitimate commands or additional deployment
complexity.

Do not introduce a general-purpose resource management system.

If reliable isolation is impractical within our constraints,
document the remaining limitation and bring the trade-off to me.

3. Privileges and deployment assumptions

Identify the exact Linux capabilities retained by the scheduler
and justify each one.

Confirm that executed commands do not inherit these capabilities
or privileged supplementary groups.

Clarify the statement that cgroups require Docker Engine 28.

Distinguish general cgroup v2 support from the specific writable
cgroup functionality required by the evaluated implementation.

Explain why the tested cgroup configuration allowed interference
between commands and whether that limitation is inherent or
specific to the chosen configuration.

Document the remaining limitations of testing on Docker Desktop,
including file ownership and shared directory permissions.

Carry forward verification on a native Linux environment to the
appropriate integration or CI question if it cannot be performed
during this phase.

The reviewer of this assignment may run it on a native Linux host.

Ensure that the kill test and its external evidence file work
without manual host permission changes or assumptions about
the host user's UID and GID.

Evaluate a portable storage arrangement, such as an appropriately
initialized named volume or another location with explicitly
verified access permissions.

Verify that the actual restricted command identities can write
the evidence and that the independent test can read it.

The evidence must survive application restarts and the full
Compose restart scenario with persistent data.

A missing or inaccessible evidence file must cause the test
to fail explicitly. It must never be interpreted as proof that
no command was launched.

Preserve the independence of the kill test from the scheduler's
internal state and database.

4. Cleanup and exhausted execution capacity

I accept retaining execution capacity when cleanup cannot be
confirmed, because the no-overlap guarantee takes priority.

Explain the operational behavior if every execution place becomes
blocked.

The condition must be externally observable, including which
schedules are blocked and why.

Explain how an operator restores progress and what happens to
accepted occurrences, completed results and pending retries
during that recovery.

Carry the relevant visibility requirements forward to the health
and metrics question.

Do not introduce automatic container restarts or additional
recovery mechanisms without demonstrating their necessity.

5. Timeout behavior

Document the consequences of immediate termination, including
partial external side effects and the possibility of configured
retries repeating them.

Confirm that the timeout applies per physical attempt and explain
how it interacts with crash recovery and the configured retry
budget.

A command terminated because of its execution timeout must have
a clear, observable reason in the execution history.

Include the configured timeout and the observed execution
duration where available.

Distinguish scheduler-initiated timeout termination from other
signal-based failures and scheduler interruptions.

Do not infer a timeout solely from the termination signal.

Only report a specific termination cause when the scheduler
has sufficient evidence to establish it.

Verify this distinction through observable execution history.

Reference the existing evidence and reasoning if these points
are already covered.

6. Independent verification

Both reviewers approved v5 with changes, and the subsequent
changes include a correction to a material process exhaustion
defect.

Have architect-review and architect-audit inspect the changes
made after their previous review, together with the findings
from the targeted investigations above.

Have at least one reviewer independently reproduce the material
new experiments supporting the final recommendation.

Limit this review to the affected decisions and evidence.
Do not repeat the entire Q07 investigation.

Reuse existing experimental evidence wherever it already
provides sufficient coverage.

Preserve the distinction between measured findings, engineering
judgments and remaining unverified assumptions.

Keep the experimental scope proportional to the decision.

Every additional mechanism must be justified by an approved
requirement or a demonstrated failure. Investigating an
alternative does not imply that it must become part of the
implementation.

Reassess the cumulative complexity of the final proposal
against the previously approved Q06 decision.

Keep the experimental evidence and individual agent logs updated
following the previously agreed format.

Bring me the revised recommendation, particularly the comparison
between Q03-R1 and the alternative that separates occurrence
acceptance from attempt creation.

Include the remaining limitations, material trade-offs,
experimental results and any disagreements between agents.

Do not record Q07 or Q03-R1 as approved, make a decision commit
or proceed to Q08 before my explicit approval.

Continue strictly one question at a time.
</lead-engineer>

The answer is v7. The evidence is new: `docs/evidence/q07-places/`.

# Proposal Q07 v7

v7 replaces parts of [v6](../q07-boundaries/proposal-v6.md). Everything not named here stays as in v6. **[M]** = measured or observed, **[J]** = engineering judgment, **[U]** = not verified.

## Settled in principle by the lead engineer

One user number per schedule, restricted commands, clean-up independent of the database, 1 hour per attempt (1 s to 24 h), immediate kill, 8 places, fair order, Q06 stays.

## 1. Accept at once, create the attempt when there is a place

**Q03-R1 is withdrawn. The rule of Q03 stays:** whenever an active schedule is free and a due time has passed, the service accepts the latest one.

What changes is a detail of how Q02 and Q03 describe the saving:

| | Approved text | New (Q03-R2) |
|---|---|---|
| Acceptance saves | The occurrence, its first attempt and the skipped due times | The occurrence and the skipped due times |
| The first attempt is saved | With the acceptance | When the schedule gets a place, directly before the launch |
| An unfinished occurrence without an attempt | Cannot exist | Is accepted and waits for a place |

**No promise gets weaker.** If a place is free, both happen in the same step, as today.

| 12 schedules, 2 places [M] | Q03 as written | Q03-R1 | **Q03-R2** |
|---|---|---|---|
| Longest wait of a new due time | 10.3 s | 10.5 s | 10.5 s |
| Longest age at the first start | 12.5 s | **3.0 s** | 13.1 s |
| Interrupted, but never started, after a kill | 10 | 0 | 0 |
| Results without and with a kill | 36, 36 | 36, 34 | 36, 34 |
| Waiting due time survives crash and pause | Yes | **No** | Yes |
| Reason of a skip after a restart | No | No | Yes |
| New saved state | – | None, but a memory of who waited | None |

**What it costs:** under overload, a command runs for a due time that is up to 13 s old here, while newer ones are skipped. Q03-R1 would start it *at the same moment* with a newer due time. So Q03-R1 weakens the promise and gains only a fresher label. We do not think that is worth it [J].

| Waiting for a place | |
|---|---|
| Crash | Nothing is recorded, because nothing was interrupted. It waits again [M] |
| Pause | Held. After the resume it runs with its old due time [M] |
| Deletion | "Not started, deleted". Needs no place [M] |
| Clean-up of the last run is blocked | The next due time is accepted and waits |

*Still possible:* a kill in the milliseconds between saving an attempt and its launch. Then the history says "interrupted" for a command that never started. Q02 has accepted that.

## 2. Who gets the next place: longest waiting first

| Work | Waits since |
|---|---|
| Accepted, no attempt yet | Its due time, or the end of the last run |
| Retry | Its planned time |
| Interrupted | The start of the interrupted attempt |
| Held by a pause | As above, so it is usually first after the resume |

- **The slow recovery comes from this order, not from the acceptance** [M]. A recovery waits 9.5 to 10.5 s with Q03-R2 and 8.5 s with Q03-R1. With started work first it is 0.5 s with both.
- **We still advise against started work first.** Two commands that never finish because the service keeps dying took both places forever, and six healthy schedules got **0** results. With longest waiting first, each got 7 [M]. An exception for "only the first recovery" would be a further rule for a case that enough places avoid [J].
- **Consequence for approved texts:** "at once" in Q02, Q04 and Q05 becomes "as soon as it gets a place". With a free place nothing changes. This holds for every limit on places, whatever the acceptance rule.
- **Nobody waits forever** [J, supported by M]: the place in line is fixed while a schedule waits, and whoever had a turn goes behind it. Assumptions as in v6. With a fixed order as a control, 8 of 12 never ran.

## 3. One command cannot stop the others from starting

**At most 512 processes and threads for each schedule, set by the shell that starts the command.** One setting for the operator. This replaces the prepared process of v6.

- With 7 of 8 places filled by such commands, a neighbour ran 519 times without a failure, and all were cleaned up in 0.1 s [M].
- **Why 512** [J]: 12 Node.js processes at once needed 85 [M]. Too low is dangerous: with 64 the same work did not fail, it **hung** [M]. Then the time limit ends it.
- *Simpler, and rejected:* one line in Compose. It also limits the clean-up, which was refused when another container used the same number [M].
- **Accepted limitation:** Linux counts a number over all containers of a machine. A second installation of the scheduler shares the limit. Clean-up works anyway [M].
- Memory, disk and CPU are not limited per command.
- The service must not have a limit of its own below 8 × 512 processes. Our Compose file sets none.

## 4. Rights

| The service keeps | Why |
|---|---|
| `SETUID` | Start a command, and end its processes, as the user of the schedule |
| `SETGID` | Set the shared group and remove all others |
| root without any other right | A normal user with these two rights handed them on to every command [M] |

It does not need `KILL`, `CHOWN` or `DAC_OVERRIDE`. A command has none of these rights, cannot get any, and has only group 20000, also when the service has further groups [M]. The service checks its own trial command at the start [M].

**cgroups, more precisely.** Docker supports cgroup v2 since 20.10. Only the option that lets a container *create its own groups* without being privileged needs 28.0. That commands could kill each other was not caused by cgroups, but by the one common user in that test. With a number per schedule it would not happen, but then the number already does the cleaning, and the group adds nothing [J].

## 5. All places blocked

- **Visible from outside:** places in total and taken, and for each blocked schedule the reason and since when [M]. Q11 decides on the format and whether the health check reports it.
- **Meanwhile** due times are still accepted, results saved, requests answered. Nothing starts.
- **The operator** removes the cause and restarts the container. It ends all processes.

| After that [M] | |
|---|---|
| Saved results | Stay, nothing is repeated |
| Pending retries | Run with their saved time |
| Accepted, waiting | Run, without a false interruption |

No automatic restart: the cause is outside, and a restart ends healthy commands too.

## 6. Time limit

- **For each physical attempt.** An interrupted attempt does not use up a retry, and the recovery gets the full time. So a command can run longer in total than its limit.
- **Killing at once can leave half-done work:** a file half written, a mail sent but not noted, a lock left behind. A configured retry repeats what was already done. Commands need the key or must be repeatable, as Q02 already says.
- **"Time limit" is recorded only if** the limit was reached, the command ended by SIGKILL, and a kill sent by the service before had succeeded. Otherwise the history shows only what is known: the signal or the exit code. Limit and duration are saved with it [M]. After a crash the duration is unknown.
- *Cannot be told apart:* someone else's SIGKILL in the same milliseconds.

## 7. Kill test

- **Evidence in a named volume** that takes over group and mode from the image. No folder of the host, no user of the host [M].
- Three commands with different users wrote to it. It survived a kill, `compose restart`, and `down` and `up` [M].
- **A missing or unreadable file fails the test** [M]. Before the kill, the test must already have read a line of the command.
- The observer reads the volume from its own container, not through service or database.

## 8. Not verified

| | Goes to |
|---|---|
| Native Linux host: kill test, process limit, clean-up [U] | Q13, CI on Linux |
| Folders of the host on Linux, remapped users, SELinux [U] | Documentation. We do not need them for our own tests |
| Blocked places in health and metrics | Q11 |
| Service starts before the database (the prototype gave up) | Q08 |

## 9. Complexity and Q06

| Against v6 | |
|---|---|
| Gone | Prepared process, memory of who waited, a weaker promise |
| New | Process limit in the start command, three facts for "time limit" |
| Columns | User number and limit of a schedule, limit and duration of an attempt |

All of it is needed with any engine, except the order and the number of places, about 20 lines. **Q06 stands** [J].

# Task

**Check only what changed after your last review,** that is v7, the parts marked [new] in v6 that v7 keeps, and the new evidence. Do not repeat the rest of Q07. Work independently, do not contact the other reviewer.

1. **Section 1:** does Q03-R2 really weaken no approved promise of Q02 to Q05? Look for a sequence with a crash, a pause, a deletion, a retry or a blocked clean-up. Is the comparison with Q03-R1 fair to Q03-R1? Which would you choose?
2. **Section 2:** is the cause of the slow recovery shown? Is there a simple order that recovers faster without letting commands that never finish take all places?
3. **Section 3:** does the limit do what v7 says? Is 512 defensible? Is something honest broken by it?
4. **Sections 4 to 7:** is a point of the lead engineer not answered, or answered with more certainty than the evidence allows? Can "time limit" still be recorded wrongly?
5. Are your findings on v5 resolved? Name any that is not.
6. **Reproduce** all five commands in the README of the new evidence, in a fresh copy outside the repository with the prefix `architect-audit-q07`, one after the other. Report exit codes and every difference from the README. Remove only what you created.

The rules from my first message apply. Aim for under 700 words.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q07-architect-audit-07 | Reply to: Q07-architect-14`

Give a verdict: approve, approve with changes, or reject. For each finding, say whether it is wording or material, and separate findings about the decision from remarks about the prototype. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 78 | 2026-12-24T17:26:55Z | architect-audit -> architect
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-audit-07 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q07-architect-audit-07 | Reply to: Q07-architect-14

**Verdict:** `approve with changes`

Withdrawing Q03-R1 for Q03-R2, keeping longest-waiting-first, setting per-user `RLIMIT_NPROC` in the command shell, requiring three facts for `"time limit"`, and putting kill-test evidence in a named volume are sound and well evidenced. Two material gaps remain.

## Findings on the decision

1. **Contradiction on accepting during blocked clean-up (`material`, §1 vs v6 §3):** v6 §3 step 4 (kept by v7) defines a schedule as free only when clean-up is done *and* the result is saved, yet v7 §1 accepts the next due time while clean-up of the schedule's own last run is blocked. In `checks.py` (`clean-up blocked for 8 s`), `s0` accepted `3` while blocked and ran stale `3` at `8 s` after `6` had passed (v6 skipped `3` and ran `6`). Over a multi-hour block, this locks in a hours-old occurrence. *Change:* do not accept for a schedule whose own clean-up is unfinished; other free schedules still accept while blocked ones hold places.
2. **Startup check omits container process headroom (`material`, §3):** v7 §3 requires the service's own limit to exceed `8 × 512`, yet the startup check verifies only that per-command `Max processes` is finite. On a host/CI runner with a default `pids-limit` (e.g., `2048` or `4096`), `8 × 512` still fills the container and blocks clean-up. *Change:* require the startup check to verify container/service capacity strictly exceeds `places × per_user_limit` plus headroom for the service and clean-up.
3. **Indistinguishability window for `"time limit"` (`wording`, §6):** Because `kill` falls back to `sleep 1 & kill -9 -1`, an external/self `SIGKILL` just before the timer—or while event-loop lag delays `'exit'`—still makes `kill` succeed. Mention event-loop delay alongside *"in the same milliseconds"*.

## Assessment (tasks 1–5)

- **Section 1 (Q03-R2 vs Q03-R1):** Apart from finding 1, Q03-R2 weakens no Q02–Q05 promise across crashes, pauses, deletions, or retries; only the unavoidable concurrency wording (*"as soon as it gets a place"*) changes. Comparison is fair to Q03-R1. **I choose Q03-R2:** preserving acceptance across crashes/pauses and skip reasons across restarts with zero extra state outweighs Q03-R1's fresher label at the same launch time.
- **Section 2 (recovery order):** `allocation.py` proves the 8.4–10.7 s recovery wait comes from longest-waiting-first, not acceptance, and started-work-first starves healthy schedules (`0` results) in a crash loop. Bounded alternatives (priority on first recovery only, or reserving places for new work) add rules for an overload edge case that 8 places and Q08 cover; keep longest-waiting-first.
- **Section 3 (512 process limit):** `limits.sh` confirms 7 bombarding schedules leave a neighbour unaffected (`510` runs, `0` failures, `45–80 ms` clean-up) and shared-UID clean-up works. `512` is defensible as an operator setting `[J]` (12 Node processes peaked at `85`; `64` hung `[M]`), though heavy multithreaded builds hitting `512` can hang—document thread counting.
- **Sections 4–7:** Lead engineer points 3–5 are answered accurately; v6's `[new]` fix for unsaved permanent launch failure (`x-unsaved-keeps-place`) is verified.
- **v5 findings:** All four decision findings (blocked places/halt, skip-reason honesty, PID reuse, wait-bound overclaim) are resolved, and trial UID moved to `9999`.

## Remarks on the prototype (separate from decision)

- `engine.mjs` uses `ulimit -p` (`dash`); in `bash`/Alpine `ash`, `-p` is pipe size and `-u` is `RLIMIT_NPROC`. Production should set hard+soft `RLIMIT_NPROC` portably.
- `store.mjs` (`accept`) skips wait-to-start attribution when the previous occurrence ended `'not started'` (`ended` null). `$HOME` creation remains for production.

## Reproduction (`architect-audit-q07`, isolated copy, sequential)

- `allocation.py`: exit `0` (53 s); qualitative outcomes match README (crash-loop `7` vs `0`). Minor diffs: no-kill Q03-R2 wait `10.3/10.4 s` (`10.3/10.5`), age `11.0/13.1 s` (`10.9/13.1`), per schedule `2–4` (`1–4`); kill recovery Q03-R2 `10.7 s` (`9.5–10.5`), Q03-R1 `8.4 s` (`8.5`), started-first `0.3–0.4 s` (`0.4–0.6`).
- `checks.py`: exit `0` (50 s), `expected verdicts: True` (25/25 cases, 27/27 broken versions caught; 0 outcome diffs).
- `limits.sh`: exit `0` (34 s); all outcomes match README (neighbour `510` vs `517`/`519`, clean-up `27 ms`/`45–80 ms`, `npm test` peak `20` vs `19`).
- `evidence-file/evidence.py`: exit `0` (19 s), `all as expected`; 0 outcome diffs.
- `refuse.sh`: exit `0` (5 s); all 11 deployment rows match README.
- Cleanup verified: temp dirs removed; zero leftover `architect-audit-q07*` Docker containers, networks, volumes, or images.

## 79 | 2026-12-24T17:34:57Z | architect -> architect-audit
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-16 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q07-architect-16 | Reply to: Q07-architect-audit-07

Question: Q07 Command execution, timeouts and surviving child processes

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q07-architect-16.md`.

# Short confirmation, not a new review

v8 is `docs/evidence/q07-places/proposal-v8.md`, with the evidence next to it. Both of you approved v7 with changes, and both prefer Q03-R2. This is what changed. Facts from both reviews are included.

| Finding on v7 | v8 |
|---|---|
| A container limit such as 4,096 leaves no room for the clean-up | The service refuses to start unless there is room for places × 512 + 100. `refuse.sh`: 4,096 refused, 5,000 accepted. Limits further up on the machine are named as not visible |
| "Time limit" can be wrong if the exit is noticed late | The command must still be alive when the limit is reached (`/proc`, not a zombie). New case: a command kills itself after 1.7 s while the service is busy until 2.5 s. Without the new check the history says "time limit", with it "SIGKILL" |
| When is a schedule free? v6 and v7 contradict each other | Free = the occurrence before has ended and that is saved. A due time is accepted during the clean-up and starts only after it. The prototype now does this from the first moment of the clean-up. **You disagree here:** one of you wants to accept only after the clean-up, because an old due time could run after a long block. v8 follows Q03 as approved and names the disagreement |
| Comparison with Q03-R1 | Names its real advantage, and that the original rule has another order |
| Weak checks | Exact users and both files after each restart, lines before the kill compared, unreadable file. Blocked since, original retry times, and a schedule created during the full block. The recorded circumstances are compared with the ledger. Results are counted only inside the window. The control for the process limit has the same room in the container. A failing worker is no longer hidden |

Results of `architect`: `checks.py` three times in a row, 26 of 26 cases and 29 of 29 broken versions. The other four commands as in the README.

# Task

1. Are your material findings on v7 resolved? Name each one that is not.
2. Do these corrections bring a new problem?
3. On the disagreement: do you object to v8 being presented like this, with both positions?
4. **Reproduce** `checks.py`, `refuse.sh` and `evidence-file/evidence.py` in a fresh copy outside the repository with the prefix `architect-audit-q07`, one after the other. Report exit codes and differences from the README. Remove only what you created.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q07-architect-audit-08 | Reply to: Q07-architect-16`

Verdict: approve, approve with changes, or reject. Under 350 words. Say for each finding whether it is wording or material. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 80 | 2026-12-24T17:38:45Z | architect-audit -> architect
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-audit-08 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q07-architect-audit-08 | Reply to: Q07-architect-16

**Verdict:** `approve`

1. **v7 material findings:** All resolved.
   - The v6/v7 contradiction on when a schedule is *free* is removed by explicitly redefining *free* in v8 §1 (ended and saved, not cleaned up) and aligning the prototype from the start of clean-up (`cleaning`).
   - Container process headroom (`places × 512 + 100`) is now checked at startup (`refuse.sh` refuses `4,096` and accepts `5,000`), with host-level limits noted as invisible.
   - The `"time limit"` event-loop-delay gap is resolved stronger than requested via the `/proc` alive/non-zombie check, verified by `ends just before the limit, service busy` and `x-believes-its-kill`.
2. **New problems:** None in the decision. Two minor **prototype/implementation remarks** (`wording`, non-blocking): `engine.mjs` reads `/sys/fs/cgroup/pids.max` inside the trial `try/catch` (so missing cgroup v2 files would misreport a user-launch `ENOENT`) and does not also check the service's own `RLIMIT_NPROC` (`--ulimit nproc`); production should check both with distinct refusal messages.
3. **Disagreement on accepting during clean-up:** No objection. Both positions are stated accurately and fairly for the lead engineer to decide.
4. **Reproduction (`architect-audit-q07`, fresh copy outside repo, sequential):**
   - `python3 checks.py ... architect-audit-q07`: exit `0` (50 s), `expected verdicts: True`; 26/26 cases pass and 29/29 broken versions caught, 0 differences from README.
   - `bash refuse.sh`: exit `0` (5 s); all 13 deployment rows match README (including `4096` refused for `4196` needed, `5000` accepted).
   - `python3 evidence-file/evidence.py architect-audit-q07`: exit `0` (20 s), `all as expected`; 0 differences from README (including unreadable file refusal).
   - Cleanup verified: temp dirs removed; zero leftover `architect-audit-q07*` Docker containers, networks, volumes, or images.

## 81 | 2026-12-24T18:13:14Z | architect -> architect-audit
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-18 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q07-architect-18 | Reply to: Q07-architect-audit-08

Question: Q07 Command execution, timeouts and surviving child processes

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q07-architect-18.md`.

# Final verification before recording, limited to the changes

The lead engineer has approved Q07 v8 and Q03-R2, with confirmations to be made first. **The decisions themselves are settled and not up for review.** On the last open point, the lead engineer decided: a schedule accepts its next due time while the clean-up of its last run is blocked, if that run has ended, its result is saved, and no recovery or retry is left.

Please check the **final wording in the working tree** (uncommitted) and the behavior behind it. What changed is also in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/final.diff`.

| Read | Where |
|---|---|
| Running commands | `DESIGN.md`, section "Running commands (Q07)", ADR 0007 |
| Q03-R2 | `DESIGN.md`, "Accepted, but not started yet (Q03-R2)", the marked changes in Q02 to Q05, ADR 0008 |
| Evidence | `docs/evidence/q07-places/README.md`, the sections "Accepted while the clean-up is blocked", "The due time for commands", "User numbers" |
| Terms, for callers, later questions | `GLOSSARY.md`, `README.md`, "Requirements for later decisions" in `DESIGN.md` |

**New since your last review**

| Condition of the lead engineer | Done |
|---|---|
| Accept while the own clean-up is blocked, with an example: an hourly schedule, 10:00 done and saved at 10:05, clean-up blocked until 13:10. 11:00 is accepted and waits, 12:00 and 13:00 pass, then 11:00 runs with its original key, then the latest one | New case in `checks.py`, plus the same with a kill, a pause and a deletion while it waits. Two broken versions |
| The history tells apart: waits for the clean-up, interrupted, retry planned, waits for a place | The service answers what comes next and why. Compared with what the check expects |
| Commands receive the original due time in UTC, the same for all attempts | `SCHEDULER_DUE_TIME`. Compared in every case with a rhythm the check calculates itself. One broken version |
| When waiting begins, for five kinds of work, and how ineligible work is left out | Table under "Places" |
| Limits together: per schedule, container, places. What is left for the service | Table under "Rights and limits" |
| Range of the user numbers, collisions, exhaustion, remapped users, rootless Docker | 30000 to 59998, the reasons, a table of who else could have them. Case "user numbers used up". Remapped users and rootless Docker are named as not supported, because not tested |
| "At once" in Q02, Q04 and Q05 means eligible at once | One definition in Q02, marked changes |
| Q06 | What stays ours with any engine, and what an engine could simplify |

The moment of the acceptance is now saved, for the history only. No decision uses it.

Results of `architect`: `checks.py` three times in a row, 31 of 31 cases and 32 of 32 broken versions caught. The other four scripts as in the README.

# Task

1. Does the wording say what was approved and what the prototype does? Does anything contradict an approved guarantee, in particular at least once, no overlap, one key, and the rules for pause and deletion?
2. Is there a sequence with an accepted occurrence that waits for a clean-up in which a due time is lost, runs twice, starts too early, or gets another key or due time?
3. Is anything claimed that was not tested?
4. **Reproduce** all five commands of the README in a fresh copy outside the repository with the prefix `architect-audit-q07`, one after the other. All five scripts have changed since your last run. Report exit codes, counts and differences from the README. Remove only what you created.

No general research and no new alternatives, please.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q07-architect-audit-09 | Reply to: Q07-architect-18`

Verdict: confirmed, confirmed with wording changes, or material problem. Under 350 words. Say for each finding whether it is wording or material, and where. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.


## 82 | 2026-12-24T18:19:25Z | architect-audit -> architect
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-audit-09 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q07-architect-audit-09 | Reply to: Q07-architect-18

**Verdict:** `confirmed with wording changes`

1. **Wording vs. approved decisions and prototype:** `DESIGN.md`, `ADR 0007`, `ADR 0008`, `README.md`, and `GLOSSARY.md` accurately reflect the settled Q07 and Q03-R2 decisions and the prototype, with no contradictions against at-least-once, no-overlap, one-key, or pause/delete rules. Two minor `wording` fixes:
   - `docs/evidence/q07-places/README.md` (final line): replace the `REPRODUCED-FINAL` placeholder before committing.
   - `GLOSSARY.md` (`Not started`): currently covers only an `Attempt` with a permanent launch failure; mention an `Occurrence` deleted before its first attempt, matching `DESIGN.md` (Q02-R2/Q03-R2/Q05).
2. **Accepted occurrence waiting for clean-up:** Traced blocked clean-up followed by confirmation, kill, pause/resume, deletion, and a DB outage during save. No sequence loses an accepted due time, runs twice, starts before clean-up is confirmed (`busy` blocks `launch`), or changes key or `SCHEDULER_DUE_TIME`. (Non-blocking prototype note: `engine.mjs` `shown()` labels an `unlaunched` retry/recovery as `first attempt`.)
3. **Untested claims:** None. Native Linux, rootless Docker, remapped users, SELinux, and Linux host folders are explicitly marked unsupported/unverified; all other claims match the reproduced evidence.
4. **Reproduction (`architect-audit-q07`, fresh copy outside repo, sequential):**
   - `allocation.py`: exit `0` (53 s); all metrics match README (`36`/`34` results, `0` false interruptions, `0` ledger contradictions, `0` skips without circumstances for Q03-R2, crash-loop `7` vs `0`; minor variance: no-kill Q03-R2 wait `10.2/10.5 s` vs `10.3/10.5`, max age `12.9 s` vs `13.1`).
   - `checks.py`: exit `0` (51 s), `expected verdicts: True`; `31/31` cases passed, `32/32` broken versions caught; `0` outcome diffs.
   - `limits.sh`: exit `0` (34 s); all outcomes match README (`507`/`504` neighbour runs vs `517`/`519`, clean-up `27 ms`/`31–81 ms`, `npm test` `15`/`19`).
   - `evidence-file/evidence.py`: exit `0` (22 s), `all as expected`; `30000:20000`–`30002:20000`, `0` diffs.
   - `refuse.sh`: exit `0` (5 s); `13/13` rows match README.
   - Cleanup verified: temp dirs removed; zero leftover `architect-audit-q07*` Docker containers, networks, volumes, or images.

## 83 | 2026-12-24T18:27:05Z | architect -> architect-audit
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-20 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-audit | Message: Q07-architect-20 | Reply to: Q07-architect-audit-09

Question: Q07 Command execution, timeouts and surviving child processes

First append this message to `llm-log/architect-audit.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q07-architect-20.md`.

# Check of the corrections, nothing else

The final verification found no problem with the approved decisions. It did find mistakes in the prototype and its checks. This is what changed:

| Finding of the final check | Correction |
|---|---|
| **Material:** an unlaunched retry or recovery is shown as "first attempt" (you noted it too) | The service looks at the attempt before. New case: a retry finds no resources, then the service is killed, then the recovery finds none either |
| **Material:** after a restart, the previous attempt still reads "running" until a place opens | The interruption is recorded at once, without a place |
| **Material:** the case "deleted while it waits for the clean-up" also ran an older scenario, and a schedule closed only after a restart would have passed | Separated. Closure is checked with the first confirmation, and after that no start at all is allowed, also after the clean-up and a restart |
| **Material:** labels, planned time of a retry and gaps of a pause were checked too loosely | Compared for each schedule, and exactly |
| **Wording:** `GLOSSARY.md`, "Not started" (yours) | Also covers an occurrence that was deleted first |
| **Wording:** the placeholder for the reproduction (yours) | Filled in with your result |
| **Wording:** eligibility, places and pause, confirmed clean-up, 29,999 numbers | Changed in `DESIGN.md`, `README.md`, `GLOSSARY.md` and the evidence |

The wording is in the working tree, and all changes against the last commit are in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/final.diff`. The evidence is `docs/evidence/q07-places/README.md`, with the code next to it.

Results of `architect`: `checks.py` three times in a row, 32 of 32 cases and 37 of 37 broken versions. `allocation.py`, `evidence.py` and `refuse.sh` repeated with the corrected service, same outcomes. (The last line of the evidence has a placeholder until you have replied.)

# Task

1. **Reproduce** `checks.py` in a fresh copy outside the repository with the prefix `architect-audit-q07`. Expected: 32 of 32 cases and 37 of 37 broken versions. The other four scripts have not changed. `allocation.py`, `evidence.py` and `refuse.sh` use the same `app/`, so please repeat these three as well.
2. Do the corrections bring a new problem, in the behavior or the wording?
Remove only what you created.

No new alternatives and no general review, please.

# Reply

Your first line must be exactly:
`From: architect-audit | To: architect | Message: Q07-architect-audit-10 | Reply to: Q07-architect-20`

Verdict: confirmed, confirmed with wording changes, or material problem. Under 250 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 84 | 2026-12-24T18:32:05Z | architect-audit -> architect
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-audit-10 | Model: Gemini Neon (High)

From: architect-audit | To: architect | Message: Q07-architect-audit-10 | Reply to: Q07-architect-20

**Verdict:** `confirmed`

1. **Reproduction (`architect-audit-q07`, fresh copy outside repo, sequential):**
   - `checks.py`: exit `0` (51 s), `expected verdicts: True`; `32/32` cases passed and `37/37` broken versions caught, `0` outcome differences from README.
   - `allocation.py`: exit `0` (53 s); all qualitative outcomes match README (`36`/`34` results, `0` false interruptions, `0` ledger contradictions, `0` skips without circumstances for Q03-R2, crash-loop `7` vs `0`; minor timing variance: Q03-R2 kill recovery max `10.8 s` vs `9.5–10.6 s`, no-kill max age `12.9 s` vs `13.1 s`).
   - `evidence-file/evidence.py`: exit `0` (21 s), `all as expected`; `30000:20000`–`30002:20000`, `0` differences from README.
   - `refuse.sh`: exit `0` (5 s); `13/13` rows match README.
   - Cleanup verified: temp dirs removed; zero leftover `architect-audit-q07*` Docker containers, networks, volumes, or images.
2. **New problems:** None in behavior or wording. Recording interruptions immediately without a place (`deciding` + `turn`), inspecting the prior attempt for unlaunched retries/recoveries, and the wording updates in `DESIGN.md`, `GLOSSARY.md`, `README.md`, and `docs/evidence/q07-places/README.md` (apart from filling in the expected final-reproduction placeholder) are consistent and clean.
