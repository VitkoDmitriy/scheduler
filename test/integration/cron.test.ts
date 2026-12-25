import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, hasEnded, waitUntil, type Json } from './compose-project.ts';

const MINUTE_MS = 60_000;
const TOLERANCE_MS = 1_500;
const NOTE =
  'echo "$(date +%s%3N) $SCHEDULER_DUE_TIME $SCHEDULER_IDEMPOTENCY_KEY" >> "/data/$LEDGER";';
const iso = (time: number) => new Date(time).toISOString();

// Those that kill the service have one of their own.
describe('cron', { concurrency: true }, () => {
  const createProject = async (): Promise<ComposeProject> => {
    const project = await ComposeProject.create('test/integration/compose.observer.yaml');
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
    return project;
  };
  const readStarts = async (project: ComposeProject, ledger: string) =>
    (await project.readLedger(ledger).catch(() => [])).map(([time, dueTime, key]) => ({
      time: Number(time),
      dueTime,
      key,
    }));

  describe('of a schedule that is due every minute', () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    test('it runs on time with the right key, also after a kill', async () => {
      const cron = '*/1 * * * *';
      const { status, body } = await project.post('/schedules', {
        command: `${NOTE} sleep 3`,
        cron,
        timezone: 'Europe/Berlin',
        env: { LEDGER: 'cron' },
      });
      assert.equal(status, 201);
      const { id, createdAt, nextDueAt } = body;
      const first = (Math.floor(Date.parse(createdAt) / MINUTE_MS) + 1) * MINUTE_MS;
      assert.equal(nextDueAt, iso(first));
      assert.deepEqual([body.cron, body.intervalSeconds], [cron, null], 'exactly as given');

      await waitUntil(
        'the first start',
        async () => (await readStarts(project, 'cron')).length === 1,
        70_000,
      );
      await sleep(500);
      await project.killService();
      const second = first + MINUTE_MS;
      let newest: Json;
      await waitUntil(
        'the end of the second due time',
        async () => {
          [newest] = await project.history(id).catch(() => []);
          return newest?.dueAt === iso(second) && hasEnded(newest);
        },
        80_000,
      );

      const starts = await readStarts(project, 'cron');
      assert.deepEqual(
        starts.map(({ dueTime }) => dueTime),
        [iso(first), iso(first), iso(second)],
      );
      for (const { key, dueTime } of starts) assert.equal(key, `${id}/${dueTime}`);
      for (const start of [starts[0], starts[2]]) {
        const delay = (start?.time ?? NaN) - Date.parse(start?.dueTime ?? '');
        assert.ok(delay >= 0 && delay < TOLERANCE_MS, `started ${delay} ms after the due time`);
      }
      const history = await project.history(id);
      assert.deepEqual(
        history.map(({ state }) => state),
        ['succeeded', 'succeeded'],
      );
    });
  });

  describe('with a gap of a year', () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    test('nothing waits for the count, which is right in the end, also after a kill', async () => {
      const create = (settings: Record<string, unknown>) =>
        project.createSchedule({ command: NOTE, ...settings });
      const long = await create({ cron: '* * * * *', env: { LEDGER: 'long' } });
      await project.compose('stop', '--timeout', '5', 'scheduler');
      // Only a preparation: the service has no setting for a long outage.
      await project.sql(
        `update schedules set created_at = created_at - interval '365 days',
           next_due_at = next_due_at - interval '365 days' where id = '${long.id}'`,
      );
      await project.compose('start', 'scheduler');
      await project.waitForHealth(200);
      const from = Date.now();
      await waitUntil('the start', async () => (await readStarts(project, 'long')).length === 1);
      const [start] = await readStarts(project, 'long');
      assert.ok(start && start.time - from < 5_000, 'the start did not wait for the count');

      const readGap = async (): Promise<Json> => {
        const { status, body } = await project.get(`/schedules/${long.id}/history?limit=100`);
        assert.equal(status, 200);
        return body.entries.find(({ type }: Json) => type === 'skipped');
      };
      const gap = await readGap();
      assert.equal(gap.dueTimes, null, 'inconclusive: it is already counted');

      const other = await create({ intervalSeconds: 1, env: { LEDGER: 'other' } });
      let slowest = 0;
      for (let request = 0; request < 40; request += 1) {
        const sentAt = performance.now();
        const { dueTimes } = await readGap();
        slowest = Math.max(slowest, performance.now() - sentAt);
        assert.equal(dueTimes, null, 'inconclusive: counted too fast to disturb anything');
        await sleep(100);
      }
      assert.ok(slowest < 1_000, `an answer took ${slowest} ms`);
      const others = await readStarts(project, 'other');
      assert.ok(others.length >= 3);
      for (const { time, dueTime } of others) {
        const delay = time - Date.parse(dueTime ?? '');
        assert.ok(delay >= 0 && delay < TOLERANCE_MS, `started ${delay} ms after the due time`);
      }

      await project.killService();
      await project.waitForHealth(200);
      let counted: Json;
      await waitUntil(
        'the number',
        async () => {
          counted = await readGap();
          return counted.dueTimes !== null;
        },
        120_000,
      );
      const { firstDueAt, lastDueAt, dueTimes } = counted;
      const minutes = (Date.parse(lastDueAt) - Date.parse(firstDueAt)) / MINUTE_MS;
      assert.ok(minutes > 364 * 24 * 60);
      assert.equal(dueTimes, minutes + 1);
      assert.deepEqual({ ...counted, dueTimes: null }, gap, 'nothing else has changed');
      assert.ok(other.id);
    });
  });

  describe('with other time zone data after an update', () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    test('what is not decided yet follows the new data, also with a pause and a deletion', async () => {
      const until = () => MINUTE_MS - (Date.now() % MINUTE_MS);
      if (until() < 40_000) await sleep(until() + 500);
      const due = Date.now() + until();
      const create = async (ledger: string): Promise<string> => {
        const settings = { cron: '* * * * *', timezone: 'Europe/Berlin', env: { LEDGER: ledger } };
        return (await project.createSchedule({ command: NOTE, ...settings })).id;
      };
      const early = await Promise.all(['early-1', 'early-2', 'early-3'].map(create));
      const late = await Promise.all(['late-1', 'late-2', 'late-3'].map(create));
      await project.compose('stop', '--timeout', '5', 'scheduler');
      // Only a preparation: as if the next due times came from other data.
      const save = (ids: string[], time: string) =>
        project.sql(
          `update schedules set next_due_at = ${time} where id in ('${ids.join("','")}')`,
        );
      await save(early, 'now()');
      await save(late, `next_due_at + interval '3 minutes'`);
      await project.compose('start', 'scheduler');
      await project.waitForHealth(200);

      const change = async (method: string, path: string) =>
        assert.equal((await project.request(method, `/schedules/${path}`)).status, 200, path);
      for (const id of [early[1], late[1]]) {
        await change('POST', `${id}/pause`);
        await change('POST', `${id}/resume`);
      }
      for (const id of [early[2], late[2]]) await change('DELETE', `${id}`);
      assert.ok(Date.now() < due, 'inconclusive: the restart took too long');

      await sleep(due + 3_000 - Date.now());
      for (const [index, id] of [...early, ...late].entries()) {
        const isDeleted = index % 3 === 2;
        const entries = await project.history(id);
        assert.deepEqual(
          entries.map(({ type, dueAt, state }) => [type, dueAt, state]),
          isDeleted ? [] : [['occurrence', iso(due), 'succeeded']],
          `schedule ${index}`,
        );
      }
      for (const ledger of ['early-1', 'early-2', 'late-1', 'late-2']) {
        const starts = await readStarts(project, ledger);
        assert.deepEqual(
          starts.map(({ dueTime }) => dueTime),
          [iso(due)],
        );
      }
    });

    test('a gap that has no due time any more does not hold up the count of others', async () => {
      const settings = { cron: '0 8 * * *', timezone: 'Europe/Berlin' };
      const { id } = await project.createSchedule({ command: NOTE, ...settings });
      // Only a preparation: the first gap comes from other data. The counter takes it first.
      const gap = (first: string, last: string) =>
        `('${id}', '${first}', '${last}', now(), 'deleted')`;
      const gaps = [
        gap('2026-01-05T10:00Z', '2026-01-05T11:00Z'),
        gap('2026-02-01T07:00Z', '2026-02-10T07:00Z'),
      ];
      await project.sql(
        `insert into skipped_ranges (schedule_id, first_due_at, last_due_at, decided_at, reason)
         values ${gaps.join(', ')}`,
      );
      const readNumbers = async () => (await project.history(id)).map(({ dueTimes }) => dueTimes);
      await waitUntil('the number', async () => (await readNumbers()).includes(10));
      assert.deepEqual(await readNumbers(), [10, null]);
    });
  });
});
