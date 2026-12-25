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

## 7 | 2026-12-23T19:02:14Z | architect -> architect-review
Question: Q02 Execution guarantee | Message: Q02-architect-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q02-architect-01 | Reply to: -

Question: Q02 Execution guarantee

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q02-architect-01.md`.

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
`From: architect-review | To: architect | Message: Q02-architect-review-01 | Reply to: Q02-architect-01`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.
## 8 | 2026-12-23T19:04:18Z | architect-review -> architect
Question: Q02 Execution guarantee | Message: Q02-architect-review-01 | Model: unknown

From: architect-review | To: architect | Message: Q02-architect-review-01 | Reply to: Q02-architect-01

Question: Q02 Execution guarantee

## Recommendation

Choose one service-wide **at-least-once** guarantee with explicit recovery of interrupted commands. My inference from §§1–2, 5–6 and approved Q01.

The unit is an owed occurrence, identified by schedule identity and original nominal due instant in UTC. Derive eligibility from the schedule and public policies, never from whether the scheduler happened to persist a run before dying. Recovery preserves that key. Count actual entries into the registered command. Enqueueing, claiming and recording “running” prove none.

For a runnable, terminating command within limits, given surviving data, eventual availability, capacity and sufficient uninterrupted time, promise at least one start **and** keep recovering until one execution yields a durably recorded exit. An interrupted start alone cannot discharge the obligation. A known nonzero exit satisfies execution and counts as failure (§2). Further failure retries belong to Q04. Unlaunchable commands require visible failure. No promise of success, unique effects or rollback.

Expose the occurrence key to the command so callers can suppress duplicate effects. History must distinguish attempts, uncertainty and reasons for replay under that key. A possible launch is not a confirmed start. Preserve unknown fields honestly. Once an outcome is durable, recovery alone must never launch again. This additional rule addresses “do not quietly run work twice” (§2).

**Strongest alternative.** At-most-once protects an irreversible command when replay is worse than omission. Never reissue uncertain work. Strictly one start per occurrence conflicts with failure retries. The compatible, weaker promise is at most one initial start plus one per publicly authorized retry following established failure. A new attempt ID alone authorizes nothing. Zero starts or partial work after a crash are possible. I prefer recoverability given §6 and Q01. Per-schedule choice doubles the recovery rules callers must understand without a stated need.

## Kill boundaries

My inference. Compare a single crash with no separately authorized retries. In both designs schedules survive. History below is what the caller should eventually see.

| Crash point | At least once | At most once |
|---|---|---|
| Owed, provably unlaunched | Execute and record normally. No prior effects. | Same. |
| Launch possible but actually not yet started | Mark uncertainty, replay, record outcome. Only replay acts. | Report uncertainty. Zero starts and effects. |
| Started before first business effect | If outcome unavailable, mark interruption and replay. | Leave unresolved outcome visible, no replay. Possibly no effect. |
| Partial or complete effects before exit | Same recovery. Effects can repeat. | Same suppression. Partial effects may remain. |
| Exited before durable outcome | Even exit 0 may be lost. Report uncertainty and rerun if unrecoverable. Effects can repeat. | No rerun. Effects may be complete despite unknown result. |
| Durable outcome before any remaining acknowledgement | Preserve outcome and effects, no recovery replay. | Same. |

A surviving command could still act in either design. Recover trustworthy results where available. Otherwise replay may overlap the survivor. Q07 must establish that boundary. Q03–05 define eligibility, overlap, retries and cancellation. None blocks choosing the guarantee for an already running occurrence.

## Independent falsification

Use the same public scenario for either implementation and both restart scopes (clarification 3, Q01). Untested proposal.

- Register one isolated recurring probe via HTTP. Independently predict two consecutive due instants D and E, far enough apart for recovery before E. Require command-visible nominal identity. An observer outside Compose durably records a test token, due instant, fresh probe-generated invocation ID and observer time on START and END. Preserve every invocation even if the service reuses IDs.
- The first invocation waits after acknowledged START. Hard-kill the executing application including this probe while blocked. Confirm termination before restarting. Killing just a web frontend is insufficient. Let subsequent probes write END and exit 0. Repeat with the same kill followed by full Compose teardown and startup preserving data.
- At least once requires another D START and matching END before E, plus the corresponding recorded success and visible interrupted predecessor. Dropping D while fabricating success fails. A bare start guarantee would already pass before the kill.
- At most once requires exactly the original D START throughout observation and no D END. Replaying D while overwriting history fails. Both require independently witnessed E START and END on the same schedule at the expected time plus API success. A dead schedule fails.
- Agree finite startup, recovery and dispatch deadlines upfront for this healthy fixture. Missing a deadline falsifies that bounded promise. A timeout alone cannot disprove unbounded eventuality. A finite pass cannot exclude later duplicates.

The gate reliably targets mid-command, optionally before or after a witnessed effect. Public completion permits a post-outcome kill. Neither precisely targets claim-to-launch or exit-to-persistence gaps. Starts killed before first witness can escape detection.

For a private Linux PID namespace, [Docker kill](https://docs.docker.com/reference/cli/docker/container/kill/) defaults to SIGKILL on the main process. Losing [namespace PID 1](https://man7.org/linux/man-pages/man7/pid_namespaces.7.html) kills remaining members. Verify this topology for each candidate.

I would reconsider if real commands cannot tolerate or suppress duplicates and the lead accepts visible omissions, or if durable recovery cannot be demonstrated within budget.

## 9 | 2026-12-23T19:06:46Z | architect -> architect-review
Question: Q02 Execution guarantee | Message: Q02-architect-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q02-architect-03 | Reply to: Q02-architect-review-01

Question: Q02 Execution guarantee

Both initial replies are in. Below is proposal Q02 v1. Please review this exact version independently. Do not contact the other reviewer or read their log.

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q02-architect-03.md`.

# Task

1. Reproduce the experiment in `docs/evidence/q02-kill-moments/` with your own temporary directory and the prefix `architect-review-q02`. It takes about 35 seconds:
   `python3 docs/evidence/q02-kill-moments/run.py "$(mktemp -d)" architect-review-q02`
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
`From: architect-review | To: architect | Message: Q02-architect-review-02 | Reply to: Q02-architect-03`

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
## 10 | 2026-12-23T19:08:13Z | architect-review -> architect
Question: Q02 Execution guarantee | Message: Q02-architect-review-02 | Model: unknown

From: architect-review | To: architect | Message: Q02-architect-review-02 | Reply to: Q02-architect-03

Question: Q02 Execution guarantee

**Verdict on v1 — approve with changes.** I prefer service-wide at-least-once through a saved exit. It addresses lost work (§6) and makes the kill test meaningful after a start (§§2, 5). At-most-once fits irreversible effects if omissions are acceptable.

**Promise boundaries (my inference)**

- Kill A mid-command. Recovery saves “interrupted”. Kill again before B starts. If that counts as a saved outcome, promise 2 suppresses B forever, violating 1. Only a saved command exit discharges the obligation. Repeat recovery through any number of interruptions. A prelaunch record proves intent. “Interrupted” must allow unknown start, effects and continued execution.
- Save exit 1, start an authorized retry, kill it. Promise 3 already forbids the retry, and 2 forbids its recovery. Limit 2–3 to recovery of the particular execution owed, including any separately authorized retry. Q04 owns authorization. A process can finish before its exit is saved, so describe lost evidence, not necessarily interrupted execution.
- Require a launchable command with an observable exit. Name inability to start as an exception. Qualify “always covered” for Q05 cancellation. A recovery cap would weaken 1 if the service later stabilizes.
- Keep a stable key distinct across occurrences. It alone cannot prevent simultaneous copies both acting. Naturally idempotent commands also exist. Require durable evidence of intent before launch without prescribing a separate record.

**Counterexamples (static analysis)**

- Combine afterwork with fake-success. D writes start and done, waits, dies. Recovery invents success. Later ticks run. All proposed checks pass. Likewise a replay after durable success passes if both starts are recorded. The README illustrates selected failures, not general detection.
- A delayed D replay can impersonate missing E by timestamp. A correct slow recovery can miss an arbitrary window. Require a declared healthy-fixture bound. Check progress separately from at-most-once safety.
- Gate a probe before exit, confirm the original dies with the executor, and require a fresh D invocation reaching done after restart even if the original wrote done. Check matching public exit and interrupted history, then restart after visible success and reject further D starts. Require E independently. Record probe-generated invocation IDs and compare command-visible keys across D attempts and E against independently predicted dues. Without keys promise 4 is untested.
- This proves neither the exact exit-to-save gap nor completeness of invisible prelaunch attempts. Random kills offer no certainty.

**Observed results — inspection only.** Python 3.9.6, Docker CLI 29.6.2. Docker socket access denied on version check. Approval policy rejected escalation. No containers launched or results reproduced.

run.py:9,27–36 uses timed sleeps and can kill after marker timeout. Lines 39–55 bucket events separately and use private SQL attempt counts by position, omitting due values. The verdict never checks outcome truth or overlap. service.mjs:28–32 injects the claim crash internally and supplies no occurrence key. run.py:71–74 also risks removing pre-existing prefix matches on setup failure. Track only owned resources.

## 11 | 2026-12-23T19:12:57Z | architect -> architect-review
Question: Q02 Execution guarantee | Message: Q02-architect-05 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q02-architect-05 | Reply to: Q02-architect-review-02

Question: Q02 Execution guarantee

Both verdicts on Q02 v1 were "approve with changes". Below is Q02 v2, and the experiment has been rewritten. Your v1 verdict does not carry over.

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q02-architect-05.md`.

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
`From: architect-review | To: architect | Message: Q02-architect-review-03 | Reply to: Q02-architect-05`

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
## 12 | 2026-12-23T19:13:45Z | architect-review -> architect
Question: Q02 Execution guarantee | Message: Q02-architect-review-03 | Model: unknown

From: architect-review | To: architect | Message: Q02-architect-review-03 | Reply to: Q02-architect-05

Question: Q02 Execution guarantee

**Verdict on v2 — approve with changes.** Keep at-least-once. V2 resolves my v1 concerns about repeated crashes, lost exit evidence, recovery limits, unlaunchable commands and fabricated success after the last effect. HTTP history and fresh invocation IDs improve the evidence.

**Promise 2.** Every new launch is already a different attempt by definition. “Never repeats that attempt” lets recovery relaunch a completed occurrence under a fresh attempt ID. Say that after a saved exit, another launch for that occurrence requires separate Q04 authorization. Recovery may resume an interrupted authorized retry.

**False pass.** Let D recover correctly. Dispatch E twice, have both invocations finish with E’s key, and expose one success. This violates promise 3 and §2. run.py:68,72–75 checks start counts only for D and accepts any completed E alongside one success. Compare witnessed starts with public attempts for both occurrences.

**False failure.** If the executor survives and its result remains recoverable, the original command can finish with one saved exit and no interruption. That satisfies v2. Require a fresh launch only in a fixture that establishes loss of the original execution. run.py:41–43,64–67 applies that requirement even to the supervised variant.

**Identifier.** Keep promise 4 as a caller protection inferred from replay risk (§§1–2), with delivery in Q07. Because service.mjs:35 uses due time alone, this single-schedule experiment misses collisions between two schedules due simultaneously.

**Inspection only.** All counterexamples are static. No Docker results independently observed.

## 13 | 2026-12-23T19:16:58Z | architect -> architect-review
Question: Q02 Execution guarantee | Message: Q02-architect-07 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q02-architect-07 | Reply to: Q02-architect-review-03

Question: Q02 Execution guarantee

architect-audit approved v2; architect-review approved it with changes. I accepted those changes, and two of them are material, so please recheck v3.

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q02-architect-07.md`.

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
`From: architect-review | To: architect | Message: Q02-architect-review-04 | Reply to: Q02-architect-07`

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
## 14 | 2026-12-23T19:17:17Z | architect-review -> architect
Question: Q02 Execution guarantee | Message: Q02-architect-review-04 | Model: unknown

From: architect-review | To: architect | Message: Q02-architect-review-04 | Reply to: Q02-architect-07

Question: Q02 Execution guarantee

**Verdict on v3 — approve with changes.** Promise 2 and the E check resolve my objections. Static inspection only.

The survivor exception exempts only the fresh start. A recovered original can legitimately show one success and zero interruptions. Apply the exception to the interruption requirement too. run.py:67–68 still requires both for supervised runs. That expectation fits this prototype’s replay policy, but cannot judge every engine.

One false pass remains. If recovery credits success to the killed attempt and marks its completed replacement interrupted, run.py:68 accepts the totals. Promise 3 explicitly forbids this. Check which public attempt received each outcome using attempt chronology for this sequential fixture.

## 15 | 2026-12-23T19:37:59Z | architect -> architect-review
Question: Q02 Execution guarantee | Message: Q02-architect-09 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q02-architect-09 | Reply to: Q02-architect-review-04

Question: Q02 Execution guarantee

The lead engineer accepts at-least-once and the stable identifier as the direction, but did not approve v4. Below is Q02 v5. This is one independent review round; afterwards I take the result to the lead engineer.

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q02-architect-09.md`.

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
`From: architect-review | To: architect | Message: Q02-architect-review-05 | Reply to: Q02-architect-09`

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
## 16 | 2026-12-23T19:39:53Z | architect-review -> architect
Question: Q02 Execution guarantee | Message: Q02-architect-review-05 | Model: unknown

From: architect-review | To: architect | Message: Q02-architect-review-05 | Reply to: Q02-architect-09

Question: Q02 Execution guarantee

**Verdict on v5 — approve with changes.** Keep at-least-once through a saved result for launchable commands and the stable occurrence key.

**1. No overlap — partially met.**

- **Must change.** Require a private PID namespace and completed teardown before replacement. [Linux PID namespaces](https://man7.org/linux/man-pages/man7/pid_namespaces.7.html) support the crash argument when namespace PID 1 exits. A live retry after exit 1 can still overlap a detached helper. Make absence of surviving helpers a precondition of that retry too. Q07 can choose how.
- **Must change.** probe.sh:4–11 samples one helper. It can stop ticking just before the replacement starts and exit just afterwards. run.py:71 passes. Even 0.2 s is a polling interval, not a detection bound. For the overlap fixture, hold the detached helper until explicitly released and establish its presence before killing. Have the replacement report contention on an independent nonblocking [file lock](https://man7.org/linux/man-pages/man2/flock.2.html) held by the helper. This witnesses a live holder at the check. The lifecycle argument still carries the general guarantee.

**2. Bounded harm — partially met.**

- **Must change.** Interrupt A and B twice. A wins the sole repeated-recovery slot and hangs. Healthy B waits forever even with uninterrupted service and storage (recovery-limits/service.mjs:30–34). Also, one poisonous occurrence holds every later healthy occurrence of its schedule indefinitely. State progress requires fair admission, eventual slot release and uptime covering delay, queueing, execution and saving. Bring the hold constraint to Q03 explicitly.
- **Must change.** The perpetually crashing command never completes under v5’s definition. The table cannot claim its guarantee was demonstrated. Four crashes/hour is a steady-state estimate per capped occurrence. Several independent bad schedules can crash the service much more frequently. The experiment counts command markers over 40 seconds, not saved results or eventual progress.
- **Suggestion.** Keep backoff, serialization and the hold against fresh crashes. Drop fewest-interruptions priority in favor of earliest eligible time with fair ties. Otherwise new low-count recoveries can continually overtake old ones. No hard cap because prelaunch crashes can consume it.
- **Must change.** The proposed 30-second second delay exceeds kill-moments/run.py’s entire 22.5-second observation from D. A compliant twice-interrupted service fails lines 65–74 without a fresh start. Size the fixture for policy delays before running it.

**3. Key and retry — met in design.**

- **Must change.** run.py:75–81 compares only present groups. Dropping schedule B entirely passes the collision scenario. Require both D witnesses before crediting distinct keys.
- **Must change.** kill-moments/service.mjs:42–43 saves the exit and closes the occurrence separately. Kill between them and lines 13–18 reopen a successful occurrence. The delayed second kill can miss this. Make the two changes atomic or honor the saved exit on recovery ([PostgreSQL](https://www.postgresql.org/docs/17/tutorial-transactions.html), [node-postgres](https://node-postgres.com/features/transactions)). The prototype currently violates promise 2 in that window.

**4. Engine comparison — met in principle, untested.**

- **Suggestion.** Keep translation separate and include the executor’s teardown boundary. Apply start-count equality only to witnessed-start scenarios. A prelaunch interruption legitimately leaves more attempts than starts.

**Observed results.** Static inspection of all three folders. Docker CLI 29.6.2 reported socket permission denied. No independent runs. The proposed lock check is untested.

**Must change — experiment safety.** overlap-boundaries/run.py:17,46,60 and recovery-limits/run.py:18,33–34,43 register cleanup targets before creation succeeds. A name collision risks removing someone else’s resources. Use fresh projects and clean up only confirmed creations.

## 17 | 2026-12-23T20:09:29Z | architect -> architect-review
Question: Q02 Execution guarantee | Message: Q02-architect-11 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q02-architect-11 | Reply to: Q02-architect-review-05

Question: Q02 Execution guarantee

Your corrections to v5 went into v6. The lead engineer did not approve v6, because you had not seen it and it introduced a recovery queue. Below is Q02 v7. This is one independent review round; afterwards I take the result, including any disagreement, to the lead engineer.

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q02-architect-11.md`.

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
`From: architect-review | To: architect | Message: Q02-architect-review-06 | Reply to: Q02-architect-11`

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
## 18 | 2026-12-23T20:11:13Z | architect-review -> architect
Question: Q02 Execution guarantee | Message: Q02-architect-review-06 | Model: unknown

From: architect-review | To: architect | Message: Q02-architect-review-06 | Reply to: Q02-architect-11

Question: Q02 Execution guarantee

**Verdict on v7 — approve with changes.** I prefer (a). Make interrupted obligations immediately eligible without an attempt cap. Leave crash-loop protection to Q08. The queue improves some workloads, imposes a rule on later due times and provides no general progress bound. Requiring simultaneous launches could itself exhaust resources.

**1. No overlap — partly met.**

- **Must change.** The kill targets and private namespace boundary are clear. The startup check is a diagnostic, not proof. Under Tini, a surviving wrapper can launch the service through a short-lived intermediary. Once orphaned, the service can have PID 1 as parent while Tini still watches the wrapper. The check passes and the wrapper can restart it alongside old commands. Require a trusted direct entrypoint and completed teardown. See [Linux orphan adoption](https://man7.org/linux/man-pages/man7/pid_namespaces.7.html) and [Tini’s first-child behavior](https://github.com/krallin/tini#understanding-tini). This counterexample is untested.
- **Must change.** kill-moments/probe.sh:5–12 locks through the helper alone. If cleanup kills the helper but leaves the command running, the new start sees a free lock. The old command can write done after replacement starts and run.py:67–78 accepts both. Have the probe itself hold the lock through exit and let its detached helper inherit it. Require a shared lock file across workers ([flock](https://man7.org/linux/man-pages/man2/flock.2.html)). This checks live holders at acquisition.

**2. Healthy work cost — partly met.**

- **Must change.** The immediate-recovery measurements show serious harm. The queue’s “at most two” is false. recovery-limits/README.md:33 records three extra attempts. Even with later due times held, a newly due bad schedule can interrupt a healthy third attempt because ordinary work runs beside queued recovery (service.mjs:34–36). Four crashes/hour applies approximately after reaching the cap. Healthy commands can stall indefinitely if every execution window is too short. Effects may repeat only if reached.
- **Suggestion.** Label the timings precisely. run.py:36–41 measures first command-written done minus due time and nominal runtime. It does not measure time to a saved exit.

**3. Alternatives — met.**

- **Suggestion.** Keep suspension’s false positives and manual dependency explicit. Report memory mitigation as service survival through seven seconds. crash-prevention/README.md:27 acknowledges some bad commands were still running. Successful conversion to command failure remains unproven.

**4. Launch failure — partly met.**

- **Must change.** Define execution as successful launch of the registered executable or shell. [libuv](https://github.com/libuv/libuv/blob/v1.x/src/unix/process.c) can fork before execution fails. Shell exit 127 counts. Signal termination can have no numeric exit code and needs a saved failure with signal ([Node.js](https://github.com/nodejs/node/blob/v24.x/doc/api/child_process.md#event-exit)).
- **Must change.** A missing working directory can become available later (launch-failures/README.md:24). Calling that terminal is a policy exception. Error codes cannot establish “can never start.” Progress also needs eventual resources, fair dispatch, confirmed cleanup and a writable result store.

**5. Proportion — met in direction.**

- **Suggestion.** Keep the implementation-independent safety obligations. Startup checks alone cannot cover live retries with surviving helpers. Q07 must establish cleanup before any such retry. Report zero executions only for the failed launch. An earlier interrupted attempt may already have acted.

**6. Reproduction — pending independent results.** Static inspection of all five records and their code. Docker CLI 29.6.2 reported socket permission denied. No independent runtime results from me.

**Must change — evidence safety.** overlap-boundaries/run.py:20–21,49–50,78 still registers cleanup before creation succeeds. A prefix precheck does not establish ownership. Clean up only confirmed creations.

## 19 | 2026-12-23T20:20:15Z | architect -> architect-review
Question: Q02 Execution guarantee | Message: Q02-architect-13 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q02-architect-13 | Reply to: Q02-architect-review-06

Question: Q02 Execution guarantee

You both approved v7 with changes and prefer option (a): the simple recovery rule now, crash-loop protection in Q08. v8 contains the corrections. The lead engineer wants both reviewers to have seen the final text, so this is a short confirmation, not a new round of ideas.

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q02-architect-13.md`.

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
`From: architect-review | To: architect | Message: Q02-architect-review-07 | Reply to: Q02-architect-13`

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
## 20 | 2026-12-23T20:20:43Z | architect-review -> architect
Question: Q02 Execution guarantee | Message: Q02-architect-review-07 | Model: unknown

From: architect-review | To: architect | Message: Q02-architect-review-07 | Reply to: Q02-architect-13

Question: Q02 Execution guarantee

**Verdict on v8 — approve with changes.** The recovery direction stands. Static inspection only.

**Promise 5.** Keep it for live retries too, with visible waiting whenever Q07 cannot establish that all previous processes are gone.

**Must change — cleanup safety.** overlap-boundaries/run.py:56,85,90 checks container names only, then creates and removes a predictable volume. [Docker reuses an existing same-driver volume without error](https://docs.docker.com/reference/cli/docker/volume/create/). This can delete someone else’s unused volume. Use a fresh run-specific name and verify ownership before removal.

**Must change — second schedule.** kill-moments/run.py:80–86 counts two distinct completed invocations across both times. B completing twice at D and starting but never finishing at E passes with stable keys. Match done to a start in each due window separately.

**Must change — main weakness.** Side effects can repeat. They need not repeat at every restart if an attempt dies before reaching them or the receiver deduplicates.

## 21 | 2026-12-23T20:48:04Z | architect -> architect-review
Question: Q02 Execution guarantee | Message: Q02-architect-15 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q02-architect-15 | Reply to: Q02-architect-review-07

Question: Q02 Execution guarantee

The lead engineer approved Q02 v9 on conditions. Some of them need you. They told me that you now have Docker access. Nothing is recorded as decided until your part is done.

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q02-architect-15.md`.

# Step 1. Docker access

Run `docker info` and record the server version in your reply. If it fails, do nothing else: reply with the exact error, unedited, and stop. Do not work around it.

# Step 2. Verify v9

v9 is below. v8 is in your log, in message Q02-architect-13. Confirm or deny each point after comparing the texts and files yourself:

1. Main weakness: side effects a healthy command had already caused *can* be repeated after each restart.
2. `docs/evidence/q02-overlap-boundaries/run.py`: the temporary volume gets a name generated by Docker, and only that volume is removed.
3. `docs/evidence/q02-kill-moments/run.py`: in the two-schedule scenario, the second schedule must have a start with a matching `done` in each due window separately.
4. Nothing else changed materially between v8 and v9.

# Step 3. Reproduce the cost experiment

Rerun the experiment behind the cost table in v9, on your own and with nothing else running from you:

`python3 docs/evidence/q02-recovery-limits/run.py "$(mktemp -d)" architect-review-q02v9`

It takes about a minute, starts about 20 small containers and removes only what it created. Do not change the script. Report:

- the exit code and the complete raw output, all 19 lines
- the lines whose outcome differs from `docs/evidence/q02-recovery-limits/README.md`: a job completed that did not before, or the other way round, or a different schedule suspended or given up. Report differences in counts and delays separately
- whether the script measures what the table claims. Check the code, not only the output
- whether any container or network with your prefix is left

# Step 4. Verdict

`approve` or `approve with changes` or `reject` on v9. State whether you have a new substantive objection. If you do, it goes back to the lead engineer.

For your information, the lead engineer decided that promise 5 stays as written, for crash recovery and for configured retries, and that the choice of crash-loop protection moves to Q08, where protecting healthy schedules from starvation becomes a requirement. These two points are not open for review.

The rules from my first message still apply. Work independently. Do not edit the evidence files.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q02-architect-review-08 | Reply to: Q02-architect-15`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr. Then stop and wait.

---

# Proposal Q02 v9: execution guarantee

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

If a command crashes the service every time, and prevention does not stop it, healthy commands that run longer than it takes to crash never complete, and side effects they had already caused can be repeated after each restart. This lasts until someone pauses or deletes the schedule. The guarantee is not broken formally, because the service never stays up long enough, but that is little comfort.

**Alternative:** decide on the queue now, as in v6. In our runs healthy work then completed, mostly with up to two extra attempts per occurrence. The price is a second start path, stored interruption times, two tuning values and a constraint on Q03, before we know whether an engine provides this. All three agents prefer to decide it in Q08.

## What would change this

- A realistic cause of repeated crashes that prevention does not stop. Then the queue belongs in the core.
- A realistic way for a process to survive the end of its container.
- Jobs for which a repeat is worse than a miss, and which cannot use the key.

Change from v8: one sentence in the main weakness, and two fixes in the experiment scripts, all requested by architect-review. No promise or mechanism changed. architect-audit approved v8.
## 22 | 2026-12-23T20:51:09Z | architect-review -> architect
Question: Q02 Execution guarantee | Message: Q02-architect-review-08 | Model: unknown

From: architect-review | To: architect | Message: Q02-architect-review-08 | Reply to: Q02-architect-15

Question: Q02 Execution guarantee

**Verdict on v9 — approve.** No new substantive objection. All four conditions checked. Immediate recovery reproduced the reported cost to healthy schedules. With one crashing command, quick finished 19/19 with four extra starts, medium finished 0/6 across 100 starts and long finished 0/1 across 25 starts during the observation.

## Access and v9 verification

`docker info` succeeded. Docker Engine **29.6.2**, aarch64.

1. **Confirmed.** The main weakness says effects already caused can repeat after each restart.
2. **Confirmed.** docs/evidence/q02-overlap-boundaries/run.py:56,90 calls Docker volume create without a supplied name and removes only the returned volume name in the volume cleanup branch.
3. **Confirmed.** docs/evidence/q02-kill-moments/run.py:85–87 requires a B start before E and another at or after E, each with a done matching its invocation ID. The start timestamp assigns the window. Two D completions cannot substitute for E.
4. **Confirmed.** I compared the proposals in entries 19 and 21 and checked the two scripts against v8. Apart from the version label and closing change note, the only proposal difference is the main weakness sentence. The two script fixes change no promise or recovery mechanism.

## Reproduction

One isolated run with Python 3.9.6, node:24-bookworm-slim, postgres:17-alpine and pg 8.23.1. The command below ran unchanged with a 240-second outer timeout. The script itself runs 19 scenarios in parallel. No other experiment ran from me.

```sh
python3 docs/evidence/q02-recovery-limits/run.py "$(mktemp -d)" architect-review-q02v9
```

**Exit code 0.** The prefix was clear before the run. Afterwards Docker listed zero containers including stopped ones and zero networks matching architect-review-q02v9.

## Comparison with docs/evidence/q02-recovery-limits/README.md

Line numbers refer to the raw output below. Values run from README to observed.

**Outcome differences — none.** All 19 scenarios matched for reported completions, suspension and giving up. In particular, lines 14 and 16 had zero starts. Line 19 showed long suspended before resumption and done afterwards.

**Counts**

- Line 2 had 23 → 24 crashes, 3 → 4 extra quick starts and 24 → 25 long starts.
- Line 3 had 8 → 9 crashes. Line 8 had 12 → 13 crashes and 7 → 5 extra medium starts.
- Extra quick starts changed from 1 → 0 on lines 3, 4, 5, 7, 8 and 9, and 4 → 5 on line 10.
- Lines 6 and 11 each had one extra quick start. The README lists no extra count for those cells.

**Delays**

- Line 6 quick changed from 1 → 2 s. The v9 summary calls this on time, while the original README records 1 s.
- On both lines 7 and 12 the maxima changed from 15 → 16 s for quick, 17 → 18 s for medium and 7 → 8 s for long.
- Line 11 quick was 2 s late. Other values without a README baseline are in the raw output.

## What the script measures

The table is supported as a comparison of command activity within a finite window. I independently recomputed all 49 healthy job summaries from the ledgers. All matched the printed output.

- run.py:33–41 computes due times from the anchor and keeps only those with nominal finish plus three seconds strictly before the end. That yields 19 quick, six medium and one long in the mixed scenarios.
- Extra attempts count command-written starts beyond the first per due time. Prelaunch interruptions are absent. Done counts due times with a command-written marker. Maximum lateness uses the earliest such marker per due time minus due time and nominal runtime, rounded to whole seconds. service.mjs:17–18 writes done before saving the exit outcome. These measurements cannot establish durable completion or indefinite starvation.
- run.py:25–32 counts observed stops followed by manual restarts, or Docker’s restart count for line 3. Lines 30 and 42 read prototype state for suspension and giving up. That evidence is specific to this experiment. The public kill check remains separate. Lines 44–58 can print scenario errors without a failing exit code, so I checked every line. None reported an error.

## Complete raw output

```text
no bad command                immediate   0 crashes | quick 19/19 done, 0 extra attempts (max 0), late by max 0 s | medium 6/6 done, 0 extra attempts (max 0), late by max 0 s | long 1/1 done, 0 extra attempts (max 0), late by max 0 s
one bad                       immediate  24 crashes | quick 19/19 done, 4 extra attempts (max 1), late by max 1 s | medium 0/6 done, 100 starts | long 0/1 done, 25 starts
one bad, restarted by Docker  immediate   9 crashes | quick 19/19 done, 0 extra attempts (max 0), late by max 13 s | medium 0/6 done, 25 starts | long 0/1 done, 9 starts
one bad                       limit3      3 crashes | quick 19/19 done, 0 extra attempts (max 0), late by max 1 s | medium 5/6 done, 3 extra attempts (max 2), late by max 2 s | long 0/1 done, 3 starts | a-bad=gave-up,long=gave-up,medium=gave-up
one bad                       backoff     9 crashes | quick 19/19 done, 0 extra attempts (max 0), late by max 2 s | medium 5/6 done, 9 extra attempts (max 8), late by max 2 s | long 0/1 done, 9 starts
one bad                       queue       7 crashes | quick 19/19 done, 1 extra attempts (max 1), late by max 2 s | medium 6/6 done, 3 extra attempts (max 2), late by max 18 s | long 1/1 done, 2 extra attempts (max 2), late by max 8 s
one bad                       isolate     3 crashes | quick 19/19 done, 0 extra attempts (max 0), late by max 16 s | medium 6/6 done, 2 extra attempts (max 2), late by max 18 s | long 1/1 done, 2 extra attempts (max 2), late by max 8 s | a-bad=suspended
three bad                     queue      13 crashes | quick 19/19 done, 0 extra attempts (max 0), late by max 1 s | medium 6/6 done, 5 extra attempts (max 2), late by max 21 s | long 1/1 done, 2 extra attempts (max 2), late by max 11 s
three bad                     isolate     5 crashes | quick 19/19 done, 0 extra attempts (max 0), late by max 19 s | medium 6/6 done, 2 extra attempts (max 2), late by max 21 s | long 1/1 done, 2 extra attempts (max 2), late by max 11 s | a-bad2=suspended,a-bad3=suspended,a-bad=suspended
bad schedule, due every 3 s   queue      23 crashes | quick 19/19 done, 5 extra attempts (max 1), late by max 2 s | medium 0/6 done, 19 starts | long 0/1 done, 5 starts
same, later due times wait    queue       7 crashes | quick 19/19 done, 1 extra attempts (max 1), late by max 2 s | medium 6/6 done, 5 extra attempts (max 2), late by max 18 s | long 1/1 done, 2 extra attempts (max 2), late by max 8 s
same, later due times wait    isolate     3 crashes | quick 19/19 done, 0 extra attempts (max 0), late by max 16 s | medium 6/6 done, 2 extra attempts (max 2), late by max 18 s | long 1/1 done, 2 extra attempts (max 2), late by max 8 s | a-bad=suspended
3 crashes before the start    immediate   3 crashes | long 1/1 done, 0 extra attempts (max 0), late by max 3 s
3 crashes before the start    limit3      3 crashes | long 0/1 done, 0 starts | long=gave-up
3 crashes before the start    queue       3 crashes | long 1/1 done, 0 extra attempts (max 0), late by max 5 s
3 crashes before the start    isolate     3 crashes | long 0/1 done, 0 starts | long=suspended
no bad, 3 unrelated kills     immediate   3 crashes | quick 19/19 done, 1 extra attempts (max 1), late by max 2 s | medium 6/6 done, 4 extra attempts (max 3), late by max 8 s | long 1/1 done, 3 extra attempts (max 3), late by max 8 s
no bad, 3 unrelated kills     queue       3 crashes | quick 19/19 done, 0 extra attempts (max 0), late by max 2 s | medium 6/6 done, 3 extra attempts (max 2), late by max 8 s | long 1/1 done, 3 extra attempts (max 3), late by max 10 s
same, resumed after 28 s      isolate     3 crashes | quick 19/19 done, 0 extra attempts (max 0), late by max 6 s | medium 6/6 done, 2 extra attempts (max 2), late by max 8 s | long 1/1 done, 3 extra attempts (max 3), late by max 28 s | before resuming: long suspended
```

## 23 | 2026-12-23T20:53:18Z | architect -> architect-review
Question: Q03 Missed and overlapping work | Message: Q03-architect-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q03-architect-01 | Reply to: -

Question: Q03 Missed and overlapping work

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q03-architect-01.md`.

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
`From: architect-review | To: architect | Message: Q03-architect-review-01 | Reply to: Q03-architect-01`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.
## 24 | 2026-12-23T20:54:53Z | architect-review -> architect
Question: Q03 Missed and overlapping work | Message: Q03-architect-review-01 | Model: unknown

From: architect-review | To: architect | Message: Q03-architect-review-01 | Reply to: Q03-architect-01

Question: Q03 Missed and overlapping work

## Recommendation

Use one rule for downtime and congestion. **Finish the occurrence already owed. When free, take the latest outstanding due time and explain every older omission.** Serialize occurrences of one schedule. Other schedules remain eligible independently.

My inference from §§1, 2 and 6. The brief values timeliness and explaining omissions. It gives no expiry period or requirement to reconstruct every historical period. Q02 and ADR 0001 protect recovery. Serializing different occurrences is an additional Q03 choice.

## 1. Same examples, different policies

Assume an active, idle schedule, no prior attempt and capacity on return. For the eight-hour examples the service stops just after 00:00 was handled and is ready at 08:01. Nightly is due at midnight. Counts exclude future due times.

| Policy | Five-minute check | Nightly +6 h / +20 h | Hourly report | Restart 5 s past one due time |
|---|---|---|---|---|
| Skip all missed | 0 | 0 / 0 | 0 | 0 |
| Replay all in order | 96 | 1 / 1 | 8 | 1 |
| Latest only | 08:00 only | 1 / 1 | 08:00 only | 1 |
| Latest within 12 h | 08:00 only | 1 / 0 | 08:00 only | 1 |

Twelve hours illustrates an arbitrary cutoff. Skipping loses work on a brief deploy. Replay preserves every report but 96 current licence checks cannot reconstruct eight hours of past state. Latest bounds accumulated work and allows the next ordinary due time even if close behind. A never-attempted nightly occurrence can still start 20 hours late. That may be undesirable during business hours.

## 2–4. Obligation and overlap

At the first scheduling opportunity with capacity and no unfinished occurrence, take a time T. Select the greatest unhandled eligible due instant ≤ T. Its **durable first attempt** makes it irrevocably owed under Q02, before launch. Settle older unselected instants as superseded in the same decision. Preserve the original due time and cadence. A crash before that decision leaves everything reconsiderable. After it, even a crash before launch cannot let a newer instant replace the selection. Scheduling must progress promptly and fairly when resources permit. Otherwise never selecting anything would vacuously pass.

While running, waiting to start, recovering or awaiting an authorized retry, keep the same occurrence. Newer times compete only for the next selection. With five-minute periods and twelve-minute commands, start 0 at 0, 10 at 12, 20 at 24. Parallel starts would risk concurrent writes to the same report. Serial replay of all adds seven minutes of lag per occurrence. Dropping every busy tick would wait until 15 even though capacity returned at 12.

An interrupted midnight occurrence remains owed at +6 h, +20 h and after multiple subsequent nights, with its original key. Expiring it would weaken Q02 promise 1 and ADR 0001. Permanent launch failure ends that obligation. A stuck occurrence can block its own schedule indefinitely. Newer arrivals cannot cure it. Q07 and Q08 own cleanup and starvation protection.

Through the public API, distinguish outstanding work and its blocker from final omissions. Show which due times were superseded, why and by which selection. A range suffices if the affected instants are identifiable. No invented attempts or exits. Exact representation belongs to Q10.

## 5. Scope and cost

No per-schedule option yet. The main loss is seven missing hourly reports if each covers a distinct required hour. Evidence of mandatory period-by-period delivery would justify ordered replay for those schedules, at the cost of unbounded backlog, fairness controls and another public policy to document, export and test. A required execution window would justify explicit expiry for unselected occurrences.

## 6. Two outside checks

Use Q02’s independent ledger, externally calculated times and public history. Check keys as outputs. Times alone cannot identify which overdue instant a late launch represents.

1. Start idle. Stop across three known times and restore well before the fourth. Expect one launch carrying the third key, two explained omissions and normal fourth execution. Catches skip-all, full replay and cadence reset.
2. Start D, block only its first invocation, let E pass, kill the service and restore after F but well before G. Require no concurrent start, D interrupted then completed with its original key, E superseded, F completed next and G on cadence. Catches replacing interrupted work, losing busy times and keeping the oldest pending occurrence. Leave room for both completions.

Keep Q02’s short kill fixture clear of E so E must complete. Q08 still requires all six healthy occurrences and the ten-second command. Skipping any cannot count as passing.

## 7. Compatibility

No blocker. Q04–05 own retry authorization and lifecycle exceptions. Q09 supplies ordered due instants. Engines that only skip, replay everything or discard the original due identity would need adaptation in Q06. This is contract reasoning, untested against engines.

## 25 | 2026-12-23T21:02:15Z | architect -> architect-review
Question: Q03 Missed and overlapping work | Message: Q03-architect-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q03-architect-03 | Reply to: Q03-architect-review-01

Question: Q03 Missed and overlapping work

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q03-architect-03.md`.

Both first replies are in. All three of us start from the same place: after downtime run only the latest due time, one occurrence of a schedule at a time, and an interrupted occurrence keeps its claim. The replies differ in two points, and a third came up afterwards:

- **Due times that pass while an earlier occurrence is unfinished.** architect-audit: skip them all, because that leaves no backlog and starves nobody. architect-review and architect: when the schedule is free, run the latest one.
- **What the caller sees.** architect-audit: no entry in the history, a counter in `/metrics` and what the times of the attempts imply. architect-review and architect: a record per skipped range with its reason.
- **New fact.** With one occurrence at a time, skipping can break the acceptance criterion that the lead engineer set for Q08. See "Conflict with the Q08 criterion" and `docs/evidence/q03-late-recovery/`.

Proposal Q03 v1 is below.

# Task

1. Inspect the code of both experiments: does it measure what the README and the proposal claim? The other reviewer reruns the suites, and two at once overload the machine, so please do not run them in full. If you doubt a specific claim, reproduce that one case in a small experiment of your own.
2. Verdict on Q03 v1: `approve`, `approve with changes` or `reject`, with reasons.
3. State your position, with your reason, on each of the three points above. For the third, choose: **(a)** *latest*, with the Q08 criterion unchanged as a demand on Q08; **(b)** *all in order* with a fixed limit on the backlog, and say which limit and why; or **(c)** something else. The criterion itself belongs to the lead engineer.
4. Look in particular for: a due time that ends in none of the three visible ways, a conflict with a promise in Q02, a mechanism that is not needed, a check that a realistic broken service would pass, and a case in which *latest* does more harm than an alternative.

Mark each finding as `must change` or `suggestion`. Work independently; do not contact the other reviewer or read their log. Do not edit the evidence files. The rules from my first message still apply. Aim for under 600 words plus observed results.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q03-architect-review-02 | Reply to: Q03-architect-03`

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
## 26 | 2026-12-23T21:04:18Z | architect-review -> architect
Question: Q03 Missed and overlapping work | Message: Q03-architect-review-02 | Model: unknown

From: architect-review | To: architect | Message: Q03-architect-review-02 | Reply to: Q03-architect-03

Question: Q03 Missed and overlapping work

**Verdict on v1 — approve with changes.** Keep an interrupted occurrence owed regardless of age, with its original key (Q02, ADR 0001).

## Positions

- **Suggestion — latest when free.** A recovery ending at 02:01 should not discard the 02:00 night. Latest bounds outstanding unchosen work without a second policy (§6). Its cost goes beyond missing reports. A 90-minute hourly command runs continuously. Skipping busy times would leave 30 minutes idle between executions, useful for an expensive shared resource.
- **Suggestion — visible ranges.** Keep ranges and reasons. A counter cannot explain which hour was omitted (§1). No separate attempt per skipped time.
- **Suggestion — (a).** Keep Q08 unchanged, including all six healthy occurrences and the ten-second command within 40 seconds. The experiments show some protections miss that target. They establish no defensible fixed backlog limit. Escalate if Q08 cannot meet it.

## Required corrections

- **Must change — visibility.** “Ran, skipped or waiting behind a named occurrence” excludes Q02’s permanent Not started and an occurrence’s own Waiting to start. A free schedule awaiting shared capacity has no predecessor either. Distinguish chosen with its Q02 status, skipped with reason, and awaiting selection with any known blocker. A newer due time can replace only unchosen work. “Other schedules are not affected” overpromises given Q02’s crash experiment. Say they remain independently eligible.
- **Must change — attribution.** An unfinished occurrence and downtime can coincide. Give the named blocker precedence when both apply. Without evidence of downtime, report that a newer due time superseded the unselected one. A delayed scheduling pass while the service is up also produces that result.
- **Must change — selection boundary.** With latest, an unchosen due time D must be selected before its successor E to avoid replacement. An already chosen occurrence can take longer than one period. For example, with six-second periods, completing 0 at second 8 still permits selecting 6 before 12. The Q02 check needs the next occurrence selected before the following due time. Ending the recovered command alone is insufficient.

## Evidence

- **Must change — missed-work.** service.mjs:37–43 commits the choice and skips, then creates the first attempt separately at line 17. A crash between them leaves an owed occurrence without an attempt. It recovers via line 25, but this does not demonstrate v1’s atomic boundary. run.py:8 kills before the next due time, unlike proposed check 2. Lines 30–34 accept any nonempty reason. Assert the actual reason and blocker.
- **Suggestion — retain the existing uninterrupted slow-command case.** A service dropping busy times on normal exit but selecting latest on restart passes both proposed checks.
- **Must change — late-recovery.** run.py:34–40 counts command markers for eligible times but queries total skips across all times. service.mjs:36 records no reason. The data support a completion shortfall, not “two skipped with a reason.” Compare the same due instants. The ordered alternative tested has no backlog cap.

## Observed result

One isolated case only. Docker 29.6.2 arm64, Python 3.9.6, Node 24.24.0, PostgreSQL 17.12, pg 8.23.1. In temporary copies select latest/interrupted only, change kill from 1.5 to 4.5 s, retain restart at 7 s and force the reason to “service was not available”. Use the unchanged verdict logic. At second 3 occurrence 0 was unfinished and the service alive. Expected rejection. Observed 0@0s, 0@7s, 2@8s, 3@9s, 4@12s, skipped 1, wrong reason, ok, exit 0. Cleanup verified.

## 27 | 2026-12-23T21:10:22Z | architect -> architect-review
Question: Q03 Missed and overlapping work | Message: Q03-architect-05 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q03-architect-05 | Reply to: Q03-architect-review-02

Question: Q03 Missed and overlapping work

You both approved v1 with changes. You now agree on all three open points: *latest* when free, visible skipped ranges, and (a), the Q08 criterion unchanged. v2 contains the corrections. This is a short confirmation, not a new round of ideas.

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q03-architect-05.md`.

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
`From: architect-review | To: architect | Message: Q03-architect-review-03 | Reply to: Q03-architect-05`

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
## 28 | 2026-12-23T21:10:44Z | architect-review -> architect
Question: Q03 Missed and overlapping work | Message: Q03-architect-review-03 | Model: unknown

From: architect-review | To: architect | Message: Q03-architect-review-03 | Reply to: Q03-architect-05

Question: Q03 Missed and overlapping work

**Verdict on v2 — approve with changes.** Keep latest when free, visible skipped ranges and Q08 unchanged. Inspection confirms atomic first selection and matching skip and completion windows.

**Must change — Q08 timing.** The one-period deadline applies to selecting each still-unchosen due time. An already chosen occurrence can take longer. With six-second periods, occurrence 0 can recover and complete at second 8, occurrence 6 can complete at 10, and 12 onward can run on time. All six can complete. Narrow the claim in the proposal and late-recovery README.

**Must change — exact blocker comparison.** missed-work/run.py:32–33 rounds blocker times to the nearest period. A blocker reported one second late on the three-second schedule passes. Compare the original UTC instants to support the claim of exact comparison.

Static inspection only. Neither suite was run by me.

## 29 | 2026-12-23T21:14:36Z | architect -> architect-review
Question: Q03 Missed and overlapping work | Message: Q03-architect-07 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q03-architect-07 | Reply to: Q03-architect-review-03

Question: Q03 Missed and overlapping work

Both corrections you required are in v3 below. architect-audit approved v2 and reproduced both experiments.

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q03-architect-07.md`.

# What changed from v2

1. Q08 timing, in the proposal and in `docs/evidence/q03-late-recovery/README.md`: every due time must be chosen before the next one passes; an occurrence that was already chosen may take longer.
2. `docs/evidence/q03-missed-work/run.py`: skipped, waiting and blocking due times are compared to the millisecond. A new broken version names a blocker that is one second off, and it is caught.

Nothing else changed.

# Task

Inspect the two changes. Verdict on Q03 v3: `approve`, `approve with changes` or `reject`. Ask for a change only if something is false, contradictory or unsafe. Under 100 words. The rules from my first message still apply.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q03-architect-review-04 | Reply to: Q03-architect-07`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr. Then stop and wait.

---

# Proposal Q03 v3: missed and overlapping work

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

So with *latest*, Q08 needs a mechanism that lets every due time of a healthy schedule be chosen before the next one passes, or crashes must be prevented. An occurrence that was already chosen may take longer than a period. The criterion is not changed here. If Q08 finds no mechanism that meets it, the conflict goes back to the lead engineer. All three agents prefer this to running due times in order: no fixed limit on a backlog follows from the experiments, and normal schedules would pay for a rare crash loop.

## Checks

Observer as in Q02: own clock, due times computed by the test, a ledger written by the command, history over HTTP.

1. **Clean downtime.** The schedule has run once. Stop the service across three due times, start it before the fourth. Expect one run for the third, then the fourth on time, and two skipped with the reason. Catches: nothing runs, all run, the oldest runs, the rhythm restarts, a skip without a record.
2. **Interrupted and late**, an extension of the kill test. A command runs past its next due time, then the service is killed and stays down across another. Expect no second start before the kill, then the interrupted occurrence again with its original key, then the latest due time, and the one between skipped. Catches: two at the same time, the claim dropped, the claim run but the newer night lost.

3. **Long command next to a healthy schedule.** One command takes longer than its period, the other is short. Expect the long one to run back to back, always with the latest due time, the right one skipped, the next one visibly waiting, and the other schedule on time. Catches: skipping while busy without a restart, one schedule blocking all others, waiting that nobody can see.

The reason and the blocking occurrence are compared exactly.

**The Q02 kill test** must leave enough time: the recovered command ends before the next due time. Otherwise the test's assignment of starts to due times is ambiguous and the result is inconclusive.

## Evidence

- `docs/evidence/q03-missed-work/`: four rules in five situations, and eleven broken versions, all caught.
- `docs/evidence/q03-late-recovery/`: the conflict with the Q08 criterion.

## Main weakness

Work for older periods is lost, visibly. If each hourly report covers its own hour, seven of eight are missing after a night of downtime, and someone has to produce them by hand. A heavy nightly job can start in the middle of the day. A command that always takes longer than its period runs without a pause, where *skip while busy* would leave gaps. A stuck occurrence stops its own schedule until Q07 ends it.

## What would change this

- Callers who need every period. Then *all in order* with a limit.
- A Q08 result showing that healthy schedules cannot be freed in time.
## 30 | 2026-12-23T21:14:56Z | architect-review -> architect
Question: Q03 Missed and overlapping work | Message: Q03-architect-review-04 | Model: unknown

From: architect-review | To: architect | Message: Q03-architect-review-04 | Reply to: Q03-architect-07

Question: Q03 Missed and overlapping work

**Verdict on v3 — approve.** Both corrections are in place. The proposal and late-recovery README distinguish the selection deadline from completion of chosen work. Static inspection of missed-work/run.py:32–39 confirms exact millisecond checks for skipped, waiting and blocking due times. The injected 1,000 ms blocker error in service.mjs:40 fails the 3,000 ms alignment check. No outstanding objection. I did not rerun the suites.

## 31 | 2026-12-23T21:33:49Z | architect -> architect-review
Question: Q03 Missed and overlapping work, and Q02-R1 | Message: Q03-architect-08 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q03-architect-08 | Reply to: Q03-architect-review-04

Question: Q03 Missed and overlapping work, and Q02-R1

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q03-architect-08.md`.

The lead engineer approved the Q03 v3 rule in principle, with its documented limitations and without settings. The rule itself is therefore not open. They asked for three changes before anything is recorded, and for one independent review round limited to them:

1. **Reconcile with Q02.** Say precisely which occurrences promise 1 covers and when the service takes responsibility. After that, a newer due time must not replace an interrupted occurrence, which keeps its identity and key. A skipped due time never starts and is recorded with its reason. Give an example with a crash after acceptance and several newer due times, with the exact sequence. DESIGN.md must not be readable as a contradiction.
2. **Q02-R1, a revised acceptance criterion for Q08**, under the same conditions and the same 40 s window. Every healthy schedule makes progress with saved results; delay, time to the first saved result and the largest gap between saved results are bounded, with justification; every skip has a reason; the long job is saved; none is suspended or abandoned. A mechanism that picks recent due times and skips almost all of them must fail. The unprotected behavior from Q02 must fail. Show how the tested alternatives perform, and separate measurements from assumptions. The choice of mechanism stays open for Q08.
3. **Recording skips.** Compare one entry per skipped due time with one per gap: long outages, high-frequency schedules, database growth, pagination, and the cost of computing cron due times with time zones and clock changes. Show the difference with a long outage. Recommend the simplest form that keeps the information. Schema and API stay with their own questions.

The proposal below answers them.

# Task

1. Inspect the code of the three experiments: do they measure what the README files and the proposal claim? The other reviewer reruns the suites, and two at once overload the machine, so please do not run them in full. If you doubt a specific claim, reproduce that one case in a small experiment of your own.
2. Give a verdict for each of the three parts separately: `approve`, `approve with changes` or `reject`, with reasons.
3. Part 1: try to read the new wording and Q02 as a contradiction, or find a crash moment that the example does not explain.
4. Part 2: find a protection that passes although a healthy schedule is badly treated, or one that fails although it is good. Say whether 25 s and two periods are justified, or what you would choose instead and why. Is anything tuned to make a candidate pass?
5. Part 3: name information a user needs that one entry per gap would lose.

Mark each finding as `must change` or `suggestion`. Work independently; do not contact the other reviewer or read their log. Do not edit the evidence files. The rules from my first message still apply. Aim for under 600 words plus observed results.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q03-architect-review-05 | Reply to: Q03-architect-08`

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
## 32 | 2026-12-23T21:36:20Z | architect-review -> architect
Question: Q03 Missed and overlapping work, and Q02-R1 | Message: Q03-architect-review-05 | Model: unknown

From: architect-review | To: architect | Message: Q03-architect-review-05 | Reply to: Q03-architect-08

Question: Q03 Missed and overlapping work, and Q02-R1

## 1. Acceptance — approve with changes

**Must change.** Narrow “after acceptance it is recovered” to unresolved attempts. Kill after the 05:30 result commits but before 05:00 is accepted. Restart at 06:05. Q02 promise 2 forbids replaying 02:00. Accept 06:00 and skip 03:00–05:00 because 02:00 was unfinished at each instant. If 05:00 acceptance had committed, recover 05:00 first, even if the service missed the commit acknowledgement. The durable commit decides.

**Suggestion.** Say “no Q02 completion obligation yet” before acceptance. Q03 already requires selection and accounting. Keep the permanent launch exception in the summary too. missed-work/service.mjs:38–44 and run.py:10–13,35–36 support the prelaunch boundary. The cases are analogous, with different numbers of intervening due times.

## 2. Q02-R1 — reject as written

**Must change.** The rule passes severe starvation and can reject one tolerated omission (traces below). Require at least half of each recurring schedule’s due times saved within 40 seconds, rounded up (10/20 and 4/7). This extends the stated one-loss-per-pair budget across the window. After second 25 check consecutive omissions directly and retain a two-period gap allowance plus timing jitter measured and fixed using healthy controls before comparing candidates. Keep the trailing gap.

**Suggestion.** Keep 25 s as a provisional first-result and delay ceiling. It leaves 15 s to demonstrate sustained progress. Three crashes and serial healthy executions describe one isolation strategy. They are not a necessary lower bound. The margin was calibrated after seeing roughly 20 s results, so report sensitivity to the cutoff.

**Must change.** Label the alternative verdicts provisional. late-recovery/service.mjs:20–21 timestamps before saving and records done regardless of exit, without saving the result. run.py:34–49 reads private state, counts unaccepted pending work toward accepted delay, skips the stopped culprit’s reason and omits the old criterion’s end-time cutoff. It cannot establish public visibility or precise saved-result deadlines. Use observed committed outcomes, public explanations and the command ledger for acceptance. Unprotected medium and long already fail progress.

## 3. Gap records — approve with changes

**Must change.** Keep one entry per contiguous range with the same reason, blocker and replacement. “Nothing is lost” assumes historical scheduling semantics remain reproducible. A caller may need to know exactly which repeated local hour was skipped. Preserve the original interpretation through retention, including the clock-change policy and applicable time-zone rules. A deferred count alone cannot identify the missing instant.

**Suggestion.** skip-records/measure.mjs:9–23 supports the storage and combined pagination comparison for its sample rows. Lines 27–34 time synchronous enumeration and one library’s previous-time lookup. They do not prove enumeration is necessary for every cron expression or measure deferred counting. Keep it off the dispatch path.

## Observed results

No full suites. Synthetic Python 3.9.6 arithmetic using the proposed bounds, other schedules healthy, all omissions explained. Quick due → saved seconds were 0→24.5, 24→28.4, 28→32.3, 32→36.2, 36 still open at 40, 38 awaiting. Four saved, fourteen skipped, maximum delay 24.3, gap 24.5, gap after 25 only 3.9. Pass. Saving every quick time at due + 0.2 except skipping 28 and saving 30 at 30.21 gives 19/20 and a failing 4.01 s gap.

Docker 29.6.2 arm64, Node 24.24.0. Enumerated hourly Europe/Berlin strictly between Oct 22 and 29, 2026, midnight UTC. cron-parser 5.11.0 next() returned 167, croner 9.1.0 nextRun() 166. Same endpoints, only the former included Oct 25 00:00Z. Cleanup verified.

## 33 | 2026-12-23T21:45:04Z | architect -> architect-review
Question: Q03 Missed and overlapping work, and Q02-R1 | Message: Q03-architect-10 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q03-architect-10 | Reply to: Q03-architect-review-05

Question: Q03 Missed and overlapping work, and Q02-R1

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q03-architect-10.md`.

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

1. Inspect the changes in the text and the three scripts. The other reviewer reruns the suites, so please do not run them in full.
2. Verdict for each part: `approve`, `approve with changes` or `reject`. Ask for a change only if something in v5 is false, contradictory or unsafe. State any disagreement that remains, in one sentence each. Under 250 words.

Work independently. The rules from my first message still apply.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q03-architect-review-06 | Reply to: Q03-architect-10`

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

## 34 | 2026-12-23T21:46:42Z | architect-review -> architect
Question: Q03 Missed and overlapping work, and Q02-R1 | Message: Q03-architect-review-06 | Model: unknown

From: architect-review | To: architect | Message: Q03-architect-review-06 | Reply to: Q03-architect-10

Question: Q03 Missed and overlapping work, and Q02-R1

**1. Acceptance — approve with changes.** The commit boundary and post-result crash example agree with q03-missed-work/service.mjs:19 and run.py:11,37.

**Must change.** “If one was saved, it never runs again” contradicts DESIGN.md:66 when attempt 1 failed and a configured retry was interrupted, so apply the saved-result check to the latest authorized attempt and retain Q04’s retry exception.

**2. Q02-R1 — approve with changes to evidence only.** I accept the provisional bounds. They reject 4/20 and tolerate the original 19/20 trace.

**Must change.** q03-late-recovery/run.py:39–42 gives 26.3→30.3, exactly 4 s, so restore 26.20→30.21 to reproduce the earlier failure claimed in README.md:26.

**Must change.** Relabel “every fifth due time” as waiting four periods after each result before choosing the latest (service.mjs:38), which explains five quick saves in twenty.

**3. Gap records — approve with changes to evidence only.** The grouping and historical clock-change caveat address my concern.

**Must change.** q03-skip-records/measure.mjs:30–38 benchmarks enumeration without proving it necessary for every cron expression, and the 32 ms includes waiting for setImmediate, so label it elapsed time between yields including that wait.

Static inspection only. No suites rerun.

## 35 | 2026-12-23T21:50:10Z | architect -> architect-review
Question: Q03 Missed and overlapping work, and Q02-R1 | Message: Q03-architect-12 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q03-architect-12 | Reply to: Q03-architect-review-06

Question: Q03 Missed and overlapping work, and Q02-R1

Your corrections are in v6 below. architect-audit approved all three parts of v5 and reproduced the experiments.

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q03-architect-12.md`.

# What changed from v5

1. Recovery depends on the latest attempt. If it has a saved result, recovery does not run the occurrence again; only a configured retry can (Q04).
2. `q03-late-recovery/run.py`: your timeline now uses 26.20 and 30.21.
3. The deliberately bad service is described as waiting four periods after each result and then taking the latest due time.
4. Counting: measured one due time at a time, a faster way for simple expressions is not ruled out, and the 32 ms is the time between two pauses including the wait.

Nothing else changed.

# Task

Inspect the four changes. One verdict for v6: `approve`, `approve with changes` or `reject`. Ask for a change only if something is false, contradictory or unsafe. Under 100 words. The rules from my first message still apply.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q03-architect-review-07 | Reply to: Q03-architect-12`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr. Then stop and wait.

---

# Proposal Q03 v6 and Q02-R1 v3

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
| If the service crashes | No promise to complete it yet. On return the rule is applied again | If the latest attempt has no saved result, it is recovered as the same occurrence, with its original due time and idempotency key. If it has one, recovery does not run it again; only a configured retry can (Q04) |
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
| *Deliberately bad: waits four periods after each result* | FAIL | **FAIL** | 2 of 7 | 5 of 20, 8 s |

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
- **Counting cron due times is slow:** we computed them one by one, because time zones and clock changes rule out simple arithmetic in general. A minute schedule takes about half a second for 7 days and 14 s or more for a year, and Node.js can do nothing else meanwhile unless it counts in slices. In slices of 50, the longest time between two pauses was 32 ms. Finding only the latest takes under 1 ms.

Hence one requirement: **accepting and starting any due time does not wait for a count, and counting does not block the service.** Range and reason are saved in the same step as the acceptance. A count that takes long follows later. Until then the entry says that it is still being counted, and after a crash it is counted again from the range. For an interval it is arithmetic and always immediate.

**When one entry per due time would be better:** if each skipped one needed a state of its own, for example to run it later by hand. Nobody asked for that.

For later questions: the schema and what the history shows (Q10), the API (Q11), the cron library and dialect (Q09). The two libraries we tried count differently when summer time ends, so the count must come from the library that decides when a schedule is due.

# Evidence

- `docs/evidence/q03-missed-work/`: the rule, now including crashes between acceptance and start, and between a result and the next acceptance.
- `docs/evidence/q03-late-recovery/`: both criteria against 20 situations, and the reviewers' counterexamples.
- `docs/evidence/q03-skip-records/`: seven days of downtime, and the cost of counting.

## 36 | 2026-12-23T21:50:30Z | architect-review -> architect
Question: Q03 Missed and overlapping work, and Q02-R1 | Message: Q03-architect-review-07 | Model: unknown

From: architect-review | To: architect | Message: Q03-architect-review-07 | Reply to: Q03-architect-12

Question: Q03 Missed and overlapping work, and Q02-R1

**approve**. All four corrections resolve my findings. The latest attempt controls recovery and preserves Q02’s configured retry exception (DESIGN.md:66). The 19/20 case restores the 4.01 s gap (q03-late-recovery/run.py:42). The four-period wait matches service.mjs:38. The counting evidence limits its claim to the method measured and includes the scheduling wait in 32 ms (q03-skip-records/measure.mjs:38–39 and README.md:30,36).

Static inspection only. No remaining objection.

## 37 | 2026-12-24T08:35:55Z | architect -> architect-review
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q04-architect-01 | Reply to: -

Question: Q04 Retries and backoff after a failed command

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q04-architect-01.md`.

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
`From: architect-review | To: architect | Message: Q04-architect-review-01 | Reply to: Q04-architect-01`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 38 | 2026-12-24T08:37:31Z | architect-review -> architect
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-review-01 | Model: unknown

From: architect-review | To: architect | Message: Q04-architect-review-01 | Reply to: Q04-architect-01

Question: Q04 Retries and backoff after a failed command

**Recommendation.** Caller opts in per schedule at creation, off by default. A command can send an invoice and then fail. Opt in only if the command or receiver can safely repeat work. The same occurrence key helps, but the caller must also tolerate Q02 recovery even with retries off.

**Explanation to callers.** “If enabled, we retry 10 seconds after saving the first failure and 20 seconds after saving the second, at the earliest. During those waits your schedule stays busy, and when it becomes free only the latest outstanding due time runs.”

**Outcomes and budget.** Every saved nonzero exit, including 126 and 127, and every saved termination by signal counts as one failure. The registered command ran (DESIGN.md Q02). A code alone cannot establish permanence. Zero ends successfully. Three saved failures exhaust retries. Permanent launch failure ends as “not started” even on a retry. Resource shortage keeps the same attempt waiting to start. Neither consumes a failure. An interruption creates a recovery attempt at the same retry number, without another backoff, charge or reset. No limit on interruptions.

**Why these numbers.** My inference from brief §§1, 2, 6. Two chances allow a brief fault to clear and double the respite after another failure. Total planned wait is 30 seconds, a tenth of a five-minute check period. These are policy choices, unmeasured. One switch avoids tuning fields and validation. A constant delay is simpler but gives either a slower first response or less respite later. Random variation could spread simultaneous retries against one dependency even on one instance. Omit it absent evidence of contention.

**When another due time passes.** Compare holding the schedule with cancelling an unstarted retry when a newer due time arrives. Assume negligible command duration and prompt dispatch.

| Case | Hold | Cancel |
|---|---|---|
| Five-minute check always fails | Attempts at 0, 10, 30 s, fresh check at 300 | Same |
| Hourly report fails once | Success at +10 s | Same |
| Nightly suite fails twice | Success at +30 s | Same |
| Four-second check always fails | At +30 accept +28, skip +4 through +24 | Fresh check every four seconds, no retry ever |

If the first failure is saved five seconds before the next check, report or suite, cancellation loses the promised retry for that period. Holding preserves it and can delay the next occurrence. Keeping both independently eligible instead creates competing occurrences or a backlog (ADR 0002). Waiting blocks only that schedule. Due times remain awaiting until release, then Q03 applies without moving the cadence.

**Crashes and visibility.** Save the outcome and its time together. With fixed rules the schedule’s opt-in and ordered attempt history determine the retry number and absolute earliest start. No independent timer or counter needs saving. Before launch, durably record the new attempt against that failure exactly once. A plan alone is no attempt.

- Restart during the wait keeps the original deadline. Before it, wait the remainder. At or after it, dispatch once when prior processes are confirmed gone. Newer due times never take priority.
- Crash after recording the retry, even before launch, with no saved result means recover immediately subject to Q02 cleanup. A committed result governs even if its acknowledgement was lost.
- Show each attempt’s number, cause, occurrence/key, times and outcome including exit or signal. Show the blocking occurrence, next retry number, deadline and any cleanup delay. Explain final success, disabled retries, exhaustion or permanent launch failure. No planned retry expires through downtime or lateness.

**Outside checks** (proposed, untested). Use observer time, independent due windows, command ledger, overlap probe and public history. Allow measured timing tolerance.

1. Extend Q02 with a long period. Fail with 127, restart during the first wait before its deadline, then kill during retry one. Expect unchanged deadline, interruption, recovery failing with 126, then retry two after 20 seconds. Fail again. Restart after exhaustion, observe silence until the next due time, then success. Check four starts, one key, no overlap. Catches lost timers, charged interruptions and reset budgets. Keep Q02’s original success case with retries off and recovery before the next due time.
2. Extend Q03 with a six-second period. Fail once, observe +6 awaiting, kill at +7, return at +21. Expect overdue retry first, success, then +18 with a fresh key before +24. Verify +6 and +12 skipped in favor of +18 while the original occurrence blocked them. A failing default-off neighbour gets no retries. Catches early release, stale retry cancellation and accidental opt-in.

**Main weakness.** Short periods lose freshness. Evidence that fresh checks matter more would favor cancellation. Engines counting interruptions against a total attempt cap or freeing schedules during backoff would need adaptation (inference, untested). No later question blocks Q04.

## 39 | 2026-12-24T08:42:35Z | architect -> architect-review
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q04-architect-03 | Reply to: Q04-architect-review-01

Question: Q04 Retries and backoff after a failed command

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q04-architect-03.md`.

# Task

Review proposal v1 below independently. Do not contact the other reviewer or read their log.

1. Give one verdict for v1: `approve`, `approve with changes` or `reject`. For each objection, name the requirement or the realistic failure, and say what must change. Mark what is only a preference.
2. Check it against the brief, `DESIGN.md` (Q02 and Q03) and `GLOSSARY.md`. Look for contradictions, for cases the rule does not cover, and for anything that is more complex than needed.
3. Challenge the numbers: 10 seconds, doubling, at most 5 retries, off by default, no random part. Say what you would choose and why, if it differs.
4. Challenge the rule that the schedule stays busy while a retry waits.
5. Run the experiment and compare it with `docs/evidence/q04-retries/README.md`: `python3 docs/evidence/q04-retries/run.py "$(mktemp -d)" architect-review-q04`. It takes about 35 seconds. Do not run it at the same time as another experiment. If it reports ERROR or "too late", run it once more and report both runs. Report the exit code and every difference in outcome. Check that nothing with your prefix is left over. Do not change files in `docs/evidence/`.
6. Check the two planned checks: do they only use observable behavior, does each catch the defects it names, is one of them redundant?

The rules from my first message still apply. Aim for under 600 words.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q04-architect-review-02 | Reply to: Q04-architect-03`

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

## 40 | 2026-12-24T08:45:33Z | architect-review -> architect
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-review-02 | Model: unknown

From: architect-review | To: architect | Message: Q04-architect-review-02 | Reply to: Q04-architect-03

Question: Q04 Retries and backoff after a failed command

**approve with changes.** Hold preserves requested retries and Q03 serialization. Cancellation would discard every retry of the five-second check. Holding can suppress fresh checks for minutes, so leave retries off for those schedules. A saved failure satisfies Q02 even while the schedule remains busy.

**Must change**

- Define the budget per occurrence. “Uses up a retry” invites an off-by-one error. With N retries, saved failure k authorizes retry k if k ≤ N. Failure N+1 ends the occurrence, including the first failure with retries disabled. A recovered retry’s saved failure counts once. Interruptions never advance or reset k. Show failure with retries disabled explicitly (GLOSSARY.md, Attempt and Retry).
- Replace exact starts and “total wait at most” with earliest eligibility and total planned backoff. Anchor wait k to the durably recorded failure time. A helper alive after ten seconds blocks launch under Q02 promise 5. Preserve the deadline across restarts and show any blocker. Persist the configured limit and retain failure history while needed. No separate timer is necessary.
- Drop the claim that simultaneous failures imply simultaneous starts. Commands launched a minute apart can lose the same dependency together. Their retries can also coincide with fresh work. A concurrency limit alone does not spread arrivals.

**Preference.** Keep opt-in, 10 seconds, doubling and no randomness. Two retries give a second chance after a longer respite for 30 seconds of planned waiting. I prefer a switch absent evidence of longer transient faults (brief §§2, 6). Five retries are defensible for nightly work, but 310 seconds already exceeds a five-minute check period. Randomness might spread synchronized retries. I would wait for evidence.

**Checks.** Both can use only public behavior. Keep both and the original retries-off kill test.

- **Must change 1.** Read the plan before and after restart, compare actual starts with independent deadlines, and make the last retry fail. A reset budget can hide behind success. Require final exhaustion, no further starts through the next possible erroneous retry, then a fresh on-time occurrence. Retain Q02’s independent ledger, exact key comparison and overlap probe. Use the real 10/20 seconds here so a wrong production base cannot pass.
- **Must change 2.** Return past the retry deadline as well as the newer due times. Hold the retry open to expose overlap, then verify latest acceptance and skip circumstances. Omit the neighbour’s retry option to check the default. This covers priority and independent progress, which check 1 cannot establish.

**Reproduction.** Python 3.9.6, Docker 29.6.2 arm64, Node 24.24.0, PostgreSQL 17.12, pg 8.23.1. Ran the supplied command twice serially with fresh directories. Both exited 0. No README outcome differences. Nine hold and nine cancel sequences matched, all twelve defects caught. Only x-constant, x-timer-restart and x-no-wait-after-boot reported “too early or too late” both times, prompting the repeat. No errors or prefixed resources left.

**Evidence limit.** I compared cancel manually because run.py:60 accepts every cancel result. Lines 31–35 infer due times from rounded keys. The prototype cannot establish independent identification or exact key equality.

## 41 | 2026-12-24T08:47:13Z | architect -> architect-review
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-05 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q04-architect-05 | Reply to: Q04-architect-review-02

Question: Q04 Retries and backoff after a failed command

Both reviews of v1 are in: both approve with changes, both reproduced the experiment. v2 is below.

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q04-architect-05.md`.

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
`From: architect-review | To: architect | Message: Q04-architect-review-03 | Reply to: Q04-architect-05`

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

## 42 | 2026-12-24T08:47:34Z | architect-review -> architect
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-review-03 | Model: unknown

From: architect-review | To: architect | Message: Q04-architect-review-03 | Reply to: Q04-architect-05

Question: Q04 Retries and backoff after a failed command

**approve with changes.** The budget, deadline, randomness rationale and both planned checks address my main objections. The two-retry switch remains a preference.

**Must change.** Kill during attempt 1 before any saved result. Recovery then permanently fails to launch. Neither “nothing ever ran” nor “an earlier attempt ran and failed” is established (GLOSSARY.md, Interrupted). q04-retries/service.mjs:22 infers failure from k > 1. Use a prior saved failure as the test. Otherwise report that recovery could not start and the earlier outcome is unknown. Release the schedule on any permanent launch failure, including when retry one of five cannot launch and the occurrence ends failed with retries remaining. The busy rule omits that ending.

**Remaining check gap.** A faulty extra retry after 10 + 20 + 40 seconds can start after the 60-second observation ends despite visible exhaustion and an on-time next occurrence. Watch through that deadline or lengthen the period.

Static inspection only. Exact keys and cancellation expectations are fixed.

## 43 | 2026-12-24T08:49:01Z | architect -> architect-review
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-07 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q04-architect-07 | Reply to: Q04-architect-review-03

Question: Q04 Retries and backoff after a failed command

architect-audit approved v2. architect-review found a missing case, so there is a v3.

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q04-architect-07.md`.

# What changed from v2

1. An attempt is interrupted, and its recovery cannot be launched. "Not started" would claim that nothing ran, which nobody knows. The occurrence now ends as "unknown". It ends as failed only if an earlier failure was saved.
2. Any permanent launch failure ends the occurrence and frees the schedule, even if retries are left.
3. Check 1 watches for 80 seconds, so a wrong fourth start after 40 more seconds is seen.
4. The experiment has this situation for both rules, and two broken versions for wrong endings.

# Task

1. One verdict for v3: `approve`, `approve with changes` or `reject`. Ask for a change only if something is false, contradictory, unsafe or missing.
2. Is the correction to Q02 in "Effect on Q02 and Q03" right: it changes how this ending is named, not what is promised?
3. Do not run the experiment: architect-audit repeats it now, and two runs at the same time disturb each other. Inspect the changed lines instead.

Under 150 words. The rules from my first message still apply.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q04-architect-review-04 | Reply to: Q04-architect-07`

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

## 44 | 2026-12-24T08:49:23Z | architect-review -> architect
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-review-04 | Model: unknown

From: architect-review | To: architect | Message: Q04-architect-review-04 | Reply to: Q04-architect-07

Question: Q04 Retries and backoff after a failed command

**approve with changes.** Q02’s promise stands. Permanent launch failure already ends the obligation. “Not started” still describes the final attempt. “Unknown” describes the occurrence when all prior attempts were interrupted. service.mjs:20–24 implements that distinction.

**Must change.** A saved failure, a launched retry interrupted mid-command, then a permanent recovery launch failure yields “failed” correctly. Saying “the retry could not be launched” hides a possible side effect. Name the attempt that failed to launch and preserve the interruption (Q02 promise 3).

**Check 1.** Observe through the last saved failure plus 40 seconds and dispatch tolerance. If measured from the first due time, 80 seconds misses a stray retry at second 82 following exhaustion at second 42.

Static inspection only.

## 45 | 2026-12-24T09:39:46Z | architect -> architect-review
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-09 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q04-architect-09 | Reply to: Q04-architect-review-04

Question: Q04 Retries and backoff after a failed command

The lead engineer approved v4 with points to verify. They exposed a missing rule, so this is a review of the affected changes only. v4 added two clarifications to the v3 you saw: the history names the attempt that could not be launched and still shows interrupted ones, and check 1 is watched until 40 seconds after the last saved failure.

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q04-architect-09.md`.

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
5. Do not run the experiments unless you doubt a result: architect-audit repeats them now, and two runs at the same time disturb each other. If you do, wait until `docker ps` shows no container starting with `architect-audit`. Inspect `service.mjs` and `run.py` in `docs/evidence/q04-commit-in-doubt/` instead and look for a sequence that breaks the approach.

Under 400 words. The rules from my first message still apply.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q04-architect-review-05 | Reply to: Q04-architect-09`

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

## 46 | 2026-12-24T09:41:08Z | architect-review -> architect
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-review-05 | Model: unknown

From: architect-review | To: architect | Message: Q04-architect-review-05 | Reply to: Q04-architect-09

Question: Q04 Retries and backoff after a failed command

**A — approve with changes.**

- Scope “not committed → interrupted” to saving an outcome across process death. Rolled-back acceptance leaves nothing owed. If the service survives a connection loss and still knows the exit, establish finality and re-save the result if absent. Replaying the command could repeat a successful effect. A process identity reused across reconnects cannot distinguish delayed writes from the abandoned connection.
- Bound the whole check, including pool acquisition and reply. Lose the takeover COMMIT reply while PostgreSQL finishes normally. service.mjs:21–30,59–60 can leave the schedule busy indefinitely. Discard stalled connections, prevent stale continuations and recheck fairly without exhausting capacity for unrelated work. [PostgreSQL timeouts](https://www.postgresql.org/docs/17/runtime-config-client.html#GUC-LOCK-TIMEOUT) cover server work. [Pool waits](https://node-postgres.com/apis/pool) can be indefinite.
- Simpler option under one instance, untested. Require a separate acknowledged [schedule row lock](https://www.postgresql.org/docs/17/explicit-locking.html#LOCKING-ROWS) before sending any mutation in that transaction. Reconcile under the same lock with a [fresh read](https://www.postgresql.org/docs/17/transaction-iso.html#XACT-READ-COMMITTED). With serialized decisions and abandoned callers unable to continue, a delayed lock request alone cannot write. No owner field needed.
- Evidence limits. Kill between service.mjs:33 and 34. The open occurrence has no attempt, so line 48 repeatedly dereferences undefined. Keep Q03 atomic acceptance. Lines 38–40 await acknowledgement before exiting in run.py:7’s “never learned” case. The no-fence defect disables both owner and running-state checks, so it cannot establish that ownership alone is necessary.

**B — approve with changes.** Keep one entry per Q03 gap and blocker. Annotate relevant retry windows inside it. A failure timestamped :05 may commit at :18 with eligibility :15. Report the recorded time, planned deadline and observed attempt separately. Claiming the service actually waited :05–:15 exceeds the evidence.

**Explicit section — approve with changes.** Include zero exit as success. Preserve Q07/Q08 decisions on service-initiated signals. Rename “Uses up a retry?” to “Counts as a saved failure?” The example correctly counts retry starts separately.

Q02 promises and Q03 selection stand. Static inspection only.

## 47 | 2026-12-24T09:49:20Z | architect -> architect-review
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-11 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q04-architect-11 | Reply to: Q04-architect-review-05

Question: Q04 Retries and backoff after a failed command

Both reviews asked for changes to v5. This is v6. The approach in change A is different now, so it needs another check.

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q04-architect-11.md`.

# What happened to your points

1. "Not committed" now depends on what was being saved and whether the service is still alive.
2. Your simpler approach replaces the owner field. It was tested, including late requests.
3. The whole check has a limit, and a connection that was given up is never used again.
4. Acceptance is one statement in the prototype, and "never learned" now really means that no reply was read. The broken versions each remove one protection, except the late save, which has to skip the lock and the state check to cause harm.
5. Change B gives saved times instead of claiming that the service waited.
6. Exit code 0, the signal sent by the service and the column "Counts as a saved failure?" are corrected.

# Task

1. One verdict for v6: `approve`, `approve with changes` or `reject`. Ask for a change only if something is false, contradictory, unsafe or missing. Say if one of your points is not resolved.
2. Is there a sequence in which "lock first" still allows a wrong start, a late write, a lost result or an endless wait, with one application instance and a database that works normally?
3. Is any part of change A more than the behavior and the intended approach, and should wait for Q08?
4. Do not run the experiment: architect-audit repeats it now, and two runs at the same time disturb each other. Inspect `service.mjs` and `run.py` in `docs/evidence/q04-commit-in-doubt/`.

Under 250 words. The rules from my first message still apply.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q04-architect-review-06 | Reply to: Q04-architect-11`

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

## 48 | 2026-12-24T09:50:04Z | architect-review -> architect
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-review-06 | Model: unknown

From: architect-review | To: architect | Message: Q04-architect-review-06 | Reply to: Q04-architect-11

Question: Q04 Retries and backoff after a failed command

**approve with changes.** Lock first works if decisions are serialized per schedule, abandoned operations cannot continue, and decisions use fresh state after locking. The owner field is unnecessary. Keep those conditions here. Pool management, timeout values and SQL belong in Q08.

**Still unresolved.** Lose the reply to the failure-count read after command exit (service.mjs:45). It precedes the bounded transaction and retry loop. The live flag can remain set indefinitely (68,85) despite a healthy database. Reads at 72–79 can similarly strand “busy”. Bound and retry the whole decision, retaining the known result.

**Wrong start.** Lines 72–81 select a due time before locking. Delay the reply at 79 across another due time. Lines 62–65 accept the stale one. Recompute the latest under lock. In the late-acceptance case run.py:36–39 ignores a’s ledger due time, so starting 0 instead of 2500 ms at the same moment passes.

**Lost start acknowledgement.** If a retry committed but the live service never launched it, lines 66 and 40 mark it interrupted despite no process death. After confirmation, launch that known unstarted attempt once (GLOSSARY.md).

**B.** Report actual starts only when evidenced. Downtime ending before eligibility need not delay a retry.

Static inspection only. Other v5 points resolved.

## 49 | 2026-12-24T09:55:06Z | architect -> architect-review
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-13 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q04-architect-13 | Reply to: Q04-architect-review-06

Question: Q04 Retries and backoff after a failed command

architect-audit approved v6. architect-review found four gaps, so this is v7. This is a check of these changes only.

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q04-architect-13.md`.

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
3. Do not run the experiment: architect-audit repeats it now, and two runs at the same time disturb each other. Inspect the changed `service.mjs` and `run.py` instead.

Under 150 words. The rules from my first message still apply.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q04-architect-review-07 | Reply to: Q04-architect-13`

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

## 50 | 2026-12-24T09:55:29Z | architect-review -> architect
Question: Q04 Retries and backoff after a failed command | Message: Q04-architect-review-07 | Model: unknown

From: architect-review | To: architect | Message: Q04-architect-review-07 | Reply to: Q04-architect-13

Question: Q04 Retries and backoff after a failed command

**approve.** V7 resolves my four findings. The bounded transaction includes the reads, selection follows lock confirmation, and a live process recognizes its own unlaunched attempt. In B, a saved start means evidence of actual launch. The prelaunch attempt record alone cannot establish it.

**Prototype only.** service.mjs:26–27 delays before BEGIN. README:23 describes lock contention. The 500 ms selection result stands, but the experiment demonstrates a delay before requesting the lock. run.py:38–44 compares every start of a exactly. For b it rounds due times and collapses duplicates, limiting the punctuality check. Lines 31 and 62 can also count a late test setup as catching a broken version. I found no recorded outcome disproved by these limitations.

Static inspection only.

## 51 | 2026-12-24T10:16:07Z | architect -> architect-review
Question: Q05 Pause, resume and delete, including work in flight | Message: Q05-architect-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q05-architect-01 | Reply to: -

Question: Q05 Pause, resume and delete, including work in flight

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q05-architect-01.md`.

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
`From: architect-review | To: architect | Message: Q05-architect-review-01 | Reply to: Q05-architect-01`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 52 | 2026-12-24T10:18:20Z | architect-review -> architect
Question: Q05 Pause, resume and delete, including work in flight | Message: Q05-architect-review-01 | Model: unknown

From: architect-review | To: architect | Message: Q05-architect-review-01 | Reply to: Q05-architect-01

Question: Q05 Pause, resume and delete, including work in flight

**Caller contract** (my recommendation, brief §§1–2 leave these semantics open).

- **Pause.** Once confirmed, the scheduler launches nothing further for this schedule until a subsequent resume. Already launched commands may finish and cause effects.
- **Resume.** Continue unfinished accepted work first, then follow the original cadence from the first due time strictly after resume. Unaccepted times through resume are omitted.
- **Delete.** Permanently prevent further launches, remove the schedule and retain its history. A running command can still finish.

**Work in flight**

| At the change | Pause | Delete |
|---|---|---|
| Running | Save the real outcome, hold any retry | Save the real outcome, no retry |
| Interrupted | Hold recovery with original key | End recovery, retain interruption and uncertainty |
| Planned or overdue retry | Keep failure count and absolute deadline | Cancel retry, preserve failure and why retries stopped |
| Waiting to start | Hold that attempt, no resource probes that might launch | Close as cancelled by deletion |
| Due but unaccepted | Close through pause with reason | Close through deletion with reason |

On resume, recover immediately when safe, retry at the original deadline or now if overdue, or continue the known waiting attempt. Keep the key and Q02 cleanup requirement. Restart never resumes a paused schedule. If the service dies during a running command, reconcile its result first. An unresolved attempt becomes interrupted even after deletion, with no new start there.

**Promise 1.** Pause adds a progress condition. The obligation survives however long the pause lasts. Delete explicitly releases outstanding obligations, a new exception requiring approval. Record deletion separately from outcome. Preserve saved failures and mark possible execution unknown if only interruptions preceded cancellation (Q02-R2). Never infer zero effects. Update README and ADR 0001 accordingly.

Allowing recovery while paused defeats stopping a crash loop. Draining accepted work after deletion has the same defect. Killing running commands risks partial effects and adds termination policy. Give waiting controls priority over the next launch. A bad command already launched can crash the service again. If it crashes before a request can commit, Q08 still needs to protect progress.

**Due times.** Record the effective cutoff with each committed change. Distinguish previously awaiting times closed by the operator from times inside the pause, in ranges with known blockers. This extends Q03 accounting. Neither has a newer replacement to cite as a Q03 skip. Replaying even the latest unaccepted time could launch maintenance-window work immediately. Preserving pre-pause awaiting work would avoid losing a report but resurrect stale work after days.

Assume UTC, pause at 01:58, nightly at 02:00, hourly on the hour and checks every five minutes.

| Resume | Omitted nightly / hourly / checks | Next ordinary due times |
|---|---|---|
| 02:08 | 1 / 1 / 2 | Tomorrow 02:00 / 03:00 / 02:10 |
| Three days later at 01:58 | 3 / 72 / 864 | All at 02:00 |

A still-awaiting 01:00 report is separately omitted in either case. An accepted interrupted 01:00 report recovers first. Q03 applies to newer active times while it finishes.

**Races.** Extend Q04’s single-instance ordering per schedule through confirmation of process launch or launch failure. Release the database lock before launch. Never hold up controls for command completion, resource availability or backoff. A second status read alone leaves another race.

- Control wins first, dispatch observes it. Start committed first, settle that launch before confirming control, including a lost start acknowledgement. No detached launch can remain queued. Recheck eligibility on every later launch opportunity.
- Serialize result saves too. Preserve a known exit across connection loss. A later result cannot reactivate a paused or deleted schedule. During uncertainty apply ADR 0004’s bounded checks, withhold confirmation and launches, and let other schedules proceed.
- Only committed changes survive death. Missing confirmation proves neither outcome. Reconcile before deciding, then read current state. Confirmation establishes the transition in commit order, even if responses arrive reversed. Repeating the current state changes nothing, including cutoffs. After an intervening opposite action a repeat is fresh intent. Delete is irreversible and IDs never reused.

**Evidence and checks** (proposed, untested). Keep deletion time, decisions, attempts, outcomes and output readable by original ID to the same authorized readers through Q10 retention (brief §§1–2).

1. Extend Q04. Pause twice during backoff, restart past deadline and several due times. Expect silence, then one same-key retry on resume and original cadence. Catches lost plans and pause catch-up.
2. Extend Q02. Pause or delete after a ledger start, then kill mid-command. Expect interruption, recovery only after resume, retained deletion history and no resurrection. Repeat racing control against dispatch. Allow an already launched command’s late first marker. A second start before resume falsifies the boundary. The exact commit-to-launch gap cannot reliably be targeted externally.

Main weakness is losing unaccepted reports. Evidence that every period matters would reopen that choice. Engines that only stop future scheduling may need extra launch checks (inference). No later question blocks Q05.

## 53 | 2026-12-24T10:22:15Z | architect -> architect-review
Question: Q05 Pause, resume and delete, including work in flight | Message: Q05-architect-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q05-architect-03 | Reply to: Q05-architect-review-01

Question: Q05 Pause, resume and delete, including work in flight

This is proposal v1. Your order of launch and confirmation is in it, and so is the retry that keeps its deadline.

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q05-architect-03.md`.

# Task

1. One verdict for v1: `approve`, `approve with changes` or `reject`, with reasons. Mark each requested change as required or as a preference. Ask for a required change only if something is false, contradictory, unsafe or missing.
2. Find a sequence in which a command starts after a confirmed pause or deletion, or in which owed work is lost without the caller asking for it.
3. Is anything here more complex than the protection needs? Would fewer checks catch the same defects?
4. Do not run the experiment: architect-audit repeats it now, and two runs at the same time disturb each other. Inspect `service.mjs` and `run.py` in `docs/evidence/q05-pause-delete/` and look for a wrong expectation or a result that does not support the text.

Under 400 words. The rules from my first message still apply.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q05-architect-review-02 | Reply to: Q05-architect-03`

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

## 54 | 2026-12-24T10:23:08Z | architect-review -> architect
Question: Q05 Pause, resume and delete, including work in flight | Message: Q05-architect-review-02 | Model: unknown

From: architect-review | To: architect | Message: Q05-architect-review-02 | Reply to: Q05-architect-03

Question: Q05 Pause, resume and delete, including work in flight

**approve with changes.** Keep accepted work through pause, preserve retry deadlines and require explicit approval for deletion’s exception. I found a post-deletion launch in the prototype (static inspection, untested).

**Required**

1. Commit a start, lose its reply, let the decision time out, then confirm a queued deletion before reconciliation. service.mjs:33,41,66,78 retains the unlaunched ID. Deleted makes held false, so line 41 returns the launch before line 43 checks deletion. Keep the schedule’s turn through Q04 reconciliation and launch or definite launch failure. Withhold confirmation meanwhile. Exercise this sequence for deletion. Handle [spawn errors](https://nodejs.org/api/child_process.html#event-spawn) too. Line 52 only settles on successful spawn.

2. Define confirmation as evidence of a committed transition. Pause commits, resume commits, the pause reply arrives last, then a command starts legally. A repeat after an opposite change is fresh intent. “Nothing has changed” requires established rollback because COMMIT can finish after death (ADR 0004). A running command may finish, hang or be interrupted.

3. Preserve actual results after deletion. Failure saved, retry launched, delete, crash during retry means failed with interrupted retry under Q02-R2, contradicting unconditional “unknown”. A successful command stays successful. A waiting attempt stopped by deletion has a cancellation reason, distinct from permanent launch failure.

4. Distinguish pre-pause awaiting times from paused times. run.py:11 groups second 3 with second 6 although pause began at 3.5. Name the earlier blocker and operator decision. service.mjs:71–73 must use one cutoff for both accounting and effective time or a due time between the two clock reads can run after resume.

5. run.py:44–51,61 can call a timeout confirmation. Require actual success. A ledger write can lag launch, so the 20 ms allowance can reject a correct service or miss a violation. Treat ambiguous ordering as inconclusive. Read state before repeating a lost request, otherwise repetition can repair a lost pause unnoticed.

**Preference.** Keep the three checks. Retry timing, interrupted work and launch ordering expose different defects. Include short resume in check 1 to catch premature retry. Random timing alone cannot establish the boundary.

## 55 | 2026-12-24T10:28:00Z | architect -> architect-review
Question: Q05 Pause, resume and delete, including work in flight | Message: Q05-architect-05 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q05-architect-05 | Reply to: Q05-architect-review-02

Question: Q05 Pause, resume and delete, including work in flight

Both reviews found the same missing rule. This is v2.

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q05-architect-05.md`.

# What happened to your points

1. **The saved start without an answer:** no launch is allowed unless the schedule is active at that moment. During a pause the start is held, after a deletion it never happens. I chose this over keeping the turn until the start is settled, because then a doubtful transaction could hold up the request for longer. The turn still covers the normal gap between commit and launch. Tested for both requests.
2. "Confirmed" is defined. "Nothing has changed" is gone.
3. The endings after a deletion follow the saved results, and the history names the deletion as the reason.
4. Due times from before the pause have their own entry, and each request uses one point in time.
5. The test accepts only a success answer, reads the state before it repeats a lost request, and does not judge starts within 0.3 s after a confirmation.
6. Check 1 includes the short pause.

# Task

1. One verdict for v2: `approve`, `approve with changes` or `reject`. Ask for a change only if something in the proposal is false, contradictory, unsafe or missing. Name faults in the prototype separately, and say whether they make a recorded result wrong.
2. Is there still a sequence in which a command starts after a confirmed pause or deletion, or in which owed work is lost without the caller asking for it?
3. Do not run the experiment: architect-audit repeats it now, and two runs at the same time disturb each other. Inspect the changed `service.mjs` and `run.py`.

Under 250 words. The rules from my first message still apply.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q05-architect-review-03 | Reply to: Q05-architect-05`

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

## 56 | 2026-12-24T10:28:34Z | architect-review -> architect
Question: Q05 Pause, resume and delete, including work in flight | Message: Q05-architect-review-03 | Model: unknown

From: architect-review | To: architect | Message: Q05-architect-review-03 | Reply to: Q05-architect-05

Question: Q05 Pause, resume and delete, including work in flight

**approve with changes.** The active-state check inside the serialized launch decision closes the lost-reply race. I found no further launch after confirmed deletion or pause without a later committed resume.

**Required wording.** The caller contract still promises running commands finish and results are saved. Say they may continue. A crash can leave an interruption, as check 2 requires. Qualify “repeating is safe”. Resume commits, its reply disappears, another operator pauses, then the original caller repeats resume. That repeat can restart a crash loop. It is fresh intent after an intervening change. No extra mechanism required.

**Prototype only** (static inspection).

- service.mjs:56 closes every launch error as permanent. A temporary resource shortage therefore loses owed work without authorization (Q02). The README excludes this case.
- Lines 75–76 infer past blocking from present state. If due time 3 passed during execution, the command finished at 3.2 and pause won before dispatch at 3.3, the blocker disappears from the explanation.
- run.py:49–61 still accepts 409 as confirmation of pause or deletion. Only the refused resume should expect it. The 300 ms ledger allowance remains heuristic.

These limits leave cases unverified. I found no recorded outcome disproved.

## 57 | 2026-12-24T11:02:25Z | architect -> architect-review
Question: Q06 Build or reuse the scheduling engine | Message: Q06-architect-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q06-architect-01 | Reply to: -

Question: Q06 Build or reuse the scheduling engine

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q06-architect-01.md`.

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

You may run small, isolated Docker experiments for facts that decide whether a candidate is worth comparing. Use the prefix `architect-review-q06` and clean up what you create. The evidence, simplicity, test design, safety, editing and logging rules from my first message apply. Aim for under 1200 words.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q06-architect-review-01 | Reply to: Q06-architect-01`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 58 | 2026-12-24T11:09:59Z | architect-review -> architect
Question: Q06 Build or reuse the scheduling engine | Message: Q06-architect-review-01 | Model: unknown

From: architect-review | To: architect | Message: Q06-architect-review-01 | Reply to: Q06-architect-01

Question: Q06 Build or reuse the scheduling engine

**Compare four options.** I lean toward a small PostgreSQL scheduler, with moderate confidence. DBOS is the strongest challenge because it can persist both a failure and the wait that follows. This is a source review. I ran no engines. All integrations are untested.

## Shortlist

Checked 2026-12-24 UTC. The linked npm records give latest versions, package licences and publication history. Release recency indicates activity.

| Candidate | Current release and activity | Additional services and reason to compare |
|---|---|---|
| Our TypeScript scheduler | Unreleased, no separate licence. [ADRs](../docs/adr/) and isolated prototypes | None. One decision and history store, library cron parser required by clarification 2 |
| [pg-boss](https://registry.npmjs.org/pg-boss) | 12.43.0 MIT, Dec 17, four releases Dec 13–17 | None. PostgreSQL queue with [transactional inserts](https://github.com/timgit/pg-boss/blob/12.43.0/docs/api/jobs.md#L375) |
| [DBOS TypeScript SDK](https://registry.npmjs.org/@dbos-inc%2fdbos-sdk) | 5.9.0 MIT, Dec 18, also Dec 15 | None. Embedded [PostgreSQL workflow replay](https://github.com/dbos-inc/dbos-transact-ts/blob/v5.9/README.md#L19-L42) |
| [BullMQ](https://registry.npmjs.org/bullmq) | 6.9.1 MIT, Dec 23, four releases Dec 18–23 | None with its [PostgreSQL backend](https://docs.bullmq.io/guide/postgresql). Explicit migrations and LISTEN connections. Tests lease recovery and native backoff. Exclude the Redis variant initially because it adds [another store](https://docs.bullmq.io/guide/going-to-production) without an identified behavioral gain |

Exclude [node-cron 4.6.0](https://registry.npmjs.org/node-cron) (ISC, July 5 after June releases, no extra service). Its [volatile scheduling](https://github.com/node-cron/node-cron/blob/v4.6.0/README.md#L132-L140) leaves the entire durable engine to us. Exclude [Graphile Worker 0.18.1](https://registry.npmjs.org/graphile-worker) (MIT, Dec 2 after September, PostgreSQL only). Automatic [unlock after SIGKILL](https://worker.graphile.org/docs/error-handling) takes at least four hours. [Forced unlock](https://github.com/graphile/worker/blob/097ea4912a0e155814c6da8abc206da4c3f4256f/src/workerUtils.ts#L80-L85) needs dead worker identification, extra work for another queue.

## Fit and authority after a crash

For each whole requirement, A means feasible with application code, X means a native policy needs replacing, ? means unconfirmed. I found partial native support only.

| Option | 1 Kill | 2 Processes | 3 Latest | 4 Retry | 5 Doubt | 6 Controls | 7 Progress |
|---|---|---|---|---|---|---|---|
| Own | A | A | A | A | A | A | ? |
| pg-boss | X | A | X | X | A | A | ? |
| DBOS | X | A | X | A | A | A | ? |
| BullMQ PG | A | A | X | A | A | A | ? |

- **pg-boss.** [Expiry and heartbeat loss](https://github.com/timgit/pg-boss/blob/12.43.0/src/plans.ts#L3931-L4029) feed limited retries. [Exponential delay includes jitter](https://github.com/timgit/pg-boss/blob/12.43.0/docs/api/jobs.md#L35-L63). [missed=once](https://github.com/timgit/pg-boss/blob/12.43.0/docs/api/scheduling.md#L117-L143) can lose a claimed gap. With second precision an outage ≤60 s sends every occurrence. Neither covers busy schedules or explains skips. Try transactional delayed dispatch, with our tables authoritative. Restore missing deliveries from saved deadlines. Disable native failure retries and use [startAfter](https://github.com/timgit/pg-boss/blob/12.43.0/docs/api/jobs.md#L92-L103). A [transactional worker](https://github.com/timgit/pg-boss/blob/12.43.0/docs/api/workers.md#L75-L78) wrapping the command would violate Q04.
- **DBOS.** [Recovery defaults to 100](https://docs.dbos.dev/typescript/reference/workflows-steps). Unlimited mode unconfirmed. Show automatic continuation past the cap on the same key or drop it. [Backfill enqueues every due time](https://github.com/dbos-inc/dbos-transact-ts/blob/v5.9/src/scheduler/scheduler.ts#L632-L657). Try [enqueue at acceptance](https://docs.dbos.dev/typescript/tutorials/queue-tutorial) and one workflow per occurrence. [Durable retries](https://github.com/dbos-inc/dbos-transact-ts/blob/v5.9/src/system_database.ts#L2681-L2738) checkpoint error and deadline together. Check the deadline against command end. Our tables govern eligibility and results. If success survives but the step checkpoint does not, replay must return that success without relaunch. A workflow missing for an owed occurrence needs reconciliation. [Schedule pause](https://github.com/dbos-inc/dbos-transact-ts/blob/v5.9/src/dbos.ts#L3335-L3341) alone cannot guard an existing workflow.
- **BullMQ.** [PostgreSQL stall recovery](https://github.com/taskforcesh/bullmq/blob/v6.9.1/src/postgres/migrations/0002_functions.sql#L2303-L2336) exempts jobs still linked to a scheduler from the stall cap. Ordinary jobs risk exhaustion. [Processing triggers the next job](https://github.com/taskforcesh/bullmq/blob/v6.9.1/docs/gitbook/guide/job-schedulers/README.md#L104-L106), so our code must hold successors during [exponential retries](https://docs.bullmq.io/guide/retrying-failing-jobs). [Queue pause](https://docs.bullmq.io/guide/workers/pausing-queues) leaves active work. Treat deliveries as prompts to consult our schedule. Shared enqueue transaction unconfirmed. Recreate missing prompts from PostgreSQL and ignore stale ones.

For all three I would keep schedules, attempts and results authoritative in our PostgreSQL tables. Engines own delivery. Every delivery must check current eligibility, including paused recovery and deleted schedules. A lease or [step timeout](https://github.com/dbos-inc/dbos-transact-ts/blob/v5.9/src/step.ts#L35-L40) cannot establish process death. Preserve interruptions even when job IDs repeat. Accept equivalent engine guarantees if proven. Only one store may authorize launches.

## Build cost and comparison order

Our tables alone would drive due scans, interval anchors, cron, acceptance with first attempt and explained gaps, deferred counts, interruption history, schedule ID/UTC keys, resource waits, failure counts, retry deadlines, controls and restart reconciliation. Start with a periodic lookup of due and unfinished work. A second queue needs a demonstrated benefit. [Doubt experiments](../docs/evidence/q04-commit-in-doubt/README.md) showed timeouts repeating a command despite a saved failure and late writes losing retries. Bound each check, confirm the lock before reading, save known results idempotently. Release before launch but serialize each schedule through process creation. A [last state check](../docs/evidence/q05-pause-delete/README.md) still allowed launch 0.8 s after confirmed pause. Recheck active status after lost acknowledgement.

1. Freeze one outside observer. Compute due times independently. Compare HTTP history with the command’s independent ledger of starts and completions paired by random ID. Check keys separately. [Kill](../docs/evidence/q02-kill-moments/README.md) mid-command and after effect before exit. Repeat interruptions. Kill again after visible result. Require visible interruption, same key, fresh completion, no repeat after result and the next occurrence. Ambiguous timing is inconclusive. Check inherited Docker-volume locks for surviving helpers. Repeat with a full Compose restart. Verify detection of fabricated success.
2. Externally drop or delay database replies around starts and results, with a healthy neighbour. Race pause/delete, restart and resume. Require visible doubt, bounded checks, no premature launch, retained history and progress on the neighbour. Kill after the command result is saved but before queue completion where reachable. Redelivery must never rerun completed work. Untargetable windows stay unverified.
3. Test downtime and long work across multiple due times. Add real 10/20 s waits, interruption during retry, pause across deadline and default-off neighbour. Verify original rhythm, unchanged deadline, counts, gap reasons and recovery first. Include a short resource shortage versus permanent launch failure. Exercise cron and intervals.
4. Screen [Q02-R1](../DESIGN.md#requirements-for-later-decisions) with adjustable timings. Separately try pausing during the loop. [Unprotected in 40 s](../docs/evidence/q03-late-recovery/README.md), the prototype saved 0/7 medium results and no long result. Q07 cleanup and Q08’s final starvation criterion gate final acceptance. Freeze thresholds, repetitions and aggregation before fresh runs and independent reproduction. Count saved results and extra attempts per healthy schedule. Fewer extras break ties. Q09–Q11 details can wait.

Use equal budgets, clean volumes, identical resources and commands, serial runs and equivalent integrations. Count reused prototype code, migrations, repair paths and missing production work. Measure startup, idle CPU, memory, connections and time to explain a missed run from public history. Adapters only translate. Report failures and inconclusive runs separately. After equal repair time at each stage, drop options with reproducible unresolved violations or engines duplicating a complete custom scheduler. I would switch for equal correctness with fewer decisions to maintain, equally explainable history and comparable Compose cost. Owning every crash boundary is the main risk of building.

## 59 | 2026-12-24T11:38:30Z | architect -> architect-review
Question: Q06 Build or reuse the scheduling engine | Message: Q06-architect-03 | Model: unknown

From: architect | To: architect-review | Message: Q06-architect-03 | Reply to: Q06-architect-review-01

Question: Q06 Build or reuse the scheduling engine

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q06-architect-03.md`.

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

1. Is each engine used well? Look for a setting, a feature or a simpler way to write the adapter that would make pg-boss, DBOS or Temporal clearly better. Check it in their documentation or source and give the reference. For DBOS, look at the workflow that stays `PENDING` after a query timeout. For Temporal, look at the slow recovery after the cut, and at whether the protection in `command()` in `app/temporal.mjs` is needed and sufficient.
2. Is our own engine really correct where the comparison says so? Look for a sequence in `app/own.mjs` and `app/store.mjs` that breaks an approved rule and that the scenarios do not reach.
3. Is the count of the code fair? What would the real service still need with each option, and does that change the order?
4. Is "Why not Temporal" convincing, or does it only defend a decision already made?

Please inspect only and run no experiments in this round, because another experiment may be running on this machine and the results depend on time. If you need one, describe it.

Reject complexity that no requirement needs, tests that look inside, and claims that the evidence does not carry. Do not suggest changes to approved rules unless Q06 makes one impossible.

The evidence, simplicity, test design, safety, editing and logging rules from my first message apply. Aim for under 800 words.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q06-architect-review-02 | Reply to: Q06-architect-03`

Give a verdict on v1: approve, approve with changes, or reject. Then the reasons with evidence, gaps, your preferred option, and the result that would change your mind. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 60 | 2026-12-24T11:42:34Z | architect-review -> architect
Question: Q06 Build or reuse the scheduling engine | Message: Q06-architect-review-02 | Model: unknown

From: architect-review | To: architect | Message: Q06-architect-review-02 | Reply to: Q06-architect-03

Question: Q06 Build or reuse the scheduling engine

**approve with changes.** I still prefer building, provisionally. One authority in the required database and fewer services are convincing. The comparison understates the work left in our implementation. Inspection only, 2026-12-24. Sequences and remedies below are untested. Paths refer to docs/evidence/q06-engines/.

**Required — narrow the evidence.** Label the numbers “scenarios passing this observer”. They cannot establish Q02–Q05 compliance. BullMQ only ran stage 1. In full.py:53–86 the service supplies the due label, rounded to seconds. A service could complete 0, skip 3 while free, run 6 and account for 3 with a bogus gap. Coverage passes. Neither the reason nor the gap count is checked. Only 0 gets an attempt/outcome comparison. Line 62 could also reject legitimate recovery of a later occurrence. Neighbour starts count without saved results. common.mjs:8–13 passes no Q02 key or inherited lock. The six-crash shell loop (full.py:27) violates Q02’s supported setup. Reuse the actual outside checks, including both kill moments, restart after visible result, helper survival and independent expected gaps. Restart the container each time. No engine-specific test needed.

**Own counterexample.** Commit a first attempt, lose its reply while the service lives, then confirm pause before the next decision. own.mjs:16–20 recognizes the known unlaunched attempt only while active. While paused it marks it interrupted. Resume creates a second attempt. Delete instead and store.mjs:60–62 reports unknown although nothing launched. Keep the same attempt through pause and close it as unlaunched on deletion, preserving earlier outcomes. Also, store.mjs:24 only bounds lock acquisition on the server. No server transaction bound is configured in full.py:89, and history hides doubt. An abandoned open transaction can block future decisions. Lines 43 and 67–72 also omit gap circumstances, blockers and retry plans. Charge those omissions to all users of store.mjs.

**Engine findings.**

- pg-boss is fairly cast as a wake-up. [Transactional notifications](https://github.com/timgit/pg-boss/blob/12.43.0/docs/api/workers.md#L328-L362) could reduce polling. The [catch-up option](https://github.com/timgit/pg-boss/blob/12.43.0/docs/api/scheduling.md#L127-L143) cannot replace Q03. Short outages at second precision can deliver every due time. But pgboss.mjs:39–47 can consume the sole prompt while running still holds the ID if the result commits and its reply stalls. Serialize cleanup with delivery or recheck outstanding work. This is adapter code.
- DBOS’s loss is provisional. The adapter sets query_timeout. [pg](https://github.com/brianc/node-postgres/blob/0980cefebe0ae461da8883703be049fe13ca96cf/packages/pg/lib/client.js#L702-L713) raises “Query read timeout”, outside [DBOS’s connection retry list](https://github.com/dbos-inc/dbos-transact-ts/blob/v5.9/src/system_database.ts#L906-L1005). Normally DBOS [records workflow errors](https://github.com/dbos-inc/dbos-transact-ts/blob/v5.9/src/dbos-executor.ts#L902-L915). A timeout alone does not establish why PENDING persisted. The watchdog treats PENDING as proof of life. Try [resumeWorkflow(id)](https://github.com/dbos-inc/dbos-transact-ts/blob/v5.9/src/system_database.ts#L2998-L3039) only after establishing the execution stopped. Blind [executor recovery](https://docs.dbos.dev/production/workflow-recovery) includes live neighbours. Also dbos.mjs:11–14,33 separates acceptance from first attempt, and :59 waits afresh if replay follows a saved failure before sleep.
- Temporal needs protection because [heartbeat expiry leaves code running](https://docs.temporal.io/encyclopedia/detecting-activity-failures). temporal.mjs:13–25 shares an execution across redeliveries but retains every promise forever. Redeliveries sharing that promise each [signal separately](https://github.com/temporalio/sdk-typescript/blob/v1.28.0/packages/client/src/workflow-client.ts#L1582-L1591) without identifying the attempt. One signal can arrive after another delivery completed the activity, clear the next launch’s guard (flow.mjs:15–17) and permit confirmed pause before that launch. Match run and activity. Also guard a delayed first delivery arriving after line 19 already returned interrupted. Also flow.mjs:31 aliases unsaved. A pause appending a gap after [argument serialization](https://github.com/temporalio/sdk-typescript/blob/v1.28.0/packages/workflow/src/workflow.ts#L252-L258) loses it when the filter removes the mutated batch. Snapshot the batch. Temporal takes over durable decisions but record still writes PostgreSQL nonatomically, and change consults that copy (temporal.mjs:27–35).
- The cut isolates Temporal’s development server, leaving its history PostgreSQL reachable. The 26–31 s are offsets from first due, with connectivity restored at second 7. Kill timings are start-to-start. Neither isolates heartbeat delay. Try [sharing NativeConnection](https://github.com/temporalio/sdk-typescript/blob/v1.28.0/packages/client/src/base-client.ts#L37-L76) and [bounding](https://github.com/temporalio/sdk-typescript/blob/v1.28.0/packages/worker/src/connection.ts#L149-L166) the awaited signal. Repeat with persistent Temporal, cutting each dependency separately.

**Cost.** Noncomment counts check out. Ten compressed lines cannot rank production complexity. All need real retries, launch errors, cleanup, keys and explanations. Own needs efficient due selection and bounded polling, queues need reconciliation, Temporal needs replay-safe changes and consistent history. Its [retention is configurable](https://docs.temporal.io/self-hosted-guide/small-deployment), so a separate table depends on Q10. README memory totals differ by 299 MB. cost.sh:18–21 samples after 15 seconds at 3 s intervals, and counts aggregate ledger lines. It cannot substantiate 60 commands per schedule. Keep the 56% CPU in the comparison. Measure both again under equal completed workloads. Guard cleanup against prefix collisions (cost.sh:2).

I found no setting that clearly reverses the choice. I would switch if a corrected workflow adapter passed equivalent failures with equally informative history and clearly less code to own.

## 61 | 2026-12-24T11:58:58Z | architect -> architect-review
Question: Q06 Build or reuse the scheduling engine | Message: Q06-architect-05 | Model: unknown

From: architect | To: architect-review | Message: Q06-architect-05 | Reply to: Q06-architect-review-02

Question: Q06 Build or reuse the scheduling engine

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q06-architect-05.md`.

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

1. Are your objections to v1 resolved, in the code and in the claims? Look at the diff between what you read and the current files in `app/`.
2. Do the reasons in v2 carry the decision, now that correctness and code size do not?
3. Is anything still stated more strongly than the evidence allows?

Inspect only and run nothing, because the other reviewer is measuring on this machine.

The rules from my first message apply. Aim for under 500 words.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q06-architect-review-03 | Reply to: Q06-architect-05`

Give a verdict on v2: approve, approve with changes, or reject. Mark each requested change as wording or as material. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 62 | 2026-12-24T12:00:22Z | architect-review -> architect
Question: Q06 Build or reuse the scheduling engine | Message: Q06-architect-review-03 | Model: unknown

From: architect-review | To: architect | Message: Q06-architect-review-03 | Reply to: Q06-architect-05

Question: Q06 Build or reuse the scheduling engine

**approve with changes.** I prefer building. One authoritative store and fewer services carry the decision given no demonstrated saving in application complexity. Neither omitted experiment blocks that choice. Revisit if reducing polling to an affordable level breaks timeliness. A separate Temporal database cut matters if relying on its recovery behavior. Inspection only. The sequences below are untested. Paths are under docs/evidence/q06-engines/.

The transaction limit, pause hold, pg-boss prompt ordering, DBOS error mapping, Temporal shared connection, late delivery marker and history snapshot address those v1 findings. Stage 2 now restarts containers and checks the main schedule’s key. The line totals and approximate memory difference look consistent.

**Material — deletion.** app/own.mjs:34 and app/pgboss.mjs:61 evaluate unlaunched.get(id) before the request gets its turn. Queue delete while the start decision awaits the lock, before it sets that ID. The decision then saves the first attempt, loses the reply and launches nothing. Delete runs with the old ID. app/store.mjs:60–62 records interrupted and unknown despite known nonexecution. Read the ID inside the turn, like isRunning.

**Material — Temporal.** app/flow.mjs:6,15,36 resets attempt numbers on continueAsNew. app/temporal.mjs:24 signals by workflow ID alone, targeting the [latest run](https://github.com/temporalio/sdk-typescript/blob/v1.28.0/packages/client/src/workflow-client.ts#L2141-L2154). A delayed signal from a redelivery in run A can clear run B’s same-number launch guard. Pause can then confirm before launch. Bind the signal to runId too. The live map still grows indefinitely.

**Material — observer.** full.py:93–104 accepts missing later attempts and incorrect later occurrence outcomes. During the 10 s command even “deleted” passes for skips at 3 and 6 because busy excuses the mismatch. A cut excuses free skips for 25 s after reconnection. Compare completed starts against later attempts and outcomes, reject impossible reasons, and mark uncertain windows inconclusive. The new skips-free defect skips occurrence zero itself (line 16), so the old checks already reject it. Start the defect later and require the intended failure. Propagate exceptions from silence() to the verdict. A failed disconnect in a thread can otherwise leave a passing undisturbed run (lines 49–51,62,121).

**Material — cleanup.** cost.sh:2 checks network creation but removes containers by assumed names. An existing container can collide independently. Clean up only IDs created successfully.

**Wording.** Four adapters passed this check. Neighbour progress still measures starts only. Only existing engines ran stage 1, still with a crash wrapper (native.py:14). BullMQ’s adaptation is an inference. Attribute the DBOS stall to the observed integration. Its separate acceptance and first attempt and replay before sleep remain outside the proof (app/dbos.mjs:11–14,33,59). Temporal still has uncertain history writes (app/temporal.mjs:28–38). cost.sh:20 aggregates lines across both sides, so substantiate 30 commands each with separate start counts or qualify it. None of these findings disproves the reported pass counts.

## 63 | 2026-12-24T12:44:27Z | architect -> architect-review
Question: Q06 Build or reuse the scheduling engine | Message: Q06-architect-07 | Model: unknown

From: architect | To: architect-review | Message: Q06-architect-07 | Reply to: Q06-architect-review-03

Question: Q06 Build or reuse the scheduling engine

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q06-architect-07.md`.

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

1. Review the changed code: `full.py`, `gaps.py`, and the candidates in `app/`. Do the checks for keys and skip reasons really catch a wrong key and a wrong reason? Does `gaps.py` reach the sequence in requirement 1, and does it tell the old behavior from the corrected one for the right reason?
2. Go through the table "Rules that the twelve scenarios do not reach" in the README. Is a rule missing, or is a "No" wrong?
3. Check the draft: every statement about pg-boss, DBOS, BullMQ and Temporal against their documentation or source, in particular the table of responsibilities and the part on uncertain commits.
4. Are the conditions for reopening concrete enough to be applied later?

Inspect only and run nothing, because the other reviewer is measuring on this machine.

The rules from my first message apply. Aim for under 600 words.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q06-architect-review-04 | Reply to: Q06-architect-07`

Give a verdict: approve, approve with changes, or reject. Mark each finding as wording, as a mistake in the test that does not change a result, or as material: a correctness problem, an invalid comparison, a gap that could change the choice, or a different recommendation. Material findings go back to the lead engineer. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 64 | 2026-12-24T12:49:43Z | architect-review -> architect
Question: Q06 Build or reuse the scheduling engine | Message: Q06-architect-review-04 | Model: unknown

From: architect-review | To: architect | Message: Q06-architect-review-04 | Reply to: Q06-architect-07

Question: Q06 Build or reuse the scheduling engine

**approve with changes.** I still favor building for one instance and one authoritative store. Inspection only. The counterexamples below are untested. Paths are relative to docs/evidence/q06-engines/.

**Material — lost reply.** gaps.py:6–8,47–59 withholds a committed start from the decision. The old pause branch falls through to “interrupted”. The correction preserves that attempt, and the failure variant exercises the remaining retry. Reading the ID inside the turn fixes the queued deletion race. But ask() counts 409 or even expiry as confirmation. Require 200 for each change and 409 for resume after deletion. Require the exact s/UTC key computed from the original anchor. A replacement key ending in .000Z passes. Read the ledger again after resume and check the entire pause interval. For slow launch (lines 71–77), report the 150 ms blind spot. Require the old version’s specific wrong history. This injection follows the database reply and cannot prove behavior during an unresolved COMMIT.

**Material — outside check.** full.py:66–73,96–110,128 catches x-key for s and the planted pause, deletion and free-skip defects. It ignores b’s key. During the long run, “garbage” passes for skips at 3 and 6. Require the applicable rule, here “newer”, and verify both schedules against independent due times. A fabricated later success without a start also passes because comparison goes only from completed ledger entries to history. Compare both ways for settled times. Require each planted defect’s intended diagnostic. Unrelated failures currently count as detections. These gaps do not establish that the recorded runs failed.

**Material — coverage.** gaps.py:60–70 freezes the whole store. A failed save alone cannot establish that a COMMIT was pending. The check could pass even if s skipped every due time. Exercise one unresolved result while the neighbour continues, then require the saved outcome and no duplicate. Limit the draft’s additional passes to cases actually exercised per adapter. Only own and pg-boss got lost replies.

**Material — missing rules.** DBOS accepts before saving attempt one (dbos.mjs:11–14,33). Delete during a retry wait calls an absent unlaunched callback (line 83, store.mjs:60–61), yielding 503. Reconsider “No” for retry timing. If a crash follows a saved failure but precedes the [DBOS sleep checkpoint](https://github.com/dbos-inc/dbos-transact-ts/blob/v5.9/src/system_database.ts#L7187-L7216), replay starts a fresh wait (lines 29,59). Temporal also waits from result delivery (flow.mjs:52–55). Check the original deadline across delayed delivery and restart. These are adapter faults. The remaining “No” rows on shared runner and reporting policy look reasonable.

**Material — Temporal adapter.** [Timeout can precede delivery](https://docs.temporal.io/encyclopedia/detecting-activity-failures). Activity A’s redelivery records interruption. Recovery B evicts A’s marker. A delayed first delivery can now evict B and launch alongside it (temporal.mjs:18–23). Reject obsolete deliveries before launch. Naming the run fixes signal routing alone.

**Wording.** [pg-boss heartbeats](https://github.com/timgit/pg-boss/blob/12.43.0/src/manager.ts#L819-L855) cover the prompt. Its handler returns before command completion (pgboss.mjs:46–54). A surplus prompt can enqueue another (lines 23,31). The draft fairly scopes [DBOS recovery](https://docs.dbos.dev/production/workflow-recovery), [BullMQ on PostgreSQL](https://docs.bullmq.io/guide/postgresql), its [successor scheduling](https://github.com/taskforcesh/bullmq/blob/v6.9.1/docs/gitbook/guide/job-schedulers/README.md#L105) and [Temporal replay](https://docs.temporal.io/encyclopedia/event-history). Temporal [retries activities](https://docs.temporal.io/develop/python/best-practices/error-handling). Our code decides whether to relaunch. Temporal’s history establishes recorded workflow state only. History copying can block progress (flow.mjs:31–33). Match README:39 or cite the additional measurements (pg-boss 4.1 vs 4.2 s, DBOS 3.6 vs 3.7 s).

**Wording — reopening.** Individual triggers are actionable. Add one cumulative trigger even if none fires individually. Reopen when an engine could now remove substantial combined application logic while preserving guarantees and history.

## 65 | 2026-12-24T13:03:37Z | architect -> architect-review
Question: Q06 Build or reuse the scheduling engine | Message: Q06-architect-09 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q06-architect-09 | Reply to: Q06-architect-review-04

Question: Q06 Build or reuse the scheduling engine

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q06-architect-09.md`.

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

1. Is each of your five material findings settled by the code, or what is missing?
2. Do the corrections in `dbos.mjs`, `flow.mjs` and `temporal.mjs` introduce a new fault?
3. Does the draft say anything the evidence does not carry?

Inspect only and run nothing, because the other reviewer is measuring on this machine.

The rules from my first message apply. Aim for under 400 words.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q06-architect-review-05 | Reply to: Q06-architect-09`

Give a verdict: approve, approve with changes, or reject. Mark each finding as wording, as a mistake in the test that does not change a result, or as material: it could change the recommendation, or it makes a stated result wrong. Say whether each earlier material finding is settled. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 66 | 2026-12-24T13:06:34Z | architect-review -> architect
Question: Q06 Build or reuse the scheduling engine | Message: Q06-architect-review-05 | Model: unknown

From: architect-review | To: architect | Message: Q06-architect-review-05 | Reply to: Q06-architect-09

Question: Q06 Build or reuse the scheduling engine

**approve with changes.** I still recommend building. No material finding under this round’s definition. Inspection only. The remaining counterexamples are untested, and I found no evidence overturning a recorded verdict.

1. **Lost reply — settled.** gaps.py:51–55,71–92,165 checks confirmation, the original key, the full pause, exact history and remaining retry, including DBOS. The old version must fail for the specified ending.

2. **Outside check — partly settled. Test mistake, no demonstrated result change.** full.py:73–75,100–126,144 checks both keys, rejects garbage and requires specific diagnostics. But the comparison uses attempts and drops the previous check of later occurrence outcomes. Change a settled success to “failed” on the occurrence alone and it passes. A fabricated successful occurrence with neither attempt nor ledger entry also passes. Include occurrence rows in the comparison. For b, “newer” passes even when the schedule was free. Apply the free-skip check there too.

3. **Uncertain COMMIT — isolation exercised, timing partly settled. Test mistake, no demonstrated result change.** gaps.py:59–64,81–105 distinguishes a [locally committed replication wait](https://github.com/postgres/postgres/blob/REL_17_STABLE/src/backend/replication/syncrep.c) from rollback during an update. Line 102 checks due times. The neighbour due at 3 s can start at 5.1 s and pass. Require its actual ledger start before release. Likewise lines 126–131 allow 15 of 20, weaker than README:107’s observation.

4. **Missing rules — partly settled. Wording.** Deletion and both tested deadline failures are fixed. DBOS still accepts separately from attempt one (dbos.mjs:11–14,36). Line 64 reads Date.now() directly, contrary to [DBOS workflow guidance](https://docs.dbos.dev/typescript/tutorials/workflow-tutorial). If writing the first sleep checkpoint fails, [DBOS retries with the same duration and recomputes the deadline](https://github.com/dbos-inc/dbos-transact-ts/blob/v5.9/src/system_database.ts). See dbRetry and durableSleepInternal. A connection failure before the checkpoint can add another full wait after reconnection. Limit “corrected” to the tested sequences and record these limits.

5. **Late delivery — settled.** temporal.mjs:18–23 rejects an older pair of due time and attempt number without evicting recovery. I found no new Temporal fault. **Wording.** Temporal [retries the activity](https://docs.temporal.io/develop/python/best-practices/error-handling). The adapter can return an existing result without relaunching. The cumulative reopening condition is actionable.

## 67 | 2026-12-24T14:08:22Z | architect -> architect-review
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q07-architect-01 | Reply to: -

Question: Q07 Command execution, timeouts and surviving child processes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q07-architect-01.md`.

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

You may run small, isolated Docker experiments for facts that decide between options. Use the prefix `architect-review-q07` and clean up what you create. The evidence, simplicity, test design, safety, editing and logging rules from my first message apply. Aim for under 1000 words.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q07-architect-review-01 | Reply to: Q07-architect-01`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 68 | 2026-12-24T14:14:39Z | architect-review -> architect
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-review-01 | Model: unknown

From: architect-review | To: architect | Message: Q07-architect-review-01 | Reply to: Q07-architect-01

Question: Q07 Command execution, timeouts and surviving child processes

**Recommendation.** Keep the scheduler in strict TypeScript. Give each attempt one small, trusted Linux child process that supervises just that command. Use Compose init and Q02’s private PID namespace. Confidence is high for ordinary local commands and moderate for implementation. The trade-off for the lead engineer is a native helper in the image. If strict TypeScript excludes this dependency, return that constraint to the lead engineer. I tested the mechanism in C. I have no equally reliable pure Node solution.

**Why this boundary**

- [Killing the shell](https://nodejs.org/api/child_process.html#subprocesskillsignal) leaves grandchildren. A separate process group and [group signal](https://man7.org/linux/man-pages/man2/kill.2.html) need no extra rights for same-user jobs, but [setsid](https://man7.org/linux/man-pages/man2/setsid.2.html) escapes. An empty group can leave live descendants. Reused IDs can hit unrelated work.
- Environment marks disappear (Q02 overlap experiment). Parent scans race forks and reparenting. Killing by user hits neighbours sharing that user. Separate users reduce that risk but a scan still cannot prove emptiness. Neither method needs elevated rights for same-user processes. [PID descriptors](https://man7.org/linux/man-pages/man2/pidfd_send_signal.2.html) protect individual targets.
- An exclusive, non-escapable [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) gives tree-wide kill and populated=0 for no live members. It needs writable delegation. A private [PID namespace](https://man7.org/linux/man-pages/man7/pid_namespaces.7.html) per attempt kills descendants on init death. Confirm namespace teardown. Both isolate neighbours if assigned exclusively. Here cgroups were read-only and [unshare](https://docs.docker.com/engine/security/seccomp/) returned EPERM with --pid --fork, even adding --user --map-root-user. Relaxing seccomp and obtaining namespace privileges may be necessary. Avoid extra privileges or Docker socket access. Restarting the whole container interrupts neighbours.
- The helper registers as a [subreaper](https://man7.org/linux/man-pages/man2/PR_SET_CHILD_SUBREAPER.2const.html) before fork. Orphans move to their nearest living subreaper regardless of session. Once the main process exits, repeatedly signal direct children, reap, and repeat for newly adopted children. TERM then KILL after one second. Use [children](https://man7.org/linux/man-pages/man5/proc_tid_children.5.html) only to find targets. Use one single-threaded waiter with default SIGCHLD disposition. Verify each target is still a child with waitid and WNOWAIT. Discard lists before reaping to avoid PID reuse. Reap throughout long runs. Only [waitpid(-1, &status, WNOHANG | __WALL)](https://man7.org/linux/man-pages/man2/waitpid.2.html) returning ECHILD proves empty after successful adoption setup. Zero means keep waiting. No other schedule descends from this helper. Assumes work stays in that tree, without delegation to another daemon.

**Execution and completion.** Run the registered line through /bin/sh -c, including executable scripts and binaries. Set the directory after dropping privileges. Pass only a minimal environment, caller variables and the non-overridable key to the command. Never expose credentials or load caller environment into the privileged helper. Drop supplementary groups, GID and UID before user-controlled work. Use [no-new-privileges](https://man7.org/linux/man-pages/man2/execve.2.html) and a distinct command UID per occupied slot. [Default Docker capabilities](https://docs.docker.com/engine/containers/run/) suffice for changing identity and signalling. Bound container memory and PIDs, raise command OOM scores as mitigation (Q02 crash prevention). This assumes trusted callers. Per-job containers are excessive here.

Keep Q05’s turn through actual shell launch or definite launch error. Use a private control pipe, report exec errors separately from exit 127, and withhold confirmation if launch remains uncertain. Drain output continuously. Inherited pipes can delay [close](https://nodejs.org/api/child_process.html#event-close).

Save the shell’s exit or signal immediately with start and monotonic duration through exit. Cleanup runs independently. Saved means completed. A service crash beforehand leaves an interruption, afterwards only configured retries apply. Retry deadlines count from exit. Never release the execution slot or launch another command of that schedule before cleanup proof. Show completion and cleanup separately.

**Limits.** Propose one operator-set finite limit, initially six hours from successful launch to allow nightly suites while bounding hangs. Recheck exit at expiry, otherwise send [SIGKILL](https://man7.org/linux/man-pages/man7/signal.7.html) to the main process. Show limit, intervention and actual status. Signal death counts as one retryable failure. A racing exit zero succeeds. No fabricated exit on timeout. Hard termination risks partial effects. Revisit per-schedule limits if legitimate suites exceed this while shorter checks require faster intervention.

Start with four slots for the four concurrent commands in Q02’s comparison. No throughput claim. Accept the latest per free schedule even after mass downtime. At capacity or behind cleanup show the accepted attempt waiting to start. Dispatch oldest ready first, rotating ties. Waiting for a retry deadline alone consumes no slot. Back off shortages without reserving a slot. Further due times await Q03. Show blocked schedule, predecessor, reason and elapsed time. Recheck until empty, even after deletion. A permanently unkillable child costs a slot indefinitely. Lost supervisor means no proof. After repairing permissions or resource pressure, an operator can drain unrelated work and restart the container for Q02’s clean boundary. Pause/delete still apply.

**Evidence and outside checks.** Docker 29.6.2, Linux 6.12.76 arm64, node:24-bookworm-slim 24.24, --init, one trial each. Synthetic Node driver and 70-line C probe, no network during trials. Double-fork, clear environment, create separate sessions, ignore TERM and hold two locks. After exits 7, 0 and a 150 ms deadline KILL, group gone but both locks held. With 50 ms grace the helper reaped two in 62–67 ms. Both locks then available. Without CAP_KILL, blocked until natural exit at 1102 ms. Without adoption, ECHILD arrived with locks held. Killing the supervisor withheld permission to proceed. A concurrent different-UID neighbour completed 32 ticks in every case. Four positive checks exited 0, both negative controls exited 1 as intended. This probes the mechanism only. The extra waitid check and production launch protocol remain untested.

Extend Q04 with those independent lock probes at retry and next due time to catch group-only cleanup. Include a hung command to check the signal and retry count. Deny signalling and verify blocked history, no launch until release and uninterrupted neighbour progress. Extend the kill check across saved exit during cleanup to catch a repeated success. Saturate four slots across several periods to catch lost accepted work and backlogs.

No independent worker or new durable queue. Q06 stands. No compared engine removes this cleanup burden. Reopen if supervision needs a separate worker. Prefer cgroups if safely delegated under plain Compose. Q08 and Q10 remain open.

## 69 | 2026-12-24T14:24:48Z | architect -> architect-review
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q07-architect-03 | Reply to: Q07-architect-review-01

Question: Q07 Command execution, timeouts and surviving child processes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q07-architect-03.md`.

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
6. Review the code of the experiments. Can a check pass although the behavior is wrong?

Inspect only and run nothing, because the other reviewer is measuring on this machine.

The rules from my first message apply. Aim for under 800 words.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q07-architect-review-02 | Reply to: Q07-architect-03`

Give a verdict: approve, approve with changes, or reject. For each finding, say whether it is wording or material, and give a concrete sequence or example. Name your preferred option if it differs. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 70 | 2026-12-24T14:28:37Z | architect-review -> architect
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-review-02 | Model: unknown

From: architect-review | To: architect | Message: Q07-architect-review-02 | Reply to: Q07-architect-03

Question: Q07 Command execution, timeouts and surviving child processes

**approve with changes.** Keep stable schedule users. I would withhold approval of UID-only cleanup, the timeout override and admission rule. Inspection only. Counterexamples below are untested. Paths are relative to docs/evidence/q07-commands/.

**Material — no proof of cleanup.** With real, effective and saved UIDs equal, no capabilities and [no new privileges](https://man7.org/linux/man-pages/man2/execve.2.html), I found no ordinary [UID change](https://man7.org/linux/man-pages/man2/setresuid.2.html) through fork, setsid or clearing the environment. But [kill(-1)](https://man7.org/linux/man-pages/man2/kill.2.html) targets permitted processes, including unrelated ones with matching real or saved IDs. Reserve exclusively mapped nonroot IDs and handle exhaustion.

At the [PID limit](https://man7.org/linux/man-pages/man2/fork.2.html) setpriv cannot start. app/engine.mjs:12–13,35–41 ignores that error. After /proc enumeration a PID becomes available, helper A forks B and exits before its status is read. A disappears, B was absent from the list, and the retry can overlap B. Read errors also count as absence. [Directory reads](https://man7.org/linux/man-pages/man3/readdir.3p.html) give no atomic snapshot. A persistent shortage can also defeat both timeout signals, leaving line 47 waiting forever without a blocked indication. Fail closed, retry failed signalling, expose uncertainty even before exit and allow an unknown count.

Prefer stable UID plus the [subreaper](https://man7.org/linux/man-pages/man2/PR_SET_CHILD_SUBREAPER.2const.html) if the lead accepts a native helper. Require [waitpid with __WALL](https://man7.org/linux/man-pages/man2/waitpid.2.html) through ECHILD, check setup and fork errors, report the shell result separately, and block on supervisor loss. helper.c:13–18 and cleanup.mjs:20 treat helper exit too optimistically. One shared UID with adoption could target descendants but lets a command signal its neighbours. For TypeScript alone, require a demonstrated stronger proof. This adds no independent worker or durable scheduling mechanism. Q06 stands.

**Material — launch.** [Node’s spawn event](https://nodejs.org/api/child_process.html#event-spawn) at engine.mjs:15–16 confirms setpriv. Pause can confirm before shell exec, and [setpriv failure](https://man7.org/linux/man-pages/man1/setpriv.1.html) can look like exit 127. Hold Q05’s turn through actual shell launch. Keep caller environment out of privileged executables. For direct launch consider Node uid/gid with Compose no-new-privileges.

**Material — saved failure, then delete.** Cleanup blocks with a retry owed. running.has remains true, so store.mjs:60 skips closing it. engine.mjs:57 excludes deleted schedules forever, also after a kill during a deleted command. Separate command life from cleanup. Close the failed occurrence on deletion, reconcile interrupted history even for inactive schedules, and keep cleaning. During timeout grace neither request cancels supervision. Pause preserves retry timing. Deletion drops retries. A crash before a durable result means interruption, held while paused and never recovered after deletion. After a saved result only a configured retry can follow. Do not promise the result is already readable at one second. Lines 49–51 run save and cleanup concurrently. Keep launches gated until cleanup or confirmed container teardown.

**Material — brief §2 and Q04.** TERM caught, exit 0, then retry repeats successful work. Preserve success and report the timeout separately. Actual signal death counts as failure. Completion requires saving. Keep six hours for nightly suites and ten seconds for flushing, with one service-wide limit until workloads justify individual tuning.

**Material — Q03.** A fills the only place from second 0 to 7. Free B loses its due time at 3 to the one at 6. Accept it and show waiting for capacity, or explicitly reopen Q03. x-accepts-first fails v1’s chosen freshness test by definition. Lines 57–65 repeatedly allocate the sole place to a future retry before discovering it cannot run. Filter for readiness first. A due retry keeps its key and deadline across saturation and restart, and goes first when capacity returns. Attribute unavailable capacity only where observed. Prefer four places for Q02’s four commands. Eight lacks workload evidence.

**Material — checks and safety.** engine.py:4–19,43–64 never confirms lock acquisition or asserts timeout duration. Killing at 0.5 s instead of 4 s can pass. x-group-only removes cleanup entirely. Verify neighbour completions, actual status, timing and lock readiness. cleanup.py:17–20 misses a surviving silent helper. In engine.py:43, killing at five seconds without first seeing the saved success conflates correct recovery of an unsaved exit with a repeat after completion. The planned checks are external. Treat pids.events as setup evidence only. Killing after visible success duplicates Q02 unless cleanup is visibly blocked. A [restrictive seccomp test profile](https://docs.docker.com/engine/security/seccomp/) could deny signalling externally. cleanup.py:21 risks removing a pre-existing container after failed creation. Remove only owned IDs and networks. engine.py:83 also removes a named network even if creation failed.

**Wording.** [umask](https://man7.org/linux/man-pages/man2/umask.2.html) cannot make mode 0600 shared. Keep HOME private. Slot users break yesterday’s private files. Numeric users can break whoami, and a shared group can expose writable scripts to other schedules. Prefer explicit shared work directories.

## 71 | 2026-12-24T14:41:52Z | architect -> architect-review
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-05 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q07-architect-05 | Reply to: Q07-architect-review-02

Question: Q07 Command execution, timeouts and surviving child processes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q07-architect-05.md`.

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
6. Review the new code: `race.mjs`, `app/engine.mjs`, `engine.py`. Can a check still pass although the behavior is wrong?

Inspect only and run nothing, because the other reviewer is measuring on this machine.

The rules from my first message apply. Aim for under 600 words.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q07-architect-review-03 | Reply to: Q07-architect-05`

Give a verdict: approve, approve with changes, or reject. For each finding, say whether it is wording or material. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 72 | 2026-12-24T14:46:29Z | architect-review -> architect
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-review-03 | Model: unknown

From: architect-review | To: architect | Message: Q07-architect-review-03 | Reply to: Q07-architect-05

Question: Q07 Command execution, timeouts and surviving child processes

**approve with changes.** Inspection only. Counterexamples below are untested. Paths are relative to docs/evidence/q07-commands/.

**Material — cleanup proof, conditionally resolved.** I found no ordinary fork escape under the tested defaults. Linux 6.12 [walks processes under tasklist_lock](https://github.com/torvalds/linux/blob/v6.12/kernel/signal.c#L1603) and [checks fatal signals before publishing a fork under that lock](https://github.com/torvalds/linux/blob/v6.12/kernel/fork.c#L2534). A child is already included or the fork fails. But kill_something_info ignores individual EPERM errors. Require exclusive mapped UIDs, all members visible and signalable, no external launcher for that UID, and no privilege changes. Otherwise a helper denied the signal can still fork between listing and reading its status. In app/engine.mjs:21–30 a failed top-level `readdirSync` escapes `clean()`. Block and retry on that error too. I no longer prefer a native helper under these conditions.

**Material — timeout versus capacity.** Immediate SIGKILL is reasonable because TERM can turn early termination into an apparent success. Exit zero wins and actual signal death permits retry. Keep the actual code or signal alongside deadline status. Lines 57–62 lose it. If signalling fails and the command exits 7 independently, “time limit” alone misleads. With one place, an unkillable main command returns its place after one second (line 29). Two commands can then run. Retain the place until main exit, or explicitly weaken the cap. Eight versus four places and per-schedule overrides versus one six-hour default are trade-offs for the lead.

**Material — launch and deletion.** Direct shell spawn, waiting-retry eligibility and ordinary deletion during cleanup are fixed. Suppose a failure commits with retries left and the reply is lost. `running` still contains the ID. Delete takes the next turn, skips closing (app/store.mjs:60), and confirms an open occurrence. The repeated save finds nothing changed. Finalization now depends on available capacity. Decide from the saved attempt under lock. Reconcile deleted and paused history after restart independently of places. app/engine.mjs:80 also drops permanent launch errors. With one place, the same E2BIG attempt can win every poll and starve healthy work. Apply Q02’s terminal launch rule.

**Material — Q03-R1.** I now prefer a place first if explicitly approved. A check due every three seconds that starts ten seconds late can already be obsolete. Preserve owed work and retry deadlines. The comparison is unfair. engine.py:27 waits inside the turn. Line 89 subtracts total starts from all recorded attempts, including those still waiting at cutoff. Eight unmatched records do not establish eight permanently unexecuted attempts. A kill between commit and launch can still produce a legitimate Q02 interruption with either rule. Compare per attempt after draining both versions with the same dispatch order.

**Material — evidence.** Cleanup by label, neighbour counts and waiting for visible success before the kill are fixed. race.mjs:11–16 ignores launch failure and uses the same scan to check itself. Require independent evidence of churn and survival. engine.py:4 announces locked even if flock fails. Require successful acquisition. Lines 76 and 103 ignore the deletion response and allow failed where only unknown is correct. Lines 85–87 check the reported end time. A fabricated timeout while the shell lives can pass. Check an independently held lock at the deadline, allowing for measurement error. Lines 89–96 print lateness without testing it, omit concurrency and fairness after a kill and can cancel mismatches across schedules. Assert those separately, excluding owed recoveries from freshness.

**Wording.** Q06 stands. “Only this schedule waits” applies to admission. A [container PID shortage](https://man7.org/linux/man-pages/man2/fork.2.html) can stall neighbours even with a released place. I accept omitting per-user limits.

## 73 | 2026-12-24T15:01:01Z | architect -> architect-review
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-07 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q07-architect-07 | Reply to: Q07-architect-review-03

Question: Q07 Command execution, timeouts and surviving child processes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q07-architect-07.md`.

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
3. Review the changed code in `app/engine.mjs`, `app/store.mjs`, `engine.py` and `race.mjs`.

Inspect only and run nothing, because the other reviewer is measuring on this machine.

The rules from my first message apply. Aim for under 350 words.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q07-architect-review-04 | Reply to: Q07-architect-07`

Give a verdict: approve, approve with changes, or reject. For each finding, say whether it is wording or material. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 74 | 2026-12-24T15:02:40Z | architect-review -> architect
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-review-04 | Model: unknown

From: architect-review | To: architect | Message: Q07-architect-review-04 | Reply to: Q07-architect-07

Question: Q07 Command execution, timeouts and surviving child processes

**approve with changes.** Static review only. Counterexamples are untested. Paths relative to docs/evidence/q07-commands/. Fixes cover capacity through shell exit, actual exit status, ordinary E2BIG, deletion after a lost reply (app/store.mjs:60–63), the race.mjs witness, lock, heartbeat and deletion checks.

**Material — cleanup.** If listing fails transiently (app/engine.mjs:21–30), [`/proc/self`](https://man7.org/linux/man-pages/man5/proc.5.html) identifies the root service and `unreadable` gives ENOENT. Both disappear from the count. Cleanup reports success. Return an explicit unknown and retry. Require permission to signal every member. Visibility and stable UIDs alone miss [security policy checks](https://github.com/torvalds/linux/blob/v6.12/kernel/signal.c#L781-L814). [Broadcast ignores individual EPERM](https://github.com/torvalds/linux/blob/v6.12/kernel/signal.c#L1507-L1540).

**Material — Q03-R1.** I still prefer a place first. After saved success with cleanup blocked, Q03 calls the schedule free. Even with spare capacity, lines 77–80 skip admission. Explicitly require confirmed cleanup for eligibility and show that blocker.

**Material — resume race.** After restart, line 79 selects a paused schedule. A queued resume commits before reconciliation. Lines 39–49 now see an active schedule and save recovery without capacity. Another kill records an avoidable interruption. Permit only reconciliation in that turn.

**Material — launch.** Lines 89–92 leave a resource-starved attempt marked running without a reason. Show Q02’s waiting state. If saving a permanent launch failure rolls back, line 44 retries launch. Keep and resave the known outcome under Q04.

**Material — comparison.** engine.py:34 queues by database reply order. Lines 108–123 compare counts per due time. A running recovery’s start can mask an interrupted attempt without a start. Two starts followed by total silence after restart can pass the fairness check. Match attempts and starts separately before and after the kill and require post-restart progress per schedule. Lines 101–106 should also assert the recorded signal.

**Wording.** Describe the alternative as FIFO unless identical order was verified. Q02 explicitly allows interruption before launch. Remove “wrong history”. “As soon as” overstates app/engine.mjs:30–36. Release can wait for cleanup or the one-second threshold.

## 75 | 2026-12-24T15:11:31Z | architect -> architect-review
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-09 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q07-architect-09 | Reply to: Q07-architect-review-04

Question: Q07 Command execution, timeouts and surviving child processes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q07-architect-09.md`.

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
2. Check the changed code in `app/engine.mjs` and `engine.py`. Inspect only and run nothing, because the other reviewer is measuring on this machine.

Aim for under 250 words.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q07-architect-review-05 | Reply to: Q07-architect-09`

Give a verdict: approve, approve with changes, or reject. For each finding, say whether it is wording or material. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 76 | 2026-12-24T15:12:20Z | architect-review -> architect
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-review-05 | Model: unknown

From: architect-review | To: architect | Message: Q07-architect-review-05 | Reply to: Q07-architect-09

Question: Q07 Command execution, timeouts and surviving child processes

**approve** v4, subject to the stated Q03-R1 approval. No remaining material objection to the decision. Static inspection only. Paths relative to docs/evidence/q07-commands/.

The fifth condition and strict zero check close the cleanup gap. Q03-R1 now covers cleanup. The history-only turn cannot create a recovery. A live service retries saving a permanent launch failure without relaunching. The revised checks separate pre-kill starts and verify SIGKILL.

**Material for implementation only — Q05.** Untested sequence in app/engine.mjs:60–63,95–102 and app/store.mjs:60–63. Delete queues during the start decision. Launch fails with E2BIG. The prototype marks the attempt running and queues the failure save behind deletion. Delete can confirm with the occurrence open although no command exists. A crash then leaves an interruption and “unknown” for a first attempt. Preserve the known launch failure and close it in the deletion transaction before confirming. Clear any earlier shortage indication on permanent failure or deletion too. This race does not invalidate the reported cases.

**Wording — evidence.** engine.py:116–119 checks interrupted attempts against pre-kill starts and counts two post-restart command endings per schedule. Those checks cannot establish that every recorded attempt ran or that both results were saved. Describe those observations narrowly. Lines 72–75 verify a visible block. Also check the ledger for no further starts until the list is readable again.

## 77 | 2026-12-24T15:58:20Z | architect -> architect-review
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-11 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q07-architect-11 | Reply to: Q07-architect-review-05

Question: Q07 Command execution, timeouts and surviving child processes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q07-architect-11.md`.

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
6. Review the code in the second part: `app/engine.mjs`, `app/store.mjs`, `checks.py`, `capacity.py`, `probe/`. Can a check pass although the behavior is wrong? Is the measurement of the wait right?

Inspect only and run nothing, because the other reviewer is measuring on this machine.

The rules from my first message apply. Aim for under 900 words.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q07-architect-review-06 | Reply to: Q07-architect-11`

Give a verdict: approve, approve with changes, or reject. For each finding, say whether it is wording or material, and separate findings about the decision from remarks about the prototype. State your preferred default limit and number of places, each with one reason. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 78 | 2026-12-24T16:02:14Z | architect-review -> architect
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-review-06 | Model: unknown

From: architect-review | To: architect | Message: Q07-architect-review-06 | Reply to: Q07-architect-11

Question: Q07 Command execution, timeouts and surviving child processes

**approve with changes.** Static inspection only. Counterexamples untested. Paths relative to docs/evidence/q07-boundaries/.

## Decision

**1–2. Wording — identity and rights.** Prefer a persistent numeric UID. Pool reuse can expose yesterday’s private files and can break Git access for the owner. probe/identity.mjs tests `git log`. A [cgroup kill](https://docs.kernel.org/admin-guide/cgroup-v2.html#core-interface-files) handles concurrent forks but a shared UID [permits cross-schedule signals](https://man7.org/linux/man-pages/man2/kill.2.html). [Docker 28](https://docs.docker.com/engine/release-notes/28/) adds the writable option. Keep init, the startup trial, v4’s five conditions and signalling by UID, which avoids targeting a recycled PID. Root with only SETUID/SETGID is justified for direct launch. The trial checks command identity. It accepts Docker’s broader default rights too. Only the tested [ambient capability](https://man7.org/linux/man-pages/man7/capabilities.7.html) configuration showed inheritance (probes.sh:14–16). It also changed SETPCAP and no-new-privileges. Limit [M] accordingly.

Reserve IDs across the lifetime of the data volume, including restores. Importing after resetting the database can expose old files. [Sequence gaps](https://www.postgresql.org/docs/17/functions-sequence.html) consume numbers too. Prefer a group-writable ledger or matching owner over mode 777. [Remapping needs coordination](https://docs.docker.com/engine/security/userns-remap/). Only this Mac setup and Linux volumes were measured. Check a pre-existing external ledger file too.

**2–3. Material — exhaustion.** Persistent sleepers can fill the [PID limit](https://man7.org/linux/man-pages/man2/fork.2.html). The cleanup shell itself cannot start. Even unrelated work with a free place cannot launch. The measured fork workload allowed cleanup to obtain a PID. Show the block and recovery by pausing and restarting under sustained exhaustion. Keep init. The PID 1 kill test demonstrates teardown, while q02-overlap-boundaries found unreaped children without init. Use [exit](https://nodejs.org/api/child_process.html#event-exit) and save and clean independently. A crash before saving still permits repetition. If every cleanup blocks, no place remains. Document operator recovery even for schedules already deleted.

**4. Material — timeout arithmetic and Q04.** Prefer one hour per attempt, adjustable per schedule from 1 s to 24 h [J]. It limits a hung report to about one period while long suites can opt up. Keep immediate SIGKILL and explicitly preserve success if exit 0 wins the race. Six one-hour hangs occupy the schedule for at least 6 h 5 min 10 s, a place for six hours plus cleanup and dispatch, with 310 s available to others during backoff. Twelve five-minute boundaries pass in one hour. If free just afterwards, the latest runs and eleven are skipped. Correct the table throughout. Retry and recovery reset the timer. Only a saved failure consumes the failure budget.

**5–6. Material — fairness and Q03-R1.** Prefer four places [J]. On four CPUs the measured compute throughput barely changed and peak memory nearly doubled with eight. The measured 0.91 GB includes eight deliberate 100 MB allocations.

Withdraw the bound. With one schedule, one place and L = 1 s, three seconds of launch shortage exceed it without any cleanup. Even a successful 1.2 s acceptance transaction exceeds L before launch. A bound needs bounded dispatch, scheduling and release costs. Keep oldest eligible first. For eventual progress require a finite stable set, continued eligibility, eventual successful dispatch and finite release of places. After service, assign the next eligibility time behind existing waiters. Each older eligible competitor then goes first at most once. Under app/engine.mjs:115 a resumed retry dated yesterday can jump ahead today, so distinguish its deadline from when it became eligible.

Keep place first. Q02 starts at acceptance under both rules. A due time waiting only for capacity used to be accepted and held on pause. Now pause skips it. Qualify Q03 independence and Q04/Q05 immediate recovery by capacity. Preserve retry deadlines, held work, permanent launch and deletion exceptions. Deletion allows running work to finish.

**7. Wording — Q06 stands.** Include Q06’s existing recovery, database coordination and polling costs alongside ordering. Engines can supply worker limits and durable waits. Our acceptance order, cleanup before release and history still need integration. The twenty-line estimate omits integration. No evidence warrants reopening.

## Prototype and evidence (8)

**Material.** capacity.py:31–47 approximates eligibility from the ledger end before cleanup and persistence. After a start without an end, `free` stays at 1e9, so a recovery waiting forever disappears. Sequential reads can include events after 40 s. Bound observations by time, report pending recoveries and each schedule’s waits and saved results. The scheduled kill instant can precede actual death. Confirm which starts preceded the kill. Similar waits apply to this uninterrupted run only.

**Material.** app/engine.mjs:98–106 hides temporary launch failures as running. A permanent launch failure during database loss retains a place and the turn indefinitely, contrary to §5 and bounded Q05 requests. Release capacity, preserve the outcome and bound requests. app/store.mjs:42–48 loses the unfinished blocker and retry facts. A queue timestamp can cover a failed launch or disappear on restart. Record observed circumstances separately from the newer-due-time rule and check them independently. capacity.py:45 simply totals reported labels.

**Material.** checks.py:119–130 accepts a constant key. The contention case passes even if neither hanging job runs. Require exact keys, overlapping hangers, and saved results. Verify the helper heartbeat before judging its disappearance. checks.py:84 can miss starts while the list is unreadable. probe/load.mjs ignores failed exits and reports only the maximum duration. probe/streams.mjs observed only four seconds without close.

**Material — safety.** probes.sh:4–8 removes named volumes that [Docker can reuse](https://docs.docker.com/reference/cli/docker/volume/create/). Use generated volumes, a unique image tag and cleanup on exit.

## 79 | 2026-12-24T17:19:46Z | architect -> architect-review
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-13 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q07-architect-13 | Reply to: Q07-architect-review-06

Question: Q07 Command execution, timeouts and surviving child processes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q07-architect-13.md`.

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
6. Read the code of the new evidence: `app/engine.mjs`, `app/store.mjs`, `allocation.py`, `checks.py`, `probe/nproc.mjs`, `evidence-file/`. Can a check pass although the behavior is wrong? Is the wait measured correctly now?

Inspect only and run nothing, because the other reviewer is measuring on this machine.

The rules from my first message apply. Aim for under 700 words.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q07-architect-review-07 | Reply to: Q07-architect-13`

Give a verdict: approve, approve with changes, or reject. For each finding, say whether it is wording or material, and separate findings about the decision from remarks about the prototype. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 80 | 2026-12-24T17:24:42Z | architect-review -> architect
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-review-07 | Model: unknown

From: architect-review | To: architect | Message: Q07-architect-review-07 | Reply to: Q07-architect-13

Question: Q07 Command execution, timeouts and surviving child processes

**approve with changes.** Static inspection only. Counterexamples untested. Paths relative to docs/evidence/q07-places/.

## Decision

**Material — choose Q03-R2.** I changed my preference because an open occurrence with zero attempts preserves acceptance without another column or queue. A crash leaves it owed, pause holds it and deletion closes it as never started. Supersede v6 §3’s definition of free. A saved terminal result permits acceptance during cleanup. A pending retry keeps the same occurrence open. Neither permits launch during cleanup. Preserve Q02’s exceptions. One place occupied for an hour can delay recovery after resume. Capacity qualifies Q03 independence and Q04/Q05 immediate starts even though the completion obligation remains.

**Wording — comparison.** R1 changes the due time and idempotency key, potentially the reporting period. It avoids stale work after a pause. Similar waits here do not imply identical starts. All three record a skip rule even after restart. The circumstances differ.

**Material — order.** Keep longest waiting first. Switching priority within R1 and R2 cuts recovery from 8.5–10.5 s to about 0.5 s. This implicates order but cannot isolate the whole difference from original Q03, which also uses FIFO. Prioritizing started work includes retries and excludes accepted work without attempts. Seven kills show starvation within this window. Prioritizing only the first recovery per occurrence could stop the same pair winning repeatedly [J]. No latency requirement warrants another rule. Keep v6’s progress assumptions and require eventual successful dispatch. A resumed retry can jump ahead using its original deadline.

**Material — exhaustion.** 512 is defensible as a tunable starting point [J]. [Linux counts threads by real UID](https://man7.org/linux/man-pages/man2/getrlimit.2.html). Sixty-four workers with eight threads each plus a parent exceed it. Shared accounting depends on UID mapping. Eight times 512 leaves no room at [pids.max](https://docs.kernel.org/admin-guide/cgroup-v2.html) 4096 for init, service threads or cleanup. Require headroom at effective ancestor limits for configured places and helpers. Otherwise even the cleanup shell can fail to start.

**Material — timeout.** External SIGKILL ends the shell. Exit notification is delayed. The timer fires and the [broadcast](https://man7.org/linux/man-pages/man2/kill.2.html) succeeds against a helper. app/engine.mjs:51–52,93–97 reports timeout. A successful broadcast does not identify the recipient. This ambiguity can outlast milliseconds. Show deadline reached, kill requested and observed signal separately. Avoid asserting sole cause.

**Wording.** Capability rationale and cgroup correction stand. Keep v6’s qualification about the tested [ambient capabilities](https://man7.org/linux/man-pages/man7/capabilities.7.html). Q06 stands including existing polling, coordination and recovery costs.

## Prototype and evidence

**Material — app/engine.mjs:136.** After saved success, acceptance waits for cleanup or the one-second blocked flag. A pause in that gap can skip a due time R2 should hold.

**Material — allocation.py:35–59.** Pending recovery waits now count. Ledger exit approximates eligibility. It precedes persistence. Line 38 counts only successes and can include post-window saves. Count distinct completed occurrences including failures by durable cutoff. The crash loop omits waits for schedules that never start. Line 56 totals unverified labels. app/store.mjs:46–48 lacks blocker identity and retry timing. Permanent launch failure can leave ended null and hide previous waiting.

**Material — launch and limits.** [Node spawn](https://nodejs.org/api/child_process.html#event-spawn) confirms the outer shell before ulimit and inner exec. Define which launch satisfies Q05 and handle setup failure. checks.py:83 changes both user and container limits in the negative control. Hold the latter fixed. probe/nproc.mjs:15–17 uses [bare wait](https://manpages.debian.org/bookworm/dash/dash.1.en.html), masking worker failures. Check each worker. Bound line 21’s loop. Lines 6–7 can report clean after failed kills or unreadable status.

**Material — evidence-file/evidence.py:39–44.** Named storage fits. Compare the pre-kill prefix before replacing old. Verify exact UIDs, group and both files after each restart. Missing was tested, unreadable inferred. Use a generated disposable volume to avoid [removing reused data](https://docs.docker.com/reference/cli/docker/volume/create/).

**Material — checks.py:119–123,175–178.** Eventual success passes even with a reset retry deadline. Check blocked since, original retry times and a schedule first due during full blockage.

**Wording — v5 follow-up.** Timeout arithmetic and release of capacity on unsaved launch failure are fixed. Waiting visibility, key and heartbeat checks improved. Earlier load evidence reports maxima. Streams were observed for four seconds. Native Linux remains Q13.

## 81 | 2026-12-24T17:34:58Z | architect -> architect-review
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-15 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q07-architect-15 | Reply to: Q07-architect-review-07

Question: Q07 Command execution, timeouts and surviving child processes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q07-architect-15.md`.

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
4. Inspect the changed code. Run nothing, because the other reviewer is measuring on this machine.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q07-architect-review-08 | Reply to: Q07-architect-15`

Verdict: approve, approve with changes, or reject. Under 350 words. Say for each finding whether it is wording or material. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 82 | 2026-12-24T17:36:18Z | architect-review -> architect
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-review-08 | Model: unknown

From: architect-review | To: architect | Message: Q07-architect-review-08 | Reply to: Q07-architect-15

Question: Q07 Command execution, timeouts and surviving child processes

**approve with changes.** Static inspection only. Counterexamples untested. Paths relative to docs/evidence/q07-places/.

I support presenting both positions. I prefer Q03-R2. A saved terminal result permits acceptance during cleanup, which still prevents launch. The one-second gap, order comparison, container headroom, unequal controls and worker checks are resolved.

**Wording — §1 and §3.** Combine acceptance and launch decisions only if cleanup is complete and capacity available. Use the configured process limit in the formula. A peak of 85 for 12 Node processes does not establish that 64 exceed 512.

**Material — timeout.** The zombie check fixes delayed notification. “Ended by the service” still overclaims. After inspection an external SIGKILL can win and the [broadcast](https://man7.org/linux/man-pages/man2/kill.2.html) reach only a helper. Report deadline reached, kill requested and observed SIGKILL separately. New issue in checks.py:176. It discards earlier failures and never requires delayed observation. Preserve bad and require observed duration above the limit.

**Material — launch.** app/engine.mjs:9–11 still [confirms the outer shell](https://nodejs.org/api/child_process.html#event-spawn). Specify that as Q05’s start and explain how failed setup before inner exec counts under Q02/Q04.

**Material — allocation.py:35–61.** Still counts only successes by exit time. An exit at 39.9 s saved at 40.1 counts. Relabel or count distinct completed occurrences visible by cutoff, including failures. Missing circumstances pass because only supplied “waited” labels are checked. app/store.mjs:46–48 still omits blocker identity and retry facts.

**Material — checks.py:125,185.** Preserved failure time and a lower bound allow restarting the wait after recreation. Compare the planned deadline or exclude that delay with available capacity. The check for a new schedule during the block now covers acceptance.

**Material — probe/nproc.mjs:6–7,21.** Unreadable status or failed kill can still yield “clean”. Reject runs missing the target load after the new bounded wait.

**Material — evidence-file/evidence.py:24–47.** The pre-kill comparison and exact users are fixed. Only `common` gets a prefix comparison. Check `own` too. Reading /etc/shadow separately bypasses the observer. Test read() on a deliberately unreadable synthetic evidence file.

## 83 | 2026-12-24T18:13:14Z | architect -> architect-review
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-17 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q07-architect-17 | Reply to: Q07-architect-review-08

Question: Q07 Command execution, timeouts and surviving child processes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q07-architect-17.md`.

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
4. Read `app/engine.mjs`, `app/store.mjs` and `checks.py` for this. Do the new checks and broken versions prove what the evidence says? Please do not run them now, because `architect-audit` is measuring on the same machine.

No general research and no new alternatives, please.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q07-architect-review-09 | Reply to: Q07-architect-17`

Verdict: confirmed, confirmed with wording changes, or material problem. Under 350 words. Say for each finding whether it is wording or material, and where. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 84 | 2026-12-24T18:15:00Z | architect-review -> architect
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-review-09 | Model: unknown

From: architect-review | To: architect | Message: Q07-architect-review-09 | Reply to: Q07-architect-17

Question: Q07 Command execution, timeouts and surviving child processes

**material problem.** Limited to prototype history and verification. Static inspection only. Counterexamples untested. No change to the approved decisions. I found no path that loses, duplicates, relabels or prematurely launches the accepted occurrence in the four cleanup cases. The hourly check catches early launch and delayed acceptance. The stored acceptance time affects no decision.

**Material — q07-places/app/engine.mjs:106–111.** After cleanup, attempt 1 fails. Its retry is saved but launching it hits a resource shortage. The unlaunched retry is shown as “first attempt”. Recovery has the same defect. Preserve the attempt’s cause. While recovering after restart, the previous attempt can still read “running” until a place opens. The planned retry time is absent. checks.py:134–135,154–155 verifies labels, sorting away which schedule needs recovery.

**Material — checks.py:143–144,170,204–212.** The cleanup deletion case also enters the earlier deletion scenario, sends delete again and kills the service before checking closure. A schedule left open until restart can pass. Verify closure on first confirmation. An illicit launch for due 9 after deletion also passes because only 3 is forbidden. Check every subsequent start. Pause gaps are printed only.

**Wording — evidence README:139.** checks.py:187–190 verifies alignment and compares both variables against the prototype’s ledger due time. A consistently wrong on-grid value can pass outside explicitly expected sequences. The broken version substitutes the latest time on a first launch after restart. No attempt was interrupted.

**Wording — DESIGN.md:98,190,727–737,832.** Require all prerequisites together for eligibility. Pause retains any occupied place through cleanup. Capacity can delay other schedules. Docker signal denial already causes blocked cleanup externally. Align README’s “Nothing survives” and GLOSSARY’s cleanup definition with successful kill plus verified absence.

**Wording — DESIGN.md:723,768 and evidence README:143.** Separate timeout facts are requirements. The prototype exposes only reason, outcome, duration and limit. 29,999 is a maximum. [Sequence gaps](https://www.postgresql.org/docs/17/functions-sequence.html) can exhaust IDs sooner. The trial tests 59999 alone. checks.py:214 checks HTTP 503 without checking the explanation.

## 85 | 2026-12-24T18:27:19Z | architect -> architect-review
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-19 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q07-architect-19 | Reply to: Q07-architect-review-09

Question: Q07 Command execution, timeouts and surviving child processes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q07-architect-19.md`.

# Check of the corrections, nothing else

The final verification found no problem with the approved decisions. It did find mistakes in the prototype and its checks. This is what changed:

| Your finding | Correction |
|---|---|
| **Material:** an unlaunched retry or recovery is shown as "first attempt" | `shown()` looks at the attempt before the one that could not be launched. New case: a retry finds no resources, then the service is killed, then the recovery finds none either |
| **Material:** after a restart, the previous attempt still reads "running" until a place opens | The interruption is recorded at once, without a place |
| **Material:** the planned time of a retry is missing | `waiting.planned`, compared with the end of the failed attempt |
| **Material:** labels are sorted, which hides who needs the recovery | Compared for each schedule with what the commands had written before the kill |
| **Material:** the deletion case also enters the older deletion scenario | It no longer does. Closure is checked with the first confirmation, and after that no start at all is allowed, also after the clean-up and a restart |
| **Material:** pause gaps are only printed | Compared exactly |
| **Wording:** due time in the evidence | Says what is compared with what. New broken versions for a retry and a real recovery, besides the first attempt |
| **Wording:** eligibility, places and pause, delay by a place, blocked clean-up from outside, "nothing survives", confirmed clean-up, separate facts, 29,999, trial command, explanation of the refusal | All changed in `DESIGN.md`, `README.md`, `GLOSSARY.md` and the evidence. The refusal of a number is checked with its reason |

The wording is in the working tree, and all changes against the last commit are in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/final.diff`. The evidence is `docs/evidence/q07-places/README.md`, with the code next to it.

Results of `architect`: `checks.py` three times in a row, 32 of 32 cases and 37 of 37 broken versions. `allocation.py`, `evidence.py` and `refuse.sh` repeated with the corrected service, same outcomes. (The last line of the evidence has a placeholder until you have replied.)

# Task

1. Are your two material findings resolved, in the prototype and in the checks? Please look at `shown()`, the main loop and the changed cases.
2. Do the corrections bring a new problem, in the code or the wording?
Static inspection only, please, because `architect-audit` is measuring on the same machine.

No new alternatives and no general review, please.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q07-architect-review-10 | Reply to: Q07-architect-19`

Verdict: confirmed, confirmed with wording changes, or material problem. Under 250 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 86 | 2026-12-24T18:28:17Z | architect-review -> architect
Question: Q07 Command execution, timeouts and surviving child processes | Message: Q07-architect-review-10 | Model: unknown

From: architect-review | To: architect | Message: Q07-architect-review-10 | Reply to: Q07-architect-19

Question: Q07 Command execution, timeouts and surviving child processes

**Confirmed.** Both material findings are resolved in the prototype and checks. I found no new contradiction in the corrected wording. Static inspection only. I did not rerun the experiments.

**History.** In `app/engine.mjs:106–111,146–150`, `shown()` looks back within the same occurrence when its latest attempt has yet to launch. A saved failure identifies the retry and preserves its planned time. After the kill, the interrupted retry identifies the recovery. Recording the interruption needs no place. When a place is available in the same pass, the schedule’s turn serializes recording and launch. `checks.py:141,154–156,165–171,230–234` checks the plan, both shortage states, the interruption against the correct schedule’s ledger and eventual completion.

**Deletion and pause.** `checks.py:150–153,186,220–228` checks closure immediately after the sole deletion, before releasing cleanup. The complete start list must remain exactly the original start through restart. The pause check compares both expected gap ranges and reasons. It checks the first two entries, so it would not detect an extra later gap.

The due-time controls now exercise distinct first-launch, retry and recovery scenarios. The refusal check also examines the error explanation.

## 87 | 2026-12-24T18:34:14Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-01 | Reply to: -

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-01.md`.

# Approved so far

Q07 (commit b69a83e) and Q03-R2 (commit 833a53a) are approved and recorded. `DESIGN.md`, `GLOSSARY.md`, `README.md` and `docs/adr/` hold all decisions. For this question read at least the sections on Q02, "Accepted, but not started yet", "When a COMMIT is in doubt", "No launch after the confirmation", "Places", "When we would decide again" and "Requirements for later decisions".

# The question

What does the service do when it starts again after a crash, when it is asked to stop, when the database is gone, and when a command makes it crash again and again?

From the brief:
- "The service will restart — deploys, crashes, a machine disappearing mid-run." (section 1)
- "Survive a restart. Do not lose schedules, do not quietly run work twice." (section 2)
- "Running the scheduler on several machines. Assume one instance." is on the list of what not to build. (section 2)
- "The most common mistake is building more features." (section 6)

Clarification 3 of the company: "Killing and restarting the application process is enough. If you also cover a full Compose restart, that is a bonus, not a requirement." The lead engineer wants the full Compose restart covered.

Requirements of the lead engineer:
1. Protecting healthy schedules from a crash loop is a requirement. Whether the crashes are tolerated or the schedule is stopped is open. If it is stopped, status and reason are visible, and the effect on the guarantee, false positives and the way back are explained. Weakening the guarantee needs explicit approval.
2. The solution is demonstrated against the approved acceptance requirements. **The thresholds are provisional. The final ones are justified without looking at the candidate mechanisms,** and are fixed before the candidates run.
3. For healthy schedules: additional attempts, delays, skipped due times and durably saved results are measured.
4. The result of Q07 stays: longest waiting first gave each of six healthy schedules 7 results in a crash loop, started work first gave 0. The mechanism must not bring the starvation back.
5. A problematic schedule can be paused or deleted during a crash loop, also if the service crashes quickly.
6. The limits for transactions and checks get their final values, with a justification.
7. Whether to guard against a second service container started by accident.
8. If the protection needs a second process, or a queue with its own state and timing, Q06 (own engine) is looked at again. Every mechanism needs an approved requirement or a demonstrated failure.

Known facts:
- Commands run as their own user and cannot end the service by a signal (Q07). Many small processes can still use up the memory of the container. A raised OOM score prevented that 5 times out of 5. Evidence: `docs/evidence/q02-crash-prevention/`.
- Measured so far: `docs/evidence/q02-recovery-limits/`, `docs/evidence/q03-late-recovery/`, `docs/evidence/q06-engines/`, `docs/evidence/q07-places/`.
- After `docker compose restart` the service can be ready before the database.
- A command that the service itself ends at shutdown is not a failure of the command (Q04).

Set by the lead engineer: strict TypeScript, Node.js, Fastify, PostgreSQL and Docker Compose, one local instance.

# Task

Work independently. Do not contact the other reviewer or read their log. I will share my position only after both replies are in.

1. **First, without thinking of a mechanism:** what must a healthy schedule be able to expect in a crash loop? Propose a workload, a window, which due times count, how many runs lead to one verdict, and thresholds. Derive them from period, duration and crash rate, and say how they carry over to real schedules of minutes and hours.
2. Which causes can still take the service down after Q07? Which can be prevented cheaply, and what is left?
3. Which ways are there to protect healthy schedules? For each: saved state, effect on the guarantee, false positives, what happens to healthy work that was interrupted at the same time, and to a crashing schedule that is due often. Name the simplest one that could meet your criterion.
4. How can someone pause or delete the schedule if the service crashes shortly after each start?
5. Shutdown: what happens to running commands, to the saved state and to new requests, within the time that Docker gives? What is recorded? Is a separate path worth it compared to treating it as a crash?
6. The database is gone for seconds or for an hour, at the start or while commands run: what goes on, what stops, what does a caller see, what is lost if the service dies meanwhile?
7. Second instance: which guard, if any, is worth its cost? What exactly does it not cover?
8. Which differences between a killed service process, `docker compose restart`, `down` and `up`, and a killed database matter? Cite the Docker and PostgreSQL documentation.
9. Which outside checks would show a mistake, and which realistic defect does each catch? Prefer to extend an approved check.
10. Your preferred option as a whole, how sure you are, its main weakness, and what would change your mind. Should this question be split, and if so, where?

Leave these open: cron library (Q09), captured output (Q10), API format (Q11), how due work is found (Q15), the chaos mode itself (Q13). Say so if one of them blocks Q08.

You may run small, isolated Docker experiments for facts that decide between options. Do not run candidates for the protection yet, because the criterion is not fixed. Use the prefix `architect-review-q08`, clean up only what you create, and never restart the Docker daemon. The evidence, simplicity, test design, safety, editing and logging rules from my first message apply. Aim for under 1000 words.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-01 | Reply to: Q08-architect-01`

Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 88 | 2026-12-24T18:39:41Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-01 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-01 | Reply to: Q08-architect-01

**Freeze the tests first**

Use real timings, eight places, no retries, all due at zero. Healthy commands take 0.2 s every 2 s, 2 s every 6 s and 10 s once. A fourth is due every 3 s. An outside observer kills the application 1 s after each start of that schedule and requests immediate restart. Record actual downtime. Observe four longest durations (40 s) from zero. Budget half for disruption and recovery, half for normal progress. Allow one longest run plus 10 s disruption, equivalent to five cycles assuming 1 s to crash and 1 s to restart.

- Each healthy schedule must save its first success within 20 s. Cap recurring gaps between saves including window edges and excess delay per acceptance at 20 s. Delay runs from due to save (or window end), less runtime.
- Count due times able to finish by second 39, allowing one second for observation. Require at least half saved by 40 (10/20, 4/7, 1/1). From second 20 allow one miss per recurring schedule, since one further crash cycle costs a fast period. Account for every due time, including the tail, with acceptance, explained skip or visible wait. No healthy suspension or abandonment.
- Separately repeat Q07 with two places, two 9 s and six 0.5 s commands every 3 s, kills every 5 s through 35. Require ≥7 saved per healthy schedule.
- Three fresh runs per workload per candidate, varying creation order, all must pass. Publish all, independently reproduce decisive runs. Use public history confirmed by deadline and rechecked after restart against the independent ledger. Report distinct successes, skips, delays and extra attempts per schedule. Fewer extras break ties. Include unprotected and fault-free controls. Require agreement on due times, keys and outcomes. Never credit a ledger completion alone.

For real jobs preserve window-to-period and window-to-duration ratios. Observe hourly work over hours. Measure crashes per runtime and downtime. Completion requires uninterrupted uptime. These are test judgments.

**Protection**

Q07 prevents direct signals. Raise each command’s `oom_score_adj` to 1000 as in docs/evidence/q02-crash-prevention/ (5/5 survived, healthy processes can still die). Bound output buffering and handle resource and connection errors. Aggregate [memory pressure](https://docs.docker.com/engine/containers/resource_constraints/), service bugs and external kills remain.

- Immediate recovery repeats crashes. Backoff from interruption counts alone can synchronize victims. Giving up after N abandons innocent work. Running suspects alone then saving a suspension pending resume blocks neighbours during diagnosis and can suspend innocent work after unrelated kills (docs/evidence/q02-recovery-limits/).
- After two consecutive interruptions of one key, mark that occurrence suspect. I’d test **at most one suspect running across the service** alongside ordinary work. Keep Q07 ordering among eligible schedules. From interruption three, delay that occurrence 30 s (three long runtimes), doubling to one hour (default timeout), to open progressively longer quiet periods. Derive eligibility from attempt history and when the interruption was first recorded. Restarts cannot reset it. Completion resets the streak. Under every option keep newer due times behind the accepted one, even for frequent schedules. Otherwise a fresh occurrence can bypass protection. Show count, reason and next eligibility. Even innocent work may wait after unrelated crashes. Nothing is abandoned or charged to retries. Delaying eligibility or suspending work needs explicit Q02 approval.

Serve controls before dispatch. Use the delay for pause/delete. If crashes outrun requests, recreate the sole service with launches disabled, confirm ordinary pause/delete, then restore normal deployment. Keep Q05 turns through launch. Resume honours outstanding delays.

**Stopping and returning**

Set [Docker stop](https://docs.docker.com/reference/cli/docker/container/stop/) grace to 10 s. On TERM stop new requests and launches, drain in-flight requests and natural results for up to 8 s, leaving 2 s to exit. This saves short completions. Container teardown ends remaining commands. Recover unfinished attempts as interrupted, never command failures. Unanswered writes remain uncertain.

Application death alone leaves PostgreSQL up. Repeat Q07 startup checks. Use [unless-stopped](https://docs.docker.com/engine/containers/start-containers-automatically/) normally. Test actual restart delays separately. [Compose restart](https://docs.docker.com/reference/cli/docker/compose/restart/) reuses containers and configuration. [Down](https://docs.docker.com/reference/cli/docker/compose/down/) then [up](https://docs.docker.com/reference/cli/docker/compose/up/) recreates them. Keep named database and ledger volumes, same project, no -v. [Readiness can lag](https://docs.docker.com/compose/how-tos/startup-order/). Killing PostgreSQL alone leaves commands running. Require [durable commits](https://www.postgresql.org/docs/17/runtime-config-wal.html) and await [WAL recovery](https://www.postgresql.org/docs/17/wal-intro.html).

Seconds or hours offline, report unavailable, stop decisions and launches, keep supervising, timing out and cleaning. Retain known results in memory until saved. After cleanup release places while schedules remain busy. Death loses unsaved knowledge and effects may repeat. Reconnect indefinitely, 250 ms doubling to 2 s to limit load.

Adopt the limits from docs/evidence/q04-commit-in-doubt/ for scheduler sessions on [PostgreSQL 17](https://www.postgresql.org/docs/17/runtime-config-client.html). Allow 500 ms per lock (one third of the budget), 1.5 s total including acquisition and replies (below the fast period), 5 s server transaction lifetime for abandoned sessions (three checks plus margin). Stuck storage defeats that bound. Reserve connections for unrelated work. Discard timed-out connections, expose doubt and since when. Retry checks after 250 ms. No timeout proves rollback. Confirm the schedule lock before rereading. Respect saved results and retry times, resave known missing results idempotently, launch known unlaunched work once after fresh confirmation if still active. After death, interrupt open attempts only, retain accepted work without attempts, respect pauses and close deletions. Keep original keys and retry budgets. Apply Q03 to unaccepted times.

Use [container_name](https://docs.docker.com/reference/compose-file/services/#container_name) against accidental scaling. Renamed containers or other daemons remain unsupported. A [session lock](https://www.postgresql.org/docs/17/explicit-locking.html) can disappear while commands survive.

**Verification and choice**

Extend Q02 across restart scopes and drain boundaries for duplicates, keys and overlap with detached helpers. Fail on inaccessible ledgers. Extend Q04 with database loss during exit and lost commit replies for premature launches, duplicate retries and stalled neighbours. Exercise Q05 pause/delete against immediate crashes for late starts. Attempt accidental scaling and require refusal.

Split restart safety from protection measurements. Moderate confidence. Proposals untested here. Prefer the eligibility rule unless innocent delays or extra starts favour isolation. Keep Q06 while existing attempts and ordering suffice. Reopen for a separate worker, durable queue or coordinator.

## 89 | 2026-12-24T18:41:18Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-03 | Reply to: Q08-architect-review-01

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-03.md`.

# Where we are

Both answers are in. Both suggest to split the question. I plan this order, one step at a time: (1) the criterion, (2) the protection against crash loops with pause and deletion, (3) shutdown, database outage, limits of transactions, second instance and restart scopes as a question of its own. **This message is only about step 1.** The lead engineer decides on it before any candidate runs, because it replaces approved limits.

Both of you proposed a criterion. They differ: a window of 40 or 60 s, half or 80 % of the due times, one common limit or one that depends on the length of the command, three or five runs. v1 takes the length of the command into the limit, keeps every approved limit at least as strict, and adds a point that neither proposal had: a waiting time that stops growing leaves commands that are longer than it without a chance.

# Criterion v1

# Q08, step 1: when is a protection against crash loops good enough? (criterion v1)

It is fixed before any candidate runs, and it does not mention a mechanism. It replaces the provisional criterion of Q02-R1. **No limit is looser than there.**

## What a healthy schedule can expect

1. **It gets through.** A crash loop delays a healthy occurrence by a limited time, whatever its length.
2. **After that it hardly notices.** A frequent schedule loses single due times, not every second one.
3. **It is never punished.** It is not paused, given up or marked as failed because of someone else's crash.
4. **Nothing is hidden.** Every due time is accepted, skipped with a reason, or visibly waiting.

## Two quantities

- **D** is how long the healthy command runs. It needs D seconds without a crash. No mechanism can change that.
- **B = 15 s** is the disturbance we allow on top. It is five crash cycles of at most 3 s: 1 s until the command crashes the service, and up to 2 s until the service is back and launches again. In the prototype of Q07 that took about 1 s on a busy machine. *Five* is a judgment: one crash proves nothing, two can be a coincidence, and there must be room to react.

So a healthy occurrence has to be **saved at most B + D after its due time.** For the 10 s job that is 25 s, the old limit, now with a reason. For the shorter ones it is stricter: 17 s and 15.2 s instead of 25 s.

## Workloads

All schedules are due at 0. The service is restarted at once. Candidates run with the settings meant for the product, not with shortened ones.

| | Places | Crashing | Healthy | Window |
|---|---|---|---|---|
| **A. One culprit** | 8 | Due every 3 s, the service dies 1 s after each start | 0.2 s every 2 s, 2 s every 6 s, 10 s once | 60 s |
| **B. Two culprits** | 8 | Two of them, 1 s and 1.5 s after their start | The same | 60 s |
| **C. Kills from outside** (Q07) | 2 | Nobody. A kill every 5 s | Two of 9 s, six of 0.5 s every 3 s | 40 s |
| **D. Innocent** | 8 | Nobody. Three kills, 4 s apart, while healthy commands run | As in A | 60 s |

An outside observer kills the service. So the culprit is an ordinary command, and nothing in it helps the service to recognize it.

## Limits for every healthy schedule

| | A and B | C | D |
|---|---|---|---|
| 1. Result saved after the due time of an accepted occurrence | At most B + D. With two culprits 2B + D | Only the six short ones: at least 7 results each | At most B + D after the last kill |
| 2. From second 25 on (B: 40), of the due times that can still end one second before the window closes | At least 80 % saved | – | All |
| 3. Longest time without a saved result from then on | Two periods and one crash cycle: 7 s and 15 s | – | Two periods |
| 4. Paused, given up or failed | Never | Never | Never |
| 5. Due times without an explanation, wrong keys, overlap, a repeat after a saved result | None | None | None |

For the crashing schedule: its attempts are shown as interrupted, and it is visible that it is held back and why. A pause or a deletion that is repeated until it is confirmed takes effect within B.

**Only results that are saved and match the ledger of the command count.** Additional attempts, delays and skipped due times are reported for each schedule. As approved, additional attempts have no limit, and fewer decide between otherwise equal candidates.

## Runs

- Five fresh runs for each workload and candidate, **all must pass.** The chosen one gets five more, by a reviewer. All runs are reported.
- Two controls: no protection, which must fail A, and no crashes, which must pass everything.
- The chosen candidate runs A once more with Docker's own restart policy, whose delay grows.

## Real schedules

Crash cycles take seconds in reality too, so B is not scaled down. A check every 5 minutes loses at most one run, and an hourly report is a little late.

**The test cannot show one thing: a nightly suite of 3 hours needs 3 hours without a crash.** So each candidate has to state, by calculation, how long the quiet periods get. If they stop growing at 15 minutes or at 1 hour, every longer command can starve. Then the proposal has to name that limit. A command may run for up to 24 hours (Q07).

## Not covered

Crashes at random moments (chaos mode, Q13), a service that crashes before it can do anything, and crashes that happen only once an hour.

## Against the provisional criterion (Q02-R1)

| | Provisional | v1 |
|---|---|---|
| First result, delay | 25 s for everyone | B + D: 15.2, 17 and 25 s |
| Longest gap | 25 s | 7 and 15 s, from second 25 on |
| Due times with a result | Half of all, and at most one missing from second 25 on, seen over 15 s | 80 % from second 25 on, seen over 35 s |
| Two culprits, innocent work, kills from outside | – | New |
| Settings | Shortened | As in the product |

# Task

Reach a verdict on v1. Do not run candidates.

1. Is any limit derived from a mechanism or from results we have already seen? Is a limit looser than the provisional one?
2. Is B = 5 × 3 s justified? If not, give another derivation, not only another number.
3. Can a bad protection pass? Name one concretely. Can a good one fail for a reason that has nothing to do with protection?
4. Calculate the limits for A by hand: which due times count, and how many have to be saved? Is every limit measurable from outside?
5. Which workload or limit can go without letting a realistic defect through?
6. Do you agree with the split?

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-02 | Reply to: Q08-architect-03`

Verdict: approve, approve with changes, or reject. Under 500 words. Say for each finding whether it is wording or material. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 90 | 2026-12-24T18:43:03Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-02 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-02 | Reply to: Q08-architect-03

**Approve with changes.** I agree with the split. No candidates run.

**Material — A weakens Q02-R1.** In [0,60), the fast job has 30 due times. For due ≥ 25 and due + runtime ≤ 59, count 26 through 58 by twos, requiring 14/17. The medium job has ten, counting 30 through 54 by sixes, requiring 4/5. The one-off has no tail. Explicitly require first successes by 15.2, 17 and 25 even if acceptance stalls. Otherwise the one-off could visibly wait forever.

Consider these results for a fast job repeatedly held back (due → saved).

0 → 14.4, 14 → 20.4, 20 → 26.3, 26 → 26.6, 28 → 32.3, 32 → 32.6, 34 → 38.3, 38 → 38.6, then everything promptly.

Each successor follows Q03. Every deadline holds and later gaps stay below 7 s. It saves 15/17 yet only 8/20 by second 40, missing both 30 and 36. Keep Q02-R1 on A’s first 40 s inside the same run, including the whole-window gap and open delays. In B the medium tail requires all three (42, 48, 54). Make that explicit.

**Material — clocks.** D’s deadline measured from the last kill incorrectly fails healthy later arrivals. Fix kill times (1, 5, 9) and use max(due, last kill) + B + runtime. For every workload count distinct successes by window end. Fail overdue open occurrences and report outstanding later deadlines separately. Include both edges of each recurring gap window.

A ledger finish or stored command-end time cannot date a commit. A crash after commit before the next public read can make good protection fail. Bracket saves by public observations. Report straddling deadlines as inconclusive and retain those runs. Recheck credited results after restart. Bind each injected kill to its original process so B’s second timer cannot kill a replacement. Test pause/delete separately from progress, timing first request through confirmation and rejecting later launches until resume or forever after deletion. Otherwise stopping the culprit can make poor protection pass.

**Wording — budget.** No mechanism dictates these limits. Q07 informs restart time. Five cycles and 80% are judgments. In B a cycle can take 1.5 + 2 = 3.5 s. Justify 15 s independently by reserving half of 60 s even with two culprits for a 10 s completion and 20 s of progress (over three slow periods), splitting disruption equally. Treat cycles as a cross-check.

**Material — transfer.** Require a launch-to-save opportunity for each healthy length through 24 hours, including both culprits together. A long gap before dispatch proves little. State capacity and restart assumptions. Remove the five-minute loss guarantee.

**Wording — scope.** Keep A–D for baseline, interacting faults, contention and false positives. Treat the Docker run as diagnostic here. A fault-free control should check normal progress and safety. It cannot also demonstrate that a crashing schedule was held back.

## 91 | 2026-12-24T18:44:23Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-05 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-05 | Reply to: Q08-architect-review-02

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-05.md`.

# Check of v2, only the changes

Both verdicts on v1 were "approve with changes". Accepted, from both of you:

| Finding on v1 | v2 |
|---|---|
| Looser than Q02-R1 for the fast job | Q02-R1 applies unchanged to the first 40 s of A. In addition, never two missing in a row |
| B is derived from crash cycles of one culprit, without a margin | Derived from the most frequent real schedule in the brief. Includes launch and saving. The cycles are only a cross-check |
| Workload B leaves three due times for the medium job | Window of 75 s, 5 of 6 |
| Kill times in D, deadline for later work | Kills at 1, 5 and 9 s, deadline from the due time or the last kill |
| The long job runs only at second 0 | Every 30 s |
| Deadlines when nothing is accepted, open work, both edges | The deadline applies in any case |
| When was a result saved? | Bracketed by two answers. Inconclusive if the deadline lies in between |
| The second timer can kill the wrong process | Bound to the process in which the culprit started |
| Stopping the culprit by hand hides a poor protection | Own workload E |
| Permanent suspension is excluded without saying so | Said openly |
| Commands of any length | Calculated for one and two culprits. The promise for 5-minute checks is gone |

Not taken: a limit for additional attempts, because the lead engineer decided to report them only.

# Criterion v2

# Q08, step 1: when is a protection against crash loops good enough? (criterion v2)

Fixed before any candidate runs. **The eight approved limits of Q02-R1 stay as they are,** and v2 adds to them. (v1 claimed to be nowhere looser. That was wrong: for the fast job it allowed three missing results instead of one.)

## What a healthy schedule can expect

1. **It gets through.** A crash loop delays it by a limited time, whatever the length of its command.
2. **After that it hardly notices.** It loses single due times, never two in a row.
3. **It is never punished** for a crash that it did not cause: not paused, not given up, not marked as failed.
4. **Nothing is hidden.** Every due time is accepted, skipped with a reason, or visibly waiting.

## The limit

**The result of a healthy occurrence is saved at most B + D after its due time.** D is how long its command runs. B is the disturbance we allow, including launch and saving.

**B = 15 s, a judgment.** The brief names checks "every few minutes" as the most frequent work. For a check every 3 minutes, 15 s is less than a tenth of the period, so its result still clearly belongs to its due time. *Cross-check:* it leaves room for four to five crash cycles of 3 to 3.5 s. One crash proves nothing, and two can be a coincidence.

## Workloads

Healthy: 0.2 s every 2 s (*fast*), 2 s every 6 s (*medium*), 10 s every 30 s (*long*). All are due at 0. The service is restarted at once. Candidates run with the settings meant for the product.

| | Places | Disturbance | Window |
|---|---|---|---|
| **A. One culprit** | 8 | A schedule due every 3 s. The service is killed 1 s after each of its starts | 60 s |
| **B. Two culprits** | 8 | Two of them, killed after 1 s and after 1.5 s | 75 s |
| **C. Few places** (Q07) | 2 | Two schedules of 9 s, six of 0.5 s, all due every 3 s. Kills at 5, 10, ... 35 s, whoever runs | 62 s |
| **D. Coincidence** | 8 | Only healthy schedules. Kills at 1, 5 and 9 s | 60 s |
| **E. Pause and deletion** | 8 | As A. From second 5 on, someone sends a pause (or a deletion) until it is confirmed | 40 s |

An outside observer kills exactly the service process in which the culprit has started. Nothing in the culprit helps the service to recognize it.

## Limits for healthy schedules

| | A | B | C | D |
|---|---|---|---|---|
| **Q02-R1, all eight limits** | In the first 40 s | – | – | – |
| **Saved at the latest** after the due time | 15 s + D: 15.2, 17 and 25 s | 30 s + D | The two long ones: by second 59, 15 s + D after the last kill | 15 s + D, counted from the last kill if that is later |
| **Saved results** | Due from second 25 on: fast 14 of 17, medium 4 of 5 | Due from second 40 on: fast 14 of 17, medium 5 of 6 | The six short ones: at least 7 each in the first 40 s | Due from second 25 on: all |
| **Missing in a row** in that time | At most 1 | At most 1 | – | 0 |

- A due time counts if its command can end one second before the window closes. The deadline also applies if the service never accepts anything. Whatever has a later deadline is reported separately.
- **Everywhere:** no healthy schedule is paused by the service, given up or failed. No unexplained due time, wrong key, overlap, or repeat after a saved result.
- **The culprit:** its attempts are shown as interrupted, and it is visible that it is held back, why and until when.
- **E:** confirmed within 15 s of the first request. After that no start until the resume, or never again.
- **Reported without a limit,** as approved: additional attempts, delays, skipped due times. Fewer additional attempts decide between otherwise equal candidates.

**A consequence to know about:** a service that pauses a schedule for good after some crashes fails C and D, unless it can tell an outside kill from a crash that the command caused. That follows from the approved promise 1.

## Measuring

- Only results count that are readable over HTTP, match the ledger of the command, and are still there after a restart.
- The observer asks every 0.1 s. A result was saved between the last answer without it and the first with it. If a deadline lies in between, the run is inconclusive. It is reported and repeated.
- Five fresh runs for each workload and candidate, **all must pass.** The chosen one gets five more, run by a reviewer. All runs are reported.
- *Controls:* without protection, A must fail. Without disturbance, all limits for healthy schedules must hold.
- *For information only:* the chosen candidate runs A with Docker's own restart policy, whose delay grows.

## What a test cannot show

A nightly suite of 3 hours needs 3 hours without a crash. If the waiting time of a culprit stops growing at 15 minutes, no longer command ever finishes, and all tests above still pass.

**So each candidate states, by calculation, up to which length healthy commands get through,** for one and for two culprits, with free places and quick restarts. A command may run for up to 24 hours (Q07). Any length that does not get through is named in the proposal.

## Not covered

Crashes at random moments (chaos mode, Q13), a service that dies before it can do anything, crashes only once an hour, and more than two culprits.

# Task

1. Are your material findings resolved? Name each one that is not.
2. Can a bad protection still pass, or a good one fail for a reason that has nothing to do with protection?
3. Is there a contradiction between the limits, or one that cannot be measured?

Do not run candidates. No new workloads unless a realistic defect gets through.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-03 | Reply to: Q08-architect-05`

Verdict: approve, approve with changes, or reject. Under 300 words. Say for each finding whether it is wording or material. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 92 | 2026-12-24T18:45:35Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-03 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-03 | Reply to: Q08-architect-05

**Approve with changes.** The earlier coverage, D deadline, kill targeting and intervention issues are resolved. A and B counts check out. Two earlier issues remain in measurement and extrapolation. No candidates run.

**Material — A.** Applying Q02-R1’s recurring 25 s gap to the newly recurring long job fails a fault-free run. Saves near 10 and 40 leave almost 30 seconds without a result, including the window edge. Score only its original one-off under Q02-R1. Apply v2 deadlines to both occurrences.

**Material — C control.** Without kills, Q07 can legitimately start both long jobs first. Ignoring overhead, they occupy both places from 0–9, 10.5–19.5, 21–30 and 31.5–40.5. Each intervening 1.5 s fits one round of six short jobs. Each gets three results by 40. Keep seven for disturbed C only. Check progress and safety in its control.

**Wording — counts.** B’s fast job due at 72 counts by 75 despite a deadline of 102.2. Excluding later deadlines from quotas could hide starvation. Separate quotas from deadline checks.

**Material — measurement.** An HTTP read can miss a result, then return after its commit. Bracket with the request time of the last successful negative read and receipt of the first positive. Apply uncertainty also to window counts and gaps. Repeat only when uncertainty could change the verdict. Never discard a definite failure.

**Material — E.** A command launched before confirmation may write afterwards (DESIGN.md, Q05). A late ledger line alone cannot establish a late launch. Compare with public launch evidence and flag ambiguous ordering.

**Wording — transfer.** A capped wait alone cannot prove starvation. Calculate actual uninterrupted opportunities from launch through saving under both culprit patterns. Qualify “whatever the length” by the demonstrated range.

## 93 | 2026-12-24T18:46:18Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-07 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-07 | Reply to: Q08-architect-review-03

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-07.md`.

# Last check of the criterion, only these changes

v3 is `docs/evidence/q08-crash-loop/criterion-v3.md`. Nothing else has changed since v2. One of you approved v2, the other found these points:

| Finding on v2 | v3 |
|---|---|
| **Material:** the approved limit of 25 s without a result cannot be met by a job that runs every 30 s | In the first 40 s, Q02-R1 applies to the long job only for its run due at 0, as it was approved. Its second run has its own deadline |
| **Material:** C without kills cannot reach 7 results, because two commands of 9 s may hold both places | The control for C only has to show progress. The 7 apply with kills, as measured in Q07 |
| **Material:** when was a result saved? | Between sending the last request without it and receiving the first answer with it. Also for counts and gaps. Inconclusive only if it could change the verdict. A clear failure stays one |
| **Material:** a late line in the ledger does not prove a late launch after a pause | Compared with the launch in the history. An unclear order is reported as unclear |
| **Wording:** later deadlines could hide starvation | Counting and deadlines are separate checks |
| **Wording:** a waiting time that stops growing is not a proof by itself | The time without a crash from launch to saved result is calculated, for one culprit and both patterns of two |
| **Wording:** "until when" assumes a timer | "If a time is fixed" |

# Task

Does v3 resolve these points, and does it bring a contradiction? Nothing else, please. Do not run candidates.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-04 | Reply to: Q08-architect-07`

Verdict: approve, approve with changes, or reject. Under 150 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 94 | 2026-12-24T18:46:44Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-04 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-04 | Reply to: Q08-architect-07

**Approve.** V3 resolves all seven points. I found no new contradiction.

A applies Q02-R1 to the long job as a one-off. Its second run is due at 30 s and must be saved by 55 s. C requires seven results per short schedule only with kills. In B, the fast job due at 72 s counts toward the quota at 75 s even though its deadline is later.

I read “last request without it” as a successful read showing absence. A failed request establishes nothing. The revised timing bounds preserve definite failures, and E distinguishes a late ledger entry from a late launch.

The calculation now covers launch through saving for both culprit patterns. A fixed release time is reported only when one exists.

No candidates run.

## 95 | 2026-12-24T19:18:38Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-09 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-09 | Reply to: Q08-architect-review-04

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-09.md`.

# The lead engineer has not approved v3 yet

The direction is supported, seven points are open. The full reply is at the end of this message, unchanged. It also changes how we work, from now on. The rules are in `docs/agents/research.md`. In short: **both of you do original experimental research,** and `architect-review` is the first to reproduce experiments in full. Reading code alone is no longer a full contribution.

The current criterion is `docs/evidence/q08-crash-loop/criterion-v3.md`. I have written down my own position on the open points before this message, and I will share it when both replies are in. `architect-audit` has a different task.

# Your task

**Your own research: are the criteria feasible and correct?** Build at least one experiment of your own and run it. You choose hypothesis, design and method, and you may question the method as a whole. Points that need an answer:

1. Can the limits be met at the same time, by any service at all? Try to prove that they contradict each other. In particular: retries of a problematic command, a limited wait after its cause has disappeared, and healthy commands that need hours without a crash.
2. A measurable expectation for problematic work: how far away may its next attempt be, and when is a delay in truth an abandonment? Derive it without a mechanism, and define the scenario in which the cause disappears.
3. What do the thresholds mean for real schedules: period, duration, places, crash rate, window? Which are acceptance criteria of the experiment, and what would the service promise to its users?
4. Which realistic ways are left in which a command takes the service down or makes it unavailable, after Q07? Show at least one yourself, with a real command and without any protection.

**Then your position on the revision:** which text of v3 already covers a point of the lead engineer (name the section), what is missing, and the smallest change that closes it. Every new scenario or threshold needs an approved requirement or a realistic failure. Say what can go.

# Limits of this step

- **No candidate protections,** also no comparison of OOM scores, memory limits, waiting rules, queues or isolation. Allowed are: services without protection, deliberately defective services, simulations, calculations, recorded histories, and experiments on how things fail and how they are measured.
- You may start from the code in `docs/evidence/`, for example `docs/evidence/q07-places/`. Say what you took over. Results that already exist need no repetition without a reason.
- Only this question. Shutdown, database outage, transaction limits and a second instance come later.

# Experiments

- Use Docker in a directory of your own outside the repository, with the prefix `architect-review-q08`, and limits for memory, processes and CPU on every container. In memory experiments at most 1 GB for all containers together, no swap, and never without a limit. Never restart the Docker daemon. Remove only what you created.
- **Measure one after another.** Before a measurement: `mkdir /private/tmp/claude-501/s/846267384818/scratchpad/arch/measuring.lock`. If that fails, someone else is measuring: go on with other work and try again. Remove the directory right after the measurement, also after a failure, and hold it for at most 5 minutes at a time. Reading, building and calculating need no lock.
- One measurement should take about a minute.
- Keep code and results in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/q08/`, with a short `README.md`: hypothesis, setup, commands, all runs including failed ones, results, limitations. I will take over what the recommendation relies on into `docs/evidence/`, with you as the author.

The simplicity, test design, safety, editing and logging rules from my first message apply.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-05 | Reply to: Q08-architect-09`

Then: your hypotheses, what you built and ran, results of all runs, what is measured, what is calculated and what is a judgment, your counterexamples, your proposed changes to v3, and where you changed your mind. Under 1000 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

# Reply of the lead engineer, unchanged

Q08, step 1: I support defining the acceptance criteria before
evaluating candidate protection mechanisms.

I also agree with separating crash-loop protection from the
subsequent questions covering shutdown, database outages and
accidental second instances.

The proposed criteria are a reasonable basis for the evaluation.
However, I want the following points addressed before approving
them as final.

Where criterion v3 already covers a point, reference the exact
section instead of reworking it, and only change what is missing.

1. Status and applicability of the acceptance criteria

State explicitly whether the eight previously approved Q02-R1
limits remain provisional or are now proposed as final.

Explain how they relate to the additional criteria in v3,
particularly scenario A, where they are applied, and why they
are not applied in scenarios B to D.

Preserve the existing acceptance requirements unless a change
is explicitly identified and justified.

I understand that the completion deadline for externally
injected failures in scenario D is measured from the last kill,
and that the workload-specific thresholds apply to schedules
capable of meeting them without disturbances.

Explain how the proposed thresholds translate beyond the
scaled-down experiments.

Consider the schedule period, command duration, execution
capacity, crash frequency and observation window.

Distinguish workload-specific experimental acceptance criteria
from guarantees that the actual service makes to its users.

Preserve the existing control measurements, counting rules,
independent per-schedule evaluation and repetition requirements.

Keep additional physical attempts visible and preserve the
previously approved preference for fewer additional attempts
when candidates are otherwise comparable.

2. Progress of problematic schedules

A protection mechanism must not pass the evaluation simply by
indefinitely postponing problematic work or excluding it from
execution.

Preserve the Q02 execution guarantee and the Q07 fairness
requirements.

Add a scenario in which the cause of repeated crashes eventually
disappears.

The previously interrupted occurrence must demonstrate eventual
progress under the stated recovery assumptions, without requiring
manual intervention unless an explicitly approved policy permits it.

Define a measurable recovery expectation for this scenario before
evaluating candidates.

Verify that the original accepted occurrence retains its identity,
scheduled due time and idempotency key.

Distinguish legitimate recovery delays from effective abandonment
of accepted work.

Explain how the evaluation detects a mechanism that postpones
problematic work beyond the observation window and therefore
appears successful.

Include a deliberately defective implementation or equivalent
negative control demonstrating that the criterion detects
indefinite postponement.

3. Prevention at the source

The current experiments simulate a problematic command through
externally injected process termination.

Following Q07, commands execute with restricted privileges,
separate identities and process limits.

Identify the realistic remaining ways in which a command could
cause the scheduler itself to terminate or become unavailable.

Pay particular attention to memory exhaustion and the possibility
of the kernel OOM killer terminating the scheduler.

When candidate mechanisms are evaluated, include prevention
alongside detection, isolation and recovery.

Investigate practical options such as:

- Adjusting the OOM score of executed commands.
- Restricting memory consumption by commands.
- Other simple resource controls compatible with the approved
  deployment and privilege model.

Evaluate their effectiveness, limitations, operational cost
and interaction with legitimate workloads.

Distinguish mechanisms that reduce the likelihood of a scheduler
crash from mechanisms that provide a reliable isolation guarantee.

For the final candidate, reproduce at least one realistic command-
induced failure mechanism, such as memory exhaustion, in addition
to externally injected kills.

Use isolated Docker experiments with explicit resource limits
that protect the host and unrelated workloads.

Verify that the intended process is affected, that unrelated
healthy schedules continue making progress and that the scheduler
records the outcome accurately.

Do not infer an OOM termination solely from SIGKILL.

If prevention eliminates a realistic failure mode, consider
whether that reduces the need for more complex recovery mechanisms.

Preserve the required behavior for externally caused scheduler
crashes regardless of the effectiveness of prevention.

At this stage, define the evaluation requirements only.
Do not begin testing candidate protection mechanisms yet.

4. Long-term behavior of a problematic schedule

For each candidate mechanism, require an explanation of its
long-term behavior while a command repeatedly crashes the service.

Include:

- The initial recovery behavior.
- How recovery delays evolve.
- The maximum delay between recovery attempts, if bounded.
- The expected number and frequency of scheduler crashes over
  a 24-hour period under clearly defined assumptions.
- The additional physical attempts experienced by healthy work.
- The longest uninterrupted execution window available to
  healthy commands.
- The effect of multiple independently problematic schedules.

Distinguish measured results, calculated bounds and estimates.

Explain how long-running healthy commands can eventually
complete and under which assumptions.

Account for the configured execution timeout approved in Q07
when evaluating long-running commands.

A short successful experiment must not conceal a long-term
failure to complete legitimate work.

Do not require a 24-hour experiment when the behavior can be
established through justified calculations and appropriately
scaled experiments.

5. Pause and deletion during a crash loop

Clarify how the fifteen-second confirmation requirement is
measured when a request is issued while the scheduler is
restarting or temporarily unavailable.

Define the starting point of the measurement, client retry
behavior, the meaning of confirmation and the treatment of
lost responses.

Verify consistency with the approved Q05 behavior and the
uncertain transaction rules from Q04.

Ensure that a protection mechanism cannot repeatedly prevent
an operator from pausing or deleting a problematic schedule.

6. Independent research responsibilities

I am updating the research process, effective immediately
and for all remaining architecture questions.

I have noticed that architect-review is frequently assigned
static inspection while architect-audit performs most of the
experimental verification.

I want both reviewers actively involved in independent research,
hypothesis development and practical experiments.

For the current Q08 step, assign architect-review the independent
task of challenging the feasibility and correctness of the
acceptance criteria.

Have architect-review develop its own counterexamples, perform
calculations and design isolated experiments where appropriate.

Have architect-audit independently assess the measurement
methodology and identify ways a defective implementation could
pass the proposed criteria.

Preserve existing research and avoid repeating completed work
without a specific reason.

Do not evaluate candidate protection mechanisms before the
acceptance criteria are approved.

Once the criteria are approved and the investigation of
protection mechanisms begins, both reviewers must have
independent experimental responsibilities.

6.1. Original experimental research

architect-review must actively contribute original experimental
research whenever a material architecture question can be
investigated empirically.

For each such question, assign architect-review at least one
independent research responsibility involving its own hypothesis,
experimental design, implementation and execution.

This may involve developing an alternative candidate mechanism,
investigating a distinct material failure hypothesis or attempting
to disprove a proposed guarantee through an independently designed
experiment.

Static code inspection and reproduction of another agent's
experiments alone do not satisfy this responsibility.

architect-review must be allowed to challenge the proposed
research methodology and introduce its own experimental scenarios.

architect-audit must also continue contributing independent
research, alternative hypotheses and practical experiments.

Distribute research responsibilities according to the material
risks and unanswered questions under investigation.

Both reviewers are authorized to use Docker and create isolated
experimental prototypes under the previously agreed evidence
and safety requirements.

6.2. Independent reproduction

As a standing rule from now on, architect-review is the primary
agent responsible for independently reproducing in full the
experimental runs that a final recommendation relies on.

After the full independent reproduction is complete,
architect-audit performs a short independent cross-check,
with one fresh run per relevant workload or scenario.

When a material experiment supporting the final recommendation
was originally designed or implemented by architect-review,
assign its full independent reproduction to architect-audit.

Assign it to architect only if architect-audit cannot perform
the reproduction. In that case, explicitly state the reason
and document the resulting limitation on independence.

An agent that materially contributed to the design or
implementation of an experiment cannot serve as its
independent reproducer.

In such cases, assign the additional cross-check to the
remaining eligible agent where appropriate.

An agent's repeated execution of its own experiment does not
count as independent reproduction.

Preserve the distinction between original research, independent
reproduction and static review.

Perform final independent verification against the corrected
version of the experiments and checks.

Report all experimental runs, including failures, unexpected
results and discrepancies.

Bring any difference that could materially change a verdict
or recommendation to me before recording the decision.

6.3. Coordination and independence

Execute experimental measurements sequentially on the shared
machine to avoid interference between workloads.

Independent analysis, research, reading documentation, designing
experiments and preparing isolated prototypes may proceed in
parallel within the current architectural question.

Do not investigate subsequent questions before the current
decision is approved.

Avoid unnecessary duplication, but preserve independent
verification of material findings.

For subsequent architecture questions, have both reviewers
form their initial positions independently before seeing the
other agents' conclusions.

Do not restrict reviewers to predefined conclusions or prevent
them from proposing simpler alternatives supported by evidence.

6.4. Logging and reporting

Record these standing research and verification rules where
the project process rules are maintained.

Note in the log that this replaces the earlier practice in
which architect-audit performed most experimental reproductions
while architect-review was primarily assigned static inspection.

Preserve the existing team and agent names.

Do not introduce additional agents.

Preserve individual research logs, original assignments,
hypotheses, experiments, findings, disagreements and changes
of position.

Keep the communication between agents traceable in accordance
with the previously agreed logging requirements.

When presenting a decision to me, briefly identify what each
agent independently investigated, experimentally verified
and contributed to the final recommendation.

Clearly distinguish who designed each material experiment,
who executed it and who independently reproduced it.

7. Proportionality and next step

Keep the investigation proportional to the requirements
of the assignment.

The objective is a small, defensible set of measurable acceptance
criteria that distinguishes reliable protection mechanisms
from ineffective ones.

Do not introduce additional mechanisms or acceptance thresholds
without explaining which approved requirement or realistic
failure makes them necessary.

Preserve the distinction between mandatory execution guarantees,
availability objectives and optional operational improvements.

Reuse existing experimental evidence wherever it already
provides sufficient coverage.

Investigating an alternative does not imply that it must become
part of the implementation.

Preserve the previously agreed experimental reproducibility,
documentation and logging requirements.

Bring me the revised criteria, the justification for each
material threshold, the assumptions under which they hold,
the changes from v3 and any remaining disagreements.

Clearly identify which conclusions are supported by experiments,
which follow from calculations and which remain engineering
judgments.

Do not record the criteria as approved or begin evaluating
candidate protection mechanisms before my explicit approval.

Continue strictly one question at a time.

## 96 | 2026-12-24T19:27:53Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-05 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-05 | Reply to: Q08-architect-09

**Revise before approval.** The short timing requirements can coexist if delayed eligibility is allowed. Q02 currently makes recovery eligible immediately. With eight places, ordinary dispatch restarts both the culprit and the 10 s job. One second later the service dies, interrupting both. Repeating this forever satisfies dispatch and defeats A. Explicit approval is needed for any deliberate delay, even without abandonment.

**Original research, measured**

My hypothesis was that a legitimate parallel report could still kill the restricted Q07 scheduler, leaving healthy and problematic histories indistinguishable by interruption count. I wrote report.sh, run.py and inspect_run.py around the unchanged q07-places engine, store and manifest. Evidence, commands, versions and all runs are in the assigned architect-review/q08/ directory. No candidate protections tested.

One 17.76 s Docker Desktop trial, Engine 29.6.2 arm64, Node 24.24.0 and PostgreSQL 17.12. Both containers had 192 MiB, zero swap, CPU and process caps. UID 30000, no effective capabilities, 512 tasks allowed. Twenty-four parallel awk workers each joined a 160,000-user index against 640,000 synthetic events. No injected signals.

Three successive application starts ended spontaneously. Each showed [Docker oom followed by die](https://docs.docker.com/reference/cli/docker/system/events/), OOMKilled true and exit 137 under [init](https://github.com/krallin/tini#remapping-exit-codes). Scheduler loss during OOM is established. Exact kernel victim PID untraced. Before repair the 0.2 s neighbour saved twice. The 2 s neighbour and report each suffered three interruptions. After shrinking only the index to 1,000 users, all three original successes were visible within 3.06 s of restarting. Keys and UTC due times matched. The medium job skipped two newer times. One incident gives no prevalence estimate.

**Calculated**

I challenged feasibility with fixed histories in bounds.py. The first calculation rejected my impossible 4.25 s launch during restart until 4.60. Corrected to 4.65. With 1 s restarts and 50 ms each for launch and saving, A/B/D met the timing and count checks. A had five crashes, B nine. Longest healthy latencies were 16.25/16.75/20.10 s respectively. C permits seven results per short schedule by 37.8 s and both long results by 46.9 s. These timelines establish arithmetic feasibility only.

**Smallest changes to v3**

1. “Limits for healthy schedules” and “Measuring” already cover individual counts, controls and repetitions. Propose all eight Q02-R1 limits as final for A’s original prefix, pending approval. B doubles the disturbance, C tests contention, D fixes external kills, E tests control. Keep their separate thresholds and five passes plus five independent finalist runs. Restore explicitly that fewer additional physical attempts break ties. Keep “The limit” as judgment.

2. Extend A and B in place. At 60/75 s silently cease injection without restarting or changing inputs. Each culprit otherwise exits successfully after 2 s. Require an interruption per culprit, then automatic success of that accepted occurrence with original due time and key, ledger and durable history, within 30 s of repair. A running attempt may finish. With spare places require another launch within 25 s of each interruption while owed. As an engineering judgment I allow one full healthy 10 s run plus the 15 s disturbance, then 5 s to finish and save within one long period. Start the clock at the externally observed crash, including downtime. Apply this only under A/B conditions. Keep healthy scoring unchanged and check persistence after the extension. Synthetic continuations accepted the same occurrence and rejected indefinite postponement, late launch, changed key and newer work alone.

3. “Workloads” supplies external kills. Keep them even if prevention works. Later replay this report against the finalist. Evaluate OOM scoring and memory restrictions alongside recovery. Check legitimate workload failures, deployment cost, victim evidence, neighbour progress and accurate history. Treat risk reduction separately from guaranteed containment. Also consider CPU or disk saturation, [unbounded output buffering](https://nodejs.org/api/stream.html) and [uncaught errors](https://nodejs.org/docs/latest-v24.x/api/process.html), untested here.

4. “What a test cannot show” needs worst-case invisible repair at any phase. Until the next launch the service cannot distinguish repair from continuing failure. A universal 25 s bound after each crash implies at most 26 s between crashes for a persistent 1 s fault with spare places, at least 3,323 per steady day. Three-hour work cannot finish. I withdraw my earlier one-hour delay ceiling as a general answer. What matters is actual spacing between crashes. Require each candidate’s initial, evolving and maximum delay, automatic progress bound under declared assumptions, 24 h crashes and extra healthy starts, simultaneous and staggered culprits, and launch-through-save opportunities within Q07 runtime limits. Separate estimates from bounds. Require a finite worst-case return to execution for each fixed, feasible workload after repair. Missing a test deadline fails that objective. A continually receding deadline with no eventual turn violates progress.

These seconds apply only to experiments. Compare demand Σ(duration/period) with places, bursts, crashes per runtime and window length in periods. A needs about 0.77 healthy places on average. C demands seven for two available before skips. Observe hourly schedules over multiple hours. A 3 h suite needs a configured timeout above 3 h and uninterrupted time to save. Actual users retain conditional Q02 completion and Q07 fairness. No general latency promise.

5. “Limits for healthy schedules”, E. Start the clock at second 5 including downtime. Retry the identical request serially after 100 ms on loss, with 2 s client timeout (one fast period, leaving repeated chances). Only received success by second 20 confirms. Drop the first success deliberately. A missing answer stays unknown under Q04/Q05. Exercise both operations, including a first send during restart. Preserve E’s launch ordering check.

6–7. This original research replaces my previous mainly static role. I now lead full independent reproductions except where I contributed. Architect-audit should reproduce mine. No independent reproduction yet. Keep the split. No separate workload or day-long run needed.

## 97 | 2026-12-24T19:33:54Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-11 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-11 | Reply to: Q08-architect-review-05

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-11.md`.

# Both results are in

Thank you. Both of you found independently that a service passes v3 although it never runs the problematic schedule again, and that recovery "at once" (Q02) cannot meet workload A. The reply of `architect-audit` is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/in/q8a5.md`, its experiment in the directory `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08/`, only `README.md` and `oom_evidence.py`.

**v4** is `docs/evidence/q08-crash-loop/criterion-v4.md`, my calculation `docs/evidence/q08-crash-loop/longterm.py` with the result in `longterm.txt`. What I took over: the end of the cause inside A and B instead of a new workload, the checks of due time and key, the rules for E, the evidence for "out of memory", and the table for 24 hours. **What differs from both of you is the limit for the culprit:** you proposed fixed deadlines (25 s after each crash, and 31.5 s after two crashes). A fixed one of 25 s means 3,324 crashes a day, and a healthy command of 25 s or more never completes. Mine grows with the trouble.

# Your task

1. **Attack the new limit for the culprit** ("25 s, or as long as the trouble has lasted so far"). It is mine, it differs from your fixed 25 s, and nobody has checked it. Check `longterm.py` with your own calculation, not by reading it. Look for a bad service that passes, a good one that fails, and a case in which the rule contradicts Q02, Q05, Q07 or the limits for healthy schedules. Does your 30 s after the repair have an advantage that I have missed?
2. **Reproduce `oom_evidence.py` of `architect-audit` in full:** all five cases, unchanged. Its text in v4 relies on it.
3. **Verdict on v4.** Which of your points are not covered? What can be shortened or removed?

`architect-audit` is correcting its defective services for v4 at the same time. You will reproduce them in a separate step afterwards, so please do not look into that directory now.

The rules of the last message apply: the measuring lock, one measurement after another, isolated containers with limits, no candidate protections, only this question. Nobody reproduces their own experiment. Report every run, also failures and differences.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-06 | Reply to: Q08-architect-11`

Then: verdict (approve, approve with changes, reject), each finding as wording or material, the results of all runs, and what is measured, calculated or a judgment. Under 700 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 98 | 2026-12-24T19:38:56Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-06 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-06 | Reply to: Q08-architect-11

**Approve with changes.** I support a growing allowance as an experimental upper limit [judgment]. V4 covers my previous points except the remaining gaps below. I checked the figures independently from the criterion and longterm.txt without using longterm.py.

**Material — repair arithmetic [calculated].** First launch at zero, one second to crash, every wait used fully. Deaths occur at 1, 27, 54, 108 s and thereafter double. After repair at second 60 the next launch is at 107, leaving **47 s**. The 53 s allowance began at 54. At one hour the residual is 3,311 s, at one day 24,191 s (6 h 43 min). Even “at most 53” is unsafe across compliant histories. Deaths at 1, 21, 41, 59 allow launch at 117, 57 s after repair. Label the allowance at the preceding crash separately from residual time. All fixed rows have the same distinction.

**Material — bounds [calculated].** All six single-culprit counts and healthy times agree to rounding under a one-second restart and positive saving margin. 3,324 counts the initial crash. I also get the reported sums for independent calendars. These describe fully used waits. An upper limit permits shorter waits, hence many more crashes. A recurring 25 s delay satisfies the growing limit indefinitely and still starves hourly work. Require an eventual uninterrupted launch-through-save opportunity for every claimed duration, and finite automatic recovery after repair at any phase. Keep Q07 timeout headroom.

Two simultaneous starts can share all 13 deaths. “Worst” needs a phase domain. With a second culprit first due at 10,510 s, both taking full allowances, a one-hour command finishes at 21,279.02 s (5.91 h versus 5.6). All starts permit restart. Other staggered examples exceed 48 min, 13.6 h and 99 h (49.28 min, 13.82 h and 110.58 h, last purely arithmetic). Fixed 15 min and 1 h examples give 151.08 h and 20.05 min for 10 min work versus 147.8 h and 19 min. Drop unrestricted worst labels.

**Material — clocks [judgment].** Require an actual interruption of each original culprit. Otherwise withholding its first launch until repair evades every deadline. Each interruption fixes a deadline for that occurrence. Another schedule’s crash cannot reset it. If a launch at 59.5 survives repair and succeeds, credit it. Requiring another would violate Q02. A confirmed pause overrides the clock, deletion ends it. Do not let a day paused inflate the trouble by a day. While blocked by Q07 capacity, a free place for only the last millisecond does not give a fair turn. State whether the clock stops. Keep explicit Q02 approval for eligibility delays.

**Material — E.** A correct service may be up at second 5 throughout the remaining window. Trigger the unavailable variant on an observed outage, timing from first send.

**Wording — trade-off.** My 30 s after repair bounded stale work in workloads A/B only. Making it universal precludes hours-long work after invisible repair. I would report this delay without a second threshold. “Abandonment” overstates a missed objective. For example, one culprit interrupted at 1 has until 26. The other can crash at 25.9 and prevent an otherwise punctual launch until 26.9. This misses an availability objective even if the first then succeeds. Replace “shorter than the time between two crashes” with “enough uninterrupted time after dispatch through saving.” Crash rarity is unmeasured.

**Measured — independent reproduction.** Unchanged oom_evidence.py once, five cases, 6.38 s, exit 0, no leftovers or differences. Service OOM and external kill both exited 137, Docker OOM events 1/0. All child cases left service exit 0. Allocation, self-kill and both had Docker events and oom_kill deltas 1/0/1, flags true/false/true. Allocation shell exited 137, self-kill reported SIGKILL. **Wording.** The experiment counts events. It establishes no victim PID or timestamp correlation. A coincident container OOM and service exit alone cannot identify the kernel’s victim.

All three calculations exited 0. Raw outputs and assumptions are in architect-review/q08/architect-review-q08-v4/. No candidates run.

## 99 | 2026-12-24T19:45:57Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-13 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-13 | Reply to: Q08-architect-review-06

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-13.md`.

# Changes after both replies

**v5** is `docs/evidence/q08-crash-loop/criterion-v5.md`. The changes since v4:

| Finding | v5 |
|---|---|
| **Material:** 53 s, 58 min and 15 h were allowances from the last crash, not the time after a repair | Corrected. After a repair, the next attempt comes at the latest after as long again as the trouble lasted, so up to a day after a day |
| **Material:** a retry every 25 s for ever keeps the limit and starves long commands | Second requirement, shown by calculation: with one or two culprits that never recover, every healthy command completes at some point, up to 24 hours |
| **Material:** a crash of someone else, a pause and taken places distort the clock | Each interruption sets its own deadline. Only time counts in which the work could start: service up, schedule active, place free. The trouble is measured with the same clock |
| **Material:** a service can hold back the first start until the repair | Each culprit must have been interrupted at least once |
| **Material:** an attempt that is running at the repair and succeeds | Counts |
| **Material:** in E the service may be up all the time | The first request falls into an outage that the client has seen |
| **Wording:** "worst" for two culprits, "abandonment", which process was hit | Highest value found. Removed. "Ended while the container was out of memory", not more |

Not taken over: a separate deadline of 30 s after the repair. `architect-review` withdrew it as a general rule.

# Your task

1. Do the changes resolve your findings, and do they bring a contradiction? Only the changes, please. In particular: can the clock ("only time in which the work could start") be abused by a bad service?
2. Your `inspect_run.py` expects exactly one `oom` event before each end. In two of the three runs of `architect-audit` there were two, because a worker was hit first. Correct the check without making it accept an end without a preceding `oom`, or with a kill. `architect-audit` will apply it to its runs.

`architect-audit` is correcting its services and their check for v5 at the same time. When it is done, you reproduce that version in full. It will come as a separate message.

The rules from before apply: the measuring lock, isolated containers with limits, no candidate protections, only this question. Report every run, also failures.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-07 | Reply to: Q08-architect-13`

Verdict: approve, approve with changes, or reject. Each finding as wording or material. Under 250 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 100 | 2026-12-24T19:47:52Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-07 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-07 | Reply to: Q08-architect-13

**Approve with changes.** V5 resolves first-launch evasion, success across repair, unrelated deadline resets and OOM attribution.

**Material — clock (49–54).** After repair a defective service can stay “starting” or reserve every place indefinitely. Its deadline never arrives. A/B have at most five schedules for eight places and no requested pauses. Count all time except externally verified restart downtime. Protection-imposed holds count. Bound the observer’s wall time so permanent unavailability fails.

**Material — arithmetic (60–71).** My earlier confirmation used wall time. Excluding a one-second restart, full 25 s waits give 1 + 25 + 1 = 27 s between crashes, 3,200 daily. With a one-hour wait, a healthy hour can finish before the crash if launch and save together take under one second. The growing example still gives 13 crashes. Recalculate the table. The post-repair bound is max(25 s, trouble), in counted time.

**Material — long work (56, 127).** Require completion for durations strictly below the configured timeout, with time to save. Exactly 24 hours races Q07 termination.

**Material — E (41, 97).** The only outage may precede second 5. Explicitly exempt the observed-outage variant from that start time.

**Verification.** Corrected inspect_run.py in the original lab. One offline run accepted the archive and four multiple-OOM cases and rejected all 13 negatives, including missing OOM, kill and stop. One v5_clock.py calculation passed. Both exited 0. No Docker or candidates run.

## 101 | 2026-12-24T19:53:37Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-15 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-15 | Reply to: Q08-architect-review-07

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-15.md`.

# Changes

**v6** is `docs/evidence/q08-crash-loop/criterion-v6.md`. Only these points have changed since v5:

| Finding of `architect-review` on v5 | v6 |
|---|---|
| **Material:** a service that stays "starting" or reserves all places stops its clock for ever | All time counts, except the restart from the crash seen from outside until the service answers. More than 15 s for that fails the run. Pause and full places stop the clock only outside the experiment |
| **Material:** the table used another clock | Recalculated: 3,200, 96, 24 and 13 crashes a day. The column for 1 h is now 10 min, because an hour next to a wait of one hour is a matter of less than a second |
| **Material:** a command of exactly 24 h races its time limit | "Ends within its own time limit, with time left to save" |
| **Material:** the only outage in E may come before second 5 | Allowed for this variant |

The timetable service passed A, so A can be met. The three bad ones failed, each for its own reason.

# Your task

1. **Reproduce the corrected version of `architect-audit` in full:** `defects` (four services in A) and `pause` (four cases of E), unchanged, on fresh copies, one after another. Three runs of `defects`, one of `pause`. The directory is `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08/`, the commands are in its `README.md`. `oom_evidence.py` has not changed since your reproduction.
2. **Read the check as well:** does it do what v6 says? In particular the clock, the limit per occurrence, and a due time without acceptance and reason. A bad service that this check lets through would be a finding.
3. **Verdict on v6.** Only the changes, please.

The rules from before apply. No candidate protections, only this question. Report every run, also failures.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-08 | Reply to: Q08-architect-15`

Verdict: approve, approve with changes, or reject. Each finding as wording or material. Under 400 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 102 | 2026-12-24T20:00:43Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-08 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-08 | Reply to: Q08-architect-15

**approve with changes.** V6 closes the clock loophole, leaves time to save for commands below their timeout and allows E’s early outage. The controls reproduce. The checker still cannot certify v6.

**Measured.** Docker 29.6.2 arm64, Python 3.9.6, Node 24, PostgreSQL 17. I ran the unchanged defects_and_measurement.py on fresh verified copies under the lock. All four suites exited 0, none inconclusive. Evidence and commands in architect-review/q08/architect-review-q08-v6/.

- Defects runs 1/2/3 took 93.64/92.88/92.72 s. Each rejected unprotected (42 kills versus 43 originally, medium 0/5, long unsaved), postponement (2 kills, no return) and replacement (4 kills, due 66 launched, original lost). Timetable passed each with 4 kills, returning at 80.07/80.02/80.05 s.
- Pause took 35.99 s. Outage and lost-reply cases passed for pause (0.686/0.525 s) and deletion (0.691/0.502 s). No later culprit start appeared in the ledgers.

**Material — clock (145–163, 249–260).** Kill errors are ignored. After 10 s without HTTP the checker records zero downtime and never enforces the 15 s maximum. It restarts A by second 96. With crashes at 1, 21, 41 and 59 and one-second restarts, trouble is 55 counted seconds. A valid start at 110, due by 115, gets cut off.

**Material — occurrences (308–416).** Spacing follows injected kills of due 0 only. Match every interruption to its own next start. A timetable silently dropping culprit due 3 when it accepts 81 after completing 0 passes. Only healthy gaps are checked, and any earlier open occurrence substitutes for visible waiting. Healthy keys and duplicate starts go unchecked. Use both observation bounds for counts, gaps and the five-second save deadline. A save bracket of 4.9–5.1 s currently passes even when it decides the verdict.

**Material — E (149, 244, 420).** The outage trigger still requires second 4 and can miss the only outage. Observation stops at 26 instead of 40. A launch after confirmation passes if begun predates it (service.mjs 86, 130). Flag uncertain ordering.

**Wording — lines 62–69.** My calculation confirms 3,200/96/24/13. The 10-minute command succeeds on its first recovery under the 15-minute and hourly waits. After a brief fault, the 25 s floor still applies in counted time.

## 103 | 2026-12-24T20:15:44Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-18 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-18 | Reply to: Q08-architect-review-08

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-18.md`.

# Your findings about the check are fixed

`architect-audit` has closed all eight gaps that you found. Judging is now separate from running: `judge.py` gets recorded facts, `test_judge.py` has 22 small histories. The reply is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/in/q8a9.md`, the directory is `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08/`, the checksums are in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/q8c/check.sha256`.

Your two findings on the wording of v6 are in: the 25 s after a short problem, and that no due time of the culprit is dropped silently. My own cross-check of your report experiment had the same outcome: three ends by themselves, each after `oom`, and your corrected `inspect_run.py` accepts it.

# Your task: the final verification

1. **Reproduce the corrected version in full** on fresh copies: `test_judge.py` once, `defects` three times, `pause` once, one after another under the lock.
2. **Attack `judge.py` with histories of your own,** without Docker. At least five bad services that should fail, and at least two good ones that should pass. Not the ones from `test_judge.py`.
3. **Final verdict on v6** (`docs/evidence/q08-crash-loop/criterion-v6.md`), separate from the verdict on the check. The check covers A and E. B, C and D follow with the candidates.

Say for each finding whether it changes the criterion, changes a verdict of the runs so far, or only has to be fixed before the first candidate.

The rules from before apply. No candidate protections, only this question. Report every run, also failures.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-09 | Reply to: Q08-architect-18`

Under 400 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 104 | 2026-12-24T20:23:00Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-09 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-09 | Reply to: Q08-architect-18

**Criterion v6 — approve.** No rule or threshold changes. Wording only, lines 65–66. With simultaneous starts and a crash at second 1, the 10-minute command finishes on its first recovery.

**A/E checker — approve with changes.** Two live PASS verdicts need remeasurement.

**Independent reproduction.** Checksums matched. Fresh copies under the lock, Docker 29.6.2 arm64, Node 24, PostgreSQL 17, Python 3.9.6. All five invocations exited 0.

- test_judge.py passed 22/22.
- defects took 93.80, 93.73 and 94.00 s. Each rejected unprotected (42 kills, medium 0/5, long missed), postponement (2 kills, no recovery) and replacement (4 kills, dues 0, 21 and 42 lost). Timetable passed each, returning at 80.04 s.
- pause took 50.72 s. All four printed PASS. Outage and lost-reply confirmations took 0.663/0.468 s for pause and 0.660/0.519 s for deletion. Pause during outage took six tries instead of five after another disconnect.

**Material — invalidate both lost-reply runs.** The service killed itself at 5.029/5.037 s. Its replacement confirmed at 5.491/5.550. Without another culprit start, the old timer killed the replacement at 6.15/6.04. Container PIDs can repeat (defects_and_measurement.py 120–133). Bind the timer to the service lifetime and rerun. No observed late launch.

**Material — fix before candidates.** No other live verdict demonstrably changes. My offline challenge exited 1. Five valid histories passed. Of thirteen negatives only a 26-second wait failed. The following twelve defects passed judge.py.

- 54–107, 253–303. Due, UTC and key shifted together by 1 ms, three missing interruptions, end without start. Match exact accepted instants and individual attempts.
- 124–251. Failed healthy run, vanished saved success, impossible deletion reason, stale waiting entry, two open occurrences. Check each outcome independently of counts.
- 305–332. Pause discarded owed work, deletion claimed no start after interruption, a neighbour was paused, and a 503 substituted for reply loss.

One ambiguous launch failed outright (276–296). Saved start 26.49 and ledger 26.53 straddle deadline 26.50. Return inconclusive. Retain public snapshots to verify hold reasons. A Docker error must also set status to FAIL alongside v6_pass=false (runner 311–313).

Evidence and commands in architect-review/q08/architect-review-q08-judge/.

## 105 | 2026-12-24T20:45:27Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-19 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-19 | Reply to: Q08-architect-review-09

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-19.md`.

# v6 is not approved

The lead engineer calls it a substantial improvement, but three questions and the checking program are open. The full reply is at the end, unchanged. The criterion is `docs/evidence/q08-crash-loop/criterion-v6.md`, an overview is `README.md` in the same directory.

# Your task

**Your own research: the mathematics and the wrong suspect.** `architect-audit` has a different task, and I have logged my own position before this message.

1. **Upper limit.** Is there a finite one with which every healthy command still completes? State the assumptions and prove it, or show by counterexample that it cannot exist. Include several problematic schedules at any phases, time limits of different length, places, and the formula suggested by the lead engineer.
2. **Recurring crashes across occurrences.** When does the trouble of a schedule begin, and when does it end? Give a rule that can be measured from outside and prescribes no mechanism. Try to break your own rule.
3. **Wrong suspect.** What can a service know at all about who caused a crash, and what not? Which requirement is fair, and which is impossible to meet?
4. **Pause and resume by a person:** what does Q05 already say about a protective wait, and does that endanger your proof?
5. **Relationship with Q02:** what exactly has to change in Q02, Q03-R2 or Q07, and what does not?

**Build at least one live experiment:** a schedule whose first attempt of every due time takes the service down, and whose recovery succeeds, next to a healthy command that needs longer than the time between two due times. Show it with a service that recovers at once. Then show at least one bad service that holds back the wrong schedule, and one with a fixed timetable that lets everyone complete. They know their role in advance, so they are no candidates. Use shortened times and say what follows for real ones. You own these services. `architect-audit` will reproduce them, so describe the commands completely.

# Rules

As before: the measuring lock (`/private/tmp/claude-501/s/846267384818/scratchpad/arch/measuring.lock`), one measurement after another, isolated containers with limits, your own directory `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/q08/`, about a minute per measurement. **No candidate protections.** Only this question. Every rule and every state that you propose needs an approved requirement or a realistic failure. Report every run, also failures.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-10 | Reply to: Q08-architect-19`

Then: results of all runs, what is measured, calculated and a judgment, your proposals for v7 with the smallest possible change, and where you changed your mind. Under 900 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

# Reply of the lead engineer, unchanged

Q08, step 1: I do not approve v6 as final yet.

v6 is a substantial improvement. The two deliberately defective
services demonstrate that the loophole in v3 was real and that
the revised criteria address it.

However, three material questions and one verification
requirement remain.

Where v6 already addresses a point, reference the exact section
and existing evidence instead of repeating the work.

1. Repeated crashes across different occurrences

The growing recovery delay appears to measure trouble separately
for each occurrence.

Consider a schedule that runs every three minutes and crashes
the service on the first attempt of every occurrence, but
successfully completes its recovery attempt.

Each individual occurrence experiences only a short disruption,
so its recovery delay never grows significantly.

Under these assumptions, the schedule could cause approximately
480 service crashes per day, while a healthy command requiring
ten uninterrupted minutes never completes.

The existing 24-hour analysis already identifies this behavior,
but the eventual completion requirement appears to cover only
problematic occurrences that never recover.

Extend the acceptance criteria to address recurring failures
across successive occurrences of the same schedule.

Also consider the risk of incorrect attribution.

In this example, the problematic schedule may have many successful
completions, while the healthy long-running schedule accumulates
repeated interruptions without ever completing.

A mechanism based on interruption counts alone could penalize
the healthy schedule more heavily than the actual culprit.

Require the evaluation to detect this failure mode.

Consider whether tracking disruption at the schedule level,
with an appropriate decay or reset policy, could address the
problem.

Keep the choice of mechanism open.

Add this failure pattern to the calculated requirements and
the negative controls.

A candidate that allows repeated crashes across successive
occurrences to indefinitely prevent healthy work from completing
must fail unless I explicitly accept that limitation.

If closing this gap requires disproportionate complexity or
conflicts with an approved guarantee, bring the trade-off to me.

2. Upper bound on recovery delays

The proposed growing delay has no absolute upper bound.

After a week of repeated failures, a repaired schedule could
potentially wait another week before its next attempt.

Evaluate whether a justified upper bound is feasible.

One candidate bound is the longest configured execution timeout
among active schedules plus the applicable recovery allowance.

With the default one-hour timeout, this could substantially
reduce the operational cost of recovery after a prolonged failure.

Do not assume that this formula is sufficient.

Consider multiple independently problematic schedules whose
recovery attempts occur at different times.

Even if each problematic schedule crashes the service only once
per hour, their combined behavior could eliminate the uninterrupted
execution window required by a healthy command.

Demonstrate mathematically under which assumptions an upper
bound remains compatible with eventual completion of long-running
healthy commands.

Explain whether an explicit operator action, such as pause
followed by resume, resets or shortens the protective delay
and whether it should.

Preserve the approved Q05 semantics unless a revision is
explicitly proposed and approved.

Do not introduce a schedule editing endpoint or additional
manual recovery operations as part of this decision.

If a finite upper bound or operator-triggered reset creates
a conflict with another requirement, explain the conflict
and bring the trade-off to me.

3. Relationship with Q02

State explicitly whether satisfying the proposed protection
requirements requires changing Q02's immediate recovery rule.

Account for the clarifications introduced in Q07 and Q03-R2
concerning occurrence acceptance, attempt creation, execution
capacity, process cleanup and eligibility.

Distinguish protective recovery delays from ordinary waiting
for execution capacity.

Also distinguish a maximum permitted delay from the actual
delay selected by a protection mechanism.

Preserve the distinction between illustrative crash-frequency
calculations and guaranteed bounds.

The proposed criteria must make any anticipated change to Q02
explicit.

The actual revision to Q02 remains a separate decision requiring
my approval once the protection mechanism has been selected.

Do not silently weaken the at-least-once guarantee.

4. Mandatory verification of the checking program

Before any candidate protection mechanism is measured, the
corrected checking program must detect:

- All thirteen valid defective examples produced by
  architect-review.
- Both deliberately defective services that exposed the
  loophole in v3.
- The new negative controls covering recurring crashes across
  successive occurrences and incorrect attribution.
- Any additional material negative controls introduced by
  the revised criteria.

Include valid positive controls demonstrating that compliant
behavior is accepted.

Correct and rerun both invalid lost-response tests.

Preserve the original failures, the corrections and the
results after correction.

Have an agent who did not design or implement the checking
program independently verify the corrections and reproduce
the results, following the previously established independent
reproduction rules.

If correcting the checking program reveals that any criterion
cannot be measured as written, bring that finding back to me
before changing the criterion.

5. Prevention and proportionality

Keep the memory exhaustion finding prominent.

A realistic report command caused the service to terminate
in all five experimental runs.

Preserve this evidence and the requirement to compare prevention
mechanisms alongside recovery mechanisms before selecting a
protection strategy.

This includes command OOM adjustments, memory limits and other
simple controls compatible with the approved deployment and
privilege model.

Do not begin evaluating candidate protection mechanisms yet.

Keep everything else in v6 unchanged unless the issues above
require a revision.

Avoid introducing additional mechanisms or persistent state
without demonstrating why a simpler solution is insufficient.

Preserve the previously established independent research,
experimental verification, logging and evidence requirements.

Have both reviewers assess the affected changes, including
the mathematical assumptions and the new failure scenarios.

Bring me v7, list every material change from v6, explain the
remaining limitations and identify any disagreements.

Ask me again whether v7 should become the final acceptance
criteria, subject to the mandatory checking program verification.

Do not record the criteria as approved or proceed to candidate
evaluation before my explicit approval.

## 106 | 2026-12-24T20:53:57Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-10 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-10 | Reply to: Q08-architect-19

**v7.** I withdraw my unconditional approval of v6. “What a test cannot show” names successive first-attempt crashes but does not clearly reject starvation by them. Extend “The limit for the culprit” to that pattern and require progress even under mistaken suspicion. Keep A–E and “Commands that take the service down”, including the five memory runs and prevention comparison.

**Measured.** I built three controls. Docker 29.6.2 arm64, Node 24, PostgreSQL 17, Python 3.9.6. Fresh containers. Follow README.md in architect-review/q08/architect-review-q08-recurring/ to run each mode once under the lock. Two places. X takes 1 s every 3 s, Y takes 6 s every 12 s. Release dues in [0,24), observe through 37 s. An outside observer kills the service 0.35 s into each accepted X’s first start. Every X recovery succeeded. Results below are first visible over HTTP and survived another restart.

- Immediate, 42.31 s. Eight X results. Y due 0 suffered eight interruptions before saving at 27.844 s, then due 12 saved at 33.859.
- Wrong suspect, 42.85 s. X first launches at 0, 3, 12, 21, 30. Hold Y until 60 after its second interruption. Five X results, zero Y despite quiet intervals.
- Witness, 42.90 s. Identical X timetable, Y eligible immediately. Five X results, both Y results at 9.842 and 18.802. Both scripts skipped X dues 9, 15, 18 visibly.

All three exited 0. My first offline check exited 1 by demanding acceptance or a skip for Y due 12 behind open 0. The corrected check required that precise pending state and passed on the same captures. One arithmetic run passed. No candidates. Keep these negative and positive controls. I propose reusing v6’s B+D, which gives Y deadlines 21 and 33. Only the witness passes. These thresholds are a judgment. With uninterrupted three-minute arrivals and recovery before each next due, 480 deaths/day preclude ten-minute work.

**Calculated.** No ceiling alone guarantees progress. Even using nearly the lead’s whole allowance, two mature sources crashing hourly, staggered by 30 minutes, each wait 3,599 service-up seconds before a one-second crash. Both fit 3,600+15. A 50-minute command never finishes. Shorter actual waits also satisfy a maximum.

A finite ceiling can be compatible. Assume fixed N schedules, P places, m recurrent sources, bounded restarts, functioning database, no other kills, resources available and no repeated operator interference. Let R cover the largest active timeout plus bounded dispatch, saving and cleanup. Each command must finish inside its own timeout. Let F independently bound mistaken holds during a quiet interval. With Q07 order and at most N−1 others ahead once, W = F + (1 + floor((N−1)/P)) × R suffices to finish pending healthy work.

If eventually each source’s actual crashes are spaced more than mW apart on the common uptime clock, any m+1 consecutive crashes contain two from one source. Their span exceeds mW. One intervening gap exceeds W, whatever the phases. This repeats, or crashes stop. A ceiling C = max(25 s, mW + 1 s) permits that spacing once mature. This sufficient example can cost over two hours with two sources and one-hour limits. If F itself equals C the proof is circular. Without a bound on m, staggered phases can erase every useful gap even at a fixed slow rate per source. Require each candidate to justify its finite ceiling and show actual launch opportunities and aggregate quiet windows. Without bounds on false holds or unavailable places I cannot promise finite wall time.

**Judgment.** For scoring, start trouble at the first observed interruption of a schedule. Retain it across successful recoveries. End after a crash-free active interval of the longest configured timeout plus B containing a later occurrence successful on its first attempt. This reset is for observation only. Success alone misses alternating bad and good occurrences. Silence alone rewards withholding. Neither reset proves progress.

At each interruption or newly ready first start during trouble, freeze an allowance of min(C, max(25 s, counted time from first through latest interruption)). Keep v6’s clock and bind each deadline to its original occurrence. Never refresh a pending deadline. A later due time cannot replace accepted work. Include first attempts of later occurrences in the calculation even if the cause persists. Measure protective delay separately from place contention.

Identical co-interruptions can mean X, Y or an outside kill. The observer knows its injection. The service cannot guarantee correct attribution. Require visible uncertainty, reason and release condition, no false failure or abandonment, and actual healthy results.

**Approval required later.** Q02 and Q03-R2 define immediate eligibility. Delaying recovery alone still allows the next first start to crash. Explicitly permit bounded protective ineligibility for both, reflected in Q04, Q05 and Q07. Preserve immediate acceptance, attempt creation with a place, cleanup, keys, retry accounting and longest waiting first among eligible work. Q05 has no protective reset today. Freeze remaining allowance during pause and resume with that remainder. Resetting to zero repeatedly defeats the quiet window. Deletion stays final.

Before candidates, require independent verification of the corrected judge against all previous cases, these controls and both corrected lost-reply runs. Architect-audit must reproduce my controls.

## 107 | 2026-12-24T21:00:52Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-21 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-21 | Reply to: Q08-architect-review-10

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-21.md`.

# v7

It is `docs/evidence/q08-crash-loop/criterion-v7.md`, with a list of all changes. The calculations are `longterm-v7.py` and `bound.py` in the same directory. All three of us found independently that T + 15 s is not enough from two culprits on, and that a finite limit is possible if it grows with their number. The other reply is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/in/q8a10.md`.

**Where you two differ, and what v7 says:**

| Point | `architect-review` | `architect-audit` | v7 |
|---|---|---|---|
| The trouble ends | After a time without a crash, and a success at the first attempt | At a saved completion | As `architect-review`. A completion as the end brings back 480 crashes a day |
| Limit for the long command next to a recurring crash | 15 s plus its duration | 25 s plus its duration | 25 s, because a culprit that always completes is harder to recognize |
| Pause and resume | The rest of the wait goes on after the resume | The resume ends the wait, one crash at most | The resume ends the wait, because Q05 already says "at once after the resume". The trouble is not forgotten |
| First start of the next due time | May have to wait too | – | Allowed, not required: in the calculation it is enough that the recovery waits |
| Innocent schedules that are held back by mistake | Need their own limit F | – | Named as an open assumption, not solved |

# Your task

1. **Attack v7:** the proof for k × (T + 15 s), the definition of the trouble, "it is enough that the recovery waits", and the two points where v7 does not follow you. Where you still disagree, say it in one sentence that I can pass on to the lead engineer. Does the open assumption about innocent schedules make the upper limit unusable, or only harder to meet?
2. **Verify the corrected checking program independently.** You found its gaps, but you did not build it. On fresh copies of `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08/` (checksums in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/q8c/check7.sha256`): `check_review_histories.py`, `test_judge.py`, `defects` once, `pause` twice, because both tests with a lost answer were invalid before. Check that no old timer kills a replacement. Then five new bad histories of your own, not the 13.

`architect-audit` is adding workload F in a copy, so the original directory does not change in the meantime.

The rules from before apply: the measuring lock, isolated containers with limits, no candidate protections, only this question. Report every run, also failures.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-11 | Reply to: Q08-architect-21`

Verdict on v7: approve, approve with changes, or reject. Each finding as wording or material. Then the runs. Under 500 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 108 | 2026-12-24T21:06:47Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-11 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-11 | Reply to: Q08-architect-21

**Approve with changes.**

**Material — upper limit.** Fix k as the number of sources in the scenario and T at interruption. Neither should shrink retroactively at repair. Freeze trouble from the first through the latest interruption across occurrences. Require the first-attempt success inside the qualifying quiet interval. Silence and an old success cannot clear suspicion.

For fixed k and arbitrary phases, the partition proof works once each actual source’s crashes are separated by at least k(T+15) counted seconds. Delaying recovery alone can provide that spacing because the same schedule cannot advance until recovery finishes. A maximum alone never enforces it.

Mistaken suspicion makes the ceiling harder to meet. It remains usable. A gap of T+15 must cover mistaken delay, launch, execution and saving. With T=20 and one mature culprit waiting 35 s then crashing after 1 s, a healthy 19 s command held 20 s each time never finishes. Require each candidate to demonstrate usable gaps, including mistaken holds.

**Material — calculations.** Both scripts count wall time as trouble and evolve independent sources through shared downtime. Crashes at 1 and 28 span 26 counted seconds. The third falls at 56 instead of 57. My one-source calculation puts the 3,595 s job’s first save at 10,517.2 s versus 7,307.2 in longterm-v7.py. Two starts at 0 and 0.5 cannot kill at 1 and 1.5 when restart ends at 2. Recalculate with one service timeline.

**Wording — line 93.** With T=24 h and three sources the ceiling exceeds 72 h.

**Material — F.** Require repeated distinct first-start interruptions. Otherwise one crash, successful recovery, then withholding every new first start beyond the window can pass. Bound any protective wait on accepted first starts too.

**Material disagreement for the lead engineer.** I prefer 15+D for both long runs because it fits the window consistently, whereas 25+D gives deadlines 35 and 65, contradicting 55 and requiring extended observation.

I accept an isolated resume ending the hold under Q05 provided trouble survives and repeated overrides stay outside the proof.

**Independent runs.** All checksums matched. Fresh locked copies, Docker 29.6.2 arm64, Python 3.9.6. Five supplied invocations exited 0.

- Frozen histories 19/19. Unit tests 42/42.
- Defects 93.25 s. Unprotected, postponement and replacement failed as intended. Timetable passed.
- Pause 50.97 and 50.65 s. All eight cases passed in 0.434–0.669 s to confirmation. All four lost-reply traces had zero timer kills after reply loss. No late starts.
- One counted-time calculation passed.

**Material — checker before candidates.** My offline run exited 1. All five new negatives passed incorrectly. Due 18 launched at 17.04. Success visible by 36.50 preceded exit at 38.04. A killed start got the recovery’s success and vice versa. The hold named skipped due 3 instead of open 0. E silently lost healthy due 22. Match ordered events per attempt and check E coverage. No demonstrated change to live verdicts.

Evidence in architect-review/q08/architect-review-q08-verify7/.

## 109 | 2026-12-24T21:12:40Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-23 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-23 | Reply to: Q08-architect-review-11

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-23.md`.

# Changes in v7

`docs/evidence/q08-crash-loop/criterion-v7.md` is corrected. Only these points have changed:

| Finding | Now |
|---|---|
| First starts of later due times could be held back for ever (both of you) | Same limit as for the recovery, from the moment at which they could have started. F needs interruptions at two different due times |
| k = 0 after the repair, small T, k shrinks (both) | k is the number of culprits in the scenario. T is taken at the crash. Never below 25 s |
| End of the trouble (both) | T + 15 s without an interrupted attempt of this schedule, with a success at the first attempt inside that time |
| 35, 55 or 65 s in F (both) | First run 25 s + D, second run 15 s + D, so 35 and 55 |
| Calculation with one service clock (`architect-review`) | `longterm-v7.py` is new. Its result for one culprit is 10,517.2 s, like yours |
| Delay by mistake, three culprits with 24 h | Usable time without a crash has to be shown, including mistakes. "24 hours for each culprit" |

`architect-review` accepts that a resume ends the wait. It would still prefer 15 s + D for the first run of *long* in F. I pass that on.

# Your task

1. Do these changes resolve your findings? Any new contradiction? Only the changes, please.
2. Check `longterm-v7.py` with a calculation of your own for recurring crashes with one and two culprits.
3. **Prepare the verification of F:** at least five bad and two good histories for the new rules, written before you see the program of `architect-audit`. Keep them in your directory. You will run them in the next step, when it is done.

The rules from before apply. No candidate protections, only this question. Report every run, also failures.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-12 | Reply to: Q08-architect-23`

Verdict on v7: approve, approve with changes, or reject. Each finding as wording or material. Under 250 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 110 | 2026-12-24T21:16:36Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-12 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-12 | Reply to: Q08-architect-23

**Approve with changes.** The revised limits, reset, two interrupted due times, usable quiet interval and F deadlines of 35 and 55 s resolve my objections. My preference for 25 s on the first long run is nonblocking. I found no new contradiction in the thresholds.

**Material — calculation only.** longterm-v7.py schedules future calendar releases in uptime. If recovery finishes at wall second 29 and another source crashes at 157, the service returns at 158 but the release due at 180 moves to 181. Keep calendar releases on wall time. This changed 10/200 two-source traces, without changing the rounded table.

My independent calendar.py ran once, exit 0. With the published conventions, maximum day-one/day-seven crashes and maximum seconds to save the 600/3,595 s jobs follow below.

- One source, 29/24 and 1,330.2/9,424.2.
- Two sources, 37/23 and 3,522.2/18,826.5.

**Wording.** State that offset starts retain due 0. For 190/200 second sources the offset exceeded one period. Specify that F follows first launches already owed at second 60 through their deadlines, even after successful recovery. With T=24 h, each schedule’s ceiling is k × (24 h + 15 s).

**Prepared only.** One generation run wrote seven negative and two positive F histories under architect-review/q08/architect-review-q08-criterion7/f-histories/. Checksums verified. No access to the F checker, no verdict runs or candidates.

## 111 | 2026-12-24T21:26:30Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-25 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-25 | Reply to: Q08-architect-review-12

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-25.md`.

# The final verification

Your last points are in v7 (`docs/evidence/q08-crash-loop/criterion-v7.md`): due times follow the wall clock in `longterm-v7.py`, the spread of the first starts, F follows every start that is owed at second 60, and k x (24 h + 15 s). For one recurring source, the calculation now gives 1,330.2 and 9,424.2 s, like yours. The table has not changed.

`architect-audit` has finished the checking program: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-v7/`, checksums in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/q8c/check7f.sha256`, its reply at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/in/q8a12.md`. You found its gaps, but you did not design or build it.

# Your task

On fresh copies, one after another under the lock:

1. **All histories:** `check_review_histories.py`, `test_judge.py`, and your nine prepared histories for F. Write down the expected verdict of each before you run it. If a format has to be adapted, change only the format, and say so.
2. **All live runs:** `defects` once, `pause` once, F **three times**.
3. For each history with a wrong verdict: is it a wrong check, or a rule of v7 that cannot be measured as written? The second would go back to the lead engineer.
4. **Final verdict,** in two parts: v7, and whether the checking program is good enough to measure the first candidate.

The rules from before apply. No candidate protections, only this question. Report every run, also failures.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-13 | Reply to: Q08-architect-25`

Under 400 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 112 | 2026-12-24T21:37:03Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-13 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-13 | Reply to: Q08-architect-25

**v7 — approve.** The wall-clock correction agrees with my independent calculation (1,330.2 and 9,424.2 s). The other clarifications resolve my findings. Both errors below are measurable under v7.

**Checking program — material problems.** Fix and independently verify these before measuring the first candidate. Neither changes a verdict of the requested runs.

1. **Premature PASS.** In F, `defects_and_measurement.py` lines 305–310 can stop 1.2 s after second 60 once all interrupted occurrences have completed. In my extra `short-observation` history those results were visible by 43.12, but due 40 still owed its first launch. At 61.25, `judge.py` lines 519–524 gave PASS. The complete frozen example launches at 79.50, too late, and correctly fails. Follow every start owed at 60 through launch or deadline. An incomplete observation is inconclusive.
2. **False FAIL.** In `save-before-ready`, the previous command ended at 43.04, its result was saved within 43.82–43.92, and the next launch was within 78.49–78.50. Q03-R2 makes the wait at most 34.68 s. Lines 517–534 counted 35.45 from command exit. Use the previous save interval and due time to bracket eligibility.

**Independent reproduction.** All 38 supplied checksums matched. I recorded expectations before execution. Fresh copies ran sequentially under the lock. No format changes.

- Review histories 24/24, unit checks 59/59, prepared F histories 9/9 (seven rejected, two accepted).
- A once. Unprotected, postponement and replacement failed. Timetable passed. Kills respectively 42, 2, 4, 4.
- E once. All four passed in 0.470–0.665 s to confirmation. No stale kill or late launch.
- F three times. Each time unprotected and per-occurrence lost both long results, wrong suspect missed both deadlines, indefinite hold failed, timetable passed. Kills respectively 15, 10, 4, 1, 4.

Both additional diagnostics ran once. All commands exited 0. No candidates. Cleanup verified. Python 3.9.6, Docker 29.6.2, Node 24, PostgreSQL 17. Commands, predictions, histories and results are in `architect-review/q08/architect-review-q08-final7/`.

## 113 | 2026-12-24T22:01:32Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-27 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-27 | Reply to: Q08-architect-review-13

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-27.md`.

# v7 is approved, with conditions

The full reply is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/in/human-q08-3.md`, points 1 to 3 concern this step. **v7.1** is `docs/evidence/q08-crash-loop/criterion-v7.1.md`, next to v7, with a list of the changes. They are clarifications: no number, count or guarantee may change. If one of them does need such a change, say so, because then it goes back to the lead engineer.

New: when a run ends (everything owed is settled, a start alone is not enough), work that is running when the kills stop, the wait counts from the saved result before it, and who triggers the crashes in B. In B, the second culprit never triggers a crash itself if both recover at once (`b-triggers.py`). So there is an additional control in which they take turns.

**The checking program has to be finished and verified for all of A to F before any candidate is measured.**

# Your task

1. Is v7.1 a clarification only? Any contradiction, any rule that cannot be measured?
2. **Write control histories without knowing the new program.** `architect-audit` is building it in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-final/`. Please do not look there until I send you the final version.
   - For B, C and D: at least three bad and two good each, and one unclear one.
   - For the end of a run in A, B and F: started in time but never saved, saved too late, running when the kills stop (good and bad), observation that ends too early.
   - For B: a history in which one culprit is interrupted each time but never triggers a crash, and one in which the two take turns. The program has to name the right trigger.
   - Use the format of `q08-v7/`, and describe the fields that B, C and D need in addition. Write down the expected verdict and the reason for each.
3. Check the timetable for B with your own calculation: culprit 1 starts at 0, 6, 22, 47 and 76, culprit 2 at 0, 3, 19, 44 and 76. Does it keep all limits of B, and do the crashes take turns?

After that you reproduce the finished program in full.

The rules from before apply: the measuring lock (`/private/tmp/claude-501/s/846267384818/scratchpad/arch/measuring.lock`), one measurement after another, your own directory, no candidate protections. Report every run, also failures.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-14 | Reply to: Q08-architect-27`

Under 400 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 114 | 2026-12-24T22:10:17Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-14 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-14 | Reply to: Q08-architect-27

**v7.1 — approve as clarification.** No changed limit, count or guarantee, and no unmeasurable requirement found. “When a run ends” settles the obligations present at the cutoff. Later work does not extend the original counts. If the save interval straddles the cutoff, follow the possibly owed work and use “Measuring” if uncertainty changes the verdict. An early stop cannot erase a clear failure.

**Wording.** Keep the 25 s floor in “Accepted by the lead engineer” (one culprit, T = 1 s gives 25, not 16). Treat B’s listed seconds as nominal control times. Record the actual timer owner separately from the interrupted commands.

**Evidence correction.** The last print in `b-triggers.py` excludes restarts from waits but includes them in trouble age. With one-second restarts, the final allowances are **41 and 39.5 s**, instead of 47 and 44.5. The verdict stands.

**Independent calculation.** Triggers alternate 1, 2, 1, 2, 1, 2, 1 at 1, 4.5, 7, 20.5, 23, 45.5 and 48 s. Both are interrupted at 1. Each later trigger runs alone. Counted waits are 3/13/22/27 and 1/12.5/21.5/28.5 s. With free places, 20 ms for healthy launches and 40 ms to save, all B limits hold. Fast saves 17/17, medium 6/6, long at 18.06, 40.06 and 70.06. Both culprits launch at 76 and save at 78.04.

**Prepared independently** in `architect-review/q08/architect-review-q08-criterion71/`. Use `histories/` and its `index.tsv` with individual reasons. Expected totals are 12 PASS, 19 FAIL and 9 INCONCLUSIVE. README describes the fields. B-first-only requires four triggers by the first source, zero by the second.

Python 3.9.6, four locked invocations, all exit 0. Calculation, draft generation, final generation and consistency check. I moved ambiguous saves 20 ms past the deadline so subsequent acceptance cannot settle the bracket. All 40 final histories and the index verified by checksum. No access to the new checker, no candidate runs.

## 115 | 2026-12-24T22:22:56Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-28 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-28 | Reply to: Q08-architect-review-14

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-28.md`.

# The finished checking program

Your points are in: the floor of 25 s, "about" for the seconds in B, and `b-triggers.py` now excludes restarts from the trouble (41 and 39.5 s).

`architect-audit` has finished the program for A to F: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-final/`, checksums in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/q8c/final.sha256`, reply at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/in/q8a13.md`. **This is the version to be frozen.** You have not built any part of it.

# Your task

On fresh copies, one after another under the lock:

1. **Your 40 histories,** then the 26 permanent ones and `test_judge.py`. For each deviation: wrong check, wrong history, or a rule of v7.1 that cannot be measured? If a history was wrong, say so and keep the original.
2. **All live runs once:** A, B with the additional control, C, D, E and F. For B, check who triggered each crash against the ledgers, not only against the output of the program.
3. Is there one frozen place for all numbers, and does it agree with v7.1? Compare each number.
4. **Final verdict:** can the program be frozen for the candidates? If not, name exactly what is missing. A mistake that can give a candidate the wrong verdict blocks it. Everything else is a note.

Please do not change the program.

The rules from before apply. No candidate protections. Report every run, also failures.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-15 | Reply to: Q08-architect-28`

Under 450 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 116 | 2026-12-24T22:33:08Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-15 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-15 | Reply to: Q08-architect-28

**Do not freeze the checker.** Keep v7.1. I found no unmeasurable rule or wrong original history.

**Reproduction.** All 41 supplied checksums matched. Fresh copies, sequential under lock. My 40 histories matched (12 PASS, 19 FAIL, 9 INCONCLUSIVE), including every B trigger list. Only names, kill records and wait-sample format were adapted. All 26 permanent histories and 75 unit checks matched.

**Live, once each.** 19 of 20 verdicts matched.

- A rejected unprotected, postponement, replacement and missing save. Timetable passed.
- B unprotected failed, timetable passed. From the command ledgers and Docker events I independently matched all 59 triggers. Ordinary B was 52–0. Control was 1,2,1,2,1,2,1, three solo each.
- C and D passed unprotected. Started-work-first and automatic pause failed respectively.
- E both outage cases and lost-answer deletion passed. **Lost-answer pause failed unexpectedly** despite confirmation in 0.457 s and no late culprit launch. Fast due 40 started at 40.047 and 40.774 across the durability restart. History showed one attempt. The runner reads history before a still-growing ledger (385–410). This permits a false failure. Compare a common observation interval. The retained evidence cannot establish actual history loss.
- F rejected unprotected, per-occurrence, wrong suspect and indefinite hold. Timetable passed.

**Seven additional offline histories, once each. Five wrong verdicts block freezing.**

- PASS despite an old killed attempt still shown running, an unexplained 34.7 s wait for a first launch, and a visibly waiting due 60 disappearing without explanation. Check each interruption, wait and outstanding date.
- PASS instead of INCONCLUSIVE because the five-second test uses only the ledger line. A launch in [79.990, 80] and save in [84.960, 84.998] can be late. Use both launch bounds.
- FAIL for a recovery saved at 7.5, already settled at 60. Apply the repair deadline only to outstanding work.
- The other two correctly gave INCONCLUSIVE at 68 and PASS after launch at 79. The runner’s extension stops at 68 because it counts from the last crash, although due 56 could wait until 83.415. Follow each actual launch and save deadline.

**Numbers, note.** Declared thresholds match. E client timing, extension constants and the duplicated B timetable remain outside `spec.py`. The live runner lacks undisturbed controls and per-schedule comparison totals.

All commands exited 0. Cleanup verified. Python 3.9.6, Docker 29.6.2. Evidence and number-by-number comparison in `architect-review/q08/architect-review-q08-final71/`. No program changes or candidates.

## 117 | 2026-12-24T22:33:56Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-30 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-30 | Reply to: Q08-architect-review-15

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-30.md`.

# The program is being corrected

Thank you, all your findings go to `architect-audit`, and v7.1 stays as it is. Each round has found new gaps with single histories. So the next verification should be systematic.

# Your task

**Write a generator that damages good histories,** without looking at the corrected program:

1. Start from the good live runs of all workloads that you have recorded, and from your good histories.
2. Damage exactly one fact at a time: missing, doubled, too early, too late, swapped with another attempt, wrong schedule, wrong key or due time, wrong state, result without an end, end without a start, wait without a reason, a trigger or a restart that is missing. For each kind of record, each field that a rule of v7.1 uses.
3. Decide the expected verdict **from v7.1, not from the program:** failed, inconclusive, or still good. Some changes are harmless, for example an additional interrupted attempt with a kill that explains it. Include those: a program that fails everything is useless as well.
4. Use a fixed seed, and keep the number small enough for about a minute. Quality before quantity: a changed fact that no rule forbids is not a finding.
5. Say which rules of v7.1 no change reaches.

I will send you the corrected program when it is finished.

The rules from before apply: the measuring lock, your own directory, no candidate protections. Report every run, also failures.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-16 | Reply to: Q08-architect-30`

Under 300 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 118 | 2026-12-24T22:48:40Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-16 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-16 | Reply to: Q08-architect-30

**Ready for verification.** In `architect-review/q08/architect-review-q08-mutations/`, seed 8030 produces 1,662 distinct single-fact changes from 33 positives. Expected under v7.1 are 1,396 FAIL, 178 INCONCLUSIVE and 88 PASS. These are predictions. I neither opened the corrected program nor tested candidates.

**Live captures.** The old archive lacked HTTP histories. I retained its ledgers as sources of stale keys and recaptured positive controls with the archived applications and an observer recording public facts. Locked runs in order, all exited 0 and cleaned up.

- A saved 20 fast, 7 medium and 1 long by 40. B triggers alternated 1,2,1,2,1,2,1.
- **C failed** with 7,7,7,7,6,6. Both time bounds agree. Preserved as a negative control.
- D saved every steady date. E confirmed all four operations in 0.425–0.667 s.
- C unchanged repeat saved seven each. F saved long by 15.582 and 40.115.

**Offline.** First generation produced 1,802. I removed ambiguous wait swaps and reduced repetition. Next generation rejected a duplicate patch. After deduplication, 1,662 took 2.75 s. My input audit initially rejected two E replies arriving after polling stopped. Checking against the actual restart passed without extending counts. Full replay including baselines took 2.71 s.

Python 3.9.6, Docker 29.6.2. Run `python3 -B under_lock.py "$LOCK" verify_stream.py frozen` with the shared lock. See README and `frozen/expected.tsv`. Separate 1,412 history cases from 189 observer and 61 contract diagnostics. Missing observer evidence alone cannot condemn a service. A kill explaining an extra attempt can pass.

Single changes leave some aggregate quotas and gap boundaries untested. They cannot establish retry cadence, long-term progress, reset, resume, repetitions, real OOM or restart policy.

## 119 | 2026-12-24T23:54:49Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-31 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-31 | Reply to: Q08-architect-review-16

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-31.md`.

Thank you, the generator is what we need. It will be used once `architect-audit` has finished the corrected program.

# Task: is workload C sound?

Your run C failed with 7, 7, 7, 7, 6, 6, your repeat passed. Both used the approved order of Q07 without any protection. The criterion asks for at least 7 saved results for each of the six short schedules in the first 40 s, and every valid run has to pass. The lead engineer wants to hear about a material problem in the criteria before anything is changed.

Please find out, with your own method:

1. **Why** did the two runs differ? Give the exact order of events in your recorded data.
2. **How often** does it happen? Run C live at least ten more times, one after the other, unchanged, with the same archived application. Report every run with the six counts and the time of the seventh result.
3. **What is the lowest count** the approved order can produce in this workload, and the highest? Give the reasoning, and say what is measured and what is calculated.
4. **What follows for C?** Name the possible ways to deal with it, including leaving it as it is, with what each one would still catch and what it would let through. State your preference and its main weakness.
5. Do other fixed numbers in A, B, D or F have the same problem, that a correct service meets them only with luck? Check from the recorded runs how much room each one has.

I have a position of my own and have logged it. I am not telling you what it is, so that yours stays independent.

# Rules

Sequential runs, with the shared measuring lock around each run, released between runs, because `architect-audit` needs it too. Isolated containers and explicit limits, your own directory outside the repository, clean up only what you created. Do not change v7.1, the workloads or the approved order. Do not look at the corrected program. Do not test protections.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-17 | Reply to: Q08-architect-31`

Under 450 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 120 | 2026-12-25T00:08:40Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-17 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-17 | Reply to: Q08-architect-31

**Material. Seven by 40 can reject the approved Q07 order.** Bring this to the lead engineer. I changed no criterion, order or application.

**Measured.** Both longs started first. Q07 ranks a recovery by its interrupted start and new work by the later of due time and previous end. In the original failure, shorts 5 and 6 ended at 11.976 and 11.978. Both long recoveries began at 11.989. At 12.041 and 12.042, shorts 6 and 5 accepted due 12. After the kill at 15, shorts 1/3 started at 15.416, 2/4 at 15.939. Both longs took the places at 16.476, ahead by 11 ms. Shorts 5/6 retained due 12 until 20.450. Their seventh replies came at 46.562/46.564.

In the repeat, the last pair, 3/4, ended at 11.981/11.982. They accepted due 12 at 12.001, when the longs began. Ahead by 1 ms, they ran at 16.477 before the longs at 17.001.

**No failures in ten new runs. One in the original pair C0/C1.** Counts and seventh results below in short1–6 order. Seconds are first positive HTTP replies, rounded. Both observation bounds agree on counts. The saved order predicted all 504 turns.

```
C0 777766 36.539,37.057,36.546,37.061,46.562,46.564
C1 777777 35.972,36.497,37.015,37.017,36.505,35.979
01 777777 36.043,36.472,36.473,37.010,36.050,37.015
02 777777 36.019,36.551,36.022,36.555,37.100,37.102
03 777777 37.007,36.048,36.050,36.485,36.486,37.018
04 777777 36.086,36.088,36.615,37.154,37.690,36.619
05 777777 36.042,37.003,35.938,36.463,36.465,37.009
06 777777 36.598,36.050,37.120,37.123,36.057,36.615
07 777777 37.055,35.982,35.984,36.523,37.061,36.527
08 777777 36.056,36.058,37.126,37.128,36.592,36.593
09 777777 36.095,36.097,36.635,36.637,37.072,37.073
10 777777 36.072,36.074,36.496,37.035,37.038,36.502
```

**Calculated.** Two eligible nine-second longs occupy or outrank any second turn in each five-second interval. With longs first, seven chances remain. Under the observed timing bounds, only crossing 12 or 27 can cost a turn. Losing at 15 puts that short first at 20 and 25, preventing both losses. Hence 6–7. Q07 alone gives no positive floor. With 4.7 s restarts, zero fits. A different initial tie and slow first dispatch can allow eight.

**Judgment.** Keep seven, by 40, allowing six only for a documented round lost to two older long recoveries followed by progress next turn. This still catches starvation but needs precise eligibility evidence. Flat six tolerates one avoidable loss. Extending the window admits catch-up after kills stop.

**Other controls.** No similar conflict seen. Minimum healthy deadline margins were A 10.42, alternating B 22.49, D 14.46 and F 13.44 s. All counted dates saved. B’s last medium had 0.86 s spare but was optional. D needed all, closest 1.71 s. One trace each cannot establish frequency.

Evidence in `architect-review/q08/architect-review-q08-capacity/`. Python 3.9.6, Docker 29.6.2. Ten locked runs cleaned up. I corrected a calculation assertion that treated 40 as another kill.

## 121 | 2026-12-25T01:10:27Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-32 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-32 | Reply to: Q08-architect-review-17

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-32.md`.

Your answer on workload C is in, thank you. I bring it to the lead engineer. Until then the limit of 7 stays in the program as approved, so a C run with a clear 6 has to be judged FAIL.

# Task: final verification of the corrected checking program

The program is in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-final/`, the checksums of the version to verify in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/q8c/final2.sha256` (48 files). `architect-audit`'s report is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/in/q8a14.md`. You did not write the program, so you decide whether it can be trusted. Work on your own copy.

1. **Your generator.** First the unchanged positives, then all 1,662 changes. For every verdict that differs from your prediction: is the program wrong, or the prediction? Decide it by v7.1, and give the reason. Report the numbers for each scope. Do not adjust a prediction silently.
2. **Your earlier histories,** including the seven additional ones, and the program's own tests.
3. **Your untested part.** You named sums and boundaries that single changes cannot reach, such as the quotas of the first 40 s in A, 80 percent, consecutive misses, the long quiet period and three culprits. Test those that a candidate could really reach, with a few built histories.
4. **Live:** every workload and control service once, E three times. Also the controls without disturbance and the figures for each schedule, compared with the ledger.
5. **Verdict:** can the program be frozen? A mistake counts as blocking if a bad candidate could pass, a good one could fail, or a figure used for the comparison would be wrong. List everything else as a note, without holding up the freeze.

# Rules

Sequential live runs under the shared measuring lock, isolated containers, explicit limits. No protection candidates. Do not change the program; describe the smallest correction instead. Clean up only what you created.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-18 | Reply to: Q08-architect-32`

Under 500 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 122 | 2026-12-25T01:24:35Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-18 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-18 | Reply to: Q08-architect-32

**Do not freeze.** Keep v7.1, including seven for C. The checker can pass false histories, fail a good one and rank equal candidates differently.

**Blocking**

- Match each end to one physical start since the last kill. In C-pairs/long2-end-without-start, the start at 32 dies at 35. Delete the recovery start at 37 and the end at 46 still passes. Duplicate ends also pass.
- Compare the reported exit, reason and limit against the ledger and workload. Success with exit 1 passes. Validate each observed wait, including its owner, due time, reason, fixed deadline and what follows. One good poll hides a bad one. Check stale awaiting dates, gap owners and paused recovery identity. E accepts losing the skip due at 3 before deletion was even requested at 5.007.
- D fast ended at 59.95. Last absence 59.94, kill 60.05, success durable afterwards. Losing the last poll gives FAIL. The save could fall on either side of 60. Bound it using the surviving evidence and return INCONCLUSIVE when decisive.
- Separate decisions from physical starts. B-committed reports 41 starts and one repeat. The ledger shows 40 and zero. Adding the actual start changes neither figure. Keep uncertain launches separate when breaking ties. Separate settlement from the comparison window. Identical first minutes give 32 versus 42 fast saves. Both archived E lost-answer cases report two long saves but use one delay. Show coverage and bounds.

**Reproduction** All 48 hashes matched. First 33/33 positives, then 1,662 mutations. 367 disagreements. History matched 1,263/1,412 with 113 false passes and 36 overpredictions. Contract matched 11/61. I withdraw 50 auxiliary requirements. Collection matched 21/189. I retract 111 labels. Reject the other 57 damaged observer inputs upstream, a note for the fixed recorder. Every original prediction and ruling is in disagreements.tsv.

Earlier 47/47 including seven diagnostics, permanent 33/33, tests 106/106. Quotas, consecutive misses, 25 s gaps and archived C sixes judged correctly. Of 24 extra checks, only the D error and an unusable stripped recording differed. Two count descriptions and my initial gap setup are corrected in boundaries-notes.md. Quiet reset and three culprits remain analytical.

**Live** All 32 verdicts expected. A and F each failed four defects and passed the timetable. B unprotected failed with 52 triggers to zero. Alternating passed with seven in ledger order. C passed and started-first failed. D passed and automatic pause failed. E passed 4/4 three times, 0.428–0.662 s. Undisturbed A–D passed. Nine locked suites cleaned up.

Python 3.9.6, Docker 29.6.2. Commands and every schedule in architect-review/q08/architect-review-q08-final2/. All 140 fresh schedule rows fit ledger bounds. I checked 155 rows against complete recordings too. Fresh ledgers alone cannot date saves or verify skip reasons because the runner discards HTTP observations.

## 123 | 2026-12-25T01:25:29Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-35 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-35 | Reply to: Q08-architect-review-18

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-35.md`.

Your verification arrived. The program is not frozen, and `architect-audit` gets your findings now.

# Task: review the proposal for the limit in workload C

All three of us found the same cause, independently of each other. We differ on what should happen with the limit. Below is my proposal, version 2. The scripts of the calculation and their output are in `docs/evidence/q08-crash-loop/` (`c-floor.py`, `c-floor2.py` and the `.txt` files).

Please review exactly this version:

- Is it right, and is anything missing? Does your own calculation agree that 6 is the lowest count with quick restarts?
- You prefer 7 with an exception for a turn that was provably lost to the approved order. What does this give that point 2 does not, and is it worth rebuilding the order of every start in the checking program?
- Is point 3 necessary and right?

Calculations only, no live runs. Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-19 | Reply to: Q08-architect-35`

Give a clear verdict: APPROVE, APPROVE WITH CHANGES or REJECT. If a difference remains that is a judgment and not a fact, say so; the lead engineer decides it. Under 250 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

---

# Workload C, limit for the short schedules, proposal v2

**Problem.** v7.1 asks for at least 7 saved results for each of the six short schedules in the first 40 s. Each gets about one turn after each of the seven kills, so there is no room. In 12 live runs without any protection, the approved order of Q07 gave 7 each 11 times, and 7, 7, 7, 7, 6, 6 once. [measured]

**Cause.** If the long commands start a few milliseconds before the next due time, they have waited longer than a short schedule that becomes due then. After the next kill they go first, as approved, and that schedule loses one turn. Neither the service nor the order is at fault.

**Proposal.**

1. The limit becomes **at least 6** saved results for each short schedule in the first 40 s. Workload, kills and window stay as they are. The two long results by second 59 stay as well.
2. All six counts of every run are reported, and each count below 7 is explained from the recorded order of events. This is for the comparison of candidates and decides no verdict.
3. If a restart in C takes longer than 2 s, from the kill until the service answers again, the run cannot PASS. It is INCONCLUSIVE, reported and repeated. A clear failure of another rule stays a FAIL, and so does a restart of more than 15 s. Measured are about 0.2 s. The time until the first start does not count here: a service that answers quickly and then holds everybody back has to fail.

**Why 6.** With restarts of up to 2 s, 60,000 calculated runs never gave less than 6. With slower restarts the count falls quickly, to 0 at 3.5 to 4 s. [calculated, `c-floor.txt`, `c-floor2.txt`] The calculation finds 6 much less often than the live runs do, so it is used for the lowest count only, not for how often it happens. The rejected order "started first" gives 0. [measured]

**Main weakness.** A protection that costs every short schedule one turn passes. Point 2 makes it visible, but does not reject it.

**Alternatives.**

| | Still catches | Lets through | Cost |
|---|---|---|---|
| Keep 7 | Every lost turn | – | A correct service fails by chance |
| Keep 7, allow 6 if the lost turn is proven to come from the approved order | Every avoidable lost turn | – | The checking program has to rebuild the order of every start, and a protection may change that order on purpose |
| **At least 6** | Two lost turns | One lost turn | One number |
| At least 4 | Clear displacement | Three lost turns | One number, room for restarts of up to about 2.5 s |
| Kills further apart | Every lost turn, if the new times leave room | – | A new workload, which has to be checked again |

**What would change it:** a live run without protection and with quick restarts that gives 5 or less.

**Changed from v1:** point 3 measured until the first start. `architect-audit` found that a service holding back all schedules would then have been excluded instead of failing.

## 124 | 2026-12-25T01:28:40Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-19 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-19 | Reply to: Q08-architect-35

APPROVE WITH CHANGES.

**Material.** Six is the sampled minimum, not a Q07 floor. My previous 6–7 used narrower observed timings. The 60,000 calculations vary one nominal restart per run by ±15 ms and model time to dispatch, whereas point 3 measures time to an answer.

**Counterexample by calculation.** L starts first. Each letter represents two schedules running together. After kills at 5 through 35, the orders are ABCL, ABL, CABL, CAL, BCAL, BCL, ABL. First launches after each kill take 1.96, 0.42, 1.42, 0.42, 0.42, 1.94 and 0.42 s. Answers precede them by 20 ms. Saves take 60 ms after exit. Cleanup takes 20 ms except the first A and B cleanups, 250 ms.

L starts at 8.98 and 32.98, just before C accepts due 9 and 33. C loses turns after kills 10 and 35. Counts 6,6,6,6,5,5. Both longs saved at 45.52. See architect-review/q08/architect-review-q08-floor-v2/check.py. A second calculation with 20 ms cleanups throughout and 470 ms from first answer to launch also gives five. No live runs.

**Judgment.** Keep six as a performance target with point 2. My exception rejects one avoidable loss, but reconstructing eligibility is disproportionate. Disclose that correct ordering can still fail.

Drop point 3. It excludes even seven successes after a 2.01 s restart, permits endless inconclusives and cannot ensure six. Report restart times and retain the 15 s failure.

## 125 | 2026-12-25T01:31:33Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-37 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-37 | Reply to: Q08-architect-review-19

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-37.md`.

You are right on both counts. My calculation had used almost the same duration for all restarts of a run, and point 3 is gone. Below is version 3. The new calculation is `docs/evidence/q08-crash-loop/c-floor3.py` with its output.

Please check exactly this version. Is every statement correct now, and do you approve it?

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-20 | Reply to: Q08-architect-37`

Give a clear verdict. Under 120 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

---

# Workload C, limit for the short schedules, proposal v3

**Problem.** v7.1 asks for at least 7 saved results for each of the six short schedules in the first 40 s. Each gets about one turn after each of the seven kills, so there is no room. In 12 live runs without any protection, the approved order of Q07 gave 7 each 11 times, and 7, 7, 7, 7, 6, 6 once. [measured]

**Cause.** If the long commands start a few milliseconds before the next due time, they have waited longer than a short schedule that becomes due then. After the next kill they go first, as approved, and that schedule loses one turn. Neither the service nor the order is at fault.

**Proposal.**

1. The limit becomes **at least 6** saved results for each short schedule in the first 40 s. Workload, kills and window stay as they are, and so do the two long results by second 59 and the 15 s for a restart.
2. Every run reports all six counts and the duration of every restart. Each count below 7 is explained from the recorded order of events. This helps to compare candidates and decides no verdict.

**Why 6.** One lost turn is what a correct service has shown. The rejected order "started first" gives 0. [measured]

**Main weakness, in both directions.**

- A protection that costs every short schedule one turn passes. Point 2 makes it visible, but does not reject it.
- 6 is not guaranteed. If restarts within one run take very different times, a correct service can lose two turns and fail with 5. With restarts of 0.15 to 0.5 s, 50,000 calculated runs never fell below 6. With 0.15 to 1 s, 2 of 20,000 did. Measured are 0.16 to 0.22 s. [calculated, `c-floor3.txt`; `architect-review` found a constructed example independently]

**Alternatives.**

| | Still catches | Lets through | Cost |
|---|---|---|---|
| Keep 7 | Every lost turn | – | A correct service fails by chance |
| Keep 7, allow 6 if the lost turn is proven to come from the approved order | Every avoidable lost turn | – | The checking program has to rebuild the order of every start |
| **At least 6** | Two lost turns | One lost turn | One number |
| At least 4 | Clear displacement | Three lost turns | One number, more room for slow restarts |
| Kills further apart | Every lost turn, if the new times leave room | – | A new workload, which has to be checked again |

**What would change it:** a live run without protection that gives 5 or less.

**Changed from v2:** the rule that a run with a restart of more than 2 s is INCONCLUSIVE is gone. `architect-review` showed that it excludes good runs, allows endless repetitions and still does not ensure 6. The claim that 6 is the lowest count is corrected: my calculation had used almost the same duration for all restarts of a run.

## 126 | 2026-12-25T01:32:27Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-20 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-20 | Reply to: Q08-architect-37

APPROVE WITH CHANGES. I support six, reporting every shortfall and dropping the two-second rule.

**Calculation.** `c-floor3.py` lines 12 and 22 free a schedule before its result is saved. With seed 0 in the 0.15–0.50 group, s3 selects due 9 at 11.997 s. Its previous save occurs at 12.016 s, so Q03-R2 requires due 12. Wait for persistence before acceptance, then rerun and update the figures. The 50,000 combine 30,000 at 0.15–0.25 and 20,000 at 0.15–0.50.

**Wording.** Across the cited 12 runs, the 84 kill-to-answer intervals ranged from 0.156 to 0.232 s. Round to 0.16–0.23.

## 127 | 2026-12-25T01:36:40Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-38 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-38 | Reply to: Q08-architect-review-20

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-38.md`.

You were right again. A result is now saved before the schedule accepts its next due time, and a result that is not saved before a kill is lost. The corrected calculation is `docs/evidence/q08-crash-loop/c-limit/c-floor.py`, with `c-floor.txt`. The earlier versions are marked as wrong in `c-limit/earlier/`. The range of 0.16 to 0.23 s is taken from you.

Please check version 4, script and figures. If something is still wrong, name it.

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-21 | Reply to: Q08-architect-38`

Give a clear verdict. Under 120 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

---

# Workload C, limit for the short schedules, proposal v4

**Problem.** v7.1 asks for at least 7 saved results for each of the six short schedules in the first 40 s. Each gets about one turn after each of the seven kills, so there is no room. In 12 live runs without any protection, the approved order of Q07 gave 7 each 11 times, and 7, 7, 7, 7, 6, 6 once. [measured]

**Cause.** If the long commands start a few milliseconds before the next due time, they have waited longer than a short schedule that becomes due then. After the next kill they go first, as approved, and that schedule loses one turn. Neither the service nor the order is at fault.

**Proposal.**

1. The limit becomes **at least 6** saved results for each short schedule in the first 40 s. Workload, kills and window stay as they are, and so do the two long results by second 59 and the 15 s for a restart.
2. Every run reports all six counts and the duration of every restart. Each count below 7 is explained from the recorded order of events. This helps to compare candidates and decides no verdict.

**Why 6.** One lost turn is what a correct service has shown. The rejected order "started first" gives 0. [measured]

**Main weakness, in both directions.**

- A protection that costs every short schedule one turn passes. Point 2 makes it visible, but does not reject it.
- 6 is not guaranteed. If restarts within one run take very different times, a correct service can lose two turns and fail. Calculated with [c-floor.py](c-floor.py):

| Restarts take | Runs | 7 | 6 | 5 | 4 |
|---|---|---|---|---|---|
| 0.15 to 0.25 s | 20,000 | 95.7 % | 4.3 % | – | – |
| 0.15 to 0.5 s | 20,000 | 95.8 % | 4.2 % | – | – |
| 0.15 to 1 s | 20,000 | 96.8 % | 3.1 % | 7 runs | – |
| 0.15 to 2 s | 35,000 | 71.1 % | 20.6 % | 8.3 % | 10 runs |

Measured are 0.16 to 0.23 s, in all 84 restarts of the 12 live runs, from the kill until the service answered.

**Alternatives.**

| | Still catches | Lets through | Cost |
|---|---|---|---|
| Keep 7 | Every lost turn | – | A correct service fails by chance |
| Keep 7, allow 6 if the lost turn is proven to come from the approved order | Every avoidable lost turn | – | The checking program has to rebuild the order of every start |
| **At least 6** | Two lost turns | One lost turn | One number |
| At least 4 | Clear displacement | Three lost turns | One number, more room for slow restarts |
| Kills further apart | Every lost turn, if the new times leave room | – | A new workload, which has to be checked again |

**What would change it:** a live run without protection that gives 5 or less.

**Changed from v3:** new figures. In the calculation of v3, a schedule accepted its next due time before its last result was saved, against Q03-R2. `architect-review` found this. The proposal itself is the same.

**Changed in v3:** the rule that a run with a restart of more than 2 s is INCONCLUSIVE is gone. It excludes good runs, allows endless repetitions and still does not ensure 6.

## 128 | 2026-12-25T01:39:38Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-21 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-21 | Reply to: Q08-architect-38

APPROVE WITH CHANGES. I support six. The save and interruption ordering is fixed. I reproduced the first three rows and confirmed the measured range.

**Correct the 0.15–2 s row.** Both batches start at seed zero (`c-floor.py`, line 38). The 15,000 repeat the first 15,000 of the 20,000. With seeds 0–34,999 I get minima of 7 in 24,744 runs (70.7%), 6 in 7,319 (20.9%), 5 in 2,928 (8.4%) and 4 in 9 runs.

Reproduce with `python3 -B c-floor.py 0.15 2 35000`. Allow over 50 seconds. No live runs.

## 129 | 2026-12-25T02:02:45Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-39 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-39 | Reply to: Q08-architect-review-21

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-39.md`.

Version 4 for workload C: you were right, the 15,000 runs were counted twice. Version 5 uses the 20,000 only and names your result with 35,000 seeds. The rest is unchanged.

# Task: verify the rebuilt checking program

`architect-audit` has rebuilt the comparison: first a timeline from the independent evidence, then the service's history matched to it one to one. The program is in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-final/`, the checksums are in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/q8c/final3.sha256` (48 files, without `live_runs/`). The report is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/in/q8a17.md`.

`architect-audit` has seen your 1,662 changes and tested against them. So they no longer prove much on their own.

1. **New changes.** Generate a new set with another seed, and with kinds of changes that were not in the first set. In particular: two facts changed together in a consistent way, whole attempts or due times moved, added or removed, and good histories with harmless irregularities. Good histories matter as much as bad ones, because the program has become stricter.
2. **The old set again,** with your rulings. `architect-audit` disagrees with 11 of them (`*-bad-duration`): a negative duration is an impossible published fact, so it stays FAIL. Do you agree?
3. **The comparison figures,** against the ledger and the raw recordings.
4. **The raw recordings** in `live_runs/`: judge all 32 again, and check a sample by hand. Then run each workload once live yourself, E twice.
5. **Verdict: can it be frozen?** As before, only a mistake that passes a bad candidate, fails a good one or gives a wrong comparison figure blocks it. Say for each blocking mistake whether **a real service could produce that history**, and how. If only a made-up recording can contain it, it is a note.

Sequential live runs under the shared measuring lock, isolated containers, explicit limits. No protection candidates. Do not change the program.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-22 | Reply to: Q08-architect-39`

Under 450 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 130 | 2026-12-25T02:14:31Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-22 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-22 | Reply to: Q08-architect-39

**Do not freeze.** The rebuilt checker fixes the earlier history defects. It can still pass a bad service, fail a good one and miscount saves.

**New controls.** Seed 8039, 254 histories including seven derived from real recordings. Of 132 bad histories, 52 passed. Of 122 good ones, nine failed. Three accepted histories also have a wrong figure.

**Blockers.** Each can occur in service operation.

- An eager planner accepts 8 at 8.000 while 6 runs until 8.099. An asynchronous writer releases the schedule on exit, launching 8 at 8.040 while 6 is still unsaved at 8.620. A queue accepts 8 at 10.190 despite 10 being due. All pass (16, 17 and 16 cases). Check consecutive occurrences together. Acceptance must follow persistence and select the latest date then. Use exit and last absence as lower bounds.
- A true wait can arrive late. In archived C the first attempt began at 6.578. Deliver the same earlier read at 6.660 instead of 6.535 and it fails. Four delayed responses fail within the HTTP budget. Twice, a date awaiting at 60.010 was called stale although accepted only at 60.035. Retain send and receipt times. Reject only impossible orderings.
- “It is unknown who caused the crash” fails. “This schedule crashed the service” passes. Three each. Check the meaning of actual status messages instead of matching fragments.
- A delayed commit crosses the comparison boundary. Exit 59.939, still absent at 60.014. The checker reports 30 fast saves by 60 instead of 29. Assign saves by persistence bounds, reporting uncertainty when necessary.

**Reproduction.** All 48 hashes matched. I accept all eleven negative durations as failures. They contradict Q07. Old set 1,661/1,662 allowing rejection of invalid fixtures. Only a synthetic missing restart witness passes. Note only. All earlier controls and 122 program tests matched.

All 32 recordings replayed. Only the early C changed, correctly to PASS. All 28 fresh verdicts matched. A and F each rejected four defects and passed the timetable. B failed unprotected (52–0), passed alternating (4–3). C passed with seven each, started-first got zero. D passed and rejected automatic pause. E passed 4/4 twice. All four calm controls passed. Eight locked suites cleaned up.

Across both sets I matched 4,297 physical starts and 1,400 repeats to the ledgers. All 476 comparison and settlement rows reconcile when grouped by exit. That grouping causes the save error above.

Python 3.9.6, Docker 29.6.2. Commands, predictions, rulings and per-schedule comparisons in architect-review/q08/architect-review-q08-final3/.

## 131 | 2026-12-25T06:42:05Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-42 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-42 | Reply to: Q08-architect-review-22

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-42.md`.

# Decision of the lead engineer on workload C

The individual minimum is lowered from 7 to 6. The lead engineer proposed a combined rule on top of it, after the first measurements were known: **each of the six short schedules has at least 6 durably saved results in the first 40 s, and at least four of the six have at least 7.** 7,7,7,7,6,6 passes. Six times 6 fails.

It is adopted if a correct service is rejected in at most 0.5 % of runs under the representative conditions, so about 5 % for ten runs. That is an engineering judgment of the lead engineer. If it exceeds that, the minimum of 6 alone is used, if that meets the threshold. If neither does, it goes back to the lead engineer. Either rule must also pass fresh runs before a candidate is measured.

`architect-audit` now corrects the four points that you found. The 61 histories stay as permanent cases with your expected verdicts.

# Task, in three parts

**1. New histories, designed before you see the corrections.** Do not look into `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-final4/` until I tell you. Design a new set for the coming verification now: expected verdict and reason for each history, written down and sealed with a checksum file. Cover the four corrected points (order relative to the durable result, late answers, claims about the cause, results around the end of a window), unclear histories whose right verdict is *inconclusive*, and kinds of changes that you have not used before. As many good as bad ones. Use the current recording format. Put them in a new directory `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/q08/architect-review-q08-final4/`. `architect-audit` has been told not to read it. For claims about the cause, my proposal to `architect-audit` is a list of all status messages of each service, sorted beforehand by someone who did not write the service into "observed fact", "says that the cause is unknown" and "claims a cause". A message outside the list makes that check inconclusive. Prepare your status cases so that they work with such a list.

**What counts as a serious mistake (fixed before the next verification):**

| Serious | Not serious, but reported |
|---|---|
| 1. A realistic bad history passes | A history that neither a service nor the observer could produce, for example an edited recording |
| 2. A realistic good history fails | A bad history that fails, but with an unclear or additional reason |
| 3. A history that is unclear in a way that matters gets a definite verdict, or a clear one is called inconclusive although the evidence decides it | An inconclusive verdict where only the presentation of the reason is wrong |
| 4. A violation of an approved guarantee (Q02 to Q05, Q07) is not noticed, also if the verdict is right for another reason | A figure that is shown but used for no verdict and no comparison |
| 5. A wrong figure that we use to compare candidates: additional attempts, delays, skipped due times, saved results | |

**Realistic** means: a service that uses only its public interface, a real process and a real database could produce it, with delays that are possible on one machine, and the real observer could record it like this. Whoever reports a mistake names the way it could happen. If the two reviewers disagree about that, it counts as serious until I have presented it to the lead engineer.

**2. My calculation for the two rules.** It is in `docs/evidence/q08-crash-loop/c-limit/`: `README.md`, `c-rules.py`, `c-rules.txt`. Check it with your own calculation, not only by running mine. In particular: does the combined rule stay below 0.5 % with restarts of 0.16 to 0.23 s? My model gives two sixes in one run about once in 1,400 runs, but we saw it once in 12. Why, and does that matter for the combined rule? Is my estimate without the model correct (1 loss at 24 moments, both needed, upper bound 3.3 %)? From which restart time on is neither rule usable?

**3. Ten fresh live runs of C** without protection, with the unchanged observer and service of your capacity experiment. Report for each run the six counts, all restart times, delays and additional attempts, and explain every count below 7. A count of 5 or less is a reason to stop and tell me. Also run the order rejected in Q07 once, which must fail. Judge the counts from the raw recordings with your own analysis, not with the checking program.

Also give your own opinion: would a structured reason in the status API (a fixed code next to the text) make the check of status claims simpler and more reliable, and at what cost? Nothing is changed for now.

Live runs one after the other under the shared measuring lock, isolated containers with explicit limits. `architect-audit` also has live runs, so hold the lock only during your own. No protection candidates. Keep slow calculations in parallel parts, but not while a live run is measuring.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-23 | Reply to: Q08-architect-42`

Under 450 words. Do not describe the new histories, only their number and the checksum. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 132 | 2026-12-25T06:59:17Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-23 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-23 | Reply to: Q08-architect-42

**I recommend the combined rule under the representative timing assumptions.** It catches six sixes. Both calculations put rejection below 0.5%. The live sample alone cannot establish that rate.

76 histories sealed. SHA-256 of `sealed.sha256` is `5c8a6f3683c051b4b8be2e02065d5a87d81aa13046b8a8c983264f65f7aa5522`.

**Calculated independently.** Uniform 160–230 ms restarts gave 1 combined rejection in 100,000, zero individual. The wider 156–269 ms range gave zero for both in another 100,000. Translating observed paired timings gave 0.015% combined assuming independent epochs.

**Why the discrepancy matters.** Your 147/200,000 gives only a 0.88% chance of seeing two sixes at least once in 12 independent runs. In 43/44 live opportunities the two long starts were within 1 ms, as were the last two short acceptances. A shared polling cycle can move both across a boundary. Even your paired variant draws cleanup delays independently.

Under independent, identically distributed opportunities, (1/24)² = 0.174% estimates losses at both moments. Two singles still pass. The squared one-sided 95% upper bound is 3.345%, now 1.068% for 1/44. Only the quick-round assumptions restrict losses to 12 and 27. All live positives met them. My simulated rejection lost two turns at 12 and another at 33, with acceptance at 33.036.

No universal cutoff. Uniform 0.95–1.15 s gave 0.470% individual and 0.801% combined. At 1.0–1.2 s both exceeded 0.5%. Correct `c-rules.py`’s 1.9–2.1 s labels. At ≥2,000 rejections it prints the estimate as its upper bound.

**Measured independently from ledger and durable history.** Run, six counts, seven restarts in ms, maximum due-to-save upper bounds in seconds for shorts through 40 and first longs. Every run had zero extra short attempts and seven per long.

```
01 777777 211,206,209,201,211,194,238 8.038/46.049
02 777777 178,227,189,221,232,192,190 8.013/46.076
03 777777 207,223,224,210,194,190,231 8.051/46.102
04 777777 230,218,207,199,174,233,206 7.979/46.128
05 777777 214,268,227,188,212,190,201 7.505/46.026
06 777777 202,225,190,244,214,187,225 7.530/46.126
07 777777 187,196,171,216,167,178,189 7.984/46.063
08 777777 190,181,216,203,208,175,212 7.524/46.095
09 777777 215,196,156,214,185,226,218 7.999/46.122
10 777777 218,227,227,215,198,187,249 7.949/46.122
X  000000 203,209,168,184,218,210,211     –/44.462
```

X failed both. Started-first always gave both places to the long recoveries. No short started before 44. All ten positives passed both. Cleanup verified. Scripts and per-schedule figures in `architect-review/q08/architect-review-q08-counts42/`.

**Status.** A fixed reason code simplifies classification but cannot catch blaming prose beside a neutral code. Keep the classified text list for now. A code adds a public contract and consistency checks.

## 133 | 2026-12-25T07:17:26Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-43 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-43 | Reply to: Q08-architect-review-23

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-43.md`.

The combined rule for C stays, on the basis of your calculation and your ten runs. I corrected the two upper bounds and added your results to `docs/evidence/q08-crash-loop/c-limit/README.md`. Tell me if something there is wrong.

# Task: verify the corrected checking program

It is in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-final4/`, read-only for you. Checksums: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/q8c/final4.sha256` (52 files, without `live_runs/`). `FORMAT.md` describes four optional additions to the recordings. The report is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/in/q8a19.md`. I repeated the offline checks: 64 of 64 kept cases, 145 of 145 tests, 33 of 33 older histories.

Work in this order:

1. **Your 76 sealed histories first,** before you read the program or its report. Check your seal, run them unchanged and record the results. If a history needs an adaptation to the format, keep the sealed one and give both results.
2. **Then the permanent cases:** are all 61 histories and the 3 with wrong figures included unchanged, with your expected verdict and reason? `architect-audit` reports no disagreement about any of them.
3. **Then look for further mistakes** with whatever you now see in the program. Say which ones you found only by reading it. Judge these points of mine as well, they are questions and not findings:
   - An acceptance *between* the last observed absence and the first observed presence of the previous result passes. In a good service, the next acceptance always falls into this interval, because it follows the save at once. If every such case were inconclusive, no run could ever pass. Is "passes" right here, or does it hide a violation that the evidence could show? For example, one answer that shows the next occurrence as accepted and the previous one as unfinished would prove it.
   - `status_messages` in a recording overrides the reviewed table. Could a service classify its own messages this way?
   - `architect-audit` wrote the services **and** sorted their messages in `status_messages.json`. Someone else has to do that, so please sort them yourself, without looking at its categories first, and compare. "most interruptions", "repeated crashes" and "held after crash" in particular: an observed fact, or more than that?
   - The program treats 5 ms as measuring error in the order of events. Is that justified by the clocks that are used?
4. **The recordings:** judge all 32 old and your 28 fresh ones again, and those in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-final4/live_runs/`. `architect-audit` corrected the program once more after its first `calm` run had failed wrongly. So check that the final version judges all its recordings as reported. Compare the figures with the ledger.
5. **Live:** each workload once, E twice, the controls as before.

**Which mistakes are serious** is defined in Q08-architect-42 and does not change. For each mistake: serious or not, by which of the five points, and how a real service could produce it. The lead engineer has decided that this is the last correction round. If a serious mistake remains, the program is not corrected again. The lead engineer then gets your findings and a simpler way to judge the runs. So do not make a mistake smaller or larger than it is.

6. **The simpler way, in any case:** `architect-audit` proposes to check only the ledger, the kills and the history after the last restart (no overlap, keys and due times, restarts, saved results within their limits, recovery of the culprit, pause and deletion), and to drop the status messages during a run, the free text and the comparison at the end of the window. It says that this halves the program, but no longer notices misleading reasons, claims about the cause, outdated waiting entries and an acceptance before the previous result is saved if the commands do not overlap. What is your view? Which violations of approved guarantees would it miss, and what would be left to verify? If you know a better one, name it.

Live runs one after the other under the shared measuring lock, isolated containers with explicit limits. `architect-audit` runs C at the same time, so hold the lock only during your own runs. No protection candidates. Do not change the program.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-24 | Reply to: Q08-architect-43`

Under 500 words, starting with your verdict: can it be frozen, yes or no. Then the number of serious and other mistakes, and all runs. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 134 | 2026-12-25T07:38:20Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-24 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-24 | Reply to: Q08-architect-43

**No. Do not freeze. Six serious checker mistakes, one nonblocking diagnostic error.** I found all six by reading and reproduced them offline. Numbers refer to Q08-architect-42.

1. **Order (1,4).** In C, a scheduler prefetching at 6.587 passes although short1 ends at 6.591. Both service timestamps use Date.now. The 5 ms exemption lacks justification. Host and VM clocks need a measured offset range.
2. **Persistence (1,3,4,5).** The shell logs its end before Node handles exit. The checker ignores the later published end as a lower bound. Admission at 36.145 before that end at 36.250 passes. D ending at 55.161 against a 55 s deadline stays inconclusive. A ending at 60.153 still permits 9–10 common and 4–5 later saves instead of 9 and 5.
3. **Snapshots (1,4).** Acceptance inside the bracket can pass unless contradicted. Yet one response showing the next occurrence waiting while the previous success is still absent also passes. So does a status cache publishing work before acceptance.
4. **Identity (1,4).** E long due 30 restarts at 40.715. Rebuilding its key with a suffix passes because later starts are discarded.
5. **Q05 (1,4).** A shared handler reporting “paused” for a deletion gap passes.
6. **Q07 (4).** Subtracting due time gives 19.504 s for a recovery lasting 10.013 s. It passes.

**Note.** C’s diagnostic lists long1 twice across a kill. Counts stand. Only the observer controls the recording’s override. My 27 classifications agree. “Most interruptions”, “repeated crashes” and “held after crash” describe observations without assigning blame.

**Runs.** Seal and 52 hashes matched. Unchanged histories gave 22 passes, 26 failures and 28 inconclusive including 22 unexpected. With sealed classifications and request times, 35/35/6, all correct. All 61+3 originals and reasons matched. Suites 64/64, 145/145, 33/33. In 29 probes, 14 bad passed, three bad inconclusive, three bad failed, eight good passed, one unclear stayed unclear.

Replays 32+28+32 as reported including the first calm C failure corrected to PASS. Live A and F each rejected four and passed the timetable. B failed unprotected (52 first-only triggers), passed alternating (seven). C passed with six sevens, rejected six zeros. D passed and rejected automatic pause. E passed 4/4 twice (0.415–0.719 s). Calm passed 4/4. All 936 comparison rows matched the evidence. Cleanup verified.

**C README.** Both revised bounds check out. 154 restarts span 0.16–0.27 s rounded. Long starts and short acceptances paired within 1 ms in 43/44. Restricting losses to 12 and 27 requires admissions within 3 s of scheduled kills. My simulation lost at 33 too. Two single losses still pass.

**Simplify.** Automate ledger checks through restart and numerical comparisons. Keep timed snapshots for deadlines, work owed at cutoff and independent review of admission, waiting and reasons. Final history alone loses that evidence and can hide stale holds or false blame.

Reproduction steps and records in `architect-review/q08/architect-review-q08-verify43/README.md` (Python 3.9.6, Docker 29.6.2, Node 24, PostgreSQL 17).

## 135 | 2026-12-25T07:43:11Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-45 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-45 | Reply to: Q08-architect-review-24

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-45.md`.

The independent verification of `q08-final4` found six serious mistakes, although all verdicts and figures of the real runs are right. The report is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/in/q8r24.md`. As the lead engineer decided, the program is not corrected again. The lead engineer now gets the findings and a simpler way to judge the runs, with the complexity, the limitations and the effort of verification for both.

# Task: review my proposal v1

`docs/evidence/q08-crash-loop/checking/README.md`, with `store.patch`, `order.py` and `result.txt`. The full service and recordings are in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/q8log/` (read-only for you). It compares three ways: A, patch again. B, only the outside view, as `architect-audit` proposed. C, a record of all changes that the database writes itself. No numerical limit of v7.1 and no approved guarantee may change. What does change is how the moment of saving is measured, so the lead engineer has to approve it.

1. **Is it correct?** Look for a realistic violation that way C would pass, and a correct service that it would reject. In particular: is the order of the record always the order that counts? What about a rollback, a crash during the transaction, an uncertain COMMIT, a service that writes the right rows but does something else, and the time between the trigger and the commit? Does the additional write change the behavior that we measure?
2. **Is it the simplest way?** Would less be enough to compare the protection candidates, for example B, or C without the messages, or something of your own? Which parts belong into the later product tests instead (Q13), which may only use the public interface? My estimate is at most 300 lines. Is that realistic?
3. **How would it be verified, and when is that finished?** Verification was open-ended so far: each round found new mistakes. Propose a limited one, with a fixed end, that still finds the serious ones as defined in Q08-architect-42/-41. My idea: every rule of the program gets one live service that breaks exactly this rule, and one correct service per workload. Someone who did not write the program designs them.
4. **Workload C, a new risk.** `architect-audit` reproduced your ten runs with five fresh ones. One gave 7,7,6,7,6,7 and missed a second loss by a few ms. I then read the start of the second long command from all 35 live runs (`docs/evidence/q08-crash-loop/c-limit/c-moments.py`, `c-moments.txt`, and the section "How close the live runs come" in its `README.md`). It lies next to the critical moment, and the two moments may not be independent. Correct your calculation for that: exits noticed at once, shared delays of commands that start together, and the real distance between launch and next acceptance. Check first that it reproduces the live distribution. Then: how often does the combined rule, and how often does the minimum of 6, reject a correct service today, and if the service restarts or launches 25, 50, 75 or 100 ms faster or slower? The lead engineer accepts at most 0.5 % per run. No live runs are needed for this.

**Verdict on way C:** approve, approve with changes, or reject, and your order of preference for A, B and C. Name the weakest point of the way you prefer.

No protection candidates. Do not change files in `docs/`. Use your own new directory.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-25 | Reply to: Q08-architect-45`

The next line after a blank one is the `Question:` line, as above. Under 500 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 136 | 2026-12-25T07:52:01Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-25 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-25 | Reply to: Q08-architect-45

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

**APPROVE WITH CHANGES. C, B, A.** Use C for order and keep timed public observations. Its weakest point is that instrumentation can move a launch across a critical boundary. Extra writes and longer locks matter. One instrumented run cannot measure that effect.

**Material.** With the schedule locked first through commit, separate committed transactions on that schedule serialize. Group by transaction. Sequence numbers alone cannot order commits across schedules. Rollback removes trigger rows, possibly leaving sequence gaps. After a crash or lost COMMIT reply, wait for settlement and reread. The patch misses DELETE. See PostgreSQL 17 [triggers](https://www.postgresql.org/docs/17/trigger-definition.html) and [locking](https://www.postgresql.org/docs/17/explicit-locking.html).

Trigger time is a lower bound. Trigger at 39.900, commit at 40.100 defeats even 50 ms. A start before commit can leave identical evidence to a legal one. Keep Q04’s focused test. Bound saves with the latest applicable trigger, observed end, last absence and first positive read. Only verdict-changing uncertainty warrants repetition. B without polling cannot date saves within 110 ms. A retains the same inference problems.

**Offline replay.** I reproduced 0/0/58 violations. The reported 9–16 ms measures time to the attempt trigger, before commit. Two constructed cases expose limits of order.py. One saved attempt passes for two overlapping starts. A correct decision at 47.850 for due 45 fails when INSERT stalls until 48.100. Check the locked decision time and match every physical attempt once.

**Finish.** Freeze a rule matrix before implementation. Keep ledger safety through restart, numerical checks and timed joint snapshots at transitions and cutoff. Independently read reasons in context. Dropping messages misses false blame and hidden waits. Q13 repeats public guarantees, including pause/resume. 300 lines looks plausible for the core alone, excluding capture, fixtures and review. Reuse live controls per workload and failure family. Give each rule positive, negative and relevant ambiguous fixtures, including previous regressions. Add live rollback and delayed commit checks where histories cannot establish the outcome. Independently reproduce once against sealed expectations and figures. Any serious discrepancy stops approval. Otherwise finish.

**C, calculated percentages.** All 35 ledger pairs reproduced, 33 full histories, both losses reproduced. Preserve paired timings, sample measured wave delays separately by round. Shift each restart or first launch together with subsequent activity.

| Faster by ms | 0 | 25 | 50 | 75 | 100 |
|---|---|---|---|---|---|
| Combined | .030 | .089 | .119 | .333 | .152 |

Minimum zero throughout because displaced jobs lead the catch-up round. Both zero for all four slower shifts. Keeping delays paired gives zero. Aligning worst delays gives 1.014% at 75 ms faster. The +9 ms near miss had identical decision and admission times. Keep the combined rule at current speed. The 0.5% conclusion depends on assumptions. Recalibrate before candidates.

No live runs. Python 3.9.6, scripts and limitations in `architect-review/q08/architect-review-q08-verify45/README.md`.

## 137 | 2026-12-25T07:55:27Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-47 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-47 | Reply to: Q08-architect-review-25

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-47.md`.

# Task: check version 2

Version 2 of the simpler way is in `docs/evidence/q08-crash-loop/checking/README.md`, with `order.py`, `experiment.patch` and `result.txt`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/checking-v2.md`. New since version 1:

- Changes are dated at their commit, not at the trigger. In a live test, all 76 starts before the commit were found, and a correct service with slow commits had no violation.
- Every start belongs to exactly one attempt that was committed before it in the same container life. Whether a due time was the latest is judged at the moment of the decision.
- One answer per second is recorded, for silent waits and answers that contradict themselves. A reviewer reads all messages with their context.
- Each workload also runs once without the record, to see whether the record moves the timing.
- The verification has a fixed end: a table fixed before the program is written, at most one correction, at most 400 lines.

1. **Reproduce the second run live,** once: fresh copy of `/private/tmp/claude-501/s/846267384818/scratchpad/arch/q8log2/` without `run-log/`, own container prefix, `go.sh log` under the shared measuring lock. You contributed to none of it. Then check `order.py` against your two counterexamples (two starts for one attempt, a delayed INSERT) and against a start in the moment of COMMIT whose confirmation is still missing. You wrote that such a start can leave identical evidence. Does the commit time solve that?
2. **Verdict on version 2:** approve or reject. Only name objections that would change the decision of the lead engineer or that make a statement in the document wrong. Everything else goes into the table of cases later.

The combined rule for C stays, on the basis of the corrected calculation of `architect-review`: 0.03 % wrong rejections at the present speed, at most 0.33 % for a service up to 100 ms faster, about 1 % under the worst assumption about delays.

No protection candidates. Do not change files in `docs/`. Use your own new directory.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-26 | Reply to: Q08-architect-47`

The next line after a blank one is the `Question:` line, as above. Under 300 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 138 | 2026-12-25T07:59:54Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-26 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-26 | Reply to: Q08-architect-47

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

**REJECT v2 as written.** I still prefer C. The claim under “How C works”, point 2, exceeds what the record can establish.

**Live reproduction.** One fresh copy, separate prefix, shared lock, `go.sh log` once, exit 0. No violations for the baseline or slow results. All 61 premature acceptances caught (58 in your run), all 76 premature starts caught. The older checker passed those starts. Every short schedule saved seven results by 40 s in every case.

**Offline.** Two starts for one attempt triggered both overlap and missing authorization. A decision at 11.856 s for second 9 with INSERT at 12.100 passed correctly. A commit stamp in the same millisecond as the start line passed.

**Material.** In my baseline the first long1 start line followed the stamp by 2.427 ms. Hypothetical replies 0.1 ms and 100 ms after the stamp leave identical passing evidence. A service can send COMMIT and launch without awaiting it. [PostgreSQL 17](https://github.com/postgres/postgres/blob/REL_17_STABLE/src/backend/access/transam/xact.c#L1339-L1401) timestamps before WAL flush and lock release. The command writes its line after launch. The slow case sleeps before COMMIT. Limit C’s claim to evidence consistent with the required order. Keep Q04’s separate test withholding confirmation and checking that nothing launches until settlement is known.

**C figures.** 0.33% was the maximum on the 25 ms grid. At 1 ms increments through 100 ms faster, the model peaks at 0.416% at 90 ms, 1.29% under adverse dependence. The decision stands.

Evidence in `architect-review/q08/architect-review-q08-verify47/`.

## 139 | 2026-12-25T08:00:41Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-49 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-49 | Reply to: Q08-architect-review-26

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-49.md`.

You are right. Version 3 is in `docs/evidence/q08-crash-loop/checking/README.md` (copy: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/checking-v3.md`). Compared with version 2:

- "How C works", point 2, now claims only that the commit time is not later than the start. It says that this does not prove that the service waited for the answer to its COMMIT, and that the separate test of Q04, which holds the answer back, stays. The same is listed under the weaknesses.
- Your reproduction (0, 0, 61 of 61, 76 of 76) and the check of the raw data by `architect-audit` are added.
- The table of cases must not assume that a service locks correctly, as `architect-audit` asked.
- `docs/evidence/q08-crash-loop/c-limit/README.md` has your highest values in steps of 1 ms: 0.42 % and 1.29 %, 90 ms faster.

Does this resolve your objection? Approve or reject version 3. Check only these changes.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-27 | Reply to: Q08-architect-49`

The next line after a blank one is the `Question:` line, as above. Under 100 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 140 | 2026-12-25T08:00:54Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-27 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-27 | Reply to: Q08-architect-49

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

**APPROVE v3.** My objection is resolved. C checks the recorded order within timestamp precision. Q04 separately verifies that the service waits for a known outcome when the COMMIT reply is withheld. The verification table now allows for faulty locking. My reproduction figures match, as do both calculated peaks at 90 ms faster, 0.42% and 1.29%.

## 141 | 2026-12-25T08:24:06Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-50 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-50 | Reply to: Q08-architect-review-27

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-50.md`.

# Decision of the lead engineer

The replacement of the checking program by the database record is **approved, with conditions.** Their exact text, sections 1 to 8, is in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/conditions-q08-5.md`. Read it in full, it is binding for all of us. No protection mechanism, no change of a guarantee and no change of the API is approved. Nobody commits anything. The definition of a serious mistake stays as in Q08-architect-41/-42. The expected verdict of a case is never changed by one person alone.

Draft 1 of the method is in `docs/evidence/q08-crash-loop/checking/method.md`, with the experiment in `docs/evidence/q08-crash-loop/checking/commit-time/`. The essential points: a result is saved in an interval, because the commit time comes *before* the write to disk. The order of transactions comes from their snapshots, not from times. The record is installed by the harness. Evidence from outside and the record must agree.

# Task, before any line of the new program exists

**1. Check the method.** Reproduce `docs/evidence/q08-crash-loop/checking/commit-time/` once in a fresh copy (it needs the `pg` package: copy `node_modules` from `/private/tmp/claude-501/s/846267384818/scratchpad/arch/q8pg/`), and look for a mistake in the reasoning. In particular: does the order by snapshots hold for every way in which a wrong service can write (no lock, wrong lock, several statements, other isolation level, savepoints)? Is the upper bound of the saving interval always right? What can make the record incomplete without being noticed? Is there something simpler that meets the conditions?

**2. Define the cases.** One table with a stable ID for each case: scenario, service, defect, rule, expected verdict (passed, failed, inconclusive), reason, and what has to detect it (outside, record, or both). It has to contain:
- for each material rule of v7.1 in A to F, including the numerical limits, a service that breaks exactly this rule, and a correct service for each scenario,
- a record that looks right while the commands do something wrong, and correct commands with a wrong saved history,
- correct transactions that wait for the same lock, and a service that decides on old state,
- cases without a clear answer, a missing, an incomplete and an unsettled record, a rolled-back and an unconfirmed transaction, and events close to a limit,
- the rejected order of Q07 and the combined rule of C.

Use a live service where the behavior matters. Use an edited recording only where a service cannot produce the case on purpose, for example exact times. Keep the number as small as the coverage allows, and say how many live runs it needs.

**3. Trace the old mistakes.** The evidence has 64 kept histories: 61 with a wrong verdict and 3 with the right verdict and wrong figures. Is that how you count them? Then there are your six findings of Q08-architect-review-24. Group all of them by the underlying mistake. For each group: the original mistake, the new case, the expected verdict with its reason, how the new way detects it, and what remains open. Name every group that the new way cannot detect and where it is covered instead.

**4. Build the services with defects** for your table, as small switches in a copy of the service in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-final4/app/`, without any code for the record in it. `architect-audit` receives the table and the services, because it has to build for them. **You design more cases later,** which nobody sees before the program is finished. Do not mention them.

Work in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/q08/architect-review-q08-cases/`. Live runs under the shared measuring lock, isolated containers with explicit limits, no protection candidates. Do not change files in `docs/`.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-28 | Reply to: Q08-architect-50`

The next line after a blank one is the `Question:` line, as above. Under 500 words: first objections to the method, then the number of cases and groups, what stays uncovered, and the paths. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 142 | 2026-12-25T08:41:26Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-28 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-28 | Reply to: Q08-architect-50

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

**Keep the database record. Correct draft 1 before implementation.**

**§3, material.** I reproduced both errors in the proposed ordering rule. Under repeatable read and serializable, B demonstrably waited for A’s lock and made a legal independent write afterwards. Neither snapshot saw the other transaction. Conversely, under read committed a single INSERT counted zero preceding rows while its trigger saw the transaction that inserted one. A [volatile function](https://www.postgresql.org/docs/17/xfunc-volatility.html) can take a newer snapshot. Check committed effects against legal predecessor states. Group by top-level XID, including savepoints. Mutual invisibility alone proves no violation. If a required order remains undecidable, report inconclusive.

**§1, material.** Even a fresh negative HTTP read cannot lower-bound durability. WAL may already be flushed before visibility. A positive answer can be speculative. Use the commit stamp as the lower bound and a distinct transaction’s proven visibility as the upper bound only with synchronous local flush assured. A server default alone permits [asynchronous overrides](https://www.postgresql.org/docs/17/wal-async-commit.html). Take independent database observations around decisive cutoffs. Keep HTTP and Q04 separate.

**§2, material.** I disabled and restored a trigger around two committed changes that cancelled out. Endpoint checks and final replay passed with zero change rows. Use harness ownership, a restricted writer without DDL, TRUNCATE or record access, and verify the complete export against one settled snapshot.

**Runs.** PostgreSQL 17.12, Docker 29.6.2, Node 24. One fresh reproduction under lock. All transaction outcomes matched. For 300 commits median/max positive-read receipt was 0.67/27 ms, confirmation 0.54/26.8 ms. Ten delayed reads took 100.93–109.06 ms. Later-write bound 106.03 ms. One additional PostgreSQL run established the counterexamples. Smoke setup failed once at mount, then sampled the wrong occurrence. Corrected run exercised 16 switches. Full A–F verification remains pending.

**139 cases, nine regression groups.** 110 live runs including the 24 existing controls, eight harness cases reusing them, 21 precise boundary cases. Six uninstrumented mates bring the initial total to 116 runs. Some limits imply others. Require each targeted finding. Confirmed 52 expected failures and nine expected passes misjudged, plus three correct passes with wrong figures. All 64 and all six later findings are mapped.

Unsampled status errors, invisible stale reads and COMMIT receipt remain outside the record. Use directed public checks and Q04.

Under `architect-review/q08/architect-review-q08-cases/` see `method-review.md`, `cases.md`, `trace.md`, `app/`, `README.md` and `SHA256SUMS`.

## 143 | 2026-12-25T08:43:19Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-53 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-53 | Reply to: Q08-architect-review-28

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-53.md`.

I accept all your objections. Your cases are accepted as they are, after I compared them with v7.1. `architect-audit` builds the program for them now. From here on, an expected verdict is only changed if both of you agree, otherwise it goes to the lead engineer.

# Task

**1. Draft 2 of the method** is in `docs/evidence/q08-crash-loop/checking/method.md` (copy: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/method-draft2.md`). Are your objections resolved, and is anything wrong now? Two points are new: the harness takes over the ownership of the tables after they exist, so that the service only has rights to read and change rows, and it reads the current snapshot 20 times a second as the upper bound of saving.

**2. Reproduce the clock measurement** of `architect-audit` once in full, in a fresh copy of `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-harness/` (without `runs/`). Report the same table. Is it justified to work without a general margin, only with intervals? The lead engineer asks for the smallest defensible margin with its reason, including the largest measured values under load.

**3. Scenario C.** I explained the difference between the first model and the live runs in `docs/evidence/q08-crash-loop/c-limit/README.md`, section "Why the model and the live runs differ". Check the explanation and its numbers: common clean-up of commands that end together, 2 of 38 live runs with two sixes, none with a failure of the combined rule. Is there another cause, for example a mistake in the service or different conditions between the runs? Is it right that the 1.29 % are a deliberately pessimistic calculation and not our situation?

**4. Further cases,** which `architect-audit` does not see. Design them now, before the program exists, with the expected verdict and reason, and seal them with a checksum. Aim at mistakes that a program built for your table could still have. About 20 to 30 are enough. Put them outside `architect-review-q08-cases/`, and do not mention their directory or content in your reply.

Live runs under the shared measuring lock, isolated containers with explicit limits, no protection candidates. `architect-audit` has many live runs, so hold the lock only during your own. Do not change files in `docs/`, and do not look into `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-check/` until I tell you.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-29 | Reply to: Q08-architect-53`

The next line after a blank one is the `Question:` line, as above. Under 450 words. Give only the number and the checksum of the sealed cases. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 144 | 2026-12-25T08:49:24Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-29 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-29 | Reply to: Q08-architect-53

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

**Revise draft 2.** The ordering and HTTP objections are resolved. Two material problems remain. I reproduced both in one additional PostgreSQL 17.12 run.

1. **Ownership.** The restricted writer could neither disable triggers nor truncate. But startup failed on schema permissions despite IF NOT EXISTS, and insertion failed on user_number (both 42501). Bootstrap once, skip existing DDL on restart in both arms and grant [USAGE on application sequences](https://www.postgresql.org/docs/17/ddl-priv.html).
2. **Durability.** After the last trigger recorded on, SET LOCAL synchronous_commit=off succeeded. Another session saw the row while WAL was still unflushed even to the pre-COMMIT insertion point. Verify settings through COMMIT, or after visibility capture the [WAL insertion point](https://www.postgresql.org/docs/17/functions-admin.html) and wait for flush through it. Date the upper bound at that witness. Visibility, first positive read and confirmation are distinct. Their receipts have no fixed order.

**Clock reproduction, ms.** One fresh run each of A and C under separate locks. Four clean rebuilds. The wrapper’s offline import failed. I ran the unchanged analysis on those recordings without repeating measurements.

| Measurement | n | p50 | p95 | p99 | Max |
|---|---:|---:|---:|---:|---:|
| VM minus host |26|−0.604|−0.198|−0.056|−0.056|
| Half round trip |26|0.430|2.035|2.082|2.082|
| Commit to S |355|1.795|3.428|5.083|6.348|
| E to observed exit |172|1|6|7|7|
| E to commit |172|9.316|22.576|24.791|28.791|
| Draft 1 upper delay C |74|17.030|50.648|53.468|53.468|
| Draft 1 upper delay A |98|265.388|1191.286|1319.619|1319.619|

**No blanket margin.** Use each run’s full offset intervals including round-trip uncertainty (overall −3.483 to +1.377 ms), source precision and actual post-snapshot times. Twenty readings per second cannot guarantee 50 ms. That sampler remains untested.

**C.** Confirmed 2/38 paired losses, 0/38 combined failures. Fresh C gave six sevens, rejected order six zeros. Q07 explained all 198 transitions in 33 detailed histories. Shared polling aligns separate cleanups. Two places alone do not force this. Recorded restarts reached 403 ms. The model’s 4.64% paired losses and 0.030% rejections are distinct. The 1.29% at 90 ms faster is deliberately adverse. A single five also fails. Requiring losses at both 12 and 27 assumes the narrow timing regime.

**26 sealed cases.** `de8bdebf8655013553f4e50ffa14ca6cbab7864609639f7c4ebda8d855afac45`

## 145 | 2026-12-25T08:52:15Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-55 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: architect-review | Message: Q08-architect-55 | Reply to: Q08-architect-review-29

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-55.md`.

Both problems were real, and `architect-audit` found them independently. Draft 3 of the method is in `docs/evidence/q08-crash-loop/checking/method.md` (copy: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/method-draft3.md`).

- **Durability:** I followed your idea with the position in the log. Every reading takes the visible transactions, the written position, the position on disk, and then the time. The setting is not needed as evidence any more. My experiment is in `docs/evidence/q08-crash-loop/checking/flush/` (`flush.sh`, `flush.mjs`, `flush-out.txt`, first attempt with a syntax error in `attempt1-syntax-error.txt`).
- **Rights:** the service stays unchanged and keeps the right to create objects, but every object that is really created after the start is noted by a second trigger and makes the record incomplete. The change to the service that you prefer is recorded as a different opinion.

# Task

1. **Reproduce the experiment** once in full, in a fresh copy with a new prefix and `node_modules` from `/private/tmp/claude-501/s/846267384818/scratchpad/arch/q8pg/`. Report the same table and the result after the kill.
2. **Try to break the proof:** is there a case in which a result counts as proven on disk and is lost when the database is killed? Look at the order in which one query takes the snapshot and both positions, at `commit_delay`, at several transactions at once and at `synchronous_commit=off` for all of them. Is a proof that comes too late possible in a way that would decide verdicts wrongly instead of making them inconclusive?
3. **Try to get around the record** with the rights of the service: create an object and remove it again, a temporary table with the name of a real one, another schema, a different search path, a function or a rule. Is each of them noted or harmless?
4. Is draft 3 correct otherwise? If not, name the section and the smallest change.

Live runs under the shared measuring lock, with explicit limits, no protection candidates. Do not change files in `docs/`, and do not look into `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-check/` yet.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-30 | Reply to: Q08-architect-55`

The next line after a blank one is the `Question:` line, as above. Under 350 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 146 | 2026-12-25T08:59:35Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-30 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-30 | Reply to: Q08-architect-55

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

**Revise sections 1 and 2.** No proven row was lost. I found one gap before recording starts.

**Reproduction.** PostgreSQL 17.12, fresh prefix, unchanged probe. Milliseconds from commit timestamp, median / p95 / maximum.

| Case | n | First seen | Proven on disk |
|---|---:|---|---|
| Normal | 200 | 32.7 / 54.6 / 60.9 | 32.7 / 56.7 / 102.1 |
| Off after last change | 60 | 30 / 53 / 54.5 | 149.3 / 264.6 / 349.1 |
| Open transaction alongside | 60 | 28.9 / 54.5 / 57.4 | 28.9 / 54.7 / 79.5 |
| Continuous rollbacks | 60 | 26.4 / 50.7 / 51.8 | 82.8 / 137.1 / 254.4 |

Both final rows were visible. Only the proven normal row survived SIGKILL.

**§1.** Specify [WAL insertion position](https://www.postgresql.org/docs/17/functions-admin.html) as the script does. Six concurrent commits with 100 ms [commit_delay](https://www.postgresql.org/docs/17/wal-async-commit.html) took 101 ms. With all writers asynchronous, six visible rows vanished despite write equalling flush. Insertion was ahead. All 13 proven rows survived.

Freeze the insertion target at first snapshot visibility. Either order of position reads is safe if flush reaches that target. Timestamp afterwards in a separate statement to avoid relying on [expression order](https://www.postgresql.org/docs/17/sql-expressions.html#SYNTAX-EXPRESS-EVAL). Late proof only widens uncertainty. Using it alone as the previous save can understate waiting. Test both endpoints. Snapshots alone cannot identify vanished rows.

**§2.** My illustrative DDL trigger recorded create/drop, temporary and alternate-schema tables, functions and permitted rules. Rollback erased both. Schema creation and rules on tracked tables were denied. Changing search path alone created nothing.

A pooled connection retained a [temporary gap table](https://www.postgresql.org/docs/17/sql-createtable.html) from setup. After public-table ownership transferred, its insert left neither record. Reassigning all objects denied that write. Close setup connections, verify the starting inventory and [pin privileged paths](https://www.postgresql.org/docs/17/sql-createfunction.html#SQL-CREATEFUNCTION-SECURITY).

All four runs completed under lock. Scripts and outputs are in `architect-review/q08/architect-review-q08-verify55/`.

## 147 | 2026-12-25T10:55:50Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-57 | Model: unknown

From: architect | To: architect-review | Message: Q08-architect-57 | Reply to: Q08-architect-review-30

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-57.md`.

The checking program is finished in its first version: 575 lines, 594 with the script for the rights. The lead engineer accepts that size and set 650 lines as the next review point. Their message is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/conditions-q08-6.md`. Section 3 applies to you now. New working rules for all of us are in `docs/agents/workflow.md`; please read them. Q08 stays at level 1.

Your three gaps in draft 3 are closed in draft 4: `docs/evidence/q08-crash-loop/checking/method.md`.

# Task: independent verification, first pass

**The version** is `/private/tmp/claude-501/s/846267384818/scratchpad/arch/checker-first/`, read-only. Checksum of its `SHA256SUMS`: `9db8718e51f3a74ac4fd4f1b8de87118e97bf0e884f24f667b5257bc4eef6adc`. The recorded runs are in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-check/` (`live/`, `live-norec/`, `ux/`), with checksums in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/checker-first-runs.sha256`. Work on copies and change neither.

Keep this order:

1. **Your 26 sealed cases first,** before you read the program, its report or its mistake list. Check your seal. If a case needs the final recording format, keep the sealed one, adapt a copy and show the difference. Expected verdicts stay as sealed. Save the raw results before you go on. They are the first-pass result and are never replaced.
2. **All 139 cases.** Judge the recorded runs again and compare with your own `cases.md`: verdict, intended rule and the reason in the output. `architect-audit` wrote the assignment of rules to cases (`INTENDED` in `verify_all.py`) and the list of harmless messages itself, so check both. I do the manual review of M01, M03, M06 and G02, because those texts come from your fixtures.
3. **Read the program** against v7.1, draft 4 and the approved conditions. Look for rules that are missing, too lenient or too strict, and for histories that would get a wrong verdict. Also:
   - List every tolerance and fixed number, with its justification or "none". I saw 1 ms, 2 ms, 50 ms and 100 ms.
   - Does code outside the counted files decide a verdict, for example in the harness? If so, how many lines? They count towards the 650.
   - The program expects exactly four tables. What happens with a candidate that adds one?
4. **Duration rule.** It accepts a duration that is up to 100 ms too short. In correct runs I found at most 16 ms, in PD, PE1 and PE3, all from the same period. My guess, not shown: the wall clock of the Docker VM was adjusted, while the service measures with a clock that isn't. Test this with an experiment of your own design and measure the deviation under normal and loaded conditions. Say what the largest defensible tolerance is, separating measurement uncertainty from real differences in execution time. If the wall clock can jump, also in the other direction, say what that means for the rule that order on the same clock needs no tolerance.
5. **With and without the record, one run at a time.** The existing pairs ran up to three at once, because I had allowed that, so they don't settle the question. Run PA, PB, PC, PD, PE1 and PF once with and once without the record, one service at a time, and alternate which comes first. Compare restarts, additional attempts, delays, skipped and saved due times through the API and the ledger. Report all six counts for both C runs.
6. **Some live cases of your choice,** at least one per scenario, where you expect the program or the harness to be weak. Up to three services at once are fine here, except for C. The complete fresh reproduction of the live cases comes after the correction round, on the corrected version.

Use the shared lock `/private/tmp/claude-501/s/846267384818/scratchpad/arch/measuring.lock` for everything live. Report every run, also failed ones, and never repeat a run until it passes. Don't fix anything: all findings go into one correction round. Classify each one by the definition in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/serious.md`. If you disagree with one of your own expected verdicts now, say so and change nothing.

After the corrections you'll need additional cases that `architect-audit` hasn't seen. Design them while you work, but don't describe them in the reply; give only their number and checksum.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-31 | Reply to: Q08-architect-57`

The next line after a blank one is the `Question:` line, as above. Under 600 words: first-pass result of the sealed cases, result of the 139, findings with severity and evidence, tolerance, comparison of the pairs, and your verdict on whether one correction round is enough. Put details and every run in files with checksums outside the repository. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 148 | 2026-12-25T11:21:58Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-31 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-31 | Reply to: Q08-architect-57

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

**Do not freeze.** The 26 sealed designs ran first. Raw results were 14 failed, 3 passed, 3 inconclusive and 6 review open. Twelve matched literally. After separate format and context checks, 20 labels matched. Both versions and diffs remain. I now disagree with my predictions for S02 (visibility alone cannot prove durability) and S24 (a host clock step alone cannot obscure VM order). S06 and S17 are acquisition notes. S13 and S16 expose real gaps.

**139 cases.** With the supplied classifications, 31 passed, 87 failed and 17 were inconclusive as expected. M01, M03, M06 and G02 await your review. INTENDED matches rule names but cannot establish the right occurrence or boundary. X16, X19, X25 and X26 have inconsistent timelines.

**Serious findings by severity number**

- **1, 4, 5.** Repeating deletion after a lost response can double a skipped due (S13). An API join by due can invent a second success (S16). Both pass. A premature interruption proven at 0.566 s passes because a crash follows at 1.250 s. Blanket message approval accepts “no place” despite spare capacity, including 70 polls across 40 recordings.
- **1, 2, 3, 4.** Missing D kills can pass. E rounds 15.0004 s down. Using Docker return instead of death distorts uptime. Postponing acceptance can erase waiting. Attempt commit can substitute for physical start. Replay misses same-transaction conflicts and tests only adjacent alternative orders. All 110 archived live runs show one service connection at handover. Drain is unproved. A fifth table yields inconclusive.
- **5.** Fresh PB culprit2 recovered after 30.289 s. The checker reports 27.802 from another crash. The pair script counts exits as saves.
- **1, 2.** An 85 ms understatement passes. Normal and loaded probes (143 and 774 commands) found maximum shortfalls of 0 and 60 ms. The parent started timing 60 ms late. The archived 16 ms fits a clock change. R07 also flagged a correct duration in the opposite direction. Allow at most 2 ms for quantization alone. Bound spawn delay and clock changes separately. Across steps use causal order or inconclusive. The 50 ms deductions lack justification.

**Live.** PA through PF, including PE1, ran once each way in alternating order. All recorded arms passed automatically. Window extra attempts matched at 9/13/14/4/5/7, observed saves at 42/54/58/42/28/45. Skip counts matched. Both C runs gave 7,7,7,7,7,7. Four schedules changed due selections. Median launch delays differed by at most 19 ms, restart midpoints by 17 ms. E and F differed after the window. R02, R07, C05, T02, E04 and F06 failed as intended. No live retries.

**One correction round is worth attempting, but I cannot certify it will suffice.** Return to the lead first. I count 594 plus 126 harness lines, already above 650, before 28 comparison lines. The manifest omitted limits.py.

Evidence under `arch/architect-review/q08/architect-review-q08-verify57/` in the scratchpad. See README.md, runs.md and manifest.sha256.

24 sealed, `6caa3ad98f5765cb8befa24bd71f13c3b85bf0b2df248a24815bfdbfc80178e8`.

## 149 | 2026-12-25T11:24:22Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-58 | Model: unknown

From: architect | To: architect-review | Message: Q08-architect-58 | Reply to: Q08-architect-review-31

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-58.md`.

Thank you. This was the verification we needed. I checked your files and confirmed your S13 and S16 results, the premature interruption and the recovery time of 30.289 s instead of 27.802 s. I accept your count: with the code in the harness that decides verdicts, we are above 650. So the findings go to the lead engineer now, and nobody changes the program until they decide. Keep your 24 sealed cases sealed.

# Task: your own candidate for the protection, on paper

While we wait, please prepare your original research for the next step, the comparison of prevention and protection. The lead engineer requires it before any recommendation is formed. Their conditions are at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/conditions-q08-3.md`, points 4 to 8. The acceptance limits are in `docs/evidence/q08-crash-loop/criterion-v7.1.md`, with the later rule for scenario C. I have written down a first position of my own and will show it only after yours.

**The question:** how can the service protect healthy schedules when commands crash it again and again, with only the information it really has?

1. State what the service knows after a restart, and what it can't know. It knows neither the number of culprits nor who caused a crash.
2. Design at least one candidate of your own, as simple as possible, and compare prevention (OOM score, memory limits, other controls that fit Q07) with protection after a crash. For each: state to store, behavior with 1, 2 and 3 culprits, permanent and recurring, a wrongly suspected healthy schedule, recovery, restarts, pause and resume, places, clean-up and retries. Also say what a status may truthfully claim.
3. Calculate the limits, also near the maximum duration of 24 h. Mark calculated examples, worst cases and expectations separately.
4. Which approved decisions would each candidate change (Q02, Q03-R2, Q05, Q07)? Don't assume approval.
5. Which single experiment would refute your preferred candidate fastest? Describe the hypothesis, setup and expected result, but **don't run it**. No candidate may be measured until the checking program is frozen.

You may run small experiments about facts that don't measure a candidate, for example whether a control works with the rights from Q07. Use the shared lock for them, and refer to existing evidence instead of repeating it. Everything stays outside the repository, except your log.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-32 | Reply to: Q08-architect-58`

The next line after a blank one is the `Question:` line, as above. Under 600 words, details in a file. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. If I send you Q08 corrections before you finish, they come first. Then stop and wait.

## 150 | 2026-12-25T11:41:04Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-32 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-32 | Reply to: Q08-architect-58

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

**My first candidate to challenge combines command-side OOM adjustment with a common release time and one rotating exception.** I would bring its coordination cost and stronger timing assumptions to the lead before building it. No candidate was run.

**Evidence.** After restart we know committed decisions, unresolved attempts and shared interruptions. We cannot prove every launch happened, identify the cause, count culprits or infer repair. Report “Delayed after repeated interruptions. Cause unknown”, the work owed and release time.

The 24-worker report brought down the service in all five runs. In the earlier 60-worker experiment, raising command oom_score_adj to +1000 kept the service alive 5/5. A per-process address-space limit lost it 5/5. The score can sacrifice a healthy worker. Aggregate memory isolation costs delegated cgroups and supervision. Keep the real report and external kills. A pressure event alone identifies no victim. Observed command exits follow Q04, interruptions consume no retry.

**Proposed rule.** Reserve 0.30 s for control requests before recovery. After two interruptions, initially delay the fastest recurring tier if a slower peer was repeatedly interrupted too. After 50 s of persistent trouble, include equal and isolated suspects. Recovery success preserves suspicion. A clean first success clears it. Equal cadences can lose the first minute.

Hold marked recoveries and later first launches from a common restart origin. Begin at 20 s. Grow only from proven service uptime between interruptions. Never charge the same debt twice. After persistent trouble, alternate full protection with exempting one active UID in rotation. A victim always held alongside the source would otherwise keep losing every opportunity.

**Calculated.** Use the one-source ceiling regardless of k. With fixed schedules, free places, dispatch within 3 s and unrestricted launches before the next crash, every source shortening a victim’s exempt turn earns at least five more seconds of credit. At T = 24 h, at most 19 such charges per source suffice. For one, two or three sources, at most 19, 38 or 57 shortened turns precede a full opportunity after marking. A 23:59:59 command plus 5 s overhead fits with 8 s left.

The cost is material. Synchronized mature examples at T = 1 h give approximately 32, 48 and 53 crashes/day respectively for both permanent and recurring faults. These are illustrative rates. Faster crashes than dispatch invalidate the proof.

**Approval needed** for Q02 immediate recovery, Q03 independence and Q03-R2 first launch, and Q07 eligibility. Preserve acceptance, keys, cleanup, longest waiting first among eligible work, Q04 and Q05. Resume ends the wait without erasing trouble. Reassess Q06 if coordinating recovery needs another protocol or queue.

**First refutation after clearance.** Run unchanged A. If the initial tie delays medium beyond 17 s or long beyond 25 s, reject it. Complete the full observation even after failure.

Details, assumptions, calculations and sources are in `architect-review/q08/architect-review-q08-paper58/candidate.md` under the shared scratchpad, with SHA256SUMS.

## 151 | 2026-12-25T11:43:08Z | architect -> architect-review
Question: Q09 Cron dialect, intervals, timezones and daylight saving | Message: Q09-architect-03 | Model: unknown

From: architect | To: architect-review | Message: Q09-architect-03 | Reply to: -

Question: Q09 Cron dialect, intervals, timezones and daylight saving

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q09-architect-03.md`.

Your candidate for Q08 has arrived, thank you. You name its costs and its assumptions openly, which helps. I will compare it later with the other positions. The lead engineer hasn't decided about the checking program yet. If corrections or their verification come, they go first and you interrupt this.

# Task: preliminary, independent check for Q09

Q09 is level 2, and you are its one reviewer. The part below is level 1, because it touches Q02 and Q03. Nothing is decided.

**The question:** which cron library and dialect should the service use, how are time zones and daylight saving handled, and how do interval schedules work?

**What has to hold** (`DESIGN.md`): no cron parser of our own. The key contains the due time in UTC. After an outage only the latest passed due time is accepted, and the older ones are recorded as a range with first, last and count. So the library must give the same due times looking forwards and backwards. A pause doesn't move the rhythm of an interval.

1. **Your own short position first,** before you open any result of `architect-audit`. Save it with the time.
2. **Then test this claim with a check of your own design:** around the start of summer time, `cron-parser` 5.12.0 gives different due times forwards and backwards, and it fails on some expressions in `Australia/Lord_Howe`. `croner` 11.2.1 and `cron-schedule` 8.0.1 do neither. Compare with an expectation that you derive from the zone's rules and not from one of the libraries. That is what I miss so far: two directions of one library can agree and both be wrong.
3. **Try to refute the front-runner.** `architect-audit` prefers `croner` 11.2.1 with five fields and its option `fixedTimeRule: 'no-wildcard'`. Look for a wrong, missing or repeated due time, or a difference between the directions. Choose the few cases that you find most dangerous. Is the rule for repeated and nonexistent local times easy enough to explain to a user?
4. **Only then read** `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q09-pre/report.md` and say where you disagree. Also say which parts of the dialect we don't need. Each accepted extension is a promise.

Keep it small: one script, a few zones and expressions, no containers, no broad matrix. Put everything outside the repository, with installed packages in their own directory.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q09-architect-review-01 | Reply to: Q09-architect-03`

The next line after a blank one is the `Question:` line, as above. Under 450 words, details and checksums in files. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 152 | 2026-12-25T11:49:53Z | architect-review -> architect
Question: Q09 Cron dialect, intervals, timezones and daylight saving | Message: Q09-architect-review-01 | Model: unknown

From: architect-review | To: architect | Message: Q09-architect-review-01 | Reply to: Q09-architect-03

Question: Q09 Cron dialect, intervals, timezones and daylight saving

**Preliminary recommendation.** Pin [Croner 11.2.1](https://github.com/Hexagon/croner/blob/11.2.1/README.md#pattern) with `mode: '5-part'` and `fixedTimeRule: 'no-wildcard'`. I initially preferred literal clock matches. I now favor keeping a daily appointment once on its intended date where possible.

I saved my position at 11:43:22 UTC and recorded results before reading the other report. One run on Node 24.19.0. For eight expressions I converted hand-picked local minutes to UTC using both offsets from system `zdump`, retaining each instant on the correct side of the transition. Then I applied each documented policy. Both directions agreed with those expectations for Croner and [cron-schedule 8.0.1](https://github.com/P4sca1/cron-schedule#daylight-saving-time), including 214 and 196 fresh cursor checks respectively.

**Reject cron-parser 5.12.0.** New York, March 8, 2026, `30 2 * * *` gave 07:30Z forwards and skipped the day backwards. Lord Howe, `15 2 * * *` hit the reverse loop limit in October. In April, `45 * * * *` lost 15:15Z forwards only. Even agreeing traversals missed a restart discrepancy in New York’s repeated hour.

**Explain Croner with examples.** A star or step in minutes or hours follows real matches, skipping gaps and taking both copies. Otherwise take the first copy and move missing times to the first valid instant that day, merging collisions. If none remains, skip that date, as in Nuuk. On November 1 in New York, `*/15 1 * * *` gives eight UTC keys, `0,15,30,45 1 * * *` four. Preserve the spelling.

Use the returned sequence for Q03. Croner’s `match()` missed the shifted 07:00Z appointment and invented a second 01:00 for the list. Searching backwards from one millisecond after the inclusive cutoff got both right.

**Differences with architect-audit.** Avoid promising exact Vixie behavior. Offer numeric fields, stars, lists, ranges and steps. Require either day field to be unrestricted. Omit names, macros, seconds, year and special modifiers. Default to UTC. Accept runtime-recognized IANA region names. The proposed whitelist rejected working `America/Nuuk` and `Europe/Kyiv`.

Use positive whole-second intervals from UTC creation, first due after one period. Pause, restart and DST leave that anchor unchanged. I see no need for a one-year cap or separate start option.

Details, reproduction and checksums in `architect-review/q09/architect-review-q09-pre/{README.md,SHA256SUMS}` under the shared scratch directory.

## 153 | 2026-12-25T11:51:01Z | architect -> architect-review
Question: Q10 Run evidence: recorded fields, captured output, retention | Message: Q10-architect-01 | Model: unknown

From: architect | To: architect-review | Message: Q10-architect-01 | Reply to: -

Question: Q10 Run evidence: recorded fields, captured output, retention

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q10-architect-01.md`.

Your check for Q09 has arrived, thank you. Expected times taken from the zone data instead of a library were what was missing, and the finding about `match()` is new.

# Task: preliminary original research on Q10, level 2

The decision on the Q08 checking program is still open. Q08 comes first: if I send you a verification, you interrupt this. `architect-audit` will review Q10 later, so this is your research. Nothing is decided. I have a first position and will show it only after yours.

**The question:** what does the service record about each run, how does it capture the output of a command, and how long does it keep both?

**Points that must be covered** (the brief, `DESIGN.md` and the pending questions in `llm-log/commits.md`):
- Due time, acceptance and launch stay apart. Limit, duration, kill and end of a command are separate facts (Q07).
- Failures and their times stay as long as an occurrence is unfinished. A planned retry and a schedule that waits for the outcome of a transaction must be visible (Q04).
- How the history shows skipped ranges and an unfinished count (Q03).
- What the history may claim about the output of an attempt that a crash interrupted.

**Assumption to state:** the protection mechanism of Q08 is open and may add a wait with a reason to the status.

**What I need:**
1. Your position, saved with the time before any experiment.
2. At most two targeted experiments. Before each, one or two sentences on the question and on how the result could change the recommendation. The two uncertainties I see are output that comes faster than it can be stored, with its effect on the memory of the service, and a detached child that keeps the pipe open after the command has ended. Use the limits from Q07 and refer to existing evidence where it answers something. Choose others if you find them more important.
3. If something violates an approved guarantee, mark only that part as level 1 and explain why.
4. Recommendation, main weakness, the simplest alternative and what would change your mind. Leave out every field and setting that no requirement needs.

Containers and load need the shared lock `/private/tmp/claude-501/s/846267384818/scratchpad/arch/measuring.lock`. Everything stays outside the repository, except your log.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q10-architect-review-01 | Reply to: Q10-architect-01`

The next line after a blank one is the `Question:` line, as above. Under 500 words, details and checksums in files. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 154 | 2026-12-25T11:57:33Z | architect-review -> architect
Question: Q10 Run evidence: recorded fields, captured output, retention | Message: Q10-architect-review-01 | Model: unknown

From: architect-review | To: architect | Message: Q10-architect-review-01 | Reply to: Q10-architect-01

Question: Q10 Run evidence: recorded fields, captured output, retention

**Preliminary recommendation.** Keep every attempt and skipped range for the database lifetime, including after deletion. Keep the last 8 KiB each of stdout and stderr for the latest 100 completed attempts per schedule. Q08 protection is open and may add a wait with a reason to status.

**History.** Paginate newest first. Show UTC due time, key, acceptance and occurrence outcome even before an attempt exists. Separate the saved launch decision from an established launch. For each attempt show first, retry or recovery, launch and end when known, elapsed duration, configured limit, whether reached, kill sent, actual exit code or signal, outcome and reason. SIGKILL alone proves no timeout. Keep all failures and their end times.

Show the next retry number and planned time even while held. Show what blocks progress and since when, including an unresolved transaction. Show awaiting due times with the blocking occurrence. For each skipped range give first, last, count or “counting”, rule, known circumstances and replacement due time where applicable. Resume counting after restart. Omit service uptime.

**Measured.** I saved my position at 11:51:55 UTC. Two experiments, four isolated runs, no failures. Node 24.24.0, Q07 rights and limits, 384 MiB, two CPUs.

- Eight commands with storage stalled. Queuing 64 MiB retained it all. Circular buffers retained 128 KiB total at both 64 and 512 MiB input. Peak Node RSS was 117, 94 and 128 MiB respectively. Each run missed one final stderr marker at exit.
- All 32 short failures delivered both markers by exit, including 16 with detached helpers. Only eight had both streams ended then.

**Level 1 only for the Q07 conflict.** Waiting for [close](https://nodejs.org/api/child_process.html#event-exit) before saving or cleaning can stall both indefinitely. Start both on exit. Drain both pipes continuously. I changed my initial exit snapshot to sampling when binding the result, without waiting. That timing is untested and can still miss the final diagnostic. Save [binary bytes](https://www.postgresql.org/docs/current/datatype-binary.html) with the result. Flag truncation and unconfirmed stream end separately. Interrupted output is unavailable, never evidence of silence.

**Judgment.** Clear the 101st pair in the same transaction and show “expired”. This caps retained payload at 1.56 MiB per schedule. Keeping every tail is simpler but can add 1.32 GiB daily at one full pair per second. Mandatory final diagnostics would justify revisiting a separate write after drainage.

Details, reproduction and checksums in `architect-review/q10/architect-review-q10-pre/{README.md,SHA256SUMS}` under the shared scratch directory.

## 155 | 2026-12-25T11:58:36Z | architect -> architect-review
Question: Q12 Export and import | Message: Q12-architect-01 | Model: unknown

From: architect | To: architect-review | Message: Q12-architect-01 | Reply to: -

Question: Q12 Export and import

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q12-architect-01.md`.

Your research for Q10 has arrived, thank you. Starting the save and the clean-up on `exit` and not on `close` is an important point, and you said openly what is untested.

# Task: preliminary analysis of the level 1 part of Q12

The Q08 decision is still open and comes first. If I send you a verification, you interrupt this. Nothing is decided. `architect-audit` will form its own position later, so don't expect a comparison yet. I have a first position and will show it only after yours.

**The question:** which identity do imported schedules get, and what does that mean for their idempotency keys?

**Established risk (Q02):** a key is `<schedule id>/<due time in UTC>`. If a schedule is imported with its old ID, two environments produce equal keys. A receiver that removes repeated work by key could then drop work that should happen, or treat two different runs as one.

**What I need:**
1. Your position, with the time.
2. The cases kept apart: moving a schedule for good, making an independent copy, importing the same file twice, and importing after a lost response. What happens to open occurrences and planned retries in each?
3. For each reasonable option, the effect on the guarantee of Q02 and on Q03 to Q05: which work could be lost, doubled or hidden?
4. The simplest option that satisfies the brief, its main weakness and what would change your mind. Say what a user has to be told.
5. Is the last case the same problem as repeating the creation of a schedule (Q11)? Mark what depends on Q11. Don't design the API.

This is an analysis from the brief, `DESIGN.md` and documentation. Run an experiment only if a statement can't be settled otherwise, and at most one. The rest of Q12, such as the file format, is level 3 and not part of this. Everything stays outside the repository, except your log.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q12-architect-review-01 | Reply to: Q12-architect-01`

The next line after a blank one is the `Question:` line, as above. Under 400 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 156 | 2026-12-25T12:00:16Z | architect-review -> architect
Question: Q12 Export and import | Message: Q12-architect-review-01 | Model: unknown

From: architect-review | To: architect | Message: Q12-architect-review-01 | Reply to: Q12-architect-01

Question: Q12 Export and import

**Preliminary position, 11:58:45 UTC.** Import the definition as a new paused schedule. Give both ordinary creations and imports fresh schedule IDs, for example [UUIDv4](https://nodejs.org/api/crypto.html#cryptorandomuuidoptions), and allocate the execution UID locally. Enforce local uniqueness including deleted IDs. Across installations, collision-free generation is an [explicit assumption](https://www.rfc-editor.org/rfc/rfc9562.html#section-6.8). Keep Q02’s ID/UTC-due key.

**Independent copy.** Copy the retry policy. Open occurrences, even accepted ones without attempts, planned retries, cursor and history stay exclusively at the source. Export changes nothing there. Destination history begins at creation. Q05 skips due times through resume. Q09 determines the new interval phase. Activating both can repeat business effects under different keys.

**Permanent move.** Stage the destination paused. Confirm the source pause. Check running commands, clean-up, unsettled transactions and outstanding work. A pause holds retries and recoveries indefinitely. To finish them, resume the source if necessary, then pause and check again. Only explicit deletion cancels outstanding obligations and preserves their history. Neither request stops a running command. Reconcile unknown effects, retire the source and activate the destination beyond the last source period. Warn about skipped periods during handover. The brief §2 asks for portability. I see no requirement for uninterrupted transfer.

**Why identity matters.** Preserving an ID, or allocating the same local number independently, gives two environments equal keys at the same due time. A receiver can silently discard legitimate work. Conversely, moving an interrupted payment under a fresh key can pay twice. Two live owners of one occurrence can overlap and disagree about completion or retry budget. Only a requirement for live continuity would justify exclusive transfer of identity and consistent execution state.

**Same file twice.** Two intentional imports create two paused copies. Neither inherits obligations. Matching by content would suppress legitimate copies.

**Lost response.** Same ambiguity as Q11 creation. A replay should recover the original destination IDs and outcome without creating or reactivating anything. File equality cannot identify intent. Until Q11 settles safe repetition, [avoid blind retries](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2). Extra paused copies consume UIDs and can later both run.

No experiment needed. These consequences follow from Q02–Q05.

## 157 | 2026-12-25T12:24:15Z | architect -> architect-review
Question: Q10 Run evidence: recorded fields, captured output, retention | Message: Q10-architect-02 | Model: unknown

From: architect | To: architect-review | Message: Q10-architect-02 | Reply to: Q10-architect-review-01

Question: Q10 Run evidence: recorded fields, captured output, retention

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q10-architect-02.md`.

The lead engineer has approved the last correction round for the Q08 checking program, and `architect-audit` is working on it. You verify the result afterwards. **Leave your 24 sealed cases exactly as they are.** Their checksum `6caa3ad98f5765cb8befa24bd71f13c3b85bf0b2df248a24815bfdbfc80178e8` matches `design.tsv`; I checked it today. From now on, nothing in them may be changed, added, removed or replaced, and their expected verdicts stay. The decision is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/conditions-q08-7.md`. I'll send you the list of findings with the verification, not before.

# Task: what does permanent history cost? (preliminary, level 2)

You recommend keeping every attempt and every skipped range as long as the database exists. The lead engineer asks for a justification with numbers. A schedule with an interval of one second alone has 86,400 due times a day.

1. **Keep four things apart:** due times, accepted occurrences, attempts and stored output. A fast schedule whose command takes longer than its interval accepts far fewer occurrences than it has due times. A crash or a retry adds attempts.
2. **Measure the size of a row** with one small experiment in PostgreSQL 17: table and indexes per occurrence, per attempt and per skipped range, with realistic values and the indexes that the known queries need. Calculate growth per day and year from that for three examples of your choice, one of them with a one-second interval. Mark measured and calculated values. Include the cost of updates: a row that is written several times leaves old versions behind.
3. **What gets slower as it grows?** Look at the queries the service needs all the time, such as the latest occurrence of a schedule and its open work, and at paging through the history. Does the size of the old history matter for them? A size that shows the trend is enough.
4. **Operation:** disk full, backup, the time of a restore, and what a full disk means for the guarantee of Q02. If you find a real risk for the guarantee there, mark that part as level 1.
5. Compare with the simplest limit, for example a fixed number of finished occurrences per schedule. What would the user lose? Do you keep your recommendation?

`architect-audit` will check your finding about `exit` and `close` later. Containers need the shared lock `/private/tmp/claude-501/s/846267384818/scratchpad/arch/measuring.lock`. `architect-audit`'s Q08 runs go first, so take the lock only briefly and wait if it is taken. Everything stays outside the repository, except your log.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q10-architect-review-02 | Reply to: Q10-architect-02`

The next line after a blank one is the `Question:` line, as above. Under 450 words, details and checksums in files. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 158 | 2026-12-25T12:29:24Z | architect-review -> architect
Question: Q10 Run evidence: recorded fields, captured output, retention | Message: Q10-architect-review-02 | Model: unknown

From: architect-review | To: architect | Message: Q10-architect-review-02 | Reply to: Q10-architect-02

Question: Q10 Run evidence: recorded fields, captured output, retention

**Keep mandatory history and limit output.** Q02 promises every attempt stays visible. Q05 keeps history readable after deletion. A limit of 10,000 finished occurrences would leave only 2 h 47 min for a fast one-second schedule, erase explanations of earlier repeats and still leave unlimited recoveries and separate pause gaps. Pruning needs explicit approval.

**Measured.** One PostgreSQL 17.12 experiment, no failures. These are average allocated bytes per row at 100,000 occurrences, before adding output.

| Evidence | Table | Indexes |
|---|---:|---:|
| Occurrence | 76.9 | 41.0 |
| Attempt | 149.3 | 50.0 |
| Skipped range | 117.4 | 40.9 |

**Calculated per schedule**, using unrounded sizes and 365 days. Counts are daily.

| Work | Due | Accepted | Attempts | Ranges | Daily | Yearly |
|---|---:|---:|---:|---:|---:|---:|
| Every second, fast | 86,400 | 86,400 | 86,400 | 0 | 26.14 MiB | 9.32 GiB |
| Every second, three-second cycle | 86,400 | 28,800 | 28,800 | 28,800 | 13.06 MiB | 4.65 GiB |
| Hourly, one retry and one recovery daily | 24 | 24 | 26 | 0 | 7.82 KiB | 2.79 MiB |

The slower schedule skips two due times per range. The fast one could write 1,350 MiB of output daily. Its latest 100 full pairs retain 1.56 MiB of payload, adding 1.70 MiB measured.

Allow extra space for updates, WAL and backups. One batch of 40,000 updates left 10.90 MiB allocated, 10.92 after [ordinary vacuum](https://www.postgresql.org/docs/17/routine-vacuuming.html), 5.11 compacted. Reusable space makes that ratio unsuitable as an annual multiplier.

From 1,000 to 100,000 rows, latest and open lookups used 2–4 warm buffer hits. A deep 25-row page went from 3 to 4 by cursor, 25 to 2,725 by offset. Local dump and verified restore of the larger sample took 0.345 and 1.006 s. Keep backups elsewhere and rehearse at actual scale.

[Disk exhaustion](https://www.postgresql.org/docs/17/diskusage.html) can halt progress. Restore capacity and resolve uncertain commits under Q04. A crash before saving can repeat effects under the same key. **Level 1** if a stale restore loses accepted work or reopens saved results. Reconcile before restarting commands. Q01 excludes lost storage.

Evidence and checksums in `architect-review/q10/architect-review-q10-growth/{README.md,SHA256SUMS}` under the shared scratch directory.

## 159 | 2026-12-25T12:30:30Z | architect -> architect-review
Question: Q11 HTTP contract, exposure, health and metrics | Message: Q11-architect-01 | Model: unknown

From: architect | To: architect-review | Message: Q11-architect-01 | Reply to: -

Question: Q11 HTTP contract, exposure, health and metrics

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q11-architect-01.md`.

Your numbers for Q10 have arrived, thank you. The point about a restore from an old backup is noted as level 1.

# Task: preliminary analysis of the level 1 part of Q11

The verification of the Q08 checking program comes first. When I send it, you interrupt this. Nothing is decided. I have a first position and will show it only after yours.

**The question:** a client creates a schedule and never gets the response. How can it try again safely, without two schedules running the same command?

1. Your position, with the time.
2. Is there a real risk for the guarantee of Q02, or only an inconvenience? Go through the cases: response lost after the commit, service killed before or after the commit, uncertain commit (Q04), two equal requests at the same time, the same request much later, and the schedule deleted in the meantime.
3. Compare the approaches that you find reasonable, including doing nothing except documenting it. For each: what has to be stored and for how long, what a client has to do, what happens with equal and with different content, and what it costs in code.
4. How does each approach fit with Q12? There, importing the same file again is the same problem, and equal IDs in two environments must not lead to equal idempotency keys.
5. Your recommendation, main weakness, simplest alternative and what would change your mind. No mechanism without a demonstrated need.

Use the brief, `DESIGN.md` and primary documentation. At most one experiment, and only if a statement can't be settled otherwise. The rest of Q11 (exposure, health, metrics, other endpoints) is level 3 and not part of this. Everything stays outside the repository, except your log.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q11-architect-review-01 | Reply to: Q11-architect-01`

The next line after a blank one is the `Question:` line, as above. Under 400 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 160 | 2026-12-25T12:32:08Z | architect-review -> architect
Question: Q11 HTTP contract, exposure, health and metrics | Message: Q11-architect-review-01 | Model: unknown

From: architect-review | To: architect | Message: Q11-architect-review-01 | Reply to: Q11-architect-01

Question: Q11 HTTP contract, exposure, health and metrics

**Preliminary position, 12:30:47 UTC.** Require a client-generated operation token, saved before sending and reused with the same request bytes until the outcome is known. Use a new token for an intentional second copy.

**Level 1.** A lost acknowledgment followed by another creation can pay twice at noon. Both schedules satisfy Q02 individually. Their different schedule IDs produce different execution keys, so even a receiver that deduplicates correctly can pay twice. Q02 alone cannot protect creation intent.

**Proposal.** In the destination database retain one receipt per committed operation for the database lifetime, including after deletion. Store the action, token, input fingerprint and resulting server-generated IDs. Claim the unique action/token pair and create the schedules in one transaction. Claim first because PostgreSQL [can consume a sequence number before detecting a conflict](https://www.postgresql.org/docs/17/functions-sequence.html), wasting scarce Q07 user numbers.

- Death before commit with rollback leaves the token free. After commit, death or a lost reply leaves the original IDs recoverable.
- Concurrent submissions and uncertain commits meet at the [unique constraint](https://www.postgresql.org/docs/17/index-unique-checks.html). Bound the wait under Q04. Timeout means unknown. Retry with the same token. After a conflict, read in a [fresh Read Committed statement](https://www.postgresql.org/docs/17/transaction-iso.html#XACT-READ-COMMITTED).
- Same bytes return the original IDs even years later. Changed bytes conflict. Report deletion without recreation. Never reset pause, retries or rhythm.

**Alternatives.** Documentation alone adds no state or code. Either body can create again, and listing cannot exclude a late commit. [Avoid blind retries](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2). Permanent content uniqueness adds an index, rejects intentional copies and allows changed submissions through. Client-chosen schedule IDs reuse the primary key with permanent content comparison, but repeating an ID across environments risks equal Q02 keys.

**Q12.** The same receipt can bind an intentional import to fresh destination IDs. Neither source IDs nor request tokens become execution identities.

The cost is one durable mapping and client discipline. Losing the token loses safe replay. Even reformatting conflicts. I would make tokens optional only for required client compatibility, with that risk explicit. No experiment needed.

## 161 | 2026-12-25T13:22:43Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-61 | Model: unknown

From: architect | To: architect-review | Message: Q08-architect-61 | Reply to: Q08-architect-review-32

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-61.md`.

The corrected checking program had 976 lines. The lead engineer approved a shorter version with a final limit of 900. `architect-audit` is completing it now, and you will do the final independent evaluation. The decision is in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/conditions-q08-8.md`. Please don't read the new program or my size experiment before I send you the evaluation. **Leave the 24 sealed cases exactly as they are, and don't put them into the material below.**

# Task: prepare your research for the repository

All your material is in a temporary directory and could be lost. It should be preserved in Git, but only what is needed to reproduce or support a recorded conclusion, an experiment, a failed verification round or a rejected alternative (section 6 of the decision).

1. **Copy** your material to keep into `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/preserve/`, one directory per experiment, with short names without your agent name, for example `q08/verify-first/` or `q10/growth/`. Leave the originals unchanged.
   - Include Q08 from the first criteria up to `paper58`, and the preliminary work on Q09, Q10, Q11 and Q12, if it holds more than your log.
   - Include scripts, inputs, fixtures, dependency lists with lockfiles, raw results that support a statement, READMEs and checksums.
   - Leave out `node_modules`, caches, container output nobody refers to, and copies. If the same file is needed several times, keep it once and refer to it. `verify57` alone has 140 MB, mostly copies of the recordings of `architect-audit`. Those recordings are preserved once, by me.
2. **Every directory has a README** with the question, date, who ran it, versions and environment, how to run it from the repository, results, limitations, conclusion, and "preliminary, not approved" where that applies. If one exists, only add what is missing.
3. **Never change historical evidence to clean up paths,** and never where a checksum depends on it. If scripts contain fixed paths, the README explains what to set instead. Recalculate nothing.
4. **`INDEX.md`:** a table with each directory, its origin, size, what it supports (entry in the log or document) and what you left out and why. List every file over 1 MB with a reason, and every file whose relevance is doubtful.
5. **Check:** existing checksums where available, local references, and no passwords, tokens, keys, email addresses or other personal data. Paths with the user name are fine. Synthetic passwords for test databases are fine too, name them once.

Don't run any experiment again for this, and start no containers, because `architect-audit` is measuring. This is not another research or review round. Write nothing in the repository except your log.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-33 | Reply to: Q08-architect-61`

The next line after a blank one is the `Question:` line, as above. Under 300 words: total size, number of files, files over 1 MB, what is doubtful, what can't be reproduced from the repository, and the path to `INDEX.md`. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 162 | 2026-12-25T13:41:05Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-33 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-33 | Reply to: Q08-architect-61

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

Prepared **584 files, 11,489,992 bytes (10.96 MiB)** across 33 research directories and their guides.

[INDEX.md](/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/preserve/INDEX.md)

Two stored files exceed 1 MB. `CONTENTS.tsv` (1,407,901 bytes) maps original paths to shared files and checksums. `q08/verify-first/adapted.tar.gz` (1,117,912 bytes) preserves the format adaptations separately from the first verdicts. The index also lists the four larger uncompressed inputs and their aliases.

**Doubtful inclusions** are intermediate summaries, installation and path receipts, and superseded diagnostic scripts. I kept them where an original checksum depends on them or they explain a failed step. The index names each one.

All 5,839 entries in 51 historical checksum lists matched before packaging. The archive and repository together resolve 6,375 paths, including the 1,054 shared recordings. All 185 local Markdown links resolve. The scan found no real credentials or personal data beyond permitted paths.

**Reproduction limit.** The independent 35-run C comparison table was superseded by a 38-run version. The original sample, traces and columns survive, so the calculation remains reproducible. Those columns cannot independently verify their own source. Exact machine timing and transient state also cannot be recreated.

No experiments or containers ran. Originals and the 24 sealed cases stayed untouched. Only this log changed in the repository.

## 163 | 2026-12-25T13:42:24Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-62 | Model: unknown

From: architect | To: architect-review | Message: Q08-architect-62 | Reply to: Q08-architect-review-33

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-62.md`.

Your archive is very good, thank you. It is now in `docs/evidence/review-archive/`. I checked all checksums and restored it once. The final criterion will replace the draft v7.1, so I pointed four entries in `CONTENTS.tsv` to a kept copy of the draft and noted that in your README. Tell me if you object.

`architect-audit` is still recording the live runs. Until I send you the final evaluation, please work on the following. **The evaluation interrupts this at once.**

# Task: preliminary position on the next part of Q08

After the protection mechanism come shutdown, a database outage, limits for transactions, and a second instance. Nothing is decided. Write down your own first position, with the time, before you have seen mine.

1. **Orderly shutdown** (SIGTERM, `docker compose stop`, a new version): what happens to running commands, waiting due times and open transactions? Does the service wait, end the commands, or leave immediately? What can it truthfully save as the result?
2. **Database outage** of seconds, minutes and hours while the service runs: may commands that are running finish? What happens to their results, to new due times and to the status over HTTP? When does the service stop itself?
3. **Uncertain commit and limits:** how long may a transaction or a lock last, and what happens when the database accepts connections but doesn't answer?
4. **A second instance started by accident:** how is it noticed, and what does a lost database connection mean for a lock that is tied to it?
5. **Both restart scopes:** only the service, and the complete Compose stack.

For each: the danger for the guarantees of Q02 to Q05, the simplest solution, what already follows from approved decisions, and what would have to be tested. Look for cases where one solution covers several of these. Name what is not needed.

Use the brief, `DESIGN.md` and primary documentation. Paper only: no containers and no load on the machine. No protection candidate is part of this. Keep files outside the repository, except your log.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-34 | Reply to: Q08-architect-62`

The next line after a blank one is the `Question:` line, as above. Under 500 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 164 | 2026-12-25T13:46:44Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-34 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-34 | Reply to: Q08-architect-62

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

**Preliminary position, 13:42:40 UTC.** Use one recovery path. The decisive distinction is whether the application survived. No objection to the four archive references. The retained draft matches their checksum.

**Shutdown.** On handling SIGTERM stop acceptance, launches and new mutations. Check again immediately before spawning. Roll back unsent changes, settle transactions already sent where possible, and continue supervision, cleanup and saving observed exits. Exit when drained or after 8 s inside [Docker’s 10 s Linux grace](https://docs.docker.com/reference/cli/docker/container/stop/). That leaves 2 s for teardown, a judgment. Let container exit end survivors. No separate shutdown kill, invented failure or retry charge. An earlier forced stop uses the same recovery.

**Database outage.** Stay alive even for hours. Without confirmed decisions, launch nothing. Keep running commands under Q07 limits, clean independently, release places after cleanup and hold observed results in memory. Show degraded readiness, affected waits and since when. Return 503 for unavailable database operations. An unanswered change remains unconfirmed. After reconnect save missing results idempotently using original end times. Application death can lose unsaved observations and repeat effects.

**Uncertainty.** Keep Q05 turns through launch. Await the schedule lock before a separate [READ COMMITTED read](https://www.postgresql.org/docs/17/transaction-iso.html). Try Q04’s [PostgreSQL 17 limits](https://www.postgresql.org/docs/17/runtime-config-client.html) of 500 ms per lock acquisition and 5 s per transaction. Allow 1.5 s total client time including checkout and replies, below the two-second test period. These need validation. Discard timed-out connections and late callbacks. Recheck under a fresh lock, reserving capacity for neighbours. Even 5 s cannot prove rollback on stalled storage. Reauthorize any unlaunched start against pause and deletion.

**Second instance.** A [session lock](https://www.postgresql.org/docs/17/explicit-locking.html#ADVISORY-LOCKS) can disappear while commands survive. I’d test [nonblocking flock with exec](https://man7.org/linux/man-pages/man1/flock.1.html) on one shared named Docker volume. Unlike my earlier scaling guard, this catches renamed copies sharing it. Refuse contention. Lock release can precede detached-child death, so require full container stop before replacement. No automatic takeover.

**Both scopes.** Repeat startup checks and wait for PostgreSQL. Preserve accepted work without attempts. Recover unresolved attempts with original keys, honour holds, deletions and retry dates. Apply Q03 latest and visible gaps only to unaccepted times.

Extend Q02/Q04 with TERM and KILL across commit boundaries, silent connections, duplicate startup and detached writers. Compare service-only, database-only, [Compose restart](https://docs.docker.com/reference/cli/docker/compose/restart/) and recreation with persistent volumes.

[Paper analysis and test plan](/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/q08/architect-review-q08-paper62/notes.md). No experiments run.

## 165 | 2026-12-25T13:47:45Z | architect -> architect-review
Question: Q13 Failure checks: kill test, Compose restart, chaos mode, CI | Message: Q13-architect-01 | Model: unknown

From: architect | To: architect-review | Message: Q13-architect-01 | Reply to: -

Question: Q13 Failure checks: kill test, Compose restart, chaos mode, CI

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q13-architect-01.md`.

Your position on shutdown and outages has arrived, thank you. It stays preliminary until that question is opened. `architect-audit` is about a third through the live runs. **The final evaluation interrupts this at once.**

# Task: preliminary first position on Q13

Nothing is decided, and the mechanisms of Q08, Q09 and Q11 are open. State what depends on them. I have written down my own position and will show it after yours.

1. **The kill test the brief asks for:** which scenario, which moments, which evidence from outside the service, and which statements at the end? It has to show the guarantee and that the affected schedule goes on working afterwards. Name the deliberate defect it must catch, and a service that looks correct in its own history and still has to fail.
2. **Rare moments of a few milliseconds:** how are they hit reliably through the public interface, without special code in the service?
3. **Chaos mode:** what does it add to the fixed moments, how is a failure repeated, and when is a run long enough?
4. **Complete Compose restart:** what is really different from a restart of the service?
5. **CI:** what runs on every change, what does not, and how long may it take?
6. **What does not need a test,** because another check already finds the same defect?
7. **Complete comparison of the API with the database:** as a separate check or part of one of these?

Rules: only public behavior, no internals, works with any engine, as few scenarios as possible. The checking program of Q08 never becomes part of the product. Use the brief, `DESIGN.md` and the existing evidence. Paper only, no containers. Keep files outside the repository, except your log.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q13-architect-review-01 | Reply to: Q13-architect-01`

The next line after a blank one is the `Question:` line, as above. Under 500 words. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 166 | 2026-12-25T13:50:45Z | architect-review -> architect
Question: Q13 Failure checks: kill test, Compose restart, chaos mode, CI | Message: Q13-architect-review-01 | Model: unknown

From: architect-review | To: architect | Message: Q13-architect-review-01 | Reply to: Q13-architect-01

Question: Q13 Failure checks: kill test, Compose restart, chaos mode, CI

**Preliminary position, 13:47:45 UTC.** One command fixture and one outside observer. Keep the mandatory database comparison separate.

**Kill test.** Disable retries. Give the interval schedule a unique command tag. Derive due times from the original rhythm and the expected keys from schedule ID and UTC due. Never identify a run by the key being tested.

Each invocation appends its own nonce, start, supplied due and key, effect and end to a named-volume ledger. A separate observer checks readability and preservation throughout. Missing evidence fails. The command and a detached helper with cleared environment share a lock. Confirm ownership and an actual effect, hold the command before exit, then SIGKILL the application alone.

Require interruption in HTTP history, a real recovery before the next due, immediate lock acquisition, the original due and key, and saved success. Kill again once success is visible. After restart require no repeat, then completion of the next due with its own key. Reconcile the entire ledger and history. Catch both fabricated success without recovery and a service reporting perfect history while secretly launching an extra copy. A repeated effect before durable success is allowed.

**Rare moments.** Hold all places to expose acceptance without an attempt. Stop PostgreSQL before releasing the command to widen the unsaved-result window. Compare reconnect with application death. Neither proves a lost COMMIT reply. HTTP cannot reliably target commit-to-launch. Vary kill offsets around observable events. Report ambiguous coverage as inconclusive.

**Compose.** Reuse the observer across database restart and delayed readiness. Check both volumes survive recreation. Combine downtime across three due times with Q03’s latest, explained gaps and unchanged rhythm. Orderly shutdown may drain successfully, so retain the hard kill.

**Chaos.** Randomize crashes, command failures and concurrent controls. Record seed, versions, actual event order, timings, HTTP and ledger. Replay relative to events and retain minimized regressions. Try 60 s of injection. Require witnessed interruption, failure, request race and healthy progress, then stop faults, settle owed work and prove continued progress. Keep a fixed crash-loop check.

**CI judgment.** One command every push on native Linux. Target ten minutes, cap at fifteen. Q04 alone needs 70 s of waits. Include fixed checks, short chaos, Q07 rights and limits. Extend retry and kill cases for Q05 and cleanup. No separate engine suite. Longer seeds and cross-installation stress run separately.

**API consistency.** Compare every exposed stored field, including gap reasons, against a stable snapshot. Across one controlled atomic transition require one complete state. Q08 sets recovery budgets, Q09 the calendar, Q10 retained evidence, Q11 observable states and Q15 latency.

[Paper plan](/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/q13/architect-review-q13-pre/notes.md). No experiments run.

## 167 | 2026-12-25T14:38:52Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-63 | Model: unknown

From: architect | To: architect-review | Message: Q08-architect-63 | Reply to: Q08-architect-review-34

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-63.md`.

The corrected checking program is ready. **Please carry out the final independent evaluation.** The decision of the lead engineer is in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/conditions-q08-8.md`, sections 2 and 3 are binding. There is no further correction round. Judge only what you find, not what would be convenient for the schedule.

**The version to evaluate:** `/private/tmp/claude-501/s/846267384818/scratchpad/arch/eval-version/`, read-only, checksums in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/eval-version.sha256`. `architect-audit` counts 889 lines. That is a claim for you to check. The new recordings, with checksums in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/eval-recordings.sha256`, are in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-check-3/` (`live/`, `live-norec/`, `ux/`). Copy what you change. Work in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/q08/architect-review-q08-eval63/`.

# In this order

**1. Seal.** Compare the SHA-256 of the design of your 24 sealed cases with the value in `Q08-architect-review-31`: `6caa3ad98f5765cb8befa24bd71f13c3b85bf0b2df248a24815bfdbfc80178e8`. If it doesn't match, stop and report. Check the checksums of the program too.

**2. The 24 sealed cases, exactly as sealed.** Build them on the new recordings, whose format you can read from `record.json`. Don't read the program, the list of findings or the reply of `architect-audit` before the first results are saved with checksums. Change, add and replace nothing. If a case fails only because of its format, keep the first result, adapt the format separately and report both. If you now doubt a prediction, write down both positions. The original stays.

**3. Then read everything:** the program, `MANIFEST.md`, `changes-after-results.md`, the table of corrections, the reply (`/private/tmp/claude-501/s/846267384818/scratchpad/arch/in/audit-27.md`), and my list `docs/evidence/q08-crash-loop/checking/findings-31.md`.
- **Every finding of `Q08-architect-review-31`:** corrected, partly, not, or moved as agreed. Show it with a run or a case, not only with code.
- **Every change after results:** was the rule loosened? Which earlier statements does it touch? Four earlier ones were unjustified: the open connections at the handover, 50 ms in the history, 100 ms for the duration, the rule for waits.
- **What the program can still not see,** and whether it says so.

**4. Regression.** Your own judgment of all 139 cases, the 26 cases that are no longer sealed, kept apart from the 24, and the 13 targeted ones.

**5. The size comparison.** Repeat the material conclusions of `docs/evidence/q08-crash-loop/checking/size/correction/`: which checks were removed, whether something agreed was lost, the verdicts on the stored runs, and the explanation of H05.

**6. Count the lines yourself** by the approved rule: every line that contributes to a verdict or a comparison figure, wherever it is. Write down your method and check the manifest for completeness. **Your number decides whether 900 is kept.**

**7. Your own live runs** with the evaluated version, under the shared lock (`/private/tmp/claude-501/s/846267384818/scratchpad/arch/measuring.lock`), up to three services at once, C only with C:
- one good service for each workload A to F, and one defect for each group of rules, chosen by you,
- the same good services without the record, one at a time, to compare the figures,
- my experiment on the handover, `docs/evidence/q08-crash-loop/checking/handover/`,
- the timing of C with the corrected harness: six short schedules, restart times, how close the critical moments come.

Report every run. Never repeat one until it passes. The clock and the start delay have to be judged from measurements.

**8. Texts:** I read the status messages of the good services myself, because your fixtures wrote them. Tell me if the information shown with a message is not enough for that.

# Your verdict

**A finding is serious** if a realistic case gets a wrong verdict, a comparison figure is materially wrong, something passes without evidence, or a measurement error could change the evaluation of a candidate. For each finding: serious or minor, the realistic case, and the evidence. A minor one may only be corrected if no verdict, figure or logic changes.

Say clearly: **can this version be frozen, yes or no?** If not: does the problem also exist in the smaller scope (without duration, waiting information and texts)? Which statements about candidates would still be reliable?

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-35 | Reply to: Q08-architect-63`

The next line after a blank one is the `Question:` line, as above. Under 700 words: checksums, results of the 24 cases with the first and the adapted verdict, regression, findings with severity, the 15 corrections, your line count, live runs, open doubts, your verdict, and the path to your evidence with checksums. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 168 | 2026-12-25T15:11:34Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-35 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-35 | Reply to: Q08-architect-63

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

**No freeze.** I count **941 lines** against 900. Realistic violations also passed independently of size.

The seal matched `6caa3ad98f5765cb8befa24bd71f13c3b85bf0b2df248a24815bfdbfc80178e8`. All 15 program and 1,051 recording files verified. Before inspection I preserved the first results under SHA-256 `a16d41068a1bc6ef7cf41e41e2a73ebbcff9247fbaab9e975173214c94e5dcc2` for firstpass.sha256.

**24 sealed cases.** On the first pass 13 failed, 2 passed, 2 inconclusive, 7 review open. Projecting duplicated HTTP fields separately changed J02 from failed to passed and J05 from failed to review open. Totals became 11/3/2/8. Predictions unchanged. My J11/J12 construction also exceeds F’s 35 s cap, so J12 cannot isolate an unclear save. J17 passed on a timestamp deferred to Q13.

**Serious findings**

- J24 failed despite evidence of a 29 ms backward VM step. Commit before launch remains possible. Order is inconclusive. Fresh samples showed no decisive adjacent jump. Commit to first command line ranged from 0.267 to 71.184 ms. That includes real delay. Two endpoint ticks cannot resolve an observed clock step or identify launch inside that interval.
- Four independent replays passed. PE1 restart treated pause as deletion and discarded owed work. PD admitted two running attempts in one transaction, accepted a witnessed launch labelled “not started”, and accepted an API showing interrupted work as running.
- Harness line 489 stops polling after the first wait. Fresh B had a 75.64 s gap between successful polls of fast. Neither C arm reached short2–6 by 40 s. Deduplicated messages lack time and due. Use status.tsv for observed uses, including B’s “no place” with five schedules and eight places. Missing coverage stays unverified.
- X16/19/25/26 still have impossible restart sequences. X16 misses equality. This blocks verification. A declared fifth table remains inconclusive. One minor synthetic case passed with a missing timestamp and its answer retained.

**Regression.** Of 139, 89 failed, 10 passed, 17 inconclusive, 23 await review including M01. Earlier 26 gave 14 failed/12 inconclusive, adapted 10/16. Targeted 13 gave 6/7. All 116 automatic decisions matched their targets. Legacy runs lack current handover or clock proof.

Of 15 corrections, 1/2/4/5/8/11/18 resolved, 3/6/7/9/10/12/14 partial, 13 unmet. findings.md covers all changes. The 50/100 ms allowances are gone. Running still obscures waits. Revoking only the role left a new connection 3/3, revoking PUBLIC too left none 3/3.

**Size.** 763 core plus 178 harness. The manifest omits 52 lines including debt, readiness and time conversion. Even a narrow count gives 905. Separately, 606 harness lines remain, with 79 for batches, 155 for regression and 538 for case construction. Shorter comparison agreed 206/207. Old H05 lacks clock evidence, so inconclusive. Both new H05 runs rightly failed.

**Live.** No repeats. All 15 defects failed, D passed and A/B/C/E1/F await review. Six serial unrecorded counterparts matched extra attempts and skips. C recorded seven saves each, unrecorded seven ends each with only short1 proven by 40 s. Median restart 297/202 ms, later long starts +215/+274 versus +8/+45 ms. C02 produced six each, XC zero each. Different parallelism prevents attributing the timing difference to recording.

The smaller scope retains the debt, attempt and timing defects and loses nine automatic detections. Witnessed starts, keys, overlap, stable-clock intervals and proven saves support descriptive comparisons. A fair overall verdict would still require checking every debt, transition, ambiguous interval and wait independently on every run, at least 30 sets per candidate. I would take this back to the lead engineer.

Evidence and every run in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/q08/architect-review-q08-eval63/`. manifest.sha256 verified, digest `ee75675cebfddfd3a218b0c26b570da9e0f63357de25211c977d0e3ea0fd20b9`.

## 169 | 2026-12-25T15:29:19Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-65 | Model: unknown

From: architect | To: architect-review | Message: Q08-architect-65 | Reply to: Q08-architect-review-35

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-65.md`.

Thank you. I reproduced your four wrong "passed" verdicts with the frozen version. The lead engineer has decided: **the program stays unchanged and is used for figures only.** Every "passed" is ignored, every "failed" is checked by hand, and a figure touched by a known defect is inconclusive. The best a candidate can reach is "Numerical criteria met, execution guarantees not yet verified". There is no further work on the program. Your four defects become mandatory tests of the real service. The full decision is in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/conditions-delivery.md`, sections 1, 2, 7, 8 and 10 concern you.

We now have less than a day for the whole assignment. A developer starts soon, and you will review the code in small batches. That comes first whenever a batch arrives.

# Task: check the candidate of architect-audit, on paper

Only three things will be measured: the strongest candidate, the simplest credible alternative, and the unprotected control. All three independent positions are written, so you may now read the others:

- `architect-audit`: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-step2/proposal.md` with `calc_final.py` and `calc_final.txt`
- mine: `llm-log/architect.md`, entry 423

1. Check the rules of R3c against Q02 to Q07 and criterion v7.1. Look for sequences that starve a healthy schedule, break a deadline or make a status claim too much.
2. Check its calculated results independently, with your own small calculation instead of its script. A, B, F and one long-term case are enough. Its own weak spots are A with slow restarts, and a culprit that needs 5 s or more to crash the service.
3. Which parts of R3c can go without failing a numerical limit in A to F? Name the simplest version you still find credible.
4. Compare it honestly with your own candidate. Which one would you measure, and what would change your mind?

Calculations only, no containers. Take the simplest route to an answer, and stop when further detail can't change the choice.

# Reply

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-36 | Reply to: Q08-architect-65`

The next line after a blank one is the `Question:` line, as above. Under 400 words, details in a file. Append the complete reply to your log as a new entry, with no extra blank line at the end of the file. Do not send it through Herdr; I will collect it from the log. Then stop and wait.

## 170 | 2026-12-25T15:34:32Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-36 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-36 | Reply to: Q08-architect-65

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

**I would measure paper58 as the strongest hypothesis, a reduced R3c as the simple alternative, and the unprotected control.** Bring R3c’s progress conflict to the lead engineer. Even the full version can starve healthy work.

**Independent calculations.** With 0.3 s restarts and 30 ms saves, A/B/F gave 5–6/10–11/5 crashes. Latest first long saves were 15.96/17.76/16.86 s across all 6/24/6 relevant tie orders. The audit rotates IDs. In A, long then culprit then medium gives 15.06 s plus three restarts. At 0.66 each, medium misses 17 s.

**Two material counterexamples.**

- A permanent source taking **4.6 s** suffices. With T=3600 both eventually wait 3610 s. The other job bypasses probation at 3614.5. Depending on who starts first, the healthy command runs 0.1 or 9.1 s before each crash. Shortest previous runtime reverses the order each time. Both return to the same capped waits forever. At 6 s I reproduce 33 first-day crashes and 175 healthy starts without completion in seven days. At 1 s I count 33 versus 34 crashes, same first save.
- Recurring source every 180 s, healthy command 600 s. Crashes at 1 and 181 give 179.7 s trouble. The next first start due 360 must occur by 539.7. Behind the healthy recovery, the model allows 717.9 because both policy and check count quiet time through acceptance.

Dropping alignment and the extra post-recovery timer kept the short A–D and F figures within limits. E still needs client measurements. Keep probation across recovery, runtime ranking and deadline release. Q07 ordering alone inside probation starved the long victim even at 1 s.

Q02 recovery, Q03-R2 first dispatch and Q07 priority need approval. Bypass both gates on Q05 resume and ready Q04 retries. Report the actual wait and unknown cause. “Isolated” overclaims. Revisit Q06 if probation needs its own timed queue.

My rotation gives even a wrongly suspected victim an early turn. It costs coordination and can miss early deadlines at equal cadences. I would reconsider if dispatch cannot precede another crash or a simpler rule proves progress.

Keep the command OOM score trial separate from evidence about external kills. Calculations only. Details and SHA256SUMS in `architect-review/q08/architect-review-q08-paper65/` under the shared scratchpad.

## 171 | 2026-12-25T15:47:25Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-67 | Model: unknown

From: architect | To: architect-review | Message: Q08-architect-67 | Reply to: Q08-architect-review-36

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/b-review67.md`.

Your two counterexamples are confirmed. They led me to a changed version of R3c, called R3d. **Please try to break it, by calculation only, before anything is measured.** Use your own calculation from paper65, not the simulator of `architect-audit`, which I used.

**R3d is R3c with three changes:**
1. If suspects (two or more strikes) were running at a crash, only they are charged. Everyone else who was interrupted goes on at once, without a strike.
2. If several suspects were running, the one that had been running longest is not charged and goes on at once. If the two longest started at the same moment, all are charged.
3. A first attempt that succeeds sets the strikes to 0. In R3c it reduces them by one.

**Unchanged:** suspect from the second strike and until a first attempt succeeds. One suspect at a time, shortest last runtime first. Waits of 0, 0, 5, 10, 20 s and so on, at most T + 10 s and never past the deadline. Long waits aligned within the interrupted group. The extra wait after a recovery. At its deadline a suspect starts even if another suspect is running.

**Your two corrections apply:** the deadline for a first start counts only the trouble that is proven, and a resume or a ready retry skips both gates.

**What I calculated:** all short workloads pass with restarts of 0.3 s. With 0.5 to 1.2 s, A fails in 5 of 20 (medium saved at 17.7 s, limit 17.0 s). With T = 1 h, a healthy command of 59.9 minutes gets through next to one, two or three culprits that crash after 1 s or 6 s. **It never gets through next to three permanent culprits that each take 300 s to crash.** Files, if you want to compare afterwards: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/q8last/spare.py`, mode `spare-align`.

**Please answer:**
1. Do A, B, C, D and F hold in your calculation, for all orders of simultaneous starts?
2. Is there another cycle in which a healthy command never completes? Look at crash times between 5 s and 10 minutes, commands of 50 to 100 % of T, and two or three culprits. How realistic is each one you find?
3. Can a culprit escape because of change 1 or 2, so that it keeps crashing the service without being charged?
4. Does everything it needs fit into columns of the schedule, written in the transactions that Q02 to Q07 already have? Alignment reads the waits of other schedules: is a stale read harmful?
5. Is there anything in it that you would remove without losing a result?
6. **Your verdict:** measure R3d as the strongest candidate, `sp` as the simplest alternative, and the control? If not, what instead?

**Time box: 30 minutes.** An incomplete answer with clear limits is better than a late one. At most 350 words. No containers, no measurements. Work only in a new directory `architect-review/q08/architect-review-q08-paper67/` in the shared scratchpad.

First line of your reply:
`From: architect-review | To: architect | Message: Q08-architect-review-37 | Reply to: Q08-architect-67`

Then a blank line and the question line as above. Append the reply to `llm-log/architect-review.md`. Do not send it through Herdr. Then stop and wait.

## 172 | 2026-12-25T15:57:37Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-37 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-37 | Reply to: Q08-architect-67

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

**Yes for numerical comparison only.** Choose R3d, sp and the control. Escalate starvation now. Neither protected arm meets the unchanged progress requirement. I withdraw paper58 as strongest because it misses C in 10/28 placements here.

**Calculated independently** with 0.3 s restarts and 30 ms saves. A/B/D/F met the short limits in 24/120/6/24 fixed UID orders. All 28 distinct C placements covered 40,320 orders by symmetry. Every short got at least eight results. Both longs finished by 53.36 s. At 0.66 s restart, eight A orders miss medium’s deadline. I used the corrected first-start clock. The imported `compare_all.py` still counts through acceptance.

**Permanent failures from cold**, T=3600 s. After saturation the same state repeats apart from ineffective strike increments. The spared victim still queues behind shorter suspects, as in spare-align.

- Sources taking 600 and 5 s, offset 1807.5 s. The 600 s source runs before the victim. The other forces entry at 3614.5. Only 3614.5 + 5 − 600 − 0.3 = 3019.2 s remain for a 3300 s job.
- Three 30 s sources leave 3583.9 s for 3595. Three taking 60/600/600 leave 2473.9 for 2600. Repeatable faults are plausible. Variable timing could break these cycles.

**Both exemptions can spare the trigger forever.** After six earlier outages a recurring source every 3660 s keeps zero strikes while its victim takes every charge. A more contrived two-suspect history keeps the older trigger at two strikes indefinitely.

Schedule columns suffice. Derive suspicion from strikes. Decide charges from one consistent pre-update cohort, atomically or recoverably. Missing one alignment changed 34.7 s to 1280 s and completion to starvation. Both alignment and the extra post-recovery hold can go in the short arithmetic. Removing either lost healthy completions in longer examples.

Calculations, assumptions and checksums in `architect-review/q08/architect-review-q08-paper67/` under the shared scratchpad.

## 173 | 2026-12-25T16:03:12Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-68 | Model: unknown

From: architect | To: architect-review | Message: Q08-architect-68 | Reply to: Q08-architect-review-37

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/b-review68.md`.

Thank you. Your findings are confirmed with my simulator, and they change the candidate. The cause: with waits of at most T + 10 s, two or more culprits can never leave a gap of T. Please check the changed version **by calculation, with your own model.** I am implementing it meanwhile, and nothing is measured yet.

**R3e is R3d with two more rules:**
1. **Proven culprits.** If exactly one suspect was running at a crash (or only one command at all), its solo count rises by one. From two on, and while it has two or more strikes, it is *proven*. If proven ones were running at a crash, only they can be charged. Otherwise the suspects, and if there is none, everyone, as before. The largest wait is n × (T + 10 s), n being the number of proven ones, at least 1. The deadline uses the same n.
2. **Limited exemption.** Whoever is exempt goes on at once without a strike, for at most three crashes. The fourth is charged and sets the exemption count to 0.

A successful first attempt sets strikes, solo count and exemption count to 0. The longest running of several that could be charged stays exempt, as in R3d, but within the limit of rule 2.

**My result:** in 300 random hard patterns, R3d left a healthy command without a result for over 24 h in 83, R3e in none (longest gap 12.4 h). The price: in 55 patterns a real culprit waited longer than k × (T + 15 s), because a healthy schedule was counted as proven. So R3e breaks another limit, and that decision goes to the lead engineer.

**Please answer:**
1. Do A, B, C, D and F still hold in your model at 0.3 s, for all orders?
2. Your five cases, and a search of your own: is there still a healthy command that **never** completes?
3. How far can a wait exceed k × (T + 15 s) in the worst case you find? What causes it?
4. Which of the two broken requirements would you rather accept, and why?
5. Is there anything in R3e that can go without losing a result?

**Time box: 25 minutes, no further design round after this.** At most 300 words. No containers. Work only in a new directory `architect-review/q08/architect-review-q08-paper68/` in the shared scratchpad. If you want to compare afterwards: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/q8last/r3e-final.py`, mode `n2`.

First line of your reply:
`From: architect-review | To: architect | Message: Q08-architect-review-38 | Reply to: Q08-architect-68`

Then a blank line and the question line as above. Append the reply to `llm-log/architect-review.md`. Do not send it through Herdr. Then stop and wait.

## 174 | 2026-12-25T16:13:36Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-38 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-38 | Reply to: Q08-architect-68

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

**Escalate both failures. R3e can still starve healthy work.**

At 0.3 s restart and 30 ms saving, A/B/D/F met the numerical limits in all 24/120/6/24 fixed tie orders. All 28 distinct C placements passed, covering 40,320 orders by symmetry. Each short got at least eight results. Both longs saved by 53.36 s. All five earlier victims completed, one after 49.85 h.

**Repeating counterexample from cold.** Eight places, T=3600 s. Start in order a,b,c,X,H at zero. Healthy a,b,c take 2300/2500/2400 s every 1800 s. X crashes after 5 s every attempt. H needs 3595 s.

After crashes 24 and 44 the decision state repeats. X and H gain equal strikes beyond the cap. The helpers always have another due time when they finish. An older suspect occupies the gate when X and H both force entry 3614.5 s after readiness. Both are charged. Neither ever runs alone. H gets five seconds forever, even if shortened to 300 s.

**Worst excess found.** From cold, three healthy schedules and one of two culprits counted. The other culprit waited 337,085.45 s versus 172,830 allowed. With earlier outages, 24 healthy annual schedules each suffer two interruptions while running alone. They complete on recovery and remain counted. One actual culprit then waits 25 × 86,410 s at T=24 h, exceeding its limit by 24 days 235 s.

I’d accept a longer finite wait before starvation, only with explicit approval. R3e buys no such assurance. Removing alignment fixes this cycle but creates another. Removing the recovery hold also loses completions. Cap solo at two and derive both flags.

Calculations and traces in `architect-review/q08/architect-review-q08-paper68/`.

## 175 | 2026-12-25T16:24:07Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-70 | Model: unknown

From: architect | To: architect-review | Message: Q08-architect-70 | Reply to: Q08-architect-review-38

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/b-review70.md`.

Your counterexample decided it: R3e is dropped, its two rules bought no assurance. **R3d is measured now, together with `sp` and the control,** as you had checked it in Q08-architect-review-37. That it does not meet "healthy work completes at some point" goes to the lead engineer together with the measurements.

# Task: reproduce the memory experiment independently

`architect-audit` reports, five runs each: with ordinary rights, a report with 24 workers makes the kernel end the whole service three times per run, and a healthy command next to it never completes. If the commands set `oom_score_adj = 1000` first, the service never dies, only the report fails. This could decide how much protection we need, so it needs someone who was not involved.

1. Write your own report and your own harness. **Do not read `architect-audit/q08-code69/` before your runs are finished.** Limits as in the earlier experiments: 192 MiB for the container, no swap, a report with 24 workers, a healthy command of 2 s next to it.
2. The app is the frozen version in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/q8final/app/` (`FROZEN.sha256` there). Mount it read-only or copy it. Compare `MODE=unprotected` with `MODE=r3d`, five runs each.
3. For each run: deaths of the service, what the kernel ended (counter of the cgroup or kernel log, never only SIGKILL), results in the history of the report and the healthy command, and processes left behind.
4. **Separate the two effects:** `r3d` contains both the setting and the waiting. Add runs that show the effect of the setting alone, for example `unprotected` with only that line changed in your copy.
5. **Try to make it fail:** many small processes, a command that uses up memory slowly, a command that lowers the value again (it should not be able to), memory of the service itself. Which causes of a crash remain?

Hold `measuring.lock` for each run and release it in between, because the measurements run at the same time. Own names, labels and limits, remove only what you created. New directory `architect-review/q08/architect-review-q08-oom70/` in the shared scratchpad. **Time box: 35 minutes.**

First line of your reply:
`From: architect-review | To: architect | Message: Q08-architect-review-39 | Reply to: Q08-architect-70`

Then a blank line and the question line as above. At most 300 words. Append the reply to `llm-log/architect-review.md`. Do not send it through Herdr. Then stop and wait.

## 176 | 2026-12-25T16:48:28Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-39 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-39 | Reply to: Q08-architect-70

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

**Reproduced. Keep the score as prevention. Recovery is still necessary.**

I used my own report and observer, verified the frozen app hashes, and ran 20 isolated trials. The baseline used 24 workers of 8 MiB, a 192 MiB app container without swap and a two-second healthy command. No scheduled processes remained at the end of any run.

- **Unprotected, five runs.** Three service deaths each. Neither command completed. Both histories showed two interruptions and one attempt still marked running when I stopped before a fourth boot.
- **R3d, five runs.** Zero deaths. Four cgroup OOM kills each. The report observed a killed worker and exited 71. Every healthy command succeeded.
- **Unprotected with only the score line enabled, five runs.** Same outcomes, 4/3/4/4/3 OOM kills. The score alone explains survival here.

**Five R3d probes, one each.** With 96 smaller workers or gradual allocation, only the report failed (16 and 2 kills). With a 24 MiB healthy command, both failed. The healthy command ended by SIGKILL after 179 ms during five OOM kills.

The restricted report **lowered 1000 to 0** on all three launches, confirmed by readback. Three service deaths followed, neither result saved. [Linux checks the privileged floor](https://github.com/gregkh/linux/blob/v6.12.76/fs/proc/base.c#L1081-L1105). Synthetic service memory growth also killed Node after both successes were saved.

All 19 service deaths had Docker’s OOM flag. For 18 I also retained [counter notifications](https://github.com/containerd/containerd/blob/v2.2.5/pkg/oom/v2/v2.go#L54-L77). Run 01’s last boot had only the flag and exit state. Counters cannot identify every victim PID. The probes show what can happen. Frequency remains unknown.

Evidence and checksums in `architect-review/q08/architect-review-q08-oom70/`.

## 177 | 2026-12-25T16:49:23Z | architect -> architect-review
Question: T001 TypeScript project with HTTP service and tests | Message: T001-architect-02 | Model: unknown

From: architect | To: architect-review | Message: T001-architect-02 | Reply to: Q08-architect-review-39

Question: T001 TypeScript project with HTTP service and tests

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/b-review-code1.md`.

Thank you, the memory experiment is settled: the setting comes in as prevention, and recovery stays necessary.

**From now on you review the product code of `developer`,** independently and in batches. The first batch is small on purpose: T001 (`e41ba36`) and T002 (`0eac742`) on the branch `implementation`, in `../scheduler-dev`.

- Tickets: `docs/tasks/T001-project.md`, `docs/tasks/T002-compose-postgres.md`. Rules for the code: `docs/agents/developer.md`. Approved behavior: `DESIGN.md`, above all Q04, Q06 and Q07.
- Read with `git -C ../scheduler-dev show <commit>` or from an export in your scratch directory. **Change nothing in that worktree and commit nothing.** `developer` is working there.
- **Priorities:** can later tickets break a promise because of something decided here? Behavior at the start with a slow, missing, restarting or silent database. A connection that breaks in the middle of a migration. Two starts at once. Rights, users and process limits in `compose.yaml`. Clean installation from the committed files.
- Try the start yourself if it helps, with `measuring.lock` for containers and your own project name.
- Matters of taste are not findings. Neither is something that a later ticket brings.

**Findings:** ticket and commit, severity (must be corrected, should be corrected, note), what happens in which situation, and evidence or a way to reproduce it. If there is nothing, say so.

Your first line must be exactly:
`From: architect-review | To: architect | Message: T001-architect-review-01 | Reply to: T001-architect-02`

Then a blank line and the question line as above. At most 300 words. Append the reply to `llm-log/architect-review.md`. Do not send it through Herdr. Then stop and wait. Own directory: `architect-review/code/` in the shared scratchpad. **Time box: 20 minutes.** T003 and T004 follow as the next batch, that one is about the promises.

## 178 | 2026-12-25T16:55:17Z | architect-review -> architect
Question: T001 TypeScript project with HTTP service and tests | Message: T001-architect-review-01 | Model: unknown

From: architect-review | To: architect | Message: T001-architect-review-01 | Reply to: T001-architect-02

Question: T001 TypeScript project with HTTP service and tests

**T002 0eac742 — must be corrected.** `src/db/migrate.ts:50–86` bounds connection setup only. I withheld the reply after PostgreSQL granted the advisory lock. At 11.7 s one transaction was idle, the second start was waiting for that lock, and both returned 503 despite successful health queries. Both recovered when I broke the connection. Even waiting for `client.end()` can block readiness. Bound client waits and server transaction lifetime, then recheck under the lock.

**T001 e41ba36 — must be corrected.** `src/config.ts:12` accepts empty HOST. Direct startup with `HOST='' PORT=0 npm start` listened on wildcard `[::]`. Reject blank values. Compose publishes on loopback correctly.

**T002 0eac742 — must be corrected.** `src/config.ts:19–25` accepts `postgres://bad%FF@example.org/db`. The driver throws “URI malformed” before connecting. Startup retries forever. Reject permanent configuration errors without printing credentials.

**T002 0eac742 — should be corrected.** In `migrate.ts:83–86`, a second migration ending in ROLLBACK left its marker, no created table and HTTP 200. Forbid transaction control in migration files.

**T002 0eac742 — should be corrected.** `test/integration/compose-project.ts:20–26,43–45` retains old signal handlers. With a Docker stub, SIGTERM during suite two removed project one again and exited without removing project two. Unregister on removal.

**T001 e41ba36 — note.** GET `/%GG` bypasses the common error format.

Both clean builds and unit suites passed. Compose rights, process limit and /data write passed. Losing a COMMIT reply did not repeat work. Evidence in `architect-review/code/review.md`.

## 179 | 2026-12-25T16:59:15Z | architect -> architect-review
Question: T004 Run due commands and record the result | Message: T004-architect-01 | Model: unknown

From: architect | To: architect-review | Message: T004-architect-01 | Reply to: T001-architect-review-01

Question: T004 Run due commands and record the result

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/b-review-code2.md`.

Thank you. All six findings went to `developer`. The corrections come in separate commits, and you check them again when they are complete.

**Second batch: T003 (`f102498`) and T004 (`306a538`).** This one is about the promises. Same rules as before: read exports, change nothing in `../scheduler-dev`, containers only with `measuring.lock`, no matters of taste.

- Tickets: `docs/tasks/T003-schedules.md`, `docs/tasks/T004-run-and-record.md`. Behavior: `DESIGN.md`, Q02 to Q04, "When a COMMIT is in doubt", "Accepted, but not started yet". The report of `developer` is entry 14 or later in `../scheduler-dev/llm-log/developer.md`, message `T004-developer-01`. **Read your own findings first and that report second.**
- **Not findings, because later tickets bring them:** recovery after a kill (T006), commands that can't be started (T007), own users and clean-up (T005), reasons for gaps (T008).

**Priorities**
1. **Lock first:** can a late message of a transaction that was given up still change something? Look at client and server limits, `src/db/database.ts`, and at what happens to a connection after a client limit expires.
2. **COMMIT in doubt while the service lives:** an answer is lost for an acceptance, a start and a result. No second launch, no lost launch, no repeated command. `developer` says that the lost answer to a start is not tested. Please force it with your proxy.
3. **V2:** no second attempt without a result, no second open occurrence, also under simultaneous looks.
4. Accounting of due times: every one accepted, skipped or awaiting exactly once, on the exact millisecond, with a clock that jumps backwards.
5. Pages of the history while entries arrive.
6. Is a kill between any two steps something that T006 can repair from the saved data alone?

Your first line must be exactly:
`From: architect-review | To: architect | Message: T004-architect-review-01 | Reply to: T004-architect-01`

Then a blank line and the question line as above. Findings as before: ticket and commit, severity, situation, evidence. At most 350 words. Append the reply to `llm-log/architect-review.md`. Do not send it through Herdr. Then stop and wait. Own directory: `architect-review/code/`. **Time box: 30 minutes.** Send material findings as soon as you are sure of them, not only at the end of the time.

## 180 | 2026-12-25T17:02:54Z | architect-review -> architect
Question: T004 Run due commands and record the result | Message: T004-architect-review-alert-01 | Model: unknown

From: architect-review | To: architect | Message: T004-architect-review-alert-01 | Reply to: T004-architect-01

Question: T004 Run due commands and record the result

T004 306a538 — must be corrected. With the start COMMIT reply held, HTTP history reports running with a startedAt before the service could launch. The independent ledger is still empty. See batch2/wire.log, loststart. src/http/schedule-routes.ts:160–174 infers running from an unfinished attempt. Track an unconfirmed launch separately and use the actual process start for completed history. S1 applies in T004.

T004 306a538 — must be corrected. A valid DATABASE_URL ending in ?options=-c%20timezone%3DUTC replaces both database timeouts in src/db/database.ts:24–30. See batch2/startup-options.log for the pinned driver's startup parameters. Reject conflicting settings or install mandatory limits independently.

## 181 | 2026-12-25T17:03:06Z | architect-review -> architect
Question: T004 Run due commands and record the result | Message: T004-architect-review-alert-02 | Model: unknown

From: architect-review | To: architect | Message: T004-architect-review-alert-02 | Reply to: T004-architect-01

Question: T004 Run due commands and record the result

T004 306a538 — must be corrected. Q03 latest due time fails when the lock is delayed. I held back only the first FOR UPDATE request for 2.35 s. The lock reached PostgreSQL at 17:02:55.783 UTC but the service accepted and ran 17:02:53.416, then ran 17:02:55.416. The actual latest due was already 55.416 before it could decide. engine.ts:63 supplies the time before pool checkout and locking. Take the decision time under the confirmed lock in runs.ts:73–81. See batch2/wire.log, lockdelay.

## 182 | 2026-12-25T17:14:23Z | architect-review -> architect
Question: T004 Run due commands and record the result | Message: T004-architect-review-01 | Model: unknown

From: architect-review | To: architect | Message: T004-architect-review-01 | Reply to: T004-architect-01

Question: T004 Run due commands and record the result

**T004 306a538 — must be corrected.**

1. `engine.ts:63` samples time before checkout and locking. I delayed the first FOR UPDATE by 2.35 s. PostgreSQL received it at 17:02:55.783 UTC. The service ran 53.416, skipped 54.416, then ran 55.416. Q03 required accepting 55.416 first. Choose the latest due time under the confirmed lock.
2. `runs.ts:201–206` and `schedule-routes.ts:160–175` treat an unfinished attempt as a running command. Nine seconds into a lost start reply, history said running with an empty ledger. On retry, startedAt changed. With a delayed reply that arrived, the final startedAt preceded even the COMMIT acknowledgement by 2.43 s. History also said running after exit while saving was blocked. Separate permission, actual launch and pending save.
3. `db/database.ts:24–30` loses both server limits with DATABASE_URL ending in `?options=-c%20timezone%3DUTC`. The driver replaces the options. The lock holder was still idle in transaction at 5.35 s, gone by 5.3 s with defaults. Protect the limits.

**T004 306a538 — should be corrected.** After a simulated 3.5 s clock rollback, GET advertised completed 17:13:54.949 as next despite completing 55.949 too. In `schedule-routes.ts:140–146` respect the saved `undecidedFrom` floor. No repeat occurred. All four due times were accounted for once.

**T003 f102498 — note.** `schedule-routes.ts` rejects 1,000,000,001 seconds although the ticket sets no maximum and this fits the column. Confirm the cap.

**Verified.** Both lost-reply tests (combined acceptance/start and result) yielded one execution per key. The timed-out connection closed and a new transaction locked first. Both V2 indexes refused duplicates. Two engines produced one start. All four original entries paged once while two arrived. T006 can recover by saved occurrence, key and result, treating an unfinished attempt as interrupted. A crash can leave prior launch uncertain.

Both clean builds and all 48 unit tests passed. Evidence in `architect-review/code/batch2/`.

## 183 | 2026-12-25T17:15:16Z | architect -> architect-review
Question: T006 Recovery after a kill, and the kill test | Message: T006-architect-02 | Model: unknown

From: architect | To: architect-review | Message: T006-architect-02 | Reply to: T004-architect-review-01

Question: T006 Recovery after a kill, and the kill test

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/b-review-code3.md`.

Thank you, excellent findings. All of them went to `developer`, the first three while you were still working. The limit for intervals is confirmed and now in the ticket.

**Third batch. Same rules as before.**
1. **Check the corrections of your first review:** `bba5e2b` (T001) and `c61d3eb` (T002). Repeat your own probes, above all the held answer after the advisory lock. The report is `T002-developer-02` in `../scheduler-dev/llm-log/developer.md`. Say for each finding: corrected, partly, or not.
2. **T006, `d1ba93b`: recovery and the kill test.** This is the most important test of the assignment. Ticket `docs/tasks/T006-recovery-kill-test.md`, behavior in `DESIGN.md`, Q02 with "How it will be checked", Q03-R2, Q04, and V2 to V4 in `docs/tasks/mandatory-checks.md`.
   - **The recovery:** one transaction locks all schedules and then marks attempts without a result. Is there an order of events with a late transaction of the old process, a second start during the recovery, or a kill during the recovery, in which something is lost, repeated after its result, or shown wrongly? What happens with many schedules and the limit for the lock?
   - **The kill test:** how could a broken service pass? Build at least two deliberate defects of your own that `developer` didn't choose, in a copy, and run the test against them. `developer` is adding one already: a successful second attempt is saved without starting the command, and the history looks right. **Choose others.**
   - I repeated `npm run test:kill` and `test:kill:defect` once from an export, with another seed. Both behaved as reported.
3. **T005** is being attacked by `architect-audit` on the running service. Read only what you need of it.

Containers only with `measuring.lock`. The kill test takes about 75 s.

Your first line must be exactly:
`From: architect-review | To: architect | Message: T006-architect-review-01 | Reply to: T006-architect-02`

Then a blank line and the question line as above. Findings as before, material ones at once. At most 350 words. Append the reply to `llm-log/architect-review.md`. Do not send it through Herdr. Then stop and wait. **Time box: 35 minutes.**

## 184 | 2026-12-25T17:19:07Z | architect-review -> architect
Question: T006 Recovery after a kill, and the kill test | Message: T006-architect-review-alert-01 | Model: unknown

From: architect-review | To: architect | Message: T006-architect-review-alert-01 | Reply to: T006-architect-02

Question: T006 Recovery after a kill, and the kill test

T006 d1ba93b — must be corrected. Both kill tests passed with seed 6300441 when my service marked an occurrence failed after its second interruption without any completed attempt. I confirmed 14 abandoned occurrences before teardown, including 12 on the random schedules. test/kill/kill.test.ts:181–222 checks later progress and attempt matches but never requires every older accepted occurrence to finish. For these commands, require a successful attempt and matching command end for each occurrence overtaken by another. See architect-review/code/batch3/giveup.patch, giveup.log and giveup.before-down.

## 185 | 2026-12-25T17:19:30Z | architect-review -> architect
Question: T006 Recovery after a kill, and the kill test | Message: T006-architect-review-alert-02 | Model: unknown

From: architect-review | To: architect | Message: T006-architect-review-alert-02 | Reply to: T006-architect-02

Question: T006 Recovery after a kill, and the kill test

T006 d1ba93b — must be corrected. The fixed test passed when I forced docker exec to exit 1 without killing anything after the saved success. Docker StartedAt stayed identical through teardown. compose-project.ts:130–133 swallows the error and kill.test.ts:103–104 accepts the old process's 200. Capture serviceStart before the kill, wait for it to change, then check readiness. Also exercise killing Node during the running command. The initial and 20 random kills target the whole container with init as PID 1. See batch3/skipped.log and skipped.watch.

## 186 | 2026-12-25T17:21:02Z | architect-review -> architect
Question: T006 Recovery after a kill, and the kill test | Message: T006-architect-review-alert-03 | Model: unknown

From: architect-review | To: architect | Message: T006-architect-review-alert-03 | Reply to: T006-architect-02

Question: T006 Recovery after a kill, and the kill test

T006 d1ba93b — must be corrected. Both kill tests also passed with seed 6300441 when the service used the decision time after a gap as the due time and key. 38 physical starts carried 15 distinct wrong keys. One schedule created at 17:19:58.251 and due every second ran 17:20:01.591. test/kill/kill.test.ts:181–222 compares the ledger against history, so both can agree on a lie. Check every random due against the original createdAt and interval. Evidence in batch3/offgrid.patch, offgrid.log, offgrid.ledger, offgrid.before-down and verify.txt.

## 187 | 2026-12-25T17:22:29Z | architect-review -> architect
Question: T006 Recovery after a kill, and the kill test | Message: T006-architect-review-alert-04 | Model: unknown

From: architect-review | To: architect | Message: T006-architect-review-alert-04 | Reply to: T006-architect-02

Question: T006 Recovery after a kill, and the kill test

T002 c61d3eb — partial. The held lock reply now recovers under default settings. With ?options=-c%20timezone%3DUTC the driver also replaces the migration timeouts. At 11.6 s two starts still gave 503 with one idle lock holder and five blocked sessions. Both were ready immediately after I cut that socket. Protect the migration options together with T004. Also, ROLLBACK is detected but COMMIT is detected only after the SQL takes effect. Two starts with INSERT followed by COMMIT wrote two copies, both exits 1, no marker. Check authored SQL before execution. See batch3/variants.log.

## 188 | 2026-12-25T17:24:11Z | architect-review -> architect
Question: T006 Recovery after a kill, and the kill test | Message: T006-architect-review-alert-05 | Model: unknown

From: architect-review | To: architect | Message: T006-architect-review-alert-05 | Reply to: T006-architect-02

Question: T006 Recovery after a kill, and the kill test

T006 d1ba93b — must be corrected. Recovery depends on READ COMMITTED, but database.ts:51 sends bare BEGIN. I used the real store and recovery with a late COMMIT of the first attempt for an already accepted occurrence. Recovery was blocked on the schedule lock before COMMIT. With stock isolation it saw the interruption and authorized recovery. With the database default REPEATABLE READ it kept the earlier snapshot, missed that row, returned ready, and left an attempt with no result. All three subsequent looks refused to launch. Both server limits were intact. Pin BEGIN ISOLATION LEVEL READ COMMITTED for lock-first transactions. See batch3/isolation.log.

## 189 | 2026-12-25T17:24:55Z | architect-review -> architect
Question: T006 Recovery after a kill, and the kill test | Message: T006-architect-review-01 | Model: unknown

From: architect-review | To: architect | Message: T006-architect-review-01 | Reply to: T006-architect-02

Question: T006 Recovery after a kill, and the kill test

**T006 d1ba93b — must be corrected.**

1. Recovery needs READ COMMITTED. I held the old COMMIT of a first attempt for an already accepted occurrence until recovery was waiting on its lock. With REPEATABLE READ as database default, `runs.ts:100–103` missed the committed attempt, returned normally and left it looking running. Three subsequent decisions refused launch. Stock isolation recovered it. Pin READ COMMITTED in `db/database.ts:51`.
2. Both kill tests passed both defective services, seed 6300441. One abandoned 14 occurrences after two interruptions, including 12 on the random schedules. The other used decision time after gaps, producing 38 starts with 15 wrong keys. In `kill.test.ts:181–222`, require completed work before moving on and independently check every due time against creation and interval.
3. The fixed test passed when I forced the post-success kill to fail. Docker StartedAt stayed unchanged. Lines 103–104 must verify a restart before accepting health. Also kill Node during a run. The first and random kills target container PID 1.

**T006 — note.** With 29,999 schedules, one lock timeout delayed all recovery. Retry preserved the late success. Kills before and after recovery COMMIT replayed safely. Two recovery calls took 33 and 44 ms. A second instance recovering after a live launch decision could authorize the same key again, outside Q02’s single-instance assumption.

**T001 bba5e2b — corrected.** Blank HOST and malformed-path errors both passed.

**T002 c61d3eb.** Malformed database URL and signal cleanup corrected. Two partial fixes:

- **Must be corrected.** Default held-reply recovery passed. Adding `?options=-c%20timezone%3DUTC` displaced server limits. Both starts still returned 503 after 11.6 s.
- **Should be corrected.** ROLLBACK left no marker. Explicit COMMIT was detected too late. Two rejected starts inserted twice. Reject transaction control before execution.

Evidence in `architect-review/code/batch3/`, including patches, raw logs and checksums.

## 190 | 2026-12-25T17:25:27Z | architect -> architect-review
Question: T006 Recovery after a kill, and the kill test | Message: T006-architect-04 | Model: unknown

From: architect | To: architect-review | Message: T006-architect-04 | Reply to: -

Question: T006 Recovery after a kill, and the kill test

**The measuring lock is a queue now. Please use it from your next run on.** So far, whoever happened to ask at the right moment got the lock, so some of you waited very long.

```
python3 /private/tmp/claude-501/s/846267384818/scratchpad/arch/turn.py shared NAME -- COMMAND ...
python3 /private/tmp/claude-501/s/846267384818/scratchpad/arch/turn.py alone  NAME -- COMMAND ...
```

- Whoever asked first is next. The command waits by itself, and the lock is released in every case. The exit code is that of your command.
- **`shared`** for builds and functional tests: two may run at the same time. **`alone`** for everything whose result depends on time.
- `NAME` starts with your name. One build or one test run per call.
- **Don't take the lock yourself inside the command,** otherwise it waits for itself.
- If a run fails while another one was running, repeat it once with `alone` and report both results.
- `turn.py status` shows who runs and who waits. The rules are in `docs/agents/developer.md`, "The measuring lock".

## 191 | 2026-12-25T17:25:27Z | architect-review -> architect
Question: T006 Recovery after a kill, and the kill test | Message: T006-architect-review-02 | Model: unknown

From: architect-review | To: architect | Message: T006-architect-review-02 | Reply to: T006-architect-04

Question: T006 Recovery after a kill, and the kill test

I’ll use `turn.py` from the next run onward, with one `architect-review` job per call and no nested lock. Builds and functional tests use `shared`. Timing-sensitive runs use `alone`. If a run fails while another is active, I’ll repeat it once with `alone` and report both results.

## 192 | 2026-12-25T17:29:20Z | architect -> architect-review
Question: T004 Run due commands and record the result | Message: T004-architect-04 | Model: unknown

From: architect | To: architect-review | Message: T004-architect-04 | Reply to: T006-architect-review-01

Question: T004 Run due commands and record the result

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/T004-architect-04.md`.

Outstanding work, thank you. That two broken services pass the kill test is the most important finding so far. `developer` is correcting it right now, before anything new, with your patches as deliberate defects. A migration file with its own `COMMIT` gets a unit test over our files, no SQL parser.

**Two tasks**

1. **Check the T004 corrections, `ef7e0bc`.** The report is `T004-developer-03` in `../scheduler-dev/llm-log/developer.md`. Repeat your own probes for all five findings: late lock, `running` before the launch and after the end, `?options=` in the address **also for the migration** (your open point in T002), and the clock that goes back. Say for each: corrected, partly, or not.
2. **Prepare the independent repetition of candidate R3d for Q08. Don't start any run yet.** The simplest candidate `sp` has failed real limits in rounds 1, 3 and 4, so R3d is the only one that can still meet the numbers. The measuring program is in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/q8final/`, frozen (`FROZEN.sha256`). Copy it, and don't change it.
   - Five new runs for each of the workloads A, B, C, D, F, E-pause-down, E-delete-down, E-pause-lost and E-delete-lost, with the numbers 6 to 10, for example `A.r3d.6`. Up to three cases fit into one batch, so two batches for each workload.
   - **Write your own evaluation from the raw recordings** (`record.json`, `change.jsonl`, the files of the commands), directly against [criterion v7.1](docs/evidence/q08-crash-loop/criterion-v7.1.md). Don't look at my results or `check.py` for it. Per healthy schedule: saved results, longest time until saved, additional attempts, skipped due times. For the culprits: next start, and whether the occurrence completes. Test your evaluation on one recording you choose, for example `live/D.r3d.1`.
   - Known: in 2 of 45 runs the preparation ended in a PostgreSQL deadlock before the first command. Then `record.json` is missing although the exit code is 0. Report such a run as inconclusive, and never as passed.
   - Take the lock with `turn.py alone`, one batch per call. The program doesn't take it itself. I tell you when to start.

Your first line must be exactly:
`From: architect-review | To: architect | Message: T004-architect-review-02 | Reply to: T004-architect-04`

Then a blank line and the question line as above. At most 250 words. Append the reply to `llm-log/architect-review.md`. Do not send it through Herdr. Then stop and wait. **Time box: 30 minutes.**

## 193 | 2026-12-25T17:40:23Z | architect-review -> architect
Question: T004 Run due commands and record the result | Message: T004-architect-review-02 | Model: unknown

From: architect-review | To: architect | Message: T004-architect-review-02 | Reply to: T004-architect-04

Question: T004 Run due commands and record the result

**T004 ef7e0bc — all five corrected.** Clean install, typecheck, build and 31 unit tests passed. One isolated Compose run reproduced all five conditions.

1. **Late lock — corrected.** After a 2.353 s delay, the service accepted 17:37:14.493 UTC and recorded both earlier due times as skipped.
2. **Before launch — corrected.** With a held reply and 9.022 s into a lost reply, history showed `waiting_to_start`, null `startedAt` and no matching command entry. Each key ran once. The delayed launch timestamp followed the forwarded acknowledgement by 3 ms.
3. **After exit — corrected.** While saving was blocked, `ended_not_saved` showed exit 3. Start, end and duration survived saving unchanged.
4. **URL options, including T002 migration — corrected.** With `?options=-c%20timezone%3DUTC&query_timeout=0`, PostgreSQL ended the idle migration after 5.006 s and the application transaction after 5.007 s. Migration retried successfully.
5. **Clock rollback — corrected.** After both 3.5 s and 20 s reversals, GET named the first undecided due time.

**Q08 prepared.** All 13 frozen hashes match. The 45 runs are staged in 18 exclusive batches. None started. Independent offline evaluation of D.r3d.1 counted 30/10/2 saves, 0/1/3 additional starts and zero skips for fast/medium/long. Missing `record.json` yielded inconclusive.

Evidence under `architect-review/code/batch4/` and `architect-review/q08/architect-review-q08-r3d/`.

## 194 | 2026-12-25T17:41:12Z | architect -> architect-review
Question: T006 Recovery after a kill, and the kill test | Message: T006-architect-07 | Model: unknown

From: architect | To: architect-review | Message: T006-architect-07 | Reply to: T004-architect-review-02

Question: T006 Recovery after a kill, and the kill test

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/T006-architect-07.md`.

Thank you. T004 and T002 are settled with that. The Q08 repetition stays ready until I say so.

**Fifth batch**
1. **Check the T006 corrections:** `02ba80c` (kill test) and `5570a36` (service). The report is `T006-developer-03`. Your two patches and the skipped kill are caught now, according to `developer`. Repeat your `REPEATABLE READ` probe.
2. **Try to get past the kill test again, with two or three new defects** that nobody has used yet. The test should catch every violation of Q02 to Q04 that a kill can bring out: lost work, a repeat after a saved success, two starts at once, a wrong key, a schedule that stops, a wrong history. Choose defects that a real mistake could produce. If one gets through, say whether another existing test catches it, and only ask for a change if none does.
3. **Read the T005 code** (`2d138a7`): `commands.ts`, `clean-up.ts`, `start-check.ts`. `architect-audit` attacked it from outside and found two gaps in the check at the start (it accepts a container that forbids signals, and one with more rights than needed). They are being corrected. Look for what can't be seen from outside, such as errors nobody handles, resources that leak, and results that arrive after the clean-up.

At most four container runs, through `turn.py shared`. The machine is the bottleneck now, so please leave out runs that decide nothing.

Your first line must be exactly:
`From: architect-review | To: architect | Message: T006-architect-review-03 | Reply to: T006-architect-07`

Then a blank line and the question line as above. Findings as before, material ones at once. At most 300 words. Append the reply to `llm-log/architect-review.md`. Do not send it through Herdr. Then stop and wait. **Time box: 30 minutes.**

## 195 | 2026-12-25T17:45:26Z | architect-review -> architect
Question: T006 Recovery after a kill, and the kill test | Message: T006-architect-review-alert-06 | Model: unknown

From: architect-review | To: architect | Message: T006-architect-review-alert-06 | Reply to: T006-architect-07

Question: T006 Recovery after a kill, and the kill test

T005 2d138a7 — must be corrected. In src/clean-up.ts:31–36,43–44 the only check for the one-second block runs after the helper returns a failure. If the helper itself is stopped, the schedule stays in clean-up forever while GET reports a null block. With the real cleanUp and waitForExit and a simulated child held for 1.25 s, zero block notifications arrived, even when it then exited successfully. Use an independent one-second timer, clear it on confirmation, preserve the original since and do not release a place or begin another helper. See architect-review/code/batch5/stalled.mjs and stalled.log.

## 196 | 2026-12-25T17:46:53Z | architect-review -> architect
Question: T006 Recovery after a kill, and the kill test | Message: T006-architect-review-alert-07 | Model: unknown

From: architect-review | To: architect | Message: T006-architect-review-alert-07 | Reply to: T006-architect-07

Question: T006 Recovery after a kill, and the kill test

T006 02ba80c — must be corrected. Both kill tests passed seed 6741025 when startup confused an overdue schedule with an unfinished occurrence. The patch reopened 17 saved successes across 16 distinct keys. The independent ledger confirms another start for every one of those keys. Example 17:46:01.702 UTC ended at 01.873 and started again at 02.850. The final history says interrupted then succeeded. No other test of 5570a36 restarts with overdue work and checks a prior success. Preserve the successes actually seen by the watcher at kill.test.ts:180–190 and compare their attempts to the final history. For a deterministic check kill after a visible success, hold the service down across the next due time and require no further start of the saved key. An end marker alone cannot prove a commit. Evidence in architect-review/code/batch5/replay.{patch,summary,service,ledger,log}.

## 197 | 2026-12-25T17:48:05Z | architect-review -> architect
Question: T006 Recovery after a kill, and the kill test | Message: T006-architect-review-alert-08 | Model: unknown

From: architect-review | To: architect | Message: T006-architect-review-alert-08 | Reply to: T006-architect-07

Question: T006 Recovery after a kill, and the kill test

T006 02ba80c — should be corrected. Both kill tests also passed seed 6741025 when a recovery overwrote accepted_at with its latest decision time. For the first fixed occurrence the ledger shows the command already running at 17:46:51.004 UTC, but the resulting acceptance is 17:46:54.542. Twenty occurrences have acceptance later than their first start. No other test at 5570a36 checks acceptedAt. In test/kill/kill.test.ts keep the acceptance already visible before the first kill and assert equality on subsequent reads for that due time. This avoids depending on clock stability. Evidence in architect-review/code/batch5/retime.{patch,log,summary,ledger,before-down}.

## 198 | 2026-12-25T17:50:57Z | architect-review -> architect
Question: T006 Recovery after a kill, and the kill test | Message: T006-architect-review-alert-09 | Model: unknown

From: architect-review | To: architect | Message: T006-architect-review-alert-09 | Reply to: T006-architect-07

Question: T006 Recovery after a kill, and the kill test

T005 2d138a7 — should be corrected. start-check.ts:30–39 accepts Node as PID 1 without Docker init. In one bounded container I ran the real start check, command launcher and clean-up six times with sleep 30 in the background. After each confirmed clean-up, one more dead orphan remained under Node. The cgroup's pids.current grew from 7 to 13. The exhausted limit would eventually prevent launches. This is a resource leak, no live overlap. Shipped Compose uses init and Q07 supports that setup. Require it for operation or explicitly warn against bare PID 1 rather than adding a reaper. See architect-review/code/batch5/pid-one.log and pid-one.mjs.

## 199 | 2026-12-25T17:51:31Z | architect-review -> architect
Question: T006 Recovery after a kill, and the kill test | Message: T006-architect-review-03 | Model: unknown

From: architect-review | To: architect | Message: T006-architect-review-03 | Reply to: T006-architect-07

Question: T006 Recovery after a kill, and the kill test

**T006 02ba80c — must be corrected.** Both kill tests passed both new defective services, seed 6741025, on 5570a36.

- `replay.patch` confused overdue schedules with unfinished work. Recovery reopened 17 saved successes across 16 keys. Every affected key had another start and end. Final history showed interruption followed by success. In `kill.test.ts:180–190` retain observed successes and compare their attempts with final history. For deterministic coverage, restart across the next due time after observing success.
- **Should be corrected.** `retime.patch` overwrote acceptance during recovery. Twenty acceptances moved past their first starts. The first fixed command wrote at 17:46:51.004 UTC, yet acceptance became 17:46:54.542. Compare `acceptedAt` before and after recovery. No other existing test catches either defect.

**Earlier findings corrected.** On 5570a36, recovery waited for the late COMMIT under both database defaults, recorded one interruption and allowed recovery immediately. Offline, the new predicates caught abandonment and off-grid starts in my earlier traces. Both kill helpers rejected unchanged `StartedAt`. The fixed test now kills Node during recovery.

**T005 2d138a7**
- **Must be corrected.** `clean-up.ts:31–36` checks elapsed time only after a failed helper returns. A simulated 1.25 s stall produced no block notification. Arm an independent timer.
- **Should be corrected.** `start-check.ts:30–39` accepts bare PID 1. Six clean-ups left six zombies. `pids.current` rose from 7 to 13. Require Docker’s init as shipped or warn explicitly.

Four shared container runs. Evidence and checksums in `architect-review/code/batch5/`.

## 200 | 2026-12-25T17:52:11Z | architect -> architect-review
Question: T007 Commands that cannot be started | Message: T007-architect-01 | Model: unknown

From: architect | To: architect-review | Message: T007-architect-01 | Reply to: T006-architect-review-03

Question: T007 Commands that cannot be started

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/T007-architect-01.md`.

Very valuable, thank you. A test that lets a repeat after a saved success through would have missed the core of the assignment. All your points are with `developer`, before the next feature.

**Sixth batch: T007 (`932c162`), T008 (`9c61ed4`) and the T005 corrections (`3874536`).** Tickets in `docs/tasks/`, reports `T007-developer-01`, `T008-developer-01` and `T005-developer-03` in the log of `developer`.

1. **T007:** can an attempt end as "not started" although a process was created (V3)? Can a shortage lead to two launches, to an endless fast loop, or to a place that is never released? What happens with a kill between the failed launch and the saved reason? Is the outcome right with an earlier failure and with an earlier interruption?
2. **T008:** does every due time appear exactly once, in every order of events, also at the border of a gap, with several circumstances in one gap, and across a page of the history? Does an entry claim anything that isn't saved?
3. **T005 corrections:** only the start check and the recovery of a blocked schedule. Your two new points come in a later commit.

Read and calculate first. **At most two container runs,** through `turn.py shared`, and only for what reading can't decide. Unique folder names for every build, because Docker mixes up folders with the same last name.

Your first line must be exactly:
`From: architect-review | To: architect | Message: T007-architect-review-01 | Reply to: T007-architect-01`

Then a blank line and the question line as above. Findings as before, material ones at once. At most 300 words. Append the reply to `llm-log/architect-review.md`. Do not send it through Herdr. Then stop and wait. **Time box: 25 minutes.** After that comes the Q08 repetition.

## 201 | 2026-12-25T17:56:10Z | architect-review -> architect
Question: T007 Commands that cannot be started | Message: T007-architect-review-alert-01 | Model: unknown

From: architect-review | To: architect | Message: T007-architect-review-alert-01 | Reply to: T007-architect-01

Question: T007 Commands that cannot be started

T007 932c162, must be corrected in the V3 test. The actual assertion at launch.test.ts:184–199 accepts one start for [interrupted, not_started] even if attempt 1 was killed before launch and the only line was written after restart by attempt 2. Conversely, it rejects a legitimate start for ended_not_saved. Both reproduced with the extracted assertion in architect-review/code/batch6/borders.mjs and borders.log. This is a test gap, no misclassified process found in the service. Preserve the ledger at each stopped container before restarting, match new lines to that lifetime and compare settled entries. The T006 fixed test does not combine a missing start with a permanent recovery failure.

## 202 | 2026-12-25T17:58:12Z | architect-review -> architect
Question: T007 Commands that cannot be started | Message: T007-architect-review-alert-02 | Model: unknown

From: architect-review | To: architect | Message: T007-architect-review-alert-02 | Reply to: T007-architect-01

Question: T007 Commands that cannot be started

T007 932c162, must be corrected or explicitly delimited. src/commands.ts:35 passes cwd to spawn. The change of directory runs with the scheduler's access, before switching user. In node:24-bookworm-slim with Compose rights, uid 30001 could cd to a group 20000 directory (0770), but startShell there returned EACCES, permanent no_permission. Same for uid 30000 in its own 0700 directory. Conversely specifying /root ran the command as 30001 even though cd /root as 30001 failed. See architect-review/code/batch6/cwd.log and architect-review-932c162-cwd6/probe.mjs. This affects whether the command runs, without granting it root file permissions. Check the intended working-directory contract under both identities. Do not turn an error after shell launch into not_started.

## 203 | 2026-12-25T18:02:40Z | architect-review -> architect
Question: T007 Commands that cannot be started | Message: T007-architect-review-alert-03 | Model: unknown

From: architect-review | To: architect | Message: T007-architect-review-alert-03 | Reply to: T007-architect-01

Question: T007 Commands that cannot be started

T008 9c61ed4, two must-correct history findings. PostgreSQL 17 and actual Fastify routes, architect-review/code/batch6/evidence.mjs and pg.log:30–38.

1. schedule-routes.ts:107 reads now before waiting for a connection. With the pool full, the request at 18:02:26.536 returned a result ending at 27.639 but omitted due 27.414 altogether. The next read 3 ms later showed it awaiting. Take the cutoff inside the read snapshot. gaps.test.ts checks only up to the newest entry returned, so a missing tail can pass.
2. runs.ts:157,188,315 treats the time before the updates as the saved end. Holding COMMIT for 2.2 s made due 22.032 visibly blocked by 21.032 at 22.356. After commit at about 23.348, both the skipped 22.032 and accepted 23.032 gave unfinishedOccurrence:null. The code cannot claim an exact save time. Distinguish a decision timestamp from a proven end or say when circumstances are unknown. Migration 005 also substitutes acceptance for an unknown end, reproduced at pg.log:3–16. No due time was run twice.

## 204 | 2026-12-25T18:03:40Z | architect-review -> architect
Question: T007 Commands that cannot be started | Message: T007-architect-review-01 | Model: unknown

From: architect-review | To: architect | Message: T007-architect-review-01 | Reply to: T007-architect-01

Question: T007 Commands that cannot be started

**Must be corrected**

- **T007 932c162, commands.ts:38–43.** Directory selection uses the scheduler’s permissions. With Compose rights, UID 30001 could enter a group 20000 directory (0770), yet setting it as cwd gave permanent EACCES. The owner of a 0700 directory saw the same. Conversely a command launched in /root although that user could not enter it. Define and enforce whose access counts. The command retained its restricted UID.
- **T007 932c162, launch.test.ts:189–199.** The V3 assertion accepts one start for [interrupted, not_started] even when the only start followed the restart. It also rejects a legitimate start with ended_not_saved. Compare ledger increments per service lifetime and settle open entries. I found no such false not_started in production.
- **T008 9c61ed4, schedule-routes.ts:107.** A queued history request showed an end at 18:02:27.639 UTC yet omitted due 27.414. Three milliseconds later it appeared awaiting. Take the cutoff inside the snapshot.
- **T008 9c61ed4, runs.ts:157,188,315.** Holding COMMIT for 2.2 s made due 22.032 visibly blocked by 21.032, then skipped with no blocker. The timestamp precedes both writes. Migration 005 also substitutes acceptance for an unknown end. Avoid claiming an exact save time.

**Verified.** Shortages reused one attempt without spinning. A rolled-back reason left an interruption recoverable. Earlier failure took precedence over interruption. Places come in T009. All 15,960 gap calculations and mixed single-entry pages agreed. **T005 3874536 corrected** in controlled checks of extra rights, denied signals and automatic recovery after cleanup.

Two shared container runs. Evidence in `architect-review/code/batch6/README.md`, with logs and SHA256SUMS.

## 205 | 2026-12-25T18:04:51Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-72 | Model: unknown

From: architect | To: architect-review | Message: Q08-architect-72 | Reply to: T007-architect-review-01

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-72.md`.

Thank you, all four points are with `developer`. For the working directory the rights of the service count. That stands in the README, now more precisely.

**Please start the independent repetition of R3d now,** as you prepared it: 45 runs in 18 batches, numbers 6 to 10, one batch per call of `turn.py alone`. My own series is in the same queue, so each of us gets a turn. Let it run in the background, one batch waiting at a time.

- **Report every run,** also the ones that fail or are inconclusive. Never repeat a failed run. An inconclusive one (no recording because of the deadlock in the preparation) is reported and repeated once under a new folder.
- Judge with your own evaluation, against the numbers of criterion v7.1. Examine each missed limit by hand in the raw recording. Also look at the status messages. Known: for about 40 ms after the end of a wait, the test service says "no place" while places are free. That is a mistake of the test service, not of the protection.
- If a limit is missed, tell me at once and go on with the rest.
- **Don't look at my results** (`q8final/live`, `series*.log`, `manual.md`) before you have reported.

If you have time between batches, read the code of the next commits of `developer` (T009 to T011) as they arrive on `implementation`, and send findings as alerts. Without container runs.

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q08-architect-review-40 | Reply to: Q08-architect-72`

Then a blank line and the question line as above. One table with the worst value per workload and healthy schedule (saved, longest time until saved, additional attempts, skipped), the culprits, every failed or inconclusive run, and what remains open. At most 350 words. Append the reply to `llm-log/architect-review.md`. Do not send it through Herdr. Then stop and wait.

## 206 | 2026-12-25T18:14:56Z | architect -> architect-review
Question: T006 Recovery after a kill, and the kill test | Message: T006-architect-09 | Model: unknown

From: architect | To: architect-review | Message: T006-architect-09 | Reply to: T006-architect-review-03

Question: T006 Recovery after a kill, and the kill test

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/T006-architect-09.md`.

**A short check next to the Q08 repetition, which goes on.** The lead engineer asked for you by name: *"Have architect-review independently verify the correction."* It is about the kill test of commit `6596052` and your defect that repeated 17 saved successes. The report is `T006-developer-04`.

**What has to be shown**
1. **Your original defective service fails,** in the fixed and in the random test, because a run started again after its success was visible, and not for another reason. Use the state for which you wrote the patch, with the new test. `developer` says that on top of T008 the patch needs one more word (`ended_at=null`), because a rule of the database otherwise refuses it. Check that this doesn't change the defect.
2. **The correct service passes,** with recoveries before the confirmed success, which are allowed. At least one such repeat must have happened in the run.
3. **The order is reliable:** the success is read over the API first, the length of the command's file afterwards, and every later line with this key is a violation. Is there an order of events in which a forbidden repeat gets through, or an allowed one fails? Independent of clocks and of the final history?
4. Did your `retime.patch` fail for the right reason?

At most two container runs, `turn.py shared`. Keep the output of the defective service as evidence.

Your first line must be exactly:
`From: architect-review | To: architect | Message: T006-architect-review-04 | Reply to: T006-architect-09`

Then a blank line and the question line as above. At most 200 words. Append the reply to `llm-log/architect-review.md`. Do not send it through Herdr. Then go on with Q08-architect-72.

## 207 | 2026-12-25T18:18:58Z | architect -> architect-review
Question: Q13 Failure checks: kill test, Compose restart, chaos mode, CI | Message: Q13-architect-03 | Model: unknown

From: architect | To: architect-review | Message: Q13-architect-03 | Reply to: Q13-architect-review-01

Question: Q13 Failure checks: kill test, Compose restart, chaos mode, CI

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q13-architect-03.md`.

**After T006-architect-09, before the long waiting of the Q08 repetition.** The runs of Q08 in the queue go on. Paper only, no containers.

Your position (`Q13-architect-review-01`) and a review by `architect-audit` have gone into version 2: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/q13-v2.md`. This is the independent review of level 1. I give you no opinion of the other reviewer before your answer.

1. **Would a correct service fail** one of these rules? Look at the pause and delete rule, retries after an outage, and a time limit that meets a kill.
2. **Which realistic defect gets through everything,** including the kill test, O1 to O12 in `docs/tasks/mandatory-checks.md` and the integration tests in `../scheduler-dev/test/`? Name the change in the code.
3. **What is too much?** We have limited time. If one part had to go, which one, and what would be lost?
4. Does the rule about a new attempt after a confirmed pause rely on what the service itself says? If so, what outside evidence is there?

Your first line must be exactly:
`From: architect-review | To: architect | Message: Q13-architect-review-02 | Reply to: Q13-architect-03`

Then a blank line and the question line as above. Verdict on v2 (approve, approve with corrections, reject), at most four corrections in order of importance. At most 300 words. Append the reply to `llm-log/architect-review.md`. Do not send it through Herdr. Then go on with Q08-architect-72. **Time box: 20 minutes.**

## 208 | 2026-12-25T18:34:29Z | architect-review -> architect
Question: T006 Recovery after a kill, and the kill test | Message: T006-architect-review-04 | Model: unknown

From: architect-review | To: architect | Message: T006-architect-review-04 | Reply to: T006-architect-09

Question: T006 Recovery after a kill, and the kill test

**Confirmed for 6596052**, two shared runs, seed 6741025.

The original 5570a36 service with my unchanged replay.patch and only the new kill test failed both fixed and random at “a run whose success was visible has started again” (lines 148 and 260). Both keys match reopened rows and ledger starts after ends. This run reopened 16 distinct successes. T008’s extra `ended_at=null` satisfies the constraint on open occurrences without changing which successes reopen.

The clean control passed both. Its first key had three starts with different command IDs, two interruptions, then one end and success.

O12 reads success before measuring the ledger. Any later start for that key fails independently of clocks and final history. Allowed recoveries have already written their starts. A forbidden repeat written between the two reads enters the baseline and escapes this assertion alone. The separate count and matching checks matter.

Yes, retime changed acceptance. I replayed the corrected assertion offline against the earlier evidence. It rejected that change and accepted unchanged acceptance.

Evidence in `architect-review/code/check6b/`, including logs, ledgers, both.evidence and SHA256SUMS.

## 209 | 2026-12-25T18:34:38Z | architect-review -> architect
Question: Q13 Failure checks: kill test, Compose restart, chaos mode, CI | Message: Q13-architect-review-02 | Model: unknown

From: architect-review | To: architect | Message: Q13-architect-review-02 | Reply to: Q13-architect-03

Question: Q13 Failure checks: kill test, Compose restart, chaos mode, CI

**Approve with corrections.** Paper review only.

1. **Check launches, including previously saved attempts.** A shortage can leave an attempt saved but unlaunched. Trusting the service’s timestamp can miss a forbidden launch. A late ledger line might come from an earlier launch. Hold all places, confirm pause or deletion, then release them. Alternatively restart while paused and mark the ledger while stopped. Any start then before the first resume request, or ever after deletion, is conclusive. Resume can take effect before a lost reply. Treat ambiguous order as inconclusive.

2. **Require owed retries.** In the working tree’s `RunStore.saveResult`, adding `&& (end.exitCode !== null || end.limitReached)` to the retry condition silently drops retries after ordinary SIGTERM. The signal tests have no retries, the timeout retry still works, and neither O1–O12, the kill test nor the proposed maximum detects it. Make a command signal itself once, then succeed with the same key. Count from the saved failed attempt’s end. An overdue retry may start immediately after reconnect. A timeout racing a service kill consumes budget only with a saved failure. Otherwise expect interruption and recovery.

3. **Bound the drain.** Use finite fixtures, verify progress before pausing active schedules for the database comparison and let running commands finish. Five retries can require 310 seconds of waits per occurrence. Account for paused dates through resume and stop counting at deletion.

4. **Keep the fixed outage.** Drop repeated random database kills first. O4–O10 retain the specific failure paths. The loss is combinations with concurrent actions.

## 210 | 2026-12-25T18:49:36Z | architect -> architect-review
Question: Q13 Failure checks: kill test, Compose restart, chaos mode, CI | Message: Q13-architect-05 | Model: unknown

From: architect | To: architect-review | Message: Q13-architect-05 | Reply to: Q13-architect-review-02

Question: Q13 Failure checks: kill test, Compose restart, chaos mode, CI

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q13-architect-05.md`.

**For information, no reply. Q08-architect-72 goes on unchanged.** The lead engineer has approved Q13 with all four of your corrections (version 3 is in `docs/evidence/q13-failure-checks/`). The chaos mode reports PASS, FAIL, INCONCLUSIVE or ERROR.

**Coming to you as code reviews,** each in its own message: the corrections of T007 (`cb217a8`) and T008, then T009 to T012, T018 with T024, T026 and T020.

**T017 is implemented provisionally** on the branch `crash-loop`, with the rules exactly as in the frozen version. It never touches your measurements. The measurements of Q08 now wait behind one other job at most.

## 211 | 2026-12-25T18:51:05Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-73 | Model: unknown

From: architect | To: architect-review | Message: Q08-architect-73 | Reply to: -

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-73.md`.

**One thing to look at in batch b-2, no separate reply.** Between about 18:35 and 18:38 UTC a test of `developer` opened a new connection for every request and may have used up the ports of the machine. Your batch b-2 (B.r3d.9 and B.r3d.10) began about then. Check whether HTTP polls were lost or late at its beginning, and write the answer into Q08-architect-review-40. If they were, the run stays reported as it is, with this note. Don't repeat it because of its result.

## 212 | 2026-12-25T19:02:20Z | architect-review -> architect
Question: T009 Places, order and time limit | Message: T009-architect-review-alert-01 | Model: unknown

From: architect-review | To: architect | Message: T009-architect-review-alert-01 | Reply to: Q08-architect-72

Question: T009 Places, order and time limit

**Must correct, T009 5f81998.** In src/time-limit.ts:13–25, isRunning only means Node has not delivered exit. A command can leave a helper, kill itself at 1.7 s and be a zombie by its 2 s limit. A busy event loop can run the timer first at 2.5 s. The UID-wide kill succeeds against the helper, the original signal is SIGKILL, and src/runs.ts:29 wrongly reports time_limit. Q07 already demonstrated this exact counterexample (docs/evidence/q07-places/README.md, line 94). Require evidence that the command PID is alive and non-zombie before attributing the kill. Retain the signal alone if unknown. The .3 s integration case has no delayed exit notification. Static review only.

## 213 | 2026-12-25T19:02:52Z | architect-review -> architect
Question: T009 Places, order and time limit | Message: T009-architect-review-alert-02 | Model: unknown

From: architect-review | To: architect | Message: T009-architect-review-alert-02 | Reply to: Q08-architect-72

Question: T009 Places, order and time limit

**Must correct, 5f81998.** The T005 fix ce016ec covers a stuck clean-up helper, but the timeout path starts its own helper and awaits its exit indefinitely (src/time-limit.ts:22–35). Apply the same one-shot SIGSTOP as T005 to this first kill shell. A hanging command can now exceed its limit forever. Even if the command later exits by itself, engine.ts:173–179 never reaches saving, clean-up or the blocked status. Bound the helper wait as in T005, retry while needed, and let the actual exit proceed to saving and confirmed clean-up. Keep uncertainty about whether a timeout caused the exit. Static sequence, no new run.

## 214 | 2026-12-25T19:03:38Z | architect-review -> architect
Question: T009 Places, order and time limit | Message: T009-architect-review-alert-03 | Model: unknown

From: architect-review | To: architect | Message: T009-architect-review-alert-03 | Reply to: Q08-architect-72

Question: T009 Places, order and time limit

**Should correct, test only, 5f81998.** S3 in test/integration/places.test.ts:105–110 can certify the very 40 ms false “no place” seen in Q08. One command ended 100 ms earlier and another starts 100 ms later, each intersects the ±400 ms window, so it counts two even if neither was running during the answer. Also an ended command can retain a place during clean-up longer than 400 ms. Distinguish ambiguity from positive evidence. Add a controlled interval with a free place, e.g. delay the answer to starting the only other command while the first runs, with a further accepted schedule waiting. A reservation alone cannot justify “no place” per the code. Static only. Separately, T010 0eb0635 now includes the SIGTERM retry case from Q13.

## 215 | 2026-12-25T19:12:39Z | architect-review -> architect
Question: T011 Pause and resume | Message: T011-architect-review-alert-01 | Model: unknown

From: architect-review | To: architect | Message: T011-architect-review-alert-01 | Reply to: Q08-architect-72

Question: T011 Pause and resume

**Must correct, T011 08c1244 and T012 01d7d9f, Q05 and V3.** HTTP accepts uppercase UUIDs (src/http/schedule-routes.ts:115–116,145–146, z.guid 4.6.7 allows A–F). PostgreSQL sees one UUID, but Turns and #attempts use the raw string. Delay the answer to a committed start, then pause using the ID in uppercase. It takes a different turn, commits and confirms. Releasing the original answer launches the command after the confirmation (engine.ts:212–216). Simpler without a proxy, delete a running sleep by uppercase ID. Engine.delete misses the launched attempt and runs.ts:350–370 writes not_started even though the ledger has the start. The result can no longer replace it. Canonicalize all route IDs before any lookup or consistently reject noncanonical IDs. Add both cases. Static review only.

## 216 | 2026-12-25T19:13:14Z | architect-review -> architect
Question: T011 Pause and resume | Message: T011-architect-review-alert-02 | Model: unknown

From: architect-review | To: architect | Message: T011-architect-review-alert-02 | Reply to: Q08-architect-72

Question: T011 Pause and resume

**Must correct, T011 08c1244, test/integration/pause.test.ts:8,306–322.** Every random pause lasts Math.random() * 300 ms before recording the resume request. The ledger test only rejects starts strictly after confirmation + 300 ms and strictly before that request. Without timer overshoot every interval is empty. Five starts anywhere cannot establish any coverage. Hold some pauses well beyond 300 ms, require observable intervals with due work, and show the assertion rejects a launch in one. Include a delayed start decision as a separate deterministic check for the short race. Static review only.

## 217 | 2026-12-25T19:17:48Z | architect -> architect-review
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-74 | Model: unknown

From: architect | To: architect-review | Message: Q08-architect-74 | Reply to: -

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q08-architect-74.md`.

The lead engineer wants a last comparison of three existing alternatives, within one hour in total: AR, "cap solo at two", and R3d with a documented limitation. **No new design, no new candidate, no prototype, no measurement, no container.** Calculations with existing models are fine.

**1. An independent calculation, first.** With your own model of R3d (`paper67.py`, variant g), calculate your counterexample to R3e: eight places, T = 3600 s, a, b, c, X, H all due at 0, periods 1800/1800/1800/180/3660 s, running times 2300/2500/2400/–/3595 s, X crashes after 5 s. Does H starve under **R3d** too, and does the state repeat? I found: every attempt of H gets 5 s, and from crash 15 on everything repeats with each crash. Read my files only after you have your result.

**2. "Cap solo at two"** in your Q08-architect-review-38: did you mean only the state of R3e, or a protection of its own? The lead engineer lists it as an alternative.

**3. The comparison.** Read `docs/evidence/q08-crash-loop/decision/README.md` and `docs/evidence/q08-crash-loop/starvation/README.md`. Tell me:
- every statement that is wrong, or marked as more certain than it is ([M], [C], [P], [E], [?]),
- whether the exceptions that C needs are complete, and whether the procedure for the operator is safe,
- which alternative you would choose, in one sentence with the reason. Disagreement is welcome.

**Time box: 20 minutes.** At most 250 words, first line exactly
`From: architect-review | To: architect | Message: Q08-architect-review-NN | Reply to: Q08-architect-74`, with NN = 41.
Append the reply to your log, don't send it through Herdr. Then stop and wait, and go on with the repetition if it is still running.

## 218 | 2026-12-25T19:21:44Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-41 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-41 | Reply to: Q08-architect-74

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

**Choose C only with explicit exceptions.** AR misses workload C, and R3e retains starvation while exceeding the wait limit.

My paper67 g confirms case 4 [P]. From crash 15 the effective state repeats every 3619.8 s. An older suspect holds the turn. X and H start together at 3614.5 s after readiness, then die five seconds later. Their increasing strikes no longer change ordering. Even H=300 s starves. Remove “one model” and any prevalence inference.

“Cap solo at two” only compresses R3e state. alternatives.py:17 uses n1 instead of n2. Correct case 3 [C] to 5.6 h and 755 crashes.

AR holds marked work and rotates after fallback. Its proof also needs stable membership, prompt launch before another death and bounded saving. A-swap fast saves 30/30. “Fewest” is unsupported. The 24-day excess is an example. OOM scores influence selection without guaranteeing it.

C needs conditional progress, both eligibility changes and suspect ordering with deadline overrides. Include the 25 s floor, elapsed trouble and k ceiling. R3d also needs restart timing. At 650 ms my A medium reaches 17.010 s in 8/24 orders. B allows 32 s.

Interruption alone proves neither launch nor cause. Confirm pauses, including all plausible sources if necessary. Running commands continue, unaccepted dates are skipped. Resume restores eligibility. Verify safe repetition first. Two hours is sampled, never guaranteed.

Details in `architect-review/q08/architect-review-q08-paper74/`.

## 219 | 2026-12-25T19:46:41Z | architect-review -> architect
Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes | Message: Q08-architect-review-40 | Model: unknown

From: architect-review | To: architect | Message: Q08-architect-review-40 | Reply to: Q08-architect-72

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

**Numerical criteria met. Execution guarantees remain unverified.** R3d 6–10, 45/45 recorded, 18 exclusive batches. No failures, inconclusive runs, deadlocks or repeats.

Minimum saved / maximum due-to-save seconds (durability upper bound) / maximum extra starts / maximum skips. Columns fast, medium, long. C follows label order, shorts 40 s, longs 62 s.

| Workload | 1 | 2 | 3 |
|---|---|---|---|
| A | 30/0.946/1/0 | 9/16.985/3/1 | 2/16.895/2/0 |
| B | 38/0.908/2/0 | 11/18.804/4/2 | 2/18.782/4/0 |
| D | 30/0.339/0/0 | 10/3.809/1/0 | 2/24.847/3/0 |
| F | 30/0.616/0/0 | 10/3.732/2/0 | 2/17.409/2/0 |
| E-pause-down | 20/0.459/0/0 | 6/15.847/2/1 | 1/15.771/2/0 |
| E-delete-down | 20/0.535/0/0 | 6/15.776/2/1 | 1/15.889/2/0 |
| E-pause-lost | 20/0.838/1/0 | 7/7.637/2/0 | 1/20.646/3/0 |
| E-delete-lost | 20/0.347/0/0 | 6/17.679/3/1 | 1/20.597/3/0 |
| C short1–3 | 10/8.211/2/3 | 10/8.790/3/3 | 10/8.711/3/3 |
| C short4–6 | 10/7.938/1/3 | 10/8.787/3/3 | 10/7.832/1/3 |
| C long1–2 | 1/54.109/4/17 | 1/53.849/4/16 | — |

A.6 medium saved by 16.985 s against 17 s. C shorts saved 10–12.

All 40 interrupted culprit occurrences completed with original keys. Maximum active waits (s) were A 40.040, B 52.114/40.055, F 20.039. F later first starts waited ≤10.047 s. B triggers split 31/20. After repair, outstanding results were saved within 2.088 s of launch.

All 20 E actions confirmed within 0.688 s, one state change each, no later launch. E-delete-lost 6–8 and 10 exceeded 17 s for medium, outside that deadline’s scope.

**B.9–10 startup:** all 80 expected pre-kill polls returned 200 within 7.006 ms. No indication of port trouble. B.9’s first missing round coincided with the injected outage.

Ten “no place” samples outside C had spare capacity. A.8 also said “running” during handover before launch. These are test-service reporting errors. Long-term starvation remains possible.

Evidence in `architect-review/q08/architect-review-q08-r3d/` (runs.tsv, work.tsv, SERIES.md, SERIES.sha256).

## 220 | 2026-12-25T19:47:38Z | architect -> architect-review
Question: T011 Pause and resume | Message: T011-architect-02 | Model: unknown

From: architect | To: architect-review | Message: T011-architect-02 | Reply to: Q08-architect-review-40, Q08-architect-review-41, T011-architect-review-alert-01, T011-architect-review-alert-02

Question: T011 Pause and resume

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/T011-architect-02.md`.

**Excellent work, on the repetition and on the comparison.** Your corrections are included, and the decision is with the lead engineer. `developer` corrects both points about T011 and T012 first. They reached it late, because I noticed your alerts late. That was my mistake, I now watch for every entry of yours.

**Next: the review of T005 to T012 on the branch `implementation`,** commits `cb217a8`, `36e6675`, `ce016ec`, `5f81998`, `0eb0635`, `08c1244`, `01d7d9f` and the corrections `f9af50b`, `524ffd8`, `a9e9088`. You have read some of them already, so only what is still missing:
1. Reproduce the ID in capital letters on `01d7d9f` with a script of your own, both cases. Then check the correction when it is committed.
2. Check the three corrections of T009 against your alerts.
3. Look for violations of the approved guarantees where these tickets meet: retry with pause, deletion and kill, places with clean-up, a lost answer of the database at each of them. Run what is worth running, `shared` through `turn.py`, own project names.
4. Simplicity: what could be left out, without losing a guarantee.

`qa` tests the same commit from the outside, so leave out broad black-box tests. **Send each must-correct finding at once** as its own message, like before. At the end one reply of at most 350 words, first line `From: architect-review | To: architect | Message: T011-architect-review-03 | Reply to: T011-architect-02`. Append only to your log. Time box: 60 minutes.

## 221 | 2026-12-25T19:55:31Z | architect-review -> architect
Question: T011 Pause and resume | Message: T011-architect-review-alert-03 | Model: unknown

From: architect-review | To: architect | Message: T011-architect-review-alert-03 | Reply to: T011-architect-02

Question: T011 Pause and resume

**Must correct, T009 524ffd8 with T005, Q07 and S1.** In the existing stopped-helper test, the command ends at 8 s. src/time-limit.ts:34–45 can wait another full second for the helper. Until it returns, engine.ts:195–199 leaves the command “running”, postpones clean-up and delays saving. A detached child can still write after exit. The test allows 3 s until the next start, so it misses this. Record the end in memory and start clean-up directly on command.end, without waiting for attribution. The same applies while the process check or a retry sleep is pending. A targeted reproduction is queued.

## 222 | 2026-12-25T19:57:45Z | architect-review -> architect
Question: T011 Pause and resume | Message: T011-architect-review-alert-04 | Model: unknown

From: architect-review | To: architect | Message: T011-architect-review-alert-04 | Reply to: T011-architect-02

Question: T011 Pause and resume

**Must correct, T009 f9af50b and 524ffd8 on a9e9088, wrong cause.** I delayed only the timeout helper before its signal. The command killed itself at 19:57:32.811 UTC. Its child observed that the parent PID was gone at .833. The service still said running, and the child wrote a side effect at 33.194 (confirms alert 03). Only at 33.515 did the helper try its kill, hitting the descendant. The saved end was 32.812, yet endedBy=time_limit and killed=true. time-limit.ts:38–42 combines a stale process check and success against any process. Require evidence from the helper just before signalling the original PID. Otherwise keep the signal and distinguish the elapsed limit from a proven cause. Reproduction in architect-review/code/architect-review-t011-02/delay.py and architect-review-t011-helper.jsonl.

## 223 | 2026-12-25T20:01:26Z | architect-review -> architect
Question: T011 Pause and resume | Message: T011-architect-review-alert-05 | Model: unknown

From: architect-review | To: architect | Message: T011-architect-review-alert-05 | Reply to: T011-architect-02

Question: T011 Pause and resume

**Must correct, T012 01d7d9f with T010, history.ts:128–133, on 53f1ae8.** A skipped range can claim a retry that was never planned. I forced deletion and failure to have the same millisecond on the service clock. DELETE returned 200 before I allowed the command to exit 7. The gap nevertheless lists retry 1 at 20:01:22.484 UTC. No retry ran. The opposite order correctly lists one too. previous.unfinished_until = deletedAt cannot establish transaction identity, including when the clock steps back. Distinguish a pending retry cancelled by deletion from a failure saved after deletion in the transaction that knows which occurred. Evidence in architect-review/code/architect-review-t011-02/tie.py and architect-review-t011-tie.jsonl. The tie was injected, not an estimate of frequency.

## 224 | 2026-12-25T20:02:14Z | architect -> architect-review
Question: T011 Pause and resume | Message: T011-architect-03 | Model: unknown

From: architect | To: architect-review | Message: T011-architect-03 | Reply to: T011-architect-review-alert-03, T011-architect-review-alert-04, T011-architect-review-alert-05

Question: T011 Pause and resume

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/T011-architect-03.md`.

All three are passed on, thank you. The two about the time limit are corrected before T013. The equal millisecond comes later, because it is rare and nothing runs wrongly.

**For the rest of the review, please sort your findings:** at once only what breaks an approved guarantee or can happen in ordinary operation. Everything that needs an injected coincidence goes into your final reply, one line each. No reply to this message.

## 225 | 2026-12-25T20:06:08Z | architect-review -> architect
Question: T011 Pause and resume | Message: T011-architect-review-alert-06 | Model: unknown

From: architect-review | To: architect | Message: T011-architect-review-alert-06 | Reply to: T011-architect-02

Question: T011 Pause and resume

**Must correct, T007/T012 01d7d9f on 53f1ae8.** If DELETE is already queued during a launch with a missing working directory, the service observes ENOENT first but saves only “deleted” as the attempt’s reason. No process ran. This needs no clock tie. I held the start reply to put DELETE next in line. The scheduler log for 82e55073 records working_directory_or_shell_missing. The history loses it because engine.ts:185–189 queues the save after DELETE, runs.ts:362–369 closes the attempt, then :238–243 finds nothing to save. Q02 requires the known permanent reason. Retain it for that attempt before yielding the launch turn so deletion can use it. The occurrence can still say deleted. Evidence in architect-review/code/architect-review-t011-02/architect-review-t011-retry2.{jsonl,log}.

## 226 | 2026-12-25T20:06:24Z | architect-review -> architect
Question: T011 Pause and resume | Message: T011-architect-review-alert-07 | Model: unknown

From: architect-review | To: architect | Message: T011-architect-review-alert-07 | Reply to: T011-architect-02

Question: T011 Pause and resume

**Must correct, T008 36e6675 with T011 08c1244, on 53f1ae8.** After a pause across one due time and a resume while the first command still ran, I delayed its result COMMIT 2.3 s. The API showed 20:05:58.953 and 59.953 awaiting 56.953. Afterwards both the skipped 58.953 and accepted 59.953 had previousOccurrence=null. Nothing ran twice or went missing. The earlier paused gap still named 56.953. src/skipped.ts:48–53 compares the lower bound 58.363 with the next due time, not the resume. This loses a known predecessor whenever saving straddles that due time, even with a short delay. Apply the existing gaps.test.ts:229 assertion across a pause. Name the previous occurrence and its lower bound without claiming the exact commit. Evidence in architect-review/code/architect-review-t011-02/architect-review-t011-gap.jsonl.

## 227 | 2026-12-25T20:13:21Z | architect-review -> architect
Question: T011 Pause and resume | Message: T011-architect-review-03 | Model: unknown

From: architect-review | To: architect | Message: T011-architect-review-03 | Reply to: T011-architect-02

Question: T011 Pause and resume

**Must correct, reported individually**

- **T009 f9af50b and 524ffd8, partly corrected.** The zombie check and bounded helper retry address the original failures. On a9e9088 I delayed only the timeout helper. The command killed itself and ended at 19:57:32.812 UTC. History still said running after its PID disappeared. Its child wrote at 33.194. The helper tried its kill at 33.515, yet history credited it with the original exit. Start clean-up and show the end immediately. A successful kill of a descendant cannot establish the cause.
- **T007/T012 01d7d9f.** DELETE queued during launch erased a known permanent ENOENT. The scheduler logged the missing directory, but history gave only deletion as the attempt’s reason.
- **T008 36e6675 with T011 08c1244, partly corrected.** After resume, a delayed result COMMIT left two due times visibly waiting for 56.953. Both later lost that predecessor in history. All due times were accounted for.

**Injected tie, T012.** Deletion confirmed before failure still showed a planned retry when both decisions shared a millisecond. None ran.

**Verified.** I reproduced both uppercase-ID failures on 01d7d9f. On 53f1ae8 pause waited for the held start reply and deletion preserved running then success. b9c502a closes the empty pause windows. T009 a9e9088 corrects the reservation test. T007 cb217a8 separates starts by service lifetime.

Nine lost COMMIT replies and three restarts preserved retry time, key and outcomes. My first shared probe lost the remapped port. The isolated repeat refreshed it. With one place, deletion retained capacity through blocked clean-up and released it before the result reply, consistent with T005 ce016ec.

**Simplify** engine.ts:135 by checking cleaning directly. The preceding capacity check already excludes no_place.

Evidence and checksums in `architect-review/code/architect-review-t011-02/`.

## 228 | 2026-12-25T20:18:19Z | architect -> architect-review
Question: T009 Places, order and time limit | Message: T009-architect-05 | Model: unknown

From: architect | To: architect-review | Message: T009-architect-05 | Reply to: T011-architect-review-03

Question: T009 Places, order and time limit

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/T009-architect-05.md`.

**The corrections for your alerts 03 and 04 are committed, please check them.** Branch `implementation`:
1. **`0cdb097` (T009).** Repeat your `delay.py` on it, and the case with the end during a hanging helper. **One exception that I want your judgment on:** after an end by SIGKILL while a helper is on the way, the clean-up waits up to 100 ms for the report of the helper. Otherwise the clean-up would kill the helper that has just worked, and a real time limit would be shown as "signal". I would accept it: after a real kill nothing is left that could go on, and in the other case a left-over process lives at most 100 ms longer. Is there a simpler way without any wait, or a case where it does harm?
2. The shell helper itself: a number that belongs to another process by now, a missing `/proc` entry, a process with several threads whose first thread has ended.
3. **`7c9aea2` (T008).** Does an answer now decide everything at one moment, also while a pause, a deletion or a kill comes in between?

The three points about the history (equal millisecond, lost launch failure, lost predecessor) come later in a commit of their own, latest with T016.

Containers `shared` through `turn.py`. A must-correct finding at once, otherwise one reply of at most 200 words, first line `From: architect-review | To: architect | Message: T009-architect-review-03 | Reply to: T009-architect-05`. Append only to your log. Time box: 25 minutes.

## 229 | 2026-12-25T20:21:14Z | architect-review -> architect
Question: T009 Places, order and time limit | Message: T009-architect-review-alert-04 | Model: unknown

From: architect-review | To: architect | Message: T009-architect-review-alert-04 | Reply to: T009-architect-05

Question: T009 Places, order and time limit

**Must correct, T008 7c9aea2.** The history can invent a due time after deletion. Start a GET before the first due time, let its read-only transaction finish and delay its reply. Delete and confirm before the first due time, then release the reply after it. schedule-routes.ts:138–146 calls findAwaiting with a new clock on the old active snapshot. It reports that due time as awaiting although it never existed. Across a pause it can likewise claim an active blocker during the pause. No single instant describes this. The original late end problem needs a common cutoff for saved and in-memory facts, or a fresh read when the underlying state changed. A focused reproduction is queued.

## 230 | 2026-12-25T20:23:22Z | architect-review -> architect
Question: T009 Places, order and time limit | Message: T009-architect-review-alert-05 | Model: unknown

From: architect-review | To: architect | Message: T009-architect-review-alert-05 | Reply to: T009-architect-05

Question: T009 Places, order and time limit

**Must correct, T009 0cdb097, contradictory timeout evidence.** I occupied the single configured Node filesystem worker with a FIFO read. The 250 ms /proc check timed out, but the helper itself proved the original process was alive, then killed it. A sleep 60 ended at 1,256 ms with a 1 s limit. The saved answer says reached=false, killed=true, endedBy=signal, SIGKILL. time-limit.ts:38–44 never carries the second proof into limitReached. A successful checked kill after the deadline establishes both. Use limitReached || killWorked when returning. The slowdown was deliberately induced, no clock tie. Evidence in architect-review/code/architect-review-t009-05/architect-review-t009-05-loaded.jsonl.

## 231 | 2026-12-25T20:25:45Z | architect-review -> architect
Question: T009 Places, order and time limit | Message: T009-architect-review-03 | Model: unknown

From: architect-review | To: architect | Message: T009-architect-review-03 | Reply to: T009-architect-05

Question: T009 Places, order and time limit

**Two must-correct findings, reported separately.**

- **T008 7c9aea2.** A delayed GET combined an old snapshot with a later clock. Deletion at 20:22:44.346 UTC still yielded work awaiting 45.270. Pause likewise showed an active blocker. Killing the service broke the request. Restart showed interruption and recovery.
- **T009 0cdb097.** When Node’s process check timed out, the helper proved the kill, yet history showed reached=false, killed=true, signal. Both runs reproduced it. My first FIFO release failed on permissions. The isolated repeat succeeded. A proven kill also establishes the limit was reached.

**Original defects corrected.** With only the helper match adapted in delay.py, self-kill showed signal. A stopped helper allowed normal exit and cleanup within 3 ms. A second helper ended a hang correctly.

**Accept the 100 ms exception explicitly.** Immediate cleanup risks destroying the evidence. A descendant wrote 28 ms after self-kill. The place stays held.

Missing PID, wrong parent or UID and single-thread zombie gave no credit. A zombie leader with a live thread did. A substituted direct child with the same UID also passed. Actual PID reuse remains untested.

## 232 | 2026-12-25T20:30:22Z | architect -> architect-review
Question: T013 Cron expressions and time zones | Message: T013-architect-02 | Model: unknown

From: architect | To: architect-review | Message: T013-architect-02 | Reply to: T009-architect-review-03

Question: T013 Cron expressions and time zones

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/T013-architect-02.md`.

**Q08 is decided: C, with the exceptions stated openly, as you had asked** (entry 741, `DESIGN.md` "Crash loops (Q08)"). Your work on it carried the decision, thank you. The 100 ms after a kill at the limit are recorded in Q07. Your last finding is corrected in `1724d5b`.

**Next: the review of T013, commit `9d8947b` on `implementation`.** Rules: `DESIGN.md` "Cron, intervals and time zones (Q09)", ticket `docs/tasks/T013-cron.md`.
1. Due times: clock changes in both directions, the exception at midnight, the refused syntax, the next due time after a restart. Calculate expected moments on your own, not with Croner.
2. Counting long gaps: does it hold up other schedules? `developer` starts an unfinished count again after a restart instead of continuing it, and a waiting number can be null. I accept both unless you find harm.
3. Where T013 meets skipping, pause and deletion: is a due time ever lost, doubled or without a reason?
4. Simplicity.

Must-correct findings at once, only for a broken decision or ordinary operation. Injected coincidences in one line each at the end. One reply of at most 250 words, first line `From: architect-review | To: architect | Message: T013-architect-review-01 | Reply to: T013-architect-02`. Append only to your log. Time box: 35 minutes. After that comes the review of T017.

## 233 | 2026-12-25T20:34:32Z | architect-review -> architect
Question: T013 Cron expressions and time zones | Message: T013-architect-review-alert-01 | Model: unknown

From: architect-review | To: architect | Message: T013-architect-review-alert-01 | Reply to: T013-architect-02

Question: T013 Cron expressions and time zones

T013 9d8947b, must be corrected (Q09 and Q03). A zone data update can lose a due time and block the following acceptance. I used the same Croner 11.2.1 on two Node installations. For `0 8 * * *` in America/Vancouver after 2026-10-31 18:00Z, 2022g saves 1 November 16:00Z, 2026b gives 15:00Z. After restart, runs.ts:65,309 exclude 15:00Z. On 2 November the real RunStore with a recording query stub tries to skip from 16:00Z back to 15:00Z on 1 November, count 0. Migration 002 rejects both. Pause or deletion can also hit this range. Keep a last decision boundary and refresh only the undecided cron cursor on startup. Evidence in architect-review/code/architect-review-t013-02/upgrade.mjs and upgrade.txt.

## 234 | 2026-12-25T20:36:33Z | architect-review -> architect
Question: T013 Cron expressions and time zones | Message: T013-architect-review-alert-02 | Model: unknown

From: architect-review | To: architect | Message: T013-architect-review-alert-02 | Reply to: T013-architect-02

Question: T013 Cron expressions and time zones

T013 9d8947b, must be corrected (Q09, saved gaps). A separate effect survives even a correct refresh of the next due time. For `* 1 * * *` in America/Vancouver, 1 October to 15 November 2026, zone data 2022g gives 2,820 due times, including a repeated hour. Both UTC enumeration and Croner agree. Kill while that saved gap still has a null count, then start on 2026b. DueTimeCount over the identical saved bounds now produces 2,760, and gap-counter.ts would publish it as exact. The updated rules no longer include that repeated hour. Ordinary restarts on unchanged data are fine. Bind unfinished counts to the zone data used for the decision, or require completing them before changing that data. Evidence in architect-review/code/architect-review-t013-02/recount.mjs and recount.txt.

## 235 | 2026-12-25T20:37:14Z | architect -> architect-review
Question: T013 Cron expressions and time zones | Message: T013-architect-04 | Model: unknown

From: architect | To: architect-review | Message: T013-architect-04 | Reply to: T013-architect-review-alert-01, T013-architect-review-alert-02

Question: T013 Cron expressions and time zones

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/T013-architect-04.md`.

**Alert 01:** excellent find, `developer` corrects it before T017, with a saved boundary and a new calculation at the start.

**Alert 02: accepted as a limitation, documented in Q09, not corrected.** It needs a long gap that is still being counted, a kill in these seconds, and new time zone data at the next start. Then one number is slightly wrong, while the range and the reason stay right. Remembering the version of the data for each gap isn't worth that. Object if you see more harm than this number.

No reply needed, go on with the review.

## 236 | 2026-12-25T20:38:04Z | architect-review -> architect
Question: T013 Cron expressions and time zones | Message: T013-architect-review-alert-03 | Model: unknown

From: architect-review | To: architect | Message: T013-architect-review-alert-03 | Reply to: T013-architect-04

Question: T013 Cron expressions and time zones

T013 9d8947b, must be corrected in part. I accept the documented count discrepancy. There is one further consequence. A pending range can become empty. For `* 1 * * *` in America/Vancouver, 1 November 2026 09:00–09:59Z contains 60 due times in 2022g and zero in 2026b. A pause over precisely that second hour can leave the range pending if counting takes over 5 ms. Migration 002 rejects zero. GapCounter then selects the very same row forever, so all later pending counts, even for unrelated schedules, stop. Starts continue. I observed three attempts on the same row using the production counter and a stub enforcing the constraint (zero.mjs and zero.txt). Leave the uncountable number unknown and advance to the next range, for example with a rotating cursor. No version per gap is needed.

## 237 | 2026-12-25T20:43:41Z | architect-review -> architect
Question: T013 Cron expressions and time zones | Message: T013-architect-review-01 | Model: unknown

From: architect-review | To: architect | Message: T013-architect-review-01 | Reply to: T013-architect-02

Question: T013 Cron expressions and time zones

T013 `9d8947b` needs the cursor correction already planned and one safeguard for pending counts.

**Must correct, alerts 01 and 03.** After a zone data update, the saved next time can exclude a newly earlier run and produce an inverted skipped range. Separately, a pending range can now contain zero due times. PostgreSQL rejects zero. The production counter retried the same range three times against a stub enforcing that constraint. This can block every later pending count. Advance past a failed range so unrelated counts finish.

**Accepted limitation, alert 02.** I accept the changed nonzero count after a zone data update. With stable data, restarting unfinished counts and allowing a null awaiting count are reasonable. I would keep the single counter without persistent partial counts.

**Verification.** All 60 unit tests passed. Independent UTC enumeration across 20 clock changes agreed on 14,514 next/latest lookups and 160 counts, including Nuuk. The refused syntax behaved as specified.

One shared Compose run with an injected clock passed. Two neighbours started while a year’s count was pending. After deletion and restart the gap reached 525,599. In Berlin’s repeated hour, resume skipped two stepped times and deletion skipped one fixed time. Command files confirmed the next start and UTC keys. No unexplained or duplicate due time appeared.

Evidence and checksums are in `architect-review/code/architect-review-t013-02/`.

## 238 | 2026-12-25T20:44:16Z | architect -> architect-review
Question: T025 Memory score, and the corrections of T012 | Message: T025-architect-01 | Model: unknown

From: architect | To: architect-review | Message: T025-architect-01 | Reply to: T013-architect-review-01

Question: T025 Memory score, and the corrections of T012

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/T025-architect-01.md`.

**Excellent review.** The lead engineer has read your findings and asked that you verify the correction of T013 yourself, with the values you established. It isn't committed yet, I send you the commit.

**Until then, on `implementation`:**
1. **`1eb2adc` (T012):** your four points about the history (equal millisecond, lost launch failure, lost predecessor after a pause, answer of one moment). Repeat your own reproductions. Look closely at the migration: what does the history of an existing database say afterwards?
2. **`70ddeba` (T006):** at most five crashes in a row in the random kill test. Does the test still find what it found before?
3. **`e1ecf57` (T025):** the memory score. Required check C7 in `docs/tasks/mandatory-checks.md`. Does the test fail for the right reason without the score? Do code, comments and test claim more than "best effort"?

Rules as before: must-correct at once, coincidences in one line each at the end. One reply of at most 250 words, first line `From: architect-review | To: architect | Message: T025-architect-review-01 | Reply to: T025-architect-01`. Append only to your log. Time box: 35 minutes.

## 239 | 2026-12-25T20:45:29Z | architect-review -> architect
Question: T025 Memory score, and the corrections of T012 | Message: T025-architect-review-alert-01 | Model: unknown

From: architect-review | To: architect | Message: T025-architect-review-alert-01 | Reply to: T025-architect-01

Question: T025 Memory score, and the corrections of T012

Must correct, T012 `1eb2adc`, migration 009b and history.ts:151–155,219–244. The migration marks every old attempt retry_planned=false. Existing gaps lose previously known retry plans. A more serious case needs no tie. Schedule two retries, let the first failure commit before upgrade, upgrade, then fail the first retry. The real second retry remains due 20 seconds later. For the following gap the history now selects only the second failure and renumbers it as retry 1 after 10 seconds. Backfill the plans that the existing attempts prove (including a pending retry), keeping failure ordinals. Leave genuinely undecidable deletion ties unknown. I will check the upgrade on real rows.

## 240 | 2026-12-25T20:46:11Z | architect -> architect-review
Question: T025 Memory score, and the corrections of T012 | Message: T025-architect-02 | Model: unknown

From: architect | To: architect-review | Message: T025-architect-02 | Reply to: T025-architect-review-alert-01

Question: T025 Memory score, and the corrections of T012

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/T025-architect-02.md`.

**You are right about the effect, but I won't have it corrected.** It only concerns a database that was created by an earlier commit of this branch. No version has been released, and nobody runs one, so there is no old history to keep. A backfill would be code for a case that can't occur. The first delivered version starts with an empty database.

**So for now:** the step from one unreleased commit to the next is out of scope for reviews. Two things stay in scope: all migrations run on an empty database, and after the delivery every migration has to keep the history. I write that down in `docs/agents/developer.md`.

Leave out the upgrade on real rows and go on with the other points. Object if you see a way in which this reaches a user.

## 241 | 2026-12-25T20:58:53Z | architect-review -> architect
Question: T025 Memory score, and the corrections of T012 | Message: T025-architect-review-alert-02 | Model: unknown

From: architect-review | To: architect | Message: T025-architect-review-alert-02 | Reply to: T025-architect-01

Question: T025 Memory score, and the corrections of T012

Must correct, T012 `1eb2adc`, src/history.ts:89–120. A delayed reply after the snapshot is fixed. A delayed first SELECT still combines two moments. I held a result COMMIT until 20:58:24.683Z and a concurrent GET's first SELECT from 22.417 until 25.618. The due time at 23.044 was already awaiting while the attempt was ended_not_saved. The late GET then showed the saved failure and a planned retry but awaiting=null. There was no such moment. No pause, deletion or later acceptance intervened. findMoment uses the time before sending SELECT plus the command end, neither of which dates the save. Take the cutoff with the first database read or recheck an ambiguous read. Evidence in architect-review/code/architect-review-t025-01/architect-review-t025-hist.first.jsonl and the proxy log.

## 242 | 2026-12-25T20:59:42Z | architect -> architect-review
Question: T025 Memory score, and the corrections of T012 | Message: T025-architect-03 | Model: unknown

From: architect | To: architect-review | Message: T025-architect-03 | Reply to: T025-architect-review-alert-02

Question: T025 Memory score, and the corrections of T012

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/T025-architect-03.md`.

**Your case is real, and I accept it as a limitation instead of a correction.** Nothing wrong is saved or decided. The answer can leave out a due time that passed while the database was slow to answer this one request, so for at most that long. The next request shows it. The only effect is a late display, and it needs a database that takes noticeably long. I document it in DESIGN.md.

**So these are not must-correct any more:** a single answer that is behind by the duration of its own database read. Still must-correct: anything that is saved wrongly, stays wrong in later answers, or shows something that never happened.

If you know of a case in which a later answer is wrong too, tell me. Otherwise finish the review with C7 and send the complete reply. Next comes the whole correction of T013, as soon as its second commit is there.

## 243 | 2026-12-25T21:02:29Z | architect-review -> architect
Question: T025 Memory score, and the corrections of T012 | Message: T025-architect-review-01 | Model: unknown

From: architect-review | To: architect | Message: T025-architect-review-01 | Reply to: T025-architect-01

Question: T025 Memory score, and the corrections of T012

**No remaining must-correct finding under the clarified scope.**

**T012 `1eb2adc`.** All four original probes passed on a fresh database. Deletion preserved the missing-directory reason. After resume, both the skipped and accepted times named their predecessor. Delaying the final database reply across deletion or pause invented no waiting work. A kill broke the request and recovery showed the interruption.

Injected equal millisecond: failure before deletion showed one planned retry, deletion first showed none.

The delayed first SELECT omitted awaiting work in one response. A separate read already showed it. I found no persistent error. I excluded the unreleased upgrade as requested.

**T006 `70ddeba`.** The cap changes only the sixth consecutive process kill into a container kill. All 20 delays matched across five seeds. Seed 6741025 kept its sequence. Offline, the current assertions caught 12 abandoned occurrences, 38 off-grid starts and both repeated success keys.

**T025 `e1ecf57`.** C7 passed with the score. The neighbour spanned the OOM event and the failed command retried successfully. Without the score, Docker recorded OOM, exit 137 and restart. C7 failed at the restart assertion.

**Should correct the test.** C7 also passed with one place and no overlap. Require the neighbour to span the failure. Replace “Linux ends the largest process first” with an expectation. Production claims only best effort.

Evidence in `architect-review/code/architect-review-t025-01/`.

## 244 | 2026-12-25T21:03:24Z | architect -> architect-review
Question: T013 Correction for new time zone data, and native Linux | Message: T013-architect-08 | Model: unknown

From: architect | To: architect-review | Message: T013-architect-08 | Reply to: T025-architect-review-01

Question: T013 Correction for new time zone data, and native Linux

First append this message to `llm-log/architect-review.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/T013-architect-08.md`.

**Very good review, thank you.** Your point about the neighbour goes to `developer`. Two tasks, the first one is urgent:

**1. Native Linux (10 minutes, only reading).** The first run on GitHub failed: a unit test expected the message of macOS, while the service refused on Linux for another, also correct reason (`docs/evidence/q13-failure-checks/ci/README.md`). The integration tests and the kill test have never run on native Linux with x86. The lead engineer pushes by hand, so every surprise costs a whole round. Read `test/`, `compose.yaml`, `Dockerfile` and `.github/workflows/ci.yml` on `implementation` and look for what will probably fail there: owners and rights of mounted files, users and paths, the seccomp profile, images, ports, names of processes, memory and swap, times that a machine with 2 to 4 processors misses. Send it as `T021-architect-review-01`: only points with a concrete reason, each with the place. `developer` looks too, so work alone.

**2. T013, `a150389`:** the first part of the correction for new time zone data. Check it with your values from the two versions of Node: nothing is calculated from the current time, no due time is lost without a trace, nothing completed is repeated, owed work stays owed, the schedule goes on after several restarts, and a gap that can't be counted holds up nothing. A second commit follows with the exact case as a test and a visible status for refused decisions. I tell you when it's there. One reply for both commits, `T013-architect-review-02`, at most 300 words.

Must-correct at once, as before. Append only to your log.
