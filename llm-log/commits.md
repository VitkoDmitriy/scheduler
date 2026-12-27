# Decision index

For a short introduction with selected decisions, begin with [Working with AI](README.md).

Maps each decision to its prompts, reviews, evidence and commit. Entry numbers refer to the `## <number> |` headings in the linked log. To find the commit for a decision:

```sh
git log -1 --format=%H --grep='^Decision-ID: Q01$'
```

| Agent | Model | What it did |
|---|---|---|
| `architect` | Claude Opus 5.6 | Research, proposals, coordination, documents, commits |
| `architect-review` | Codex with GPT-6.3-Astra xhigh | Independent review and experiments |
| `architect-audit` | Antigravity CLI with Gemini Neon (High), for a short time on 26 December Claude Sonnet 5.5 (High) | Independent check against the assignment, and what becomes public |
| `developer` | Claude Opus 5.6 | The service and its tests |
| `qa` | Codex with GPT-6 | Tests from the outside, measurements |
| `reviewer-correctness`, `reviewer-engineering` | Claude Opus 5.6 | Fresh reviews at the end, without knowing the earlier work |
| `independent-audit` | Claude Opus 5.6 | One read-only audit that the lead engineer started separately. [Its log](independent-audit.md) was copied from the transcript of that session afterwards, with the original times. It is in Russian |

Models were read from the live panes or named by the agents themselves.

## Where to start

