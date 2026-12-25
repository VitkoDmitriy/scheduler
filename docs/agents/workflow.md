# Working on architecture questions

Rules of the lead engineer, in force since 2026-12-25 (`llm-log/architect.md`, entry 416). The lead engineer decides every question. Decisions are presented, approved and recorded one at a time, in the order of the [pending questions](../../llm-log/commits.md#pending-questions). The exceptions are under [Delivery](#delivery). Who reproduces what is in [research.md](research.md).

## Depth of an investigation

| Level | Questions | What is needed |
|---|---|---|
| 1, critical | Q08 with all its parts, Q13, every revision of an approved guarantee, and any finding about guarantees, recovery, concurrency, data integrity or security | Independent analysis by both reviewers, experiments, deliberately broken versions where useful, independent reproduction, check against approved decisions, written assumptions, limits and risks |
| 2, standard | Q09, Q10, Q15 | Primary documentation, source where relevant, one or two targeted experiments for a real uncertainty. One independent reviewer. Reproduction only for evidence the recommendation depends on |
| 3, routine | Q11, Q12, except the parts below | Requirements, approved decisions, documentation, common practice. No prototype by default. One focused review |

- **Q11, level 1 where a material correctness risk is established:** repeating the creation of a schedule after a lost response (duplicate schedules and side effects).
- **Q12, level 1:** identity and idempotency keys of imported schedules in several environments, and moving compared with copying. The risk of equal keys is established (Q02).
- Both are checked against the guarantee of Q02.
- **Q14, final review:** no new experiments (level 3), but both reviewers check the complete version, because it covers every guarantee. Classified by `architect`.
- A finding that touches a guarantee moves only the affected part to level 1, with the reason. Approved guarantees and mandatory checks come before the default level.

## Review rounds

1. One independent review.
2. `architect` works in the findings.
3. If something material changed, one focused check of the changes and their consequences. No complete repetition, unless the change invalidates earlier evidence.
4. The decision goes to the lead engineer.

If serious correctness problems remain after step 3, the findings, consequences and options go to the lead engineer before any further round. Never hide a defect or weaken a criterion to stay within the rounds. If a rule of a check is changed after its results are known, the next reply names the change, the result that led to it and the reason. A rule is never loosened because a run fails it. Changes of wording need no review and are mentioned in one line of the next update.

Before an experiment, write in the log or the evidence which question it answers and how the result could change the decision. If documentation, source or existing evidence answers it, refer to that. Exhaustive tests and optimization belong to the implementation, unless feasibility or a condition depends on them. What is put off is written down as a pending requirement.

## Research in parallel

- While an agent waits, it can do preliminary research on a later question. `architect` assigns it and checks dependencies first.
- Research that depends on an open decision states its assumptions and stays preliminary. It never counts as a decision.
- The current question has priority. Corrections there interrupt preliminary work.
- Preliminary findings are kept in [docs/evidence/preliminary/](../evidence/preliminary/README.md), clearly marked (entry 460). Being kept there does not approve them.
- First opinions stay independent. Nobody reviews or reproduces their own work. Both reviewers do original research.
- Nothing that loads the machine runs while someone else measures.
- Each agent writes only its own log. Only `architect` writes other files in the repository and uses Git.

## Checking program of Q08

It did not pass its final evaluation ([assessment](../evidence/q08-crash-loop/checking/fallback-assessment.md)). The lead engineer decided (`llm-log/architect.md`, entry 488):

- The version with 941 lines stays as it is, as an exception to the limit of 900. Nobody develops it further.
- It is a **measuring tool, not a checker.** Every "passed" is ignored. Every "failed" is examined by hand with independent evidence.
- Only figures from the database and command records count. What a client sees, such as the confirmation of a pause, is still measured from outside.
- A figure touched by a known defect or without enough evidence is inconclusive.
- The best result for a candidate is: "Numerical criteria met, execution guarantees not yet verified." A broken guarantee that someone observes is a material finding, whatever the figures say.
- The guarantees are proven on the real service, with the [mandatory checks](../tasks/mandatory-checks.md).

## Delivery

In force since entry 488. Development runs in parallel with the remaining questions.

| Who | Does what |
|---|---|
| `architect` | Decisions, [tickets](../tasks/README.md) and their status, `DESIGN.md`, `docs/decisions/`, merging |
| `developer` | Product code and tests, in its own worktree on the branch `implementation`. Rules in [developer.md](developer.md) |
| `architect-review` | Code review in small batches of related tickets, research and measurements for Q08 |
| `architect-audit` | Focused checks of architecture questions, own experiments, failure tests |
| QA, once the first complete path works | Black-box tests from the assignment and approved requirements, in a separate session. The lead engineer starts it |

- **`developer` may** change product code, tests and related files, write its own log, and make local commits in its worktree. Otherwise only `architect` uses Git. Commits are never squashed or rewritten, and no agent pushes. The remote `origin` exists since 2026-12-25, but only the lead engineer pushes to it. Nobody changes it or the settings for signing in.
- **Reviews** start with the first finished tickets. First come guarantees, transactions, locks, recovery, retries, processes and clean-up, and the keys. A finding names ticket and commit. A material one is corrected in its own commit and checked by someone other than `developer`. Unaffected tickets go on.
- **The measuring lock** is explained in [developer.md](developer.md#the-measuring-lock). It applies to everyone.
- **Q09 with Q10, and Q11 with Q12,** are presented together, with a separate recommendation each. Q08 protection and Q08 shutdown stay separate. Q14 can be combined with the final review of code and documents. Q15, and parts of Q10, are examined on the real service.
- **For the protection of Q08** three things are measured: the strongest candidate, the simplest credible alternative and the unprotected control. The choice is explained before the measurements. If nothing acceptable exists six hours after the start, the trade-offs go to the lead engineer.
