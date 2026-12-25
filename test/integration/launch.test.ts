import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, hasEnded, waitUntil, type Json } from './compose-project.ts';

const NOTE = 'echo "start $SCHEDULER_DUE_TIME" >> /data/';

describe('commands that cannot be started', () => {
  let project: ComposeProject;

  before(async () => {
    project = await ComposeProject.create('test/integration/compose.observer.yaml');
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
  });
  after(() => project.remove());

  const historyOnce = async (id: string, what: string, isDone: (entries: Json[]) => boolean) => {
    let entries: Json[] = [];
    await waitUntil(what, async () => {
      entries = await project.history(id).catch(() => []);
      return isDone(entries);
    });
    return entries;
  };
  const ended = (entries: Json[]) => entries.filter(hasEnded);

  describe('side by side', { concurrency: true }, () => {
    test('a missing program is a normal failure, because the shell ran', async () => {
      const cases = [
        { command: 'this-program-does-not-exist', exitCode: 127 },
        { command: '/etc/passwd', exitCode: 126 },
      ];
      for (const { command, exitCode } of cases) {
        const { id } = await project.createSchedule({ command, intervalSeconds: 1 });
        const [entry] = ended(await historyOnce(id, 'an end', (all) => ended(all).length > 0));
        assert.equal(entry.state, 'failed');
        assert.equal(entry.attempts[0].state, 'failed');
        assert.equal(entry.attempts[0].exitCode, exitCode);
      }
    });

    test('a permanent failure ends the occurrence as not started, with the reason', async () => {
      const helper = await project.createSchedule({
        command: 'mkdir --mode=700 /data/private',
        intervalSeconds: 1,
      });
      await historyOnce(helper.id, 'the private folder', (all) => ended(all).length > 0);
      const cases = [
        {
          workingDirectory: '/data/missing',
          reason: 'working_directory_or_shell_missing',
          detail: /missing.*ENOENT/,
        },
        {
          workingDirectory: '/etc/passwd',
          reason: 'working_directory_invalid',
          detail: /not a directory.*ENOTDIR/,
        },
        {
          workingDirectory: '/data/private',
          reason: 'no_permission',
          detail: /permission.*EACCES/,
        },
        {
          command: `true ${'x'.repeat(200_000)}`,
          reason: 'command_too_large',
          detail: /too large.*E2BIG/,
        },
      ];
      await Promise.all(
        cases.map(async ({ reason, detail, ...settings }) => {
          const schedule = await project.createSchedule({
            command: 'true',
            intervalSeconds: 1,
            ...settings,
          });
          const entries = await historyOnce(schedule.id, '3 ends', (all) => ended(all).length >= 3);
          const oldestFirst = ended(entries).reverse();
          for (const [index, entry] of oldestFirst.entries()) {
            const due = Date.parse(schedule.createdAt) + (index + 1) * 1_000;
            assert.equal(entry.dueAt, new Date(due).toISOString(), 'accepted as usual');
            assert.equal(entry.state, 'not_started');
            const { detail: shownDetail, ...attempt } = entry.attempts[0];
            assert.match(shownDetail, detail);
            assert.deepEqual(attempt, {
              number: 1,
              state: 'not_started',
              startedAt: null,
              endedAt: null,
              durationMs: null,
              exitCode: null,
              signal: null,
              reason,
            });
            assert.equal(entry.attempts.length, 1);
          }
        }),
      );
    });
  });

  test('interrupted, and then not possible to start again: the outcome is unknown', async () => {
    const helper = await project.createSchedule({
      command: 'mkdir --mode=777 /data/work',
      intervalSeconds: 1,
    });
    await historyOnce(helper.id, 'the folder', (all) => ended(all).length > 0);
    // The command removes its own directory, so it is gone after the restart. The helper is slower.
    const { id } = await project.createSchedule({
      command: `${NOTE}unknown; mv /data/work /data/work-gone; sleep 600`,
      workingDirectory: '/data/work',
      intervalSeconds: 3,
    });
    await waitUntil('the start', async () => {
      return (await project.readLedger('unknown').catch(() => [])).length === 1;
    });
    await project.sql(`update schedules set state = 'paused' where id = '${helper.id}'`);
    await project.compose('kill', '--signal', 'SIGKILL', 'scheduler');
    await project.compose('start', 'scheduler');
    await project.waitForHealth(200);

    const [entry] = ended(
      await historyOnce(id, 'an end', (all) => ended(all).length > 0),
    ).reverse();
    assert.equal(entry.state, 'unknown');
    assert.deepEqual(
      entry.attempts.map(({ state }: Json) => state),
      ['interrupted', 'not_started'],
    );
  });

  test('while processes are short, a start waits, and then the command runs once', async () => {
    const schedule = await project.createSchedule({
      command: `${NOTE}short`,
      intervalSeconds: 4,
    });
    await project.limitProcesses(5);
    let entry: Json;
    try {
      const entries = await historyOnce(schedule.id, 'the reason', (all) => {
        return all[0]?.waiting?.reason === 'cannot_be_started';
      });
      entry = entries[0];
      await sleep(2_500); // Several further tries.
      [entry] = await project.history(schedule.id);
    } finally {
      await project.limitProcesses(4_196);
    }
    assert.equal(entry.state, 'waiting');
    assert.equal(entry.waiting.for, 'first_attempt');
    assert.match(entry.waiting.detail, /EAGAIN/);
    assert.equal(entry.attempts.length, 1);
    assert.equal(entry.attempts[0].state, 'waiting_to_start');
    assert.equal(entry.attempts[0].startedAt, null);

    const entries = await historyOnce(schedule.id, 'success', (all) => ended(all).length > 0);
    const [first] = ended(entries).reverse();
    assert.equal(first.dueAt, entry.dueAt);
    assert.equal(first.state, 'succeeded');
    assert.equal(first.attempts.length, 1);
    const starts = (await project.readLedger('short')).filter(([, due]) => due === entry.dueAt);
    assert.equal(starts.length, 1);
  });

  test('nothing that started is ever shown as not started, also after kills', async () => {
    // The directory of the first one comes and goes: each run removes it, the other one makes it.
    const flipping = await project.createSchedule({
      command: `${NOTE}flipping; mv /data/flip "/data/flip-$(date +%s%N)"; sleep 0.3`,
      workingDirectory: '/data/flip',
      intervalSeconds: 1,
    });
    await project.createSchedule({
      command: 'mkdir --mode=777 /data/flip || true',
      intervalSeconds: 3,
    });
    const isMixed = (entries: Json[]) =>
      entries.filter(({ state }) => state === 'succeeded').length >= 3 &&
      entries.filter(({ state }) => state === 'not_started').length >= 3;
    for (let kill = 0; kill < 3; kill += 1) {
      await sleep(1_100);
      await project.compose('kill', '--signal', 'SIGKILL', 'scheduler');
      await project.compose('start', 'scheduler');
      await project.waitForHealth(200);
    }
    const history = await historyOnce(flipping.id, 'both kinds of ends', isMixed);

    const startedDueTimes = (await project.readLedger('flipping')).map(([, due]) => due);
    for (const { dueAt, attempts = [] } of history) {
      const states: string[] = attempts.map(({ state }: Json) => state);
      const starts = startedDueTimes.filter((due) => due === dueAt).length;
      const completed = states.filter(
        (state) => state === 'succeeded' || state === 'failed',
      ).length;
      const interrupted = states.filter((state) => state === 'interrupted').length;
      const isRunning = states.includes('running') ? 1 : 0;
      const what = `due ${dueAt}: ${states.join(', ')}, but ${starts} starts`;
      assert.ok(starts >= completed && starts <= completed + interrupted + isRunning, what);
    }
  });
});
