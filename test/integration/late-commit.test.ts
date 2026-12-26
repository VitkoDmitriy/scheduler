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

  // The next owner already waits for the late COMMIT when it raises its number, before the recovery
  // begins. So this test does not show by itself that the recovery waits for the lock of every
  // schedule. That is a second protection.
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
    // The recovery decides on a second attempt. Its COMMIT is held back, nothing was launched. The
    // service gives it up after 10 s, so the second kill is prepared before the first one, and comes
    // as soon as the proxy says so. The proxy switches off the limit of the database for this one
    // transaction. Otherwise the time that a restart takes on this machine would decide. The limit
    // itself has the next test.
    const kill = await project.prepareQuickKill();
    const proxy = project.followLog('proxy');
    const killAgain = async () => {
      await waitUntil('the held COMMIT', async () => proxy.read().includes('commit held'));
      await kill();
    };
    const killTwice = Promise.all([
      project.killService(async () => {
        const ends = await project.readLedger('late-ends').catch(() => []);
        assert.equal(ends.length, 0, 'inconclusive: it had already ended');
      }),
      killAgain(),
    ]);
    await killTwice.finally(() => proxy.stop());
    await project.waitForHealth(200);
    // This also shows that the second kill has happened: nothing else ends the connection earlier.
    const [, heldMs = 'unknown'] = /sender gone after (\d+) ms/.exec(await proxyLog()) ?? [];
    assert.ok(Number(heldMs) < 9_500, `inconclusive: the service had given up after ${heldMs} ms`);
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
    const steps = log.split('\n').filter((one) => /^(commit|take)/.test(one));
    assert.deepEqual(
      steps.slice(steps.indexOf('commit held')),
      ['commit held', 'takeover refused', 'commit released', 'taken over'],
      'nobody takes over before every change of the earlier owner has ended',
    );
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
    let end: string[] = [];
    await waitUntil('the connection ends', async () => {
      const log = await project.compose('logs', '--no-color', '--no-log-prefix', 'proxy');
      end = /connection ended after (\d+) ms: (.+)/.exec(log) ?? [];
      return end.length > 0;
    });
    const [, heldMs, reason] = end;
    // The database says itself that it was its limit, and not the service or the proxy. It allows
    // 5 s for the whole transaction.
    assert.equal(reason, 'terminating connection due to transaction timeout');
    assert.ok(Number(heldMs) < 7_000, `the lock was held for ${heldMs} ms`);
    const completed = async () =>
      (await project.history(id)).filter(({ state }) => state === 'succeeded');
    const { length } = await completed();
    await waitUntil('it goes on', async () => (await completed()).length >= length + 2);
    // First what has ended, then the file: the starts of all of them are in it by then.
    const ended = (await completed()).slice(0, -1);
    const starts = (await project.readLedger('late')).map(([dueTime]) => dueTime);
    for (const { dueAt, attempts } of ended) {
      assert.equal(attempts.length, 1, `the lost attempt was never saved, due ${dueAt}`);
      assert.equal(starts.filter((dueTime) => dueTime === dueAt).length, 1, dueAt);
    }
  });
});

describe('a start that is committed, but whose answer never arrives', () => {
  let project: ComposeProject;

  before(async () => {
    project = await ComposeProject.create(
      'test/integration/compose.observer.yaml',
      'test/integration/compose.lost-answer-proxy.yaml',
    );
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
  });
  after(() => project.remove());

  test('the command runs exactly once, as the attempt that was saved', async () => {
    const started = await project.serviceStart();
    const { id, createdAt } = await project.createSchedule({
      command: 'echo "$SCHEDULER_DUE_TIME $SCHEDULER_IDEMPOTENCY_KEY" >> /data/lost; sleep 1',
      intervalSeconds: 5,
    });
    const first = new Date(Date.parse(createdAt) + 5_000).toISOString();
    const readFirst = async () => (await project.history(id)).find(({ dueAt }) => dueAt === first);
    const proxyLog = () => project.compose('logs', '--no-color', '--no-log-prefix', 'proxy');

    await waitUntil('the lost answer', async () => (await proxyLog()).includes('withholding'));
    let saved: Json;
    await waitUntil('the start is saved', async () => {
      saved = await readFirst();
      return saved?.attempts.length > 0;
    });
    // Nothing claims that the command runs.
    assert.equal(saved.state, 'waiting');
    assert.equal(saved.waiting.reason, 'start_not_confirmed');
    assert.deepEqual(
      saved.attempts.map(({ number }: Json) => number),
      [1],
    );

    await waitUntil('a later occurrence has ended as well', async () => {
      const history = await project.history(id);
      return history.filter(({ state }) => state === 'succeeded').length >= 2;
    });
    const { state, attempts } = await readFirst();
    assert.equal(state, 'succeeded');
    assert.deepEqual(
      attempts.map((attempt: Json) => [attempt.number, attempt.state]),
      [[1, 'succeeded']],
      'the same attempt, and no other one',
    );
    const starts = await project.readLedger('lost');
    assert.deepEqual(
      starts.filter(([dueTime]) => dueTime === first),
      [[first, `${id}/${first}`]],
    );
    assert.equal(await project.serviceStart(), started, 'the service stayed alive');
  });
});
