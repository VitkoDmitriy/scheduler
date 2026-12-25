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
        'echo "$SCHEDULER_DUE_TIME" >> /data/late; sleep 3; echo "$SCHEDULER_DUE_TIME" >> /data/late-ends',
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
    await waitUntil('the held COMMIT', async () => (await proxyLog()).includes('commit held'));
    await project.killService();

    let occurrence: Json;
    const isCompleted = async () => {
      const history = await project.history(id).catch(() => []);
      occurrence = history.find(({ dueAt }) => dueAt === first);
      return occurrence?.state === 'succeeded';
    };
    await waitUntil('the occurrence is completed', isCompleted);

    const log = await proxyLog();
    assert.doesNotMatch(log, /commit lost/, 'inconclusive: the restart took too long');
    assert.match(log, /commit released/);
    assert.deepEqual(
      occurrence.attempts.map(({ state }: Json) => state),
      ['interrupted', 'interrupted', 'succeeded'],
      'the late attempt is there and was interrupted',
    );
    const starts = (await readStarts()).filter((dueTime) => dueTime === first);
    assert.equal(starts.length, 2, 'the late one was never launched');
  });
});
