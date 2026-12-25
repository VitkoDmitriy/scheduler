# Research and verification

Standing rules of the lead engineer for all architecture questions, in force since Q08 (`llm-log/architect.md`, entry 275). How deep an investigation goes and how questions run in parallel is in [workflow.md](workflow.md), which limits the rules here for questions of level 2 and 3. They replace the earlier practice in which `architect-audit` did most reproductions and `architect-review` mostly read code.

## Original research

- For each material level 1 question that can be tested, `architect-review` has at least one research task of its own: its own hypothesis, design, implementation and runs. Reading code or repeating someone else's experiment does not count.
- `architect-audit` also contributes its own research, hypotheses and experiments.
- Both form their first position before they see the conclusions of others. Both may question the method, add scenarios and propose simpler alternatives.
- Tasks follow the material risks and open questions.

## Reproduction

Full reproduction is needed for level 1, and for level 2 only where the recommendation depends on the experiment. With one reviewer, choose by expertise, independence and availability.

| Who designed or built the experiment | Full reproduction | Short cross-check afterwards, one fresh run per scenario |
|---|---|---|
| `architect` or `architect-audit` | `architect-review` | `architect-audit`, if it did not contribute to the experiment |
| `architect-review` | `architect-audit` | `architect`, if it did not contribute |

- If `architect-audit` cannot reproduce, `architect` does. The reason and the limit on independence are stated.
- If `architect-review` contributed to a candidate of `architect-audit`, `architect` reproduces it, if it did not contribute itself. In any other case an uninvolved agent does, with the reason recorded. If nobody is independent, that is reported before the result is relied on (entry 460).
- Whoever contributed materially to an experiment cannot reproduce it. Repeating one's own experiment is not a reproduction.
- The final verification runs against the corrected version.
- All runs are reported, also failures and surprises. A difference that could change a verdict goes to the lead engineer before anything is recorded.

## Working together

- Measurements run one after another on the shared machine. Whoever measures holds the measuring lock named in the assignment. Reading, designing and building may happen in parallel, also on later questions.
- The team and its names stay as they are. No further agents.
- Assignments, hypotheses, experiments, findings, disagreements and changes of position stay in the logs.
- Every decision presented to the lead engineer says who designed, ran and reproduced each material experiment, and what each agent contributed.
