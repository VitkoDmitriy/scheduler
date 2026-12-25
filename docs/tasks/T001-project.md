# T001 TypeScript project with HTTP service and tests

**Objective:** a small, strict TypeScript project that starts an HTTP server and has one command for the tests.

**Decisions:** [Project constraints](../../DESIGN.md#project-constraints). Strict TypeScript, Node.js 24, Fastify.

**Needs:** nothing.

**Constraints**
- `strict` and `noUncheckedIndexedAccess`. No `any` without a reason next to it.
- As few dependencies as possible, with a lockfile.
- Test runner, formatter and folder layout are your choice. No layers for later needs.
- Configuration comes from environment variables, is read in one place, and a wrong value stops the start with a clear message.

**Acceptance criteria**
1. `npm ci`, `npm run typecheck`, `npm run build` and `npm test` work from a fresh copy.
2. `npm start` listens on a configurable port. `GET /healthz` answers 200 with JSON.
3. An unknown path answers 404 with a JSON error, in the format that all later errors use.
4. `npm test` runs what needs no Docker. A second command, `npm run test:all`, will later include the container tests. One command must be enough to run everything.

**Tests:** `/healthz` and the 404 over real HTTP. A wrong port setting ends the process with a message and an exit code other than 0.

**Not included:** Docker, database, schedules.

**Definition of Done:** criteria checked, tests and type check pass, one commit `T001 …`, report in your log.
