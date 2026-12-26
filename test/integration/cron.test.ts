import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, hasEnded, waitUntil, type Json } from './compose-project.ts';

const MINUTE_MS = 60_000;
const TOLERANCE_MS = 1_500;
/** Long enough that a fast machine still counts after 40 requests, and a slow one gets to the end. */
const GAP_DAYS = 150;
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
  /** Fails if the file is missing or cannot be read. */
  const readNoted = async (project: ComposeProject, ledger: string) =>
    (await project.readLedger(ledger)).map(([time, dueTime, key]) => ({
      time: Number(time),
      dueTime,
      key,
    }));
  const readStarts = (project: ComposeProject, ledger: string) =>
    readNoted(project, ledger).catch(() => []);

  describe('of a schedule that is due every minute', () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    test('it runs on time with the right key, also after a kill', async () => {
      const cron = '*/1 * * * *';
      const { status, body } = await project.post('/schedules', {
        command: `${NOTE} until [ -e /data/killed ]; do sleep 0.1; done`,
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
      // The command cannot have ended before, so the kill interrupts it.
      await project.killService();
      await project.waitForHealth(200);
      await project.giveSign('killed');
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
      assert.deepEqual(
        history.map(({ attempts }) => attempts.map(({ state }: Json) => state)),
        [['succeeded'], ['interrupted', 'succeeded']],
      );
    });
  });

  describe('with a long gap', () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    test('nothing waits for the count, which is right in the end, also after a kill', async () => {
      const create = (settings: Record<string, unknown>) =>
        project.createSchedule({ command: NOTE, ...settings });
      // Early in a minute, so that nothing is due before the stop and soon after the restart.
      const sinceMinute = Date.now() % MINUTE_MS;
      if (sinceMinute > MINUTE_MS / 3) await sleep(MINUTE_MS - sinceMinute + 100);
      const long = await create({ cron: '* * * * *', env: { LEDGER: 'long' } });
      await project.compose('stop', '--timeout', '5', 'scheduler');
      const nextMinute = (Math.floor(Date.parse(long.createdAt) / MINUTE_MS) + 1) * MINUTE_MS;
      assert.ok(Date.now() < nextMinute, 'inconclusive: the stop took too long');
      // Only a preparation: the service has no setting for a long outage.
      await project.sql(
        `update schedules set created_at = created_at - interval '${GAP_DAYS} days',
           next_due_at = next_due_at - interval '${GAP_DAYS} days' where id = '${long.id}'`,
      );
      await project.compose('start', 'scheduler');
      await project.waitForHealth(200);
      const from = Date.now();
      // The next minute can begin between two looks. One look has to be enough: the kill has to come
      // before the count has ended.
      let firstLook: Awaited<ReturnType<typeof readStarts>> = [];
      await waitUntil('the start', async () => {
        firstLook = await readStarts(project, 'long');
        return firstLook.length >= 1;
      });
      const [start] = firstLook;
      assert.ok(start && start.time - from < 5_000, 'the start did not wait for the count');

      const readGap = async (): Promise<Json> => {
        const { status, body } = await project.get(`/schedules/${long.id}/history?limit=100`);
        assert.equal(status, 200);
        return body.entries.find(({ type }: Json) => type === 'skipped');
      };
      const gap = await readGap();
      assert.equal(gap.dueTimes, null, 'inconclusive: it is already counted');
      // Decided once, for the latest minute at that moment. The command can note its start later.
      const latest = Math.floor(Date.parse(gap.decidedAt) / MINUTE_MS) * MINUTE_MS;
      assert.equal(start.dueTime, iso(latest), 'the latest due time comes first');
      assert.equal(gap.rule.acceptedDueAt, iso(latest));
      assert.equal(gap.lastDueAt, iso(latest - MINUTE_MS), 'everything before it is skipped');

      const other = await create({ intervalSeconds: 1, env: { LEDGER: 'other' } });
      // At the same time, because the count goes on meanwhile.
      const preparing = project.prepareQuickKill();
      let slowest = 0;
      for (let request = 0; request < 40; request += 1) {
        const sentAt = performance.now();
        const { dueTimes } = await readGap();
        slowest = Math.max(slowest, performance.now() - sentAt);
        assert.equal(dueTimes, null, 'inconclusive: counted too fast to disturb anything');
        await sleep(100);
      }
      const kill = await preparing;
      assert.equal((await readGap()).dueTimes, null, 'inconclusive: counted before the kill');
      const killedAt = Date.now();
      await kill();
      await project.waitForHealth(200);
      // A number that was complete would be saved, and still there.
      assert.equal((await readGap()).dueTimes, null, 'inconclusive: counted before the kill');

      assert.ok(slowest < 1_000, `an answer took ${slowest} ms`);
      const noted = await readNoted(project, 'long');
      assert.deepEqual(noted.slice(0, firstLook.length), firstLook, 'begins as in the first look');
      const starts = noted.filter(({ time }) => time < killedAt);
      for (const [index, { time, dueTime = '' }] of starts.slice(1).entries()) {
        const due = Date.parse(dueTime);
        const earlier = Date.parse(starts[index]?.dueTime ?? '');
        const isNext = due > earlier && due % MINUTE_MS === 0 && due <= time;
        assert.ok(isNext, `${dueTime} started at ${iso(time)}, after ${iso(earlier)}`);
      }
      const others = (await readStarts(project, 'other')).filter(({ time }) => time < killedAt);
      assert.ok(others.length >= 3);
      for (const { time, dueTime } of others) {
        const delay = time - Date.parse(dueTime ?? '');
        assert.ok(delay >= 0 && delay < TOLERANCE_MS, `started ${delay} ms after the due time`);
      }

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
      assert.ok(minutes > (GAP_DAYS - 1) * 24 * 60);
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
      const nextMinute = () => (Math.floor(Date.now() / MINUTE_MS) + 1) * MINUTE_MS;
      const soon = nextMinute();
      if (soon - Date.now() < 40_000) await sleep(soon + 500 - Date.now());
      const due = nextMinute();
      const create = async (ledger: string): Promise<string> => {
        const settings = { cron: '* * * * *', timezone: 'Europe/Berlin', env: { LEDGER: ledger } };
        return (await project.createSchedule({ command: NOTE, ...settings })).id;
      };
      const early = await Promise.all(['early-1', 'early-2', 'early-3'].map(create));
      const late = await Promise.all(['late-1', 'late-2', 'late-3'].map(create));
      const between = await create('between');
      await project.compose('stop', '--timeout', '5', 'scheduler');
      // Only a preparation: as if the next due times came from other data.
      const save = (ids: string[], time: string) =>
        project.sql(
          `update schedules set next_due_at = ${time} where id in ('${ids.join("','")}')`,
        );
      await save(early, 'now()');
      await save(late, `next_due_at + interval '3 minutes'`);
      // With the old value, the next gap would end before it begins, and the schedule stands still.
      await save([between], `next_due_at + interval '30 seconds'`);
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
      for (const [index, id] of [...early, ...late, between].entries()) {
        const isDeleted = index % 3 === 2;
        const entries = await project.history(id);
        assert.deepEqual(
          entries.map(({ type, dueAt, state }) => [type, dueAt, state]),
          isDeleted ? [] : [['occurrence', iso(due), 'succeeded']],
          `schedule ${index}`,
        );
      }
      const running = ['early-1', 'early-2', 'late-1', 'late-2', 'between'];
      const assertStarts = async (dueTimes: number[]) => {
        // At the same time, because the restarts have to fit into one minute.
        const all = await Promise.all(running.map((ledger) => readStarts(project, ledger)));
        for (const [index, starts] of all.entries()) {
          assert.deepEqual(
            starts.map(({ dueTime }) => dueTime),
            dueTimes.map(iso),
            running[index],
          );
        }
      };
      await assertStarts([due]);

      // After a second and a third restart, they go on with the next due time.
      for (let restart = 0; restart < 2; restart += 1) {
        await project.killService();
        await project.waitForHealth(200);
      }
      assert.ok(Date.now() < due + MINUTE_MS, 'inconclusive: the restarts took too long');
      await sleep(due + MINUTE_MS + 3_000 - Date.now());
      await assertStarts([due, due + MINUTE_MS]);
    });
  });

  // One after the other, because the first one stops the service.
  describe('with the database of an old version', { concurrency: false }, () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    test('a due time that an old version saved an hour too late is not lost', async () => {
      // British Columbia stays on summer time from November 2026 on. Data 2022g do not know that.
      const DAY_MS = 24 * 60 * MINUTE_MS;
      const completed = '2026-10-31T15:00:00.000Z';
      const savedByOldVersion = '2026-11-01T16:00:00.000Z';
      const right = '2026-11-01T15:00:00.000Z';
      const days = Math.floor((Date.now() - Date.parse(right)) / DAY_MS);
      assert.ok(days >= 2, 'the clock of this machine is wrong');
      const latest = Date.parse(right) + days * DAY_MS;

      const create = async (ledger: string): Promise<string> => {
        const rule = { cron: '0 8 * * *', timezone: 'America/Vancouver' };
        return (await project.createSchedule({ command: NOTE, ...rule, env: { LEDGER: ledger } }))
          .id;
      };
      const [done, owed, resumed, deleted] = [
        await create('done'),
        await create('owed'),
        await create('resumed'),
        await create('deleted'),
      ];
      const ids = [done, owed, resumed, deleted].map((id) => `'${id}'`).join(', ');
      await project.compose('stop', '--timeout', '5', 'scheduler');
      // Only a preparation: what a version without the correction leaves behind with data 2022g.
      const attempt = 'id, schedule_id, due_at, number, started_at, result, ended_at';
      const end = 'duration_ms, exit_code, limit_reached, kill_worked';
      for (const statement of [
        `update schedules set created_at = '2026-10-30T18:00Z', next_due_at = '${savedByOldVersion}'
         where id in (${ids})`,
        `update schedules set state = 'paused', paused_at = '2026-10-31T20:00Z'
         where id in ('${resumed}', '${deleted}')`,
        `insert into occurrences (schedule_id, due_at, accepted_at, outcome, unfinished_until)
         select id, '${completed}', '${completed}', 'succeeded', '2026-10-31T15:00:01Z'
         from schedules where id in (${ids}) and id <> '${owed}'`,
        `insert into occurrences (schedule_id, due_at, accepted_at)
         values ('${owed}', '${completed}', '${completed}')`,
        `insert into attempts (${attempt}, ${end})
         select gen_random_uuid(), schedule_id, due_at, 1, due_at, 'succeeded', unfinished_until,
           1000, 0, false, false
         from occurrences where schedule_id in (${ids}) and outcome = 'succeeded'`,
        `insert into attempts (id, schedule_id, due_at, number, started_at)
         values (gen_random_uuid(), '${owed}', '${completed}', 1, '${completed}')`,
        `update schedules set decided_until = '${completed}' where id in (${ids})`,
      ]) {
        await project.sql(statement);
      }
      await project.compose('start', 'scheduler');
      await project.waitForHealth(200);

      assert.equal((await project.request('POST', `/schedules/${resumed}/resume`)).status, 200);
      assert.equal((await project.request('DELETE', `/schedules/${deleted}`)).status, 200);
      const latestOf = async (id: string): Promise<Json> => (await project.history(id))[0];
      for (const id of [done, owed]) {
        await waitUntil('the latest due time', async () => {
          const { dueAt, state } = await latestOf(id);
          return dueAt === iso(latest) && state === 'succeeded';
        });
      }
      // On a busy machine, the skipped ones are only counted later.
      for (const id of [done, owed, resumed, deleted]) {
        await waitUntil('all numbers', async () => {
          return (await project.history(id)).every(({ dueTimes }) => dueTimes !== null);
        });
      }
      const describe = (entry: Json) =>
        entry.type === 'skipped'
          ? [entry.firstDueAt, entry.lastDueAt, entry.dueTimes, entry.rule.reason]
          : [entry.dueAt, ...entry.attempts.map(({ state }: Json) => state)];
      const read = async (id: string) => (await project.history(id)).map(describe);
      const beforeLatest = [right, iso(latest - DAY_MS), days, 'newer_due_time_accepted'];
      const expected = new Map([
        [done, [[iso(latest), 'succeeded'], beforeLatest, [completed, 'succeeded']]],
        [owed, [[iso(latest), 'succeeded'], beforeLatest, [completed, 'interrupted', 'succeeded']]],
        [
          resumed,
          [
            [right, iso(latest), days + 1, 'paused'],
            [completed, 'succeeded'],
          ],
        ],
        [
          deleted,
          [
            [right, iso(latest), days + 1, 'deleted'],
            [completed, 'succeeded'],
          ],
        ],
      ]);
      const assertAll = async () => {
        for (const [id, entries] of expected) assert.deepEqual(await read(id), entries);
        const starts = async (ledger: string) =>
          (await readNoted(project, ledger)).map(({ dueTime, key }) => [dueTime, key]);
        const start = (id: string, dueTime: string) => [dueTime, `${id}/${dueTime}`];
        assert.deepEqual(await starts('done'), [start(done, iso(latest))]);
        assert.deepEqual(await starts('owed'), [start(owed, completed), start(owed, iso(latest))]);
        // Whoever starts creates its file. If the files cannot be listed, that proves nothing.
        const files = (await project.compose('exec', '-T', 'observer', 'ls', '/data')).split('\n');
        const started = ['done', 'owed', 'resumed', 'deleted'].filter((it) => files.includes(it));
        assert.deepEqual(started, ['done', 'owed'], 'the others have not started');
        for (const id of [done, owed, resumed]) {
          const { body } = await project.get(`/schedules/${id}`);
          assert.equal(body.nextDueAt, iso(latest + DAY_MS));
        }
      };
      await assertAll();
      for (let restart = 0; restart < 2; restart += 1) {
        await project.killService();
        await project.waitForHealth(200);
        await sleep(1_000);
        await assertAll();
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
