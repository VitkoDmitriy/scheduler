import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, waitUntil, type Json } from '../integration/compose-project.ts';

// The most important test of the assignment. It trusts its own clock, the schedule that it created,
// and the ledger that only the commands write to and that it reads from a container of its own.

const TOLERANCE_MS = 1_500;

interface Start {
  /** Random, made by the command. Two lines with the same number are the same start. */
  readonly id: string;
  readonly time: number;
  readonly key: string;
  readonly dueTime: string;
  /** What the command found when it tried the lock that a hidden process of each attempt holds. */
  readonly lock: string;
}

/** Notes its start, leaves a hidden process behind that holds a lock, works, and notes its end. */
const command = (ledger: string, seconds: number) => `
  id=$(cat /proc/sys/kernel/random/uuid)
  lock=/data/${ledger}.lock
  flock --nonblock $lock true && state=free || state=taken
  note() { echo "$1 $id $(date +%s%3N) $SCHEDULER_IDEMPOTENCY_KEY $SCHEDULER_DUE_TIME $state" >> /data/${ledger}; }
  note start
  setsid env -i /bin/sh -c "exec 9> $lock; flock 9; exec sleep 600" &
  while flock --nonblock $lock true; do sleep 0.02; done
  sleep ${seconds}
  note end`;

