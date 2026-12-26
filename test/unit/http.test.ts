import assert from 'node:assert/strict';
import { after, before, test } from 'node:test';
import { pino } from 'pino';
import { Counters } from '../../src/counters.ts';
import { Database } from '../../src/db/database.ts';
import { Ownership } from '../../src/db/ownership.ts';
import { Engine } from '../../src/engine.ts';
import { createApp } from '../../src/http/app.ts';
import { HistoryStore } from '../../src/history.ts';
import { RequestKeys } from '../../src/request-keys.ts';
import { RunStore } from '../../src/runs.ts';
import { ScheduleStore } from '../../src/schedules.ts';

let isReady = true;
let isCertain = true;
let isStopping = false;
let isDatabaseReachable = true;
const logged: string[] = [];
const log = pino({ level: 'trace' }, { write: (line: string) => void logged.push(line) });
const ownership = new Ownership('postgres://nobody@127.0.0.1:1/none', log, () => undefined);
const nowhere = new Database(
  'postgres://nobody@127.0.0.1:1/none',
  { confirm: () => Promise.resolve(), confirmWithin: () => Promise.resolve() },
  log,
);
const counters = new Counters();
const runs = new RunStore(nowhere, counters);
const app = createApp({
  logger: log,
  schedules: new ScheduleStore(nowhere),
  requestKeys: new RequestKeys(nowhere),
  counters,
  history: new HistoryStore(nowhere),
  engine: new Engine(runs, { places: 8, processLimit: 512, ownership, counters, log }),
  findStartObstacle: () =>
    isReady ? undefined : { code: 'starting', message: 'The service is still starting' },
  isOwnershipCertain: () => isCertain,
  isStopping: () => isStopping,
  isDatabaseReachable: async () => {
    whileAsked();
    return isDatabaseReachable;
  },
});
/** Called while a health check waits for the database. */
let whileAsked = () => {};
let baseUrl = '';

before(async () => {
  baseUrl = await app.listen({ host: '127.0.0.1', port: 0 });
});
after(() => app.close());

test('GET /healthz answers 200 with JSON', async () => {
  const response = await fetch(`${baseUrl}/healthz`);

  assert.equal(response.status, 200);
  assert.match(response.headers.get('content-type') ?? '', /^application\/json/);
  assert.deepEqual(await response.json(), { status: 'ok' });
});

test('GET /healthz answers 503 while the database cannot be reached', async () => {
  isDatabaseReachable = false;
  try {
    const response = await fetch(`${baseUrl}/healthz`);

    assert.equal(response.status, 503);
    assert.deepEqual(await response.json(), {
      error: { code: 'database_unavailable', message: 'The database cannot be reached' },
    });
  } finally {
    isDatabaseReachable = true;
  }
});

test('GET /healthz answers 503 while it is uncertain who owns the database', async () => {
  isCertain = false;
  try {
    const response = await fetch(`${baseUrl}/healthz`);

    assert.equal(response.status, 503);
    const body = (await response.json()) as { error: { code: string } };
    assert.equal(body.error.code, 'ownership_uncertain');
  } finally {
    isCertain = true;
  }
});

test('GET /healthz answers 503 if the stop begins while the database is asked', async () => {
  whileAsked = () => (isStopping = true);
  try {
    const response = await fetch(`${baseUrl}/healthz`);

    assert.equal(response.status, 503);
    const body = (await response.json()) as { error: { code: string } };
    assert.equal(body.error.code, 'stopping');
  } finally {
    whileAsked = () => {};
    isStopping = false;
  }
});

