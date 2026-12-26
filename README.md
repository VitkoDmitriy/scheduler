# Scheduler

A service that runs shell commands on a cron expression or an interval, and keeps a record of every run. You register commands over HTTP, PostgreSQL holds the state, and everything starts with Docker Compose.

**The guarantee is at-least-once.** Every due time that the service has accepted is run until one attempt is completed and its result is saved. If the service dies in the middle of a run, the run starts again after the restart, with the same key. So a command can run twice, and it can recognize that by the key.

| When this happens | The service does this |
|---|---|
| It is killed while a command runs | The attempt is recorded as interrupted, and the same due time gets a new one |
| It was down for several due times | Only the latest one runs. The others are recorded as skipped, with the reason |
| A command fails | It is recorded as failed, and repeated only if the schedule asks for retries |
| A command takes longer than its period | Two runs of a schedule never overlap. Afterwards only the latest due time runs |
| The database is away | Running commands finish, and their results are saved once it is back. Nothing new starts |

The reasons and the limits of this are in [DESIGN.md](DESIGN.md).

## Quick start

You need Docker with Compose.

```sh
docker compose up -d
until curl -sf http://127.0.0.1:3000/healthz; do sleep 1; done
```

If port 3000 is taken, put `SCHEDULER_PORT=3100` or another one before each command of Docker, and use it in the addresses. Then create a schedule that runs every 15 seconds:

```sh
curl -X POST http://127.0.0.1:3000/schedules \
  -H 'Content-Type: application/json' \
  --data-binary '{"name":"report","command":"echo \"report for $SCHEDULER_DUE_TIME\"; sleep 8","intervalSeconds":15}'
```

The answer contains its `id`. After about 25 seconds, the first run is in the history:

```sh
curl http://127.0.0.1:3000/schedules/<id>/history
```

`docker compose logs -f scheduler` shows the log. `docker compose down` stops everything and keeps the data, `docker compose down --volumes` also deletes the data.

## See it recover from a kill

Kill the service while the command from above is running, and start it again:

```sh
docker compose kill scheduler && docker compose up -d
```

This is a real answer of `GET /schedules/<id>/history`. The service was killed 2 seconds after the first start, and the example leaves out some fields:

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

One due time, two attempts, and both are visible. What the second one has printed is at `/schedules/<id>/history/2026-12-26T09:30:27.706Z/attempts/2/output`: `report for 2026-12-26T09:30:27.706Z`. It got the original due time, although it started later.

## Tests

You need Docker, and Node.js 24 or newer. Run `npm ci` first, and stop a running installation, because both would share limits of the machine.

| Command | What it does | Took |
|---|---|---|
| **`npm run test:kill`** | **The kill test** | 3.5 min |
| `npm run test:kill:defect` | Builds seven deliberate defects into copies of the service, and shows that the kill test catches each one | 3 min |
| `npm run test:all` | All tests, including both above | 14.5 min |
| `npm run check` | Format, types and build | Seconds |
| `npm run chaos -- --seconds 60 --seed 123` | Kills the service, stops the database and changes schedules at random. Not part of `test:all` | About 1.5 min |

The times are single runs on a Mac with Docker Desktop. A slower machine needs longer.

**What [the kill test](test/kill/kill.test.ts) shows:** a run that is killed twice is completed at its third attempt, always with the same key. A run whose success is visible never starts again, and the schedule goes on with its next due times. A second test kills the service 20 times at random moments and then compares every start with the history. **The judge is a file that only the commands write,** so a wrong history can't hide a broken promise.