describe('kill', () => {
  let project: ComposeProject;

  before(async () => {
    project = await ComposeProject.create('test/integration/compose.observer.yaml');
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
  });
  after(() => project.remove());

  const readLedger = async (ledger: string) => {
    const lines = await project.readLedger(ledger);
    const events = lines.map(([event, id, time, key, dueTime, lock]) => {
      assert.ok(id && time && key && dueTime && lock, 'a line of the ledger is incomplete');
      return { event, id, time: Number(time), key, dueTime, lock };
    });
    const starts: Start[] = events.filter(({ event }) => event === 'start');
    const ended = new Set(events.filter(({ event }) => event === 'end').map(({ id }) => id));
    return { starts, ended };
  };

  /** What the service says about the attempts of a due time, or undefined if it does not know it. */
  const readOccurrence = async (scheduleId: string, dueTime: string): Promise<Json> =>
    (await project.history(scheduleId)).find(({ dueAt }) => dueAt === dueTime);

  test('a run that was killed is completed, and the schedule carries on', async () => {
    const INTERVAL_MS = 14_000;
    const schedule = await project.createSchedule({
      command: command('kill', 3),
      intervalSeconds: INTERVAL_MS / 1_000,
    });
    const created = Date.parse(schedule.createdAt);
    const first = new Date(created + INTERVAL_MS).toISOString();
    const second = new Date(created + 2 * INTERVAL_MS).toISOString();

    // 1. The command has started and is at work.
    await waitUntil('the first start', async () => {
      const { starts } = await readLedger('kill').catch(() => ({ starts: [] }));
      return starts.length > 0;
    });
    await sleep(1_000);
    assert.equal((await readOccurrence(schedule.id, first))?.state, 'running');

    // 2. Kill the service while the command runs, and start it again.
    await project.compose('kill', '--signal', 'SIGKILL', 'scheduler');
    const interrupted = await readLedger('kill');
    assert.equal(interrupted.starts.length, 1);
    assert.equal(interrupted.ended.size, 0, 'inconclusive: the command had already ended');
    await project.compose('start', 'scheduler');

    // The first answer already says what happened (V4).
    const path = `/schedules/${schedule.id}/history`;
    let answer = await project.get(path);
    await waitUntil('the first answer after the kill', async () => {
      if (answer.status !== 200) answer = await project.get(path);
      return answer.status === 200;
    });
    const [shown] = answer.body.entries;
    assert.equal(shown.dueAt, first);
    assert.equal(shown.attempts[0].state, 'interrupted');
    assert.equal(shown.attempts[0].exitCode, null);
    assert.equal(shown.attempts[0].endedAt, null);
    if (shown.attempts.length === 1) assert.equal(shown.waiting.for, 'recovery');

    // 3. When the success is visible, kill the process of the service, which Docker starts again.
    await waitUntil('the success after the recovery', async () => {
      const occurrence = await readOccurrence(schedule.id, first).catch(() => undefined);
      return occurrence?.state === 'succeeded';
    });
    assert.ok(Date.now() < Date.parse(second), 'inconclusive: the recovery took too long');
    await project.crashService();
    await project.waitForHealth(200);

    // 4. The next due time of the same schedule completes as well.
    await waitUntil('the next due time completes', async () => {
      const occurrence = await readOccurrence(schedule.id, second).catch(() => undefined);
      return occurrence?.state === 'succeeded';
    });

    // 5. What the service says about it is right.
    const [last, recovered, ...others] = await project.history(schedule.id);
    assert.deepEqual(others, []);
    const states = (entry: Json) => entry.attempts.map(({ state }: Json) => state);
    assert.equal(last.dueAt, second);
    assert.deepEqual(states(last), ['succeeded']);
    assert.equal(recovered.dueAt, first);
    assert.deepEqual(states(recovered), ['interrupted', 'succeeded']);

    // 6. And it is true: the file of the command, which the service cannot see, says the same.
    const { starts, ended } = await readLedger('kill');
    const [one, two, three] = starts;
    assert.ok(one && two && three && starts.length === 3, `3 starts, not ${starts.length}`);
    assert.deepEqual(
      starts.map(({ dueTime }) => dueTime),
      [first, first, second],
      'recovered with its own due time, never again after its result, then the next one',
    );
    for (const { key, dueTime } of starts) assert.equal(key, `${schedule.id}/${dueTime}`);
    assert.equal(new Set(starts.map(({ id }) => id)).size, 3);
    assert.deepEqual([...ended].sort(), [two.id, three.id].sort(), 'only the first was cut off');
    assert.deepEqual(
      starts.map(({ lock }) => lock),
      ['free', 'free', 'free'],
      'nothing of an earlier attempt was alive at a start',
    );
    for (const { time, dueTime } of [one, three]) {
      const delay = time - Date.parse(dueTime);
      assert.ok(delay >= 0 && delay < TOLERANCE_MS, `started ${delay} ms after the due time`);
    }
  });

  test('after 20 kills at random moments, starts and attempts match one to one', async () => {
    const seed = Number(process.env['KILL_SEED'] ?? Math.floor(Math.random() * 1e9));
    console.log(`seed of the random kills: ${seed} (repeat with KILL_SEED=${seed})`);
    const random = randomNumbers(seed);
    const schedules = await Promise.all(
      [0.1, 0.6, 1.5].map(async (seconds, index) => {
        const ledger = `random-${index}`;
        const settings = { command: command(ledger, seconds), intervalSeconds: 1 };
        return { ...(await project.createSchedule(settings)), ledger };
      }),
    );

    // Meanwhile, no answer may ever show two running attempts of a schedule.
    let isWatching = true;
    let answers = 0;
    const watching = (async () => {
      while (isWatching) {
        for (const { id } of schedules) {
          const { status, body } = await project.get(`/schedules/${id}/history?limit=5`);
          if (status !== 200) continue;
          answers += 1;
          const running = body.entries
            .flatMap(({ attempts }: Json) => attempts ?? [])
            .filter(({ state }: Json) => state === 'running');
          assert.ok(running.length <= 1, 'two running attempts');
        }
        await sleep(20);
      }
    })();
    const killing = (async () => {
      for (let kill = 0; kill < 20 && isWatching; kill += 1) {
        await sleep(200 + random() * 1_500);
        await project.compose('kill', '--signal', 'SIGKILL', 'scheduler');
        await project.compose('start', 'scheduler');
        await project.waitForHealth(200);
      }
    })();
    try {
      // Whichever fails first ends the test, and with it the other one.
      await Promise.race([killing, watching]);
    } finally {
      isWatching = false;
      await Promise.allSettled([killing, watching]);
    }
    await watching;
    assert.ok(answers > 100, `only ${answers} answers were checked`);

    for (const { id, ledger } of schedules) {
      const completed = async () =>
        (await project.history(id)).filter(({ state }) => state === 'succeeded').length;
      const before = await completed();
      await waitUntil('the schedule carries on', async () => (await completed()) >= before + 2);

      const history = await project.history(id);
      const { starts, ended } = await readLedger(ledger);
      const unmatched = new Set(starts);
      let interruptions = 0;
      for (const { dueAt, attempts = [] } of history) {
        for (const [index, attempt] of attempts.entries()) {
          const from = Date.parse(attempt.startedAt);
          const until = Date.parse(attempts[index + 1]?.startedAt ?? '9999-01-01');
          const own = [...unmatched].filter(
            ({ dueTime, time }) => dueTime === dueAt && time >= from && time < until,
          );
          const what = `${ledger}, due ${dueAt}, attempt ${attempt.number}: ${JSON.stringify(own)}`;
          if (attempt.state === 'interrupted') {
            // The kill can have come between the saving of the attempt and the start.
            assert.ok(own.length <= 1, what);
            interruptions += 1;
          } else {
            assert.equal(own.length, 1, what);
          }
          for (const start of own) {
            assert.equal(start.key, `${id}/${dueAt}`);
            assert.equal(start.lock, 'free', 'something of an earlier attempt was still alive');
            if (attempt.state === 'succeeded') assert.ok(ended.has(start.id), what);
            unmatched.delete(start);
          }
        }
        const states = attempts.map(({ state }: Json) => state);
        assert.ok(
          states.slice(0, -1).every((state: string) => state === 'interrupted'),
          `nothing follows a result: ${states.join(', ')}`,
        );
      }
      // A start after the history was read is not in it yet.
      const newest = Math.max(...history.map(({ dueAt }) => Date.parse(dueAt ?? '1970-01-01')));
      for (const start of unmatched) assert.ok(Date.parse(start.dueTime) > newest, 'no attempt');
      console.log(`${ledger}: ${starts.length} starts, ${interruptions} interrupted attempts`);
    }
  });
});

/** Mulberry32: the same seed gives the same numbers from 0 to 1. */
function randomNumbers(seed: number): () => number {
  let state = seed;
  return () => {
    state = (state + 0x6d2b79f5) | 0;
    let mixed = Math.imul(state ^ (state >>> 15), 1 | state);
    mixed = (mixed + Math.imul(mixed ^ (mixed >>> 7), 61 | mixed)) ^ mixed;
    return ((mixed ^ (mixed >>> 14)) >>> 0) / 2 ** 32;
  };
}
