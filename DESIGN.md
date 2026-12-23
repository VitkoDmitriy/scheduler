# Design

A scheduling service: callers register commands over HTTP, the service runs them when they are due and keeps a record of every run. This document is for the engineer who picks it up next.

**Status:** architecture phase, no code yet. Decided: Q01 (scope). Next: Q02 (execution guarantee). The decision index is [llm-log/commits.md](llm-log/commits.md).

"The brief" is the company's take-home brief, version 6. The company also answered three questions in writing, cited here as clarifications 1-3:

1. The six hours are human working time. Agent run time and parallel agents do not count.
2. An existing engine is allowed if this document says why. Only the cron parser must not be our own.
3. Killing and restarting the application process is enough. A full Compose restart is a bonus.

## Scope (Q01)

### What was proposed

- **Full scope:** every must-have and nice-to-have, plus a full Compose restart check. More to review and explain within the time limit.
- **Must-haves only:** cheaper to review and closest to the brief's warning against extra features. The lead engineer had already set the full scope.
- **Order of decisions:** choose the engine right after the guarantee, or agree on behavior first and measure engines against it.

### What we will do

In scope:

- All must-haves and deliverables in the brief, and its process rules: unedited prompts linked to commits, small commits, no rewritten history.
- All nice-to-haves: retries with an explainable backoff, captured output readable through the API, `/healthz` and basic `/metrics`, and a chaos mode that restarts the service and makes commands fail at random.
- A full Docker Compose restart with persistent data, as an additional check.

Out of scope:

- UI, several scheduler machines, our own cron parser and hosting. The brief excludes these.
- Editing a schedule over HTTP.
- Recovery from destroyed storage.

A nice-to-have must not weaken the execution guarantee or the kill test. The scope is reduced only with the lead engineer's explicit approval.

Behavior is decided before the engine. Before an engine is chosen, any later assumption that could rule out a candidate is raised first.

### Why

The lead engineer's reasons:

- The brief lists create, list, read, pause, resume and delete, but no editing.
- The brief says "a machine disappearing mid-run" and "Assume one instance". Together with clarification 3, this means losing the process, not the data.
- Defining behavior first gives independent criteria for comparing existing engines with a custom solution.

The team's analysis: an engine chosen early would let its defaults decide our behavior. The cost of our order is learning later what an engine would provide for free. All three agents named the same main risk: the full scope takes human review time away from the guarantee. The lead engineer accepted this and manages that time budget.

## Project constraints

Set by the lead engineer, not by the brief: strict TypeScript, Node.js, Fastify, PostgreSQL and Docker Compose, as one local application instance. An existing engine may add its own services; their operating cost then counts in the comparison.

## Assumptions

Things the brief does not say, and how we read them.

| Assumption | Decision |
|---|---|
| The service supports both cron and interval schedules. Each schedule has exactly one of them. | Q01 |
| Persistent storage survives any crash we design for. | Q01 |
| Callers do not need to edit a schedule. | Q01 |
