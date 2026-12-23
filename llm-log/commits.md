# Decision index

Maps each decision to its prompts, reviews, evidence and commit. Entry numbers refer to the `## <number> |` headings in the linked log. To find the commit for a decision:

```sh
git log -1 --format=%H --grep='^Decision-ID: Q01$'
```

Agents: `architect` is Claude Opus 5.6, `architect-review` is Codex with GPT-6.3-Astra xhigh, `architect-audit` is Antigravity CLI with Gemini Neon (High). Models were read from the live panes.

## Q01

**Scope and interpretation of the brief.** Decision ID: Q01. Approved version: v3. Status: approved.

| Prompt or message | Log entry | Outcome |
|---|---|---|
| Opening prompt from the lead engineer | [architect.md](architect.md) 1 | Started the architecture phase |
| Architect's own assessment, sealed by checksum before briefing | [architect.md](architect.md) 2, 7 | Input to v1 |
| Q01-architect-01, assessment request | [architect.md](architect.md) 3, [architect-review.md](architect-review.md) 1 | Answered by Q01-architect-review-01 |
| Q01-architect-02, assessment request | [architect.md](architect.md) 4, [architect-audit.md](architect-audit.md) 1 | Answered by Q01-architect-audit-01 |
| Q01-architect-review-01 | [architect.md](architect.md) 5, [architect-review.md](architect-review.md) 2 | Input to v1 |
| Q01-architect-audit-01 | [architect.md](architect.md) 6, [architect-audit.md](architect-audit.md) 2 | Input to v1 |
| Delivery problems | [architect.md](architect.md) 8, 10 | Replies are collected from the reviewers' logs |
| Q01-architect-03, review of v1 | [architect.md](architect.md) 9, [architect-review.md](architect-review.md) 3 | Q01-architect-review-02: approve with changes |
| Q01-architect-04, review of v1 | [architect.md](architect.md) 11, [architect-audit.md](architect-audit.md) 3 | Q01-architect-audit-02: approve with changes |
| Verdicts on v1 | [architect.md](architect.md) 12, 13 | Led to v2 |
| Q01-architect-05, review of v2 | [architect.md](architect.md) 14, [architect-review.md](architect-review.md) 5 | Q01-architect-review-03: approve with one ordering change |
| Q01-architect-06, review of v2 | [architect.md](architect.md) 15, [architect-audit.md](architect-audit.md) 5 | Q01-architect-audit-03: approve |
| Verdicts on v2 | [architect.md](architect.md) 16, 17 | Led to v3 |
| Proposal v3, full text | [architect.md](architect.md) 18 | Approved |
| Question to the lead engineer | [architect.md](architect.md) 19 | Answered in entry 20 |
| Lead engineer's decision | [architect.md](architect.md) 20 | Approved, with a condition on v3 |
| Whitespace correction in architect-audit.md | [architect.md](architect.md) 21 | No message text changed |

