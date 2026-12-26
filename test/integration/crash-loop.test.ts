import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, waitUntil, type Json } from './compose-project.ts';

/** Only for what comes after the end of a wait. */
const TOLERANCE_MS = 1_500;
/** From the start of the container until the interruption is saved. The same as in workload A. */
const START_LIMIT_MS = 15_000;

/**
 * How long the command runs before each kill. The service only counts its lives up to their last sign
 * of life, which comes every second. So a short life may not count at all.
 */
const RUN_MS = 3_000;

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
  const seenLedgers = new Set<string>();
  /** There is no file before the first start. From then on, one that cannot be read is an error. */
  const readEvents = async (project: ComposeProject, ledger: string) => {
    const name = `${project.name}/${ledger}`;
    let lines: string[][];
    try {
      lines = await project.readLedger(ledger);
      seenLedgers.add(name);
    } catch (error) {
      if (seenLedgers.has(name)) throw error;
      lines = [];
    }
    return lines.map(([event, time, dueTime, key]) => ({
      event,
      time: Number(time),
      dueTime,
      key,
    }));
  };
  const readStarts = async (project: ComposeProject, ledger: string) =>
    (await readEvents(project, ledger)).filter(({ event }) => event === 'start');
  const waitForStarts = (project: ComposeProject, ledger: string, count: number) =>
    waitUntil(`start ${count} of ${ledger}`, async () => {
      return (await readStarts(project, ledger)).length >= count;
    });
  /** What the log says about the last start, with the time that Docker gives each line. */
  const readLastStart = async (project: ComposeProject) => {
    const log = await project.compose(
      ...['logs', '--no-color', '--no-log-prefix', '--timestamps', 'scheduler'],
    );
    const lines = log.split('\n').flatMap((line) => {
      const [time = '', text = ''] = line.split(/ (.*)/);
      return text[0] === '{' ? [{ loggedAt: Date.parse(time), ...JSON.parse(text) }] : [];
    });
    const last = (message: string): Json => lines.findLast(({ msg }) => msg.startsWith(message));
    const interruption = last('an earlier process was interrupted');
    return {
      listening: last('Server listening')?.loggedAt,
      decided: Date.parse(interruption?.decidedAt),
      saved: interruption?.loggedAt,
    };
  };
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
      // No wait is longer than 25 s, or than the longest time limit of an active schedule and 10 s.
      // The limits of these two must not count.
      const [paused, deleted] = await Promise.all(
        [1, 2].map(() =>
          project.createSchedule({
            command: 'true',
            intervalSeconds: 3_600,
            timeLimitSeconds: 3_600,
          }),
        ),
      );
      const changes = [
        await project.post(`/schedules/${paused?.id}/pause`, undefined),
        await project.request('DELETE', `/schedules/${deleted?.id}`),
      ];
      assert.deepEqual(
        changes.map(({ status, body }) => [status, body?.state]),
        [
          [200, 'paused'],
          [200, 'deleted'],
        ],
      );
      // Each kill is prepared before it is needed: every command of Docker takes its time, and the
      // command of the schedule has only 15 s. A longer limit would change the longest wait.
      let kill = await project.prepareQuickKill();
      const { id, createdAt } = await project.createSchedule({
        command: workUntil('repaired'),
        intervalSeconds: INTERVAL_MS / 1_000,
        timeLimitSeconds: 15,
        retries: 1,
        env: { LEDGER: 'loop' },
      });
      const first = new Date(Date.parse(createdAt) + INTERVAL_MS).toISOString();
      const readFirst = async () =>
        (await project.history(id)).find(({ dueAt }: Json) => dueAt === first);

      /**
       * How long the service was there from the first kill to the last one, as far as it has noted it.
       * Nothing else shows that, and it only decides whether the sixth wait can be judged.
       */
      const readRecordedMs = async () => {
        const between = `id > (select min(id) from service_lives)
          and id < (select max(id) from service_lives)`;
        const sum = 'coalesce(sum(extract(epoch from seen_at - began_at)), 0) * 1000';
        return Number(await project.sql(`select ${sum} from service_lives where ${between}`));
      };
      const waitForStart = async (count: number): Promise<number> => {
        let starts: { time: number }[] = [];
        await waitUntil(`start ${count} of loop`, async () => {
          starts = await readStarts(project, 'loop');
          return starts.length >= count;
        });
        return starts[count - 1]?.time ?? NaN;
      };
      let startedAt = await waitForStart(1);
      for (const [index, waitMs] of [0, 0, 5_000, 10_000, 20_000, 25_000].entries()) {
        const interruptions = index + 1;
        await sleep(Math.max(0, startedAt + RUN_MS - Date.now()));
        await kill();
        await project.waitForHealth(200);
        // The shortest wait is 5 s, so the answer has to be read soon after the restart.
        const schedule = await read(project, `/schedules/${id}`);
        const oldest = await readFirst();
        // Without a wait, the next command is running already.
        const [start, { listening, decided, saved }, nextKill] = await Promise.all([
          project.serviceStart(),
          readLastStart(project),
          project.prepareQuickKill(),
        ]);
        kill = nextKill;
        const serviceStart = Date.parse(start);
        const killed = oldest.attempts[index];
        assert.equal(
          killed.endedAt,
          null,
          `inconclusive: the command ran from ${killed.startedAt} to ${killed.endedAt}, so it had ` +
            `ended before the kill. The service started again at ${start}`,
        );
        assert.equal(schedule.interruptions, interruptions);
        assert.equal(schedule.isSuspect, interruptions >= 2);
        const since = (moment: number) => `${moment - serviceStart} ms`;
        console.log(
          `start ${interruptions} of the service: it listens after ${since(listening)}, the ` +
            `interruption is decided after ${since(decided)} and logged after ${since(saved)}`,
        );
        // The service says itself when it decided. The clock of Docker shows that it is this start.
        assert.ok(decided >= serviceStart && decided <= saved, `decided after ${since(decided)}`);
        assert.ok(saved - serviceStart < START_LIMIT_MS, `the start took ${since(saved)}`);
        if (waitMs === 25_000) {
          // From 30 s on, this wait is 25 s. If the other limits counted, it would be 5 s shorter than
          // this time, so only from 35 s on that would clearly be another wait.
          const recordedMs = await readRecordedMs();
          console.log(`the service was there for ${recordedMs} ms since the first kill`);
          assert.ok(recordedMs >= 35_000, `inconclusive: only ${recordedMs} ms are recorded`);
        }
        const until = decided + waitMs;
        const shown = schedule.waitsAfterInterruptions;
        if (waitMs === 0) {
          assert.equal(shown, null);
        } else {
          assert.equal(Date.parse(shown?.until) - decided, waitMs, 'it counts from the decision');
          const { state, waiting } = oldest;
          assert.equal(state, 'waiting');
          assert.equal(waiting.for, 'recovery');
          assert.equal(waiting.reason, 'waits_after_interruptions');
          assert.equal(Date.parse(waiting.until), until);
          assert.equal(
            waiting.detail,
            `it waits after interruptions: ${interruptions} interrupted attempts. The cause is unknown`,
          );
        }
        startedAt = await waitForStart(interruptions + 1);
        const late = startedAt - until;
        // The first line of the command comes a little after its launch, so it could hide an early one.
        const next = (await readFirst()).attempts[interruptions];
        const launched = Date.parse(next?.startedAt) - until;
        console.log(
          `the next command is launched ${launched} ms and writes ${late} ms after the wait of ${waitMs} ms`,
        );
        assert.ok(launched >= 0, `launched ${launched} ms after the end of the wait`);
        assert.ok(late >= 0 && late < TOLERANCE_MS, `${late} ms after the end of the wait`);
      }

      // Nobody crashes it any more, and nobody does anything else.
      await project.giveSign('repaired');
      await waitUntil('the result', async () => (await readFirst()).state === 'succeeded');
      const { attempts } = await readFirst();
      assert.deepEqual(
        attempts.map(({ state }: Json) => state),
        [...Array(6).fill('interrupted'), 'succeeded'],
        'nothing was given up, and no retry was used up',
      );
      const events = await readEvents(project, 'loop');
      const ofFirst = events.filter(({ dueTime }) => dueTime === first);
      assert.equal(ofFirst.filter(({ event }) => event === 'start').length, 7);
      assert.equal(ofFirst.filter(({ event }) => event === 'end').length, 1);
      for (const { key } of ofFirst) assert.equal(key, `${id}/${first}`);

      // A recovery proves little, so the next due time waits as well. Its success ends the trouble.
      const recovered = Date.parse(attempts.at(-1).endedAt);
      const held = await read(project, `/schedules/${id}`);
      const until = Date.parse(held.waitsAfterInterruptions?.until);
      assert.ok(until >= recovered + 25_000 && until < recovered + 25_000 + TOLERANCE_MS);
      await waitForStarts(project, 'loop', 8);
      const next = (await readStarts(project, 'loop'))[7];
      assert.ok(next && next.time >= until && next.time < until + TOLERANCE_MS);
      await waitUntil('the end of the trouble', async () => {
        const schedule = await read(project, `/schedules/${id}`);
        const { interruptions, isSuspect, waitsAfterInterruptions } = schedule;
        return interruptions === 0 && !isSuspect && waitsAfterInterruptions === null;
      });
      await waitForStarts(project, 'loop', 10);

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

      // All three run at each of the first two crashes, so all of them become suspects.
      for (const count of [1, 2]) {
        for (const { ledger } of all) await waitForStarts(project, ledger, count);
        await (
          await project.prepareQuickKill()
        )();
      }
      const suspectsSince = Date.now();
      await project.waitForHealth(200);
      // Runs at every crash from now on, but next to suspects that does not count.
      const bystander = await create('bystander', 'done');
      await waitForStarts(project, bystander.ledger, 1);
      const twice = [];
      twice.push(await read(project, `/schedules/${healthy.id}`));
      const readOldest = async (id: string) => (await project.history(id)).at(-1);
      const countRunning = async () => {
        const entries = await Promise.all([...all, bystander].map(({ id }) => readOldest(id)));
        return entries.filter(({ state }) => state === 'running').length;
      };
      // From now on, each crash hits only one.
      for (let crash = 0; crash < 3; crash += 1) {
        await project.waitForHealth(200);
        const preparing = project.prepareQuickKill();
        await waitUntil('a suspect and the bystander run', async () => (await countRunning()) >= 2);
        await sleep(1_500);
        const { schedules } = await read(project, '/schedules');
        const beside = schedules.find(({ id }: Json) => id === bystander.id);
        assert.deepEqual([beside.interruptions, beside.isSuspect], [crash, false]);
        if (crash === 2) twice.push(beside);
        const states = await Promise.all(all.map(({ id }) => readOldest(id)));
        // 25 s after its last interruption, a suspect does not wait for others any more.
        assert.ok(Date.now() - suspectsSince < 23_000, 'inconclusive: the crashes took too long');
        assert.equal(states.filter(({ state }) => state === 'running').length, 1);
        for (const [index, entry] of states.entries()) {
          if (entry.state === 'running') continue;
          assert.equal(entry.waiting.reason, 'waits_after_interruptions');
          const shown = schedules.find(({ id }: Json) => id === all[index]?.id);
          assert.ok(shown.waitsAfterInterruptions, 'the list says it too');
        }
        const kill = await preparing;
        await kill();
      }

      await project.waitForHealth(200);
      assert.deepEqual(
        twice.map(({ interruptions, isSuspect }: Json) => [interruptions, isSuspect]),
        [
          [2, true],
          [2, false],
        ],
        'the number of interruptions does not say who is a suspect',
      );
      for (const { id } of likely) {
        const { status, body } = await project.post(`/schedules/${id}/pause`, undefined);
        assert.deepEqual([status, body.state], [200, 'paused']);
      }
      // One of them may have been running already. It goes on after a pause, so it is ended here.
      const healthyStarts = (await countStarts())[2] ?? 0;
      await project.killService();
      await waitForStarts(project, 'healthy', healthyStarts + 1);
      const paused = (await countStarts()).slice(0, 2);
      await project.giveSign('done');
      await waitUntil('the healthy result', async () => {
        return (await readOldest(healthy.id)).state === 'succeeded';
      });
      await sleep(3_000);
      assert.deepEqual((await countStarts()).slice(0, 2), paused, 'nothing of the paused ones');

      await project.giveSign('repaired');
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
