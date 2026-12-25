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
        // The second one belongs to the group of all commands, but the service is not in it.
        command: 'mkdir --mode=700 /data/private; mkdir --mode=770 /data/group-only',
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
          workingDirectory: '/data/group-only',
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
              endedBy: null,
              timeLimit: { seconds: 3_600, reached: null, killed: null },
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
    await project.sql(`update schedules set state = 'paused' where id = '${helper.id}'`);
    // The command removes its own directory. So it is gone after the restart.
    const { id } = await project.createSchedule({
      command: `${NOTE}unknown; mv /data/work /data/work-gone; sleep 600`,
      workingDirectory: '/data/work',
      intervalSeconds: 3,
    });
    await waitUntil('the start', async () => {
      return (await project.readLedger('unknown').catch(() => [])).length === 1;
    });
    await project.killService(async () => {
      assert.equal((await project.readLedger('unknown')).length, 1, 'one start before the kill');
    });
    await project.waitForHealth(200);

    const [entry] = ended(
      await historyOnce(id, 'an end', (all) => ended(all).length > 0),
    ).reverse();
    assert.equal(entry.state, 'unknown');
    assert.deepEqual(
      entry.attempts.map(({ state }: Json) => state),
      ['interrupted', 'not_started'],
    );
    const starts = (await project.readLedger('unknown')).filter(([, due]) => due === entry.dueAt);
    assert.equal(starts.length, 1, 'the second attempt has not started');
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

  test('a directory that the command itself may not enter can be its working directory', async () => {
    // The service enters it before it changes the user, so the rights of the service count.
    const { id } = await project.createSchedule({
      command: `(cd /root) 2> /dev/null && entered=yes || entered=no
        echo "$(id -u) $(id -g) $(readlink /proc/self/cwd) $entered" >> /data/entered`,
      workingDirectory: '/root',
      intervalSeconds: 1,
    });
    const [first] = ended(await historyOnce(id, 'an end', (all) => ended(all).length > 0));
    assert.equal(first.state, 'succeeded');
    const [[user, group, directory, entered] = []] = await project.readLedger('entered');
    assert.ok(Number(user) >= 30_000, `as its own user, not as ${user}`);
    assert.deepEqual([group, directory, entered], ['20000', '/root', 'no']);
  });

  test('nothing that started is ever shown as not started, also after kills', async () => {
    // The directory of the first one comes and goes: each run removes it, the other one makes it.
    const flipping = await project.createSchedule({
      command: `${NOTE}flipping; sleep 1; mv /data/flip "/data/flip-$(date +%s%N)"`,
      workingDirectory: '/data/flip',
      intervalSeconds: 1,
    });
    await project.createSchedule({
      command: 'mkdir --mode=777 /data/flip || true',
      intervalSeconds: 3,
    });

    // The due times of all starts, one list for each life of the service.
    const lives: string[][] = [];
    const readNewStarts = async () =>
      (await project.readLedger('flipping')).slice(lives.flat().length).map(([, due = '']) => due);
    // In which lives an attempt was interrupted. The first answer after each restart tells it.
    const interruptedIn = new Map<string, number[]>();
    for (let life = 0; life < 3; life += 1) {
      await waitUntil('a start in this life', async () => {
        return (await readNewStarts().catch(() => [])).length > 0;
      });
      // Nothing can write to the file while the service is down.
      await project.killService(async () => void lives.push(await readNewStarts()));
      await project.waitForHealth(200);
      for (const { dueAt, attempts = [] } of await project.history(flipping.id)) {
        const known = interruptedIn.get(dueAt) ?? [];
        const interrupted = attempts.filter(({ state }: Json) => state === 'interrupted').length;
        assert.ok(interrupted <= known.length + 1, 'at most one attempt in each life');
        if (interrupted > known.length) interruptedIn.set(dueAt, [...known, life]);
      }
    }
    const isMixed = (entries: Json[]) =>
      entries.filter(({ state }) => state === 'succeeded').length >= 3 &&
      entries.filter(({ state }) => state === 'not_started').length >= 3;
    const history = await historyOnce(flipping.id, 'both kinds of ends', isMixed);
    // Read after the history, so the starts of everything that has ended there are in it.
    lives.push(await readNewStarts());

    let cutOff = 0;
    for (const { dueAt, attempts } of ended(history)) {
      const states: string[] = attempts.map(({ state }: Json) => state);
      const interrupted = interruptedIn.get(dueAt) ?? [];
      const startedIn = lives.flatMap((starts, life) =>
        starts.filter((due) => due === dueAt).map(() => life),
      );
      const what = `due ${dueAt}: ${states.join(', ')}, interrupted in lives [${interrupted}], but started in lives [${startedIn}]`;
      assert.equal(new Set(startedIn).size, startedIn.length, `twice in one life, ${what}`);
      assert.equal(states.filter((state) => state === 'interrupted').length, interrupted.length);
      // A start of an interrupted attempt has to come from the life in which that one was cut off.
      const others = startedIn.filter((life) => !interrupted.includes(life));
      const completed = states.filter((state) => state === 'succeeded' || state === 'failed');
      assert.equal(others.length, completed.length, what);
      cutOff += startedIn.length - others.length;
    }
    assert.ok(cutOff > 0, 'inconclusive: no kill has cut off a command');
  });
});
