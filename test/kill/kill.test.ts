import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, hasEnded, waitUntil, type Json } from '../integration/compose-project.ts';
import { randomNumbers } from '../random-numbers.ts';

// The most important test of the assignment. It trusts its own clock, the schedule that it created,
// and the ledger that only the commands write to and that it reads from a container of its own.

const TOLERANCE_MS = 1_500;
/** Docker waits twice as long after each quick crash, up to a minute. A killed container resets that. */
const CRASHES_IN_A_ROW = 5;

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
const command = (ledger: string, work: string) => `
  id=$(cat /proc/sys/kernel/random/uuid)
  lock=/data/${ledger}.lock
  flock --nonblock $lock true && state=free || state=taken
  note() { echo "$1 $id $(date +%s%3N) $SCHEDULER_IDEMPOTENCY_KEY $SCHEDULER_DUE_TIME $state" >> /data/${ledger}; }
  note start
  setsid env -i /bin/sh -c "exec 9> $lock; flock 9; exec sleep 600" &
  while flock --nonblock $lock true; do sleep 0.02; done
  ${work}
  note end`;

describe('kill', () => {
  let project: ComposeProject;

  before(async () => {
    project = await ComposeProject.create('test/integration/compose.observer.yaml');
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
  });
  after(() => project.remove(['kill', 'random-0', 'random-1', 'random-2']));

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

  /**
   * Read the length of the ledger only after the API has shown a success. Then every start of the
   * same key in a later line is a violation. The order of the two reads decides, so no clocks are
   * compared. A repeat before the success was shown is allowed.
   */
  const assertNoFurtherStart = (lines: string[][], key: string, linesAtSuccess: number) => {
    const later = lines.slice(linesAtSuccess);
    const again = later.filter((line) => line[0] === 'start' && line[3] === key);
    assert.deepEqual(again, [], 'a run whose success was visible has started again');
  };

  test('a run that was killed is completed, and the schedule carries on', async () => {
    // Long enough for everything up to the third kill, also if every command of Docker is slow.
    const INTERVAL_MS = 30_000;
    // The first two starts work until they are killed, however long that takes.
    const work = 'while [ "$(grep -c ^start /data/kill)" -lt 3 ]; do sleep 0.05; done';
    const schedule = await project.createSchedule({
      command: command('kill', work),
      intervalSeconds: INTERVAL_MS / 1_000,
    });
    const created = Date.parse(schedule.createdAt);
    const first = new Date(created + INTERVAL_MS).toISOString();
    const second = new Date(created + 2 * INTERVAL_MS).toISOString();
    const third = new Date(created + 3 * INTERVAL_MS).toISOString();

    // 1. The command has started and is at work.
    await waitUntil('the first start', async () => {
      const { starts } = await readLedger('kill').catch(() => ({ starts: [] }));
      return starts.length > 0;
    });
    await sleep(1_000);
    const { state, acceptedAt } = (await readOccurrence(schedule.id, first)) ?? {};
    assert.equal(state, 'running');
    const assertSameAcceptance = (entry: Json) =>
      assert.equal(entry.acceptedAt, acceptedAt, 'accepted once, a recovery does not change it');

    // 2. Kill the whole container while the command runs, and start it again.
    const path = `/schedules/${schedule.id}/history`;
    let answer: Json;
    let firstAnswer: Promise<void> | undefined;
    await project.killService(async () => {
      const interrupted = await readLedger('kill');
      assert.equal(interrupted.starts.length, 1);
      assert.equal(interrupted.ended.size, 0, 'it works until it is killed');
      // Asked from here on, so that the first answer of the new process is not missed.
      firstAnswer = waitUntil('the first answer after the kill', async () => {
        answer = await project.get(path);
        return answer.status === 200;
      });
    });
    await firstAnswer;

    // The first answer already says what happened (V4).
    const [shown] = answer.body.entries;
    assert.equal(shown.dueAt, first);
    assertSameAcceptance(shown);
    assert.equal(shown.attempts[0].state, 'interrupted');
    assert.equal(shown.attempts[0].exitCode, null);
    assert.equal(shown.attempts[0].endedAt, null);
    if (shown.attempts.length === 1) assert.equal(shown.waiting.for, 'recovery');

    // Kill only the process of the service while the command runs again. Docker starts it again.
    await waitUntil('the recovery', async () => {
      const occurrence = await readOccurrence(schedule.id, first).catch(() => undefined);
      return occurrence?.attempts[1]?.state === 'running' || hasEnded(occurrence);
    });
    await sleep(1_000);
    const recovery = await readLedger('kill');
    assert.equal(recovery.starts.length, 2, 'the history shows a recovery that the file does not');
    assert.equal(recovery.ended.size, 0, 'it works until it is killed');
    await project.crashService();

    // 3. When the success is visible, kill the service once more, and keep it down until the next
    // due time has passed. So the new process finds an overdue schedule whose last run is finished.
    let completed: Json;
    await waitUntil('the end after two interruptions', async () => {
      completed = await readOccurrence(schedule.id, first).catch(() => undefined);
      return hasEnded(completed);
    });
    assert.equal(completed.state, 'succeeded', 'given up: only the kills have ended its attempts');
    assert.ok(Date.now() < Date.parse(second), 'inconclusive: the recovery took too long');
    assertSameAcceptance(completed);
    const linesAtSuccess = (await project.readLedger('kill')).length;
    await project.killService(async () => {
      const early = Date.parse(second) - Date.now();
      assert.ok(early > 0, `inconclusive: killed ${-early} ms after the next due time`);
      await sleep(early + 500);
    });
    await project.waitForHealth(200);

    // 4. The next two due times complete as well: the one that has passed, and one on time.
    for (const dueTime of [second, third]) {
      await waitUntil('the next due time completes', async () => {
        const occurrence = await readOccurrence(schedule.id, dueTime).catch(() => undefined);
        return occurrence?.state === 'succeeded';
      });
      const lines = await project.readLedger('kill');
      assertNoFurtherStart(lines, `${schedule.id}/${first}`, linesAtSuccess);
    }

    // 5. What the service says about it is right.
    const [last, late, recovered, ...others] = await project.history(schedule.id);
    assert.deepEqual(others, []);
    const states = (entry: Json) => entry.attempts.map(({ state }: Json) => state);
    assert.equal(last.dueAt, third);
    assert.deepEqual(states(last), ['succeeded']);
    assert.equal(late.dueAt, second);
    assert.deepEqual(states(late), ['succeeded']);
    assert.equal(recovered.dueAt, first);
    assertSameAcceptance(recovered);
    assert.deepEqual(recovered.attempts, completed.attempts, 'a saved success never changes');
    assert.deepEqual(states(recovered), ['interrupted', 'interrupted', 'succeeded']);

    // 6. And it is true: the file of the command, which the service cannot see, says the same.
    const { starts, ended } = await readLedger('kill');
    const [one, two, three, four, five] = starts;
    assert.ok(one && two && three && four && five, `5 starts, not ${starts.length}`);
    assert.deepEqual(
      starts.map(({ dueTime }) => dueTime),
      [first, first, first, second, third],
      'recovered with its own due time, never again after its result, then the next ones',
    );
    for (const { key, dueTime } of starts) assert.equal(key, `${schedule.id}/${dueTime}`);
    assert.equal(new Set(starts.map(({ id }) => id)).size, 5);
    assert.deepEqual(
      [...ended].sort(),
      [three.id, four.id, five.id].sort(),
      'only the first two were cut off',
    );
    assert.deepEqual(
      starts.map(({ lock }) => lock),
      ['free', 'free', 'free', 'free', 'free'],
      'nothing of an earlier attempt was alive at a start',
    );
    for (const { time, dueTime } of [one, five]) {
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
        const settings = { command: command(ledger, `sleep ${seconds}`), intervalSeconds: 1 };
        return { ...(await project.createSchedule(settings)), ledger };
      }),
    );

    // Meanwhile, no answer may ever show two running attempts of a schedule. Every success that was
    // seen is remembered: a kill must not change it or start its command again.
    const seenSuccesses = new Map<string, { entry: Json; linesAtSuccess: number }>();
    // The same for every acceptance: the work is owed from then on. One that is lost before any
    // answer has shown it stays invisible to this test.
    const seenAcceptances = new Map<string, string>();
    let isWatching = true;
    let answers = 0;
    const watching = (async () => {
      while (isWatching) {
        for (const { id, ledger } of schedules) {
          const { status, body } = await project.get(`/schedules/${id}/history?limit=5`);
          if (status !== 200) continue;
          answers += 1;
          const running = body.entries
            .flatMap(({ attempts }: Json) => attempts ?? [])
            .filter(({ state }: Json) => state === 'running');
          assert.ok(running.length <= 1, 'two running attempts');
          for (const entry of body.entries) {
            const key = `${id}/${entry.dueAt}`;
            if (entry.type === 'occurrence' && !seenAcceptances.has(key)) {
              seenAcceptances.set(key, entry.acceptedAt);
            }
            if (entry.state !== 'succeeded' || seenSuccesses.has(key)) continue;
            const linesAtSuccess = (await project.readLedger(ledger)).length;
            seenSuccesses.set(key, { entry, linesAtSuccess });
          }
        }
        await sleep(20);
      }
    })();
    const killing = (async () => {
      let crashes = 0;
      for (let kill = 0; kill < 20 && isWatching; kill += 1) {
        await sleep(200 + random() * 1_500);
        // Either the whole container or only the process of the service. Both check that it died.
        const isWholeContainer = random() < 0.5 || crashes === CRASHES_IN_A_ROW;
        crashes = isWholeContainer ? 0 : crashes + 1;
        await (isWholeContainer ? project.killService() : project.crashService());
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
    // Few of the slowest command, because hardly any of its runs is left alone.
    assert.ok(seenSuccesses.size >= 10, `only ${seenSuccesses.size} successes were seen`);

    for (const { id, createdAt, ledger } of schedules) {
      const completed = async () =>
        (await project.history(id)).filter(({ state }) => state === 'succeeded').length;
      const before = await completed();
      await waitUntil('the schedule carries on', async () => (await completed()) >= before + 2);

      let history: Json[] = [];
      let { starts, ended } = await readLedger(ledger);
      // The history shows an attempt before its command can have noted the start. So the newest one
      // needs a moment, but it has to follow. Whatever has ended is judged as it is.
      await waitUntil('the newest attempt has ended or noted its start', async () => {
        history = await project.history(id);
        ({ starts, ended } = await readLedger(ledger));
        const newest = history.find(({ type }) => type === 'occurrence');
        const from = Date.parse(newest.attempts.at(-1)?.startedAt);
        return (
          hasEnded(newest) ||
          starts.some(({ dueTime, time }) => dueTime === newest.dueAt && time >= from)
        );
      });
      const unmatched = new Set(starts);
      const successes = [...seenSuccesses].filter(([key]) => key.startsWith(`${id}/`));
      const lines = await project.readLedger(ledger);
      for (const [key, { entry, linesAtSuccess }] of successes) {
        assertNoFurtherStart(lines, key, linesAtSuccess);
        const now = history.find(({ dueAt }) => dueAt === entry.dueAt);
        assert.deepEqual(now, entry, 'a visible success never changes');
      }
      for (const [key, acceptedAt] of seenAcceptances) {
        if (!key.startsWith(`${id}/`)) continue;
        const now = history.find(({ dueAt }) => `${id}/${dueAt}` === key);
        const what = `accepted once, and in the history for ever: ${key}`;
        assert.deepEqual([now?.type, now?.acceptedAt], ['occurrence', acceptedAt], what);
      }
      let interruptions = 0;
      const occurrences = history.filter(({ type }) => type === 'occurrence');
      for (const [age, { dueAt, state, attempts }] of occurrences.entries()) {
        // These commands never fail. Once a later one was accepted, this one has to be done.
        if (age > 0 || hasEnded({ state })) {
          assert.equal(state, 'succeeded', `given up: ${ledger}, due ${dueAt}`);
          // Whatever the history says about its attempts, the command has to have run to its end.
          const runs = starts.filter(({ key }) => key === `${id}/${dueAt}`);
          assert.ok(
            runs.some((run) => ended.has(run.id)),
            `a success without a complete run in the file: ${ledger}, due ${dueAt}, ${JSON.stringify({ attempts, runs })}`,
          );
          assert.equal(attempts.at(-1)?.state, 'succeeded', `${ledger}, due ${dueAt}: no success`);
        }
        for (const [index, attempt] of attempts.entries()) {
          const from = Date.parse(attempt.startedAt);
          const until = Date.parse(attempts[index + 1]?.startedAt ?? '9999-01-01');
          const own = [...unmatched].filter(
            ({ dueTime, time }) => dueTime === dueAt && time >= from && time < until,
          );
          const what = `${ledger}, due ${dueAt}, attempt ${attempt.number}, ${attempt.state}: ${JSON.stringify(own)}`;
          if (attempt.state === 'interrupted') {
            // The kill can have come between the saving of the attempt and the start.
            assert.ok(own.length <= 1, what);
            interruptions += 1;
          } else {
            if (hasEnded(attempt)) assert.equal(attempt.state, 'succeeded', what);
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
      // Service and command can agree on a wrong due time, so the test calculates the right ones.
      for (const { dueTime } of starts) {
        const intervals = (Date.parse(dueTime) - Date.parse(createdAt)) / 1_000;
        assert.ok(
          Number.isInteger(intervals) && intervals >= 1,
          `${dueTime} is not a due time of a schedule created at ${createdAt}`,
        );
      }
      console.log(`${ledger}: ${starts.length} starts, ${interruptions} interrupted attempts`);
    }
  });

  test('the service answers nothing until the interruption is saved, however long that takes', async () => {
    const { id } = await project.createSchedule({ command: 'sleep 600', intervalSeconds: 1 });
    const path = `/schedules/${id}/history`;
    let running: Json;
    await waitUntil('it runs', async () => {
      running = (await project.history(id)).find(({ state }) => state === 'running');
      return running !== undefined;
    });
    const countFailures = async () =>
      (await project.compose('logs', '--no-color', 'scheduler')).split(
        'cannot record interruptions yet',
      ).length;
    const before = await countFailures();

    // Without the lock of the schedule, the new process cannot save what happened to its attempt.
    let release = () => Promise.resolve();
    await project.killService(async () => {
      release = await project.holdTransaction(
        `select from schedules where id = '${id}' for update`,
      );
    });
    try {
      await waitUntil('it could not be saved', async () => (await countFailures()) > before);
      const { status, body } = await project.get(path);
      assert.equal(status, 503, `it answers already: ${JSON.stringify(body)}`);
      assert.equal(body.error.code, 'starting');
    } finally {
      await release();
    }

    let answer: Json;
    await waitUntil('the first answer after the kill', async () => {
      answer = await project.get(path);
      return answer.status === 200;
    });
    // Not simply the oldest entry: due times that passed before it are a skipped range.
    const shown = answer.body.entries.find(({ dueAt }: Json) => dueAt === running.dueAt);
    assert.equal(shown.attempts[0].state, 'interrupted');
  });
});
