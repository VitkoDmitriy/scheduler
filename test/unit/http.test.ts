import assert from 'node:assert/strict';
import { after, before, test } from 'node:test';
import { pino } from 'pino';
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
let isDatabaseReachable = true;
const log = pino({ enabled: false });
const ownership = new Ownership('postgres://nobody@127.0.0.1:1/none', log, () => undefined);
const nowhere = new Database(
  'postgres://nobody@127.0.0.1:1/none',
  { assertCertain: () => undefined },
  log,
);
const runs = new RunStore(nowhere);
const app = createApp({
  schedules: new ScheduleStore(nowhere),
  requestKeys: new RequestKeys(nowhere),
  history: new HistoryStore(nowhere),
  engine: new Engine(runs, { places: 8, processLimit: 512, ownership, log }),
  findStartObstacle: () =>
    isReady ? undefined : { code: 'starting', message: 'The service is still starting' },
  isOwnershipCertain: () => isCertain,
  isDatabaseReachable: () => Promise.resolve(isDatabaseReachable),
});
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

test('until the service is ready, only the reason is answered', async () => {
  isReady = false;
  try {
    for (const path of ['/healthz', '/schedules']) {
      const response = await fetch(`${baseUrl}${path}`);

      assert.equal(response.status, 503);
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

test('a path that cannot be decoded answers 400 in the same error format', async () => {
  const response = await fetch(`${baseUrl}/%GG`);

  assert.equal(response.status, 400);
  const body = (await response.json()) as { error: { code: string } };
  assert.equal(body.error.code, 'invalid_request');
});
