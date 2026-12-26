import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, waitUntil, type Json } from './compose-project.ts';

const TOLERANCE_MS = 1_500;
const NOTE =
  'note() { echo "$1 $(date +%s%3N) $SCHEDULER_DUE_TIME $SCHEDULER_IDEMPOTENCY_KEY" >> "/data/$LEDGER"; };';

// Each scenario kills the service, so each has one of its own. The waits are the real ones.
describe('retries', { concurrency: true }, () => {
  const createProject = async (): Promise<ComposeProject> => {
    const project = await ComposeProject.create('test/integration/compose.observer.yaml');
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
    return project;
  };
  const readEvents = async (project: ComposeProject, ledger: string) =>
    (await project.readLedger(ledger)).map(([event, time, dueTime, key]) => ({
      event,
      time: Number(time),
      dueTime,
      key,
    }));
  const readOccurrence = async (
    project: ComposeProject,
    id: string,
    dueTime: string,
  ): Promise<Json> => {
    const history = await project.history(id).catch(() => []);
    return history.find(({ dueAt }) => dueAt === dueTime);
  };
  const startAgain = async (project: ComposeProject) => {
    await project.compose('start', 'scheduler');
    await project.waitForHealth(200);
  };

  describe('of a command that always fails', () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    test('killed while it waits and while it is retried: two retries, no more and no less', async () => {
      const INTERVAL_MS = 60_000;
      const { id, createdAt } = await project.createSchedule({
        // The first retry goes on until the kill, however long that takes.
        command: `${NOTE} note start; sleep 2.5
          [ "$(grep -c "^start .* $SCHEDULER_DUE_TIME " /data/always)" = 2 ] && sleep 600
          note end; exit 1`,
        intervalSeconds: INTERVAL_MS / 1_000,
        retries: 2,
        env: { LEDGER: 'always' },
      });
      const first = new Date(Date.parse(createdAt) + INTERVAL_MS).toISOString();
      const second = new Date(Date.parse(first) + INTERVAL_MS).toISOString();
      const events = async (event: string) =>
        (await readEvents(project, 'always').catch(() => [])).filter(
          (line) => line.event === event && line.dueTime === first,
        );

      // Killed during the first wait: the plan is the same as before.
      let occurrence: Json;
      const isWaitingForRetry = async () => {
        occurrence = await readOccurrence(project, id, first);
        return occurrence?.waiting?.for === 'retry';
      };
      // Prepared, because the kill and the restart have to come before the retry.
      const kill = await project.prepareQuickKill();
      await waitUntil('the first failure', isWaitingForRetry, INTERVAL_MS + 30_000);
      const planned = Date.parse(occurrence.attempts[0].endedAt) + 10_000;
      const expected = {
        for: 'retry',
        retry: { number: 1, plannedAt: new Date(planned).toISOString() },
        reason: 'planned_time_not_reached',
        detail: 'the planned time of the retry has not come yet',
        until: null,
      };
      assert.deepEqual(occurrence.waiting, expected);
      assert.equal(occurrence.state, 'waiting');
      await sleep(1_000);
      await kill();
      await project.waitForHealth(200);
      const isWaiting = await isWaitingForRetry();
      assert.ok(Date.now() < planned, 'inconclusive: the restart took too long');
      assert.ok(isWaiting);
      assert.deepEqual(occurrence.waiting, expected);
      assert.equal(occurrence.attempts[0].state, 'failed');

      // Killed during the first retry: a recovery follows, which uses up no retry.
      await waitUntil('the first retry', async () => (await events('start')).length >= 2);
      await project.kill();
      assert.equal((await events('end')).length, 1, 'inconclusive: the retry had already ended');
      await startAgain(project);
      const restartedAt = Date.now();
      await waitUntil('the end of the occurrence', async () => {
        occurrence = await readOccurrence(project, id, first);
        return occurrence?.state === 'failed';
      });
      assert.deepEqual(
        occurrence.attempts.map(({ state }: Json) => state),
        ['failed', 'interrupted', 'failed', 'failed'],
      );
      assert.deepEqual(
        occurrence.attempts.map(({ kind }: Json) => kind),
        ['first', 'retry', 'recovery', 'retry'],
        'why each of them exists',
      );

      const starts = await events('start');
      const ends = await events('end');
      assert.equal(starts.length, 4);
      assert.equal(ends.length, 3, 'only the killed one has no end');
      for (const { key } of starts) assert.equal(key, `${id}/${first}`);
      const between = (from: number | undefined, to: number | undefined) =>
        (to ?? NaN) - (from ?? NaN);
      const firstWait = between(ends[0]?.time, starts[1]?.time);
      assert.ok(firstWait >= 10_000 && firstWait < 10_000 + TOLERANCE_MS, `${firstWait} ms`);
      const recovery = between(restartedAt, starts[2]?.time);
      assert.ok(recovery < TOLERANCE_MS, `recovered ${recovery} ms after the restart`);
      const secondWait = between(ends[1]?.time, starts[3]?.time);
      assert.ok(secondWait >= 20_000 && secondWait < 20_000 + TOLERANCE_MS, `${secondWait} ms`);

      // A third retry would come after 40 s. Meanwhile, the next due time is on time.
      const last = ends[2]?.time ?? NaN;
      assert.ok(last < Date.parse(second), 'inconclusive: the restarts took too long');
      await sleep(last + 40_000 + TOLERANCE_MS - Date.now());
      assert.equal((await events('start')).length, 4);
      const [next] = (await readEvents(project, 'always')).filter(
        ({ dueTime }) => dueTime !== first,
      );
      assert.equal(next?.dueTime, second);
      assert.ok(between(Date.parse(second), next?.time) < TOLERANCE_MS, 'on time');
    });
  });

  describe('planned while the service is down', () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    test('the retry comes first, then the latest due time, and the gap names the plan', async () => {
      const INTERVAL_MS = 3_000;
      // Fails the first time only.
      const command = `${NOTE} note start; [ -e "/data/$LEDGER.once" ] && exit; touch "/data/$LEDGER.once"; exit 1`;
      const create = (LEDGER: string, retries: number) =>
        project.createSchedule({
          command,
          intervalSeconds: INTERVAL_MS / 1_000,
          retries,
          env: { LEDGER },
        });
      const [retried, neighbour] = await Promise.all([
        create('retried', 1),
        create('neighbour', 0),
      ]);
      const due = (number: number) => Date.parse(retried.createdAt) + number * INTERVAL_MS;
      const iso = (time: number) => new Date(time).toISOString();

      let occurrence: Json;
      await waitUntil('both have failed', async () => {
        occurrence = await readOccurrence(project, retried.id, iso(due(1)));
        const other = (await project.history(neighbour.id)).at(-1);
        return occurrence?.attempts[0]?.state === 'failed' && other?.state === 'failed';
      });
      const failedAt = occurrence.attempts[0].endedAt;
      await project.kill();
      await sleep(Date.parse(failedAt) + 10_500 - Date.now());
      await project.compose('start', 'scheduler');
      await waitUntil('two starts more', async () => {
        return (await readEvents(project, 'retried')).length >= 3;
      });
      await waitUntil('the retry has succeeded', async () => {
        occurrence = await readOccurrence(project, retried.id, iso(due(1)));
        return occurrence?.state === 'succeeded';
      });
      assert.deepEqual(
        occurrence.attempts.map(({ state }: Json) => state),
        ['failed', 'succeeded'],
      );

      const [one, two, three] = await readEvents(project, 'retried');
      assert.ok(one && two && three);
      assert.equal(one.dueTime, iso(due(1)));
      assert.deepEqual([two.dueTime, two.key], [one.dueTime, one.key], 'first the retry');
      const next = Date.parse(three.dueTime ?? '');
      // When it was decided. The first line of the command comes later, maybe after the next due time.
      const { acceptedAt } = await readOccurrence(project, retried.id, iso(next));
      const age = Date.parse(acceptedAt) - next;
      assert.ok(age >= 0 && age < INTERVAL_MS, `then the latest due time, ${age} ms old`);
      assert.ok(next >= due(4), 'two due times and the planned time passed without the service');

      const gap = (await project.history(retried.id)).find(
        ({ type, firstDueAt }) => type === 'skipped' && firstDueAt === iso(due(2)),
      );
      assert.equal(gap.lastDueAt, iso(next - INTERVAL_MS));
      const { dueAt, plannedRetries } = gap.circumstances.previousOccurrence;
      assert.equal(dueAt, iso(due(1)));
      const plannedAt = iso(Date.parse(failedAt) + 10_000);
      assert.deepEqual(plannedRetries, [{ number: 1, failedAt, plannedAt }]);

      const [failed, ...later] = await readEvents(project, 'neighbour');
      assert.equal(failed?.dueTime, iso(Date.parse(neighbour.createdAt) + INTERVAL_MS));
      assert.ok(later.length > 0 && later.every(({ dueTime }) => dueTime !== failed?.dueTime));
    });
  });

  describe('of a command that ended by a signal', () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    test('it has failed like any other, and is retried with the same key', async () => {
      const { id, createdAt } = await project.createSchedule({
        command: `${NOTE} note start; [ -e /data/signal.once ] && exit; touch /data/signal.once; kill -TERM $$`,
        intervalSeconds: 3,
        retries: 1,
        env: { LEDGER: 'signal' },
      });
      const first = new Date(Date.parse(createdAt) + 3_000).toISOString();
      let occurrence: Json;
      const waitForState = (state: string) =>
        waitUntil(`the first occurrence is ${state}`, async () => {
          occurrence = await readOccurrence(project, id, first);
          return occurrence?.state === state;
        });
      await waitUntil('the first end', async () => {
        occurrence = await readOccurrence(project, id, first);
        return occurrence?.attempts[0]?.state === 'failed';
      });
      const [failed] = occurrence.attempts;
      assert.deepEqual([failed.exitCode, failed.signal], [null, 'SIGTERM']);
      assert.equal(occurrence.state, 'waiting', 'for its retry');
      await waitForState('succeeded');
      assert.deepEqual(
        occurrence.attempts.map(({ state }: Json) => state),
        ['failed', 'succeeded'],
      );
      const starts = (await readEvents(project, 'signal')).filter(
        ({ dueTime }) => dueTime === first,
      );
      assert.deepEqual(
        starts.map(({ key }) => key),
        [`${id}/${first}`, `${id}/${first}`],
      );
      const waitedMs = (starts[1]?.time ?? NaN) - Date.parse(failed.endedAt);
      assert.ok(waitedMs >= 10_000 && waitedMs < 10_000 + TOLERANCE_MS, `${waitedMs} ms`);
    });
  });
});
