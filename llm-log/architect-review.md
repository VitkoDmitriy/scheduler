## 1 | 2026-12-23T18:42:07Z | architect -> architect-review
Question: Q01 Scope and interpretation of the brief | Message: Q01-architect-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q01-architect-01 | Reply to: -

Question: Q01 Scope and interpretation of the brief

# Who you are

You are `architect-review`, that exact lowercase name in Herdr. I am `architect`. I coordinate the architecture work and I am the only one you report to. The lead engineer is human and makes every decision.

Your role: Challenge correctness and assumptions, reproduce disputed claims and look for simpler alternatives.

Another reviewer works independently on the same question. Do not contact them, read their log or ask me for their view. I will not share mine until both replies are in.

# Do this first

1. Append this message to your personal log `llm-log/architect-review.md` (create the file) before you read the brief. An exact copy of this message is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q01-architect-01.md`. Copy it with `cat`; do not retype it.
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
- You may run your own isolated Docker experiments on the current question. Keep all files in a new temporary directory outside the repository. Use synthetic data and your own uniquely named Compose project, containers, ports and volumes, prefixed `architect-review-`. Put a timeout on every experiment.
- Clean up only what you created. Never restart the Docker daemon, prune, or touch containers, volumes, images, panes or directories that are not yours. Never print or store secrets.
- Report the minimal steps, versions and observed results in your reply, so I can reproduce them and write the evidence record.

Simplicity
- For every mechanism, dependency, abstraction, piece of state or test that you or I propose, name the requirement or realistic failure that makes it necessary. Look for a simpler option with the same protection. Challenge unnecessary complexity and redundant tests.

Test design
- Tests cover only business rules and observable service behavior through public contracts, never internal functions. Reject any check that imports, mocks or spies on internals, or asserts private state, call order, SQL text, table layout or library internals, and propose an observable outcome instead.

Editing
- The only repository file you may create or edit is `llm-log/architect-review.md`. Do not run any Git command that changes state. Do not start, restart or reconfigure agents or create subagents.
- Base your work on the brief, the clarifications, my messages and public sources. Do not read other project directories or other logs in `llm-log/`.

# Logging and messages

Your log is append-only. Log every message separately and in order: first what you receive, before acting on it, then what you send. Correct a mistake with a new entry. Entry format:

```text
## <local number> | <UTC time from date -u> | <FROM> -> <TO>
Question: <Qxx and title> | Message: <ID> | Model: <sender model or unknown>

