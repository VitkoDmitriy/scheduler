import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, waitUntil, type Json } from './compose-project.ts';

const TOLERANCE_MS = 1_000;
/** One start in the ledger: its time and its due time, both in ms. */
const note = (event: string, ledger: string) =>
  `echo "${event} $(date +%s%3N) $SCHEDULER_DUE_TIME $SCHEDULER_IDEMPOTENCY_KEY" >> /data/${ledger}`;

describe('due times that do not run', () => {
  let project: ComposeProject;

  before(async () => {
    project = await ComposeProject.create('test/integration/compose.observer.yaml');
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
  });
  after(() => project.remove());

  const read = async (id: string): Promise<Json> => {
    const { status, body } = await project.get(`/schedules/${id}/history?limit=100`);
    assert.equal(status, 200);
    return body;
  };
  const completed = async (id: string): Promise<number> => {
    const { body } = await project.get(`/schedules/${id}/history?limit=100`);
    return (body?.entries ?? []).filter(({ state }: Json) => state === 'succeeded').length;
  };
  const readLedger = async (ledger: string) =>
    (await project.readLedger(ledger)).map(([event, time, dueTime, key]) => ({
      event,
      time: Number(time),
      due: Date.parse(dueTime ?? ''),
      key,
    }));
  const iso = (time: number) => new Date(time).toISOString();

  /** Every due time from the first one up to the newest that is shown appears exactly once. */
  const assertComplete = (
    { entries, awaiting }: Json,
    { createdAt }: { createdAt: string },
    interval: number,
  ) => {
    const ranges = entries.map((entry: Json) =>
      entry.type === 'occurrence'
        ? { first: entry.dueAt, last: entry.dueAt, count: 1 }
        : { first: entry.firstDueAt, last: entry.lastDueAt, count: entry.dueTimes },
    );
    if (awaiting) {
      ranges.unshift({
        first: awaiting.firstDueAt,
        last: awaiting.lastDueAt,
        count: awaiting.dueTimes,
      });
    }
    let next = Date.parse(createdAt) + interval;
    for (const { first, last, count } of ranges.reverse()) {
      assert.equal(first, iso(next), 'no due time is missing or shown twice');
      assert.equal((Date.parse(last) - Date.parse(first)) / interval + 1, count);
      next = Date.parse(last) + interval;
    }
  };

  test('stopped across three due times: one run for the third, two skipped, the fourth on time', async () => {
    const interval = 4_000;
    const schedule = await project.createSchedule({
      command: note('start', 'stopped'),
      intervalSeconds: 4,
    });
    const due = (number: number) => Date.parse(schedule.createdAt) + number * interval;
    await project.compose('stop', '--timeout', '1', 'scheduler');
    await sleep(due(3) + 500 - Date.now());
    await project.compose('start', 'scheduler');
    await waitUntil('two results', async () => (await completed(schedule.id)) >= 2);

    const history = await read(schedule.id);
    assertComplete(history, schedule, interval);
    const starts = await readLedger('stopped');
    assert.deepEqual(
      starts.slice(0, 2).map((start) => start.due),
      [due(3), due(4)],
    );
    assert.ok((starts[0]?.time ?? Infinity) < due(4), 'inconclusive: the restart took too long');
    assert.ok((starts[1]?.time ?? Infinity) - due(4) < TOLERANCE_MS, 'the fourth is on time');

    const [third, gap] = history.entries.slice(-2);
    assert.equal(third.dueAt, iso(due(3)));
    assert.deepEqual(third.circumstances, { unfinishedOccurrence: null });
    assert.deepEqual(gap, {
      type: 'skipped',
      firstDueAt: iso(due(1)),
      lastDueAt: iso(due(2)),
      dueTimes: 2,
      decidedAt: third.acceptedAt,
      rule: { reason: 'newer_due_time_accepted', acceptedDueAt: iso(due(3)) },
      circumstances: { unfinishedOccurrence: null },
    });
  });

  test('killed while a late run was unfinished: first that run, then the latest due time', async () => {
    const interval = 3_000;
    const schedule = await project.createSchedule({
      command: `${note('start', 'killed')}; sleep 5; ${note('end', 'killed')}`,
      intervalSeconds: 3,
    });
    const due = (number: number) => Date.parse(schedule.createdAt) + number * interval;
    // The command is still running at its second due time. The third one passes without a service.
    await sleep(due(2) + 500 - Date.now());
    await project.compose('kill', '--signal', 'SIGKILL', 'scheduler');
    assert.equal((await readLedger('killed')).length, 1, 'one start, still running');
    await sleep(due(3) + 200 - Date.now());
    await project.compose('start', 'scheduler');
    await waitUntil('two results', async () => (await completed(schedule.id)) >= 2);

    const history = await read(schedule.id);
    assertComplete(history, schedule, interval);
    const [first, again, end, next] = await readLedger('killed');
    assert.ok(first && again && end && next);
    assert.deepEqual([first.event, again.event, end.event], ['start', 'start', 'end']);
    assert.deepEqual([first.due, again.due], [due(1), due(1)]);
    assert.equal(first.key, again.key);
    const latest = due(Math.floor((next.time - due(0)) / interval));
    assert.ok([latest, latest - interval].includes(next.due), 'then the latest due time');

    const oldestFirst = history.entries.reverse();
    const [recovered, gap, accepted] = oldestFirst;
    assert.equal(recovered.dueAt, iso(due(1)));
    assert.equal(accepted.dueAt, iso(next.due));
    const { endedAt } = gap.circumstances.unfinishedOccurrence;
    assert.ok(Date.parse(endedAt) >= end.time && Date.parse(endedAt) < end.time + TOLERANCE_MS);
    assert.deepEqual(gap, {
      type: 'skipped',
      firstDueAt: iso(due(2)),
      lastDueAt: iso(next.due - interval),
      dueTimes: (next.due - due(2)) / interval,
      decidedAt: accepted.acceptedAt,
      rule: { reason: 'newer_due_time_accepted', acceptedDueAt: iso(next.due) },
      circumstances: { unfinishedOccurrence: { dueAt: iso(due(1)), endedAt } },
    });
  });

  test('due times that wait behind a long run are shown, and a short schedule stays on time', async () => {
    const [long, short] = await Promise.all([
      project.createSchedule({ command: 'sleep 4.5', intervalSeconds: 1 }),
      project.createSchedule({ command: note('start', 'short'), intervalSeconds: 1 }),
    ]);
    const due = (number: number) => Date.parse(long.createdAt) + number * 1_000;
    await sleep(due(4) + 300 - Date.now());

    const during = await read(long.id);
    assertComplete(during, long, 1_000);
    assert.equal(during.entries.length, 1);
    assert.equal(during.entries[0].state, 'running');
    assert.equal(during.awaiting.firstDueAt, iso(due(2)));
    assert.ok(during.awaiting.dueTimes >= 3);
    assert.equal(during.awaiting.blockedBy, iso(due(1)));

    // At any moment of several runs, every due time is accounted for exactly once.
    await waitUntil('two results', async () => {
      assertComplete(await read(long.id), long, 1_000);
      return (await completed(long.id)) >= 2;
    });
    const starts = await readLedger('short');
    assert.ok(starts.length >= 8);
    for (const [index, { time, due: dueTime }] of starts.entries()) {
      assert.equal(dueTime, Date.parse(short.createdAt) + (index + 1) * 1_000);
      assert.ok(time - dueTime < TOLERANCE_MS, `${time - dueTime} ms late`);
    }
  });
});
