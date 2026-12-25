# T011 Pause and resume

**Objective:** after a confirmed pause nothing of this schedule starts, and nothing it owes gets lost.

**Decisions:** [Pause, resume and delete](../../DESIGN.md#pause-resume-and-delete-q05), all tables for pause and resume, [ADR 0005](../adr/0005-pause-holds-owed-work-delete-ends-it.md), [V1 and V4](mandatory-checks.md).

**Needs:** T010.

**Constraints**
- `POST /schedules/:id/pause` and `/resume` (names provisional until Q11). The answer comes only after the change is saved.
- The request takes its turn with decisions and launches of the same schedule. A launch that was decided earlier has happened before the confirmation, or doesn't happen.
- Repeating a request that is already in effect changes nothing.
- A due time at exactly the moment of the pause or resume is skipped.
- Skipped due times name the pause as the reason. Those before the pause have their own entry.
- If the request can't be confirmed, the answer says so. It never claims success.

**Acceptance criteria**
1. **V1:** pause while a command runs, kill, restart. The occurrence stays open and is shown as interrupted and held. Nothing starts until the resume. Then it runs again with the same due time and key, before newer due times.
2. **V4:** the first answer after that restart shows the attempt as interrupted.
3. A command that runs during the pause may finish, and its result is saved. A failure keeps its planned retry, which waits for the resume.
4. A short pause during the wait for a retry changes nothing about its time. A long one, requested twice, with a restart and two due times in it: no start until the resume, then the retry with the same key, then the next due time in the original rhythm.
5. An accepted occurrence without an attempt survives a pause.
6. 200 pauses and resumes at random moments next to a fast schedule: no start in the file of the command after a confirmation and before the next resume was sent. Allow for the short time between launch and first line, as described in `DESIGN.md`.

**Tests:** criteria from outside. Show once that the test for V1 catches the built-in defect.

**Not included:** deletion (T012), pausing during a crash loop (Q08).

**Definition of Done:** as in T002.
