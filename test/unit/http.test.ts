import assert from 'node:assert/strict';
import { after, before, test } from 'node:test';
import { createApp } from '../../src/http/app.ts';

const app = createApp();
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
