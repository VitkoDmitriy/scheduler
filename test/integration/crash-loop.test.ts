import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, waitUntil, type Json } from './compose-project.ts';

const TOLERANCE_MS = 1_500;

/** Notes its start and its end, and works until the file exists. */
const workUntil = (file: string) => `
  note() { echo "$1 $(date +%s%3N) $SCHEDULER_DUE_TIME $SCHEDULER_IDEMPOTENCY_KEY" >> /data/$LEDGER; }
  note start
  until [ -e /data/${file} ]; do sleep 0.05; done
  note end`;

// The test knows when the service dies, and the ledger says what was started. The status has to match.
describe('crash loop', { concurrency: true }, () => {
  const createProject = async (): Promise<ComposeProject> => {
    const project = await ComposeProject.create('test/integration/compose.observer.yaml');
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
    return project;
  };
  const readEvents = async (project: ComposeProject, ledger: string) =>
    (await project.readLedger(ledger).catch(() => [])).map(([event, time, dueTime, key]) => ({
      event,
      time: Number(time),
      dueTime,
      key,
    }));
  const readStarts = async (project: ComposeProject, ledger: string) =>
    (await readEvents(project, ledger)).filter(({ event }) => event === 'start');
  const waitForStarts = (project: ComposeProject, ledger: string, count: number) =>
    waitUntil(`start ${count} of ${ledger}`, async () => {
      return (await readStarts(project, ledger)).length >= count;
    });
  const touch = (project: ComposeProject, file: string) =>
    project.compose('exec', '-T', 'scheduler', 'touch', `/data/${file}`);
  const read = async (project: ComposeProject, path: string): Promise<Json> => {
    const { status, body } = await project.get(path);
    assert.equal(status, 200, path);
    return body;
  };

  describe('of one schedule', () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    test('the waits grow as shown, then everything completes by itself', async () => {
      const INTERVAL_MS = 2_000;
      const { id, createdAt } = await project.createSchedule({
        command: workUntil('repaired'),
        intervalSeconds: INTERVAL_MS / 1_000,
        retries: 1,
        env: { LEDGER: 'loop' },
      });
      const first = new Date(Date.parse(createdAt) + INTERVAL_MS).toISOString();
      const readFirst = async () =>
        (await project.history(id)).find(({ dueAt }: Json) => dueAt === first);

      for (const [index, waitMs] of [0, 0, 5_000, 10_000, 20_000].entries()) {
        const interruptions = index + 1;
        await waitForStarts(project, 'loop', interruptions);
        await project.killService();
        const serviceStart = Date.parse(await project.serviceStart());
        await project.waitForHealth(200);
        const schedule = await read(project, `/schedules/${id}`);
        assert.equal(schedule.interruptions, interruptions);
        if (waitMs === 0) {
          assert.equal(schedule.waitsAfterInterruptions, null);
          continue;
        }
        const until = Date.parse(schedule.waitsAfterInterruptions?.until);
        const shown = until - serviceStart;
        assert.ok(shown >= waitMs && shown < waitMs + TOLERANCE_MS, `waits ${shown} ms`);
        const { state, waiting } = await readFirst();
        assert.equal(state, 'waiting');
        assert.equal(waiting.for, 'recovery');
        assert.equal(waiting.reason, 'waits_after_interruptions');
        assert.equal(Date.parse(waiting.until), until);
        assert.match(waiting.detail, new RegExp(`${interruptions} times.*cause is unknown`));
        await waitForStarts(project, 'loop', interruptions + 1);
        const next = (await readStarts(project, 'loop')).at(-1)?.time ?? 0;
        const late = next - until;
        assert.ok(late >= 0 && late < TOLERANCE_MS, `${late} ms after the end of the wait`);
      }

      // Nobody crashes it any more, and nobody does anything else.
      await touch(project, 'repaired');
      await waitUntil('the result', async () => (await readFirst()).state === 'succeeded');
      const { attempts } = await readFirst();
      assert.deepEqual(
        attempts.map(({ state }: Json) => state),
        [...Array(5).fill('interrupted'), 'succeeded'],
        'nothing was given up, and no retry was used up',
      );
      const events = await readEvents(project, 'loop');
      const ofFirst = events.filter(({ dueTime }) => dueTime === first);
      assert.equal(ofFirst.filter(({ event }) => event === 'start').length, 6);
      assert.equal(ofFirst.filter(({ event }) => event === 'end').length, 1);
      for (const { key } of ofFirst) assert.equal(key, `${id}/${first}`);

      // A recovery proves little, so the next due time waits as well. Its success ends the trouble.
      const recovered = Date.parse(attempts.at(-1).endedAt);
      const held = await read(project, `/schedules/${id}`);
      const until = Date.parse(held.waitsAfterInterruptions?.until);
      assert.ok(until >= recovered + 20_000 && until < recovered + 20_000 + TOLERANCE_MS);
      await waitForStarts(project, 'loop', 7);
      const next = (await readStarts(project, 'loop'))[6];
      assert.ok(next && next.time >= until && next.time < until + TOLERANCE_MS);
      await waitUntil('the end of the trouble', async () => {
        const { interruptions, waitsAfterInterruptions } = await read(project, `/schedules/${id}`);
        return interruptions === 0 && waitsAfterInterruptions === null;
      });
      await waitForStarts(project, 'loop', 9);

      const later = (await project.history(id)).filter(({ type }) => type === 'occurrence');
      for (const { dueAt, state, attempts } of later.slice(1, -1)) {
        assert.deepEqual([state, attempts.length], ['succeeded', 1], dueAt);
      }
    });
  });

  describe('of stops in order', () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    test('a stop in order counts as no crash', async () => {
      const { id } = await project.createSchedule({
        command: workUntil('never'),
        intervalSeconds: 1,
        env: { LEDGER: 'stop' },
      });
      for (const count of [1, 2, 3, 4]) {
        await waitForStarts(project, 'stop', count);
        await project.compose('stop', '--timeout', '15', 'scheduler');
        assert.equal(await project.waitForServiceEnd(), 0);
        await project.compose('start', 'scheduler');
        await project.waitForHealth(200);
        const { interruptions, waitsAfterInterruptions } = await read(project, `/schedules/${id}`);
        assert.deepEqual([interruptions, waitsAfterInterruptions], [0, null]);
      }
      await waitForStarts(project, 'stop', 5);
      const [entry] = await project.history(id);
      assert.deepEqual(
        entry.attempts.map(({ state }: Json) => state),
        ['interrupted', 'interrupted', 'interrupted', 'interrupted', 'running'],
      );
    });
  });

  describe('of several schedules', () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    test('suspects run one at a time, and pausing the likely ones lets the healthy one end', async () => {
      const create = async (ledger: string, file: string) => {
        const settings = { command: workUntil(file), env: { LEDGER: ledger } };
        const { id } = await project.createSchedule({ ...settings, intervalSeconds: 2 });
        return { id, ledger };
      };
      const likely = [await create('one', 'repaired'), await create('two', 'repaired')];
      const healthy = await create('healthy', 'done');
      const all = [...likely, healthy];
      const countStarts = async () =>
        Promise.all(all.map(async ({ ledger }) => (await readStarts(project, ledger)).length));
      const sum = (counts: number[]) => counts.reduce((total, count) => total + count, 0);

      // Counted before the kill, because the next start can follow it at once.
      let before: number[] = [];
      const kill = async () => {
        before = await countStarts();
        await (
          await project.prepareQuickKill()
        )();
      };

      // All three run at each of the first two crashes, so all of them become suspects.
      for (const count of [1, 2]) {
        for (const { ledger } of all) await waitForStarts(project, ledger, count);
        await kill();
      }
      const suspectsSince = Date.now();
      // From now on, each crash hits only one.
      for (let crash = 0; crash < 3; crash += 1) {
        await project.waitForHealth(200);
        await waitUntil('a start', async () => sum(await countStarts()) > sum(before));
        await sleep(1_500);
        const { schedules } = await read(project, '/schedules');
        const states = await Promise.all(
          all.map(async ({ id }) => (await project.history(id)).at(-1)),
        );
        // 25 s after its last interruption, a suspect does not wait for others any more.
        assert.ok(Date.now() - suspectsSince < 23_000, 'inconclusive: the crashes took too long');
        assert.equal(states.filter(({ state }) => state === 'running').length, 1);
        for (const [index, entry] of states.entries()) {
          if (entry.state === 'running') continue;
          assert.equal(entry.waiting.reason, 'waits_after_interruptions');
          const shown = schedules.find(({ id }: Json) => id === all[index]?.id);
          assert.ok(shown.waitsAfterInterruptions, 'the list says it too');
        }
        await kill();
      }

      await project.waitForHealth(200);
      for (const { id } of likely) {
        const { status, body } = await project.post(`/schedules/${id}/pause`, undefined);
        assert.deepEqual([status, body.state], [200, 'paused']);
      }
      // One of them may have been running already. It goes on after a pause, so it is ended here.
      const healthyStarts = (await countStarts())[2] ?? 0;
      await project.killService();
      await waitForStarts(project, 'healthy', healthyStarts + 1);
      const paused = (await countStarts()).slice(0, 2);
      await touch(project, 'done');
      const readOldest = async (id: string) => (await project.history(id)).at(-1);
      await waitUntil('the healthy result', async () => {
        return (await readOldest(healthy.id)).state === 'succeeded';
      });
      await sleep(3_000);
      assert.deepEqual((await countStarts()).slice(0, 2), paused, 'nothing of the paused ones');

      await touch(project, 'repaired');
      for (const [index, { id, ledger }] of likely.entries()) {
        const resumedAt = Date.now();
        assert.equal((await project.post(`/schedules/${id}/resume`, undefined)).status, 200);
        await waitForStarts(project, ledger, (paused[index] ?? 0) + 1);
        const starts = await readStarts(project, ledger);
        const next = starts[paused[index] ?? 0];
        assert.ok(next && next.time - resumedAt < TOLERANCE_MS, 'a resume ends every wait');
        const { dueAt } = await readOldest(id);
        assert.equal(next.key, `${id}/${dueAt}`, 'the same work goes on');
        await waitUntil('its result', async () => (await readOldest(id)).state === 'succeeded');
      }
      for (const { ledger } of all) {
        const events = await readEvents(project, ledger);
        const [first] = events;
        const ended = events.findIndex(({ event }) => event === 'end');
        const ofFirst = events.slice(0, ended + 1);
        assert.ok(
          ofFirst.every(({ key }) => key === first?.key),
          'nothing else before its end',
        );
        assert.ok(events.slice(ended + 1).every(({ key }) => key !== first?.key));
      }
    });
  });
});
