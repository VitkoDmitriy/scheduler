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

## Pending questions

Provisional titles in dependency order. None is assigned or investigated before its turn.

| ID | Title |
|---|---|
| Q02 | Execution guarantee: what counts as one run, and what would prove the guarantee false |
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
