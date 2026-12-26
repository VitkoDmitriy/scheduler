import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, waitUntil, type Json } from './compose-project.ts';

const INTERVAL_MS = 1_000;

describe('a slow connection to the database', () => {
  let project: ComposeProject;
  let id = '';
  /** The newest entry in every answer while the messages were held back. */
  const answers: Json[] = [];

  before(async () => {
    project = await ComposeProject.create(
      'test/integration/compose.observer.yaml',
      'test/integration/compose.delaying-proxy.yaml',
    );
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
    const schedule = await project.createSchedule({
      command: 'echo "$(date +%s%3N) $SCHEDULER_DUE_TIME" >> /data/slow; sleep 0.3',
      intervalSeconds: INTERVAL_MS / 1_000,
    });
    id = schedule.id;
  });
  after(() => project.remove());

  const readStarts = async () =>
    (await project.readLedger('slow').catch(() => [])).map(([time, dueTime]) => ({
      time: Number(time),
      dueTime,
    }));
  /** The proxy notes when a message that it held back went on. */
  const heldUntil = async (message: string): Promise<number> => {
    const log = await project.compose('logs', '--no-color', '--no-log-prefix', 'proxy');
    const time = new RegExp(`^${message} (\\d+)$`, 'm').exec(log)?.[1];
    assert.ok(time, `inconclusive: "${message}" was not held back`);
    return Number(time);
  };

  test('the latest due time counts when the lock is confirmed, not when it was requested', async () => {
    let isAsking = true;
    const ask = async () => {
      while (isAsking) {
        const { status, body } = await project.get(`/schedules/${id}/history?limit=1`);
        if (status === 200 && body.entries.length > 0)
          answers.push({ ...body.entries[0], seenAt: Date.now() });
        await sleep(100);
      }
    };
    // On its own, because reading the ledger can take longer than what the answers have to show.
    const asking = ask();
    try {
      await waitUntil('three starts', async () => (await readStarts()).length >= 3);
    } finally {
      isAsking = false;
      await asking;
    }
    const requested = await heldUntil('lock requested');
    const [first] = await readStarts();
    const age = requested - Date.parse(first?.dueTime ?? '');
    assert.ok(age < INTERVAL_MS, `the due time was ${age} ms old, so a newer one had passed`);
  });

  test('a start is shown as running only after the launch, with the time of the launch', async () => {
    const answered = await heldUntil('commit answered');
    const starts = await readStarts();
    const second = starts[1];
    assert.ok(second && second.time >= answered, 'the command waited for the confirmation');

    const during = answers.filter(
      ({ dueAt, attempts }) =>
        dueAt === second.dueTime && attempts.length > 0 && attempts[0].endedAt === null,
    );
    const waiting = during.filter(({ state }) => state === 'waiting');
    assert.ok(waiting.length >= 5, `${during.map(({ state }) => state).join(', ')}`);
    for (const entry of waiting) {
      assert.deepEqual(entry.waiting, {
        for: 'first_attempt',
        retry: null,
        reason: 'start_not_confirmed',
        detail: 'it is not confirmed yet that the start was saved',
        until: null,
      });
      assert.equal(entry.attempts[0].state, 'waiting_to_start');
      assert.equal(entry.attempts[0].startedAt, null);
    }

    await sleep(1_000);
    const history = await project.history(id);
    for (const { time, dueTime } of starts.slice(0, 3)) {
      const attempt = history.find(({ dueAt }) => dueAt === dueTime)?.attempts[0];
      const difference = time - Date.parse(attempt.startedAt);
      assert.ok(Math.abs(difference) < 300, `startedAt differs by ${difference} ms`);
    }
  });

  test('a command that has ended is not shown as running while its result is not saved', async () => {
    const sent = await heldUntil('result sent');
    const [first] = await readStarts();
    assert.ok(first);
    // The command takes 0.3 s. Allow for the shell, and for the way of an answer.
    const during = answers.filter(
      ({ dueAt, seenAt }) =>
        dueAt === first.dueTime && seenAt > first.time + 1_000 && seenAt < sent - 200,
    );
    assert.ok(during.length >= 3, `inconclusive: only ${during.length} answers`);
    for (const { state, waiting, attempts } of during) {
      assert.equal(state, 'ended_not_saved');
      assert.equal(waiting, null);
      const [{ startedAt, endedAt, durationMs, ...attempt }] = attempts;
      assert.deepEqual(attempt, {
        number: 1,
        kind: 'first',
        state: 'ended_not_saved',
        exitCode: 0,
        signal: null,
        timeLimit: { seconds: 3_600, reached: false, killed: false },
        reason: null,
        detail: null,
      });
      assert.ok(durationMs >= 300 && durationMs < 1_000, `${durationMs} ms`);
      assert.ok(Date.parse(startedAt) < Date.parse(endedAt) && Date.parse(endedAt) < sent);
    }
  });
});
