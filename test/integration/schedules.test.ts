import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { ComposeProject, hasEnded, waitUntil, type Json } from './compose-project.ts';

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;
const ISO_UTC = /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$/;

describe('schedules', () => {
  let project: ComposeProject;

  before(async () => {
    project = await ComposeProject.create();
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
  });
  after(() => project.remove());

  test('a schedule with the required fields only gets the defaults', async () => {
    const before = Date.now();
    const { status, body } = await project.post('/schedules', {
      command: 'true',
      intervalSeconds: 3600,
    });

    assert.equal(status, 201);
    const { id, createdAt, nextDueAt, ...rest } = body;
    assert.match(id, UUID);
    assert.match(createdAt, ISO_UTC);
    assert.ok(Math.abs(Date.parse(createdAt) - before) < 10_000);
    assert.equal(Date.parse(nextDueAt), Date.parse(createdAt) + 3_600_000);
    assert.deepEqual(rest, {
      name: null,
      command: 'true',
      cron: null,
      intervalSeconds: 3600,
      timezone: 'UTC',
      env: {},
      workingDirectory: null,
      retries: 0,
      timeLimitSeconds: 3600,
      state: 'active',
      pausedAt: null,
      deletedAt: null,
      blocked: null,
      refusedDecision: null,
      interruptions: 0,
      isSuspect: false,
      waitsAfterInterruptions: null,
    });
  });

  test('other containers reach the service by its name and its address', async () => {
    for (const host of ['scheduler', '$(getent hosts scheduler | cut -d " " -f 1)']) {
      const ask = `wget -q -O - "http://${host}:3000/healthz"`;
      const answer = await project.compose('exec', '-T', 'db', 'sh', '-c', ask);
      assert.deepEqual(JSON.parse(answer), { status: 'ok' });
    }
  });

  test('a request with a foreign Host or Origin changes nothing', async () => {
    const active = await project.createSchedule({ command: 'true', intervalSeconds: 3600 });
    const paused = await project.createSchedule({ command: 'true', intervalSeconds: 1 });
    await waitUntil('a run', async () => (await project.history(paused.id)).some(hasEnded));
    assert.equal((await project.post(`/schedules/${paused.id}/pause`, undefined)).status, 200);
    await waitUntil('nothing is open', async () => {
      const isDone = (entry: Json) =>
        entry.type === 'skipped' ? entry.dueTimes !== null : hasEnded(entry);
      return (await project.history(paused.id)).every(isDone);
    });
    const read = async () => [
      await project.get('/schedules'),
      await project.history(active.id),
      await project.history(paused.id),
    ];
    const before = await read();

    const settings = { command: 'true', intervalSeconds: 3600 };
    const changes: [method: string, path: string, body?: unknown][] = [
      ['POST', '/schedules', settings],
      ['POST', '/import', { version: 1, schedules: [settings] }],
      ['POST', `/schedules/${active.id}/pause`],
      ['POST', `/schedules/${paused.id}/resume`],
      ['DELETE', `/schedules/${active.id}`],
      ['DELETE', `/schedules/${paused.id}`],
    ];
    const foreign = [
      [{ host: 'example.com' }, 'host_not_allowed'],
      [{ origin: 'http://example.com' }, 'origin_not_allowed'],
    ] as const;
    for (const [headers, code] of foreign) {
      for (const [method, path, body] of changes) {
        const content = body === undefined ? undefined : JSON.stringify(body);
        const answer = await project.send(method, path, content, headers);
        assert.deepEqual([answer.status, JSON.parse(answer.text).error.code], [403, code], path);
      }
    }

    assert.deepEqual(await read(), before);
  });

  test('all values can be read and listed, also after a restart of the service and of Compose', async () => {
    const values = {
      name: 'Nightly report “ü”',
      command: 'printf \'%s\\n\' "$GREETING" && exit 3',
      intervalSeconds: 86_400,
      timezone: 'Europe/Berlin',
      env: { GREETING: 'héllo = "wörld"\n', EMPTY: '' },
      workingDirectory: '/data',
      retries: 5,
      timeLimitSeconds: 86_400,
    };
    const created = await project.post('/schedules', values);
    assert.equal(created.status, 201);
    const id: string = created.body.id;

    const checkReadAndList = async () => {
      const read = await project.get(`/schedules/${id}`);
      assert.deepEqual(read, { status: 200, body: created.body });
      const list = await project.get('/schedules');
      assert.equal(list.status, 200);
      assert.deepEqual(
        list.body.schedules.filter((schedule: { id: string }) => schedule.id === id),
        [created.body],
      );
    };

    for (const [field, value] of Object.entries(values)) {
      assert.deepEqual(created.body[field], value);
    }
    await checkReadAndList();
    await project.compose('restart', '--timeout', '1', 'scheduler');
    await project.waitForHealth(200);
    await checkReadAndList();
    await project.compose('down', '--timeout', '1');
    await project.compose('up', '--detach');
    await project.waitForHealth(200);
    await checkReadAndList();
  });

  test('the limits of every field are accepted', async () => {
    const smallest = { command: 'x', intervalSeconds: 1, retries: 0, timeLimitSeconds: 1 };
    assert.equal((await project.post('/schedules', smallest)).status, 201);
  });

  test('a wrong value answers 400, names the field and saves nothing', async () => {
    const valid = { command: 'true', intervalSeconds: 60 };
    const wrong: [field: string, value: unknown][] = [
      ['name', 5],
      ['name', 'a\0b'],
      ['command', undefined],
      ['command', ''],
      ['command', '  \n'],
      ['command', 7],
      ['command', 'echo a\0b'],
      ['command', 'echo \ud800'],
      ['intervalSeconds', undefined],
      ['intervalSeconds', 0],
      ['intervalSeconds', -1],
      ['intervalSeconds', 1.5],
      ['intervalSeconds', '60'],
      ['intervalSeconds', 1e300],
      ['timezone', 'Europe/Nowhere'],
      ['timezone', '+02:00'],
      ['timezone', ''],
      ['timezone', 1],
      ['env', []],
      ['env', { A: 1 }],
      ['env', { 'A=B': 'x' }],
      ['env', { '': 'x' }],
      ['env', { A: 'a\0b' }],
      ['env', { SCHEDULER_DUE_TIME: 'x' }],
      ['env', { SCHEDULER_ANYTHING: 'x' }],
      ['workingDirectory', 'data'],
      ['workingDirectory', ''],
      ['workingDirectory', '/a\0b'],
      ['retries', -1],
      ['retries', 6],
      ['retries', 1.5],
      ['retries', null],
      ['timeLimitSeconds', 0],
      ['timeLimitSeconds', 86_401],
      ['timeLimitSeconds', '60'],
      ['comand', 'true'],
      ['id', '2b0c3c0e-51c6-4b0e-8f3e-0e4b9c6f1a11'],
    ];
    const listBefore = await project.get('/schedules');

    for (const [field, value] of wrong) {
      const answer = await project.post('/schedules', { ...valid, [field]: value });
      const what = `${field}: ${JSON.stringify(value)} -> ${JSON.stringify(answer)}`;
      assert.equal(answer.status, 400, what);
      assert.equal(answer.body.error.code, 'invalid_request', what);
      assert.ok(answer.body.error.message.includes(field), what);
      if (field !== 'intervalSeconds' || value !== undefined) {
        assert.equal(answer.body.error.field, field, what);
      }
    }
    for (const body of [[], 'text', null, 5]) {
      assert.equal((await project.post('/schedules', body)).status, 400);
    }

    assert.deepEqual(await project.get('/schedules'), listBefore);
  });

  test('cron and its time zone are stored as given, or refused with the reason', async () => {
    const accepted = [
      { cron: '30 2 * * *', timezone: 'Europe/Kyiv' },
      { cron: '0,30 2 * * *', timezone: 'America/Nuuk' },
      { cron: ' 0  0 * * 7', timezone: 'UTC' },
    ];
    for (const settings of accepted) {
      const { status, body } = await project.post('/schedules', { command: 'true', ...settings });
      assert.equal(status, 201, JSON.stringify(body));
      const { cron, timezone, intervalSeconds } = (await project.get(`/schedules/${body.id}`)).body;
      assert.deepEqual({ cron, timezone, intervalSeconds }, { ...settings, intervalSeconds: null });
    }

    const refused: [settings: Record<string, unknown>, message: RegExp][] = [
      [{ cron: '0 0 * * 1foo' }, /cron: must have five fields/],
      [{ cron: '0 0 * * MON-FRI' }, /cron: must have five fields/],
      [{ cron: '@daily' }, /cron: must have five fields/],
      [{ cron: '0 0 0 * * *' }, /cron: must have five fields/],
      [{ cron: '0 0 1 * 1' }, /cron: must not restrict both/],
      [{ cron: '0 0 31 2 *' }, /cron: never happens/],
      [{ cron: 5 }, /cron/],
      [{ cron: '0 0 * * *', timezone: 'EST' }, /timezone: must be UTC or/],
      [{ cron: '0 0 * * *', timezone: '+02:00' }, /timezone: must be UTC or/],
      [{ cron: '0 0 * * *', timezone: 'Etc/GMT+2' }, /timezone: must be UTC or/],
      [{ cron: '0 0 * * *', intervalSeconds: 60 }, /exactly one of cron and intervalSeconds/],
      [{}, /exactly one of cron and intervalSeconds/],
    ];
    const before = (await project.get('/schedules')).body.schedules.length;
    for (const [settings, message] of refused) {
      const { status, body } = await project.post('/schedules', { command: 'true', ...settings });
      assert.equal(status, 400, JSON.stringify(settings));
      assert.match(body.error.message, message);
    }
    assert.equal((await project.get('/schedules')).body.schedules.length, before);
  });

  test('an unknown ID answers 404', async () => {
    for (const id of ['2b0c3c0e-51c6-4b0e-8f3e-0e4b9c6f1a11', 'not-an-id']) {
      const answer = await project.get(`/schedules/${id}`);
      assert.equal(answer.status, 404);
      assert.equal(answer.body.error.code, 'not_found');
    }
  });

  test('schedules created at the same moment never share a user number', async () => {
    const answers = await Promise.all(
      Array.from({ length: 40 }, () =>
        project.post('/schedules', { command: 'true', intervalSeconds: 3600 }),
      ),
    );

    assert.deepEqual(new Set(answers.map(({ status }) => status)), new Set([201]));
    // Commands will show their number themselves with T005. Until then only the database knows it.
    const [total, different, lowest] = (
      await project.sql(
        'select count(*), count(distinct user_number), min(user_number) from schedules',
      )
    ).split('|');
    assert.equal(different, total);
    assert.equal(lowest, '30000');
  });

  test('when all user numbers are used up, creating is refused and the others carry on', async () => {
    await project.sql(`select setval('schedule_user_numbers', 59997)`);
    const body = { command: 'true', intervalSeconds: 3600 };
    const last = await project.post('/schedules', body);
    assert.equal(last.status, 201);

    for (let i = 0; i < 2; i += 1) {
      const refused = await project.post('/schedules', body);
      assert.equal(refused.status, 409);
      assert.equal(refused.body.error.code, 'no_user_number_left');
      assert.match(refused.body.error.message, /no user number is left/i);
    }

    assert.equal((await project.get(`/schedules/${last.body.id}`)).status, 200);
  });

  test('while the database is away, a request answers 503 and works again afterwards', async () => {
    await project.compose('stop', '--timeout', '5', 'db');
    const answer = await project.get('/schedules');
    assert.equal(answer.status, 503);
    assert.equal(answer.body.error.code, 'database_unavailable');

    await project.compose('start', 'db');
    await project.waitForHealth(200);
    assert.equal((await project.get('/schedules')).status, 200);
  });
});
