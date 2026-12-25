# T012 Delete

**Objective:** after a confirmed deletion nothing of this schedule ever starts again, and its history stays readable.

**Decisions:** [Pause, resume and delete](../../DESIGN.md#pause-resume-and-delete-q05), all tables for deletion, [Q02-R2](../../DESIGN.md#execution-guarantee-q02).

**Needs:** T011.

**Constraints**
- `DELETE /schedules/:id`. Repeating it changes nothing and is confirmed again. A pause or resume afterwards is refused with 409.
- A running command may finish, and its result is saved. No retry and no recovery follows.
- The occurrence ends with what is known: success, failed, unknown or not started. The history names the deletion as the reason why nothing followed.
- If nothing runs, the occurrence ends in the same transaction as the deletion.
- The schedule is gone from the list. Reading it and its history by ID still works. ID and user number are never used again.

**Acceptance criteria**
1. Deleted while a command runs, then killed: no start ever again, the attempt is interrupted, the occurrence unknown.
2. Deleted while a command runs that then fails: the failure is saved, no retry.
3. Deleted while a retry waits: failed, with the deletion as the reason. Deleted before a first attempt: not started.
4. Deletion and resume at the same moment: always deleted.
5. The process of a deleted schedule keeps its place until its clean-up is confirmed.

**Tests:** criteria from outside, each watched past the next two due times.

The history of a deleted schedule is never removed (Q10).

**Definition of Done:** as in T002.
