import assert from 'node:assert/strict';
import { once } from 'node:events';
import { connect, createServer, type AddressInfo } from 'node:net';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, waitUntil, type Json } from './compose-project.ts';

const DEFINITIONS = [
  {
    name: 'Nightly “ü”',
    command: 'printf \'%s\' "$GREETING" && exit 3',
    cron: '0,30  2 * * *',
    timezone: 'Europe/Kyiv',
    env: { GREETING: 'héllo = "wörld"\n', EMPTY: '' },
    workingDirectory: '/data',
    retries: 5,
    timeLimitSeconds: 86_400,
  },
  {
    command: 'true',
    intervalSeconds: 86_400,
    timezone: 'UTC',
    env: {},
    retries: 0,
    timeLimitSeconds: 3_600,
  },
];
const NOTE = 'echo "$SCHEDULER_DUE_TIME $SCHEDULER_IDEMPOTENCY_KEY" >> "/data/$LEDGER"';

describe('export and import', () => {
  let one: ComposeProject;
  let other: ComposeProject;

  before(async () => {
    const start = async () => {
      const project = await ComposeProject.create('test/integration/compose.observer.yaml');
      await project.compose('up', '--detach', '--build');
      await project.waitForHealth(200);
      return project;
    };
    [one, other] = await Promise.all([start(), start()]);
  });
  after(() => Promise.all([one, other].map((project) => project?.remove())));

  const importInto = (project: ComposeProject, content: string, key?: string, port?: number) =>
    project.send(
      'POST',
      '/import',
      content,
      key === undefined ? {} : { 'Idempotency-Key': key },
      port,
    );
  const readIds = ({ status, text }: { status: number; text: string }): string[] => {
    assert.equal(status, 201, text);
    const { ids, ...others } = JSON.parse(text);
    assert.deepEqual(others, {});
    return ids;
  };
  const list = async (project: ComposeProject): Promise<Json[]> =>
    (await project.get('/schedules')).body.schedules;
  const documentOf = (schedules: unknown[]) => JSON.stringify({ version: 1, schedules });

  test('the definitions are the same in another environment, and all are paused', async () => {
    for (const definition of DEFINITIONS) await one.createSchedule(definition);
    const deleted = await one.createSchedule({ command: 'deleted', intervalSeconds: 60 });
    await one.request('DELETE', `/schedules/${deleted.id}`);
    const paused = await one.createSchedule({ command: 'paused', intervalSeconds: 60 });
    await one.post(`/schedules/${paused.id}/pause`, undefined);

    const exported = await one.send('GET', '/export');
    assert.equal(exported.status, 200);
    const third = { ...DEFINITIONS[1], command: 'paused', intervalSeconds: 60 };
    assert.deepEqual(JSON.parse(exported.text), {
      version: 1,
      schedules: [...DEFINITIONS, third],
    });

    const importedAt = Date.now();
    const ids = readIds(await importInto(other, exported.text));
    assert.equal((await other.send('GET', '/export')).text, exported.text);
    const schedules = await list(other);
    assert.deepEqual(
      schedules.map(({ id }) => id),
      ids,
      'in the order of the entries',
    );
    const originals = new Set((await list(one)).map(({ id }) => id));
    for (const { id, state, createdAt, pausedAt } of schedules) {
      assert.match(id, /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/);
      assert.ok(!originals.has(id));
      assert.equal(state, 'paused');
      assert.equal(pausedAt, createdAt);
      assert.ok(Math.abs(Date.parse(createdAt) - importedAt) < 5_000);
    }
  });

  test('one wrong entry among 50 is named, nothing is created, and the key stays free', async () => {
    const before = await list(other);
    const entries: Record<string, unknown>[] = Array.from({ length: 50 }, (_, index) => ({
      command: `echo ${index}`,
      intervalSeconds: 3_600,
    }));
    const wrong: [entry: Record<string, unknown>, field: string][] = [
      [{ command: 'true', cron: '0 0 * * MON' }, 'schedules[23].cron'],
      [{ command: 'true', intervalSeconds: 60, id: 'x' }, 'schedules[23].id'],
      [{ command: 'true', intervalSeconds: 60, env: { 'A=B': '' } }, 'schedules[23].env'],
      [{ command: 'true' }, 'schedules[23]'],
    ];
    for (const [entry, field] of wrong) {
      const refused = await importInto(other, documentOf(entries.with(23, entry)), 'corrected');
      assert.equal(refused.status, 400);
      const { error } = JSON.parse(refused.text);
      assert.deepEqual([error.code, error.field], ['invalid_request', field]);
      assert.ok(error.message.includes(field), error.message);
    }
    assert.deepEqual(await list(other), before);
    assert.equal(readIds(await importInto(other, documentOf(entries), 'corrected')).length, 50);
  });

  test('after a lost answer, the repeat returns the original IDs, whatever happened since', async () => {
    const content = documentOf([
      { name: 'lost', command: 'true', intervalSeconds: 3_600 },
      { name: 'lost', command: 'true', intervalSeconds: 3_600 },
    ]);
    let lost = '';
    const relay = createServer((client) => {
      const service = connect({ host: '127.0.0.1', port: other.port });
      client.pipe(service);
      service.on('data', (data) => {
        lost += data.toString();
        client.destroy();
        service.destroy();
      });
      client.on('error', () => undefined);
      service.on('error', () => undefined);
    }).listen(0, '127.0.0.1');
    await once(relay, 'listening');
    const { port } = relay.address() as AddressInfo;
    assert.equal((await importInto(other, content, 'lost', port)).status, 0);
    relay.close();
    assert.match(lost, /^HTTP\/1\.1 201 /);

    const repeat = async (): Promise<string[]> => {
      const answer = await importInto(other, content, 'lost');
      assert.equal(answer.headers['idempotency-replayed'], 'true');
      assert.ok(lost.endsWith(answer.text), 'the same bytes');
      return readIds(answer);
    };
    const [first, second] = await repeat();
    assert.equal((await list(other)).filter(({ name }) => name === 'lost').length, 2);
    await other.compose('restart', '--timeout', '1', 'scheduler');
    await other.waitForHealth(200);
    await repeat();
    assert.equal((await other.post(`/schedules/${first}/resume`, undefined)).status, 200);
    assert.equal((await other.request('DELETE', `/schedules/${second}`)).status, 200);
    await repeat();
    const left = (await list(other)).filter(({ name }) => name === 'lost');
    assert.deepEqual(
      left.map(({ id, state }) => [id, state]),
      [[first, 'active']],
    );
  });

  test('another key or none creates independent copies, other bytes are refused', async () => {
    const entry = { name: 'copies', command: 'true', intervalSeconds: 3_600 };
    const content = documentOf([entry]);
    const answers = [
      await importInto(other, content, 'copy'),
      await importInto(other, content, 'another'),
      await importInto(other, content),
      await importInto(other, content),
    ];
    assert.equal(new Set(answers.flatMap(readIds)).size, 4);
    const copies = (await list(other)).filter(({ name }) => name === 'copies');
    assert.deepEqual(
      copies.map(({ state }) => state),
      ['paused', 'paused', 'paused', 'paused'],
    );
    const formatted = JSON.stringify(JSON.parse(content), null, 1);
    for (const changed of [formatted, documentOf([{ ...entry, retries: 1 }])]) {
      const refused = await importInto(other, changed, 'copy');
      assert.equal(refused.status, 409);
      assert.equal(JSON.parse(refused.text).error.code, 'request_key_reused');
    }
    // A creation has keys of its own.
    const headers = { 'Idempotency-Key': 'copy' };
    const created = await other.send('POST', '/schedules', JSON.stringify(entry), headers);
    assert.equal(created.status, 201);
    assert.equal(created.headers['idempotency-replayed'], undefined);
  });

  test('nothing starts before the resume, and two environments never share a key', async () => {
    const content = documentOf(
      ['a', 'b'].map((name) => ({
        command: NOTE,
        intervalSeconds: 1,
        env: { LEDGER: `import-${name}` },
      })),
    );
    const readStarts = async (project: ComposeProject) =>
      (
        await Promise.all(
          ['a', 'b'].map((name) => project.readLedger(`import-${name}`).catch(() => [])),
        )
      ).flat();
    const imported = await Promise.all(
      [one, other].map(async (project) => ({
        project,
        ids: readIds(await importInto(project, content)),
      })),
    );
    await sleep(3_500);
    const keys = await Promise.all(
      imported.map(async ({ project, ids }) => {
        assert.deepEqual(await readStarts(project), [], 'nothing starts while paused');
        const resumedAt = Date.now();
        for (const id of ids) {
          assert.equal((await project.post(`/schedules/${id}/resume`, undefined)).status, 200);
        }
        await waitUntil('6 starts', async () => (await readStarts(project)).length >= 6);
        const starts = await readStarts(project);
        for (const [dueTime, key] of starts) {
          assert.ok(Date.parse(dueTime ?? '') > resumedAt - 50, 'nothing is caught up');
          assert.ok(ids.some((id) => key === `${id}/${dueTime}`));
        }
        return starts.map(([, key]) => key);
      }),
    );
    const [first = [], second = []] = keys;
    assert.equal(new Set([...first, ...second]).size, first.length + second.length);
  });

  test('an empty list, another version and the largest document', async () => {
    const before = (await list(one)).length;
    assert.deepEqual(readIds(await importInto(one, documentOf([]))), []);
    const refused: [content: string, field: string | undefined][] = [
      ['{"version":2,"schedules":[]}', 'version'],
      ['{"schedules":[]}', 'version'],
      ['{"version":1}', 'schedules'],
      ['{"version":1,"schedules":[],"extra":1}', 'extra'],
      ['[]', undefined],
    ];
    for (const [content, field] of refused) {
      const { status, text } = await importInto(one, content);
      assert.equal(status, 400, content);
      assert.equal(JSON.parse(text).error.field, field, content);
    }

    // As many entries as fit into 1 MiB, filled up to the last byte with spaces.
    const entry = '{"command":"x","intervalSeconds":86400}';
    const entries = Array.from({ length: 25_000 }, () => entry).join(',');
    const largest = `{"version":1,"schedules":[${entries}]}`.padEnd(1_048_576);
    assert.equal(largest.length, 1_048_576);
    const tooLarge = await importInto(one, `${largest} `);
    assert.equal(tooLarge.status, 413);
    assert.equal((await list(one)).length, before);
    assert.equal(new Set(readIds(await importInto(one, largest))).size, 25_000);

    // Too few numbers are left for all of them. The refused import must not use them up.
    const refusedTwice = [await importInto(one, largest), await importInto(one, largest)];
    for (const { status, text } of refusedTwice) {
      assert.equal(status, 409, text);
      assert.equal(JSON.parse(text).error.code, 'no_user_number_left');
    }
    await one.createSchedule({ command: 'true', intervalSeconds: 3_600 });
  });

  test('nothing of a document gets into the log of the service', async () => {
    const secret = 'secret-7f3a9c';
    const entry = { command: `echo ${secret}`, intervalSeconds: 3_600, env: { TOKEN: secret } };
    assert.equal((await importInto(other, documentOf([entry]))).status, 201);
    assert.equal((await importInto(other, documentOf([entry, { env: secret }]))).status, 400);
    assert.equal((await importInto(other, `{"version":1,"${secret}`)).status, 400);
    const log = await other.compose('logs', '--no-color', 'scheduler');
    assert.ok(log.includes('/import'), 'the requests are in the log');
    assert.ok(!log.includes(secret));
  });
});