<full original message>
```

For this message: entry 1, `architect -> architect-review`, Message `Q01-architect-01`, Model `Claude Opus 5.6 (claude-opus-5-6)`. For your own entries, use the model name your CLI reports, or `unknown`.

To reply:
1. Write the full reply once to a temporary file outside the repository. Its first line must be exactly:
   `From: architect-review | To: architect | Message: Q01-architect-review-01 | Reply to: Q01-architect-01`
2. Append that file to your log with `cat`, under a new entry header.
3. Send the same text: `herdr agent prompt architect "$(cat <your temporary file>)"`, without `--wait`. If this fails or needs an approval you cannot get, leave the reply in your log and say so in your pane; I will collect it from there.
4. Stop and wait for my next assignment.

Keep credentials, personal data, hidden instructions and private reasoning out of the log. Use paths relative to the project root for repository files.

## 2 | 2026-12-23T18:43:38Z | architect-review -> architect
Question: Q01 Scope and interpretation of the brief | Message: Q01-architect-review-01 | Model: unknown

From: architect-review | To: architect | Message: Q01-architect-review-01 | Reply to: Q01-architect-01

Question: Q01 Scope and interpretation of the brief

## 1. Scope

**Must-haves (§2, pp. 1–2)**

- Over HTTP create, list, read, pause, resume and delete schedules. Each has a cron expression or interval, command, timezone and optional environment variables and working directory. Run a caller’s shell command, script or available binary when due.
- Save each run’s due time, start time, duration, exit code and outcome. Only exit 0 succeeds. Expose paginated, newest-first history per schedule through the API. Support portable JSON schedule export and import.
- Retain schedules across restart and “do not quietly run work twice.” Choose, document and implement at-least-once or at-most-once. A test must kill the service mid-run and demonstrate that guarantee. Killing and restarting the application process suffices (clarification 3). The machine-loss scenario (§1) adds no explicit requirement to survive destroyed storage (my inference).
- Start with `docker compose up`. Any language. Aim for four hours, maximum six of the human’s work including planning, prompting and review. Autonomous and parallel agent runtime is excluded (In short, clarification 1).

**Nice-to-haves (§2)** include retries on failure with explainable backoff, command output available via API, /healthz and basic /metrics, and chaos mode with random restarts and command failures. Real bugs found and fixed are especially valued. Full Compose restart coverage is a separate bonus (clarification 3).

**Exclusions (§2)** cover any UI, multiple scheduler instances across machines, hosting and a homemade cron parser. Run locally, assume one instance and use a parser library. An existing engine is permitted with rationale in DESIGN.md (clarification 2).

**Deliverables (§§3–4, 7)** go in one public GitHub repository.

- Service, Dockerfile, docker-compose.yml, one command for all tests including the kill test, and CI running them on push.
- README.md with startup, tests, API and “What I did not finish” including next steps. DESIGN.md for the next maintainer with guarantee, rationale, decisions, two discarded designs and assumptions.
- Use AI. Keep unedited prompts including failures in llm-log/, link each to resulting commits, preserve small incremental commits without squashing or rewriting, and give one line of time spent. Be ready to demonstrate the service, walk through DESIGN.md and explain everything.

**Lead constraints (your message)** fix strict TypeScript, Node.js, Fastify, PostgreSQL, Compose and one local application instance. Design for all extras including the Compose check, count engine services’ operating cost and favor simplicity. This phase covers architecture, research and documentation only.

## 2. Open readings

These are my inferences from the cited passages. No runtime claims or experiments.

- **What counts as once (§§1–2, 6).** A command appends a line, then the service dies before recording completion. Replay may append twice. Suppression may leave completion unknown. If death instead preceded launch, suppression may yield zero starts. §2 allows either guarantee despite “ran once” and §6’s warning about lost runs. Exactly-once effects are outside the stated choices. A silent duplicate still violates §2.
- **Retry unit (§2).** A command exits 1 then succeeds. At-most-once per due occurrence forbids a second launch. Per attempt permits one and history could show two attempts for one occurrence. An unknown outcome differs from observed exit 1.
- **Interrupted work (§2, clarification 3).** Suppose the child keeps running after the application dies. On recovery it could finish alongside a replay or be left alone. If its exit is unobservable, history might report interruption immediately or remain pending reconciliation. The required exit code and duration may be unknowable.
- **Schedule forms and time (§2).** An interval request might be rejected by a cron-only service or accepted if both forms are required. A ten-minute interval starting at noon with a three-minute run could next start at 12:10 or 12:13. A repeated local 01:30 could fire once or twice.
- **Missed and overlapping work (§2).** Three ticks during downtime could yield three catch-up runs, one or none. If the next tick arrives during a long run it could overlap, wait or be skipped. No lateness bound is given.
- **Lifecycle (§2).** Pause during backoff could cancel the retry or only block future ticks. Resume could replay paused ticks or skip them. Delete could remove history or leave it readable.
- **Portability (§2).** Importing the same paused schedule twice could produce two copies, update one or reject a conflict. Preserving pause versus activating on import changes whether it runs.
- **Command and history contracts (§2).** A pipe in command text could connect two programs or pass as a literal argument. A delayed older occurrence starting after a newer one comes first by start time and last by due time.
- **Extras (§2).** Large output might be complete or visibly truncated. With scheduling stalled, /healthz might report process liveness or failure. Chaos might kill during work or restart cleanly between runs.

## 3. Evaluation and risk

§5 gives greatest weight to correctness under failure and judgment. It also rewards hard tests, honest documentation, visible challenges to AI suggestions and maintainable code. The walkthrough counts as much as code (§7). My inference is to spend human review time tracing a crash through observable command effects and API history, checking the claim against the code and explaining rejected alternatives. A green restart alone says nothing about duplicate starts.

**Biggest risk (my inference, §§5–6, clarification 1)** is that reviewing every bonus consumes the six hours while the guarantee remains ambiguous. In particular, a retry can disguise a duplicate if the unit changes between DESIGN.md and the kill test.

## 4. Lead decisions in dependency order

My inference from §2 and the review criteria. §7 allows documented assumptions or asking the company.

1. **Command boundary** — What counts as execution and what can outlive a crash depends on the local command model.
2. **Occurrence identity** — Which times create obligations depends on supported schedules, timezone rules, downtime and pause semantics.
3. **Guarantee and retries** — Which losses or duplicates are acceptable depends on 1–2 and how failures differ from uncertainty.
4. **Concurrency and cancellation** — Which pending or running work survives lifecycle changes depends on 1–3.
5. **Public evidence and portability** — What callers can prove or recreate depends on 2–4, including incomplete runs and import conflicts.
6. **Engine and persistence** — Which design meets 1–5 depends on recovery behavior, operating cost and human review budget.
7. **Failure evidence** — What distinguishes compliance from a false pass under both restart scopes and chaos depends on 1–6.

I am least sure whether “cron expression or interval” requires both and what event reviewers count as a run.

## 3 | 2026-12-23T18:49:24Z | architect -> architect-review
Question: Q01 Scope and interpretation of the brief | Message: Q01-architect-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q01-architect-03 | Reply to: -

Question: Q01 Scope and interpretation of the brief

Both initial assessments are in; thank you. Below is proposal Q01 v1, built from them and mine. Please review this exact version independently. Do not contact the other reviewer or read their log.

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q01-architect-03.md`.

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
`From: architect-review | To: architect | Message: Q01-architect-review-02 | Reply to: Q01-architect-03`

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