test('during a stop, changes are refused, and requests that only read are still answered', async () => {
  isStopping = true;
  try {
    const ask = async (method: string, path: string) => {
      const response = await fetch(`${baseUrl}${path}`, { method });
      const body = (await response.json()) as { error: { code: string } };
      assert.equal(response.headers.get('connection'), 'close', 'no connection is kept');
      return [response.status, body.error.code];
    };
    assert.deepEqual(await ask('GET', '/healthz'), [503, 'stopping']);
    assert.deepEqual(await ask('POST', '/schedules'), [503, 'stopping']);
    assert.deepEqual(await ask('DELETE', '/schedules/1'), [503, 'stopping']);
    assert.deepEqual(await ask('GET', '/schedules'), [503, 'database_unavailable'], 'it was asked');
    assert.deepEqual(await ask('GET', '/nothing-here'), [404, 'not_found']);
  } finally {
    isStopping = false;
  }
});

test('GET /metrics answers without the database, and leaves out what is unknown then', async () => {
  const response = await fetch(`${baseUrl}/metrics`);

  assert.equal(response.status, 200);
  assert.match(response.headers.get('content-type') ?? '', /^text\/plain; version=0\.0\.4/);
  const lines = (await response.text()).split('\n');
  assert.ok(lines.includes('scheduler_database_up 0'));
  assert.ok(lines.includes('scheduler_places 8'));
  assert.ok(lines.includes('scheduler_attempts_total{outcome="interrupted"} 0'));
  assert.deepEqual(
    lines.filter((line) => line.includes('waiting')),
    [],
  );
});

test('until the service is ready, only the reason is answered', async () => {
  isReady = false;
  try {
    // The last ones have no route, and one of them is not even a valid address.
    for (const path of ['/healthz', '/metrics', '/schedules', '/nothing-here', '/%zz']) {
      const response = await fetch(`${baseUrl}${path}`);

      assert.equal(response.status, 503, path);
      assert.deepEqual(await response.json(), {
        error: { code: 'starting', message: 'The service is still starting' },
      });
    }
  } finally {
    isReady = true;
  }
});

test('a request that needs an unreachable database answers 503', async () => {
  const response = await fetch(`${baseUrl}/schedules`);

  assert.equal(response.status, 503);
  const body = (await response.json()) as { error: { code: string } };
  assert.equal(body.error.code, 'database_unavailable');
});

test('an unknown path answers 404 with a JSON error', async () => {
  const response = await fetch(`${baseUrl}/nothing-here`);

  assert.equal(response.status, 404);
  assert.deepEqual(await response.json(), {
    error: { code: 'not_found', message: 'GET /nothing-here does not exist' },
  });
});

test('a body that is not JSON answers 400 in the same error format', async () => {
  const response = await fetch(`${baseUrl}/nothing-here`, {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: '{ not json',
  });

  assert.equal(response.status, 400);
  const body = (await response.json()) as { error: { code: string; message: string } };
  assert.equal(body.error.code, 'invalid_request');
  assert.notEqual(body.error.message, '');
});

// It can contain a secret in env, and the message of JSON.parse quotes a part of the text.
test('neither the answer to a broken body nor the log repeats any of it', async () => {
  const broken = [
    '{"env":{"TOKEN":private-value}}',
    '{"env":{"TOKEN":"x"private-value}}',
    '{"env":{"TOKEN":"private-value',
    'private-value',
    '{"private-value":1,"__proto__":{"private-value":1}}',
  ];
  for (const path of ['/schedules', '/import', '/nothing-here']) {
    for (const body of broken) {
      logged.length = 0;
      const headers = { 'content-type': 'application/json' };
      const response = await fetch(`${baseUrl}${path}`, { method: 'POST', headers, body });

      assert.equal(response.status, 400, body);
      const answer = await response.text();
      assert.match(answer, /"invalid_request".*not valid JSON/);
      assert.ok(logged.length > 0, 'the request is in the log');
      assert.doesNotMatch(answer + logged.join(''), /priv|vate|value/);
    }
  }
});

test('a path that cannot be decoded answers 400 in the same error format', async () => {
  const response = await fetch(`${baseUrl}/%GG`);

  assert.equal(response.status, 400);
  const body = (await response.json()) as { error: { code: string } };
  assert.equal(body.error.code, 'invalid_request');
});
