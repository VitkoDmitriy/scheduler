# T029 The API refuses foreign hosts and origins

**Status:** DONE. Approved by the lead engineer on 26 December 2026 (`llm-log/architect.md`, entry 1628), decision [Q11-R1](../decisions/q11-http-contract.md#host-and-origin-q11-r1)

**Finding:** the API has no authentication and accepts every `Host`. A website open in a browser on the same machine could get around the same-origin rule with DNS rebinding, and then create schedules and read the export. Confirmed at the service by `architect-review` and `architect-audit` (entries 1625 and 1626). Nobody tried it with a browser.

## What to build

**One check in one place, before anything else is decided or read:** before the 503 of the start, before the body, for every method and every path, also `/healthz`, `/metrics` and paths that don't exist.

1. **`Host`** may name an IP address (IPv4, or IPv6 in brackets), `localhost`, `host.docker.internal` or `scheduler`, the name of the service in Compose. With any port or none, upper and lower case alike. An IP address needs no list, because DNS rebinding needs a name. `X-Forwarded-Host`, `Forwarded` and the like are never looked at.
2. **`Origin`,** if there is one, has to be the origin of the request itself: `http://` and the checked `Host` with its port. Compare normalized origins, so that port 80 and no port are the same. No setting for it.
3. **Answers** in the usual form:

| Situation | Answer |
|---|---|
| `Host` names something else | 403, new code `host_not_allowed` |
| `Origin` is `null` or another origin, also `https` or another port | 403, new code `origin_not_allowed` |
| `Host` is missing, empty or can't be read (user part, path, spaces, wrong port or address) | 400 `invalid_request`. What Node.js already refuses by itself stays as it is |
| `Origin` can't be read, or is more than an origin | 400 `invalid_request` |

The message says what is allowed. It doesn't repeat the header.

**Not included:** settings, dependencies, CORS headers, login, `Sec-Fetch-*`, changes of Compose or of anything outside `src/http/`.

## Checks

On a real server, over HTTP. `fetch` sets its own `Host`, so use `node:http` or a socket.

| Situation | Expected |
|---|---|
| `127.0.0.1`, `localhost`, `LOCALHOST`, `[::1]`, `host.docker.internal`, `scheduler`, another IPv4 and IPv6 address, each with a port, without, and with another port than the one that the service listens on | As before |
| Foreign names, also those that only look right: `localhost.example.com`, `127.0.0.1.example.com`, `scheduler.example.com`, `example.com:3000` | 403 |
| Unreadable `Host` | 400 |
| A foreign `Host` with a harmless `X-Forwarded-Host`, and the other way round | Only `Host` counts |
| `Origin` equal to the `Host`, also with the default port on one side only, and with IPv6 | As before |
| `Origin` with another name, port or scheme, `localhost` against `127.0.0.1`, `null` | 403 |
| Unreadable `Origin`, several, one with a path | 400 |
| No `Origin` | As before |
| **Real service in Compose:** through the published port of the test, from another container with the name `scheduler`, and with the current IP address of the container | As before |
| **Real service, nothing changes:** creation, import, pause, resume and deletion with a foreign `Host`, and the same with a foreign `Origin` | 403, and afterwards the schedules, their state and the history are exactly as before |
| While the service isn't ready | A foreign request gets 403, not 503 |

**Deliberate defects,** shown once, not committed: the check of `Host` is missing, the check of `Origin` is missing, the check runs only for `POST`, a comparison by the beginning or the end of the name.

All existing tests stay unchanged.

## Result

- **Commits:** `f1d649e` the change, `a8461d1` more tests, `cf4f76a` the merge.
- **Review:** `reviewer-correctness`, accepted. No bypass with about 60 raw requests. Its one gap in the tests, a connection that stays open, is closed by the second commit (`llm-log/architect.md`, entries 1632 and 1636).
- **Complete run** by `architect` on `0fc8abb`, each part in a fresh clone, first run: check, 147 unit tests, 168 integration tests, 4 of 4 kill tests, 7 of 7 deliberate defects caught, chaos mode 60 s with seed 1. The healthy command next to a crash loop took 18.01 s instead of 17, which is the [approved warning](../evidence/q08-crash-loop/integrated/README.md#why-run-2-missed-the-limit). With `a8461d1`, which changes only unit tests, there are 148.
- **Refused now:** the name or ID of a container as `Host`, and a domain of its own on a reverse proxy.
