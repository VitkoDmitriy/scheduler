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
