# Export and import (Q12)

## What was proposed

- **IDs:** keep the old ones, or create new ones (chosen).
- **State after the import:** as exported, active, or paused (chosen).
- **A file with a mistake:** import the rest, or nothing (chosen).

## What we will do

**`GET /export`** returns one JSON document with a format version and the definitions of all schedules that aren't deleted. It has no IDs, history, open work or user numbers.

**`POST /import`** takes this document and creates **new schedules with new random IDs, all paused.**

- **All or nothing.** One wrong entry rejects the document, and the error names the entry. An empty list is valid and creates nothing.
- **At most 1 MiB.** A larger body gets 413. Checking an import of about 17,000 cron schedules holds up everything else in the service for about 2 s [M]. That is accepted, because an import is rare and deliberate. The service doesn't lose its ownership of the database only because it was held up: since `4d1f35e` it reads an answer that has already arrived before it gives up.
- **An export can be larger than an import may be,** because it writes out all defaults. In one calculated case, 12,000 schedules came in with 0.4 MiB and went out with 1.1 MiB. Such a file has to be split. A single schedule close to the limit can also grow beyond it. Then the fields that have their default have to be left out.
- **The rhythm of an interval starts at the import,** like at any creation.
- **A repeat and a second import are different things.** With the same [`Idempotency-Key`](q11-http-contract.md) and the same bytes, the original answer comes back and nothing is created. With a new key or none, the same document creates independent copies.
- **Each environment has its own identities.** The key of a run contains the ID of the schedule. With new IDs, a receiver never mistakes the work of one environment for the work of the other.

**Unfinished work stays where it is.** There is no automatic move and no handover between two running environments. The [README](../../README.md#export-and-import) describes how to move by hand.

## Why

The lead engineer approved new IDs, paused schedules, all or nothing, the limit of 1 MiB and leaving history and open work behind, and excluded any automatic migration.

The team's analysis:

- With the old ID, two environments would use the same key for the same due time. A receiver that recognizes repeats would then drop the work of one of them.
- Active schedules would run in both environments as soon as the import is done, before anyone has looked.

**Limitations we accept**
- Every imported schedule has to be resumed on its own.
- **If original and copy are both active, both run,** with different keys. No receiver can recognize this as a repeat.
- A definition says nothing about its surroundings: programs in the container, files in `/data`, working directories, the owner of files, time zone data, and the settings of the service. They have to be prepared at the destination.
- **The document contains environment variables in plain text,** possibly secrets.

Evidence: [analysis](../evidence/review-archive/q12/import/README.md), on paper. Nothing has been tested yet.

## How it will be checked

On the real service: one wrong entry among many leaves nothing behind. A lost answer to an import is repeated with the same key, and the same document is imported with another key. Imported schedules start nothing until they are resumed. Two separate environments import the same document, and the keys that their commands see never match.