- A test that says `inconclusive` still fails. The machine was too slow for the situation that it wanted to check.
- One limit only gives a warning: 17 seconds for a healthy command while another one keeps crashing the service. [Why](DESIGN.md#crash-loops-q08).
- The chaos mode ends with `PASS` (exit code 0), `FAIL` (1), `ERROR` (2) or `INCONCLUSIVE` (3). [What they mean](docs/decisions/q13-failure-checks.md#what-we-will-do).

[GitHub](.github/workflows/ci.yml) runs all of this on every push, with the parts side by side.

## The API

Requests and answers are JSON, except `/metrics`, which is text for Prometheus. All times are in UTC. A body can have up to 1 MiB. Requests without a body, such as a pause, must not have the header `Content-Type: application/json`.

| Request | What it does |
|---|---|
| `POST /schedules` | Creates a schedule, see below. Status 201 |
| `GET /schedules` | All schedules that aren't deleted |
| `GET /schedules/<id>` | One schedule, also a deleted one |
| `POST /schedules/<id>/pause`, `POST /schedules/<id>/resume` | [Pause and resume](docs/api.md#pause-resume-and-delete) |
| `DELETE /schedules/<id>` | Deletes it for good. Its history stays |
| `GET /schedules/<id>/history` | Runs and skipped due times, newest first. `?limit=` from 1 to 100, 20 by default. For older ones, pass on `nextCursor` as `?cursor=` until it is `null` |
| `GET /schedules/<id>/history/<dueAt>/attempts/<number>/output` | The end of the output of one attempt. `dueAt` and `number` as the history shows them |
| `GET /export`, `POST /import` | [Export and import](docs/operations.md#export-and-import) |
| `GET /healthz`, `GET /metrics` | [Health and metrics](docs/operations.md#access-health-and-metrics) |

**A new schedule** needs `command` and exactly one of `intervalSeconds` and `cron`. Unknown fields are refused.

| Field | Value | If it is missing |
|---|---|---|
| `command` | Text for `/bin/sh`, not blank | Required |
| `intervalSeconds` | 1 to 1,000,000,000 | |
| `cron` | [Five fields](docs/api.md#when-a-schedule-is-due) | |
| `timezone` | `UTC` or a name such as `Europe/Berlin`, for `cron`. An interval accepts it too, but it has no effect | `UTC` |
| `name` | Any text without NUL characters, only to be shown | None |
| `env` | Variables for the command, for example `{"REGION":"eu"}`. The values are text. Names have ASCII letters, digits and `_`, and don't begin with a digit. Those that begin with `SCHEDULER_` belong to the service | `{}` |
| `workingDirectory` | An absolute path in the container | `null`. The command then runs in `/data` |
| `retries` | 0 to 5 | 0 |
| `timeLimitSeconds` | 1 to 86,400 | 3,600 |

For example, every weekday at 02:30 in Berlin, with two retries:

```json
{
  "name": "nightly tests",
  "command": "./run-tests.sh",
  "cron": "30 2 * * 1-5",
  "timezone": "Europe/Berlin",
  "env": { "REGION": "eu" },
  "workingDirectory": "/data/tests",
  "retries": 2
}
```

**Errors** look like `{"error":{"code":"invalid_request","message":"...","field":"cron"}}`. After `503` with `database_unavailable` it is unknown whether the change was saved, so repeat the request. For a creation or an import, send a header `Idempotency-Key` from the beginning. Then a repeat creates nothing twice.

The [API details](docs/api.md) have all states of a run, all error codes, safe repeats, the rules for cron and clock changes, retries, and pause and resume.

## Writing a command

- **Its key and due time** are in `SCHEDULER_IDEMPOTENCY_KEY` and `SCHEDULER_DUE_TIME`, the same for each attempt. If a repeat would do harm, use the key to recognize it. Use the due time instead of the clock, because a run can start late.
- **It runs in the container of the service,** in a shell, as a user of its own without special rights. Files go to `/data`, which all commands share.
- **Programs:** the image is `node:24-bookworm-slim`, with a shell, the usual tools of Debian, Perl and Node.js, but without `curl`, `git` or Python. Add what you need to the [Dockerfile](Dockerfile), or put it into `/data`.
- **It ends after an hour,** unless the schedule has another `timeLimitSeconds`. When it ends, everything that it has left in the background is ended too.

[More about this](docs/api.md#what-a-command-can-rely-on).

## What I did not finish

Every function that the assignment asks for is there. These limits remain:

- **A healthy command can starve while another one keeps crashing the service.** Only an operator can end that. [How](docs/operations.md#when-the-service-keeps-crashing).
- **Very many cron schedules on a slow machine can keep the service from getting ready.** At the start, it calculates all due times outside UTC again, within 5 seconds. 29,999 schedules, the most that are possible, took 1.4 seconds in all on the Mac. With a quarter of a processor they never got through.
- **One instance only.** If a second one takes over by mistake, commands of both can overlap for a while. Until the old one notices, normally after about 2 seconds, it can even still start a command, in rare cases one that has already succeeded. With only one, losing the lock unnoticed for a moment repeats nothing.
- **There is no login, and nothing deletes old history.** Both were left out on purpose.
- **Commands share memory, processor, disk and network.** One can slow down or harm the others.
- **Long commands were never tested in a crash loop.** The tests use commands of up to 10 seconds, for hours there are only calculations.
- **Tested on one Mac with Docker Desktop, and on native Linux only by the [CI](.github/workflows/ci.yml) of this repository.** Not with rootless Docker, remapped users or SELinux.

**What I would do next,** in this order: a login, before several people use the service. A limit for the age of the history. A memory limit for each command, so that one can't use up the memory of all. More details are in [DESIGN.md](DESIGN.md#known-limits).

## More documentation

| Document | For |
|---|---|
| [DESIGN.md](DESIGN.md) | The guarantee, every decision with its reasons, dropped designs, and where to find what in the code |
| [API details](docs/api.md) | Whoever writes a client or a command |
| [Operations](docs/operations.md) | Crash loops, outages, updates, moving schedules, metrics, disk space |
| [GLOSSARY.md](GLOSSARY.md) | Words with a fixed meaning |
| [Decisions](docs/decisions/), [evidence](docs/evidence/README.md) | The full reasoning, experiments and measurements |
| [llm-log/](llm-log/commits.md) | All prompts, and which commit came out of each |

## Work of others

Older commits contain a small program for Linux with parts of the GNU C Library, which is under the GNU Lesser General Public License. It belonged to one experiment. The current version and the service don't contain it. [Notice, license, and how to get the source](docs/evidence/q08-crash-loop/measured/results/memory/glibc-notice/README.md).
