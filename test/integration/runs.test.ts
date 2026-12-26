import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, waitUntil, type Json } from './compose-project.ts';

// The commands write their own ledger: start or end, the time in ms, key and due time.
const NOTE = 'date +%s%3N) $SCHEDULER_IDEMPOTENCY_KEY $SCHEDULER_DUE_TIME" >> /data/';
const begin = (file: string) => `echo "start $(${NOTE}${file}`;
const end = (file: string) => `echo "end $(${NOTE}${file}`;
/** How late a command may start on a busy test machine. */
const TOLERANCE_MS = 1_000;
/** Notes a time in seconds that no correction of the clock changes, in steps of 10 ms. */
const noteUptime = (file: string) => `cut -d ' ' -f 1 /proc/uptime >> /data/${file}`;
const UPTIME_STEP_MS = 10;

describe('runs', () => {
  let project: ComposeProject;

  before(async () => {
    project = await ComposeProject.create('test/integration/compose.observer.yaml');
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
  });
  after(() => project.remove());

  const waitForEntries = (id: string, what: string, isDone: (entries: Json[]) => boolean) =>
    waitUntil(what, async () => isDone(await project.history(id)), 30_000);
  const completed = (entries: Json[]) =>
    entries.filter(({ state }) => state === 'succeeded' || state === 'failed');

  describe('side by side', { concurrency: true }, () => {
    test('a command runs on time, once per due time, with the right key and due time', async () => {
      const schedule = await project.createSchedule({
        command: begin('on-time'),
        intervalSeconds: 2,
      });
      await waitForEntries(schedule.id, '4 results', (entries) => completed(entries).length >= 4);

      const starts = await project.readLedger('on-time');
      const occurrences = completed(await project.history(schedule.id)).reverse();
      assert.ok(starts.length >= 4);
      for (const [index, [, time, key, dueTime]] of starts.slice(0, 4).entries()) {
        const due = Date.parse(schedule.createdAt) + (index + 1) * 2_000;
        assert.equal(dueTime, new Date(due).toISOString());
        assert.equal(key, `${schedule.id}/${dueTime}`);
        const delay = Number(time) - due;
        assert.ok(delay >= 0 && delay < TOLERANCE_MS, `started ${delay} ms after the due time`);
        assert.equal(occurrences[index].dueAt, dueTime);
        assert.equal(occurrences[index].attempts.length, 1);
      }
    });

    test('success, an exit code and a signal are recorded as they happened', async () => {
      const cases = [
        {
          command: 'sleep 0.5',
          state: 'succeeded',
          reason: null,
          detail: null,
          exitCode: 0,
          signal: null,
        },
        {
          command: 'sleep 0.5; exit 3',
          state: 'failed',
          reason: 'exit_code',
          detail: 'the command ended with exit code 3',
          exitCode: 3,
          signal: null,
        },
        {
          command: 'sleep 0.5; kill -TERM $$',
          state: 'failed',
          reason: 'signal',
          detail: 'the command was ended by SIGTERM',
          exitCode: null,
          signal: 'SIGTERM',
        },
      ];
      await Promise.all(
        cases.map(async ({ command, state, reason, detail, exitCode, signal }) => {
          const { id, createdAt } = await project.createSchedule({ command, intervalSeconds: 3 });
          await waitForEntries(id, 'a result', (entries) => completed(entries).length >= 1);

          const [occurrence] = completed(await project.history(id)).reverse();
          const due = Date.parse(createdAt) + 3_000;
          assert.equal(occurrence.type, 'occurrence');
          assert.equal(occurrence.dueAt, new Date(due).toISOString());
          assert.equal(occurrence.state, state);
          assert.equal(occurrence.attempts.length, 1);
          const { startedAt, endedAt, durationMs, ...attempt } = occurrence.attempts[0];
          assert.deepEqual(attempt, {
            number: 1,
            kind: 'first',
            state,
            exitCode,
            signal,
            timeLimit: { seconds: 3_600, reached: false, killed: false },
            reason,
            detail,
          });
          assert.ok(Date.parse(startedAt) >= due);
          assert.ok(Date.parse(startedAt) < due + TOLERANCE_MS);
          assert.ok(durationMs >= 500 && durationMs < 500 + TOLERANCE_MS, `${durationMs} ms`);
          assert.ok(Date.parse(endedAt) >= Date.parse(startedAt) + 500);
        }),
      );
    });

    test('a running command is shown as running', async () => {
      const { id } = await project.createSchedule({ command: 'sleep 60', intervalSeconds: 1 });
      let occurrence: Json;
      let firstDueAt: string | undefined;
      // Its start is saved a moment before the launch, so an attempt alone does not say that it runs.
      await waitForEntries(id, 'a running command', (entries) => {
        occurrence = entries[0];
        firstDueAt ??= entries.findLast(({ type }) => type === 'occurrence')?.dueAt;
        return occurrence?.state === 'running';
      });
      assert.equal(occurrence.dueAt, firstDueAt, 'the first one runs, and no later one');
      assert.equal(occurrence.attempts.length, 1);
      const { startedAt, ...attempt } = occurrence.attempts[0];
      assert.ok(startedAt);
      assert.deepEqual(attempt, {
        number: 1,
        kind: 'first',
        state: 'running',
        endedAt: null,
        durationMs: null,
        exitCode: null,
        signal: null,
        timeLimit: { seconds: 3_600, reached: null, killed: null },
        reason: null,
        detail: null,
      });
    });

    test('a long command never overlaps, runs the latest due time and delays nobody', async () => {
      const [slow, quick] = await Promise.all([
        project.createSchedule({
          command: `${begin('slow')}; sleep 3.4; ${end('slow')}`,
          intervalSeconds: 1,
        }),
        project.createSchedule({ command: begin('quick'), intervalSeconds: 1 }),
      ]);
      await waitForEntries(slow.id, '3 results', (entries) => completed(entries).length >= 3);

      const ledger = await project.readLedger('slow');
      ledger.forEach(([event], index) => {
        assert.equal(event, index % 2 === 0 ? 'start' : 'end', 'never two at the same time');
      });
      const starts = ledger.filter(([event]) => event === 'start').slice(0, 3);
      const history = await project.history(slow.id);
      const created = Date.parse(slow.createdAt);
      starts.forEach(([, time, , dueTime], index) => {
        const due = Date.parse(dueTime ?? '');
        const age = Number(time) - due;
        assert.ok(age >= 0 && age < 1_000 + TOLERANCE_MS, `the due time was ${age} ms old`);

        const previous = index === 0 ? created : Date.parse(starts[index - 1]?.[3] ?? '');
        const between = history.filter(
          ({ type, lastDueAt }) =>
            type === 'skipped' && Date.parse(lastDueAt) > previous && Date.parse(lastDueAt) < due,
        );
        const skipped = (due - previous) / 1_000 - 1;
        assert.equal(between.length, skipped === 0 ? 0 : 1);
        if (skipped > 0) {
          const [range] = between;
          assert.equal(range.firstDueAt, new Date(previous + 1_000).toISOString());
          assert.equal(range.lastDueAt, new Date(due - 1_000).toISOString());
          assert.equal(range.dueTimes, skipped);
          assert.equal(range.rule.acceptedDueAt, dueTime);
        }
        if (index > 0) assert.ok(skipped >= 2, 'the command took longer than 3 intervals');
      });

      const quickStarts = await project.readLedger('quick');
      assert.ok(quickStarts.length >= 9);
      quickStarts.forEach(([, time], index) => {
        const delay = Number(time) - (Date.parse(quick.createdAt) + (index + 1) * 1_000);
        assert.ok(delay >= 0 && delay < TOLERANCE_MS, `quick start ${index} was ${delay} ms late`);
      });
    });

    test('a command gets its own variables and directory and nothing from the service', async () => {
      const { id } = await project.createSchedule({
        command: 'env -0 | tr "\\n\\0" "|\\n" > /data/environment; pwd >> /data/environment',
        intervalSeconds: 1,
        env: { GREETING: 'two\nlines', PATH: '/usr/bin:/bin' },
        workingDirectory: '/usr/share',
      });
      await waitForEntries(id, 'a result', (entries) => completed(entries).length >= 1);

      const lines = (await project.readLedger('environment')).map((words) => words.join(' '));
      assert.equal(lines.at(-1), '/usr/share');
      assert.ok(lines.includes('GREETING=two|lines'));
      assert.ok(lines.includes('PATH=/usr/bin:/bin'));
      const names = lines.slice(0, -1).map((line) => line.split('=')[0]);
      assert.deepEqual(names.filter((name) => name !== '_' && name !== 'OLDPWD').sort(), [
        'GREETING',
        'PATH',
        'PWD',
        'SCHEDULER_DUE_TIME',
        'SCHEDULER_IDEMPOTENCY_KEY',
      ]);
    });

    test('pages show every entry once, newest first, also while new ones arrive', async () => {
      const { id } = await project.createSchedule({ command: 'sleep 1.2', intervalSeconds: 1 });
      await waitForEntries(id, '6 entries', (entries) => entries.length >= 6);
      const before = await project.history(id);

      const paged: Json[] = [];
      let cursor = '';
      do {
        const { body } = await project.get(`/schedules/${id}/history?limit=2${cursor}`);
        assert.ok(body.entries.length <= 2);
        paged.push(...body.entries);
        cursor = body.nextCursor === null ? '' : `&cursor=${encodeURIComponent(body.nextCursor)}`;
        await sleep(700); // Meanwhile new due times pass and are accepted.
      } while (cursor !== '');

      const position = (entry: Json) => Date.parse(entry.dueAt ?? entry.lastDueAt);
      const positions = paged.map(position);
      assert.deepEqual(
        positions,
        [...new Set(positions)].sort((a, b) => b - a),
      );
      for (const entry of before) assert.ok(positions.includes(position(entry)));
      const newest = await project.history(id);
      assert.ok(position(newest[0]) > (positions[0] ?? 0), 'new entries arrived meanwhile');
    });
  });

  test('the history of an unknown schedule and wrong page settings are refused', async () => {
    const { id } = await project.createSchedule({ command: 'true', intervalSeconds: 3600 });
    assert.deepEqual((await project.get(`/schedules/${id}/history`)).body, {
      awaiting: null,
      entries: [],
      nextCursor: null,
    });
    const unknown = '2b0c3c0e-51c6-4b0e-8f3e-0e4b9c6f1a11';
    assert.equal((await project.get(`/schedules/${unknown}/history`)).status, 404);
    for (const query of ['limit=0', 'limit=101', 'limit=x', 'cursor=yesterday', 'page=2']) {
      const { status, body } = await project.get(`/schedules/${id}/history?${query}`);
      assert.equal(status, 400, query);
      assert.ok(body.error.message.includes(query.split('=')[0]), body.error.message);
    }
  });

  test('a result is saved after an outage of the database, and the command is not repeated', async () => {
    const { id } = await project.createSchedule({
      // Its own duration first: once `outage` has its last line, the test goes on.
      command: `${noteUptime('outage-uptime')}; ${begin('outage')}
        until [ -e /data/outage-end ]; do sleep 0.05; done
        ${noteUptime('outage-uptime')}; ${end('outage')}; exit 7`,
      intervalSeconds: 5,
    });
    await waitForEntries(id, 'a running command', (entries) => entries[0]?.state === 'running');

    await project.compose('stop', '--timeout', '5', 'db');
    await project.giveSign('outage-end');
    await waitUntil('the command ends during the outage', async () => {
      return (await project.readLedger('outage')).length === 2;
    });
    await sleep(1_000);
    await project.compose('start', 'db');
    await project.waitForHealth(200);
    await waitForEntries(id, 'the result', (entries) => completed(entries).length >= 1);

    const [occurrence] = completed(await project.history(id)).reverse();
    assert.equal(occurrence.attempts.length, 1);
    assert.equal(occurrence.attempts[0].exitCode, 7);
    const { durationMs } = occurrence.attempts[0];
    const lines = (await project.readLedger('outage')).filter(
      ([, , , dueTime]) => dueTime === occurrence.dueAt,
    );
    assert.deepEqual(
      lines.map(([event]) => event),
      ['start', 'end'],
    );
    // Both with a clock that nobody corrects. The service rounds as well.
    const [[from] = [], [to] = []] = await project.readLedger('outage-uptime');
    const more = durationMs - (Number(to) - Number(from)) * 1_000;
    const isRight = more > -UPTIME_STEP_MS - 1 && more < TOLERANCE_MS;
    assert.ok(isRight, `${more} ms more than the command has noted`);
  });
});
