import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, waitUntil, type Json } from './compose-project.ts';

const TIMED_OUT = {
  reason: 'decision_timed_out',
  detail:
    'the last decision was not saved in time. An earlier transaction still held the schedule, or its own took too long',
};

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

describe('refused decisions while only one place is free', () => {
  let project: ComposeProject;
  before(async () => {
    project = await ComposeProject.create(
      'test/integration/compose.observer.yaml',
      'test/integration/compose.two-places.yaml',
    );
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
  });
  after(() => project.remove());

  test('a healthy schedule gets the place, and the refused ones follow when it ends', async () => {
    const create = (command: string, intervalSeconds: number) =>
      project.createSchedule({ command, intervalSeconds });
    const NOTE = 'echo "$SCHEDULER_DUE_TIME $SCHEDULER_IDEMPOTENCY_KEY" >> /data/';
    const blocker = await create('while ! [ -e /data/free ]; do sleep 0.05; done', 1);
    const isRunning = async () => (await project.history(blocker.id))[0]?.state === 'running';
    await waitUntil('one place is taken', isRunning);

    // More of them than free places, and all of them have waited longer than the healthy one.
    const NAMES = ['a', 'b', 'c', 'locked'];
    const unstarted = await Promise.all(NAMES.map((name) => create(NOTE + name, 3)));
    const unaccepted = await create(`${NOTE}unaccepted`, 3);
    const refuse = (table: string, ids: string[]) =>
      `alter table ${table} add constraint refuse_${table}
        check (schedule_id not in ('${ids.join("','")}')) not valid;`;
    const ids = unstarted.map(({ id }) => id);
    await project.sql(refuse('attempts', ids) + refuse('occurrences', [unaccepted.id]));
    const refused = [...unstarted, unaccepted];
    const readRefusals = () =>
      Promise.all(
        refused.map(async ({ id }) => (await project.get(`/schedules/${id}`)).body.refusedDecision),
      );
    await waitUntil('all are refused', async () => !(await readRefusals()).includes(null));
    const refusals = await readRefusals();
    // The database does not even get to the refusal of these two: somebody else has locked them. One
    // waits for its start, the other one for the acceptance of its due time.
    const release = await project.holdTransaction(
      `select from schedules where id in ('${ids.at(-1)}', '${unaccepted.id}') for update`,
    );
    const lockedToo = refusals.map((refusal, index) =>
      index < 3 ? refusal : { ...refusal, ...TIMED_OUT },
    );
    const showIt = async () =>
      (await readRefusals()).slice(3).every(({ reason }) => reason === TIMED_OUT.reason);
    await waitUntil('the locked ones show it', showIt, 20_000);

    const healthy = await create(`${NOTE}healthy`, 1);
    const countSuccesses = async () =>
      (await project.history(healthy.id)).filter(({ state }) => state === 'succeeded').length;
    await waitUntil('three healthy runs', async () => (await countSuccesses()) >= 3, 15_000);
    // They are tried again, but not all the time.
    const countTries = async () =>
      (await project.compose('logs', '--no-color', 'scheduler')).split('could not be advanced')
        .length;
    const [from, triesBefore] = [Date.now(), await countTries()];
    await sleep(5_000);
    const [seconds, tries] = [(Date.now() - from) / 1_000, (await countTries()) - triesBefore];
    assert.ok(tries >= 3, 'each of them keeps its chance');
    assert.ok(tries <= ids.length * (seconds + 1), `${tries} tries in ${seconds} s`);
    assert.deepEqual(await readRefusals(), lockedToo, 'none could be decided all the time');
    const [locked] = await project.history(ids.at(-1) ?? '');
    assert.deepEqual([locked?.state, locked?.waiting.reason], ['waiting', TIMED_OUT.reason]);
    const { body: late } = await project.get(`/schedules/${unaccepted.id}/history`);
    assert.deepEqual([late.entries, late.awaiting.refusedDecision], [[], lockedToo.at(-1)]);
    assert.equal((await project.get(`/schedules/${healthy.id}`)).body.refusedDecision, null);
    assert.ok(await isRunning(), 'the other place was taken all the time');

    await release();
    await project.sql(
      ['attempts', 'occurrences']
        .map((table) => `alter table ${table} drop constraint refuse_${table};`)
        .join(' '),
    );
    // The healthy one goes on every second. Nevertheless, everyone gets the place now.
    for (const [index, { id, createdAt }] of refused.entries()) {
      const name = NAMES[index] ?? 'unaccepted';
      const first = new Date(Date.parse(createdAt) + 3_000).toISOString();
      await waitUntil(`the run of ${name}`, async () => {
        return (await project.history(id)).some(({ state }) => state === 'succeeded');
      });
      assert.equal((await project.get(`/schedules/${id}`)).body.refusedDecision, null);
      const starts = await project.readLedger(name);
      const [start] = starts;
      assert.equal(starts.filter(([due]) => due === start?.[0]).length, 1, `${name} ran once`);
      // What was accepted before is still owed. Of the others, only the latest one runs.
      if (id !== unaccepted.id) assert.deepEqual(start, [first, `${id}/${first}`]);
    }
  });
});

