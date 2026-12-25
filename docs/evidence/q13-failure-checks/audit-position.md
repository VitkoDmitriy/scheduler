# Q13 Failure Checks — Independent Position (Before Reading `q13-v1.md`)

Written: 2026-12-25T18:16:30Z by `architect-audit`.

- **Chaos mode** proves invariants under arbitrary timing: random `SIGKILL`s, command failures, and concurrent pause/resume/delete checked against an external ledger (keys, no overlap, no post-confirmation launch, every due time accounted for). Only chaos catches commit-vs-spawn/confirmation races that fixed kill tests cannot aim at.
- **Compose restart (`down`/`up`, `restart`)** proves full-stack durability and startup-order independence: named volumes preserve schedules/history/UIDs, and the service waits for PostgreSQL without crashing or repeating saved results. Only this catches ephemeral volumes, broken startup order, or `compose.yaml` wiring bugs.
- **API-vs-DB comparison** proves HTTP never lies about durable state: committed occurrences, attempts, skips, pauses, and deletions match `/schedules` and `/history` (no dropped attempts or phantom results). Only a general cross-check catches presentation lies across endpoints without duplicating per-test logic.
- **CI** runs unit, integration, kill, and Compose restart tests via one command on every push.
- **Unnecessary:** long flaky chaos on every PR (keep CI chaos short/seeded, longer runs manual), engine-internal assertions in black-box kill tests, and claiming host-Linux verification without real Linux runners.
