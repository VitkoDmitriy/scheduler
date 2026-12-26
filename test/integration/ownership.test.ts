import assert from 'node:assert/strict';
import { after, afterEach, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, hasEnded, waitUntil, type Json } from './compose-project.ts';

const OBSERVER = 'test/integration/compose.observer.yaml';
const LOCK = `hashtext('scheduler_owner')`;
/** Notes its start and its end, with its own time. */
const command = (ledger: string, work: number | string) => `
  note() { echo "$1 $(date +%s%3N) $SCHEDULER_DUE_TIME $SCHEDULER_IDEMPOTENCY_KEY" >> /data/${ledger}; }
  note start; ${typeof work === 'number' ? `sleep ${work}` : work}; note end`;

interface Line {
  readonly event: string;
  readonly time: number;
  readonly dueTime: string;
  readonly key: string;
}

/** Fails if the file is missing: that would prove nothing. */
const readLines = async (project: ComposeProject, ledger: string): Promise<Line[]> =>
  (await project.readLedger(ledger)).map(([event = '', time, dueTime = '', key = '']) => ({
    event,
    time: Number(time),
    dueTime,
    key,
  }));
const countStarts = async (project: ComposeProject, ledger: string): Promise<number> =>
  (await readLines(project, ledger)).filter(({ event }) => event === 'start').length;
const readStartsOf = async (project: ComposeProject, ledger: string, { dueAt }: Json) =>
  (await readLines(project, ledger)).filter(
    ({ event, dueTime }) => event === 'start' && dueTime === dueAt,
  );
/** Works until the test gives the sign with this name. */
const untilSign = (name: string) => `until [ -e /data/${name} ]; do sleep 0.05; done`;
const waitForLines = (project: ComposeProject, ledger: string, count: number) =>
  waitUntil(`${count} lines in ${ledger}`, async () => {
    return (await project.readLedger(ledger).catch(() => [])).length >= count;
  });
const readOldest = async (project: ComposeProject, id: string): Promise<Json> =>
  (await project.history(id)).at(-1);
const states = (entry: Json) => entry.attempts.map(({ state }: Json) => state);
/** Asks the second service from the inside, because it has no port of its own. */
const askSecond = async (project: ComposeProject, path: string): Promise<Json> => {
  const ask = `fetch('http://127.0.0.1:3000${path}').then((a) => a.text()).then(console.log)`;
  const { stdout } = await project.docker('exec', `${project.name}-second`, 'node', '-e', ask);
  return JSON.parse(stdout);
};
const readLog = (project: ComposeProject, service = 'scheduler') =>
  project.compose('logs', '--no-color', '--no-log-prefix', service);
const readCode = async (project: ComposeProject, method: string, path: string, body?: unknown) => {
  const answer = await project.request(method, path, body);
  return [answer.status, answer.body?.error?.code];
};

/** Cuts the connection that holds the lock, and only that one. Locks with two numbers are others. */
const CUT_OWNER = `select pg_terminate_backend(pid) from pg_locks
  where locktype = 'advisory' and objsubid = 1 and granted`;
const cutOwner = (project: ComposeProject) => project.sql(CUT_OWNER);

const count = (project: ComposeProject, condition: string) =>
  project.sql(`select count(*) from pg_locks where locktype = 'advisory' and ${condition}`);
/**
 * Somebody else waits for the lock and will keep it for some seconds. From the loss on, the service
 * only waits for 10 s, so everything slow comes before: a single command then takes the lock away.
 */
const prepareLoss = async (project: ComposeProject, seconds: number, meanwhile = '') => {
  const isOver = project.sql(
    `select pg_advisory_lock(${LOCK}); ${meanwhile} select pg_sleep(${seconds}) as other`,
  );
  // If the test fails before it looks at this, that failure counts.
  isOver.catch(() => undefined);
  await waitUntil('the other one waits', async () => (await count(project, 'not granted')) === '1');
  return { isOver };
};
const waitForLoss = (project: ComposeProject) =>
  waitUntil('the loss is noticed', async () => {
    return (await readCode(project, 'GET', '/healthz'))[1] === 'ownership_uncertain';
  });
/** When the service has last noted this in its log, by the same clock as every start. */
const findNoted = async (project: ComposeProject, message: string): Promise<number> => {
  let time = NaN;
  await waitUntil(`"${message}" is in the log`, async () => {
    const lines = (await readLog(project)).split('\n');
    const line = lines.findLast((text) => text.includes(`"msg":"${message}`));
    if (line) time = JSON.parse(line).time;
    return line !== undefined;
  });
  return time;
};
const LOST = 'it is uncertain whether this service is still the owner';
const BACK = 'this service is still the owner';
/** A test that fails must not leave the lock with somebody else, or the next ones fail as well. */
const endOthers = async (project: ComposeProject) => {
  await project.sql(
    `select pg_terminate_backend(pid) from pg_stat_activity
     where query like '%as other' and pid <> pg_backend_pid()`,
  );
  await project.waitForHealth(200);
};