describe('whoever cannot start goes to the end of the queue', () => {
  let project: ComposeProject;
  let blocker: Json;
  before(async () => {
    project = await ComposeProject.create(
      'test/integration/compose.observer.yaml',
      'test/integration/compose.two-places.yaml',
    );
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
    blocker = await create('sleep 600', 1);
    await waitUntil('one place is taken', () => is(blocker, 'running'));
  });
  after(() => project.remove());

  const create = (command: string, intervalSeconds: number) =>
    project.createSchedule({ command, intervalSeconds });
  const is = async ({ id }: Json, state: string) =>
    (await project.history(id)).some((entry) => entry.state === state);
  const remove = async (schedules: Json[]) => {
    for (const { id } of schedules) await project.request('DELETE', `/schedules/${id}`);
  };
  /** Takes the last place until all of them are waiting for it. Returns what frees it again. */
  const takeLastPlace = async (name: string) => {
    const last = await create(`until [ -e /data/${name} ]; do sleep 0.05; done`, 1);
    await waitUntil('no place is left', () => is(last, 'running'));
    await remove([last]);
    return () => project.giveSign(name);
  };

  test('four that fail slowly do not keep a healthy one from its turn', async () => {
    const freePlace = await takeLastPlace('free-1');
    const refused = await Promise.all([1, 2, 3, 4].map(() => create('true', 1)));
    for (const one of refused) await waitUntil('it waits', () => is(one, 'waiting'));
    const healthy = await create('true', 1);
    await waitUntil('the healthy one waits', () => is(healthy, 'waiting'));

    // Each start of the four fails after half a second, when the service gives up the lock. So the
    // first one may be tried again before the last one has failed.
    const ids = refused.map(({ id }) => `'${id}'`).join(', ');
    const release = await project.holdTransaction(
      `select from schedules where id in (${ids}) for update`,
    );
    try {
      await freePlace();
      const readStandstills = () =>
        Promise.all(
          refused.map(
            async ({ id }) => (await project.get(`/schedules/${id}`)).body.refusedDecision,
          ),
        );
      const showIt = async () => !(await readStandstills()).includes(null);
      await waitUntil('all four show it', showIt, 20_000);
      const standstills = await readStandstills();
      await waitUntil('a healthy run', () => is(healthy, 'succeeded'), 20_000);
      for (const one of refused) assert.equal(await is(one, 'succeeded'), false, 'still locked');
      for (const { since, ...shown } of standstills) {
        assert.deepEqual(shown, TIMED_OUT);
        assert.ok(Date.parse(since) <= Date.now(), since);
      }
      assert.deepEqual(await readStandstills(), standstills, 'since the first one');
      assert.ok(await is(blocker, 'running'), 'the other place was taken all the time');
    } finally {
      await release();
    }
    for (const one of refused) await waitUntil('its run', () => is(one, 'succeeded'), 20_000);
    await remove([...refused, healthy]);
  });

  test('nor does one that fails while each look for work takes longer than its pause', async () => {
    const freePlace = await takeLastPlace('free-2');
    const refused = await create('true', 1);
    await waitUntil('it waits', () => is(refused, 'waiting'));
    const healthy = await create('true', 1);
    await waitUntil('the healthy one waits', () => is(healthy, 'waiting'));

    // Only a look reads the blocker without having locked anything before.
    await project.sql(`
      alter table attempts add constraint refuse_attempts
        check (schedule_id <> '${refused.id}') not valid;
      alter table schedules rename to real_schedules;
      create view schedules as select * from real_schedules where case
        when id = '${blocker.id}' and pg_current_xact_id_if_assigned() is null
        then pg_sleep(1.5) is not null else true end`);
    const isLooking = `select count(*) > 0 from pg_stat_activity where wait_event = 'PgSleep'`;
    // There is a moment between two looks, so asking once is not enough.
    const waitForSlowLook = () =>
      waitUntil('a slow look', async () => (await project.sql(isLooking)) === 't');
    await waitForSlowLook();
    await freePlace();
    await waitUntil('a healthy run', () => is(healthy, 'succeeded'), 20_000);
    assert.equal(await is(refused, 'succeeded'), false, 'still refused');
    await waitForSlowLook();

    await project.sql(`
      drop view schedules;
      alter table real_schedules rename to schedules;
      alter table attempts drop constraint refuse_attempts`);
    await waitUntil('its run', () => is(refused, 'succeeded'), 20_000);
  });
});
