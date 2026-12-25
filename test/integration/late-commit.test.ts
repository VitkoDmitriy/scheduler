import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { ComposeProject, waitUntil, type Json } from './compose-project.ts';

describe('a start that is committed after the death of the service', () => {
  let project: ComposeProject;

  before(async () => {
    project = await ComposeProject.create(
      'test/integration/compose.observer.yaml',
      'test/integration/compose.late-commit-proxy.yaml',
    );
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
  });
  after(() => project.remove());

  test('the recovery sees it, also if the database reads old states by default', async () => {
    const { id, createdAt } = await project.createSchedule({
      command:
        'echo "$SCHEDULER_DUE_TIME" >> /data/late; until [ -e /data/late-go-on ]; do sleep 0.1; done; echo "$SCHEDULER_DUE_TIME" >> /data/late-ends',
      intervalSeconds: 2,
    });
    const first = new Date(Date.parse(createdAt) + 2_000).toISOString();
    const readStarts = async () =>
      (await project.readLedger('late').catch(() => [])).map(([dueTime]) => dueTime);
    const proxyLog = () => project.compose('logs', '--no-color', '--no-log-prefix', 'proxy');

    await waitUntil('the first start', async () => (await readStarts()).length === 1);
    await project.killService(async () => {
      const ends = await project.readLedger('late-ends').catch(() => []);
      assert.equal(ends.length, 0, 'inconclusive: it had already ended');
    });
    // The recovery has decided on a second attempt. Its COMMIT is on its way, nothing was launched.
    // The proxy switches off the limit of the database for this one transaction. Otherwise the time
    // that a restart takes on this machine would decide. The limit itself has the next test.
    const kill = await project.prepareQuickKill();
    await waitUntil('the held COMMIT', async () => (await proxyLog()).includes('commit held'));
    assert.doesNotMatch(await proxyLog(), /sender gone/, 'inconclusive: the service has given up');
    await kill();
    await project.waitForHealth(200);
    await project.giveSign('late-go-on');

    let occurrence: Json;
    const isCompleted = async () => {
      const history = await project.history(id).catch(() => []);
      occurrence = history.find(({ dueAt }) => dueAt === first);
      return occurrence?.state === 'succeeded';
    };
    await waitUntil('the occurrence is completed', isCompleted);

    const log = await proxyLog();
    assert.doesNotMatch(log, /commit lost/, 'inconclusive: the database has given up');
    assert.match(log, /commit released/);
    assert.deepEqual(
      occurrence.attempts.map(({ state }: Json) => state),
      ['interrupted', 'interrupted', 'succeeded'],
      'the late attempt is there and was interrupted',
    );
    const starts = (await readStarts()).filter((dueTime) => dueTime === first);
    assert.equal(starts.length, 2, 'the late one was never launched');
  });

  test('a COMMIT that never arrives blocks its schedule only until the limit of the database', async () => {
    const { schedules } = (await project.get('/schedules')).body;
    const { id } = schedules[0];
    let gaveUp: string | undefined;
    await waitUntil('the database gives up', async () => {
      const log = await project.compose('logs', '--no-color', '--no-log-prefix', 'proxy');
      gaveUp = /database gave up after (\d+) ms/.exec(log)?.[1];
      return gaveUp !== undefined;
    });
    // It allows 5 s for the whole transaction.
    assert.ok(Number(gaveUp) < 7_000, `the lock was held for ${gaveUp} ms`);
    const completed = async () =>
      (await project.history(id)).filter(({ state }) => state === 'succeeded');
    const { length } = await completed();
    await waitUntil('it goes on', async () => (await completed()).length >= length + 2);
    const starts = (await project.readLedger('late')).map(([dueTime]) => dueTime);
    for (const { dueAt, attempts } of (await completed()).slice(0, -1)) {
      assert.equal(attempts.length, 1, `the lost attempt was never saved, due ${dueAt}`);
      assert.equal(starts.filter((dueTime) => dueTime === dueAt).length, 1, dueAt);
    }
  });
});
