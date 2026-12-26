import assert from 'node:assert/strict';
import { once } from 'node:events';
import http from 'node:http';
import { text } from 'node:stream/consumers';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, waitUntil, type Json } from './compose-project.ts';

const TOLERANCE_MS = 1_000;
/** Between the machine and the containers. */
const CLOCK_DIFFERENCE_MS = 50;
/** One start in the ledger: its time and its due time, both in ms. */
const note = (event: string, ledger: string) =>
  `echo "${event} $(date +%s%3N) $SCHEDULER_DUE_TIME $SCHEDULER_IDEMPOTENCY_KEY" >> /data/${ledger}`;

const NEWER = {
  reason: 'newer_due_time_accepted',
  detail: 'a newer due time had passed too and was accepted instead',
};

/** Every COMMIT with such a change of an occurrence takes longer. */
const slowCommit = (change: string, condition: string, seconds: number) => `
  create function wait_at_commit() returns trigger language plpgsql
    as $$ begin perform pg_sleep(${seconds}); return null; end $$;
  create constraint trigger slow_commit ${change} on occurrences deferrable initially deferred
    for each row when (${condition}) execute function wait_at_commit()`;

describe('due times that do not run', () => {
  let project: ComposeProject;

  before(async () => {
    project = await ComposeProject.create('test/integration/compose.observer.yaml');
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
  });
  after(() => project.remove());

  const read = async (id: string): Promise<Json> => {
    const askedAt = Date.now();
    const { status, body } = await project.get(`/schedules/${id}/history?limit=100`);
    assert.equal(status, 200);
    return { ...body, askedAt };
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

  /** Every due time that had passed when the answer was put together appears exactly once. */
  const assertComplete = (
    { entries, awaiting, askedAt }: Json,
    { createdAt }: { createdAt: string },
    interval: number,
  ) => {
    // The answer is newer than its request, and newer than every end that it shows.
    const ends = entries.flatMap(({ attempts = [] }: Json) =>
      attempts.map(({ endedAt }: Json) => (endedAt === null ? 0 : Date.parse(endedAt))),
    );
    const answeredAt = Math.max(askedAt - CLOCK_DIFFERENCE_MS, ...ends);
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
    assert.ok(next > answeredAt, `${iso(next)} is missing in an answer after ${iso(answeredAt)}`);
  };

  test('stopped across due times: one run for the latest, the others skipped, the next on time', async () => {
    // Long enough for one command of Docker before the first due time.
    const interval = 8_000;
    const schedule = await project.createSchedule({
      command: note('start', 'stopped'),
      intervalSeconds: interval / 1_000,
    });
    const due = (number: number) => Date.parse(schedule.createdAt) + number * interval;
    await project.compose('stop', '--timeout', '1', 'scheduler');
    await sleep(due(3) + 500 - Date.now());
    await project.compose('start', 'scheduler');
    await waitUntil('two results', async () => (await completed(schedule.id)) >= 2);

    const history = await read(schedule.id);
    assertComplete(history, schedule, interval);
    const starts = await readLedger('stopped');
    const [late, next] = starts;
    assert.ok(late && next);
    // However long the restart took: the latest due time when the service was back. One more can
    // have passed between the decision and the first line of the command.
    const latest = due(Math.floor((late.time - due(0)) / interval));
    assert.ok([latest, latest - interval].includes(late.due), 'the latest due time');
    assert.ok(late.due >= due(3), 'at least two have passed without the service');
    assert.equal(next.due, late.due + interval);
    assert.ok(next.time - next.due < TOLERANCE_MS, 'the next one is on time');

    const [accepted, gap] = history.entries.slice(-2);
    assert.equal(accepted.dueAt, iso(late.due));
    assert.deepEqual(accepted.circumstances, { previousOccurrence: null });
    assert.deepEqual(gap, {
      type: 'skipped',
      firstDueAt: iso(due(1)),
      lastDueAt: iso(late.due - interval),
      dueTimes: (late.due - due(1)) / interval,
      decidedAt: accepted.acceptedAt,
      rule: { ...NEWER, acceptedDueAt: iso(late.due) },
      circumstances: { previousOccurrence: null },
    });
  });

  test('killed while a late run was unfinished: first that run, then the latest due time', async () => {
    const interval = 3_000;
    const schedule = await project.createSchedule({
      command: `${note('start', 'killed')}; until [ -e /data/killed-go-on ]; do sleep 0.05; done
        ${note('end', 'killed')}`,
      intervalSeconds: 3,
    });
    const due = (number: number) => Date.parse(schedule.createdAt) + number * interval;
    // The command is still running at its second due time. The third one passes without a service.
    await sleep(due(2) + 500 - Date.now());
    await project.kill();
    assert.equal((await readLedger('killed')).length, 1);
    await sleep(due(3) + 200 - Date.now());
    await project.compose('start', 'scheduler');
    await project.waitForHealth(200);
    await project.giveSign('killed-go-on');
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
    const { unfinishedUntilAtLeast } = gap.circumstances.previousOccurrence;
    const afterEnd = Date.parse(unfinishedUntilAtLeast) - end.time;
    assert.ok(afterEnd >= 0 && afterEnd < TOLERANCE_MS, `${afterEnd} ms after the end`);
    assert.deepEqual(gap, {
      type: 'skipped',
      firstDueAt: iso(due(2)),
      lastDueAt: iso(next.due - interval),
      dueTimes: (next.due - due(2)) / interval,
      decidedAt: accepted.acceptedAt,
      rule: { ...NEWER, acceptedDueAt: iso(next.due) },
      circumstances: {
        previousOccurrence: { dueAt: iso(due(1)), unfinishedUntilAtLeast, plannedRetries: [] },
      },
    });
    assert.deepEqual(accepted.circumstances, gap.circumstances);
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

  test('an answer that has waited for a connection leaves out no due time', async () => {
    // Between the result of a run and the next acceptance, only the time of the answer decides
    // whether a due time that has just passed is shown. So that moment is made longer.
    await project.sql(slowCommit('after insert', 'true', 0.8));
    try {
      const schedule = await project.createSchedule({
        // Ends shortly after a due time in some of the runs.
        command: 'sleep $(shuf -n 1 -e 0.95 1.00 1.05 1.10 1.15)',
        intervalSeconds: 1,
      });
      await waitUntil('the first result', async () => (await completed(schedule.id)) >= 1);
      // Far more requests than the service has connections to its database. They keep their own ones
      // to the service: with a new one each time, the machine would run out of ports.
      const agent = new http.Agent({ keepAlive: true });
      const path = `/schedules/${schedule.id}/history?limit=100`;
      const readAgain = async (): Promise<Json> => {
        const askedAt = Date.now();
        const request = http.get({ host: '127.0.0.1', port: project.port, path, agent });
        const [response] = (await once(request, 'response')) as [http.IncomingMessage];
        assert.equal(response.statusCode, 200);
        return { ...JSON.parse(await text(response)), askedAt };
      };
      const until = Date.now() + 20_000;
      // In steps, because macOS resets more than 128 new connections at once.
      for (let count = 100; Date.now() < until; count = Math.min(count + 100, 300)) {
        const answers = await Promise.all(Array.from({ length: count }, readAgain));
        for (const answer of answers) assertComplete(answer, schedule, 1_000);
      }
      agent.destroy();
    } finally {
      await project.sql('drop function wait_at_commit() cascade');
    }
  });

  const IS_END = 'old.outcome is null and new.outcome is not null';
  /** Adds the due times that wait now, each with the occurrence that is said to hold it up. */
  const noteHeldUp = (heldUpBy: Map<string, string>, { awaiting }: Json, interval: number) => {
    for (let index = 0; awaiting?.blockedBy && index < awaiting.dueTimes; index += 1) {
      heldUpBy.set(iso(Date.parse(awaiting.firstDueAt) + index * interval), awaiting.blockedBy);
    }
  };
  /** Returns how many of them are decided by now. Each of those has to name that occurrence. */
  const countNamedLater = (heldUpBy: Map<string, string>, { entries }: Json): number => {
    let compared = 0;
    for (const [dueAt, blockedBy] of heldUpBy) {
      const entry = entries.find((one: Json) =>
        one.type === 'occurrence'
          ? one.dueAt === dueAt
          : one.firstDueAt <= dueAt && dueAt <= one.lastDueAt,
      );
      if (!entry) continue; // Still awaiting.
      const { previousOccurrence } = entry.circumstances;
      assert.equal(previousOccurrence?.dueAt, blockedBy, `${dueAt} was held up`);
      compared += 1;
    }
    return compared;
  };

  test('what an unfinished occurrence visibly held up names it later, however long saving takes', async () => {
    await project.sql(slowCommit('after update', IS_END, 2.2));
    try {
      const schedule = await project.createSchedule({ command: 'true', intervalSeconds: 1 });
      const heldUpBy = new Map<string, string>();
      await waitUntil('three results', async () => {
        noteHeldUp(heldUpBy, await read(schedule.id), 1_000);
        return (await completed(schedule.id)) >= 3;
      });
      const history = await read(schedule.id);
      assertComplete(history, schedule, 1_000);
      const compared = countNamedLater(heldUpBy, history);
      assert.ok(compared >= 3, `inconclusive: only ${compared} due times were held up`);
    } finally {
      await project.sql('drop function wait_at_commit() cascade');
    }
  });

  test('the same after a pause during which the command went on', async () => {
    const interval = 2_000;
    await project.sql(slowCommit('after update', IS_END, 2.2));
    try {
      const { id, createdAt } = await project.createSchedule({
        command: 'sleep 3',
        intervalSeconds: 2,
      });
      const due = (number: number) => Date.parse(createdAt) + number * interval;
      const change = async (name: 'pause' | 'resume') =>
        assert.equal((await project.post(`/schedules/${id}/${name}`, undefined)).status, 200);
      await sleep(due(1) + 800 - Date.now());
      await change('pause');
      await sleep(due(2) + 400 - Date.now());
      await change('resume');
      // It ends before the third due time, but that is saved only afterwards.
      const { entries } = await read(id);
      const first = entries.at(-1);
      assert.equal(first.state, 'running', 'inconclusive: it had already ended');
      const heldUpBy = new Map<string, string>();
      await waitUntil('two results', async () => {
        noteHeldUp(heldUpBy, await read(id), interval);
        return (await completed(id)) >= 2;
      });
      assert.equal(heldUpBy.get(iso(due(3))), first.dueAt, 'inconclusive: nothing was held up');
      const history = await read(id);
      assertComplete(history, { createdAt }, interval);
      assert.ok(countNamedLater(heldUpBy, history) >= 1, 'inconclusive: nothing is decided yet');
    } finally {
      await project.sql('drop function wait_at_commit() cascade');
    }
  });
});
