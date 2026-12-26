import assert from 'node:assert/strict';
import { once } from 'node:events';
import { connect, createServer, type AddressInfo } from 'node:net';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, waitUntil, type Json } from './compose-project.ts';

describe('a creation that is repeated', () => {
  let project: ComposeProject;

  before(async () => {
    project = await ComposeProject.create('test/integration/compose.observer.yaml');
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
  });
  after(() => project.remove());

  const create = (content: string, key?: string | string[], port?: number) => {
    const headers = key === undefined ? {} : { 'Idempotency-Key': key };
    return project.send('POST', '/schedules', content, headers, port);
  };
  const content = (name: string, settings: Record<string, unknown> = {}) =>
    JSON.stringify({ name, command: 'true', intervalSeconds: 3_600, ...settings });
  const findByName = async (name: string): Promise<Json[]> => {
    const { schedules } = (await project.get('/schedules')).body;
    return schedules.filter((schedule: Json) => schedule.name === name);
  };
  const assertError = (
    { status, text }: { status: number; text: string },
    expected: { status: number; code: string; field?: string },
  ) => {
    assert.equal(status, expected.status, text);
    const { error, ...others } = JSON.parse(text);
    const { message, ...rest } = error;
    const { code, field } = expected;
    assert.deepEqual(rest, field === undefined ? { code } : { code, field });
    assert.ok(typeof message === 'string' && message !== '');
    assert.deepEqual(others, {});
  };

  test('20 equal requests at the same moment create one schedule and get the same bytes', async () => {
    const body = content('at once');
    const answers = await Promise.all(
      Array.from({ length: 20 }, async () => {
        const askedAt = performance.now();
        const answer = await create(body, 'at-once');
        return { ...answer, tookMs: performance.now() - askedAt };
      }),
    );

    // Nobody waits for the key longer than half a second. Such an answer never comes earlier.
    const gaveUp = answers.filter(({ status, tookMs }) => status === 503 && tookMs >= 500);
    assert.equal(gaveUp.length, 0, 'inconclusive: the first request held the key for over 500 ms');
    assert.deepEqual(new Set(answers.map(({ status }) => status)), new Set([201]));
    assert.equal(new Set(answers.map(({ text }) => text)).size, 1, 'the same bytes');
    const repeated = answers.filter(({ headers }) => headers['idempotency-replayed'] === 'true');
    assert.equal(repeated.length, 19);
    const [schedule, ...others] = await findByName('at once');
    assert.deepEqual(others, []);
    assert.equal(schedule.id, JSON.parse(answers[0]?.text ?? '').id);
  });

  test('after a lost answer, the repeat gets the original one', async () => {
    // Takes the answer from the service, so the creation is saved, and keeps it from the client.
    let lost = '';
    const relay = createServer((client) => {
      const service = connect({ host: '127.0.0.1', port: project.port });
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
    try {
      const body = content('lost');
      const { port } = relay.address() as AddressInfo;
      assert.equal((await create(body, 'lost', port)).status, 0, 'no answer has arrived');
      assert.match(lost, /^HTTP\/1\.1 201 /);

      const repeated = await create(body, 'lost');
      assert.equal(repeated.status, 201);
      assert.ok(lost.endsWith(repeated.text), 'the same bytes');
      assert.equal((await findByName('lost')).length, 1);
    } finally {
      relay.close();
    }
  });

  test('if the service dies before the creation is saved, the repeat creates one', async () => {
    const body = content('killed');
    // Only a preparation: this creation cannot be saved before the kill, however long that takes.
    await project.sql(
      `create function wait_before_saving() returns trigger language plpgsql as
         $$ begin
           perform set_config('transaction_timeout', '0', true);
           perform pg_sleep(60);
           return new;
         end $$;
       create trigger slow before insert on schedules for each row
         when (new.name = 'killed') execute function wait_before_saving()`,
    );
    const kill = await project.prepareQuickKill();
    const unanswered = create(body, 'killed');
    const isSaving = `from pg_stat_activity where wait_event = 'PgSleep'`;
    await waitUntil('it is being saved', async () => {
      return (await project.sql(`select count(*) ${isSaving}`)) === '1';
    });
    await kill();
    assert.equal((await unanswered).status, 0, 'inconclusive: answered before the kill');
    // PostgreSQL does not notice the end of the service while it sleeps.
    await project.sql(`select pg_terminate_backend(pid) ${isSaving}`);
    await project.sql('drop trigger slow on schedules; drop function wait_before_saving');
    await project.waitForHealth(200);

    assert.deepEqual(await findByName('killed'), []);
    const repeated = await create(body, 'killed');
    assert.equal(repeated.status, 201);
    assert.equal(repeated.headers['idempotency-replayed'], undefined, 'nothing was saved before');
    assert.equal((await findByName('killed')).length, 1);
  });

  test('the same key with other bytes is refused, whatever they mean', async () => {
    const body = '{"name":"other","command":"true","intervalSeconds":3600}';
    assert.equal((await create(body, 'other')).status, 201);
    for (const other of [
      '{"name":"other","command":"false","intervalSeconds":3600}',
      '{"name":"other", "command":"true","intervalSeconds":3600}',
      '{"command":"true","name":"other","intervalSeconds":3600}',
      '{"name":"other","command":"true","intervalSeconds":3.6e3}',
    ]) {
      const refused = await create(other, 'other');
      assertError(refused, { status: 409, code: 'request_key_reused', field: 'Idempotency-Key' });
    }
    assert.equal((await findByName('other')).length, 1);
  });

  test('the original answer stays after a restart, a pause and a deletion, and starts nothing', async () => {
    const settings = { command: 'echo "$SCHEDULER_DUE_TIME" >> /data/kept', intervalSeconds: 1 };
    const body = content('kept', settings);
    const original = await create(body, 'kept');
    const { id } = JSON.parse(original.text);
    const repeat = async () => {
      const { status, text, headers } = await create(body, 'kept');
      assert.deepEqual([status, text], [201, original.text]);
      assert.equal(headers['idempotency-replayed'], 'true');
    };
    const countStarts = async () => (await project.readLedger('kept')).length;
    await waitUntil('a start', async () => (await countStarts().catch(() => 0)) > 0);

    await project.compose('restart', '--timeout', '1', 'scheduler');
    await project.waitForHealth(200);
    await repeat();

    assert.equal((await project.post(`/schedules/${id}/pause`, undefined)).status, 200);
    await sleep(500);
    const starts = await countStarts();
    await repeat();
    await sleep(2_500);
    assert.equal((await project.get(`/schedules/${id}`)).body.state, 'paused');
    assert.equal(await countStarts(), starts);

    assert.equal((await project.request('DELETE', `/schedules/${id}`)).status, 200);
    await repeat();
    await sleep(2_500);
    assert.equal((await project.get(`/schedules/${id}`)).body.state, 'deleted');
    assert.equal(await countStarts(), starts);
    assert.deepEqual(await findByName('kept'), []);
  });

  test('a refused creation leaves the key free, and a malformed key is refused', async () => {
    const refused = await create(content('free', { retries: 6 }), 'free');
    assertError(refused, { status: 400, code: 'invalid_request', field: 'retries' });
    assert.equal((await create(content('free'), 'free')).status, 201);

    const longest = 'k'.repeat(255);
    assert.equal((await create(content('longest'), longest)).status, 201);
    for (const key of ['', ' ', 'a b', 'ü', `${longest}k`, ['one', 'two'], ['same', 'same']]) {
      const answer = await create(content('malformed'), key);
      assertError(answer, { status: 400, code: 'invalid_request', field: 'Idempotency-Key' });
    }
    assert.deepEqual(await findByName('malformed'), []);
  });

  test('without a key, two equal requests create two schedules', async () => {
    const body = content('twice');
    const answers = await Promise.all([create(body), create(body)]);
    assert.deepEqual(
      answers.map(({ status }) => status),
      [201, 201],
    );
    assert.equal((await findByName('twice')).length, 2);
  });

  test('every kind of error has the same form', async () => {
    const send = (method: string, path: string, body?: string, headers = {}) =>
      project.send(method, path, body, headers);
    const invalid = { status: 400, code: 'invalid_request' };
    assertError(await send('POST', '/schedules', '{"command"'), invalid);
    assertError(await send('POST', '/schedules', '[]'), invalid);
    assertError(await send('POST', '/schedules', '{"command":"","retries":9}'), invalid);
    const unknownField = content('x', { interval: 5 });
    assertError(await send('POST', '/schedules', unknownField), { ...invalid, field: 'interval' });
    const wrongEnv = content('x', { env: { 'A=B': 'x', '1': 'y' } });
    assertError(await send('POST', '/schedules', wrongEnv), { ...invalid, field: 'env' });
    assertError(await send('GET', '/schedules/x/history?limit=0'), { ...invalid, field: 'limit' });
    assertError(await send('GET', '/%GG'), invalid);
    const xml = { 'content-type': 'text/xml' };
    assertError(await send('POST', '/schedules', '<x/>', xml), { ...invalid, status: 415 });
    const large = content('x', { env: { A: 'x'.repeat(2_000_000) } });
    const tooLarge = await send('POST', '/schedules', large);
    // The service may close the connection before everything was sent.
    if (tooLarge.status !== 0) assertError(tooLarge, { ...invalid, status: 413 });

    const id = '00000000-0000-4000-8000-000000000000';
    const notFound = { status: 404, code: 'not_found' };
    assertError(await send('GET', '/nothing'), notFound);
    assertError(await send('GET', `/schedules/${id}`), notFound);
    assertError(await send('GET', `/schedules/${id}/history`), notFound);
    assertError(await send('POST', `/schedules/${id}/pause`), notFound);
    assertError(await send('DELETE', `/schedules/${id}`), notFound);

    const { text } = await create(content('gone'));
    const path = `/schedules/${JSON.parse(text).id}`;
    await send('DELETE', path);
    assertError(await send('POST', `${path}/resume`), { status: 409, code: 'schedule_deleted' });
  });

  test('while another request with the key holds it too long, the answer is 503', async () => {
    const body = content('held');
    const release = await project.holdTransaction(
      `insert into request_keys (kind, key, fingerprint)
         values ('create_schedule', 'held', sha256('x'))`,
    );
    assertError(await create(body, 'held'), { status: 503, code: 'database_unavailable' });
    await release();
    assert.equal((await create(body, 'held')).status, 201, 'safe to repeat');
    assert.equal((await findByName('held')).length, 1);
  });

  test('when no user number is left, a repeat still gets its original answer', async () => {
    const body = content('last');
    await project.sql(`select setval('schedule_user_numbers', 59997)`);
    const original = await create(body, 'last');
    assert.equal(original.status, 201);
    const refused = { status: 409, code: 'no_user_number_left' };
    assertError(await create(content('none'), 'none'), refused);
    assertError(await create(content('none'), 'none'), refused);
    assert.equal((await create(body, 'last')).text, original.text);
  });
});
