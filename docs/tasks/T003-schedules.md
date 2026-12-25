# T003 Create, read and list interval schedules

**Objective:** a caller registers a command with an interval, and can read it again after a restart.

**Decisions:** [Scope](../../DESIGN.md#scope-q01), [time limit and user numbers](../../DESIGN.md#running-commands-q07), [retries](../../DESIGN.md#retries-and-backoff-q04), [key](../../DESIGN.md#execution-guarantee-q02).

**Needs:** T002.

**Interface** (names are provisional until Q11, so keep the translation from and to HTTP in one place)

`POST /schedules` → 201, `GET /schedules/:id`, `GET /schedules` (without deleted ones)

| Field | Rule |
|---|---|
| `name` | Text, optional |
| `command` | Text, required, not empty. Runs in a shell |
| `intervalSeconds` | Whole number from 1 to 1,000,000,000 (about 30 years, so that every due time can be represented) |
| `timezone` | IANA name, default `UTC`, checked. Has no effect on intervals |
| `env` | Names and values, optional. `SCHEDULER_…` is refused, because these names belong to the service |
| `workingDirectory` | Absolute path, optional. Whether it exists is only checked at the launch (T007) |
| `retries` | 0 to 5, default 0 |
| `timeLimitSeconds` | 1 to 86,400, default 3,600 |

The answer also has `id`, `state`, `createdAt` and `nextDueAt`. Times are UTC in ISO format with milliseconds.

**Constraints**
- The service creates the ID (UUID). It is never used again.
- Every schedule gets its own user number from 30000 to 59998, in order, never again. If none is left, creating one is refused with a clear error, and the others carry on.
- The interval counts from the creation, and the first due time is one interval after it (confirmed by Q09). Keep the calculation of due times in one module with a small public interface: next due time after a moment, latest one up to a moment, number in a range. Cron will use the same questions.
- `cron` is refused with a message that it isn't supported yet.
- Unknown fields are refused, so a typing error doesn't go unnoticed.

**Acceptance criteria**
1. A created schedule can be read and listed, with the same values, also after a restart of the service and of Compose.
2. Every wrong value in the table answers 400 and names the field. Nothing is saved.
3. An unknown ID answers 404.
4. Two schedules never have the same user number, also if they are created at the same moment.

**Tests:** criteria over HTTP against the real database. The due time module directly: exactly on a due time, 1 ms before and after, a long gap, a clock at the start of the interval.

**Not included:** running commands, safe repetition of a creation ([T016](T016-http-contract.md)), pagination of the list, editing.

**Definition of Done:** as in T002.
