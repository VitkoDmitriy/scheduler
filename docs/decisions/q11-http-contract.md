# HTTP contract, health and metrics (Q11)

## What was proposed

- **Repeating a creation after a lost answer:** only document the risk, let the client send a key of its own (chosen), or require one.
- **When two requests are the same:** the same meaning, or exactly the same bytes (chosen).

## What we will do

**`Idempotency-Key`** is an optional header for `POST /schedules` and `POST /import`. It protects the request. It has nothing to do with the [idempotency key](../../GLOSSARY.md) of an occurrence (Q02), which protects the effects of a command.

| Request with a key | Answer |
|---|---|
| New key | Creates, and saves the key, a fingerprint of the body and the answer in the same transaction |
| Same key, same bytes | **The original answer with the original IDs.** Nothing is created or changed, also after a restart, a pause or a deletion |
| Same key, other bytes | 409, nothing is created. The body is checked first, so an invalid one gets 400 or 413 instead |
| Same key and bytes at the same moment | One creates, the other gets the same answer. If it had to wait too long, it gets 503 and can repeat |
| Refused, for example 400 | Nothing is saved, so the key is still free |
| Empty or malformed key | 400 |

- **The kinds of request are separate:** the same key for a creation and for an import are two keys.
- **Only the bytes of the body count.** JSON isn't compared by meaning. Other spaces, another order of the fields or another way to write a number make it a different request, so it gets 409.
- **The original answer describes the moment of the creation.** A schedule that has been paused or deleted since is shown as it is now by `GET`. A repeated answer carries the header `Idempotency-Replayed: true`.
- **The key is claimed before a user number is taken,** so a repeat uses none and works even when all are taken.
- Keys are kept as long as the database.
- **Without the header, every request creates.** After a lost answer the client can't know whether the schedule exists, and a repeat can create a second one that does all the work twice, with other keys for its runs.

**Pause, resume and delete need no key.** Repeating them changes nothing, as long as nobody has sent the opposite request in between ([Q05](q05-pause-resume-delete.md)).

**Errors** have one form: a fixed code, a sentence for people, and the field if there is one. The reason of a status has a fixed code too, for example `interrupted_cause_unknown`. **The sentence never claims more than the code.**

**Access:** the port is published only at `127.0.0.1` of the machine. Inside the container and its network the service listens everywhere, so commands can reach it too. There is no login. Whoever reaches the port can run commands in the container. Requests with a foreign `Host` or `Origin` are refused, see [below](#host-and-origin-q11-r1).

**`/healthz`** answers 200 if the service is ready and reached the database within a second, otherwise 503 with the reason. It doesn't look at schedules, so a failing command never makes the service unhealthy. Docker doesn't restart the service because of it.

**`/metrics`** in the Prometheus text format, without a label per schedule, so that the number of series doesn't grow with the schedules: attempts by outcome, skipped due times, recoveries, places in total and taken, waiting work and the age of the oldest, number of blocked schedules, database reachable. **Which schedule is blocked, why and since when** is in the list of schedules.

### Host and Origin (Q11-R1)

**Approved on 26 December 2026.** The first version relied on the port being published only at `127.0.0.1`. That keeps out other machines, but not a website that is open in a browser on the same machine. With DNS rebinding, its name can point to `127.0.0.1`, and the browser then treats the service as part of that website. The service accepted every `Host`, so it would have let such a page create schedules and read the export. Whether a browser allows that wasn't tested.

- **`Host`** has to be an IP address, `localhost`, `host.docker.internal` or `scheduler`, the name of the service in Compose. Every port is fine. DNS rebinding needs a name, so addresses need no list. Any other name gets 403 with `host_not_allowed`.
- **`Origin`,** if a request has one, has to match the scheme, name and port of the request itself, otherwise 403 with `origin_not_allowed`. Browsers send it with every request that can change something, other clients usually don't.
- **It comes before everything else,** so a refused request changes nothing. Forwarded headers aren't looked at.

| Option | Result |
|---|---|
| Only describe the gap | Rejected. No risk for the accepted code, but the gap stays open |
| Only check `Host` | Rejected by the lead engineer. A page that knows the ID of a schedule could still pause or resume it |
| **Check `Host` and `Origin`** (chosen) | About one small file, no setting |

**What it isn't:** authentication, or complete protection in the browser. A program on the machine can send any `Host` it likes, and still run commands. **What it costs:** a client that uses another name, for example through a reverse proxy with its own domain, is refused. So is the name of a container instead of that of the service. A proxy that replaces `Host` has to check its public `Host` and `Origin` itself.

**What remains:** `scheduler` and `host.docker.internal` are names that the DNS of a hostile network could answer. A public website alone can't do that. A cross-site `GET` without `Origin` is still answered. It changes nothing, and the browser doesn't show the answer to the website.

**What was checked:** `architect-review` and `architect-audit` confirmed separately at the service that a request with a foreign `Host` could create a schedule. One also read the list of schedules with it, the other the export (`llm-log/architect.md`, entries 1625 and 1626). Whether a browser lets such an attack through depends on its own protections. Nobody tried that. `reviewer-correctness` reviewed the change with about 60 raw requests and found no bypass (entry 1632). [Record](../evidence/q11-trust-boundaries/README.md).

### Commands and the database

**Every command can change the history.** It reaches PostgreSQL in the network of Compose, and the login is in `compose.yaml`. It isn't in the environment of the command, but it isn't a secret either, and it has all rights in the database. `architect-audit` let a command add a false entry to the history and change the number of the owner, which made the service restart.

**The lead engineer accepts this for the assignment.** Commands are trusted, as in [Q07](q07-running-commands.md). **So every guarantee assumes trusted commands and a database that nobody else changes.** Next steps would be a login with fewer rights and a stronger isolation of the commands.

## Why

The lead engineer approved the optional key, the separate kinds of request and the comparison by bytes, and asked for one transaction, the original answer also after a restart, and a clear separation from the key of Q02.

The team's analysis:

- A second schedule by mistake repeats every effect with different keys, so nothing behind it can recognize the repeat. That undoes what Q02 promises.
- Comparing bytes needs no rule for when two JSON texts mean the same.
- **The reviewers disagreed.** `architect-review` wanted a required key, so that nobody forgets it. `architect-audit` wanted it optional, because a simple request should work.

**Limitation we accept:** a client that sends no key gets no protection and no warning.

Evidence: [analysis](../evidence/review-archive/q11/create/README.md), on paper, before the service existed. Since then the integration tests check it on the real service (T016).

## How it will be checked

On the real service: equal requests at the same moment, an answer that is held back and then repeated, the same key with other content and with the same content in other bytes, the same key for a creation and an import, and a repeat after a restart, a pause and a deletion. For access: the port can't be reached under another address of the machine. For health: 503 while the database is away, 200 next to a failing command.