- **Decision:** v3 scope approved, including both exclusions and the cron-or-interval assumption.
- **Condition:** v3 differs from v2 only by the ordering sentence. Checked by comparing v2 as sent to both reviewers with v3 as logged. Besides that sentence, only the version number in the title and the closing change note differ.
- **Evidence:** reading of the brief and clarifications. No experiments.
- **Recorded in:** [DESIGN.md, Scope](../DESIGN.md#scope-q01), [DESIGN.md, Assumptions](../DESIGN.md#assumptions).
- **Not created:** no ADR, because the scope is easy to change and is recorded in DESIGN.md. No glossary terms were settled.

Process rules the lead engineer added with this approval:

1. Q02 must explain how each proposed guarantee could be verified independently when the service is killed, for a custom build and for an existing engine alike.
2. The scope is not reduced without explicit approval. The lead engineer manages the time budget.
3. The question list is provisional. Questions may be added, split or reordered when evidence justifies it, one at a time.

## Q02

**Execution guarantee.** Decision ID: Q02. Approved version: v9. Status: approved.

| Prompt or message | Log entry | Outcome |
|---|---|---|
| Q01 commit receipt | [architect.md](architect.md) 22 | Administrative |
| Q02-architect-01, neutral question | [architect.md](architect.md) 23, [architect-review.md](architect-review.md) 7 | Answered by Q02-architect-review-01 |
| Q02-architect-02, neutral question | [architect.md](architect.md) 24, [architect-audit.md](architect-audit.md) 7 | Answered by Q02-architect-audit-01 |
| First preferences of both reviewers | [architect.md](architect.md) 25, 26, [architect-review.md](architect-review.md) 8, [architect-audit.md](architect-audit.md) 8 | Input to v1 |
| Architect's initial position, written before the reviewers were asked | [architect.md](architect.md) 27 | Input to v1 |
| Q02-architect-03, review of v1 | [architect.md](architect.md) 28, [architect-review.md](architect-review.md) 9 | Q02-architect-review-02: approve with changes |
| Q02-architect-04, review of v1 | [architect.md](architect.md) 29, [architect-audit.md](architect-audit.md) 9 | Q02-architect-audit-02: approve with changes |
| Verdicts on v1 | [architect.md](architect.md) 30, 31, [architect-review.md](architect-review.md) 10, [architect-audit.md](architect-audit.md) 10 | Led to v2 |
| Q02-architect-05, review of v2 | [architect.md](architect.md) 32, [architect-review.md](architect-review.md) 11 | Q02-architect-review-03: approve with changes |
| Q02-architect-06, review of v2 | [architect.md](architect.md) 33, [architect-audit.md](architect-audit.md) 11 | Q02-architect-audit-03: approve |
| Verdicts on v2 | [architect.md](architect.md) 34, 35, [architect-review.md](architect-review.md) 12, [architect-audit.md](architect-audit.md) 12 | Led to v3 |
| Q02-architect-07, review of v3 | [architect.md](architect.md) 36, [architect-review.md](architect-review.md) 13 | Q02-architect-review-04: approve with changes |
| Q02-architect-08, review of v3 | [architect.md](architect.md) 37, [architect-audit.md](architect-audit.md) 13 | Q02-architect-audit-04: approve |
| Verdicts on v3 | [architect.md](architect.md) 38, 39, [architect-review.md](architect-review.md) 14, [architect-audit.md](architect-audit.md) 14 | Led to v4 |
| Proposal v4, full text | [architect.md](architect.md) 40 | Not approved |
| Question on v4 | [architect.md](architect.md) 43 | Answered in entry 44 |
| Draft over the word limit, and its correction | [architect.md](architect.md) 41, 42 | Never sent |
| Lead engineer's reply to v4 | [architect.md](architect.md) 44 | Prefers at-least-once; four points to address |
| Q02-architect-09, review of v5 | [architect.md](architect.md) 45, [architect-review.md](architect-review.md) 15 | Q02-architect-review-05: approve with changes |
| Q02-architect-10, review of v5 | [architect.md](architect.md) 46, [architect-audit.md](architect-audit.md) 15 | Q02-architect-audit-05: approve with changes |
| Verdicts on v5 | [architect.md](architect.md) 47, 48, [architect-review.md](architect-review.md) 16, [architect-audit.md](architect-audit.md) 16 | Led to v6 |
| Proposal v6, full text | [architect.md](architect.md) 49 | Not approved |
| Question on v6 | [architect.md](architect.md) 50 | Answered in entry 51 |
| Lead engineer's reply to v6 | [architect.md](architect.md) 51 | Six points to address; both reviewers must see the final version |
| Q02-architect-11, review of v7 | [architect.md](architect.md) 52, [architect-review.md](architect-review.md) 17 | Q02-architect-review-06: approve with changes |
| Q02-architect-12, review of v7 | [architect.md](architect.md) 53, [architect-audit.md](architect-audit.md) 17 | Q02-architect-audit-06: approve with changes |
| Verdicts on v7 | [architect.md](architect.md) 54, 55, [architect-review.md](architect-review.md) 18, [architect-audit.md](architect-audit.md) 18 | Led to v8 |
| Q02-architect-13, review of v8 | [architect.md](architect.md) 56, [architect-review.md](architect-review.md) 19 | Q02-architect-review-07: approve with changes |
| Q02-architect-14, review of v8 | [architect.md](architect.md) 57, [architect-audit.md](architect-audit.md) 19 | Q02-architect-audit-07: approve |
| Verdicts on v8 | [architect.md](architect.md) 58, 59, [architect-review.md](architect-review.md) 20, [architect-audit.md](architect-audit.md) 20 | Led to v9 |
| Proposal v9, full text | [architect.md](architect.md) 60 | Approved |
| Question on v9 | [architect.md](architect.md) 61 | Answered in entry 62 |
| Lead engineer's decision | [architect.md](architect.md) 62 | Approved on conditions |
| Q02-architect-15, final verification of v9 | [architect.md](architect.md) 63, [architect-review.md](architect-review.md) 21 | Q02-architect-review-08: approve |
| Verdict on v9 | [architect.md](architect.md) 64, [architect-review.md](architect-review.md) 22 | No new objection; cost experiment reproduced |

- **Decision:** at-least-once with five promises. After a restart, interrupted occurrences may start again immediately and without a limit. Promise 5 (no overlap) covers recovery and configured retries. The choice of crash-loop protection moves to Q08.
- **The lead engineer's reason:** the execution guarantee should remain independent of the recovery mechanism, and we should understand what an existing engine provides before committing to a custom recovery queue.
- **Conditions, all met before recording:**
  1. `architect-review` ran `docker info` (server 29.6.2), confirmed its three fixes in v9 and no other material change, and reproduced the cost experiment with the same outcomes. No new substantive objection.
  2. Promise 5 stays as written. Cleanup requirements are recorded for Q07.
  3. v9 already states the scope of promise 1, in "The guarantee", "When a command cannot be started" and "What progress depends on". The permanent launch failure stays an explicit exception with its own state. Its interaction with missed, late, paused and deleted work is carried to Q03 and Q05.
  4. Protection against starvation is recorded as a requirement for Q08 with its acceptance criterion, and the scenario for Q13. The measured table, its limits and the main weakness are in DESIGN.md.
- **Disagreement:** `architect-audit` would have limited promise 5 to crash recovery. The lead engineer decided against it and asked Q07 to solve the concern by cleanup.
- **Evidence:** [kill moments](../docs/evidence/q02-kill-moments/README.md), [overlap boundaries](../docs/evidence/q02-overlap-boundaries/README.md), [recovery rules](../docs/evidence/q02-recovery-limits/README.md), [crash prevention](../docs/evidence/q02-crash-prevention/README.md), [launch failures](../docs/evidence/q02-launch-failures/README.md).
- **Recorded in:** [DESIGN.md, Execution guarantee](../DESIGN.md#execution-guarantee-q02), [DESIGN.md, Requirements for later decisions](../DESIGN.md#requirements-for-later-decisions), [ADR 0001](../docs/adr/0001-at-least-once-execution.md), [GLOSSARY.md](../GLOSSARY.md).

## Pending questions

Provisional titles in dependency order. None is assigned or investigated before its turn.

| ID | Title |
|---|---|
| Q03 | Missed and overlapping work |
| Q04 | Retries and backoff after a failed command |
| Q05 | Pause, resume and delete, including work in flight |
| Q06 | Build or reuse the scheduling engine |
| Q07 | Command execution, timeouts and surviving child processes |
| Q08 | Crash recovery, shutdown and database outage, for both restart scopes |
| Q09 | Cron dialect, intervals, timezones and daylight saving |
| Q10 | Run evidence: recorded fields, captured output, retention |
| Q11 | HTTP contract, exposure, health and metrics |
| Q12 | Export and import |
| Q13 | Failure checks: kill test, Compose restart, chaos mode, CI |
| Q14 | Final review |

Points to cover when a question is reached. Added by the lead engineer unless marked. The requirements set with Q02 for Q03, Q05, Q07, Q08 and Q13 are in [DESIGN.md](../DESIGN.md#requirements-for-later-decisions) and are not repeated here.

- **Q03:** how lateness interacts with recovery after a crash, for example an interrupted nightly run when the service comes back 20 hours later, and how the decision affects the execution guarantee.
- **Q03** (from Q02, `architect`): if a recovery queue is ever added, a schedule must not start a later due time while an earlier one is in it; otherwise healthy work can starve.
- **Q07** (from Q02, `architect`): removing helpers that an ended command left behind before a retry, a time limit for commands that hang, and process 1 not cleaning up after commands without Docker's init. Also: raising the OOM score of commands, running them as another user, and how many commands may run at the same time after a restart.
- **Q08** (from Q02, `architect`): options measured so far for crash-loop protection are a growing delay with a queue, and isolation with suspension. The queue failed when the crashing schedule was itself due every 3 s, unless its later due times waited. The Q02 experiment did not check saved results; the Q08 check must.
- **Q08** (from Q02, `architect`): whether to guard against a second service container started by accident on the same database.
- **Q12** (from Q02, `architect`): importing schedules with their old IDs would produce equal idempotency keys in two environments.
- **Q11:** safe repetition of schedule creation over HTTP after a lost response. Compare the available approaches and their complexity before proposing an API change.
