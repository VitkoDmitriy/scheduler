import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, hasEnded, waitUntil, type Json } from './compose-project.ts';

const DELETED = {
  reason: 'deleted',
  detail: 'the schedule was deleted before they were accepted',
};
const NOTE = 'echo "$SCHEDULER_DUE_TIME $SCHEDULER_IDEMPOTENCY_KEY" >> "/data/$LEDGER";';

// Those that restart the service or limit it have one of their own.
describe('delete', { concurrency: true }, () => {
  const createProject = async (...files: string[]): Promise<ComposeProject> => {
    const project = await ComposeProject.create('test/integration/compose.observer.yaml', ...files);
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
    return project;
  };
  const countStarts = async (project: ComposeProject, ledger: string) =>
    (await project.readLedger(ledger).catch(() => [])).length;
  const requestDeletion = async (project: ComposeProject, id: string): Promise<Json> => {
    const { status, body } = await project.request('DELETE', `/schedules/${id}`);
    assert.equal(status, 200);
    assert.equal(body.state, 'deleted');
    assert.equal(body.nextDueAt, null);
    return body;
  };
  const findOldest = async (project: ComposeProject, id: string): Promise<Json> =>
    (await project.history(id)).at(-1);
  const states = (entry: Json) => entry.attempts.map(({ state }: Json) => state);

  describe('with a restart', () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    test('a deleted schedule never starts again, and its history stays readable', async () => {
      const { id, createdAt } = await project.createSchedule({
        command: `${NOTE} sleep 600`,
        intervalSeconds: 2,
        env: { LEDGER: 'killed' },
      });
      await waitUntil('the start', async () => (await countStarts(project, 'killed')) === 1);
      const deleted = await requestDeletion(project, id);
      const running = await findOldest(project, id);
      assert.equal(running.state, 'running', 'a deletion does not end a command');
      assert.equal(running.reason, null);
      await project.killService();
      await project.waitForHealth(200);

      const first = await findOldest(project, id);
      assert.deepEqual(states(first), ['interrupted']);
      assert.equal(first.state, 'unknown');
      assert.equal(first.reason, 'deleted');

      // The second request changes nothing, and neither do two due times more.
      const interrupted = { ...deleted, interruptions: 1 };
      assert.deepEqual(await requestDeletion(project, id), interrupted);
      const before = await project.history(id);
      await sleep(4_500);
      assert.equal(await countStarts(project, 'killed'), 1);
      assert.deepEqual(await project.history(id), before);
      const { body } = await project.get(`/schedules/${id}/history`);
      assert.equal(body.awaiting, null);
      const due = (number: number) => Date.parse(createdAt) + number * 2_000;
      for (const { type, rule, decidedAt, lastDueAt } of before.slice(0, -1)) {
        assert.equal(type, 'skipped');
        assert.deepEqual(rule, DELETED);
        assert.equal(decidedAt, deleted.deletedAt);
        assert.ok(Date.parse(lastDueAt) <= Date.parse(decidedAt));
      }
      assert.equal(first.dueAt, new Date(due(1)).toISOString());

      assert.deepEqual((await project.get(`/schedules/${id}`)).body, interrupted);
      const list = (await project.get('/schedules')).body.schedules;
      assert.ok(!list.some((schedule: Json) => schedule.id === id), 'gone from the list');
      for (const request of ['pause', 'resume']) {
        const answer = await project.post(`/schedules/${id}/${request}`, undefined);
        assert.equal(answer.status, 409);
        assert.equal(answer.body.error.code, 'schedule_deleted');
      }
      const unknown = '/schedules/00000000-0000-4000-8000-000000000000';
      assert.equal((await project.request('DELETE', unknown)).status, 404);
    });
  });

  describe('of a schedule that owes something', () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    test('a command that fails after the deletion is recorded and not retried', async () => {
      const { id } = await project.createSchedule({
        command: `${NOTE} until [ -e /data/deleted ]; do sleep 0.1; done; exit 7`,
        intervalSeconds: 2,
        retries: 2,
        env: { LEDGER: 'fails' },
      });
      await waitUntil('the start', async () => (await countStarts(project, 'fails')) === 1);
      // Two due times pass meanwhile. The skipped ones must not claim that a retry was planned.
      await sleep(2_300);
      await requestDeletion(project, id);
      assert.equal((await findOldest(project, id)).state, 'running');
      await project.giveSign('deleted');
      await waitUntil('the end', async () => {
        return (await findOldest(project, id)).state !== 'running';
      });
      const history = await project.history(id);
      const [skipped, occurrence] = [history.at(-2), history.at(-1)];
      assert.deepEqual(states(occurrence), ['failed']);
      assert.equal(occurrence.attempts[0].exitCode, 7);
      assert.equal(occurrence.state, 'failed');
      assert.equal(occurrence.reason, 'deleted');
      assert.deepEqual(skipped.rule, DELETED);
      assert.deepEqual(skipped.circumstances.previousOccurrence.plannedRetries, []);
      // The same if deletion and failure had happened in the same millisecond, which is made so here.
      await project.sql(
        `update occurrences set unfinished_until = deleted_at from schedules
         where schedules.id = schedule_id and schedule_id = '${id}'`,
      );
      const { previousOccurrence } = (await project.history(id)).at(-2).circumstances;
      assert.equal(
        previousOccurrence.unfinishedUntilAtLeast,
        (await requestDeletion(project, id)).deletedAt,
      );
      assert.deepEqual(previousOccurrence.plannedRetries, []);
      // The retry would have come after 10 seconds.
      await sleep(12_000);
      assert.equal(await countStarts(project, 'fails'), 1);
    });

    test('a retry that waits is dropped', async () => {
      const { id } = await project.createSchedule({
        command: `${NOTE} exit 1`,
        intervalSeconds: 2,
        retries: 1,
        env: { LEDGER: 'retry' },
      });
      await waitUntil('the planned retry', async () => {
        return (await findOldest(project, id))?.waiting?.for === 'retry';
      });
      await sleep(2_100);
      await requestDeletion(project, id);
      const history = await project.history(id);
      const [skipped, occurrence] = [history.at(-2), history.at(-1)];
      assert.deepEqual(states(occurrence), ['failed']);
      assert.equal(occurrence.state, 'failed');
      assert.equal(occurrence.reason, 'deleted');
      const { plannedRetries } = skipped.circumstances.previousOccurrence;
      assert.equal(plannedRetries.length, 1, 'it was planned when they passed');
      await sleep(12_000);
      assert.equal(await countStarts(project, 'retry'), 1);
    });

    test('an ID in capital letters is the same schedule, also for a command that runs', async () => {
      const { id } = await project.createSchedule({
        command: `${NOTE} until [ -e /data/capitals-end ]; do sleep 0.1; done`,
        intervalSeconds: 1,
        env: { LEDGER: 'capitals' },
      });
      const capitals = id.toUpperCase();
      assert.notEqual(capitals, id);
      await waitUntil('the start', async () => (await countStarts(project, 'capitals')) === 1);
      await waitUntil('it is shown as running', async () => {
        return (await findOldest(project, id)).state === 'running';
      });
      assert.equal((await requestDeletion(project, capitals)).id, id);
      assert.equal((await findOldest(project, id)).state, 'running', 'its command has started');
      assert.equal((await findOldest(project, capitals)).state, 'running');
      await project.giveSign('capitals-end');

      await waitUntil('its end', async () => (await findOldest(project, id)).state !== 'running');
      const entry = await findOldest(project, id);
      assert.deepEqual([entry.state, states(entry)], ['succeeded', ['succeeded']]);
      const schedule = await project.get(`/schedules/${id}`);
      assert.deepEqual(await project.get(`/schedules/${capitals}`), schedule);
      await sleep(2_500);
      assert.equal(await countStarts(project, 'capitals'), 1);
    });

    test('deletion and resume at the same moment: always deleted', async () => {
      const schedules = await Promise.all(
        Array.from({ length: 20 }, () =>
          project.createSchedule({ command: 'true', intervalSeconds: 3_600 }),
        ),
      );
      await Promise.all(
        schedules.map(async ({ id }) => {
          assert.equal((await project.post(`/schedules/${id}/pause`, undefined)).status, 200);
          const [, resumed] = await Promise.all([
            requestDeletion(project, id),
            project.post(`/schedules/${id}/resume`, undefined),
          ]);
          assert.ok(resumed.status === 200 || resumed.status === 409, `${resumed.status}`);
          assert.equal((await project.get(`/schedules/${id}`)).body.state, 'deleted');
        }),
      );
    });
  });

  // One after the other: a test changes the database or the limits that the others need.
  describe('while places or processes are short', { concurrency: false }, () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject('test/integration/compose.two-places.yaml');
    });
    after(() => project.remove());

    test('nothing is launched, and a deleted schedule keeps its place until its end', async () => {
      const long = { command: 'sleep 12', intervalSeconds: 2 };
      const blockers = await Promise.all([1, 2].map(() => project.createSchedule(long)));
      await waitUntil('both places are taken', async () => {
        const oldest = await Promise.all(blockers.map(({ id }) => findOldest(project, id)));
        return oldest.every((entry) => entry?.state === 'running');
      });
      for (const { id } of blockers) await requestDeletion(project, id);

      const create = (LEDGER: string) =>
        project.createSchedule({ command: `${NOTE}`, intervalSeconds: 1, env: { LEDGER } });
      const [dropped, next] = await Promise.all([create('dropped'), create('next')]);
      const waiting = async ({ id }: { id: string }) => {
        const oldest = await findOldest(project, id);
        return oldest?.waiting?.reason;
      };
      await waitUntil('both wait for a place', async () => {
        const reasons = await Promise.all([dropped, next].map(waiting));
        return reasons.every((reason) => reason === 'no_place');
      });
      await requestDeletion(project, dropped.id);
      const entry = await findOldest(project, dropped.id);
      assert.equal(entry.state, 'not_started');
      assert.equal(entry.reason, 'deleted');
      assert.deepEqual(entry.attempts, []);

      await waitUntil('a free place', async () => (await countStarts(project, 'next')) > 0);
      const [start] = await project.readLedger('next');
      assert.ok(start);
      const [{ startedAt }] = (await findOldest(project, next.id)).attempts;
      // A place is free from the end of a command, and its result is saved a little later.
      let finished: Json[] = [];
      await waitUntil('both results', async () => {
        finished = await Promise.all(blockers.map(({ id }) => findOldest(project, id)));
        return finished.every(hasEnded);
      });
      for (const entry of finished) assert.deepEqual(states(entry), ['succeeded']);
      const ends = finished.map(({ attempts }) => Date.parse(attempts[0].endedAt));
      assert.ok(Date.parse(startedAt) >= Math.min(...ends), 'a place was free too early');
      await sleep(2_500);
      assert.equal(await countStarts(project, 'dropped'), 0);
    });

    test('a start that could not be launched is never launched', async () => {
      const { id } = await project.createSchedule({
        command: NOTE,
        intervalSeconds: 4,
        env: { LEDGER: 'short' },
      });
      await project.limitProcesses(5);
      try {
        await waitUntil('the reason', async () => {
          return (await findOldest(project, id))?.waiting?.reason === 'cannot_be_started';
        });
        await requestDeletion(project, id);
      } finally {
        await project.limitProcesses(4_196);
      }
      const entry = await findOldest(project, id);
      assert.equal(entry.state, 'not_started');
      assert.equal(entry.reason, 'deleted');
      const [{ state, reason, startedAt }] = entry.attempts;
      assert.deepEqual([state, reason, startedAt], ['not_started', 'deleted', null]);
      await sleep(8_500);
      assert.equal(await countStarts(project, 'short'), 0);
    });
  });

  // One after the other, because the proxy holds back only the second start of all.
  describe('while an answer of the database is on its way', { concurrency: false }, () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject('test/integration/compose.delaying-proxy.yaml');
    });
    after(() => project.remove());

    test('if the command cannot be launched then, the reason is not lost', async () => {
      const create = 'mkdir --mode=777 /data/work';
      await project.compose('exec', '-T', 'scheduler', '/bin/sh', '-c', create);
      const { id } = await project.createSchedule({
        // Removes its own directory, so the second start fails.
        command: `${NOTE} rmdir /data/work`,
        workingDirectory: '/data/work',
        intervalSeconds: 1,
        env: { LEDGER: 'removed' },
      });
      // The proxy holds back the answer to the second start for 2.5 s.
      await waitUntil('a start that is not confirmed yet', async () => {
        if ((await countStarts(project, 'removed')) !== 1) return false;
        const [newest] = await project.history(id);
        return newest?.waiting?.reason === 'start_not_confirmed';
      });
      await requestDeletion(project, id);

      // Due times that passed during the wait are skipped and come first.
      const newest = (await project.history(id)).find(({ type }) => type === 'occurrence');
      assert.deepEqual([newest.state, newest.reason], ['not_started', 'deleted']);
      const [{ state, reason, detail }] = newest.attempts;
      assert.deepEqual([state, reason], ['not_started', 'working_directory_or_shell_missing']);
      assert.match(detail, /ENOENT/);
      assert.equal(await countStarts(project, 'removed'), 1);
    });

    test('a history that arrives late shows no due time that never waited', async () => {
      const pause = async (id: string) => {
        const { status } = await project.post(`/schedules/${id}/pause`, undefined);
        assert.equal(status, 200);
      };
      // The proxy holds back the first decision of all. That must not be one of those below.
      const first = await project.createSchedule({ command: 'true', intervalSeconds: 3600 });
      await pause(first.id);

      const readLate = async (change: (id: string) => Promise<unknown>) => {
        const { id, createdAt } = await project.createSchedule({
          command: 'true',
          intervalSeconds: 3,
        });
        const firstDueAt = Date.parse(createdAt) + 3_000;
        await sleep(firstDueAt - 1_500 - Date.now());
        const reading = project.get(`/schedules/${id}/history?limit=77`);
        // Long enough for the database to have read it, and long before the answer.
        await sleep(500);
        await change(id);
        assert.ok(Date.now() < firstDueAt, 'inconclusive: it was confirmed after the due time');
        const { status, body } = await reading;
        assert.ok(Date.now() > firstDueAt, 'inconclusive: the answer came before the due time');
        assert.equal(status, 200);
        assert.deepEqual([body.awaiting, body.entries], [null, []]);
      };
      await readLate((id) => requestDeletion(project, id));
      await readLate(pause);
    });
  });
});
