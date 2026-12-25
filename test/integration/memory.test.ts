import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { ComposeProject, hasEnded, waitUntil, type Json } from './compose-project.ts';

const FILES = [
  'test/integration/compose.observer.yaml',
  'test/integration/compose.small-memory.yaml',
];
/**
 * We expect Linux to end the largest process first, but that is no rule to rely on. The command
 * consists of many small ones, all of them clearly smaller than the service. So without a raised
 * score, the service should be the one that is ended. Its first process is the largest of them.
 */
const USE_ALL_MEMORY = `exec perl -e '
  # In a variable, because Perl would work out a constant text before it forks and share it.
  my $size = 6e6;
  for my $number (1 .. 60) {
    next if fork;
    sleep 1;
    select undef, undef, undef, $number / 20;
    my $held = "x" x $size;
    sleep 60;
    exit;
  }
  my $held = "x" x (2 * $size);
  sleep 60'`;

describe('memory runs out', () => {
  let project: ComposeProject;
  before(async () => {
    project = await ComposeProject.create(...FILES);
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
  });
  after(() => project.remove());

  test('the command that uses it up has failed, and neither the service nor a neighbour ends', async () => {
    const started = await project.serviceStart();
    const [greedy, neighbour] = await Promise.all([
      project.createSchedule({
        command: `score() { cat /proc/self/oom_score_adj >> /data/scores; }
          score; sh -c 'cat /proc/self/oom_score_adj >> /data/scores'
          [ -e /data/once ] && exit; touch /data/once; ${USE_ALL_MEMORY}`,
        intervalSeconds: 3,
        retries: 1,
      }),
      project.createSchedule({
        command: 'echo start >> /data/neighbour; sleep 8; echo end >> /data/neighbour',
        intervalSeconds: 3,
      }),
    ]);
    const readOldest = async (id: string): Promise<Json> =>
      (await project.history(id).catch(() => [])).at(-1);
    let entry: Json;
    await waitUntil('the end of the occurrence', async () => {
      entry = await readOldest(greedy.id);
      return hasEnded(entry);
    });
    assert.equal(await project.serviceStart(), started, 'the service was not restarted');
    assert.deepEqual(
      entry.attempts.map(({ state }: Json) => state),
      ['failed', 'succeeded'],
    );
    const [failure] = entry.attempts;
    assert.equal(failure.signal, 'SIGKILL');
    const other = await readOldest(neighbour.id);
    assert.deepEqual(
      other.attempts.map(({ state }: Json) => state),
      ['succeeded'],
    );
    const [{ startedAt, endedAt }] = other.attempts;
    const failedAt = Date.parse(failure.endedAt);
    assert.ok(
      Date.parse(startedAt) < failedAt && failedAt < Date.parse(endedAt),
      `it ran from ${startedAt} to ${endedAt}, and the memory ran out at ${failure.endedAt}`,
    );

    const scores = (await project.readLedger('scores')).flat();
    assert.ok(scores.length >= 4);
    assert.ok(
      scores.every((score) => score === '1000'),
      `the command and its children: ${scores}`,
    );
    const ownScore = 'cat /proc/$(cat /proc/1/task/1/children | tr -d " ")/oom_score_adj';
    const own = await project.compose('exec', '-T', 'scheduler', 'sh', '-c', ownScore);
    assert.equal(own.trim(), '0', 'the service keeps its own');
  });
});
