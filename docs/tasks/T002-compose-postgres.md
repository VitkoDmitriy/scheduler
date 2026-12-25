# T002 Docker Compose, PostgreSQL and migrations

**Objective:** `docker compose up` starts the service and PostgreSQL 17 from a fresh copy, without manual steps.

**Decisions:** [Rights and limits](../../DESIGN.md#rights-and-limits), [where "no overlap" holds](../../DESIGN.md#execution-guarantee-q02), [Q06](../../DESIGN.md#build-or-reuse-the-engine-q06).

**Needs:** T001.

**Constraints**
- Image based on `node:24-bookworm-slim`. All experiments used it, and its `/bin/sh` supports `ulimit -p`, which T005 needs.
- The service is process 1 or runs under Docker's init (`init: true`). No `npm start` or shell in between.
- `cap_drop: ALL`, `cap_add: SETUID, SETGID`, `no-new-privileges`, `pids_limit: 4196`. The service runs as root inside the container, as decided in Q07.
- Named volumes for the database and for a folder `/data` that commands can write to (group 20000, mode 2775).
- Published only on `127.0.0.1`. The host port can be changed, so that tests can run next to normal use.
- The service comes back by itself after a crash (`restart: unless-stopped`).
- Migrations are plain SQL files, applied in order at the start, each exactly once.
- **The service can be ready before the database,** also after a restart. It waits and tries again instead of giving up.

**Acceptance criteria**
1. From a fresh copy, `docker compose up --build` leads to `GET /healthz` answering 200.
2. `/healthz` answers 503 while the database can't be reached, and 200 again afterwards, without a restart of the service. (Q11 may add details.)
3. After `docker compose down` and `up`, the data is still there. A second start applies no migration again.
4. A migration that fails stops the start with a clear message.
5. `npm run test:all` starts its own Compose project with its own name, port and volumes, and removes it afterwards, also after a failure.

**Tests:** criteria 1 to 3, with real containers. The database starts later than the service.

**Not included:** what happens to running commands in a database outage (Q08), CI.

**Definition of Done:** as in T001. Docker work holds the [measuring lock](../agents/developer.md#the-measuring-lock).
