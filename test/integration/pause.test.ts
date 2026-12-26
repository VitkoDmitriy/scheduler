import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, hasEnded, waitUntil, type Json } from './compose-project.ts';

const TOLERANCE_MS = 1_500;
/** How far the clocks of the test and of the containers can be apart. */
const CLOCKS_MS = 50;
const NOTE =
  'note() { echo "$1 $(date +%s%3N) $SCHEDULER_DUE_TIME $SCHEDULER_IDEMPOTENCY_KEY" >> "/data/$LEDGER"; };';
const iso = (time: number) => new Date(time).toISOString();

// Those that kill the service have one of their own.
describe('pause and resume', { concurrency: true }, () => {
  const createProject = async (...files: string[]): Promise<ComposeProject> => {
    const project = await ComposeProject.create('test/integration/compose.observer.yaml', ...files);
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
    return project;
  };
  const readStarts = async (project: ComposeProject, ledger: string) =>
    (await project.readLedger(ledger).catch(() => []))
      .filter(([event]) => event === 'start')
      .map(([, time, dueTime, key]) => ({ time: Number(time), dueTime, key }));
  /** Returns when it was sent, and when the caller knew that it holds. */
  const request = async (project: ComposeProject, id: string, name: 'pause' | 'resume') => {
    const sentAt = Date.now();
    const { status, body } = await project.post(`/schedules/${id}/${name}`, undefined);
    assert.equal(status, 200);
    assert.equal(body.state, name === 'pause' ? 'paused' : 'active');
    return { schedule: body, sentAt, confirmedAt: Date.now() };
  };
  /** Compares times, because a start can come between the last look at the file and the resume. */
  const assertNotBeforeResume = (starts: { time: number }[], sentAt: number) => {
    for (const { time } of starts) {
      const early = sentAt - time;
      assert.ok(early <= CLOCKS_MS, `started ${early} ms before the resume was sent`);
    }
  };
  const readHistory = async (project: ComposeProject, id: string): Promise<Json> => {
    const { status, body } = await project.get(`/schedules/${id}/history?limit=100`);
    assert.equal(status, 200);
    return body;
  };

  describe('with a restart while a command runs', () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    test('the interrupted run is held, and runs again after the resume (V1, V4)', async () => {
      const INTERVAL_MS = 4_000;
      const { id, createdAt } = await project.createSchedule({
        command: `${NOTE} note start; until [ -e /data/held-end ]; do sleep 0.1; done; note end`,
        intervalSeconds: INTERVAL_MS / 1_000,
        env: { LEDGER: 'held' },
      });
      const due = (number: number) => Date.parse(createdAt) + number * INTERVAL_MS;
      await waitUntil('the start', async () => (await readStarts(project, 'held')).length === 1);
      await request(project, id, 'pause');
      const running = (await readHistory(project, id)).entries[0];
      assert.equal(running.state, 'running', 'a pause does not end a command');
      await project.killService(async () => {
        const { length } = await project.readLedger('held');
        assert.equal(length, 1, 'inconclusive: it had already ended');
      });

      // The first answer already says what happened (V4), and that the run is held (V1).
      let answer = await project.get(`/schedules/${id}/history`);
      await waitUntil('the first answer after the kill', async () => {
        if (answer.status !== 200) answer = await project.get(`/schedules/${id}/history`);
        return answer.status === 200;
      });
      const isHeld = (entry: Json) => {
        assert.equal(entry.dueAt, iso(due(1)));
        assert.equal(entry.state, 'waiting');
        assert.deepEqual(entry.waiting, {
          for: 'recovery',
          retry: null,
          reason: 'paused',
          detail: 'the schedule is paused',
          until: null,
        });
        assert.deepEqual(
          entry.attempts.map(({ state }: Json) => state),
          ['interrupted'],
        );
      };
      isHeld(answer.body.entries[0]);

      // At least one more due time passes after the restart.
      const passed = Math.max(3, Math.ceil((Date.now() - due(0)) / INTERVAL_MS));
      await sleep(due(passed) + 500 - Date.now());
      assert.equal((await readStarts(project, 'held')).length, 1, 'nothing starts while paused');
      isHeld((await readHistory(project, id)).entries[0]);

      await project.giveSign('held-end');
      const { schedule: resumed, sentAt, confirmedAt } = await request(project, id, 'resume');
      const upcoming = Date.parse(resumed.nextDueAt);
      assert.ok(
        upcoming >= due(passed + 1) && (upcoming - due(0)) % INTERVAL_MS === 0,
        'the old rhythm',
      );
      await waitUntil('two starts more', async () => {
        return (await readStarts(project, 'held')).length >= 3;
      });
      const [first, again, next] = await readStarts(project, 'held');
      assert.ok(first && again && next);
      assertNotBeforeResume([again, next], sentAt);
      assert.deepEqual([again.dueTime, again.key], [first.dueTime, first.key]);
      assert.ok(again.time - confirmedAt < TOLERANCE_MS, 'eligible at once');
      assert.equal(next.dueTime, resumed.nextDueAt, 'then the next due time');
    });
  });

  describe('while no place is free', () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject('test/integration/compose.two-places.yaml');
    });
    after(() => project.remove());

    test('an accepted run without an attempt is held, also after a restart', async () => {
      const long = { command: 'sleep 4', intervalSeconds: 1 };
      const blockers = await Promise.all([1, 2].map(() => project.createSchedule(long)));
      await waitUntil('both places are taken', async () => {
        const histories = await Promise.all(blockers.map(({ id }) => project.history(id)));
        return histories.every(([newest]) => newest?.state === 'running');
      });
      const { id } = await project.createSchedule({
        command: `${NOTE} note start`,
        intervalSeconds: 1,
        env: { LEDGER: 'accepted' },
      });
      const read = async () => (await readHistory(project, id)).entries.at(-1);
      let accepted: Json;
      await waitUntil('the due time is accepted', async () => (accepted = await read()));
      assert.equal(accepted.waiting?.reason, 'no_place', 'inconclusive: it has already started');
      await request(project, id, 'pause');
      const held = {
        ...accepted,
        waiting: {
          for: 'first_attempt',
          retry: null,
          reason: 'paused',
          detail: 'the schedule is paused',
          until: null,
        },
      };
      assert.deepEqual(await read(), held);

      await project.killService();
      await project.waitForHealth(200);
      // Long enough for each blocker to end and to leave its place.
      await sleep(6_000);
      assert.deepEqual(await read(), held);
      assert.deepEqual(await readStarts(project, 'accepted'), []);

      const { sentAt } = await request(project, id, 'resume');
      await waitUntil('the start', async () => {
        return (await readStarts(project, 'accepted')).length > 0;
      });
      const starts = await readStarts(project, 'accepted');
      assertNotBeforeResume(starts, sentAt);
      const [first] = starts;
      assert.deepEqual([first?.dueTime, first?.key], [accepted.dueAt, `${id}/${accepted.dueAt}`]);
      assert.equal((await read()).attempts.length, 1);
    });
  });

  describe('while a retry waits', () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    test('a short pause changes nothing, a long one holds the retry, also after a restart', async () => {
      const INTERVAL_MS = 14_000;
      const create = (LEDGER: string) =>
        project.createSchedule({
          command: `${NOTE} note start; sleep 1; [ -e "/data/$LEDGER.once" ] && exit; touch "/data/$LEDGER.once"; exit 1`,
          intervalSeconds: INTERVAL_MS / 1_000,
          retries: 1,
          env: { LEDGER },
        });
      const [short, long] = await Promise.all([create('short'), create('long')]);
      const due = (number: number) => Date.parse(long.createdAt) + number * INTERVAL_MS;

      // The long one is paused while its command runs. The failure is saved and its retry planned.
      await waitUntil('the start', async () => (await readStarts(project, 'long')).length === 1);
      const pausing = Date.now();
      const { schedule: paused, confirmedAt } = await request(project, long.id, 'pause');
      const pausedAt = Date.parse(paused.pausedAt);
      assert.ok(pausedAt >= pausing - 50 && pausedAt <= confirmedAt + 50);
      assert.equal(paused.nextDueAt, null);
      let held: Json;
      await waitUntil('the failure', async () => {
        held = (await readHistory(project, long.id)).entries[0];
        return held.waiting?.for === 'retry';
      });
      const planned = Date.parse(held.attempts[0].endedAt) + 10_000;
      const waiting = {
        for: 'retry',
        retry: { number: 1, plannedAt: iso(planned) },
        reason: 'paused',
        detail: 'the schedule is paused',
        until: null,
      };
      assert.deepEqual(held.waiting, waiting);

      await request(project, short.id, 'pause');
      await sleep(500);
      const { sentAt: shortSentAt } = await request(project, short.id, 'resume');
      await waitUntil('the retry of the short one', async () => {
        return (await readStarts(project, 'short')).length >= 2;
      });
      const [firstStart, ...shortStarts] = await readStarts(project, 'short');
      assertNotBeforeResume(shortStarts, shortSentAt);
      const [shortRetry] = shortStarts;
      assert.equal(shortRetry?.key, firstStart?.key, 'the retry comes before the next due time');
      // The next due time can have come before anybody has looked, so the newest one can be another.
      const { entries } = await readHistory(project, short.id);
      const entry = entries.find(({ dueAt }: Json) => `${short.id}/${dueAt}` === firstStart?.key);
      const wait = (shortRetry?.time ?? NaN) - Date.parse(entry.attempts[0].endedAt);
      assert.ok(wait >= 10_000 && wait < 10_000 + TOLERANCE_MS, `${wait} ms`);

      // The second request changes nothing, and neither does a restart.
      const { schedule: again } = await request(project, long.id, 'pause');
      assert.deepEqual(again, paused);
      await project.killService();
      await sleep(due(3) + 500 - Date.now());
      assert.equal((await readStarts(project, 'long')).length, 1, 'nothing starts while paused');
      assert.deepEqual((await readHistory(project, long.id)).entries[0].waiting, waiting);

      const { schedule: resumed, sentAt } = await request(project, long.id, 'resume');
      const resumedAt = Date.now();
      // The fourth one, unless the restart took very long.
      const upcoming = Date.parse(resumed.nextDueAt);
      assert.ok(upcoming >= due(4) && (upcoming - due(0)) % INTERVAL_MS === 0, 'the old rhythm');
      assert.equal(resumed.pausedAt, null);
      await waitUntil('the retry and the next due time', async () => {
        return (await readStarts(project, 'long')).length >= 3;
      });
      const [first, retry, next] = await readStarts(project, 'long');
      assert.ok(first && retry && next);
      assertNotBeforeResume([retry, next], sentAt);
      assert.deepEqual([retry.dueTime, retry.key], [first.dueTime, first.key]);
      assert.ok(retry.time - resumedAt < TOLERANCE_MS, 'its time has passed, so eligible at once');
      assert.equal(next.dueTime, resumed.nextDueAt);
      assert.ok(next.time - upcoming < TOLERANCE_MS, 'on time');

      const skipped = (await readHistory(project, long.id)).entries.filter(
        ({ type }: Json) => type === 'skipped',
      );
      assert.equal(skipped.length, 1, 'one entry, although the pause was requested twice');
      const [{ decidedAt, circumstances, ...gap }] = skipped;
      assert.deepEqual(gap, {
        type: 'skipped',
        firstDueAt: iso(due(2)),
        lastDueAt: iso(upcoming - INTERVAL_MS),
        dueTimes: (upcoming - due(2)) / INTERVAL_MS,
        rule: {
          reason: 'paused',
          detail: 'the schedule was paused',
          pausedAt: iso(pausedAt),
          resumedAt: decidedAt,
        },
      });
      assert.equal(circumstances.previousOccurrence.dueAt, iso(due(1)));
    });
  });

  // One after the other: a test changes the database or the limits that the others need.
  describe('while the answer to a saved start is on its way', () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject('test/integration/compose.delaying-proxy.yaml');
    });
    after(() => project.remove());

    test('the pause waits for the launch, also if its ID has capital letters', async () => {
      const { id } = await project.createSchedule({
        command: `${NOTE} note start`,
        intervalSeconds: 1,
        env: { LEDGER: 'late-answer' },
      });
      // The proxy holds back the answer to the second start for 2.5 s, so only the service is asked.
      let runs: Json[] = [];
      await waitUntil('a start that is not confirmed yet', async () => {
        runs = (await project.history(id)).filter(({ type }) => type === 'occurrence');
        return runs.length === 2 && runs[0].waiting?.reason === 'start_not_confirmed';
      });
      const { schedule, sentAt, confirmedAt } = await request(project, id.toUpperCase(), 'pause');
      assert.equal(schedule.id, id);

      await sleep(4_000);
      const starts = await readStarts(project, 'late-answer');
      assert.deepEqual(
        starts.map(({ dueTime }) => dueTime),
        runs.map(({ dueAt }) => dueAt).reverse(),
        'the start that was saved, and nothing after the pause',
      );
      const second = (await project.history(id)).find(({ dueAt }) => dueAt === starts[1]?.dueTime);
      // Noted directly before the launch. The first line of the command can come much later.
      const late = Date.parse(second?.attempts[0].startedAt) - confirmedAt;
      assert.ok(late <= CLOCKS_MS, `launched ${late} ms after the confirmation of the pause`);
      assert.ok(confirmedAt - sentAt > 500, 'inconclusive: the answer was already there');
      const early = sentAt - (starts[1]?.time ?? NaN);
      assert.ok(early <= CLOCKS_MS, `launched ${early} ms before the pause was sent`);
    });
  });

  describe('of a busy schedule', { concurrency: false }, () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    test('due times before the pause and during it have entries of their own', async () => {
      const { id, createdAt } = await project.createSchedule({
        command: `${NOTE} note start; sleep 3.5`,
        intervalSeconds: 1,
        env: { LEDGER: 'entries' },
      });
      const due = (number: number) => Date.parse(createdAt) + number * 1_000;
      await sleep(due(3) + 400 - Date.now());
      const { schedule } = await request(project, id, 'pause');
      await sleep(due(6) + 400 - Date.now());
      const during = await readHistory(project, id);
      assert.deepEqual(during.awaiting, {
        firstDueAt: iso(due(4)),
        lastDueAt: iso(due(6)),
        dueTimes: 3,
        blockedBy: null,
        pausedAt: schedule.pausedAt,
        refusedDecision: null,
      });
      const { sentAt } = await request(project, id, 'resume');
      await waitUntil('the next start', async () => {
        return (await readStarts(project, 'entries')).length >= 2;
      });
      assertNotBeforeResume((await readStarts(project, 'entries')).slice(1), sentAt);

      const oldestFirst = (await readHistory(project, id)).entries.reverse();
      const [first, before, whilePaused, next] = oldestFirst;
      assert.equal(first.state, 'succeeded', 'the command could finish');
      const summary = [before, whilePaused].map((entry: Json) => ({
        from: entry.firstDueAt,
        to: entry.lastDueAt,
        reason: entry.rule.reason,
        isBefore: entry.rule.resumedAt === null,
        previous: entry.circumstances.previousOccurrence?.dueAt ?? null,
      }));
      // It was unfinished at the pause. When it ended meanwhile does not divide the gap.
      const common = { reason: 'paused', previous: iso(due(1)) };
      assert.deepEqual(summary, [
        { from: iso(due(2)), to: iso(due(3)), isBefore: true, ...common },
        { from: iso(due(4)), to: iso(due(6)), isBefore: false, ...common },
      ]);
      assert.equal(next.dueAt, iso(due(7)));
    });

    test('paused while nothing was unfinished: nothing is claimed about the pause', async () => {
      const { id, createdAt } = await project.createSchedule({
        command: 'true',
        intervalSeconds: 3,
      });
      const due = (number: number) => Date.parse(createdAt) + number * 3_000;
      let run: Json;
      await waitUntil('the first result', async () => {
        run = (await project.history(id)).at(-1);
        return hasEnded(run);
      });
      assert.equal(run.state, 'succeeded');
      await request(project, id, 'pause');
      assert.ok(
        Date.now() < due(2),
        'inconclusive: the second one can have begun before the pause',
      );
      await sleep(due(3) + 400 - Date.now());
      await request(project, id, 'resume');
      const gap = (await project.history(id)).find(({ type }) => type === 'skipped');
      assert.deepEqual([gap.firstDueAt, gap.lastDueAt], [iso(due(2)), iso(due(3))]);
      assert.deepEqual(gap.circumstances, { previousOccurrence: null });
    });

    test('200 pauses and resumes at random moments: no start after a confirmation', async (context) => {
      const { id, createdAt } = await project.createSchedule({
        command: `${NOTE} note start`,
        intervalSeconds: 1,
        env: { LEDGER: 'random' },
      });
      const pauses: { confirmedAt: number; resumedAt: number }[] = [];
      for (let count = 0; count < 100; count += 1) {
        // Most are short, to hit many moments. A due time comes in each long one: while the schedule
        // is active, it leads to a start, and while it is paused, a late launch would be seen. So a
        // long pause is requested just after a due time, when a start is most likely on its way.
        const wait = (isLong: boolean) =>
          sleep(isLong ? 1_300 + Math.random() * 1_000 : Math.random() * 300);
        if (count % 8 === 0) await sleep(1_000 - ((Date.now() - Date.parse(createdAt)) % 1_000));
        await wait(count % 8 === 4);
        const { confirmedAt } = await request(project, id, 'pause');
        await wait(count % 8 === 0);
        pauses.push({ confirmedAt, resumedAt: Date.now() });
        await request(project, id, 'resume');
      }
      await sleep(1_500);
      const starts = await readStarts(project, 'random');
      assert.ok(starts.length >= 5, `inconclusive: only ${starts.length} starts`);
      // Only this part of each pause says something. Without a due time in it, nothing would start
      // there anyway.
      const judged = pauses
        .map(({ confirmedAt, resumedAt }) => ({
          from: confirmedAt + CLOCKS_MS,
          to: resumedAt - CLOCKS_MS,
        }))
        .filter(({ from, to }) => from < to);
      const dueTimes = judged.map(({ from, to }) => {
        const count = (time: number) => Math.floor((time - Date.parse(createdAt)) / 1_000);
        return count(to) - count(from);
      });
      const judgedDueTimes = dueTimes.reduce((sum, count) => sum + count, 0);
      const judgedMs = judged.reduce((sum, { from, to }) => sum + to - from, 0);
      context.diagnostic(`judged: ${judgedMs} ms with ${judgedDueTimes} due times`);
      assert.ok(judgedMs >= 10_000 && judgedDueTimes >= 8, 'inconclusive: too little was judged');
      const history = (await project.history(id)).reverse();
      const launches: { dueAt: string; time: number }[] = history.flatMap(
        ({ dueAt, attempts = [] }) =>
          attempts.map(({ startedAt }: Json) => ({ dueAt, time: Date.parse(startedAt) })),
      );
      // The service notes the time directly before the launch, the command only with its first line.
      for (const { time, dueTime } of starts) {
        const launch = launches.find(({ dueAt }) => dueAt === dueTime);
        assert.ok(launch && launch.time <= time, `the launch for ${dueTime} is missing or later`);
      }
      for (const { time } of launches) {
        const violated = judged.find(({ from, to }) => time > from && time < to);
        assert.equal(violated, undefined, `a start at ${violated && iso(time)}, while paused`);
      }
      assert.equal(new Set(starts.map(({ key }) => key)).size, starts.length, 'never twice');

      // Every due time is either accepted or skipped, and exactly once.
      let next = Date.parse(createdAt) + 1_000;
      for (const entry of history) {
        const isRun = entry.type === 'occurrence';
        assert.equal(isRun ? entry.dueAt : entry.firstDueAt, iso(next));
        next = Date.parse(isRun ? entry.dueAt : entry.lastDueAt) + 1_000;
      }
    });

    test('an unknown schedule, a request that cannot be confirmed, and one that is refused', async () => {
      const unknown = '/schedules/00000000-0000-4000-8000-000000000000/pause';
      assert.equal((await project.post(unknown, undefined)).status, 404);

      const { id } = await project.createSchedule({ command: 'true', intervalSeconds: 3_600 });
      const pause = async () => {
        const { status, body } = await project.post(`/schedules/${id}/pause`, undefined);
        return { status, ...body.error };
      };
      // This one has begun, and waits for a lock until the service gives up.
      const release = await project.holdTransaction(
        `select from schedules where id = '${id}' for update`,
      );
      const unconfirmed = await pause();
      assert.deepEqual([unconfirmed.status, unconfirmed.code], [503, 'database_unavailable']);
      assert.match(unconfirmed.message, /unknown whether it was saved/);
      await release();

      // This one is refused before it begins, so it must not claim that anything is unknown.
      await project.compose('stop', '--timeout', '5', 'db');
      await waitUntil('the outage is noticed', async () => {
        const { status, code } = await pause();
        assert.equal(status, 503);
        return code === 'ownership_uncertain';
      });
      await project.compose('start', 'db');
      await project.waitForHealth(200);
      assert.equal((await project.get(`/schedules/${id}`)).body.state, 'active');
      await request(project, id, 'pause');
    });
  });
});
