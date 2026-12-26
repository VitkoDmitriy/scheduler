# Scheduler

A single-instance scheduling service. Register shell commands over HTTP with a cron expression or a fixed interval; the service runs them when they are due and keeps a durable history of every run, including runs cut short by a crash.

**Stack:** TypeScript (strict), Node.js 24, Fastify, PostgreSQL 17, Docker Compose. Cron expressions are parsed by [Croner](https://github.com/Hexagon/croner).

[Guarantee](#execution-guarantee) · [Quick start](#quick-start) · [Recovery demo](#recovery-demo) · [Tests](#tests) · [API](#the-api) · [Writing commands](#writing-commands) · [Security](#security-model) · [Limitations](#what-i-did-not-finish) · [Documentation](#documentation)

## Execution guarantee

**Execution is at-least-once.** A due time is accepted when the scheduler records it as work to be done in a committed PostgreSQL transaction. This can happen even when all execution slots are busy. Once the service has accepted a due time, it keeps starting attempts until one completes and its result is saved. If the service dies during a run, that run starts again after the restart. A command can therefore run more than once. Every attempt for the same due time of a schedule receives the same idempotency key, so that a repeat can be recognized.

*Completes* means that the command ended, successfully or not. Three things suspend or end the guarantee for accepted work: pausing the schedule holds the work back until it is resumed, deleting the schedule ends the obligation, and so does a command that can never be launched.

| Event | Behavior |
|---|---|
| The service is killed while a command runs | After the restart, the attempt is recorded as interrupted, and the same due time gets a new attempt |
| The service was down for several due times | Previously accepted work is finished first. Of the missed due times, only the latest one runs; the others are recorded as skipped |
| A command fails and the failure is saved | It is retried only if the schedule has retries configured |
| A command runs longer than its period | Runs of one schedule never overlap. The next run waits, and then only the latest due time runs |
| Database unavailable | Once the service detects that its database connection is lost, it starts nothing new. Running commands finish, and their results are held in memory until they can be saved. If the service dies before that, even just after the database is back, those commands run again |

All of this assumes one running instance, stored data that survives, trusted commands and a database that nothing else modifies. [DESIGN.md](DESIGN.md) explains the reasoning and the exact limits.

**To verify it,** follow the [recovery demo](#recovery-demo) or run the [kill test](#tests) with `npm run test:kill`.

## Quick start

**Prerequisites:** Docker with Compose, `curl` and a shell such as `bash` or `zsh` with the usual tools (`grep`, `cut`, `head`, `seq`). Run all commands from the repository root, in the same terminal session.

1. Start the service, and wait up to about a minute for it to become ready:

   ```sh
   export SCHEDULER_PORT=3000
   URL="http://127.0.0.1:$SCHEDULER_PORT"
   docker compose up -d
   curl -sf --max-time 2 --retry 60 --retry-delay 1 --retry-max-time 60 \
     --retry-all-errors "$URL/healthz"
   ```

   The expected response is `{"status":"ok"}`. If port 3000 is in use, choose another value for `SCHEDULER_PORT`.

2. Create a schedule that runs every 15 seconds, and keep its ID:

   ```sh
   ID=$(curl -s "$URL/schedules" \
     -H 'Content-Type: application/json' \
     --data-binary '{"name":"report","command":"echo \"report for $SCHEDULER_DUE_TIME\"; sleep 8","intervalSeconds":15}' \
     | grep -o '"id":"[^"]*"' | cut -d '"' -f 4)
   echo "$ID"
   ```

3. After about 25 seconds, the first run has normally completed. Read the history:

   ```sh
   curl -s "$URL/schedules/$ID/history"
   ```

**Troubleshooting:** if the wait ends without a response, the service is not ready or cannot be reached. These commands help to find out why:

```sh
curl -i --max-time 2 "$URL/healthz"
docker compose ps --all
docker compose logs --tail 50 scheduler db
```

`503` means that the service is running but not ready, and the error code names the reason, for example `database_unavailable`. If there is no response at all, check that both containers are running. A container in the state `Created` was never started: if another program is using the port, only the output of `docker compose up -d` says so. Choose another `SCHEDULER_PORT` and start again from step 1.

**Shutdown:** `docker compose down` stops everything and keeps the data. `docker compose down --volumes` also **deletes all schedules, their history and the files in `/data`.**

## Recovery demo

This kills the service while a command is running, and shows that the run is recovered. It continues from the quick start.

1. Wait until the command is running, note its due time, then kill the service and start it again:

   ```sh
   DUE_AT=
   for i in $(seq 60); do
     RUN=$(curl -s "$URL/schedules/$ID/history?limit=1")
     if echo "$RUN" | grep -q '"state":"running"'; then
       DUE_AT=$(echo "$RUN" | grep -o '"dueAt":"[^"]*"' | head -n 1 | cut -d '"' -f 4)
       break
     fi
     sleep 0.5
   done
   echo "Running: ${DUE_AT:-nothing}"
   [ -n "$DUE_AT" ] && docker compose kill scheduler && docker compose up -d
   ```

   If it prints `Running: nothing`, nothing was killed. Check that `echo "$ID"` shows the ID from the quick start.

2. After about 15 seconds, read the history and the output of the second attempt. The history can already contain newer runs as well:

   ```sh
   curl -s "$URL/schedules/$ID/history"
   curl -s "$URL/schedules/$ID/history/$DUE_AT/attempts/2/output"
   ```

This is an actual response from such a run, in which the service was killed about 2 seconds after the first start. Some fields are omitted:

```json
{
  "entries": [
    {
      "type": "occurrence",
      "dueAt": "2026-12-26T09:30:27.706Z",
      "state": "succeeded",
      "attempts": [
        {
          "number": 1,
          "kind": "first",
          "state": "interrupted",
          "startedAt": "2026-12-26T09:30:27.857Z",
          "endedAt": null,
          "exitCode": null,
          "reason": "interrupted_cause_unknown"
        },
        {
          "number": 2,
          "kind": "recovery",
          "state": "succeeded",
          "startedAt": "2026-12-26T09:30:30.405Z",
          "endedAt": "2026-12-26T09:30:38.410Z",
          "durationMs": 8004,
          "exitCode": 0
        }
      ]
    }
  ],
  "nextCursor": null
}
```

One due time has two attempts, and both are visible. The output of the second attempt is `report for 2026-12-26T09:30:27.706Z`: it received the original due time, although it started later.

## Tests

**Prerequisites:** Docker, and Node.js 24 or newer. Run `npm ci` first. Stop a running installation with `docker compose down`, because it shares machine-wide limits with the tests.

| Command | Purpose | Duration |
|---|---|---|
| **`npm run test:kill`** | **The kill test** | 4.5 min |
| `npm run test:kill:defect` | Builds seven deliberate defects into copies of the service and verifies that the kill test catches each one | 3.5 min |
| `npm run test:all` | All required tests, including both of the above | 15 min |
| `npm run check` and `npm test` | Formatting, type check and build; unit tests | Seconds |
| `npm run chaos -- --seconds 60 --seed 123` | Kills the service, stops the database and changes schedules at random. Not part of `test:all` | About 1.5 min |

Durations are approximate, from an earlier run on a Mac with Docker Desktop. Slower machines need longer.

**What [the kill test](test/kill/kill.test.ts) verifies:**

- A run that is killed twice completes on its third attempt, always with the same key.
- After its success is visible, that run does not start again while the test watches, and the schedule continues with its next due times.
- After 20 kills at random moments, every start belongs to an attempt in the history. This part cannot detect work that is lost before it is started or shown anywhere. Other tests cover specific cases of that.

**The evidence is a file that only the commands write.** The test compares the history with it, so the service's own history is never the only proof that a command ran.

**Reading the results:**

- A fixed test that reports `inconclusive` fails. The situation it was meant to check did not occur, usually because the machine was too slow.
- One limit only produces a warning: 17 seconds for a healthy command while another one keeps crashing the service ([rationale](DESIGN.md#crash-loops-q08)).
- Chaos mode ends with `PASS` (exit code 0), `FAIL` (1), `ERROR` (2) or `INCONCLUSIVE` (3). On GitHub, `INCONCLUSIVE` is only a warning ([definitions](docs/decisions/q13-failure-checks.md#what-we-will-do)).

[GitHub Actions](.github/workflows/ci.yml) runs all of this on every push, in parallel jobs, with chaos mode fixed to seed 1.

## The API

Requests and responses are JSON, except for `/metrics`, which uses the Prometheus text format. All timestamps are in UTC. Request bodies are limited to 1 MiB. Requests without a body, such as a pause, must not send `Content-Type: application/json`.

| Request | Purpose |
|---|---|
| `POST /schedules` | Create a schedule ([fields](#creating-a-schedule)). Responds with 201 |
| `GET /schedules` | List all schedules that are not deleted |
| `GET /schedules/{id}` | Read one schedule, including a deleted one |
| `POST /schedules/{id}/pause`<br>`POST /schedules/{id}/resume` | [Pause or resume](docs/api.md#pause-resume-and-delete) |
| `DELETE /schedules/{id}` | Delete permanently. The history is retained |
| `GET /schedules/{id}/history` | Runs and skipped due times, newest first. `limit` is 1 to 100, 20 by default. For older entries, pass `nextCursor` as `cursor` until it is `null` |
| `GET /schedules/{id}/history/{dueAt}/attempts/{number}/output` | The end of the output of one attempt, with `dueAt` and `number` as shown in the history |
| `GET /export`<br>`POST /import` | [Export and import](docs/operations.md#export-and-import) |
| `GET /healthz`<br>`GET /metrics` | [Health and metrics](docs/operations.md#access-health-and-metrics) |

### Creating a schedule

A schedule requires `command` and exactly one of `intervalSeconds` and `cron`. Unknown fields are rejected.

| Field | Accepted values | Default |
|---|---|---|
| `command` | Text for `/bin/sh`, not blank | Required |
| `intervalSeconds` | 1 to 1,000,000,000 | – |
| `cron` | [Five numeric fields](docs/api.md#when-a-schedule-is-due) | – |
| `timezone` | `UTC` or a name such as `Europe/Berlin`. Applies to `cron`; accepted for an interval, but without effect | `UTC` |
| `name` | Any text without NUL characters, for display only | None |
| `env` | Environment variables, for example `{"REGION":"eu"}`. Values are strings. Names consist of ASCII letters, digits and `_`, and do not start with a digit. The prefix `SCHEDULER_` is reserved | `{}` |
| `workingDirectory` | An absolute path in the container | `/data`. Leave the field out; it is then shown as `null` |
| `retries` | 0 to 5 | 0 |
| `timeLimitSeconds` | 1 to 86,400 | 3,600 |

For example, every weekday at 02:30 in Berlin, with two retries:

```json
{
  "name": "nightly report",
  "command": "echo \"$REGION: report for $SCHEDULER_DUE_TIME\"",
  "cron": "30 2 * * 1-5",
  "timezone": "Europe/Berlin",
  "env": { "REGION": "eu" },
  "retries": 2
}
```

### Errors and safe retries

Errors have the form `{"error":{"code":"invalid_request","message":"...","field":"cron"}}`. Clients should rely on `code`, not on the text.

**After `503` with `database_unavailable`, or when no response arrives, it is unknown whether the change was saved.** A creation or an import is safe to repeat only if the first request already had an `Idempotency-Key` header. Use a new key for each intended change, and repeat the request with **the same key and an identical body**:

```sh
BODY='{"name":"cleanup","command":"echo done","intervalSeconds":3600}'
curl -i "$URL/schedules" \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: create-cleanup-1' \
  --data-binary "$BODY"
```

However often this request is repeated, it creates at most one schedule. Once that is saved, every repeat receives the original response. Without the header, a repeat can create a second schedule. Pause, resume and delete need no key, but repeat a pause or a resume only if you still want that state: it also undoes what someone else has sent in the meantime. [Details](docs/api.md#creating-a-schedule-safely)

The [API reference](docs/api.md) covers all run states, error codes, the rules for cron and clock changes, retries, and pause and resume.

## Writing commands

- **Idempotency key and due time** are in `SCHEDULER_IDEMPOTENCY_KEY` and `SCHEDULER_DUE_TIME`, and are the same for every attempt of the same run. If a repeat would do harm, use the key to detect it. Use the due time instead of the current time, because a run can start late.
- **Environment:** commands run in the service's container, in a shell, each schedule under its own unprivileged user. Files belong in `/data`, which all commands share.
- **Available programs:** the image is `node:24-bookworm-slim`, with a shell, the usual Debian tools, Perl and Node.js, but without `curl`, `git` or Python. Add what you need to the [Dockerfile](Dockerfile), or place it in `/data`.
- **Time limit:** an attempt is killed after one hour, unless the schedule sets `timeLimitSeconds`.
- **Background processes:** when a command ends, all processes it left behind are ended too. If that fails, the schedule is reported as blocked, and its next run waits.

See [what a command can rely on](docs/api.md#what-a-command-can-rely-on).

## Security model

**Authentication is not implemented. Whoever can reach the API can run commands in the container.** Callers and commands are trusted.

- **Network:** the port is published only on `127.0.0.1` of the host.
- **Requests from websites:** the API accepts only IP addresses, `localhost`, `host.docker.internal` and `scheduler` as `Host`, and rejects requests whose `Origin` does not match it ([rules](docs/api.md#which-requests-are-accepted)). This mitigates DNS rebinding and cross-site requests that would change something. It is neither authentication nor complete protection in the browser: a cross-site `GET` without `Origin` is still answered, and any local program can use the API.
- **Commands can modify the database.** They can reach PostgreSQL, and its credentials are in `compose.yaml`, so a command could deliberately change the execution history. The guarantee assumes that none does. Run only commands you trust.

## What I did not finish

All functionality requested in the assignment is implemented. These limitations remain:

| Limitation | Details |
|---|---|
| **A healthy command can starve during a crash loop** | While another command keeps crashing the service, it can take an operator to end this. [What to do](docs/operations.md#when-the-service-keeps-crashing) |
| **Slower startup at large scale** | The service responds with 503 until recovery is complete. With 29,999 schedules, the maximum, that took, for example, 9 seconds with a quarter of a processor, and 52 seconds with a tenth each for service and database. Recording all interruptions must also fit into one 5-second transaction; the slowest case measured took 4.1 seconds. [Measurements](docs/evidence/q14-many-schedules/README.md) |
| **Single instance only** | If a second instance takes over by mistake, commands of both can overlap for a while. Until the old one notices the loss, it can even start another command, in rare cases one that has already succeeded. It starts nothing once its last proof of ownership is 2 seconds old, unless its process or the machine is suspended at the wrong moment. With a single instance, briefly losing the lock unnoticed repeats nothing. [Details](docs/decisions/q08-2-stopping-and-outages.md#how-long-a-proof-of-ownership-counts) |
| **No authentication, no history expiry** | Anyone with access to the port has full control. The history is kept indefinitely and grows without limit. Both were left out on purpose |
| **Limited isolation between commands** | Each schedule has its own system user, but all share memory, processor, disk, network and access to the database. One command can slow down or harm the others |
| **Long commands untested in a crash loop** | The crash-loop tests use commands of up to 10 seconds. For commands that run for hours, there are only calculations |
| **Limited platform coverage** | Tested on one Mac with Docker Desktop, and on native Linux only by [CI](.github/workflows/ci.yml). Not tested with rootless Docker, remapped users or SELinux |

**What I would do next,** in this order:

1. **Authentication and authorization.** Restrict who can
   create, manage and execute commands before allowing
   multiple users to access the service.

2. **Stronger command isolation.** Isolate command execution
   from the scheduler and its database, enforce per-command
   resource limits and apply least-privilege database access.

3. **Crash-loop resilience.** Investigate how to prevent
   repeatedly crashing commands from starving healthy
   schedules while preserving the execution guarantee.

4. **Recovery at scale.** Remove the remaining dependency
   on a single recovery transaction completing within
   five seconds, while preserving correctness.

5. **History retention.** Introduce configurable retention
   policies to keep storage growth under control.

### Beyond the current scope

**High availability.** If deployment requirements change,
I would explore an active-passive architecture with automatic
failover, building on the existing PostgreSQL ownership lock
and fencing mechanisms. The main challenge would be preventing
overlapping command execution during network partitions
and ownership transitions.

[DESIGN.md](DESIGN.md#known-limits) describes further limits.

## Time spent

Approximately 6 hours of personal involvement, including
architectural decisions, AI agent coordination, code review
and verification. Autonomous AI agent execution time is excluded.

## Documentation

| Document | Contents |
|---|---|
| [DESIGN.md](DESIGN.md) | Architecture, the guarantee and its cost, every decision with its rationale, rejected designs, and a map of the code |
| [API reference](docs/api.md) | Details for writing clients and commands |
| [Operations](docs/operations.md) | Crash loops, outages, updates, moving schedules, metrics, disk usage |
| [Working with AI](llm-log/README.md) | How this project was built with AI agents: selected decisions, the logs, and the [index](llm-log/commits.md) from prompts to commits |
| [Decisions](docs/decisions/) and [evidence](docs/evidence/README.md) | The full reasoning, experiments and measurements |
| [Glossary](GLOSSARY.md) | Terminology |

## Third-party notices

Older commits contain a small Linux program that includes parts of the GNU C Library, licensed under the GNU Lesser General Public License. It belonged to one experiment, and neither the current version nor the service contains it. [Notice, license and how to obtain the source](docs/evidence/q08-crash-loop/measured/results/memory/glibc-notice/README.md).