// One after the other: every test takes the lock or the database away from the whole service.
describe('one owner of the database', { concurrency: true }, () => {
  describe('from the start', { concurrency: false }, () => {
    let project: ComposeProject;
    before(async () => {
      project = await ComposeProject.create(OBSERVER);
      await project.compose('build', 'scheduler');
    });
    after(() => project.remove());

    test('before the lock, nothing is changed, and every answer says what is missing', async () => {
      await project.compose('up', '--detach', '--no-deps', 'scheduler', 'observer');
      await waitUntil('it answers', async () => (await project.get('/healthz')).status === 503);
      assert.deepEqual(await readCode(project, 'GET', '/healthz'), [503, 'database_unavailable']);

      await project.compose('up', '--detach', '--no-deps', '--wait', 'db');
      await waitUntil('the database answers', async () =>
        project.sql('select 1').then(
          () => true,
          () => false,
        ),
      );
      // The service may have been faster. Then it starts once more, with the lock already taken.
      await project.compose('stop', '--timeout', '1', 'scheduler');
      await project.sql('drop schema public cascade; create schema public');
      const other = project.sql(`select pg_advisory_lock(${LOCK}); select pg_sleep(60)`);
      await project.compose('start', 'scheduler');
      await waitUntil('it waits for the lock', async () => {
        return (await readCode(project, 'GET', '/healthz'))[1] === 'another_owner';
      });
      for (const [method, path] of [
        ['GET', '/schedules'],
        ['POST', '/schedules'],
        ['GET', '/export'],
      ] as const) {
        assert.deepEqual(await readCode(project, method, path), [503, 'another_owner'], path);
      }
      const tables = `select count(*) from pg_tables where schemaname = 'public'`;
      assert.equal(await project.sql(tables), '0', 'not even the schema was changed');

      await Promise.all([assert.rejects(other), cutOwner(project)]);
      await project.waitForHealth(200);
      assert.equal((await project.get('/schedules')).status, 200);
    });

    test('lost while a migration waits for its own lock: the schema is not changed', async () => {
      await project.compose('stop', '--timeout', '1', 'scheduler');
      await project.sql('drop schema public cascade; create schema public');
      const SCHEMA_LOCK = `hashtext('schema_migrations')`;
      const isFor = (lock: string) => `objid::bigint = (${lock}::bigint & 4294967295)`;
      // All in one session, because the service only waits for 10 s: the loss, the end of the wait for
      // the other lock, a look at the schema one second later, and the end of the session gives the
      // lock back.
      const other = project.sql(`
        select pg_advisory_lock(${SCHEMA_LOCK});
        do $$ begin
          while not exists (select from pg_locks where ${isFor(SCHEMA_LOCK)} and not granted) loop
            perform pg_sleep(0.05);
          end loop;
        end $$;
        select pg_terminate_backend(pid) from pg_locks where ${isFor(LOCK)} and granted;
        select pg_advisory_lock(${LOCK});
        select pg_sleep(1);
        select pg_advisory_unlock(${SCHEMA_LOCK});
        select pg_sleep(1);
        select 'tables: ' || count(*) from pg_tables where schemaname = 'public'`);
      const [seen] = await Promise.all([other, project.compose('start', 'scheduler')]);
      assert.equal(seen.split('\n').at(-1), 'tables: 0', 'the schema was not changed');
      await project.waitForHealth(200);
      // Only a service that has lost the lock itself notes that it is back.
      const [lostAt, backAt] = await Promise.all(
        [LOST, BACK].map((one) => findNoted(project, one)),
      );
      assert.ok(
        lostAt && backAt && lostAt < backAt,
        'it has lost the lock, and is still the owner',
      );
    });
  });

  describe('while the lock is lost', { concurrency: false }, () => {
    let project: ComposeProject;
    before(async () => {
      project = await ComposeProject.create(OBSERVER);
      await project.compose('up', '--detach', '--build');
      await project.waitForHealth(200);
    });
    after(() => project.remove());
    afterEach(async () => {
      // One test holds back a decision. If it fails early, that decision would go on waiting.
      await project.sql(
        `begin;
         do $$ begin
           if to_regclass('go_on') is not null then insert into go_on default values; end if;
         end $$;
         commit;
         drop trigger if exists held on occurrences;
         drop function if exists wait_for_test;
         drop table if exists go_on`,
      );
      await endOthers(project);
    });

    test('nothing starts and nothing is saved, and a running command is not repeated', async () => {
      const started = await project.serviceStart();
      const [long, short] = await Promise.all([
        project.createSchedule({
          command: command('lost-long', untilSign('lost-end')),
          intervalSeconds: 20,
        }),
        project.createSchedule({ command: command('lost-short', 0), intervalSeconds: 1 }),
      ]);
      const [other, giveSign, giveBack] = await Promise.all([
        prepareLoss(project, 60),
        project.prepareSign('lost-end'),
        project.prepareSql(CUT_OWNER),
        waitForLines(project, 'lost-long', 1),
      ]);
      await cutOwner(project);
      await waitUntil('it is noticed', async () => {
        return (await readCode(project, 'GET', '/healthz'))[1] === 'ownership_uncertain';
      });
      const readLaunched = async (): Promise<Json[]> =>
        (await project.history(short.id))
          .flatMap((entry) => entry.attempts ?? [])
          .filter(({ startedAt }) => startedAt !== null);
      await sleep(500); // What was sent before can still arrive.
      let startsBefore = NaN;
      await waitUntil('whatever was launched has noted its start and has ended', async () => {
        const launched = await readLaunched();
        if (launched.some(({ state }) => state === 'running')) return false;
        startsBefore = await countStarts(project, 'lost-short');
        return startsBefore === launched.length;
      });
      const historyBefore = await project.history(short.id);

      const changes = [
        ['POST', '/schedules', { command: 'true', intervalSeconds: 1, name: 'refused' }],
        ['POST', `/schedules/${short.id}/pause`],
        ['DELETE', `/schedules/${short.id}`],
      ] as const;
      for (const [method, path, body] of changes) {
        const answer = await readCode(project, method, path, body);
        assert.deepEqual(answer, [503, 'ownership_uncertain'], `${method} ${path}`);
      }
      giveSign();
      let during: Json;
      await waitUntil('its end is noticed', async () => {
        during = await readOldest(project, long.id);
        return states(during)[0] !== 'running';
      });
      assert.deepEqual(states(during), ['ended_not_saved'], 'its end is known, but not saved');
      assert.deepEqual(await project.history(short.id), historyBefore, 'nothing was saved');
      assert.equal(await countStarts(project, 'lost-short'), startsBefore, 'nothing has started');
      const launched = await readLaunched();
      assert.equal(
        (await readCode(project, 'GET', '/healthz'))[1],
        'ownership_uncertain',
        'inconclusive: too late, the service has not waited so long for its lock',
      );
      const givenBackAt = Date.now();
      giveBack();
      await assert.rejects(other.isOver);
      // The service notes this moment itself, with the same clock as every start. So it is certain
      // which starts are allowed, however late their lines come.
      const uncertainAt = await findNoted(project, LOST);
      for (const { startedAt } of launched) {
        const afterMs = Date.parse(startedAt) - uncertainAt;
        assert.ok(afterMs <= 0, `something was launched ${afterMs} ms after the loss was noticed`);
      }
      const own = (await readLines(project, 'lost-long')).slice(0, 2);
      assert.deepEqual(
        own.map(({ event }) => event),
        ['start', 'end'],
      );
      const endedAt = own[1]?.time ?? NaN;
      assert.ok(endedAt < givenBackAt, 'it ended while somebody else had the lock');

      await project.waitForHealth(200);
      await waitUntil('it goes on', async () => {
        return (await countStarts(project, 'lost-short')) >= startsBefore + 2;
      });
      await waitUntil('the result', async () => hasEnded(await readOldest(project, long.id)));
      const saved = await readOldest(project, long.id);
      assert.deepEqual(states(saved), ['succeeded']);
      // The next due time can have come meanwhile, so only this one counts.
      assert.equal((await readStartsOf(project, 'lost-long', saved)).length, 1);
      const backAt = await findNoted(project, BACK);
      for (const { event, time, dueTime } of await readLines(project, 'lost-long')) {
        if (event !== 'start' || dueTime === saved.dueAt) continue;
        assert.ok(time >= backAt, `started ${backAt - time} ms before the lock was back`);
      }
      const { schedules } = (await project.get('/schedules')).body;
      assert.ok(schedules.every(({ name, state }: Json) => name === null && state === 'active'));
      assert.equal(await project.serviceStart(), started, 'without a restart');
    });

    test('lost during a decision: the due time is not accepted', async () => {
      const [started, other, cutNow, giveBack] = await Promise.all([
        project.serviceStart(),
        prepareLoss(project, 60),
        project.prepareSql(CUT_OWNER),
        project.prepareSql(CUT_OWNER),
      ]);
      const { id } = await project.createSchedule({
        command: command('decision', 0),
        intervalSeconds: 8,
      });
      // Only a preparation, before the first due time: the decision waits in the database until the
      // test lets it go on.
      await project.sql(
        `create table go_on ();
         create function wait_for_test() returns trigger language plpgsql as $$ begin
           perform pg_advisory_xact_lock(7, 7);
           perform set_config('transaction_timeout', '0', true);
           while not exists (select from go_on) loop perform pg_sleep(0.05); end loop;
           return new; end $$;
         create trigger held before insert on occurrences for each row
           when (new.schedule_id = '${id}') execute function wait_for_test()`,
      );
      // Only this trigger takes that lock, and it is given back after the COMMIT or the rollback.
      const countHeld = () =>
        project.sql(
          `select count(*) from pg_locks
           where locktype = 'advisory' and (classid, objid, objsubid) = (7, 7, 2) and granted`,
        );
      await waitUntil('the decision is in progress', async () => (await countHeld()) === '1');
      const heldSince = Date.now();
      const isUncertain = async () =>
        (await readCode(project, 'GET', '/healthz'))[1] === 'ownership_uncertain';
      // All with one command, because the time is short: whether it is still held, and its end.
      const letGoOn = () =>
        project.sql(
          `select count(*) from pg_locks where locktype = 'advisory' and classid = 7 and granted;
           begin; insert into go_on default values; commit;
           do $$ begin
             while exists (select from pg_locks where locktype = 'advisory' and classid = 7) loop
               perform pg_sleep(0.02);
             end loop; end $$`,
        );
      cutNow();
      await waitForLoss(project);
      const held = await letGoOn();
      // After 10 s, the service gives up the decision, and then nothing is accepted anyway.
      const heldMs = Date.now() - heldSince;
      assert.ok(heldMs < 8_000, `inconclusive: too late, the decision was held for ${heldMs} ms`);
      assert.equal(held, '1', 'inconclusive: too late, the decision has ended before');
      assert.deepEqual(await project.history(id), [], 'nothing was accepted');
      assert.ok(await isUncertain(), 'inconclusive: too late, the service has ended meanwhile');
      const backAt = Date.now();
      giveBack();
      await assert.rejects(other.isOver);
      // It can have ended for another reason, for example because its connection broke.
      const readReason = async (): Promise<string | undefined> => {
        const lines = (await readLog(project)).split('\n');
        const first = lines.find((line) => line.includes(id) && line.includes('not be accepted'));
        return first && JSON.parse(first).err.message;
      };
      let reason: string | undefined;
      await waitUntil('the reason is known', async () => {
        reason = await readReason();
        return reason !== undefined;
      });
      assert.match(
        reason ?? '',
        /uncertain whether this service is the owner/,
        `inconclusive: it ended because of "${reason}"`,
      );

      await project.waitForHealth(200);
      await waitForLines(project, 'decision', 2);
      const accepted = (await project.history(id)).filter(({ type }) => type === 'occurrence');
      const { dueAt, acceptedAt, attempts } = accepted.at(-1) ?? {};
      assert.ok(Date.parse(acceptedAt) >= backAt, 'decided again, and only now');
      assert.equal(attempts.length, 1);
      assert.equal((await readLines(project, 'decision'))[0]?.key, `${id}/${dueAt}`);
      assert.equal(await project.serviceStart(), started, 'without a restart');
      await project.request('DELETE', `/schedules/${id}`);
    });

    test('somebody else was the owner meanwhile: it ends and saves nothing', async () => {
      const started = await project.serviceStart();
      const { id } = await project.createSchedule({
        command: command('taken', untilSign('taken-end')),
        intervalSeconds: 20,
      });
      const raise = 'update ownership set number = number + 1;';
      const [other, giveSign] = await Promise.all([
        prepareLoss(project, 5, raise),
        project.prepareSign('taken-end'),
        waitForLines(project, 'taken', 1),
      ]);
      await cutOwner(project);
      await waitUntil('it is noticed', async () => {
        return (await readCode(project, 'GET', '/healthz'))[1] === 'ownership_uncertain';
      });
      giveSign();
      await waitForLines(project, 'taken', 2);
      await other.isOver;
      await waitUntil('it has ended', async () => (await project.serviceStart()) !== started);
      await project.waitForHealth(200);

      await waitUntil('the end', async () => hasEnded(await readOldest(project, id)));
      const repeated = await readOldest(project, id);
      assert.deepEqual(states(repeated), ['interrupted', 'succeeded']);
      const starts = await readStartsOf(project, 'taken', repeated);
      assert.equal(starts.length, 2);
      assert.equal(starts[0]?.key, starts[1]?.key);
      assert.match(await readLog(project), /has taken over this database/);
    });

    test('somebody took over unnoticed: the next change is refused, and it ends', async () => {
      const started = await project.serviceStart();
      const { schedules } = (await project.get('/schedules')).body;
      const LOSS = 'it is uncertain';
      const lossesBefore = (await readLog(project)).split(LOSS).length;
      // It still has the lock and gets an answer to every question about it.
      await project.sql('update ownership set number = number + 1');
      const { status } = await project.post('/schedules', { command: 'true', intervalSeconds: 60 });
      assert.notEqual(status, 201);
      await waitUntil('it has ended', async () => (await project.serviceStart()) !== started);
      assert.equal((await readLog(project)).split(LOSS).length, lossesBefore);
      await project.waitForHealth(200);
      const after = (await project.get('/schedules')).body.schedules;
      assert.equal(after.length, schedules.length, 'nothing was saved');
    });

    test('stopped meanwhile: that is noted when the lock is back, and is no crash', async () => {
      // It comes back by itself, because the service only waits for 10 s, and only for 8 s if it stops.
      const other = await prepareLoss(project, 6);
      const { id } = await project.createSchedule({
        command: command('noted', 30),
        intervalSeconds: 5,
      });
      await waitForLines(project, 'noted', 1);
      await Promise.all([
        cutOwner(project),
        waitForLoss(project).then(() => project.compose('stop', 'scheduler')),
      ]);
      await other.isOver;
      const stoppedAt = await findNoted(project, 'stopping');
      assert.ok(
        (await findNoted(project, LOST)) < stoppedAt,
        'inconclusive: stopped before the loss',
      );
      const backAt = await findNoted(project, BACK);
      assert.ok(stoppedAt + 500 < backAt, 'inconclusive: the lock was back before the stop');
      await project.compose('start', 'scheduler');
      await project.waitForHealth(200);
      assert.equal(states(await readOldest(project, id))[0], 'interrupted');
      assert.equal((await project.get(`/schedules/${id}`)).body.interruptions, 0);
    });
  });

  describe('between the decision to start and the launch', { concurrency: false }, () => {
    const INTERVAL_MS = 30_000;
    let project: ComposeProject;
    before(async () => {
      project = await ComposeProject.create(OBSERVER, 'test/integration/compose.held-pipes.yaml');
      await project.compose('up', '--detach', '--build');
      await project.waitForHealth(200);
    });
    after(() => project.remove());
    afterEach(async () => {
      await endOthers(project);
      // Nothing of this test may start or be prepared during the next one.
      await project.giveSign('prepared');
      const { schedules } = (await project.get('/schedules')).body;
      for (const { id } of schedules) await project.request('DELETE', `/schedules/${id}`);
      const files = ['/data/prepared', '/data/preparations'];
      await project.compose('exec', '-T', 'scheduler', 'rm', '-f', ...files);
    });

    /** Returns while the output of its first command is being prepared, until `goOn` is called. */
    const createWaiting = async (ledger: string): Promise<{ id: string; goOn: () => void }> => {
      const goOn = await project.prepareSign('prepared');
      const { id } = await project.createSchedule({
        command: command(ledger, 0),
        intervalSeconds: INTERVAL_MS / 1_000,
      });
      await waitUntil('the start is saved', async () => {
        return (await project.history(id))[0]?.attempts[0]?.state === 'waiting_to_start';
      });
      return { id, goOn };
    };
    /** When the first preparation went on. The launch would have followed at once. */
    const readPreparedAt = async () => Number((await project.readLedger('preparations'))[0]?.[0]);
    /** Nothing was started before that moment, and afterwards everything once. */
    const assertStartedAfter = async (moment: number, id: string, ledger: string) => {
      await waitUntil('the end', async () => hasEnded(await readOldest(project, id)));
      const { dueAt } = await readOldest(project, id);
      const starts = (await readLines(project, ledger)).filter(({ event }) => event === 'start');
      assert.equal(starts[0]?.dueTime, dueAt);
      // The next due times can have come meanwhile. The same rules hold for them.
      const dueTimes = starts.map(({ dueTime }) => dueTime);
      assert.deepEqual(dueTimes, [...new Set(dueTimes)], 'nothing has started twice');
      for (const { time, dueTime } of starts) {
        const due = Date.parse(dueTime);
        const isInTime = time > moment && time >= due;
        assert.ok(isInTime, `started at ${time}: ${time - moment} and ${time - due} ms after both`);
        const sinceFirst = due - Date.parse(dueAt);
        assert.ok(sinceFirst >= 0 && sinceFirst % INTERVAL_MS === 0, `${dueTime} is no due time`);
      }
    };

    test('the lock is lost: the command starts only when it is back', async () => {
      // It comes back by itself, so that no command of Docker has to be in time for that.
      const other = await prepareLoss(project, 5);
      const { id, goOn } = await createWaiting('between-lost');
      await Promise.all([cutOwner(project), waitForLoss(project).then(goOn)]);
      await other.isOver;
      await project.waitForHealth(200);
      const [lostAt, backAt] = [await findNoted(project, LOST), await findNoted(project, BACK)];
      const preparedAt = await readPreparedAt();
      assert.ok(lostAt <= preparedAt, 'inconclusive: the loss came after the launch');
      assert.ok(preparedAt + 500 < backAt, 'inconclusive: the lock was back before the launch');
      await assertStartedAfter(backAt, id, 'between-lost');
      assert.deepEqual(states(await readOldest(project, id)), ['succeeded'], 'the same attempt');
    });

    test('the service is stopped: the command starts only after the next start', async () => {
      const { id, goOn } = await createWaiting('between-stopped');
      const isStopping = async () => (await readCode(project, 'GET', '/healthz'))[1] === 'stopping';
      await Promise.all([
        project.compose('stop', 'scheduler'),
        waitUntil('the stop is noticed', isStopping).then(goOn),
      ]);
      await project.compose('start', 'scheduler');
      await project.waitForHealth(200);
      const started = Date.parse(await project.serviceStart());
      const preparedAt = await readPreparedAt();
      const stoppedAt = await findNoted(project, 'stopping');
      assert.ok(stoppedAt <= preparedAt, 'inconclusive: the stop came after the launch');
      assert.ok(preparedAt < started, 'inconclusive: it has stopped before the launch');
      await assertStartedAfter(started, id, 'between-stopped');
    });
  });

  describe('while the service itself is held up', { concurrency: false }, () => {
    let project: ComposeProject;
    before(async () => {
      project = await ComposeProject.create(
        OBSERVER,
        'test/integration/compose.stale-answer-proxy.yaml',
      );
      await project.compose('up', '--detach', '--build');
      await project.waitForHealth(200);
    });
    after(async () => {
      await project.docker('rm', '--force', `${project.name}-second`).catch(() => undefined);
      await project.remove();
    });
    const change = () => project.post('/schedules', { command: 'true', intervalSeconds: 3_600 });
    const countLosses = async () => (await readLog(project)).split('it is uncertain').length - 1;

    test('it is still the owner: a change waits for that answer, and is saved', async () => {
      const started = await project.serviceStart();
      await project.compose('pause', 'scheduler');
      const changing = change();
      await sleep(3_000);
      await project.compose('unpause', 'scheduler');
      assert.equal((await changing).status, 201);
      assert.equal(await countLosses(), 0, 'the connection was kept');
      assert.equal(await project.serviceStart(), started);
    });

    test('another one took over: an old answer allows nothing any more', async (t) => {
      await project.createSchedule({
        command: `echo "$(cat /etc/hostname) 0 $SCHEDULER_DUE_TIME" >> /data/held`,
        intervalSeconds: 1,
      });
      await waitForLines(project, 'held', 2);
      const service = (await project.compose('ps', '--quiet', 'scheduler')).trim();
      const signalProxy = (signal: string) => project.compose('kill', '--signal', signal, 'proxy');
      const countHeld = async () =>
        (await readLog(project, 'proxy')).split('answer held').length - 1;

      // The service must not have given up before it was stopped, so that it still trusts the answer.
      // It gives up after 2 s. So both commands are on their way at the same time, a second apart: it
      // asks every second, and then it is judged whether a question was held in between.
      await waitUntil('it is held up with a question in flight', async () => {
        await project.waitForHealth(200);
        const [lossesBefore, heldBefore] = await Promise.all([countLosses(), countHeld()]);
        const arming = signalProxy('SIGUSR2');
        await sleep(1_000);
        await Promise.all([arming, project.compose('pause', 'scheduler')]);
        const [losses, held] = await Promise.all([countLosses(), countHeld()]);
        if (losses === lossesBefore && held > heldBefore) return true;
        await project.compose('unpause', 'scheduler');
        return false;
      });
      const pausedAt = Date.now();
      await signalProxy('SIGHUP');
      await project.startSecondService();
      await waitUntil('the second one takes over', async () => {
        return (await askSecond(project, '/healthz')).status === 'ok';
      });
      await sleep(Math.max(0, pausedAt + 2_500 - Date.now()));

      const before = await project.serviceStart();
      const { schedules } = await askSecond(project, '/schedules');
      const answers: number[] = [];
      await project.compose('unpause', 'scheduler');
      await waitUntil('the first one ends by itself', async () => {
        answers.push((await change()).status);
        return (await project.serviceStart()) !== before;
      });
      t.diagnostic(`answers to changes: ${answers.join(', ')}`);
      assert.ok(!answers.includes(201), 'nothing was accepted');
      assert.ok(answers.includes(503), 'inconclusive: it has answered nothing');
      const after = await askSecond(project, '/schedules');
      assert.equal(after.schedules.length, schedules.length, 'nothing was saved');
      assert.match(await readLog(project), /has taken over this database/);
      const lines = await readLines(project, 'held');
      const later = lines.filter(({ dueTime }) => Date.parse(dueTime) > pausedAt);
      const byFirst = later.filter(({ event }) => event === service.slice(0, 12));
      assert.ok(later.length > 0, 'inconclusive: the second one has started nothing');
      assert.deepEqual(byFirst, [], 'the first one has started nothing any more');
    });
  });

  describe('while the database is away', { concurrency: false }, () => {
    let project: ComposeProject;
    before(async () => {
      project = await ComposeProject.create(OBSERVER);
      await project.compose('up', '--detach', '--build');
      await project.waitForHealth(200);
    });
    after(() => project.remove());

    test('commands finish, nothing new starts, and known results are saved afterwards', async () => {
      const LIMIT_MS = 8_000;
      const started = await project.serviceStart();
      const [works, hangs, short] = await Promise.all([
        project.createSchedule({
          command: command('away-works', untilSign('away-end')),
          intervalSeconds: 15,
        }),
        project.createSchedule({
          // Leaves a hidden process behind that holds a lock.
          command: `${command('away-hangs', 0)}
            setsid flock /data/away-lock sleep 600 & sleep 600`,
          timeLimitSeconds: LIMIT_MS / 1_000,
          intervalSeconds: 15,
        }),
        project.createSchedule({ command: command('away-short', 0), intervalSeconds: 1 }),
      ]);
      const giveSign = await project.prepareSign('away-end');
      let hangsSince = NaN;
      // Asks only the service: the outage has to begin before the time limit is reached.
      await waitUntil('both run', async () => {
        const both = await Promise.all([works, hangs].map(({ id }) => readOldest(project, id)));
        hangsSince = Date.parse(both[1]?.attempts[0]?.startedAt);
        return both.every((entry) => entry?.state === 'running');
      });
      await project.compose('stop', '--timeout', '1', 'db');
      await sleep(500);
      const startsBefore = await countStarts(project, 'away-short');
      giveSign();
      await sleep(Math.max(2_000, hangsSince + LIMIT_MS + 2_000 - Date.now()));
      assert.equal((await readLines(project, 'away-works')).at(-1)?.event, 'end', 'it finished');
      // Fails while somebody still holds the lock: then the time limit has not worked.
      await project.compose('exec', '-T', 'observer', 'flock', '-n', '/data/away-lock', 'true');
      // Without the database, nobody can ask what was launched just before the outage.
      assert.equal(
        await countStarts(project, 'away-short'),
        startsBefore,
        'something has started, or a launch before the outage took over 500 ms for its first line, ' +
          'which nobody could observe',
      );

      await project.compose('start', 'db');
      await project.waitForHealth(200);
      await waitUntil('both results', async () => {
        const both = await Promise.all([works, hangs].map(({ id }) => readOldest(project, id)));
        return both.every(hasEnded);
      });
      const [first, limited] = await Promise.all(
        [works, hangs].map(({ id }) => readOldest(project, id)),
      );
      const awaySince = await findNoted(project, LOST);
      for (const { attempts } of [first, limited]) {
        const isMeanwhile = Date.parse(attempts[0].endedAt) > awaySince;
        assert.ok(isMeanwhile, 'inconclusive: it had ended before the outage');
      }
      assert.deepEqual(states(first), ['succeeded']);
      assert.deepEqual(states(limited), ['failed']);
      assert.equal(limited.attempts[0].reason, 'time_limit');
      await waitUntil('it goes on', async () => {
        return (await countStarts(project, 'away-short')) >= startsBefore + 2;
      });
      for (const [ledger, entry] of [
        ['away-works', first],
        ['away-hangs', limited],
      ]) {
        const starts = (await readLines(project, ledger)).filter(
          ({ event, dueTime }) => event === 'start' && dueTime === entry.dueAt,
        );
        assert.equal(starts.length, 1, `${ledger} was not repeated`);
      }
      const shown = (await project.history(short.id)).filter(({ type }) => type === 'occurrence');
      assert.ok(shown.every((entry) => entry.attempts.length <= 1));
      assert.equal(await project.serviceStart(), started, 'it stayed alive');
      const { schedules } = (await project.get('/schedules')).body;
      assert.ok(schedules.every(({ interruptions }: Json) => interruptions === 0));
    });

    test('killed during the outage: repeated with the same key, and nothing else is lost', async () => {
      const { id } = await project.createSchedule({
        command: command('away-killed', untilSign('away-killed-end')),
        intervalSeconds: 15,
      });
      await waitForLines(project, 'away-killed', 1);
      await project.compose('stop', '--timeout', '1', 'db');
      await project.giveSign('away-killed-end');
      await waitForLines(project, 'away-killed', 2);
      await project.killService();
      await project.compose('start', 'db');
      await project.waitForHealth(200);
      await waitUntil('the end', async () => hasEnded(await readOldest(project, id)));
      const entry = await readOldest(project, id);
      assert.deepEqual(states(entry), ['interrupted', 'succeeded']);
      const starts = (await readLines(project, 'away-killed')).filter(
        ({ event, dueTime }) => event === 'start' && dueTime === entry.dueAt,
      );
      assert.equal(starts.length, 2);
      assert.equal(starts[0]?.key, starts[1]?.key);
    });
  });

  describe('with a second service', { concurrency: false }, () => {
    let project: ComposeProject;
    before(async () => {
      project = await ComposeProject.create(OBSERVER);
      await project.compose('up', '--detach', '--build');
      await project.waitForHealth(200);
    });
    after(async () => {
      await project.docker('rm', '--force', `${project.name}-second`).catch(() => undefined);
      await project.remove();
    });
    const inspectSecond = async (format: string) =>
      (await project.docker('inspect', '--format', format, `${project.name}-second`)).stdout.trim();

    test('it ends with a clear message, and has changed, started and marked nothing', async () => {
      const started = await project.serviceStart();
      const { id } = await project.createSchedule({
        command: command('second', untilSign('second-end')),
        intervalSeconds: 5,
      });
      await waitForLines(project, 'second', 1);
      const number = await project.sql('select number from ownership');

      const second = await project.startSecondService();
      await waitUntil('it has ended', async () => {
        return (await inspectSecond('{{.State.Status}}')) === 'exited';
      });
      assert.equal(await inspectSecond('{{.State.ExitCode}}'), '1');
      const { stdout, stderr } = await project.docker('logs', second);
      assert.match(stdout + stderr, /another scheduler service is using this database.*Stop/s);
      await project.docker('rm', second);

      assert.equal(await project.sql('select number from ownership'), number);
      assert.equal(await project.serviceStart(), started);
      assert.equal((await project.get('/healthz')).status, 200);
      const [entry] = await project.history(id);
      assert.deepEqual(states(entry), ['running'], 'the running command was not marked');
      assert.equal(await countStarts(project, 'second'), 1);
      await project.request('DELETE', `/schedules/${id}`);
      await project.giveSign('second-end');
    });

    test('the database restarts while it waits: one of them goes on, the other one ends', async (t) => {
      const { id } = await project.createSchedule({
        command: command('both', 0.4),
        intervalSeconds: 1,
      });
      await waitForLines(project, 'both', 4);
      const started = await project.serviceStart();
      const second = await project.startSecondService();
      await sleep(1_000);
      await project.compose('restart', '--timeout', '1', 'db');

      const ask = `fetch('http://127.0.0.1:3000/healthz').then((a) => process.exit(a.ok ? 0 : 1))`;
      const isHealthy = (container: string) =>
        project.docker('exec', container, 'node', '-e', ask).then(
          () => true,
          () => false,
        );
      const first = (await project.compose('ps', '--quiet', 'scheduler')).trim();
      let healthy: boolean[] = [];
      await waitUntil('one of them goes on', async () => {
        healthy = await Promise.all([first, second].map(isHealthy));
        return healthy.includes(true);
      });
      assert.notDeepEqual(healthy, [true, true], 'never both');
      const [isFirstOwner] = healthy;
      if (isFirstOwner) {
        await waitUntil('the second one ends', async () => {
          return (await inspectSecond('{{.State.Status}}')) === 'exited';
        });
      } else {
        await waitUntil('the first one ends', async () => {
          return (await project.serviceStart()) !== started;
        });
      }
      const before = await countStarts(project, 'both');
      await waitUntil('the schedule carries on', async () => {
        return (await countStarts(project, 'both')) >= before + 3;
      });
      const lines = await readLines(project, 'both');
      const starts = lines.filter(({ event }) => event === 'start');
      let overlapMs = 0;
      for (const [index, start] of starts.entries()) {
        const end = lines.find(({ event, key }) => event === 'end' && key === start.key);
        const next = starts[index + 1];
        if (end && next) overlapMs = Math.max(overlapMs, end.time - next.time);
      }
      t.diagnostic(
        `the ${isFirstOwner ? 'first' : 'second'} one went on, commands overlapped for ${overlapMs} ms`,
      );
      // Whatever started twice was interrupted in between, and the history says so.
      const container = isFirstOwner ? first : second;
      const read = `fetch('http://127.0.0.1:3000/schedules/${id}/history?limit=100')
        .then((a) => a.text()).then((text) => console.log(text))`;
      const { stdout } = await project.docker('exec', container, 'node', '-e', read);
      const ended = JSON.parse(stdout).entries.filter(hasEnded);
      assert.ok(ended.length >= 3, `only ${ended.length} have ended`);
      // Read after the history, so every start of what has ended there has to be in it.
      const allLines = await readLines(project, 'both');
      for (const entry of ended) {
        const own = allLines.filter(
          ({ event, dueTime }) => event === 'start' && dueTime === entry.dueAt,
        ).length;
        const completed = states(entry).filter((state: string) => state === 'succeeded').length;
        const interrupted = states(entry).filter((state: string) => state === 'interrupted').length;
        assert.ok(own >= completed && own <= completed + interrupted, JSON.stringify(entry));
      }
    });
  });

  for (const { what, awaySeconds } of [
    { what: 'and comes back at once', awaySeconds: 0 },
    { what: 'and stays away for 20 s', awaySeconds: 20 },
  ]) {
    describe(`the owner loses its connection to another one ${what}`, () => {
      let project: ComposeProject;
      const second = () => `${project.name}-second`;
      before(async () => {
        project = await ComposeProject.create(OBSERVER);
        await project.compose('up', '--detach', '--build');
        await project.waitForHealth(200);
      });
      after(async () => {
        await project.docker('rm', '--force', second()).catch(() => undefined);
        await project.remove();
      });

      const readOldestOfSecond = async (id: string): Promise<Json> =>
        (await askSecond(project, `/schedules/${id}/history?limit=100`)).entries.at(-1);

      test('it ends, saves nothing and leaves no process, and the work is repeated', async (t) => {
        const service = (await project.compose('ps', '--quiet', 'scheduler')).trim();
        const network = `${project.name}_default`;
        const marker = `${project.name}-${service.slice(0, 12)}`;
        /** All processes of the machine that the commands in the first container have started. */
        const findProcesses = async (): Promise<string[]> => {
          const find = `for file in /proc/[0-9]*/cmdline; do
            tr '\\0' ' ' < $file 2> /dev/null | grep -o "^[^ ]*sh -c sleep.*-${marker} *$"; done; true`;
          const args = ['run', '--rm', '--pid=host', '--network=none', 'postgres:17-alpine'];
          const { stdout } = await project.docker(...args, 'sh', '-c', find);
          return stdout.match(/(attached|detached)-/g) ?? [];
        };
        const [long, ending] = await Promise.all([
          project.createSchedule({
            // Notes ten times a second which container it runs in.
            command: `host=$(cat /etc/hostname)
              setsid sh -c 'sleep 600; :' "detached-${project.name}-$host" &
              sh -c 'sleep 600; :' "attached-${project.name}-$host" &
              left=${100 + awaySeconds * 10}
              while [ $left -gt 0 ]; do
                echo "$host $(date +%s%3N) $SCHEDULER_DUE_TIME $SCHEDULER_IDEMPOTENCY_KEY" >> /data/ticks
                sleep 0.1
                [ -e /data/cut ] && left=$((left - 1))
              done
              true`,
            intervalSeconds: 5,
          }),
          // Ends while the first service is cut off, so that its result is known but not saved.
          project.createSchedule({
            command: command('ending', 'until [ -e /data/cut ]; do sleep 0.05; done'),
            intervalSeconds: 5,
          }),
        ]);
        await waitForLines(project, 'ticks', 1);
        await waitForLines(project, 'ending', 1);
        assert.deepEqual((await findProcesses()).sort(), ['attached-', 'detached-'], 'the control');
        // Before the second one, because that one only waits for 10 s.
        const [started, cutOwnerNow, giveSign] = await Promise.all([
          project.serviceStart(),
          project.prepareSql(CUT_OWNER),
          project.prepareSign('cut'),
        ]);
        await project.startSecondService();
        // The first one keeps the lock without its network, until its connection is cut.
        await Promise.all([
          waitUntil('the second one waits', async () => {
            const answer = await askSecond(project, '/healthz').catch(() => null);
            return answer?.error?.code === 'another_owner';
          }),
          project.docker('network', 'disconnect', network, service),
        ]);
        cutOwnerNow();
        giveSign();
        await waitUntil('the second one takes over', async () => {
          return (await askSecond(project, '/healthz')).status === 'ok';
        });
        await sleep(awaySeconds * 1_000);
        assert.equal(await project.serviceStart(), started, 'it stays alive without a database');
        await project.docker('network', 'connect', network, service);
        await waitUntil('the first one ends by itself', async () => {
          return (await project.serviceStart()) !== started;
        });
        assert.deepEqual(await findProcesses(), [], 'nothing of its commands is left');
        const log = await project.compose('logs', '--no-color', '--no-log-prefix', 'scheduler');
        assert.match(log, /has taken over this database/);

        for (const { id } of [long, ending]) {
          await waitUntil('the end', async () => hasEnded(await readOldestOfSecond(id)));
          assert.deepEqual(states(await readOldestOfSecond(id)), ['interrupted', 'succeeded']);
        }
        const { dueAt } = await readOldestOfSecond(ending.id);
        const starts = (await readLines(project, 'ending')).filter(
          ({ event, dueTime }) => event === 'start' && dueTime === dueAt,
        );
        assert.equal(starts.length, 2);
        assert.equal(starts[0]?.key, starts[1]?.key);

        const all = await readLines(project, 'ticks');
        const ticks = all.filter(({ dueTime }) => dueTime === all[0]?.dueTime);
        assert.equal(new Set(ticks.map(({ key }) => key)).size, 1, 'the same key');
        const isOld = ({ event }: Line) => event === service.slice(0, 12);
        const lastOfOld = ticks.findLast(isOld);
        const own = ticks.filter((tick) => !isOld(tick));
        assert.ok(lastOfOld && own[0], 'both have run it');
        const overlapMs = Math.min(lastOfOld.time, own.at(-1)!.time) - own[0].time;
        t.diagnostic(`both ran the command for ${overlapMs} ms`);
      });
    });
  }
});
