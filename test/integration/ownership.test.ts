import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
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
const waitForLines = (project: ComposeProject, ledger: string, count: number) =>
  waitUntil(`${count} lines in ${ledger}`, async () => {
    return (await project.readLedger(ledger).catch(() => [])).length >= count;
  });
const readOldest = async (project: ComposeProject, id: string): Promise<Json> =>
  (await project.history(id)).at(-1);
const states = (entry: Json) => entry.attempts.map(({ state }: Json) => state);
const readCode = async (project: ComposeProject, method: string, path: string, body?: unknown) => {
  const answer = await project.request(method, path, body);
  return [answer.status, answer.body?.error?.code];
};

/** Cuts the connection that holds the lock, and only that one. */
const cutOwner = (project: ComposeProject) =>
  project.sql(
    `select pg_terminate_backend(pid) from pg_locks where locktype = 'advisory' and granted`,
  );

/**
 * Cuts the connection that holds the lock, and only that one. Somebody else has waited for the lock
 * and keeps it for some seconds. The result settles when that is over.
 */
const takeLockAway = async (project: ComposeProject, seconds: number, meanwhile = '') => {
  const other = project.sql(
    `select pg_advisory_lock(${LOCK}); ${meanwhile} select pg_sleep(${seconds})`,
  );
  const count = (condition: string) =>
    project.sql(`select count(*) from pg_locks where locktype = 'advisory' and ${condition}`);
  await waitUntil('the other one waits', async () => (await count('not granted')) === '1');
  await cutOwner(project);
  await waitUntil('the other one has it', async () => (await count('not granted')) === '0');
  return { isOver: other };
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
  });

  describe('while the lock is lost', { concurrency: false }, () => {
    let project: ComposeProject;
    before(async () => {
      project = await ComposeProject.create(OBSERVER);
      await project.compose('up', '--detach', '--build');
      await project.waitForHealth(200);
    });
    after(() => project.remove());

    test('nothing starts and nothing is saved, and a running command is not repeated', async () => {
      const started = await project.serviceStart();
      const [long, short] = await Promise.all([
        project.createSchedule({ command: command('lost-long', 3), intervalSeconds: 20 }),
        project.createSchedule({ command: command('lost-short', 0), intervalSeconds: 1 }),
      ]);
      await waitForLines(project, 'lost-long', 1);
      const other = await takeLockAway(project, 60);
      await waitUntil('it is noticed', async () => {
        return (await readCode(project, 'GET', '/healthz'))[1] === 'ownership_uncertain';
      });
      await sleep(500); // What was sent before can still arrive.
      const startsBefore = await countStarts(project, 'lost-short');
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
      await waitForLines(project, 'lost-long', 2);
      const during = await readOldest(project, long.id);
      assert.deepEqual(states(during), ['ended_not_saved'], 'its end is known, but not saved');
      assert.deepEqual(await project.history(short.id), historyBefore, 'nothing was saved');
      assert.equal(await countStarts(project, 'lost-short'), startsBefore, 'nothing has started');
      assert.equal(
        (await readCode(project, 'GET', '/healthz'))[1],
        'ownership_uncertain',
        'inconclusive: the lock is back already',
      );

      await Promise.all([assert.rejects(other.isOver), cutOwner(project)]);
      await project.waitForHealth(200);
      await waitUntil('it goes on', async () => {
        return (await countStarts(project, 'lost-short')) >= startsBefore + 2;
      });
      await waitUntil('the result', async () => hasEnded(await readOldest(project, long.id)));
      assert.deepEqual(states(await readOldest(project, long.id)), ['succeeded']);
      assert.equal(await countStarts(project, 'lost-long'), 1);
      const { schedules } = (await project.get('/schedules')).body;
      assert.ok(schedules.every(({ name, state }: Json) => name === null && state === 'active'));
      assert.equal(await project.serviceStart(), started, 'without a restart');
    });

    test('somebody else was the owner meanwhile: it ends and saves nothing', async () => {
      const started = await project.serviceStart();
      const { id } = await project.createSchedule({
        command: command('taken', 3),
        intervalSeconds: 20,
      });
      await waitForLines(project, 'taken', 1);
      const raise = 'update ownership set number = number + 1;';
      const other = await takeLockAway(project, 5, raise);
      await waitForLines(project, 'taken', 2);
      await other.isOver;
      await waitUntil('it has ended', async () => (await project.serviceStart()) !== started);
      await project.waitForHealth(200);

      await waitUntil('the end', async () => hasEnded(await readOldest(project, id)));
      assert.deepEqual(states(await readOldest(project, id)), ['interrupted', 'succeeded']);
      const starts = (await readLines(project, 'taken')).filter(({ event }) => event === 'start');
      assert.equal(starts.length, 2);
      assert.equal(starts[0]?.key, starts[1]?.key);
      const log = await project.compose('logs', '--no-color', '--no-log-prefix', 'scheduler');
      assert.match(log, /has taken over this database/);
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
      const started = await project.serviceStart();
      const [works, hangs, short] = await Promise.all([
        project.createSchedule({ command: command('away-works', 4), intervalSeconds: 15 }),
        project.createSchedule({
          // Leaves a hidden process behind that holds a lock.
          command: `${command('away-hangs', 0)}
            setsid flock /data/away-lock sleep 600 & sleep 600`,
          timeLimitSeconds: 4,
          intervalSeconds: 15,
        }),
        project.createSchedule({ command: command('away-short', 0), intervalSeconds: 1 }),
      ]);
      await waitForLines(project, 'away-works', 1);
      await waitForLines(project, 'away-hangs', 1);
      await project.compose('stop', '--timeout', '1', 'db');
      await sleep(500);
      const startsBefore = await countStarts(project, 'away-short');
      await sleep(6_000);
      assert.equal((await readLines(project, 'away-works')).at(-1)?.event, 'end', 'it finished');
      // Fails while somebody still holds the lock: then the time limit has not worked.
      await project.compose('exec', '-T', 'observer', 'flock', '-n', '/data/away-lock', 'true');
      assert.equal(await countStarts(project, 'away-short'), startsBefore, 'nothing has started');

      await project.compose('start', 'db');
      await project.waitForHealth(200);
      await waitUntil('both results', async () => {
        const both = await Promise.all([works, hangs].map(({ id }) => readOldest(project, id)));
        return both.every(hasEnded);
      });
      const [first, limited] = await Promise.all(
        [works, hangs].map(({ id }) => readOldest(project, id)),
      );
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
        command: command('away-killed', 2),
        intervalSeconds: 15,
      });
      await waitForLines(project, 'away-killed', 1);
      await project.compose('stop', '--timeout', '1', 'db');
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
        command: command('second', 25),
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
      for (const entry of JSON.parse(stdout).entries.filter(hasEnded)) {
        const own = starts.filter(({ dueTime }) => dueTime === entry.dueAt).length;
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

      /** Asks the second service from the inside, because it has no port of its own. */
      const askSecond = async (path: string): Promise<Json> => {
        const ask = `fetch('http://127.0.0.1:3000${path}').then((a) => a.text()).then(console.log)`;
        return JSON.parse((await project.docker('exec', second(), 'node', '-e', ask)).stdout);
      };
      const readOldestOfSecond = async (id: string): Promise<Json> =>
        (await askSecond(`/schedules/${id}/history?limit=100`)).entries.at(-1);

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
        await project.startSecondService();
        await waitUntil('the second one waits', async () => {
          return (await askSecond('/healthz').catch(() => null))?.error?.code === 'another_owner';
        });

        const started = await project.serviceStart();
        await project.docker('network', 'disconnect', network, service);
        await cutOwner(project);
        await project.docker('exec', service, 'touch', '/data/cut');
        await waitUntil('the second one takes over', async () => {
          return (await askSecond('/healthz')).status === 'ok';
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
