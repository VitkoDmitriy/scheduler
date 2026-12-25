import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, waitUntil, type Json } from './compose-project.ts';

describe('a decision that the database refuses again and again', () => {
  let project: ComposeProject;
  before(async () => {
    project = await ComposeProject.create('test/integration/compose.observer.yaml');
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
  });
  after(() => project.remove());

  test('the schedule shows it as long as it lasts, and nobody else is affected', async () => {
    const INTERVAL_MS = 10_000;
    const create = (ledger: string) =>
      project.createSchedule({
        command: `echo "$SCHEDULER_DUE_TIME" >> /data/${ledger}`,
        intervalSeconds: INTERVAL_MS / 1_000,
      });
    const unaccepted = await create('unaccepted');
    const unstarted = await create('unstarted');
    const paused = await create('paused');
    const other = await create('other');
    const read = async (path: string): Promise<Json> => {
      const { status, body } = await project.get(path);
      assert.equal(status, 200, path);
      return body;
    };
    const readRefusal = async (id: string) => (await read(`/schedules/${id}`)).refusedDecision;
    // Only a preparation: some rule of the database that the service breaks.
    const refuse = (table: string, ...ids: string[]) =>
      `alter table ${table} add constraint refuse_${table}
        check (schedule_id not in ('${ids.join("','")}')) not valid;`;
    await project.sql(
      refuse('occurrences', unaccepted.id, paused.id) + refuse('attempts', unstarted.id),
    );

    const isEarly = Date.now() < Date.parse(unaccepted.createdAt) + INTERVAL_MS;
    assert.ok(isEarly, 'inconclusive: the preparation took too long');

    const refusals = new Map<string, Json>();
    for (const { id, createdAt } of [unaccepted, unstarted, paused]) {
      const due = Date.parse(createdAt) + INTERVAL_MS;
      await waitUntil('the refusal', async () => (await readRefusal(id)) !== null);
      const refusal = await readRefusal(id);
      assert.equal(refusal.reason, 'decision_refused');
      const delay = Date.parse(refusal.since) - due;
      assert.ok(delay >= 0 && delay < 1_500, `since ${delay} ms after the due time`);
      refusals.set(id, refusal);
    }
    await sleep(2_000);
    const waiting = await read(`/schedules/${unaccepted.id}/history`);
    assert.deepEqual(waiting.entries, []);
    assert.deepEqual(waiting.awaiting.refusedDecision, refusals.get(unaccepted.id));
    const [entry] = (await read(`/schedules/${unstarted.id}/history`)).entries;
    assert.deepEqual([entry.state, entry.waiting.reason], ['waiting', 'decision_refused']);

    const { schedules } = await read('/schedules');
    for (const { id, blocked, refusedDecision } of schedules) {
      assert.equal(blocked, null);
      assert.deepEqual(refusedDecision, refusals.get(id) ?? null, 'since the first refusal');
    }
    await read('/healthz');
    const [first] = (await project.history(other.id)).slice(-1);
    assert.equal(first.state, 'succeeded');

    const change = async (id: string, request: string): Promise<Json> => {
      const { status, body } = await project.post(`/schedules/${id}/${request}`, undefined);
      assert.equal(status, 200, request);
      return body;
    };
    // It is active, so this saves nothing, and the refusal goes on.
    const unchanged = await change(paused.id, 'resume');
    assert.deepEqual(unchanged.refusedDecision, refusals.get(paused.id));
    // The resume makes the service look for work at once. An acceptance that only comes after the pause
    // would find nothing to do and hide what is checked here.
    await sleep(500);
    assert.deepEqual(await readRefusal(paused.id), refusals.get(paused.id), 'still the first one');
    assert.equal((await change(paused.id, 'pause')).refusedDecision, null);
    await project.sql(
      ['occurrences', 'attempts']
        .map((table) => `alter table ${table} drop constraint refuse_${table};`)
        .join(' '),
    );
    // The due time is skipped now. Until the next one, nothing is left that could be refused.
    assert.equal((await change(paused.id, 'resume')).refusedDecision, null);
    const { entries, awaiting } = await read(`/schedules/${paused.id}/history`);
    const isBeforeNext = Date.now() < Date.parse(paused.createdAt) + 2 * INTERVAL_MS;
    assert.ok(isBeforeNext, 'inconclusive: the pause took too long');
    assert.equal(awaiting, null);
    assert.deepEqual(
      entries.map(({ type, rule }: Json) => [type, rule.reason]),
      [['skipped', 'paused']],
    );
    assert.equal(await readRefusal(paused.id), null);
    for (const { id } of [unaccepted, unstarted, paused]) {
      await waitUntil('the run', async () => {
        return (await project.history(id)).some(({ state }) => state === 'succeeded');
      });
      assert.equal(await readRefusal(id), null);
    }
  });
});
