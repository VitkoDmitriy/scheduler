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

**Access:** the port is published only at `127.0.0.1` of the machine. Inside the container and its network the service listens everywhere, so commands can reach it too. There is no login. Whoever reaches the port can run commands in the container.

**`/healthz`** answers 200 if the service is ready and reached the database within a second, otherwise 503 with the reason. It doesn't look at schedules, so a failing command never makes the service unhealthy. Docker doesn't restart the service because of it.

**`/metrics`** in the Prometheus text format, without a label per schedule, so that the number of series doesn't grow with the schedules: attempts by outcome, skipped due times, recoveries, places in total and taken, waiting work and the age of the oldest, number of blocked schedules, database reachable. **Which schedule is blocked, why and since when** is in the list of schedules.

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
