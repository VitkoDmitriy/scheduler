import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, hasEnded, waitUntil, type Json } from './compose-project.ts';

/** What the service may need to notice an end, and to end what was left behind. */
const AT_ONCE_MS = 400;

describe('time limit', () => {
  let project: ComposeProject;

  before(async () => {
    project = await ComposeProject.create('test/integration/compose.observer.yaml');
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
  });
  after(() => project.remove());

  /** For everything that is started from now on. */
  const replaceShell = async (shell: string) => {
    const replace = `printf %s "$0" > /bin/sh.new && chmod 755 /bin/sh.new && mv /bin/sh.new /bin/sh`;
    await project.compose('exec', '-T', 'scheduler', '/bin/dash', '-c', replace, shell);
  };
  /** The first occurrence, as soon as it has ended. */
  const firstEnd = async (id: string): Promise<Json> => {
    let first: Json;
    await waitUntil('the end of the first occurrence', async () => {
      first = (await project.history(id).catch(() => [])).at(-1);
      return hasEnded(first);
    });
    return first;
  };

  test('a command that hangs ends at its limit, with everything it has started, and is retried', async () => {
    const { id } = await project.createSchedule({
      // Command and hidden child ignore every signal that can be ignored. The child holds a lock.
      command: `
        trap '' TERM INT HUP
        flock --nonblock /data/hang-lock true && echo free >> /data/hang || echo taken >> /data/hang
        setsid env -i /bin/sh -c 'trap "" TERM INT HUP; exec 9> /data/hang-lock; flock 9; sleep 600' &
        while true; do sleep 600; done`,
      intervalSeconds: 1,
      timeLimitSeconds: 2,
      retries: 1,
    });

    const { state, attempts } = await firstEnd(id);
    assert.equal(state, 'failed');
    assert.equal(attempts.length, 2, 'one retry');
    for (const [index, { startedAt, endedAt, durationMs, ...attempt }] of attempts.entries()) {
      assert.deepEqual(attempt, {
        number: index + 1,
        kind: index === 0 ? 'first' : 'retry',
        state: 'failed',
        exitCode: null,
        signal: 'SIGKILL',
        timeLimit: { seconds: 2, reached: true, killed: true },
        reason: 'time_limit',
        detail: 'the command was ended because it reached its time limit',
      });
      assert.ok(durationMs >= 2_000 && durationMs < 3_000, `${durationMs} ms`);
      assert.ok(Date.parse(endedAt) > Date.parse(startedAt));
    }
    // Before the retry and before the next occurrence, nothing of the last attempt was alive.
    await waitUntil('the third start', async () => (await project.readLedger('hang')).length >= 3);
    assert.deepEqual((await project.readLedger('hang')).slice(0, 3), [
      ['free'],
      ['free'],
      ['free'],
    ]);
  });

  test('other ends are never called a time limit', async () => {
    const cases = [
      { command: 'sleep 0.3; kill -KILL $$', reason: 'signal', exitCode: null, signal: 'SIGKILL' },
      { command: 'sleep 0.3; kill -TERM $$', reason: 'signal', exitCode: null, signal: 'SIGTERM' },
      { command: 'sleep 0.3; exit 137', reason: 'exit_code', exitCode: 137, signal: null },
      { command: 'sleep 0.3', reason: null, exitCode: 0, signal: null },
    ];
    await Promise.all(
      cases.map(async ({ command, ...expected }) => {
        const settings = { command, intervalSeconds: 1, timeLimitSeconds: 2 };
        const { id } = await project.createSchedule(settings);
        const { reason, exitCode, signal, timeLimit } = (await firstEnd(id)).attempts[0];
        assert.deepEqual({ reason, exitCode, signal }, expected);
        assert.deepEqual(timeLimit, { seconds: 2, reached: false, killed: false });
      }),
    );
  });

  test('an end before the limit that is noticed after it is no time limit', async () => {
    // Holds up the service from before the end of the command until after its limit.
    const holdUp = `
      for exe in /proc/[0-9]*/exe; do
        case "$(readlink "$exe")" in */node) node="$(echo "$exe" | cut -d / -f 3)";; esac
      done
      while ! [ -s /data/held-up ]; do sleep 0.02; done
      sleep 1.9; kill -STOP "$node"; date +%s%3N; sleep 1.5; date +%s%3N; kill -CONT "$node"`;
    const heldUp = project.compose('exec', '-T', 'scheduler', '/bin/sh', '-c', holdUp);
    // What it leaves behind lets the kill at the limit work.
    const { id } = await project.createSchedule({
      command: `sleep 600 & date +%s%3N >> /data/held-up; sleep 2.5; date +%s%3N >> /data/held-up
        kill -KILL $$`,
      intervalSeconds: 1,
      timeLimitSeconds: 3,
    });
    const { attempts } = await firstEnd(id);
    const [from = NaN, to = NaN] = (await heldUp).trim().split('\n').map(Number);
    const [start = NaN, end = NaN] = (await project.readLedger('held-up')).flat().map(Number);
    assert.ok(from < end && end < start + 3_000, 'it ended before its limit, while held up');
    assert.ok(to > start + 3_000, 'the service was held up until after the limit');
    const { reason, exitCode, signal, timeLimit } = attempts[0];
    assert.deepEqual(
      { reason, exitCode, signal, timeLimit },
      {
        reason: 'signal',
        exitCode: null,
        signal: 'SIGKILL',
        timeLimit: { seconds: 3, reached: false, killed: false },
      },
    );
  });

  test('a kill that hangs is tried again, and never holds up the end of the command', async () => {
    // The second one leaves a process behind that goes on working until somebody ends it.
    const goOn = `(while true; do echo "$SCHEDULER_DUE_TIME $(date +%s%3N)" >> /data/left-behind; sleep 0.05; done) &`;
    const create = (name: string, work: string) =>
      project.createSchedule({
        command: `echo "$(id -u) $(date +%s%3N)" >> /data/${name}; ${work}`,
        intervalSeconds: 1,
        timeLimitSeconds: 5,
      });
    const [endless, late] = await Promise.all([
      create('kill-hangs', 'while true; do sleep 1; done'),
      create('kill-late', `${goOn} sleep 8`),
    ]);
    const readStarts = (name: string) => project.readLedger(name).catch(() => []);
    await waitUntil('both have started', async () => {
      const starts = await Promise.all([readStarts('kill-hangs'), readStarts('kill-late')]);
      return starts.every(({ length }) => length > 0);
    });
    const [[[one = ''] = []], [[other = ''] = []]] = await Promise.all([
      project.readLedger('kill-hangs'),
      project.readLedger('kill-late'),
    ]);
    // The first helper of each of the two users stops itself, and nobody continues it.
    const shell = `#!/bin/dash
user="$(id -u)"
case "$user $*" in ${one}*'kill -9 -1'*|${other}*'kill -9 -1'*)
  test -e "/data/kill-hung-$user" || { touch "/data/kill-hung-$user"; kill -STOP $$; };;
esac
exec /bin/dash "$@"
`;
    await replaceShell(shell);

    /** What was shown about the second one, and when it was asked for. */
    const shown: { askedAt: number; state: string }[] = [];
    const isSaved = async () => {
      const askedAt = Date.now();
      const first = (await project.history(late.id)).at(-1);
      shown.push({ askedAt, state: first?.state });
      return hasEnded(first);
    };
    const [killed] = await Promise.all([
      firstEnd(endless.id),
      waitUntil('the end of the late one', isSaved),
    ]);
    const ended = await firstEnd(late.id);
    const [first] = killed.attempts;
    assert.equal(first.reason, 'time_limit');
    assert.deepEqual(first.timeLimit, { seconds: 5, reached: true, killed: true });
    assert.ok(first.durationMs >= 10_000 && first.durationMs < 12_000, `${first.durationMs} ms`);

    // It ended by itself while the helper was hanging.
    const [own] = ended.attempts;
    assert.equal(ended.state, 'succeeded');
    assert.equal(own.reason, null);
    assert.deepEqual(own.timeLimit, { seconds: 5, reached: true, killed: false });
    assert.ok(own.durationMs >= 8_000 && own.durationMs < 9_000, `${own.durationMs} ms`);
    const endedAt = Date.parse(own.endedAt);
    const outdated = shown.filter(({ askedAt, state }) => {
      return state === 'running' && askedAt > endedAt + AT_ONCE_MS;
    });
    assert.deepEqual(outdated, [], 'it is not shown as running any more');
    const lines = (await project.readLedger('left-behind')).filter(([due]) => due === ended.dueAt);
    assert.ok(lines.length > 50, `inconclusive: only ${lines.length} lines`);
    const wentOn = Number(lines.at(-1)?.[1]) - endedAt;
    assert.ok(wentOn < AT_ONCE_MS, `the process left behind went on for ${wentOn} ms`);
    await waitUntil('it starts again', async () => (await readStarts('kill-late')).length >= 2);
    const [, [, startedAt = ''] = []] = await project.readLedger('kill-late');
    const waited = Number(startedAt) - Date.parse(own.endedAt);
    assert.ok(waited < 3_000, `saved and cleaned up, but only after ${waited} ms`);
  });

  test('a command that ends while its helper is on the way has not been ended by the service', async () => {
    const { id } = await project.createSchedule({
      command: `echo "$(id -u) $$" >> /data/on-the-way; (while true; do sleep 0.1; done) & sleep 7; kill -9 $$`,
      intervalSeconds: 1,
      timeLimitSeconds: 5,
    });
    const readStarts = () => project.readLedger('on-the-way').catch(() => []);
    await waitUntil('the start', async () => (await readStarts()).length > 0);
    const [[user = '', processId = ''] = []] = await readStarts();
    // The helper starts at the limit. It arrives just after the command has killed itself, and finds
    // only what was left behind.
    await replaceShell(`#!/bin/dash
case "$(id -u) $*" in ${user}*'kill -9 -1'*)
  test -e /data/helper-came || { touch /data/helper-came
    while grep -q '^State:.*[RSD] ' /proc/${processId}/status; do sleep 0.01; done
    touch /data/helper-went-on; };;
esac
exec /bin/dash "$@"
`);
    const { state, attempts } = await firstEnd(id);
    await project.compose('exec', '-T', 'scheduler', 'ls', '/data/helper-went-on');
    const [first] = attempts;
    assert.ok(first.durationMs >= 7_000 && first.durationMs < 8_000, `${first.durationMs} ms`);
    assert.deepEqual([state, first.reason, first.signal], ['failed', 'signal', 'SIGKILL']);
    assert.deepEqual(first.timeLimit, { seconds: 5, reached: true, killed: false });
  });

  test('after a kill of the service, the new attempt has the full time limit again', async () => {
    const { id } = await project.createSchedule({
      command: 'echo start >> /data/full-limit; sleep 7; echo end >> /data/full-limit',
      intervalSeconds: 20,
      timeLimitSeconds: 8,
    });
    await waitUntil('the start', async () => {
      return (await project.readLedger('full-limit').catch(() => [])).length === 1;
    });
    await sleep(4_000);
    await project.kill();
    const { length } = await project.readLedger('full-limit');
    assert.equal(length, 1, 'inconclusive: it had already ended');
    await project.compose('start', 'scheduler');
    await project.waitForHealth(200);

    const { state, attempts } = await firstEnd(id);
    assert.equal(state, 'succeeded');
    const [interrupted, completed] = attempts;
    assert.equal(interrupted.state, 'interrupted');
    assert.equal(interrupted.reason, 'interrupted_cause_unknown');
    assert.deepEqual(interrupted.timeLimit, { seconds: 8, reached: null, killed: null });
    assert.equal(completed.state, 'succeeded');
    const total = Date.parse(completed.endedAt) - Date.parse(interrupted.startedAt);
    assert.ok(total > 10_500, `both attempts together took ${total} ms, more than one limit`);
  });
});
