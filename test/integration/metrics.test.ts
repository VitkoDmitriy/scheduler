import assert from 'node:assert/strict';
import { once } from 'node:events';
import { connect } from 'node:net';
import { networkInterfaces } from 'node:os';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, waitUntil, type Json } from './compose-project.ts';

type Metrics = Record<string, number>;

/** What an attempt goes through before its result is saved and counted. */
const IN_BETWEEN = ['waiting_to_start', 'running', 'ended_not_saved', 'outdated'];

// One after the other: each one counts what the ones before it have done.
describe('health and metrics', () => {
  let project: ComposeProject;

  before(async () => {
    project = await ComposeProject.create(
      'test/integration/compose.observer.yaml',
      'test/integration/compose.two-places.yaml',
    );
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
  });
  after(() => project.remove());

  const readText = async (): Promise<string> => {
    const { status, text, headers } = await project.send('GET', '/metrics');
    assert.equal(status, 200);
    assert.match(headers['content-type'] ?? '', /^text\/plain; version=0\.0\.4/);
    return text;
  };
  const read = async (): Promise<Metrics> => {
    const lines = (await readText()).split('\n').filter((line) => line && !line.startsWith('#'));
    return Object.fromEntries(
      lines.map((line) => {
        const [, name = '', value] =
          /^(scheduler_[a-z_]+(?:\{outcome="[a-z_]+"\})?) (\S+)$/.exec(line) ?? [];
        assert.ok(name !== '' && Number.isFinite(Number(value)), line);
        return [name.replace(/^scheduler_|"|_total/g, ''), Number(value)];
      }),
    );
  };
  const attempts = (metrics: Metrics) =>
    ['succeeded', 'failed', 'timed_out', 'interrupted', 'not_started'].map(
      (outcome) => metrics[`attempts{outcome=${outcome}}`],
    );
  const pause = async (id: string) => {
    assert.equal((await project.post(`/schedules/${id}/pause`, undefined)).status, 200);
  };
  const create = (settings: Record<string, unknown>) =>
    project.createSchedule({ intervalSeconds: 1, ...settings });
  /** What the histories of these schedules say, in the order of `attempts`. */
  const countHistory = async (ids: string[]) => {
    const entries = (await Promise.all(ids.map((id) => project.history(id)))).flat();
    const all = entries.flatMap((entry) => entry.attempts ?? []);
    const count = (isCounted: (attempt: Json) => boolean) => all.filter(isCounted).length;
    return {
      attempts: [
        count(({ state }) => state === 'succeeded'),
        count(({ state, reason }) => state === 'failed' && reason !== 'time_limit'),
        count(({ reason }) => reason === 'time_limit'),
        count(({ state }) => state === 'interrupted'),
        count(({ state }) => state === 'not_started'),
      ],
      skipped: entries.reduce(
        (sum, { type, dueTimes }) => sum + (type === 'skipped' ? dueTimes : 0),
        0,
      ),
      // Whatever else waits is held by the pause, like the retry of a failure that is counted already.
      isSettled: !all.some(({ state }) => IN_BETWEEN.includes(state)),
    };
  };
  const waitForStarts = (ledger: string, count: number) =>
    waitUntil(`${count} starts in ${ledger}`, async () => {
      return (await project.readLedger(ledger).catch(() => [])).length >= count;
    });

  test('the port answers on 127.0.0.1 and on no other address of the machine', async () => {
    const published = await project.compose('port', 'scheduler', '3000');
    assert.equal(published.trim(), `127.0.0.1:${project.port}`);
    const others = Object.values(networkInterfaces())
      .flatMap((addresses) => addresses ?? [])
      .filter(({ internal, family }) => !internal && family === 'IPv4');
    for (const { address } of others) {
      const socket = connect({ host: address, port: project.port, timeout: 2_000 });
      const answer = await Promise.race([
        once(socket, 'connect').then(() => 'connected'),
        once(socket, 'timeout').then(() => 'nothing'),
      ]).catch(() => 'refused');
      socket.destroy();
      assert.notEqual(answer, 'connected', address);
    }
  });

  test('the numbers match what has happened', async () => {
    const before = await read();
    assert.deepEqual(attempts(before), [0, 0, 0, 0, 0]);
    assert.equal(before['places'], 2);
    assert.equal(before['places_taken'], 0);
    assert.equal(before['database_up'], 1);

    const success = await create({ command: 'true' });
    const failure = await create({ command: 'echo x >> /data/failure; exit 1', retries: 1 });
    const missing = await create({ command: 'true', workingDirectory: '/missing' });
    await waitForStarts('failure', 1);
    // A failing command never makes the service unhealthy.
    assert.equal((await project.get('/healthz')).status, 200);
    await waitForStarts('failure', 2);
    for (const { id } of [success, failure, missing]) await pause(id);
    const hanging = await create({
      command: 'echo x >> /data/limit; sleep 60',
      timeLimitSeconds: 1,
      intervalSeconds: 3,
    });
    // Asks only the service, so that the pause comes before the next due time.
    await waitUntil('its start', async () => {
      return (await project.history(hanging.id))[0]?.attempts?.[0]?.startedAt != null;
    });
    await pause(hanging.id);
    // The resume skips what has passed meanwhile, and that is counted too.
    await sleep(2_500);
    await project.post(`/schedules/${success.id}/resume`, undefined);
    await pause(success.id);

    const ids = [success, failure, missing, hanging].map(({ id }) => id);
    let expected = await countHistory(ids);
    await waitUntil('nothing runs', async () => {
      expected = await countHistory(ids);
      return expected.isSettled && (await read())['places_taken'] === 0;
    });
    const metrics = await read();
    assert.deepEqual(attempts(metrics), expected.attempts);
    const [succeeded = 0, failed = 0, timedOut, interrupted, notStarted = 0] = expected.attempts;
    assert.ok(succeeded > 5 && failed >= 2 && notStarted > 5, String(expected.attempts));
    assert.deepEqual([timedOut, interrupted], [1, 0]);
    assert.equal((await project.readLedger('limit')).length, 1, 'it was really launched, once');
    assert.equal(metrics['retries'], 1);
    assert.equal(metrics['recoveries'], 0);
    assert.equal(metrics['skipped_due_times'], expected.skipped);
    assert.ok(expected.skipped >= 10, `${expected.skipped} skipped`);
  });

  test('waiting work while all places are taken, and a recovery after a kill', async () => {
    const long = await Promise.all(
      ['a', 'b'].map((name) =>
        create({
          command: `echo x >> /data/long-${name}; until [ -e /data/long-end ]; do sleep 0.05; done`,
          intervalSeconds: 2,
        }),
      ),
    );
    await Promise.all(['a', 'b'].map((name) => waitForStarts(`long-${name}`, 1)));
    const waiting = await create({ command: 'true' });
    await waitUntil('it waits', async () => {
      const [newest] = await project.history(waiting.id);
      return newest?.waiting?.reason === 'no_place';
    });
    const seen = await read();
    assert.equal(seen['places_taken'], 2);
    assert.equal(seen['waiting_occurrences'], 1);
    const [{ dueAt }] = await project.history(waiting.id);
    const age = (Date.now() - Date.parse(dueAt)) / 1_000;
    assert.ok(Math.abs((seen['oldest_waiting_seconds'] ?? NaN) - age) < 1, `about ${age} s`);

    // The counters begin again with the process.
    await project.killService();
    await project.waitForHealth(200);
    for (const { id } of [...long, waiting]) await pause(id);
    const after = await read();
    assert.equal(after['attempts{outcome=interrupted}'], 2);
    await project.giveSign('long-end');
    await waitUntil('nothing runs', async () => (await read())['places_taken'] === 0);
    const settled = await read();
    assert.equal(settled['waiting_occurrences'], 0);
    assert.equal(settled['oldest_waiting_seconds'], 0);
    const starts = await Promise.all(['a', 'b'].map((name) => project.readLedger(`long-${name}`)));
    assert.equal(settled['recoveries'], starts.flat().length - 2);
    assert.equal(settled['attempts{outcome=failed}'], 0);
    // Whatever was held by the pause is still a recovery when it starts.
    for (const { id } of long) await project.request('DELETE', `/schedules/${id}`);
  });

  test('work that waits for something else than a place is not counted', async () => {
    const untilSign = (name: string) =>
      `echo "$SCHEDULER_DUE_TIME" >> /data/${name}; until [ -e /data/${name}-end ]; do sleep 0.05; done`;
    // The database refuses every start of this one, although there are places.
    const refused = await create({ command: 'true', name: 'refused' });
    await project.sql(
      `create function refuse() returns trigger language plpgsql as $$ begin
         raise exception 'refused by the test'; end $$;
       create trigger refuse before insert on attempts for each row
         when (new.schedule_id = '${refused.id}') execute function refuse()`,
    );
    const newest = async (id: string) => (await project.history(id))[0];
    await waitUntil('its start is refused', async () => {
      return (await newest(refused.id))?.waiting?.reason === 'decision_refused';
    });
    const ending = await create({ command: untilSign('ending') });
    await waitForStarts('ending', 1);
    const first = await create({ command: untilSign('first') });
    await waitForStarts('first', 1);
    const second = await create({ command: untilSign('second') });
    await waitUntil('only this one waits for a place', async () => {
      return (await newest(second.id))?.waiting?.reason === 'no_place';
    });
    assert.equal((await read())['waiting_occurrences'], 1);

    // The result of the one that ends cannot be saved. Its place is free again before that.
    const service = project.followLog('scheduler');
    const release = await project.holdTransaction(
      `select from schedules where id = '${ending.id}' for update`,
    );
    try {
      await project.giveSign('ending-end');
      await waitForStarts('second', 1);
      const seen = await read();
      const { state, waiting } = await newest(ending.id);
      assert.deepEqual([state, waiting], ['ended_not_saved', null], 'inconclusive: it is saved');
      assert.equal((await newest(refused.id)).waiting.reason, 'decision_refused');
      assert.equal(seen['places_taken'], 2);
      assert.deepEqual([seen['waiting_occurrences'], seen['oldest_waiting_seconds']], [0, 0]);
      await waitUntil('saving has failed once', async () => {
        const lines = service.read().split('\n');
        return lines.some((l) => l.includes('could not be saved yet') && l.includes(ending.id));
      });
    } finally {
      service.stop();
      await release();
    }
    await waitUntil('it is saved', async () => {
      return (await project.history(ending.id)).at(-1)?.state === 'succeeded';
    });
    // The next due times can have come meanwhile, so only this one counts.
    const saved = (await project.history(ending.id)).at(-1)!;
    assert.deepEqual(
      saved.attempts.map(({ kind, state, exitCode }: Json) => [kind, state, exitCode]),
      [['first', 'succeeded', 0]],
    );
    const starts = (await project.readLedger('ending')).filter(([due]) => due === saved.dueAt);
    assert.equal(starts.length, 1, 'its result is known, so it is not repeated');
    const all = [refused, ending, first, second];
    await Promise.all(all.map(({ id }) => project.request('DELETE', `/schedules/${id}`)));
    for (const name of ['first', 'second']) await project.giveSign(`${name}-end`);
    await project.sql('drop trigger refuse on attempts; drop function refuse');
    await waitUntil('nothing runs', async () => (await read())['places_taken'] === 0);
  });

  test('a schedule that waits after interruptions, and the age of its work', async () => {
    const { id } = await create({ command: 'echo x >> /data/interrupted; sleep 60' });
    for (const count of [1, 2, 3]) {
      // Prepared, because the last wait takes only 5 s from the start of the service.
      const [kill] = await Promise.all([
        project.prepareQuickKill(),
        waitForStarts('interrupted', count),
      ]);
      await kill();
      await project.waitForHealth(200);
    }
    const metrics = await read();
    assert.equal(metrics['suspects_waiting'], 1);
    const entry = (await project.history(id)).at(-1);
    assert.equal(entry.waiting.reason, 'waits_after_interruptions');
    const age = (Date.now() - Date.parse(entry.acceptedAt)) / 1_000;
    assert.ok(Math.abs((metrics['oldest_interrupted_seconds'] ?? NaN) - age) < 1, `about ${age} s`);

    await project.request('DELETE', `/schedules/${id}`);
    const settled = await read();
    assert.deepEqual([settled['suspects_waiting'], settled['oldest_interrupted_seconds']], [0, 0]);
  });

  test('a blocked schedule', async () => {
    // It ends when processes become short, because then it cannot start `sleep` any more.
    const { id } = await create({
      command: 'echo x >> /data/blocked; while true; do sleep 0.05; done',
    });
    await waitForStarts('blocked', 1);
    await project.limitProcesses(5);
    try {
      await waitUntil('it is counted', async () => (await read())['blocked_schedules'] === 1);
      assert.equal((await read())['places_taken'], 1, 'it keeps its place');
      assert.equal((await project.get('/healthz')).status, 200);
      await pause(id);
    } finally {
      await project.limitProcesses(4_196);
    }
    await waitUntil('it is confirmed', async () => (await read())['blocked_schedules'] === 0);
  });

  test('without the database: unhealthy, but the metrics answer. With it: healthy again', async () => {
    const started = await project.serviceStart();
    for (const command of ['stop', 'pause']) {
      await project.compose(command, 'db');
      const asked = Date.now();
      const health = await project.get('/healthz');
      const took = Date.now() - asked;
      assert.equal(health.status, 503, command);
      assert.equal(health.body.error.code, 'database_unavailable');
      assert.ok(took < 2_000, `${command}: ${took} ms`);
      const metrics = await read();
      assert.equal(metrics['database_up'], 0);
      assert.equal(metrics['places'], 2);
      for (const name of [
        'waiting_occurrences',
        'oldest_waiting_seconds',
        'suspects_waiting',
        'oldest_interrupted_seconds',
      ]) {
        assert.ok(!(name in metrics), name);
      }

      await project.compose(command === 'stop' ? 'start' : 'unpause', 'db');
      await project.waitForHealth(200);
      assert.equal((await read())['database_up'], 1);
    }
    assert.equal(await project.serviceStart(), started, 'without a restart');
  });

  test('a command that ends itself with SIGKILL has failed, and has reached no time limit', async () => {
    const before = await read();
    const { id } = await create({ command: 'kill -9 $$', intervalSeconds: 5 });
    await waitUntil('it has ended', async () => {
      const metrics = await read();
      return attempts(metrics).some((count, index) => count !== attempts(before)[index]);
    });
    const [succeeded, failed = NaN, ...others] = attempts(before);
    assert.deepEqual(attempts(await read()), [succeeded, failed + 1, ...others]);
    await project.request('DELETE', `/schedules/${id}`);
  });

  test('50 more schedules add no series, and no schedule is named', async () => {
    /** Names and labels, also of the lines that explain them. */
    const series = (text: string) =>
      text.split('\n').map((line) => line.replace(/ [\d.e+-]+$/, ''));
    const countSuccesses = async () => (await read())['attempts{outcome=succeeded}'] ?? NaN;
    const earlier = await countSuccesses();
    const before = await readText();
    const created = await Promise.all(
      Array.from({ length: 50 }, (_, index) => create({ name: `named-${index}`, command: 'true' })),
    );
    await waitUntil('50 results more', async () => (await countSuccesses()) >= earlier + 50);
    const text = await readText();
    assert.deepEqual(series(text), series(before));
    assert.ok(created.every(({ id }) => !text.includes(id)) && !text.includes('named-'));
  });
});

test('a database that answers only small questions: the metrics come soon and claim nothing', async (context) => {
  const project = await ComposeProject.create('test/integration/compose.silent-proxy.yaml');
  context.after(() => project.remove());
  await project.compose('up', '--detach', '--build');
  await project.waitForHealth(200);
  const read = async () => {
    const askedAt = Date.now();
    const { status, text } = await project.send('GET', '/metrics');
    assert.equal(status, 200);
    return { lines: text.split('\n'), tookMs: Date.now() - askedAt };
  };
  assert.ok((await read()).lines.includes('scheduler_database_up 1'));

  await project.createSchedule({ command: 'true', intervalSeconds: 3_600 });
  const { lines, tookMs } = await read();
  assert.ok(tookMs < 2_000, `${tookMs} ms`);
  assert.ok(lines.includes('scheduler_database_up 0'));
  assert.deepEqual(
    lines.filter((line) => /^scheduler_(waiting|oldest|suspects)/.test(line)),
    [],
  );
  assert.equal((await project.get('/healthz')).status, 200, 'inconclusive: nothing is answered');
});