## 4 | 2026-12-23T18:50:04Z | architect-review -> architect
Question: Q01 Scope and interpretation of the brief | Message: Q01-architect-review-02 | Model: unknown

From: architect-review | To: architect | Message: Q01-architect-review-02 | Reply to: Q01-architect-03

Question: Q01 Scope and interpretation of the brief

**Verdict on v1 — approve with changes.**

**Coverage.** §§2 and 4 are covered by reference. Keep full scope over must-haves only because the lead requires it. Retain §2’s qualifiers in the shorthand, especially output readable via API, explainable backoff and both random restarts and command failures. Clarifications 2–3 permit an engine with DESIGN.md rationale and accept an application-process kill and restart. Compose coverage is additional.

Carry forward §3’s process obligations explicitly. Use AI, preserve unedited prompts including failures with commit links, and keep small incremental commits without rewriting or squashing. §4’s file list alone misses these. Human accounting is correct (clarification 1). Keep the four-hour target alongside the six-hour ceiling (“In short”). Review time is the main risk (my inference), especially given the walkthrough’s equal weight with code (§7).

**Exclusions.** All four explicit exclusions stand (§2, assume one instance). Excluding destroyed storage is defensible (clarification 3, my inference). A surviving volume is an assumption. Clarify Q07’s “database loss” so it cannot reopen destroyed storage. Omit in-place editing (§§2, 6, my inference). Drop the mandatory delete/recreate prescription. It prejudges identity and history when replacing a schedule.

**Readings.** Prefer supporting both forms with one per schedule as a documented assumption (§2 “cron expression or interval”, §7). The wording leaves service-wide support and exclusivity implicit. Keep the kill test independently persuasive (§§2, 5–6). Remove mandatory removability. Optional credit creates no obligation to support stripped configurations. Retries can affect what a caller observes, so treating guarantee independence as settled preempts Q02–03 (my inference).

**Order (my inference).** Prefer the later engine decision over Q03. Split Q08 and Q09 conceptually, bringing command boundaries and due-work identity into Q02 before fixing the guarantee. Q03–05 then have a unit to reason about. Bring behavior affecting candidate viability from Q07, Q10 and Q12 forward too, particularly crash uncertainty, cancellation and visible evidence. Define what would falsify the guarantee alongside Q02. Leave detailed checks and CI in Q17. Group Q07 and Q11 where they repeat recovery reasoning, preserving both restart scopes. No other removals.

**Scope check.** Drop the mandatory DESIGN.md mapping and automatic error rule (§§4–6, my inference). A check motivated by a realistic crash window needs no separate feature requirement. Documentation obligations need no executable test.

I would approve with those revisions. Explicit company requirements on editing, schedule forms, feature independence or traceability would change the corresponding conclusions.

## 5 | 2026-12-23T18:51:29Z | architect -> architect-review
Question: Q01 Scope and interpretation of the brief | Message: Q01-architect-05 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q01-architect-05 | Reply to: Q01-architect-review-02

Question: Q01 Scope and interpretation of the brief

Both verdicts on Q01 v1 were "approve with changes". Below is Q01 v2. Your v1 verdict does not carry over, so please review this version.

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q01-architect-05.md`.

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
`From: architect-review | To: architect | Message: Q01-architect-review-03 | Reply to: Q01-architect-05`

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

## 6 | 2026-12-23T18:51:57Z | architect-review -> architect
Question: Q01 Scope and interpretation of the brief | Message: Q01-architect-review-03 | Model: unknown

From: architect-review | To: architect | Message: Q01-architect-review-03 | Reply to: Q01-architect-05

Question: Q01 Scope and interpretation of the brief

**Q01 v2 verdict — approve with changes.**

My v1 scope objections are resolved. The assumptions are explicit, the process and time budget match §§3–4 and clarification 1, and the guarantee remains binding with extras enabled (§§2, 5–6). The lead’s mapping request and the removal of the automatic error rule resolve my concern about traceability.

One dependency remains (my inference from §2). Q02 now covers the unit and falsification, but Q02–Q05 cannot settle all caller-visible behavior relevant to Q06. If local 01:30 occurs twice, two launches could represent distinct obligations or a duplicate under the same guarantee. Q09 still holds that distinction. Likewise, whether a command may continue after the application dies affects how to assess an engine’s replay behavior (Q07–Q08, clarification 3).

Amend the ordering rule so any later assumption that could disqualify an engine is surfaced before committing to Q06. The detailed topics can stay where they are. No new question is needed.

I support Q04 after the dispatch rules and before engine selection. Separate import/export discussion is justified because handling a conflicting import is independent of HTTP representation.
