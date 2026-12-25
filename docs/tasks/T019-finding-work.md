# T019 Finding due work: prompt, and no busy loop

**Objective:** the loop from T004 stays as it is approved now, every 200 ms and at once after a change. What is missing is the proof, and perhaps one or two wake-ups.

**Decision:** [Finding due work](../../DESIGN.md#finding-due-work-q15).

**Needs:** T018. After T024 in practice, because all of them change `src/engine.ts`.

**Work**
1. In `src/engine.ts`, 200 ms is no longer provisional. Correct the comment.
2. Go through every change that can allow a start, and check that it wakes the loop: a due time accepted, a result saved, a place free, a schedule resumed, ownership certain again. **To check:** in `#advance`, a place that was only reserved is given back without a wake-up. If a pause or a deletion came between, others wait up to 200 ms for a free place.
3. **No wake-up after an error,** and none if nothing changed. Otherwise a database that is away, or a due time that can't be accepted, turns the loop into a busy loop.
4. The two tests below.

**Constraints:** no notifications, no second loop, no timer for each schedule, no new setting. If the code is already right, change only the comment and add the tests.

**Acceptance criteria**

| Test | Defect to build in once |
|---|---|
| All places are taken by long commands, further schedules are due, one waits for its retry, one is blocked if that is cheap to set up. For 5 s, the transactions counted by PostgreSQL (`pg_stat_database`) stay within twice those of an idle service | The loop asks again at once as long as something is due |
| Places are taken, others wait. 20 commands end one after the other, and the next one starts. Judge the median of the delays, not each one. Set the limit from a measurement, clearly below the 100 ms that waiting for the regular look would give on average | A place becomes free without a wake-up |

Extend `places.test.ts` if it already builds the situation. The large history needs no test of its own, [it was measured](../evidence/q15-finding-work/README.md).

**Not included:** sleeping until the next known moment.

**Definition of Done:** as in T002.
