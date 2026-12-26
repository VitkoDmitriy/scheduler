import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, hasEnded, waitUntil, type Json } from './compose-project.ts';

/** The service gives itself 8 s, counted from the signal. */
const STOP_LIMIT_MS = 8_000;
/**
 * For the signal to arrive and for the container to end. This checks the limit of the service, not
 * the one of Compose, which would only kill it after 15 s.
 */
const WAY_OUT_MS = 1_500;
const command = (ledger: string) => `
  note() { echo "$1 $SCHEDULER_DUE_TIME $SCHEDULER_IDEMPOTENCY_KEY" >> /data/${ledger}; }
  note start; note end`;
/** Works until the test gives the sign with the name of the ledger. */
const commandUntilSign = (ledger: string) =>
  command(ledger).replace(
    '; note end',
    `; until [ -e /data/${ledger}-end ]; do sleep 0.05; done; note end`,
  );
const states = (entry: Json) => entry.attempts.map(({ state }: Json) => state);

// Every test stops the whole service, so each part has one of its own.
describe('stopping in order', { concurrency: true }, () => {
  const createProject = async (): Promise<ComposeProject> => {
    const project = await ComposeProject.create('test/integration/compose.observer.yaml');
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
    return project;
  };
  const waitForLines = (project: ComposeProject, ledger: string, count: number) =>
    waitUntil(`${count} lines in ${ledger}`, async () => {
      return (await project.readLedger(ledger).catch(() => [])).length >= count;
    });
  const startAgain = async (project: ComposeProject) => {
    await project.compose('up', '--detach');
    await project.waitForHealth(200);
  };
  const waitForEnd = async (project: ComposeProject, id: string): Promise<Json> => {
    let oldest: Json;
    await waitUntil('the end', async () => {
      oldest = (await project.history(id)).at(-1);
      return hasEnded(oldest);
    });
    return oldest;
  };
  const startsOf = async (project: ComposeProject, ledger: string, { dueAt }: Json) =>
    (await project.readLedger(ledger)).filter(([event, due]) => event === 'start' && due === dueAt);
  const waitForStopping = (project: ComposeProject) =>
    waitUntil('the stop is noticed', async () => {
      return (await code(project, 'GET', '/healthz'))[1] === 'stopping';
    });
  const code = async (project: ComposeProject, method: string, path: string, body?: unknown) => {
    const answer = await project.request(method, path, body);
    return [answer.status, answer.body?.error?.code];
  };

  describe('with short work', { concurrency: false }, () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    test('without running commands, the service ends within a second', async () => {
      const readStop = await project.watchStop();
      await project.compose('stop', 'scheduler');
      const { tookMs, exitCode } = await readStop();
      assert.equal(exitCode, 0);
      assert.ok(tookMs < 1_000 + WAY_OUT_MS, `it took ${tookMs} ms`);
      await startAgain(project);
    });

    test('a short command ends, its result is saved, and it is not repeated', async () => {
      const [{ id }, short] = await Promise.all([
        project.createSchedule({ command: commandUntilSign('ends'), intervalSeconds: 5 }),
        project.createSchedule({ command: command('others'), intervalSeconds: 1 }),
      ]);
      await waitForLines(project, 'ends', 1);
      const giveSign = await project.prepareSign('ends-end');
      const stopped = project.compose('stop', 'scheduler');
      await waitForStopping(project);
      for (const [method, path, body] of [
        ['POST', '/schedules', { command: 'true', intervalSeconds: 1 }],
        ['POST', `/schedules/${id}/pause`],
        ['DELETE', `/schedules/${id}`],
      ] as const) {
        assert.deepEqual(await code(project, method, path, body), [503, 'stopping'], path);
      }
      assert.equal((await project.get(`/schedules/${id}`)).body.state, 'active', 'still readable');
      const { nextDueAt } = (await project.get(`/schedules/${short.id}`)).body;
      await sleep(Date.parse(nextDueAt) + 300 - Date.now()); // Now another start would be due.
      giveSign();
      await stopped;
      assert.equal(await project.waitForServiceEnd(), 0);
      const others = (await project.readLedger('others')).filter(([event]) => event === 'start');
      const log = await project.compose('logs', '--no-color', '--no-log-prefix', 'scheduler');
      const line = log.split('\n').findLast((text) => text.includes('"msg":"stopping"'));
      const stoppedAt = JSON.parse(line ?? '').time;

      await startAgain(project);
      // The service notes both times itself. When the first line of a command comes says nothing.
      const history = await project.history(short.id);
      assert.ok(others.length > 0, 'inconclusive: nothing has started before the stop');
      const dueTimes = others.map(([, dueTime]) => dueTime);
      assert.deepEqual(dueTimes, [...new Set(dueTimes)], 'nothing has started twice');
      for (const [, dueTime] of others) {
        const startedAt = history.find(({ dueAt }) => dueAt === dueTime)?.attempts[0].startedAt;
        const afterMs = Date.parse(startedAt) - stoppedAt;
        assert.ok(afterMs <= 0, `the run of ${dueTime} started ${afterMs} ms after the stop`);
      }
      const entry = await waitForEnd(project, id);
      assert.deepEqual(states(entry), ['succeeded']);
      await sleep(2_000);
      assert.equal((await startsOf(project, 'ends', entry)).length, 1);
      assert.equal((await project.get('/schedules')).body.schedules.length, 2);
      await project.request('DELETE', `/schedules/${short.id}`);
    });

    test('SIGINT, as Ctrl+C sends it, lets a short command end too', async () => {
      const { id } = await project.createSchedule({
        command: commandUntilSign('sigint'),
        intervalSeconds: 5,
      });
      await waitForLines(project, 'sigint', 1);
      const giveSign = await project.prepareSign('sigint-end');
      // Compose itself only ever sends SIGTERM.
      await project.compose('kill', '--signal', 'SIGINT', 'scheduler');
      await waitForStopping(project);
      giveSign();
      assert.equal(await project.waitForServiceEnd(), 0);

      await startAgain(project);
      const entry = await waitForEnd(project, id);
      assert.deepEqual(states(entry), ['succeeded']);
      assert.equal((await startsOf(project, 'sigint', entry)).length, 1);
      await project.request('DELETE', `/schedules/${id}`);
    });

    test('a pause that was sent just before the signal has a true answer', async (t) => {
      const { id } = await project.createSchedule({ command: 'true', intervalSeconds: 3_600 });
      // Only a preparation: the change waits in the database until the test lets it go on.
      await project.sql(
        `create function wait_for_test() returns trigger language plpgsql as $$ begin
           perform set_config('transaction_timeout', '0', true);
           while not pg_try_advisory_xact_lock(77) loop perform pg_sleep(0.05); end loop;
           return new; end $$;
         create trigger held before update on schedules for each row
           when (new.id = '${id}') execute function wait_for_test()`,
      );
      const release = await project.holdTransaction('select pg_advisory_xact_lock(77)');
      // Followed, because the service answers after 10 s at the latest. Earlier stops are in it too.
      const service = project.followLog('scheduler');
      const from = Date.now();
      const isInLog = async () => {
        const lines = service.read().split('\n').slice(0, -1);
        return lines.some((line) => {
          return line.includes('"msg":"stopping"') && JSON.parse(line).time > from;
        });
      };
      let isAnswered = false;
      const pausing = project.post(`/schedules/${id}/pause`, undefined).finally(() => {
        isAnswered = true;
      });
      await waitUntil('the change is in progress', async () => {
        const waiting = `query like 'update schedules%' and state = 'active'`;
        return (
          (await project.sql(`select count(*) from pg_stat_activity where ${waiting}`)) === '1'
        );
      });
      const stopped = project.compose('stop', 'scheduler');
      // Nothing runs, so the service takes no new connection any more and only answers this one.
      await waitUntil('the stop is in the log', isInLog).finally(() => service.stop());
      assert.ok(!isAnswered, 'inconclusive: answered before the signal');
      await release();
      const answer = await pausing;
      await stopped;
      await project.sql('drop trigger held on schedules; drop function wait_for_test');
      t.diagnostic(`the pause was answered ${answer.status} ${JSON.stringify(answer.body)}`);
      await startAgain(project);
      const { state } = (await project.get(`/schedules/${id}`)).body;
      if (answer.status === 200) assert.equal(state, 'paused');
      else if (answer.body?.error?.code === 'stopping') assert.equal(state, 'active');
      else assert.equal(answer.body?.error?.code, 'database_unavailable', 'or it says unknown');
    });
  });

  describe('with a command that takes too long', { concurrency: false }, () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    for (const [index, stop] of [['restart', 'scheduler'], ['down']].entries()) {
      test(`docker compose ${stop[0]}: interrupted, not failed, and no retry is used up`, async () => {
        const ledger = `long-${index}`;
        const { id } = await project.createSchedule({
          // The first run is cut off, the second one fails, and the third one is its only retry.
          command: `${command(ledger)}
            case $(grep -c "^start $SCHEDULER_DUE_TIME" /data/${ledger}) in
              1) sleep 30;; 2) exit 3;; esac`,
          retries: 1,
          intervalSeconds: 5,
        });
        await waitForLines(project, ledger, 1);
        const readStop = await project.watchStop();
        await project.compose(...stop);
        const { tookMs, exitCode } = await readStop();
        assert.equal(exitCode, 0, `it was killed after ${tookMs} ms`);
        assert.ok(tookMs > STOP_LIMIT_MS - 500, `it only took ${tookMs} ms`);
        assert.ok(tookMs < STOP_LIMIT_MS + WAY_OUT_MS, `it took ${tookMs} ms`);
        await startAgain(project);
        const entry = await waitForEnd(project, id);
        assert.deepEqual(states(entry), ['interrupted', 'failed', 'succeeded']);
        const starts = await startsOf(project, ledger, entry);
        assert.equal(starts.length, 3);
        assert.equal(new Set(starts.map(([, , key]) => key)).size, 1, 'always the same key');
        await project.request('DELETE', `/schedules/${id}`);
      });
    }
  });

  describe('during a decision', { concurrency: false }, () => {
    let project: ComposeProject;
    before(async () => {
      project = await ComposeProject.create(
        'test/integration/compose.observer.yaml',
        'test/integration/compose.delaying-proxy.yaml',
      );
      await project.compose('up', '--detach', '--build');
      await project.waitForHealth(200);
    });
    after(() => project.remove());

    test('a due time is not accepted if the signal came before its lock', async () => {
      // The proxy holds back the request for the lock of the first decision until the service says that
      // it is stopping. PostgreSQL ends such a transaction after 5 s, and then nothing is accepted
      // anyway. So the log is followed, and the stop is the only command of Docker in this time.
      const proxy = project.followLog('proxy');
      const waitForProxy = (text: RegExp) =>
        waitUntil(`the proxy says ${text}`, async () => text.test(proxy.read()));
      let id = '';
      try {
        await project.compose('kill', '--signal', 'SIGUSR2', 'proxy');
        await waitForProxy(/waiting for the first decision/);
        ({ id } = await project.createSchedule({ command: 'true', intervalSeconds: 1 }));
        await waitForProxy(/lock held back/);
        await project.compose('stop', 'scheduler');
        await waitForProxy(/lock (not )?granted/);
      } finally {
        proxy.stop();
      }
      const said = proxy.read();
      assert.match(said, /lock granted/, `inconclusive: too late for the lock. ${said}`);
      const log = await project.compose('logs', '--no-color', 'scheduler');
      const isAborted = log.includes('a due time could not be accepted yet');
      assert.ok(!isAborted, 'inconclusive: the decision was aborted after it had got its lock');
      await startAgain(project);
      const startedAt = await project.serviceStart();
      const readAccepted = async () =>
        (await project.history(id)).filter(({ type }) => type === 'occurrence');
      await waitUntil('a due time is accepted', async () => (await readAccepted()).length > 0);
      const { acceptedAt } = (await readAccepted()).at(-1);
      assert.ok(Date.parse(acceptedAt) > Date.parse(startedAt), `accepted at ${acceptedAt}`);
    });
  });

  describe('while a result is being saved', { concurrency: false }, () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    for (const [index, { during, expected }] of [
      { during: 'a part of the stop', expected: ['succeeded'] },
      { during: 'the whole stop', expected: ['interrupted', 'succeeded'] },
    ].entries()) {
      test(`the schedule is locked during ${during}: ${expected.join(', then ')}`, async () => {
        const ledger = `saving-${index}`;
        const { id } = await project.createSchedule({
          command: commandUntilSign(ledger),
          intervalSeconds: 5,
        });
        await waitForLines(project, ledger, 1);
        const release = await project.holdTransaction(
          `select from schedules where id = '${id}' for update`,
        );
        await project.giveSign(`${ledger}-end`);
        await waitForLines(project, ledger, 2);
        const readStop = await project.watchStop();
        const stopped = project.compose('stop', 'scheduler');
        await waitForStopping(project);
        if (during === 'a part of the stop') await release();
        await stopped;
        const { tookMs, exitCode } = await readStop();
        assert.equal(exitCode, 0, `it was killed after ${tookMs} ms`);
        assert.ok(tookMs < STOP_LIMIT_MS + WAY_OUT_MS, `it took ${tookMs} ms`);
        if (during === 'the whole stop') await release();
        await startAgain(project);
        const entry = await waitForEnd(project, id);
        assert.deepEqual(states(entry), expected);
        const starts = await startsOf(project, ledger, entry);
        assert.equal(starts.length, expected.length, 'saved once, or repeated, but never both');
        assert.equal(new Set(starts.map(([, , key]) => key)).size, 1);
      });
    }
  });
});