The logs are long because they are append-only and keep failed attempts and corrections too. Known gaps are listed at the end of [Q14](#q14). These places show best how decisions and mistakes were handled:

| What happened | Read | Result |
|---|---|---|
| The lead engineer refused the guarantee twice, because of overlaps after a crash and recovery without a limit, and asked for experiments | [architect.md](architect.md) 44, 51, 62 | [Q02](#q02) |
| The lead engineer did not approve that commands wait for a place before their due time is accepted. The next experiment compared it with accepting first, and accepting first was chosen | [architect.md](architect.md) 224, 241 | [Q07](#q07), [Q03-R2](#q03-r2) |
| A criterion that a harmful service could have met was found by the lead engineer with an example | [architect.md](architect.md) 302 | [Q08-1](#q08-1) |
| Our own checking program failed its independent checks again and again. In the end, only its figures were used, never its verdict | [architect.md](architect.md) 394, 460, 488 | [Q08-1](#q08-1) |
| `architect` had given wrong figures before a decision. The lead engineer kept the limit, but made a miss of it a warning, next to hard bounds | [architect.md](architect.md) 860 | [Q08-R1](#q08-r1) |
| The first three runs on native Linux failed. No fault of the service was found, but several tests had assumed a fast machine | [architect.md](architect.md) 783, 861, 919, 921, [evidence](../docs/evidence/q13-failure-checks/ci/README.md) | [T021](#tickets) |
| A service that had been replaced still saved something, because it took an old answer as proof. The cause was a request of `architect` | [architect.md](architect.md) 986 to 987, 1015, 1036 | [T018](#tickets) |
| The test for crash loops accepted false histories. After several rounds, it demands one complete picture | [architect.md](architect.md) 926, 971, 973, 1043 | [T017](#tickets) |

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
- **Recorded in:** [DESIGN.md, Execution guarantee](../DESIGN.md#execution-guarantee-q02), [DESIGN.md, Crash loops (before 2026-12-25: Requirements for later decisions)](../DESIGN.md#crash-loops-q08), [ADR 0001](../docs/adr/0001-at-least-once-execution.md), [GLOSSARY.md](../GLOSSARY.md).

## Q03

**Missed and overlapping work.** Decision ID: Q03. Approved version: v6. Status: approved.

The same messages carry the revision of the Q08 criterion. It has its own decision ID, Q02-R1, and its own commit.

| Prompt or message | Log entry | Outcome |
|---|---|---|
| Q02 commit receipt | [architect.md](architect.md) 65 | Administrative |
| Architect's initial position, written before the reviewers were asked | [architect.md](architect.md) 66 | Input to v1 |
| Q03-architect-01, neutral question | [architect.md](architect.md) 67, [architect-review.md](architect-review.md) 23 | Answered by Q03-architect-review-01 |
| Q03-architect-02, neutral question | [architect.md](architect.md) 68, [architect-audit.md](architect-audit.md) 21 | Answered by Q03-architect-audit-01 |
| First preferences of both reviewers | [architect.md](architect.md) 69, 70, [architect-review.md](architect-review.md) 24, [architect-audit.md](architect-audit.md) 22 | Input to v1 |
| Q03-architect-03, review of v1 | [architect.md](architect.md) 71, [architect-review.md](architect-review.md) 25 | Q03-architect-review-02: approve with changes |
| Q03-architect-04, review of v1 | [architect.md](architect.md) 72, [architect-audit.md](architect-audit.md) 23 | Q03-architect-audit-02: approve with changes |
| Verdicts on v1 | [architect.md](architect.md) 73, 74, [architect-review.md](architect-review.md) 26, [architect-audit.md](architect-audit.md) 24 | Led to v2 |
| Q03-architect-05, review of v2 | [architect.md](architect.md) 75, [architect-review.md](architect-review.md) 27 | Q03-architect-review-03: approve with changes |
| Q03-architect-06, review of v2 | [architect.md](architect.md) 76, [architect-audit.md](architect-audit.md) 25 | Q03-architect-audit-03: approve |
| Verdicts on v2 | [architect.md](architect.md) 77, 78, [architect-review.md](architect-review.md) 28, [architect-audit.md](architect-audit.md) 26 | Led to v3 |
| Q03-architect-07, check of v3 | [architect.md](architect.md) 79, [architect-review.md](architect-review.md) 29 | Q03-architect-review-04: approve |
| Verdict on v3 | [architect.md](architect.md) 80, [architect-review.md](architect-review.md) 30 | No open objection |
| Proposal v3, full text | [architect.md](architect.md) 81 | Approved in principle |
| Question on v3 | [architect.md](architect.md) 82 | Answered in entry 83 |
| Lead engineer's reply to v3 | [architect.md](architect.md) 83 | Rule approved in principle; three changes, one of them became Q02-R1 |
| Q03-architect-08, review of v4 | [architect.md](architect.md) 84, [architect-review.md](architect-review.md) 31 | Q03-architect-review-05: approve with changes; rejects the revised Q08 criterion |
| Q03-architect-09, review of v4 | [architect.md](architect.md) 85, [architect-audit.md](architect-audit.md) 27 | Q03-architect-audit-04: approve with changes |
| Verdicts on v4 | [architect.md](architect.md) 86, 87, [architect-review.md](architect-review.md) 32, [architect-audit.md](architect-audit.md) 28 | Led to v5 |
| Q03-architect-10, review of v5 | [architect.md](architect.md) 88, [architect-review.md](architect-review.md) 33 | Q03-architect-review-06: approve with changes |
| Q03-architect-11, review of v5 | [architect.md](architect.md) 89, [architect-audit.md](architect-audit.md) 29 | Q03-architect-audit-05: approve |
| Verdicts on v5 | [architect.md](architect.md) 90, 91, [architect-review.md](architect-review.md) 34, [architect-audit.md](architect-audit.md) 30 | Led to v6 |
| Q03-architect-12, check of v6 | [architect.md](architect.md) 92, [architect-review.md](architect-review.md) 35 | Q03-architect-review-07: approve |
| Verdict on v6 | [architect.md](architect.md) 93, [architect-review.md](architect-review.md) 36 | No open objection |
| Proposal v6, full text, with Q02-R1 v3 | [architect.md](architect.md) 94 | Approved |
| Question on v6 | [architect.md](architect.md) 95 | Answered in entry 96 |
| Lead engineer's decision | [architect.md](architect.md) 96 | Approved, with notes on skip reasons, the Q08 criterion and extra attempts |
| Automatic context summary | [architect.md](architect.md) 97 | Logged late, text omitted |
| Draft over the word limit, and its correction | [architect.md](architect.md) 98, 99 | Never sent |
| Report: one recorded result was wrong | [architect.md](architect.md) 100 | Answered in entry 101. Concerns Q02-R1 only |
| Lead engineer's reply | [architect.md](architect.md) 101 | Correction approved; additions for Q02-R1; both decisions to be recorded |

- **Decision:** a schedule runs one occurrence at a time and, when free, the latest due time that has passed. Older ones are skipped visibly. Promise 1 covers accepted occurrences only. Skips are recorded as one entry per gap. No settings per schedule.
- **The lead engineer's reasons:** the policy avoids an unbounded backlog after downtime while preserving responsibility for accepted occurrences. The long-outage experiment is a convincing justification for one entry per gap.
- **Note recorded with the approval:** the history separates the circumstances of a delay from the rule that caused a skip, and claims no cause the service cannot establish. No infrastructure is added just to reconstruct the downtime. No further review round was needed for this.
- **Changed from v3 to v6 at the lead engineer's request:** the point at which the service takes responsibility, with an example; Q02-R1; and the comparison of skip records.
- **Reviews beyond the one round requested:** `architect-review` rejected the first version of the Q08 criterion, so v5 and v6 were checked again.
- **Disagreement, resolved in the reviews:** `architect-audit` first preferred to skip while busy, and to count skips in the metrics only.
- **Evidence:** [which due times run](../docs/evidence/q03-missed-work/README.md), [recording skips](../docs/evidence/q03-skip-records/README.md).
- **Recorded in:** [DESIGN.md, Missed and overlapping work](../DESIGN.md#missed-and-overlapping-work-q03), promise 1 in [DESIGN.md, Execution guarantee](../DESIGN.md#execution-guarantee-q02), [ADR 0002](../docs/adr/0002-latest-due-time-only.md), [GLOSSARY.md](../GLOSSARY.md).

## Q02-R1

**Revised, provisional acceptance criterion for Q08.** Decision ID: Q02-R1. Reopens part of [Q02](#q02), commit `8705d3ed1a2804b305fe48c5b0c819e06890abf2`. Approved version: v3, with corrections. Status: approved, provisional until Q08.

It was discussed together with Q03, so its messages are in the table of [Q03](#q03). The ones that matter here:

| Prompt or message | Log entry | Outcome |
|---|---|---|
| Lead engineer asks for the revision | [architect.md](architect.md) 83 | Q02-R1 v1, in proposal v4 |
| Reviews of Q02-R1 v1 | [architect.md](architect.md) 86, 87 | `architect-review` rejects it: a timeline with 4 of 20 due times passed. `architect-audit`: approve with changes |
| Reviews of Q02-R1 v2, in proposal v5 | [architect.md](architect.md) 90, 91 | Both accept the criterion. `architect-review` asks for changes to the evidence |
| Check of Q02-R1 v3, in proposal v6 | [architect.md](architect.md) 93 | `architect-review`: approve |
| Question and approval | [architect.md](architect.md) 95, 96 | Approved as provisional, with requirements for Q08. Stop if a recorded result changes |
| Report of a wrong result | [architect.md](architect.md) 100 | "At 20 s the queue fails" held in 6 of 10 runs only |
| Lead engineer's reply | [architect.md](architect.md) 101 | Correction approved, with three additions |
| Q03 commit receipt | [architect.md](architect.md) 102 | Administrative |

- **Decision:** healthy schedules must keep saving results within provisional bounds, instead of completing every due time. The choice of protection stays open for Q08.
- **The lead engineer's reason:** skipping older due times is expected for a delayed schedule, so requiring all six could force behavior that was explicitly rejected.
- **Original decision:** unchanged in the history and quoted in DESIGN.md. Its evidence stays in [recovery rules](../docs/evidence/q02-recovery-limits/README.md).
- **Corrected before recording:** the outcome at 20 s varied between runs, with an unknown cause. The queue passed 4 of 10 and isolation 7 of 10. Both passed all 10 at 25 s, with 3 s of margin in the slowest case.
- **Not reviewed or reproduced:** the correction, the recalculation over ten runs and the two newest runs are by `architect` alone. The lead engineer asked for no further review round, and requires an independent reproduction in Q08.
- **Disagreement, decided by the lead engineer:** `architect-audit` wanted a limit or a justification for extra attempts of healthy schedules. There is no hard limit for now. Q08 reports them, and fewer decide between comparable candidates.
- **Evidence:** [healthy schedules next to a crashing command](../docs/evidence/q03-late-recovery/README.md).
- **Recorded in:** [DESIGN.md, Crash loops (before 2026-12-25: Requirements for later decisions)](../DESIGN.md#crash-loops-q08).

## Q04

**Retries and backoff after a failed command.** Decision ID: Q04. Approved version: v7, which consists of v4 and two changes. Status: approved.

The same messages carry the correction to Q02. It has its own decision ID, Q02-R2, and its own commit.

| Prompt or message | Log entry | Outcome |
|---|---|---|
| Q02-R1 commit receipt | [architect.md](architect.md) 103 | Administrative |
| Architect's initial position, written before the reviewers were asked | [architect.md](architect.md) 104 | Input to v1 |
| Q04-architect-01, neutral question | [architect.md](architect.md) 105, [architect-review.md](architect-review.md) 37 | Answered by Q04-architect-review-01 |
| Q04-architect-02, neutral question | [architect.md](architect.md) 106, [architect-audit.md](architect-audit.md) 31 | Answered by Q04-architect-audit-01 |
| First preferences of both reviewers | [architect.md](architect.md) 107, 108, [architect-review.md](architect-review.md) 38, [architect-audit.md](architect-audit.md) 32 | Input to v1 |
| Q04-architect-03, review of v1 | [architect.md](architect.md) 109, [architect-review.md](architect-review.md) 39 | Q04-architect-review-02: approve with changes |
| Q04-architect-04, review of v1 | [architect.md](architect.md) 110, [architect-audit.md](architect-audit.md) 33 | Q04-architect-audit-02: approve with changes |
| Verdicts on v1 | [architect.md](architect.md) 111, 112, [architect-review.md](architect-review.md) 40, [architect-audit.md](architect-audit.md) 34 | Led to v2 |
| Q04-architect-05, review of v2 | [architect.md](architect.md) 113, [architect-review.md](architect-review.md) 41 | Q04-architect-review-03: approve with changes |
| Q04-architect-06, review of v2 | [architect.md](architect.md) 114, [architect-audit.md](architect-audit.md) 35 | Q04-architect-audit-03: approve |
| Verdicts on v2 | [architect.md](architect.md) 115, 116, [architect-review.md](architect-review.md) 42, [architect-audit.md](architect-audit.md) 36 | Led to v3 |
| Q04-architect-07, review of v3 | [architect.md](architect.md) 117, [architect-review.md](architect-review.md) 43 | Q04-architect-review-04: approve with changes |
| Q04-architect-08, review of v3 | [architect.md](architect.md) 118, [architect-audit.md](architect-audit.md) 37 | Q04-architect-audit-04: approve |
| Verdicts on v3 | [architect.md](architect.md) 119, 120, [architect-review.md](architect-review.md) 44, [architect-audit.md](architect-audit.md) 38 | Led to v4 |
| Proposal v4, full text | [architect.md](architect.md) 121 | Approved in direction |
| Question on v4 | [architect.md](architect.md) 122 | Answered in entry 123 |
| Lead engineer's reply to v4 | [architect.md](architect.md) 123 | Approves the rule and Q02-R2; five points to verify. One exposed a missing rule |
| Q04-architect-09, review of v5, changes to v4 only | [architect.md](architect.md) 124, [architect-review.md](architect-review.md) 45 | Q04-architect-review-05: approve with changes |
| Q04-architect-10, review of v5, changes to v4 only | [architect.md](architect.md) 125, [architect-audit.md](architect-audit.md) 39 | Q04-architect-audit-05: approve with changes |
| Verdicts on v5, changes to v4 only | [architect.md](architect.md) 126, 127, [architect-review.md](architect-review.md) 46, [architect-audit.md](architect-audit.md) 40 | Led to v6 |
| Q04-architect-11, review of v6 | [architect.md](architect.md) 128, [architect-review.md](architect-review.md) 47 | Q04-architect-review-06: approve with changes |
| Q04-architect-12, review of v6 | [architect.md](architect.md) 129, [architect-audit.md](architect-audit.md) 41 | Q04-architect-audit-06: approve |
| Verdicts on v6 | [architect.md](architect.md) 130, 131, [architect-review.md](architect-review.md) 48, [architect-audit.md](architect-audit.md) 42 | Led to v7 |
| Q04-architect-13, review of v7, full text | [architect.md](architect.md) 132, [architect-review.md](architect-review.md) 49 | Q04-architect-review-07: approve |
| Q04-architect-14, review of v7, full text | [architect.md](architect.md) 133, [architect-audit.md](architect-audit.md) 43 | Q04-architect-audit-07: approve, but the experiment ended with exit 1 |
| Verdicts on v7, full text | [architect.md](architect.md) 134, 135, [architect-review.md](architect-review.md) 50, [architect-audit.md](architect-audit.md) 44 | No open objection. The test was corrected |
| Q04-architect-15, repeat the experiment | [architect.md](architect.md) 136, [architect-audit.md](architect-audit.md) 45 | Q04-architect-audit-08: two runs, no difference |
| Result of the repetition | [architect.md](architect.md) 137, [architect-audit.md](architect-audit.md) 46 | Reproduced |
| Question on v7 | [architect.md](architect.md) 138 | Answered in entry 139 |
| Lead engineer's decision | [architect.md](architect.md) 139 | Approved, with five notes |
| Automatic context summary | [architect.md](architect.md) 140 | Logged late, text omitted |
| Check of the five notes | [architect.md](architect.md) 141 | No gap in the approved behavior |

- **Decision:** 0 to 5 retries per schedule, off by default, waits of 10 s that double. The schedule stays busy while a retry waits. Nothing is decided while a COMMIT is in doubt. Skip records name a pending retry.
- **The lead engineer's reasons:** a number adds little complexity over a switch and lets callers choose. A newer due time must not silently cancel a requested retry. An uncertain outcome must not authorize another execution, while unrelated schedules carry on. The retry information makes the history more useful without changing the one-entry rule.
- **Accepted by the lead engineer:** skipped due times of frequent schedules, the cost of the lock, and the single-instance assumption.
- **Changed from v4 to v7:** the rule for a COMMIT in doubt is new, and skip records name the pending retry. Both came from the points to verify with v4, and went to both reviewers and back to the lead engineer.
- **Notes with the final approval, checked before recording:**
  1. Saving a known result again is idempotent. The existing case "the service stays alive, COMMIT succeeds late" covers it. A broken version that counts a failure twice was added, and is caught.
  2. Nothing is sent before the lock is confirmed, and no transaction or lock is held while a command runs. A case with a command longer than the server's limit was added, with a broken version that is caught.
  3. The failed runs, the changes to the test and the reproductions are kept in the evidence. The slow start of containers is marked as a hypothesis, and the 5 s limit as a parameter of the experiment.
  4. and 5. Carried to Q05 and Q08.
- **Not reviewed or reproduced:** the cases added for notes 1 and 2 were run by `architect` only. The lead engineer asked for no further review round.
- **Disagreement, decided by the lead engineer:** `architect-review` preferred a switch with always 2 retries.
- **Position changed in the reviews:** `architect` first preferred that a newer due time ends the wait.
- **Evidence:** [retries](../docs/evidence/q04-retries/README.md), [COMMIT in doubt](../docs/evidence/q04-commit-in-doubt/README.md).
- **Recorded in:** [DESIGN.md, Retries and backoff](../DESIGN.md#retries-and-backoff-q04), [API details](../docs/api.md#retries), [ADR 0003](../docs/adr/0003-schedule-stays-busy-while-a-retry-waits.md), [ADR 0004](../docs/adr/0004-lock-the-schedule-first.md), [GLOSSARY.md](../GLOSSARY.md).

## Q02-R2

**An occurrence can end as "unknown".** Decision ID: Q02-R2. Reopens part of [Q02](#q02), commit `8705d3ed1a2804b305fe48c5b0c819e06890abf2`. Approved version: as in Q04 v4, unchanged in v7. Status: approved.

It was discussed together with Q04, so its messages are in the table of [Q04](#q04). The ones that matter here:

| Prompt or message | Log entry | Outcome |
|---|---|---|
| `architect-review` finds the gap in Q04 v2 | [architect.md](architect.md) 115 | "Not started" claims something nobody can know. Led to v3 |
| Check of the correction in v3 | [architect.md](architect.md) 119, 120 | Both: it changes the name, not the promise |
| Question and approval | [architect.md](architect.md) 122, 123 | Approved, to be recorded as Q02-R2 |
| Final approval | [architect.md](architect.md) 139 | Approved together with Q04 v7 |
| Q04 commit receipt | [architect.md](architect.md) 142 | Administrative |

- **Decision:** if an attempt was interrupted and a later one can never be launched, the occurrence ends as "unknown", unless an earlier failure was saved. "Not started" is kept for occurrences that executed nothing.
- **Why:** the interrupted attempt may already have executed. The lead engineer approved the correction and asked for this explanation to be recorded. No separate reason was given.
- **Previous decision:** Q02 called every permanent launch failure "not started". Its commit and its log entries are unchanged, and DESIGN.md says what changed.
- **Effect on the guarantee:** none. The exception in promise 1 stays the same.
- **Evidence:** the situation "interrupted, and the recovery cannot be launched" in [retries](../docs/evidence/q04-retries/README.md), with a broken version that is caught. Reproduced by `architect-audit`.
- **Recorded in:** [DESIGN.md, Execution guarantee](../DESIGN.md#execution-guarantee-q02), [ADR 0001](../docs/adr/0001-at-least-once-execution.md), [GLOSSARY.md](../GLOSSARY.md).

## Q05

**Pause, resume and delete, including work in flight.** Decision ID: Q05. Approved version: v3. Status: approved.

The same messages carry two revisions with their own decision IDs and commits: Q02-R3 (promise 1) and Q04-R1 (a saved start that was never launched).

| Prompt or message | Log entry | Outcome |
|---|---|---|
| Q02-R2 commit receipt | [architect.md](architect.md) 143 | Administrative |
| Architect's initial position, written before the reviewers were asked | [architect.md](architect.md) 144 | Input to v1 |
| Q05-architect-01, neutral question | [architect.md](architect.md) 145, [architect-review.md](architect-review.md) 51 | Answered by Q05-architect-review-01 |
| Q05-architect-02, neutral question | [architect.md](architect.md) 146, [architect-audit.md](architect-audit.md) 47 | Answered by Q05-architect-audit-01 |
| First preferences of both reviewers | [architect.md](architect.md) 147, 148, [architect-review.md](architect-review.md) 52, [architect-audit.md](architect-audit.md) 48 | Input to v1 |
| Q05-architect-03, review of v1 | [architect.md](architect.md) 149, [architect-review.md](architect-review.md) 53 | Q05-architect-review-02: approve with changes |
| Q05-architect-04, review of v1 | [architect.md](architect.md) 150, [architect-audit.md](architect-audit.md) 49 | Q05-architect-audit-02: approve with changes |
| Verdicts on v1 | [architect.md](architect.md) 151, 152, [architect-review.md](architect-review.md) 54, [architect-audit.md](architect-audit.md) 50 | Both found a launch after a confirmed deletion. Led to v2 |
| Q05-architect-05, review of v2 | [architect.md](architect.md) 153, [architect-review.md](architect-review.md) 55 | Q05-architect-review-03: approve with changes to the wording |
| Q05-architect-06, review of v2 | [architect.md](architect.md) 154, [architect-audit.md](architect-audit.md) 51 | Q05-architect-audit-03: approve |
| Verdicts on v2 | [architect.md](architect.md) 155, 156, [architect-review.md](architect-review.md) 56, [architect-audit.md](architect-audit.md) 52 | Led to v3 |
| Proposal v3, full text | [architect.md](architect.md) 157 | Approved |
| Question on v3 | [architect.md](architect.md) 158 | Answered in entry 159 |
| Lead engineer's decision | [architect.md](architect.md) 159 | Approved, with seven points to check |
| Check of the seven points | [architect.md](architect.md) 160 | No missing rule, one correction to the advice for callers |

- **Decision:** a confirmed pause stops every launch and keeps the owed work. A resume continues it, then follows the original rhythm without catching up. A deletion ends the obligation and keeps the history.
- **The lead engineer's reasons:** a confirmed pause must prevent further launches, including recovery, or a problematic command could go on crashing the service. Keeping accepted work and retries preserves the caller's intent. A deletion explicitly ends the responsibility, while the history explains what happened.
- **Accepted by the lead engineer:** held work may start right after a resume, even after a long pause, and due times during a pause are skipped. Both are in the README.
- **Checked before recording:**
  1. The order of saved start, launch and confirmation is described in DESIGN.md, with the reason why a last look at the state is not enough. A broken version for this was added, and is caught.
  2. Requests at the same moment and missing resources were tested in a new experiment.
  3. v3 advised callers to read the state after a lost answer. A read can be outdated while a transaction is still running, so only a repeated request settles it. The advice was corrected. The service behaves as approved.
  4. Results that arrive after a pause or deletion are kept. Tested.
  5. The original rhythm is kept: 10:30 and not 10:36 in the example. A resume at the exact moment of a due time skips it.
  6. Pausing during a crash loop is carried to Q08.
  7. The changes to earlier decisions are recorded as Q02-R3 and Q04-R1.
- **Changes from v2 to v3:** clarifications only, so there was no further review round.
- **Not reviewed or reproduced:** the experiment for point 2 (`races.py`) was run by `architect` only.
- **Positions changed in the reviews:** `architect-audit` first preferred that a pause cancels retries, and accepted one launch after a confirmation.
- **Evidence:** [pause, resume and delete](../docs/evidence/q05-pause-delete/README.md).
- **Recorded in:** [DESIGN.md, Pause, resume and delete](../DESIGN.md#pause-resume-and-delete-q05), [API details](../docs/api.md#pause-resume-and-delete), [ADR 0005](../docs/adr/0005-pause-holds-owed-work-delete-ends-it.md), [GLOSSARY.md](../GLOSSARY.md).

## Q02-R3

**A pause suspends promise 1, a deletion ends it.** Decision ID: Q02-R3. Reopens part of [Q02](#q02), commit `8705d3ed1a2804b305fe48c5b0c819e06890abf2`. Approved version: as in Q05 v3. Status: approved.

It was discussed together with Q05, so its messages are in the table of [Q05](#q05). The ones that matter here:

| Prompt or message | Log entry | Outcome |
|---|---|---|
| Both reviewers name the effect on promise 1 | [architect.md](architect.md) 147, 148 | A pause adds a condition, a deletion a new exception that needs approval |
| Question, naming the change as a weakening | [architect.md](architect.md) 158 | Answered in entry 159 |
| Lead engineer's decision | [architect.md](architect.md) 159 | Approved, to be recorded as Q02-R3 |
| Q05 commit receipt | [architect.md](architect.md) 161 | Administrative |

- **Decision:** an accepted occurrence stays owed during a pause, but nothing starts until the resume. A deletion ends the obligation. Both weaken promise 1, with explicit approval.
- **The lead engineer's reasons:** a confirmed pause must prevent recovery too, or a problematic command could go on crashing the service. A deletion explicitly ends the responsibility.
- **Previous decision:** promise 1 had one exception, a permanent launch failure. Its commit and log entries are unchanged, and DESIGN.md says what changed. Q02-R2 stays in force.
- **Evidence:** [pause, resume and delete](../docs/evidence/q05-pause-delete/README.md), in particular the command that crashes the service.
- **Recorded in:** [DESIGN.md, Execution guarantee](../DESIGN.md#execution-guarantee-q02), [ADR 0001](../docs/adr/0001-at-least-once-execution.md).

## Q04-R1

**A saved start is launched only if the schedule is still active.** Decision ID: Q04-R1. Reopens part of [Q04](#q04), commit `2bd0c98939c4a1e00de58a56c01832fdfd3a174a`. Approved version: as in Q05 v3. Status: approved.

It was discussed together with Q05, so its messages are in the table of [Q05](#q05). The ones that matter here:

| Prompt or message | Log entry | Outcome |
|---|---|---|
| Both reviewers find the sequence in Q05 v1 | [architect.md](architect.md) 151, 152 | A command could start after a confirmed deletion. Led to v2 |
| Check of the correction in v2 | [architect.md](architect.md) 155, 156 | Neither finds a remaining sequence |
| Question and approval | [architect.md](architect.md) 158, 159 | Approved, to be recorded as Q04-R1 |
| Check of the order of start, launch and confirmation | [architect.md](architect.md) 160 | A last look at the state before the launch is not enough |
| Q02-R3 commit receipt | [architect.md](architect.md) 162 | Administrative |

- **Decision:** a start that was saved but never launched is held back during a pause, and never launched after a deletion. Otherwise it is launched once, as before.
- **The lead engineer's reason:** once a pause or deletion is confirmed, the command must not start.
- **Previous decision:** Q04 launched such a start in any case. Its commit and log entries are unchanged, and DESIGN.md says what changed.
- **Evidence:** the cases "start saved, reply lost" in [pause, resume and delete](../docs/evidence/q05-pause-delete/README.md), with a broken version for each that is caught. Reproduced by `architect-audit`.
- **Recorded in:** [DESIGN.md, When a COMMIT is in doubt](../docs/decisions/q04-retries.md#when-a-commit-is-in-doubt), [ADR 0004](../docs/adr/0004-lock-the-schedule-first.md).

## Q06

**Build or reuse the scheduling engine.** Decision ID: Q06. Approved version: v3, with the corrections shown in entry 193. Status: approved.

| Prompt or message | Log entry | Outcome |
|---|---|---|
| Q04-R1 commit receipt | [architect.md](architect.md) 163 | Administrative |
| Architect's initial position, written before the reviewers were asked | [architect.md](architect.md) 164 | Input to v1 |
| Q06-architect-01, neutral question | [architect.md](architect.md) 165, [architect-review.md](architect-review.md) 57 | Answered by Q06-architect-review-01 |
| Q06-architect-02, neutral question | [architect.md](architect.md) 166, [architect-audit.md](architect-audit.md) 53 | Answered by Q06-architect-audit-01 |
| First preferences of both reviewers | [architect.md](architect.md) 167, 168, [architect-review.md](architect-review.md) 58, [architect-audit.md](architect-audit.md) 54 | Input to v1 |
| Plan of the comparison, logged before the first run | [architect.md](architect.md) 169 | Scenarios and proof fixed |
| Q06-architect-03 and 04, review of v1 | [architect.md](architect.md) 170, 171, [architect-review.md](architect-review.md) 59, [architect-audit.md](architect-audit.md) 55 | Both: approve with changes |
| Verdicts on v1 | [architect.md](architect.md) 172, 173, [architect-review.md](architect-review.md) 60, [architect-audit.md](architect-audit.md) 56 | Led to v2 |
| Q06-architect-05 and 06, review of v2 | [architect.md](architect.md) 174, 175, [architect-review.md](architect-review.md) 61, [architect-audit.md](architect-audit.md) 57 | Review: approve with changes. Audit: approve |
| Verdicts on v2 | [architect.md](architect.md) 176, 177, [architect-review.md](architect-review.md) 62, [architect-audit.md](architect-audit.md) 58 | Led to v3 |
| Proposal v3, full text | [architect.md](architect.md) 178 | Approved |
| Question on v3 | [architect.md](architect.md) 179, 180, 181 | 179 was too long and not sent. Answered in entry 182 |
| Lead engineer's conditional approval | [architect.md](architect.md) 182 | Seven points before recording |
| Q06-architect-07 and 08, focused review of the final comparison | [architect.md](architect.md) 183, 184, [architect-review.md](architect-review.md) 63, [architect-audit.md](architect-audit.md) 59 | Review: five material findings. Audit: approve |
| Replies | [architect.md](architect.md) 185, 186, [architect-review.md](architect-review.md) 64, [architect-audit.md](architect-audit.md) 60 | Three mistakes in our adapters reproduced and corrected |
| Q06-architect-09 and 10, check of the corrections | [architect.md](architect.md) 187, 188, [architect-review.md](architect-review.md) 65, [architect-audit.md](architect-audit.md) 61 | No material finding left |
| Replies | [architect.md](architect.md) 189, 190, [architect-review.md](architect-review.md) 66, [architect-audit.md](architect-audit.md) 62 | Three checks made stricter |
| Automatic context summaries | [architect.md](architect.md) 191, 192, 194 | Logged late, text omitted |
| Findings brought back to the lead engineer | [architect.md](architect.md) 193 | Answered in entry 195 |
| Lead engineer's confirmation | [architect.md](architect.md) 195 | Approved, with seven points before recording |
| Q06-architect-11, final verification | [architect.md](architect.md) 196, [architect-audit.md](architect-audit.md) 63 | Answered by Q06-architect-audit-06 |
| Q06-architect-audit-06 | [architect.md](architect.md) 197, [architect-audit.md](architect-audit.md) 64 | No material difference. Two statements about Temporal corrected |

- **Decision:** a small scheduler of our own on PostgreSQL, with a library for cron and without a separate engine.
- **The lead engineer's reasons:** one instance, simple operation, ownership of the scheduling state, and the amount of behavior that is specific to this application either way. Temporal is a credible alternative. The responsibility for correct recovery is accepted.
- **What the experiments say:** they do not name a winner. Four candidates pass the same twelve scenarios. None protects healthy schedules from a crash loop.
- **Checked before recording:**
  1. The held-back COMMIT applies to Temporal. Only our development setup could not produce it. With PostgreSQL under Temporal it was tested for a result, and stays untested for a start.
  2. The three mistakes of the adapters were planted in our own engine, and the checks catch them. A wrong planned time is told apart from a late retry.
  3. The crash loop is carried to Q08 and Q13 as an unsolved problem.
  4. CPU was measured again, with a baseline. Finding due work is the new question Q15.
  5. The conditions for reopening are in DESIGN.md, and the running list is [below](#cumulative-complexity).
  6. `architect-audit` reproduced the final code. Two of all verdicts differed, both with Temporal and neither relevant for the decision: the check for the repeated command missed its broken version once, and a frozen server stood still for 12.5 s. The evidence says so, and the code was not changed.
  7. The cron library is left to Q09.
- **Corrections of earlier statements:** "DBOS fails one scenario", "the COMMIT in doubt cannot be tested with Temporal", and the cost measured with another Temporal configuration than the scenarios.
- **Evidence:** [existing engines and our own under the same failures](../docs/evidence/q06-engines/README.md).
- **Recorded in:** [DESIGN.md, Build or reuse the engine](../DESIGN.md#build-or-reuse-the-engine-q06), [ADR 0006](../docs/adr/0006-small-engine-on-postgresql.md).

## Q07

**Command execution, timeouts and surviving child processes.** Decision ID: Q07. Approved version: v8, with the confirmations of entry 241. Status: approved.

The same messages carry a revision with its own decision ID and commit: [Q03-R2](#q03-r2) (a due time is accepted before there is an attempt).

| Prompt or message | Log entry | Outcome |
|---|---|---|
| Q06 commit receipt | [architect.md](architect.md) 198 | Administrative |
| Architect's initial position, written before the reviewers were asked | [architect.md](architect.md) 199 | Input to v1 |
| Q07-architect-01 and 02, neutral question | [architect.md](architect.md) 200, 201, [architect-review.md](architect-review.md) 67, [architect-audit.md](architect-audit.md) 65 | Answered |
| First preferences of both reviewers | [architect.md](architect.md) 202, 203, [architect-review.md](architect-review.md) 68, [architect-audit.md](architect-audit.md) 66 | Input to v1 |
| Q07-architect-03 and 04, review of v1 | [architect.md](architect.md) 204, 205, [architect-review.md](architect-review.md) 69, [architect-audit.md](architect-audit.md) 67 | Both: approve with changes |
| Automatic context summary | [architect.md](architect.md) 206 | Text omitted |
| Verdicts on v1 | [architect.md](architect.md) 207, 208, [architect-review.md](architect-review.md) 70, [architect-audit.md](architect-audit.md) 68 | Led to v2 |
| Q07-architect-05 and 06, review of v2 | [architect.md](architect.md) 209, 210, [architect-review.md](architect-review.md) 71, [architect-audit.md](architect-audit.md) 69 | Review: approve with changes. Audit: approve |
| Verdicts on v2 | [architect.md](architect.md) 211, 212, [architect-review.md](architect-review.md) 72, [architect-audit.md](architect-audit.md) 70 | Led to v3 |
| Q07-architect-07 and 08, review of v3 | [architect.md](architect.md) 213, 214, [architect-review.md](architect-review.md) 73, [architect-audit.md](architect-audit.md) 71 | Review: approve with changes. Audit: approve |
| Verdicts on v3 | [architect.md](architect.md) 215, 216, [architect-review.md](architect-review.md) 74, [architect-audit.md](architect-audit.md) 72 | Led to v4 |
| Q07-architect-09 and 10, review of v4 | [architect.md](architect.md) 217, 218, [architect-review.md](architect-review.md) 75, [architect-audit.md](architect-audit.md) 73 | Both: approve |
| Verdicts on v4 | [architect.md](architect.md) 219, 220, [architect-review.md](architect-review.md) 76, [architect-audit.md](architect-audit.md) 74 | No material finding |
| Question on v4 | [architect.md](architect.md) 221, 222, 223 | The first two were too long and not sent. Answered in entry 224 |
| Lead engineer's reply to v4 | [architect.md](architect.md) 224 | **Not approved.** Direction supported, eight points for v5 |
| Q07-architect-11 and 12, review of v5 | [architect.md](architect.md) 225, 226, [architect-review.md](architect-review.md) 77, [architect-audit.md](architect-audit.md) 75 | Both: approve with changes |
| Verdicts on v5 | [architect.md](architect.md) 227, 228, [architect-review.md](architect-review.md) 78, [architect-audit.md](architect-audit.md) 76 | Led to v6 |
| Automatic context summary | [architect.md](architect.md) 229 | Text omitted |
| Question on v6 | [architect.md](architect.md) 230 | Answered in entry 231 |
| Lead engineer's reply to v6 | [architect.md](architect.md) 231 | **Not approved for recording.** Direction and defaults accepted in principle, a third alternative to Q03-R1 asked for |
| Q07-architect-13 and 14, review of v7 | [architect.md](architect.md) 232, 233, [architect-review.md](architect-review.md) 79, [architect-audit.md](architect-audit.md) 77 | Both: approve with changes, both choose Q03-R2 |
| Verdicts on v7 | [architect.md](architect.md) 234, 235, [architect-review.md](architect-review.md) 80, [architect-audit.md](architect-audit.md) 78 | Led to v8 |
| Q07-architect-15 and 16, confirmation of v8 | [architect.md](architect.md) 236, 237, [architect-review.md](architect-review.md) 81, [architect-audit.md](architect-audit.md) 79 | Review: approve with changes. Audit: approve |
| Verdicts on v8 | [architect.md](architect.md) 238, 239, [architect-review.md](architect-review.md) 82, [architect-audit.md](architect-audit.md) 80 | One disagreement left, for the lead engineer |
| Question on v8 | [architect.md](architect.md) 240 | Answered in entry 241 |
| Lead engineer's decision | [architect.md](architect.md) 241 | **Approved,** with confirmations before recording |
| Automatic context summary, and a correction of its time | [architect.md](architect.md) 242, 243 | Text omitted |
| Q07-architect-17 and 18, final verification of wording and behavior | [architect.md](architect.md) 244, 245, [architect-review.md](architect-review.md) 83, [architect-audit.md](architect-audit.md) 81 | Answered |
| Replies | [architect.md](architect.md) 246, 247, [architect-review.md](architect-review.md) 84, [architect-audit.md](architect-audit.md) 82 | No problem with the decisions. Review: two material mistakes in the prototype and its checks. Audit: confirmed, all five experiments reproduced |
| Q07-architect-19 and 20, check of the corrections | [architect.md](architect.md) 248, 249, [architect-review.md](architect-review.md) 85, [architect-audit.md](architect-audit.md) 83 | Answered |
| Replies | [architect.md](architect.md) 250, 251, [architect-review.md](architect-review.md) 86, [architect-audit.md](architect-audit.md) 84 | Both: confirmed. Audit reproduced the final state |

- **Decision:** each schedule runs its commands as its own user number, and a place is free only after a confirmed clean-up. 1 hour per attempt, killed at once. 8 places, longest waiting first. 512 processes and threads for each schedule. Commands receive their original due time.
- **The lead engineer's reasons:** a recovery after half a second instead of ten does not justify starving six healthy schedules in a crash loop. Commands must be able to judge late work and process the right period. The numbers are accepted as engineering judgments.
- **Confirmed before recording:**
  1. Acceptance while the own clean-up is blocked, with the hourly example, a kill, a pause and a deletion: [evidence](../docs/evidence/q07-places/README.md#accepted-while-the-clean-up-is-blocked-the-example-of-the-lead-engineer-checkspy).
  2. The original due time reaches every attempt. Checked from outside in every case.
  3. When waiting begins, what is eligible, and what progress depends on: [Places](../docs/decisions/q07-running-commands.md#places).
  4. The limits together, the range of the user numbers, collisions and exhaustion: [Rights and limits](../docs/decisions/q07-running-commands.md#rights-and-limits). The range changed from 10000 to 59999 (v6) to 30000 to 59998, to stay away from normal users.
  5. Q06: what stays ours with any engine is recorded in [When we would decide again](../docs/decisions/q06-engine.md#when-we-would-decide-again).
  6. Native Linux is carried to Q13, blocked places to Q11, the result of the crash loop to Q08.
- **Corrected in the final verification:** a retry that finds no resources was shown as a first attempt, an interrupted attempt was shown as running until it got a place, and the check of a deletion during the clean-up was too lenient.
- **Positions of the reviewers:** `architect-review` preferred 4 places, `architect-audit` 8.
- **Withdrawn on the way:** cgroups as an additional protection, a pool of numbers, a process prepared for the clean-up, 6 hours as the default.
- **Evidence:** [cleaning up](../docs/evidence/q07-commands/README.md), [boundaries](../docs/evidence/q07-boundaries/README.md) with [v6](../docs/evidence/q07-boundaries/proposal-v6.md), [places, limits and causes](../docs/evidence/q07-places/README.md) with [v8](../docs/evidence/q07-places/proposal-v8.md).
- **Recorded in:** [DESIGN.md, Running commands](../DESIGN.md#running-commands-q07), [ADR 0007](../docs/adr/0007-one-user-number-per-schedule.md), [API details](../docs/api.md#what-a-command-can-rely-on), [GLOSSARY.md](../GLOSSARY.md).

## Q03-R2

**A due time is accepted before there is an attempt.** Decision ID: Q03-R2. Reopens part of [Q03](#q03), commit `bd1a18ec893d0e47572ec2235d666b9dd03e946f`. Approved version: as in Q07 v8, with the confirmations of entry 241. Status: approved.

It was discussed together with Q07, so its messages are in the table of [Q07](#q07). The ones that matter here:

| Prompt or message | Log entry | Outcome |
|---|---|---|
| Q03-R1 proposed: accept only with a place | [architect.md](architect.md) 223, 230 | Not approved, twice |
| Lead engineer asks for a third alternative | [architect.md](architect.md) 231 | Led to Q03-R2 in v7 |
| Both reviewers choose Q03-R2 | [architect.md](architect.md) 234, 235 | Q03-R1 withdrawn |
| Disagreement about a blocked clean-up | [architect.md](architect.md) 235, 238, 239, 240 | Presented to the lead engineer |
| Lead engineer's decision | [architect.md](architect.md) 241 | Approved. A schedule also accepts while the clean-up of its last, finished run is blocked |
| Final verification | [architect.md](architect.md) 244 to 251 | Both confirm. No sequence found that loses a due time, repeats it, starts it too early or changes its key |
| Q07 commit receipt | [architect.md](architect.md) 252 | Administrative |

- **Decision:** the acceptance saves the occurrence, and an attempt is saved only directly before its launch. "At once" in Q02, Q04 and Q05 means eligible at once.
- **The lead engineer's reasons:** the comparison shows that the original acceptance guarantee stays, that false interruptions disappear, and that no further saved state is needed. That a command cannot start right now should not by itself keep the scheduler from taking responsibility.
- **Accepted by the lead engineer:** under overload, accepted work can run much later than its due time.
- **Rejected, Q03-R1:** its commands started with a newer due time (longest age 3.0 s instead of 13.1 s), but waited as long (10.5 s). A due time that waited could be lost in a crash or a pause.
- **Concern of `architect-audit`:** after a long block, a command runs for a due time that is hours old. *Mitigation:* every command receives its original due time and can decide. There is no expiry in the service, and none was approved.
- **Previous decision:** Q03 saved the first attempt with the acceptance. Its commit and log entries are unchanged, and DESIGN.md marks what changed.
- **Added since the comparison:** the moment of the acceptance is saved, only to show it in the history.
- **Evidence:** [who is accepted when](../docs/evidence/q07-places/README.md#when-is-a-due-time-accepted-and-who-gets-the-next-place-allocationpy), [the hourly example](../docs/evidence/q07-places/README.md#accepted-while-the-clean-up-is-blocked-the-example-of-the-lead-engineer-checkspy).
- **Recorded in:** [DESIGN.md](../docs/decisions/q03-missed-and-overlapping-work.md#accepted-but-not-started-yet-q03-r2), [ADR 0008](../docs/adr/0008-accept-before-there-is-an-attempt.md), and small changes in ADR 0001 and 0002, README and GLOSSARY.

## Q08-1

**Crash-loop protection, step 1: when is it good enough, and how is that measured?** Decision ID: Q08-1. Approved version: criterion v7.1, with the decisions of entries 321, 366, 394, 443, 460 and 488. Status: approved. The mechanism was decided later, in [Q08](#q08).

| Prompts and messages | Log entries | Outcome |
|---|---|---|
| Q07 and Q03-R2 commit receipts | [architect.md](architect.md) 252, 253 | Administrative |
| First position of `architect`, before the reviewers were asked | [architect.md](architect.md) 254 | Input to v1 |
| Q08-architect-01 to 08, versions v1 to v3 | [architect.md](architect.md) 255 to 273, [architect-review.md](architect-review.md) 87 to 94, [architect-audit.md](architect-audit.md) 85 to 92 | Led to v3 |
| Question on v3 and the reply | [architect.md](architect.md) 274, 275 | **Not approved.** Criteria before mechanisms supported, conditions for v4. Both reviewers now do original experiments (276) |
| Q08-architect-09 to 18, versions v4 to v6 | [architect.md](architect.md) 277 to 300, [architect-review.md](architect-review.md) 95 to 104, [architect-audit.md](architect-audit.md) 93 to 102 | Led to v6 |
| Question on v6 and the reply | [architect.md](architect.md) 301, 302 | **Not approved.** "Bring me v7" |
| Q08-architect-19 to 25, v7 | [architect.md](architect.md) 303 to 319, [architect-review.md](architect-review.md) 105 to 112, [architect-audit.md](architect-audit.md) 103 to 108 | Recurring crashes (F) and the limit for the culprit added |
| Question on v7 and the decision | [architect.md](architect.md) 320, 321 | **Criteria approved** with conditions |
| Q08-architect-26 to 40, first checking program, and the limit in scenario C | [architect.md](architect.md) 322 to 365, [architect-review.md](architect-review.md) 113 to 130, [architect-audit.md](architect-audit.md) 109 to 121 | Scenario C: a correct service could miss the limit. Entries 360 and 361: not sent, too long |
| Decision on scenario C | [architect.md](architect.md) 366 | **Approved:** at least 6 each, and at least four of six with 7 |
| Q08-architect-41 to 49, corrections and a different way of checking | [architect.md](architect.md) 367 to 393, [architect-review.md](architect-review.md) 131 to 140, [architect-audit.md](architect-audit.md) 122 to 130 | The first program failed its verification again. Three ways compared |
| Decision on the way of checking | [architect.md](architect.md) 394 | **Approved:** the database keeps a record |
| Q08-architect-50 to 56, second program | [architect.md](architect.md) 395 to 415, [architect-review.md](architect-review.md) 141 to 146, [architect-audit.md](architect-audit.md) 131 to 137 | 139 known cases correct, but larger than planned |
| Decision on its size, and new working rules | [architect.md](architect.md) 416 | **Option 1 accepted.** Investigation levels, parallel research |
| Q08-architect-57 and 58, independent verification | [architect.md](architect.md) 417 to 442, [architect-review.md](architect-review.md) 147 to 150 | **Do not freeze.** 15 findings. Entry 425 not sent, too long. In between: first positions on Q09, Q10 and Q12 |
| Decision on one correction round | [architect.md](architect.md) 443 | **Approved,** at most 850 lines |
| Q08-architect-59, correction | [architect.md](architect.md) 444 to 458, [architect-audit.md](architect-audit.md) 141, 142 | 976 lines. Entries 450 and 456 not sent, replaced by 452 and 458. In between: Q10 and Q11 |
| Final decision on program, verification and preservation | [architect.md](architect.md) 460 | **Approved,** at most 900 lines, one evaluation |
| Q08-architect-60 to 64, final version and evaluation | [architect.md](architect.md) 461 to 487, [architect-review.md](architect-review.md) 161 to 168, [architect-audit.md](architect-audit.md) 143 to 147 | **Failed.** 941 lines, four defects pass. Entry 484 not sent. Entry 481 is a repeated message after a technical error |
| Request for a plan, less than 24 hours left | [architect.md](architect.md) 480 | Plan with options, shown outside the repository |
| Decision on the program and on the delivery | [architect.md](architect.md) 488 | **Both approved:** figures only, and one implementation agent |
| Automatic context summaries | [architect.md](architect.md) 281, 331, 364, 411, 412, 459, 494, 495 | Text omitted |

- **Decision:** the limits of criterion v7.1 with six workloads. Five fresh runs for each workload and candidate, all must pass, and five more by someone else for the chosen one. The checking program supplies figures only.
- **The lead engineer's reasons:** in `architect.md`, entries 321, 366, 394 and 488. Scenario C: the changed limit is the only one that a correct service without protection could miss. The program: no further correction rounds, and the known defects become mandatory tests of the real service.
- **What `architect-review` contributed:** the recurring crashes (withdrew its own approval of v6), the counterexamples that sank the first program, and the final evaluation with 24 sealed cases.
- **What `architect-audit` contributed:** both programs and all their recordings, the reproduction of scenario C, and most of the bad services.
- **Where `architect` was wrong:** v1 was looser than Q02-R1 in three places. The first draft of the check in the database missed early starts. In entry 446 it told the lead engineer that the program had ignored an open connection, corrected in 452.
- **Known defects of the program,** now [mandatory checks V1 to V4](../docs/tasks/mandatory-checks.md): owed work dropped during a pause, two running attempts for one occurrence, a run recorded as "not started", interrupted work shown as running.
- **Evidence:** [overview](../docs/evidence/q08-crash-loop/README.md), [criterion](../docs/evidence/q08-crash-loop/criterion-v7.1.md), [scenario C](../docs/evidence/q08-crash-loop/c-limit/README.md), [checking](../docs/evidence/q08-crash-loop/checking/README.md), [research](../docs/evidence/q08-crash-loop/research/README.md).
- **Recorded in:** [DESIGN.md](../DESIGN.md#crash-loops-q08).

## Q08-2

**Stopping, database outage, time limits and a second instance.** Decision ID: Q08-2. Approved version: v2, with the clarifications of entry 624. Status: approved. Independent of the protection against crash loops, see [Q08](#q08).

| Prompt or message | Log entry | Outcome |
|---|---|---|
| First position of `architect` | [architect.md](architect.md) 466 | Input to v1 |
| Q08-architect-62 and the reply | [architect.md](architect.md) 465, 468, [architect-review.md](architect-review.md) 163, 164 | One way of recovering, 8 s, a file lock against a second instance |
| Version v1 | [architect.md](architect.md) 554 | |
| Q08-architect-71, review of v1 with live runs, and the reply | [architect.md](architect.md) 592, 611, [architect-audit.md](architect-audit.md) 159, 160 | Approve with corrections, all included |
| Version v2, question and decision | [architect.md](architect.md) 612, 613, 624 | **Approved,** with clarifications |

- **Decision:** 8 s for running commands, staying alive without the database, one advisory lock in PostgreSQL.
- **Clarifications of the lead engineer:** one deadline from the signal. The lock is kept until the service ends. While ownership is uncertain nothing starts, nothing is saved, and changes get 503. Take the lock again and compare the state before going on. Say what happens if another instance was faster. No HTTP before the first ownership. Compose waits longer than the service needs. Document what Docker does with an instance that ends. No claim beyond a start by mistake. Twelve scenarios for tests and QA, O1 to O12.
- **Changed by this:** v2 let the running service carry on after losing the lock connection. Now it stops changing anything until the lock is back.
- **Filled in by `architect`:** the number that every new owner raises, so that a change of the owner in between is noticed. The check of the connection every second. 15 s for Compose. `/healthz` and a 503 before the first ownership, instead of a closed port, so that Q11 stays as it is.
- **Accepted afterwards by the lead engineer** ([architect.md](architect.md) 640): 503 before the first ownership with the port open, as long as nothing protected happens before, and the immediate end if another instance has taken over. **Required in addition:** the end of the old instance and of its commands is tested (O13), and the remaining overlap is documented.
- **Disagreement:** `architect-review` preferred the lock on a file, `architect-audit` the lock in the database or none. Shown to the lead engineer.
- **Evidence:** [live runs](../docs/evidence/q08-shutdown/README.md), one each, not reproduced.
- **Recorded in:** [DESIGN.md](../DESIGN.md#stopping-database-outage-and-a-second-instance-q08-2), [Operations](../docs/operations.md#stopping-updates-and-outages), [T018](../docs/tasks/T018-ownership-outage.md), [T024](../docs/tasks/T024-shutdown.md), [mandatory checks](../docs/tasks/mandatory-checks.md#stopping-outage-and-ownership).

## Q08

**Crash-loop protection, step 2: the mechanism.** Decision ID: Q08. Approved version: option C of the comparison, as restated in entry 723. Status: approved with the conditions of entry 741.

| Prompts and messages | Log entries | Outcome |
|---|---|---|
| Q08-architect-65 to 68, candidates compared by calculation | [architect.md](architect.md) 489 to 515, [architect-review.md](architect-review.md) 169 to 174, [architect-audit.md](architect-audit.md) 148 to 155 | R3e dropped after a counterexample. R3d, `sp` and the unprotected service are measured |
| Q08-architect-69 and 70, check of the test service, and memory exhaustion | [architect.md](architect.md) 511, 517, 518, 530, [architect-audit.md](architect-audit.md) 154, 155, [architect-review.md](architect-review.md) 175, 176 | The memory score works on its own, with limits |
| The series of `architect`, frozen version | [architect.md](architect.md) 516, 521, 532, 557 | 45 valid runs of R3d within all limits |
| Provisional implementation allowed | [architect.md](architect.md) 655 | Isolated, no approval of R3d |
| Q08-architect-72 and 73, independent repetition and long-term starvation | [architect.md](architect.md) 620, 662, 691, [architect-review.md](architect-review.md) 205, 211, 219 | 45 more valid runs. Endless cycles proven |
| Frame for the decision | [architect.md](architect.md) 668 | Three existing options, one hour, no new design |
| First position of `architect` | [architect.md](architect.md) 680 | C |
| Q08-architect-74 and 75, check of the comparison | [architect.md](architect.md) 681, 682, 684, 689, [architect-review.md](architect-review.md) 217, 218, [architect-audit.md](architect-audit.md) 165, 166 | Both would choose C, `architect-review` only with explicit exceptions |
| Question, request for the complete proposal, and the proposal | [architect.md](architect.md) 692, 722, 723 | **Not approved yet** |
| Decision | [architect.md](architect.md) 741 | **C approved** with conditions |

- **Decision:** R3d, the memory score, the exception for starvation during a continuing crash loop, and the changes to Q02, Q03 and Q07.
- **The lead engineer's reasons:** the measured results, the complexity of the implementation, the remaining risks and the delivery.
- **Conditions of the lead engineer:** the exception holds only while the crashes go on, and afterwards everything recovers without an operator. No owed run is dropped, no overlap, no retry used up by a crash, nothing repeated after a saved success. Starvation and the procedure for the operator are documented, the status names no cause. The memory score is best effort. The integrated service is tested, reviewed and checked by QA, on native Linux through CI where practical. No limit is relaxed. No other mechanism and no further series without approval.
- **What `architect-review` contributed:** the endless cycles and their proofs, AR, the independent repetition, the limits of the memory score.
- **What `architect-audit` contributed:** the simulator, the first memory experiment, and the check of the test service.
- **Where `architect` was wrong:** it told the lead engineer that 3 of 18 groups of the repetition were left, but there were 5. It used the wrong variant of R3e in one calculation, found by `architect-review`. Its short question (692) named one exception, but not that the 17 s margin is small enough to be missed on a slower machine. The restatement (723) does.
- **Evidence:** [comparison](../docs/evidence/q08-crash-loop/decision/README.md), [measured version and results](../docs/evidence/q08-crash-loop/measured/README.md), [starvation](../docs/evidence/q08-crash-loop/starvation/README.md).
- **Recorded in:** [DESIGN.md](../DESIGN.md#crash-loops-q08), [ADR 0009](../docs/adr/0009-growing-waits-after-repeated-crashes.md), [Operations](../docs/operations.md#when-the-service-keeps-crashing), [T017](../docs/tasks/T017-crash-loop.md), [T025](../docs/tasks/T025-memory-score.md), [mandatory checks](../docs/tasks/mandatory-checks.md#crash-loops).

## Q08-R1

**The target of 17 s in workload A.** Decision ID: Q08-R1. Changes how a miss of one limit of Q08 is treated, not the mechanism. Status: approved with the conditions of entry 860.

| Prompts and messages | Log entries | Outcome |
|---|---|---|
| Limit missed on the real service, and doubt about the 0.64 s, by `developer` | [architect.md](architect.md) 811 | 24.28 s in one of three runs |
| Q08-architect-76, independent check | [architect.md](architect.md) 813, 818 | The bound of 0.64 s is withdrawn. About 0.25 s |
| Question | [architect.md](architect.md) 819 | Three ways to treat the test |
| Decision | [architect.md](architect.md) 860 | **Warning in CI for this one target,** with a hard bound, a deliberate defect and an independent check |

- **Decision:** R3d stays. The 17 s stay. A miss of only them is a visible warning. A hard bound for completion fails the build. The measurement of the 5 s wait may be corrected if the mistake is proven, the wait itself stays.
- **Where `architect` was wrong:** it had told the lead engineer before the decision on Q08 that the limit holds up to 0.64 s for each restart. One order of starts was missing in that calculation. It had also given wrong crash counts for workload A, 7 or 8 against 42 or 43 instead of 5 or 6 against 40 or 41, because the table counted two stops by the test program ([architect-review.md](architect-review.md), T017-architect-review-alert-04).
- **Recorded in:** [DESIGN.md](../DESIGN.md#crash-loops-q08), [hard bound](../docs/evidence/q08-crash-loop/hard-bound/README.md), [T017](../docs/tasks/T017-crash-loop.md), [mandatory checks](../docs/tasks/mandatory-checks.md#crash-loops).

## Q08-2-R1

After a database outage, each schedule goes on as soon as its own result is saved. This changes one sentence of [Q08-2](#q08-2).

| What | Where |
|---|---|
| Found by `architect-review` | `architect-review.md`, entries 303 and 307 |
| Question to the lead engineer | `architect.md`, entries 1353 and 1401, decision 1 |
| Decision: "1A approved. Keep per-schedule recovery after database outages." | `architect.md`, entry 1402 |
| Text | [Q08-2](../docs/decisions/q08-2-stopping-and-outages.md#only-one-instance-owns-the-installation), DESIGN.md, README.md |

## Q08-2-R2

How long a proof of ownership counts, and what a single service does until it notices that its lock is gone. This corrects the promise of [Q08-2](#q08-2) and of the check O8. The service has not changed.

| What | Where |
|---|---|
| Found by `architect-review` by reading, for a second service | `architect.md`, entry 1401, decision 2 |
| Conditional decision: "2A conditionally approved … Any violation during supported single-instance recovery is a release blocker." | `architect.md`, entry 1402 |
| Test by `qa`: an early launch with one service, nothing repeated | `qa.md`, entry 288, [evidence](../docs/evidence/q08-shutdown/README.md#a-lock-that-is-lost-unnoticed) |
| Question to the lead engineer, asked again | `architect.md`, entry 1422 |
| Decision: "2A is approved. Correct O8, Q08-2, README.md and DESIGN.md." | `architect.md`, entry 1474 |
| Wording checked by `architect-review` in two rounds | `architect.md`, entries 1484 and 1487 |
| Text | [Q08-2](../docs/decisions/q08-2-stopping-and-outages.md#how-long-a-proof-of-ownership-counts), [O8](../docs/tasks/mandatory-checks.md#stopping-outage-and-ownership), DESIGN.md, README.md |

## Q08-2-R3

The start with very many schedules. This changes how [Q08-2](#q08-2) recovers, not what it guarantees.

| What | Where |
|---|---|
| Suspected by `reviewer-engineering` as ENG-10, confirmed by `qa` as QA-14-01 | `reviewer-engineering.md`, `qa.md`, [evidence](../docs/evidence/q14-many-schedules/README.md) |
| Comparison of the options, with the design by `architect-review` | `architect.md`, entry 1532 |
| Decision: "Approved. Proceed with approach B for ENG-10." The shared transaction has to be measured first | `architect.md`, entry 1554 |
| Measurement: the shared transaction reaches 5 s with 29,999 interrupted attempts. Stop, and a new question | `architect.md`, entries 1562 to 1569 |
| Decision: "Approved. Proceed with approach B including the bulk save" | `architect.md`, entry 1570 |
| Independent review: accepted, one gap in a test | `reviewer-correctness.md`, entries 8 to 12 |
| Measurement before and after | `architect.md`, entries 1583 and 1591 |
| Commits | `17d9e48` the decision, `5562932` the change, `d9bce29` a stronger test, `fbbecc0` the merge |
| Ticket | [T028](../docs/tasks/T028-start-with-many-schedules.md) |
| Text | [Q08-2](../docs/decisions/q08-2-stopping-and-outages.md#the-start-with-many-schedules) |

## Q09

**Cron, intervals, time zones and daylight saving.** Decision ID: Q09. Approved version: v2, with the conditions of entry 538. Status: approved.

| Prompt or message | Log entry | Outcome |
|---|---|---|
| Q09-architect-01 and 02, preliminary research | [architect.md](architect.md) 418, 428, [architect-audit.md](architect-audit.md) 138, 139 | Answered |
| First position of `architect`, before the research was read | [architect.md](architect.md) 420 | Input to v1 |
| Comparison of four libraries | [architect.md](architect.md) 430, [architect-audit.md](architect-audit.md) 140 | Croner recommended |
| Q09-architect-03, independent expected times, and the reply | [architect.md](architect.md) 431, 433, [architect-review.md](architect-review.md) 151, 152 | Croner recommended, with a narrower syntax. Its `match()` is not reliable |
| Review of v1, together with Q10 | [architect.md](architect.md) 498, 499, [architect-audit.md](architect-audit.md) 150, 151 | Approve with small corrections, included in v2 |
| Version v2 | [architect.md](architect.md) 502 | |
| Question for the lead engineer, and its correction | [architect.md](architect.md) 503, 507 | 507 corrects what 503 said about the reviewers and about 144 checks |
| Lead engineer's decision | [architect.md](architect.md) 538 | **Approved,** with conditions |

- **Decision:** Croner 11.2.1, five numeric fields, IANA names, fixed times once a day, steps follow the clock, intervals counted from the creation.
- **Conditions of the lead engineer:** keep fixed times and steps apart and never rewrite an expression. Decide with the calculation of the library, never with `match()`. Tests for spring gaps, repeated hours, changes that aren't an hour, exact due times and recovery across a change. Long counts off the critical path.
- **Disagreement:** `architect-audit` first wanted to accept more syntax and to check time zones against the list of Node.js. That list lacks valid names such as `Europe/Kyiv`. It accepted both changes.
- **Found while recording:** a fixed time in a gap that ends at midnight has no run on that day (Nuuk). `architect-review` had measured it, and `architect` had not mentioned it to the lead engineer before the decision.
- **Evidence:** [overview](../docs/evidence/q09-cron/README.md).
- **Recorded in:** [DESIGN.md](../DESIGN.md#cron-intervals-and-time-zones-q09), [API details](../docs/api.md#when-a-schedule-is-due), [T013](../docs/tasks/T013-cron.md).

## Q10

**Run evidence: recorded fields, captured output, retention.** Decision ID: Q10. Approved version: v2, with the conditions of entry 538. Status: approved. The messages also carry [Q07-R1](#q07-r1).

| Prompt or message | Log entry | Outcome |
|---|---|---|
| First position of `architect`, before the research was read | [architect.md](architect.md) 434 | Input to v1 |
| Q10-architect-01, output and saving, and the reply | [architect.md](architect.md) 435, 437, [architect-review.md](architect-review.md) 153, 154 | The last lines can be missing at `exit`. Recommends to save without waiting |
| Q10-architect-02, growth of the history, and the reply | [architect.md](architect.md) 445, 447, [architect-review.md](architect-review.md) 157, 158 | Keep the history, limit the output |
| Q10-architect-03, experiment about waiting and review of v1, and the reply | [architect.md](architect.md) 498, 499, [architect-audit.md](architect-audit.md) 150, 151 | Waiting loses nothing. Approve with small corrections |
| Own check by `architect` | [architect.md](architect.md) 500 | Confirms the effect, with other shares |
| Version v2 | [architect.md](architect.md) 502 | |
| Question for the lead engineer, and its correction | [architect.md](architect.md) 503, 507 | 507: `architect-review` had recommended the opposite on waiting |
| Lead engineer's decision | [architect.md](architect.md) 538 | **Approved,** with conditions |

- **Decision:** the history stays as long as the database. The last 8 KiB of stdout and stderr each, for the latest 100 completed attempts of a schedule.
- **Conditions of the lead engineer:** bounded memory. Truncated, incomplete, expired, unavailable and empty are told apart. Growth and its limits in DESIGN.md, what it means for operation in README.md.
- **Evidence:** [end of the output](../docs/evidence/q10-output/README.md), [growth](../docs/evidence/review-archive/q10/growth/README.md), measured once.
- **Recorded in:** [DESIGN.md](../DESIGN.md#history-and-output-q10), [Operations](../docs/operations.md#history-and-output), [GLOSSARY.md](../GLOSSARY.md), [T014](../docs/tasks/T014-output.md).

## Q07-R1

**After the end of a command, the service waits up to 100 ms for the rest of its output.** Decision ID: Q07-R1, in the same commit as Q10. Reopens one step of [Q07](#q07), commit `b69a83e7bae83ebb2d492921a0ad7b1119ec25a9`. Status: approved in [architect.md](architect.md) 538.

- **Before:** the result was saved at `exit`, without regard to the output.
- **Conditions of the lead engineer:** clean-up at once and independent. One limit for both streams, from `exit`, with a monotonic clock. No fixed delay. No transaction or lock meanwhile. Save at the limit and mark what is unconfirmed as incomplete. Output never prevents a result or decides about success or a retry. Duration up to `exit`. The guarantees of Q02, Q04 and Q07 stay. The longer moment in which a crash repeats a finished command is documented.
- **Disagreement:** `architect-review` had recommended to save without waiting, and has not seen the newer measurements.
- **Recorded in:** [DESIGN.md](../docs/decisions/q10-history-and-output.md#the-end-of-the-output-q07-r1). The commit and the log entries of Q07 are unchanged.

## Q11

**HTTP contract, exposure, health and metrics.** Decision ID: Q11. Approved version: v2, with the clarifications of entry 579. Status: approved.

| Prompt or message | Log entry | Outcome |
|---|---|---|
| First position of `architect` | [architect.md](architect.md) 448 | Input to v1 |
| Q11-architect-01 and the reply | [architect.md](architect.md) 449, 453, [architect-review.md](architect-review.md) 159, 160 | Prefers a required key |
| Q11-architect-02, review of v1 together with Q12, and the reply | [architect.md](architect.md) 501, 504, [architect-audit.md](architect-audit.md) 152, 153 | Prefers an optional key. Approve with small corrections, all included in v2 |
| Version v2 | [architect.md](architect.md) 506 | |
| Question for the lead engineer | [architect.md](architect.md) 542 | |
| Lead engineer's decision | [architect.md](architect.md) 579. Entry 577 is a mistake, see 578 | **Approved,** with clarifications |

- **Decision:** optional `Idempotency-Key` for creation and import, separate for the two, compared by the exact bytes. Port only on the machine itself, health of the service and its database only, metrics without a label per schedule.
- **Clarifications of the lead engineer:** key and creation in one transaction. A repeat returns the original outcome and IDs, also after a restart, and never changes a paused or deleted schedule. No comparison of JSON by meaning. The header is separate from the key of Q02. The README explains what omitting it means. Ten regression tests, for Q11 and Q12 together.
- **Disagreement:** optional or required. Shown to the lead engineer, who chose optional.
- **Changed since Q07:** which schedules block places is shown in the list of schedules, not in the metrics, which only count them.
- **Evidence:** [analysis](../docs/evidence/review-archive/q11/create/README.md) on paper. Not tested yet.
- **Recorded in:** [DESIGN.md](../DESIGN.md#http-contract-health-and-metrics-q11), [API details](../docs/api.md#creating-a-schedule-safely), [GLOSSARY.md](../GLOSSARY.md), [T016](../docs/tasks/T016-http-contract.md), [T023](../docs/tasks/T023-health-metrics.md).

## Q11-R1

Foreign hosts and origins are refused, and what commands can do to the database is written down. This adds to [Q11](#q11).

| What | Where |
|---|---|
| Observations of a separate audit that the lead engineer had started | `independent-audit.md`, entry 3 |
| Order to look at them before any editorial work | `architect.md`, entry 1622 |
| Tested separately by `architect-review` and `architect-audit` | `architect.md`, entries 1625 and 1626 |
| Question to the lead engineer, recommending a check of `Host` only | `architect.md`, entry 1627 |
| Decision: "I approve option B with the addition of Origin validation". The access of commands to the database is accepted and documented | `architect.md`, entry 1628 |
| Independent review: accepted, one gap in a test | `architect.md`, entries 1632 and 1636 |
| Commits | `af0b32c` the decision, `f1d649e` the change, `a8461d1` more tests, `cf4f76a` the merge |
| Ticket | [T029](../docs/tasks/T029-host-and-origin.md) |
| Text and evidence | [Q11](../docs/decisions/q11-http-contract.md#host-and-origin-q11-r1), [experiments](../docs/evidence/q11-trust-boundaries/README.md) |

## Q12

**Export and import.** Decision ID: Q12. Approved version: v2, with the clarifications of entry 579. Status: approved.

| Prompt or message | Log entry | Outcome |
|---|---|---|
| First position of `architect` | [architect.md](architect.md) 438 | Input to v1 |
| Q12-architect-01 and the reply | [architect.md](architect.md) 439, 441, [architect-review.md](architect-review.md) 155, 156 | New IDs, paused |
| Review of v1, together with Q11 | [architect.md](architect.md) 501, 504, [architect-audit.md](architect-audit.md) 152, 153 | Approve with small corrections, all included in v2: random IDs, a pause also holds owed work, empty list and size |
| Version v2, question and decision | [architect.md](architect.md) 506, 542, 579 | **Approved,** with clarifications |

- **Decision:** definitions only. An import creates new schedules with new IDs, all paused, all or nothing, up to 1 MiB.
- **Clarifications of the lead engineer:** a repeat with the original key recovers the original outcome, and an intentional import with a new key may create copies. Document the limits of moving, the risk of two active sets, and secrets in plain text. No automatic migration, no handover between running environments.
- **Evidence:** [analysis](../docs/evidence/review-archive/q12/import/README.md) on paper. Not tested yet.
- **Recorded in:** [DESIGN.md](../DESIGN.md#export-and-import-q12), [Operations](../docs/operations.md#export-and-import), [T015](../docs/tasks/T015-export-import.md).

## Q13

**Failure checks: kill test, Compose restart, chaos mode, CI.** Decision ID: Q13. Approved version: v3, with the conditions of entry 655. Status: approved.

| Prompt or message | Log entry | Outcome |
|---|---|---|
| First position of `architect` | [architect.md](architect.md) 469 | Input to v1 |
| Q13-architect-01 and the reply | [architect.md](architect.md) 470, 472 | Position of `architect-review`, on paper |
| Version v1, Q13-architect-02 and the reply | [architect.md](architect.md) 633, 634, 636, [architect-audit.md](architect-audit.md) 162, 163 | Approve with five corrections. Rules that would accuse a correct service, missing COMMIT in doubt |
| Version v2, Q13-architect-03 and the reply | [architect.md](architect.md) 637, 638, 645, [architect-review.md](architect-review.md) 207, 209 | Approve with four corrections. A retry after a signal that nobody would miss |
| Version v3, question and decision | [architect.md](architect.md) 646, 647, 655 | **Approved,** with conditions |

- **Decision:** the chaos mode is a separate program. Full Compose restart, comparison of API and database, three fixed failures, CI with 60 s of chaos.
- **Conditions of the lead engineer:** four results, PASS, FAIL, INCONCLUSIVE and ERROR, and which of them fail the build. Records are compared by their own identity, not by due time alone. Fixed tests carry the guarantees and run without the chaos mode. V1 to V4 each have a named test. Installation from the lockfile, one command for all required tests. Evidence without variables and output. No repetition until it passes. No push.
- **Clarified:** the missing retry after a signal is a defect that `architect-review` built in on purpose. The product retries correctly, the test was missing (F2 in the [mandatory checks](../docs/tasks/mandatory-checks.md#fixed-failures-q13)).
- **The same message also allowed** a provisional implementation of the memory score and of R3d as it is measured, before the decision on Q08. That approves neither. Tickets T025 and T017, only on the branch `crash-loop`. It also asked for the procedure to replace an instance, added to Q08-2.
- **Filled in by `architect`:** exit codes 0 to 3, evidence kept for 7 days, limit of 20 minutes.
- **Evidence:** [on paper](../docs/evidence/q13-failure-checks/README.md). Nothing has been run yet.
- **Recorded in:** [DESIGN.md](../DESIGN.md#failure-checks-q13), [T020](../docs/tasks/T020-chaos.md), [T021](../docs/tasks/T021-ci.md), [T026](../docs/tasks/T026-fixed-failures.md).

## Q15

**Finding due work.** Decision ID: Q15. Approved version: v1, option A, with the conditions of entry 668. Status: approved.

| Prompt or message | Log entry | Outcome |
|---|---|---|
| Q15-architect-01 and the reply | [architect.md](architect.md) 622, 643, [architect-audit.md](architect-audit.md) 161, 164 | 11 measurements on the real service |
| Question and decision | [architect.md](architect.md) 659, 668 | **Approved: option A** |

- **Decision:** ask every 200 ms, and at once after relevant changes made by the service itself.
- **Conditions of the lead engineer:** no reading of the history, one pass at a time, wake-ups are combined and never lost, no busy loop, outage, ownership and stopping as decided, all guarantees unchanged. 200 ms is no guaranteed limit for the delay.
- **The same message also** accepts the order of work proposed by `developer`, starts the second round of `qa` with T012, and sets the frame for the last decision on Q08: R3d's endless cycle is a material finding, three existing alternatives are compared within one hour, without new designs, prototypes or measurements.
- **Evidence:** [measurements](../docs/evidence/q15-finding-work/README.md), by `architect-audit`, the main figures checked by `architect`.
- **Recorded in:** [DESIGN.md](../DESIGN.md#finding-due-work-q15), [T019](../docs/tasks/T019-finding-work.md).

## Delivery

**How the rest of the assignment is built in less than 24 hours.** Decided in [architect.md](architect.md) 488, after the request in 480 and the plan. No decision ID, because it changes no behavior of the service.

- **Decision:** `developer` starts at once in its own worktree. One ticket is one commit, and corrections are separate commits. Q09 with Q10, and Q11 with Q12, are presented together. An independent QA agent starts once a command runs and its result can be read. The lead engineer starts `developer` and QA.
- **Rules:** [workflow](../docs/agents/workflow.md#delivery), [developer.md](../docs/agents/developer.md), [tickets](../docs/tasks/README.md). Commits `5e028cc`, `3d4f490` and `47384ab`.

## Tickets

Each commit begins with the number of its ticket. The numbers are entries of the logs. A correction after a review or a QA report is a commit of its own.

<!-- tickets:begin -->
| Ticket | Prompts to `developer` in [architect.md](architect.md) | All messages in [developer.md](developer.md) | Commits, oldest first |
|---|---|---|---|
| T001 | 523 | 1 to 7 | `e41ba36`, `bba5e2b` |
| T002 | 536 | 8 to 13, 20, 24 to 29, 31 to 32 | `0eac742`, `c61d3eb` |
| T003 | – | 14 to 16 | `f102498` |
| T004 | 552, 559 | 17 to 19, 21 to 23, 42, 44 to 64, 141 to 157, 159 to 163 | `306a538`, `ef7e0bc`, `be61674` |
| T005 | 591, 608 | 33 to 38, 90, 114 to 115, 120, 134 to 135, 183 | `2d138a7`, `3874536`, `88f016f`, `ce016ec` |
| T006 | 549, 566, 576, 589, 605, 838, 841, 858, 1239, 1257, 1268, 1277, 1284 | 39 to 41, 43, 65 to 84, 87, 116, 138 to 140, 398 to 429, 444, 570 to 572, 824 to 826, 835 to 838, 843 to 845, 847 to 848, 853 to 858, 861 | `d1ba93b`, `fbdbe14`, `02ba80c`, `5570a36`, `6596052`, `8bfb372`, `70ddeba`, `7ae3371`, `f1ab743`, `95c565c`, `e3ada7d`, `b295189` |
| T007 | 619, 1092, 1097 | 85 to 86, 88 to 89, 91 to 112, 117 to 119, 121 to 131, 164 to 165, 683 to 697 | `932c162`, `cb217a8`, `8fd06cf` |
| T008 | 627, 661, 702, 733 | 113, 132 to 133, 136 to 137, 177 to 182, 231 to 235, 237 to 241, 243 to 245, 247 to 252, 254 to 268, 274 | `9c61ed4`, `36e6675`, `7c9aea2` |
| T009 | 675, 700, 705, 737, 968, 1002, 1243, 1250, 1254, 1296 | 184 to 185, 194, 202 to 218, 236, 242, 269 to 271, 278 to 284, 594 to 596, 609 to 610, 613, 827 to 834, 840 to 841, 859, 881, 902, 930 | `5f81998`, `f9af50b`, `524ffd8`, `a9e9088`, `0cdb097`, `1724d5b`, `e722cf7`, `64ff733`, `d26789f`, `e735b5f`, `34dde85` |
| T010 | – | 186 to 188 | `0eb0635` |
| T011 | 690 | 189 to 190, 192 to 193, 195 to 200, 221, 230 | `08c1244`, `53f1ae8`, `b9c502a` |
| T012 | 708, 714 | 201, 246, 253, 292 to 295 | `01d7d9f`, `1eb2adc` |
| T013 | 541, 752, 758, 763, 778, 799, 805, 823 | 30, 285, 296, 303, 308 to 321, 323, 343 to 345, 350 to 353, 358, 362, 364 to 372, 375, 382 to 387 | `9d8947b`, `a150389`, `485a8a4`, `d8be9fe`, `4577d75` |
| T014 | 907 | 455 to 457, 509 to 513, 569, 709 to 718 | `aea1cd5`, `02d762e`, `0192d22` |
| T015 | 855 | 377 to 381, 440 to 443, 446 | `e099daa` |
| T016 | 899 | 373 to 374, 376, 437 to 439, 488 to 500 | `c05a1b8`, `f94a69a` |
| T017 | 743, 814, 832, 845, 864, 867, 873, 882, 885, 894, 924, 927, 930, 934, 973, 977, 1040, 1044 | 288, 291, 359 to 361, 363, 389 to 397, 430 to 436, 452, 454, 459, 463, 466, 485 to 487, 514 to 523, 538 to 554, 589 to 591, 597 to 601, 638 to 648, 654, 701, 719 | `7a7cd45`, `cfd772e`, `f0c829a`, `2c37772`, `3a9492f`, `23fcbe3`, `1e9b81e`, `c29b13c` |
| T018 | 641, 954, 987, 993, 1005, 1010, 1018, 1024, 1059, 1063, 1066, 1078, 1088, 1110, 1191 | 158, 532 to 533, 573 to 579, 604 to 608, 615 to 636, 655 to 658, 663 to 669, 672 to 682, 698 to 699, 705 to 708, 780, 791 to 797 | `4d1f35e`, `0918d64`, `ac2f675`, `52e2159`, `c8396e5`, `348bb9e`, `3215328`, `81fe71b`, `fca2047`, `a53cb42` |
| T019 | 669, 960, 981 | 191, 568, 583, 592, 602 to 603, 637, 649 to 653 | `0231cfe`, `41d903b`, `f2b7f97`, `fe5f3b0` |
| T020 | 1075, 1201, 1213, 1221, 1224, 1231 | 562 to 566, 586 to 588, 593, 670 to 671, 782 to 784, 786 to 790, 798 to 823 | `1408dd5`, `51f2793`, `03ba139` |
| T021 | 784, 792, 861, 863, 891, 904, 911, 921, 1057, 1132, 1152, 1273, 1291, 1298, 1303, 1308, 1313, 1324, 1336, 1348, 1352, 1355, 1359, 1362, 1367, 1371, 1379, 1429, 1436, 1456, 1460, 1463, 1466, 1472, 1477, 1508, 1516, 1531, 1534, 1537, 1544 | 272 to 273, 275 to 277, 322, 324 to 330, 332 to 342, 346 to 349, 354 to 357, 445, 447 to 451, 453, 458, 460 to 462, 464 to 465, 467 to 484, 501 to 508, 524 to 531, 534 to 537, 555 to 558, 659 to 662, 702 to 704, 720, 731 to 742, 744, 750 to 751, 754 to 756, 762 to 765, 850 to 852, 860, 862 to 880, 882 to 901, 903 to 929, 931 to 979, 994 to 1079 | `af65b71`, `8424af0`, `257d5d0`, `2d95b0e`, `0ba7ef2`, `3291761`, `50b491a`, `ff8e373`, `69a8a28`, `f3d8256`, `da6b66b`, `8e077a4`, `32e8471`, `74c536f`, `8ba2a93`, `c0008a7`, `42e90ab`, `adbcf6c`, `2586e14`, `bf9eaee`, `eda0eb0`, `6ad4540`, `a709591`, `3a54faf`, `9f7fd06`, `294cd20`, `eb903a6`, `67c4f98`, `bfd3241`, `223490a`, `f518ab6`, `fedd96c`, `9c1cfad`, `7e4cca8`, `8ccd641`, `1ecf094`, `38d2cc3`, `1441a5a`, `0ee63cd`, `bf8e2bb`, `440e1ed`, `6fcdd61` |
| T023 | 1123, 1127, 1260 | 584 to 585, 721 to 725, 729 to 730, 743, 839, 842, 846, 849 | `c8d494b`, `0fe555c`, `bad1ca8` |
| T024 | 998, 1146 to 1147, 1170 | 559 to 561, 567, 611 to 612, 614, 700, 745 to 749, 752 to 753, 766 to 768, 781 | `73a04b9`, `1579992`, `34dec46`, `6de1ccc` |
| T025 | 787 | 297 to 302, 304 to 307, 331, 388 | `e1ecf57`, `7d62b16` |
| T026 | 1160, 1175, 1187 | 580 to 582, 757 to 761, 769 to 779, 785 | `28ca188`, `b1b91f0` |
| T027 | – | 726 to 728 | `164b2d4` |
| T028 | 1556, 1573, 1592 | 1080 to 1103 | `f8fd1a6`, `9d4db8c`, `5562932`, `d9bce29`, `465c22a` |
| T029 | 1629, 1633 | 1104 to 1110 | `f1d649e`, `a8461d1` |
<!-- tickets:end -->

**What QA found.** `qa` tested the service only from the outside, without reading its code first. It saw no broken execution guarantee. Its reports are in [architect.md](architect.md), its own steps in [qa.md](qa.md).

| Report | Finding | Correction |
|---|---|---|
| 598 | The kill test could overlook work given up and wrong due times | `02ba80c` |
| 785 | Refused cron expressions got a contradictory message, and the README had no first steps | `d8be9fe`, `2117113` |
| 893 | The README said that a resumed run starts at once | `cfd772e` |
| 914 | The README didn't say how to read the output of a command | `50570dc` |
| 949 | Unknown addresses gave 404 instead of 503 while another service was the owner | `0918d64` |
| 1050 | The README had several gaps when followed literally. The worst: a failed import looked like a success | `f63449b` |
| 1223 | The chaos mode found all five services that QA had broken on purpose. A wrong option ended with the exit code of a broken rule | `03ba139` |
| 1246 | Following the README: one metric explained wrongly, the other port missing where it is needed, and commands that don't show the answer the text speaks of | `3e3fe8d` |
| 1347 | Each run of all tests left two volumes without a name behind | `294cd20` |
| 1568 | With very many schedules and little processor time, the service didn't get ready (QA-14-01, QA-15-01) | `5562932` |
| 1604 | A README example named a script that no fresh installation has | `57c84e7` |

The reports 694, 726, 992 and 1330 found nothing to correct.

## Q14

**Final review.** The last two reviewers had seen nothing of the earlier work. They wrote down their first judgment before reading any discussion.

| What | Where | Result |
|---|---|---|
| Assignment of the two new reviewers | [architect.md](architect.md) 1474 | |
| First reviews and later revisions, kept apart | [reviewer-correctness.md](reviewer-correctness.md), [reviewer-engineering.md](reviewer-engineering.md) | Both recommend the submission after corrections of the texts |
| Assessment of all findings, and what the lead engineer chose | [architect.md](architect.md) 1497, 1498, 1514 | A shorter README, a map of the code: `f7ad237`, `d0246bf` |
| Run 4 on GitHub, the first one without a failure | [evidence](../docs/evidence/q13-failure-checks/ci/README.md) | `16a2867` |
| A compiled program with parts of glibc in the evidence | [architect.md](architect.md) 1498 | Removed in `d06a3a1` and `caecabd`, with a [notice](../docs/evidence/q08-crash-loop/measured/results/memory/glibc-notice/README.md) how to get the source |
| The start with very many schedules | [Q08-2-R3](#q08-2-r3) | `5562932`, `d9bce29` |
| The README followed literally in a fresh installation | [qa.md](qa.md), QA-qa-25 | `57c84e7` |
| Run 5 on GitHub: all six jobs passed on `778e001`. The implementation is accepted | [architect.md](architect.md) 1622, [evidence](../docs/evidence/q13-failure-checks/ci/README.md#run-5-passed) | `8dcd267` |
| Comparison of the revised README, DESIGN.md, API reference and Operations with the old wording, claim by claim | [architect-review.md](architect-review.md), Q14-architect-review-18 and 19. Commands: [qa.md](qa.md), QA-qa-26 to QA-qa-28 | The commits after `cf4f76a` |
| Complete run and audit of `fdb3509`: everything passed, with 16.62 s for the 17 s target. The audit found two mistakes in this index, corrected in the next commit | [architect-audit.md](architect-audit.md), Q14-architect-audit-16 | `fdb3509` |
| Last editorial changes: when a due time counts as accepted, and the introduction to the logs in the first person | [architect.md](architect.md) 1662 | The commit after `1555912` |
| Order for the final presentation of the documents, security first | [architect.md](architect.md) 1622, 1628 | [Q11-R1](#q11-r1), and the commits after `cf4f76a` |
| Final documentation changes: next steps, time spent, a comment in `compose.yaml`, and the number of failed runs in this index | [architect.md](architect.md) 1668 | `ffb9e00` |
| The last log entries before the submission | [architect.md](architect.md) 1677 | `b2f699d` |
| GitHub failed in `test:kill:defect`. The deliberate defect was caught, but by another assertion than the runner expected. No fault of the service was found. Investigation, approval and correction | [architect.md](architect.md) 1678 to 1688 | `5d6ab08` |

**Known gaps of the logs.** They stay as they were written. Some entries of `architect.md` have an empty line for the question (1029, 1478, 1479, 1482, 1490, 1494, 1496, 1590, 1597, 1632, 1636), and entry 1513 is empty by mistake. The message it meant is entry 1514. In `developer.md`, entry 1103 belongs to T028, although its question says T029, and 66 entries have a time before that of the entry above. They carry the time at which the message was written, but were added later, mostly messages in the chat and automatic summaries. Automatic summaries of the context are named, but their text is left out. Entries 1678 to 1688 of `architect.md` were added on 27 December 2026, after the logs had been closed. They are copied word for word from the stored session, with the original times. Four short progress messages of `architect` from that investigation are missing, because the stored session does not contain them.

## Cumulative complexity

What we have to build, and which engine could take it over. Looked at again after every decision that adds to it. The findings that reopen Q06 are in [the decision](../docs/decisions/q06-engine.md#when-we-would-decide-again).

| What we build | Needed since | Could take it over |
|---|---|---|
| Finding due work, waiting for a retry | Q03, Q04 | pg-boss, DBOS, Temporal |
| One decision at a time for each schedule: lock and turns | Q04, Q05 | Temporal |
| Noticing and recovering interrupted runs | Q02 | DBOS, Temporal |
| Saving a known result again, launching a saved start once | Q04, Q04-R1 | Temporal, DBOS for its own steps |
| Latest due time, reasons for skips, what a failure is, pause and delete | Q03 to Q05 | None |
| No launch after a confirmed pause | Q05 | None |
| Starting commands | Q02 | None |
| User numbers and rights, clean-up, blocked state, process limit, cause of an end, check at the start | Q07 | None. The worker of an engine would need them too |
| Refusing unwanted cron syntax, counting long gaps in pieces. The library does the rest | Q09 | None |
| Keeping the end of the output, waiting for it briefly | Q10 | None |
| One owner: a lock on its own connection, a number, stopping all changes while it is uncertain | Q08-2 | Not examined again. The commands we start need it with any engine |
| Stopping in order | Q08-2 | None for the commands themselves |
| Request keys: one table, claimed in the transaction of the creation | Q11 | None. An engine recognizes its own jobs, not our requests |
| Protection against crash loops: strikes, waits, one suspect at a time, time without the service | Q08 | None. [None of the four engines](../DESIGN.md#build-or-reuse-the-engine-q06) protected healthy schedules |
| Number of places, who is next, timer of the limit | Q07 | pg-boss, DBOS, Temporal, each with its own order |

| After | Added | Measured cost | Result |
|---|---|---|---|
| Q06 | The list above | Prototype: PostgreSQL 47 % of a CPU core, 78 to 136 MB. Temporal: 11 % with its server, 416 to 473 MB | Building stands. The CPU had to come down, settled with Q15 |
| Q07 | Two rows above. In the prototype about 20 lines could go to an engine, and the rest stays ours | Not measured again. Cleaning up after a command at its process limit took 26 to 99 ms | Building stands. The next look is after Q08 |
| Q15 | One loop in the service, no new part | PostgreSQL 1.2 % of a core with 1,000 schedules, 6.3 % with 20 starts per second | Building stands. The point about CPU from Q06 is settled |
| Q08 | One module with pure rules, a few columns per schedule, and the times of the last restarts. No new process, no queue. The rules of the measured version take about 60 lines | The cost was not measured on its own. How it works in the product is tested with T017 | Building stands. The findings that would reopen Q06 ([list](../docs/decisions/q06-engine.md#when-we-would-decide-again)) did not come true: no second process, no queue with a state of its own, no coordinator outside the service. A pause is confirmed during a crash loop as long as the service lives long enough to save it. AR would have needed a decision over all schedules |

## Pending questions

Provisional titles in dependency order. Since entry 416, preliminary research may start earlier.

| ID | Title |
|---|---|
| Q14 | Final review, always the last one |

The level of each question is in [the workflow](../docs/agents/workflow.md). Points to cover when a question is reached. Added by the lead engineer unless marked.
