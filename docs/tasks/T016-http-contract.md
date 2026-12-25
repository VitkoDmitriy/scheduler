# T016 Request keys and the final form of answers

**Objective:** a client that got no answer to a creation repeats the request and never gets a second schedule.

**Decisions:** [HTTP contract](../../DESIGN.md#http-contract-health-and-metrics-q11). **The table there is part of this ticket.** Repeating pause, resume and delete: [Q05](../../DESIGN.md#pause-resume-and-delete-q05).

**Needs:** T003. The criteria about pause and deletion need T011 and T012. If this ticket comes earlier, add these two tests with those tickets.

**Behavior**
1. `Idempotency-Key` with `POST /schedules`: 1 to 255 visible ASCII characters without a space, otherwise 400. Two headers in one request are refused too.
2. **One transaction:** claim the key, take the user number, create the schedule, save the answer. In this order, so that a repeat uses no number.
3. A repeat answers with the saved status and the saved body, unchanged, and with `Idempotency-Replayed: true`.
4. The kind of request is part of the key. T015 uses the same module for the import.
5. **Errors:** `{ error: { code, message, field? } }`. Codes are fixed and listed in one place. `field` names the wrong field.
6. **Reasons of a status** have a fixed code next to the text, for occurrences, attempts, waiting and skipped due times. The text never claims more than the code. The cause of an interruption stays unknown.

**Constraints**
- Compare a SHA-256 of the **raw bytes of the body,** taken before the JSON is read. No comparison by meaning.
- The database decides about simultaneous requests, through a unique key over kind and `Idempotency-Key`. No lock in memory.
- The second of two simultaneous requests waits under the usual limits (T004). If they expire, the answer is 503, and it is safe to repeat.
- A refused request saves nothing, so the same key works with the corrected body.
- In the code, the header and the key of an occurrence (Q02) have different names. The glossary calls the header the request key.
- The answer in the table of keys is a copy from the moment of the creation. Nothing else reads it.

**Acceptance criteria,** on the real service
1. 20 equal requests at the same moment: one schedule, all successful answers have the same ID and the same bytes.
2. **A lost answer:** a proxy holds back the answer after the COMMIT, the client gives up and repeats. One schedule, the original answer. The same with a kill of the service **before** the COMMIT: the repeat creates one.
3. Same key, other content: 409, nothing created. **The same content with other spaces or another order of the fields: 409 too.**
4. After a restart, a pause and a deletion, the repeat returns the original answer. The paused schedule stays paused, the deleted one stays deleted, and nothing starts.
5. A refused creation leaves the key free. An empty or malformed key gets 400.
6. Without the header, two equal requests create two schedules.
7. When all user numbers are taken, a repeat still gets its original answer.
8. Every kind of error has the form in number 5. Every reason in the API has a code.

**Show once** that the test for number 1 fails if the key is checked before the transaction instead of being claimed in it.

**Not included:** import (T015), health and metrics (T023), a login.

**Definition of Done:** as in T002. The API is final after this ticket, so remove "provisional" where it is mentioned.
