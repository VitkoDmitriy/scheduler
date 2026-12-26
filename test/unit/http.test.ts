import assert from 'node:assert/strict';
import { connect } from 'node:net';
import { text } from 'node:stream/consumers';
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

/** Everything that comes back on one connection, until the service closes it. */
const exchange = (lines: string[]): Promise<string> => {
  const socket = connect(Number(new URL(baseUrl).port), '127.0.0.1');
  socket.write(lines.join('\r\n'));
  return text(socket);
};
/** With exactly these header lines. `fetch` always sets a Host of its own. */
const sendLines = async (lines: string[], target = 'GET /healthz', body = '') => {
  const answer = await exchange([`${target} HTTP/1.1`, 'Connection: close', ...lines, '', body]);
  const [, status] = /^HTTP\/1\.1 (\d+) /.exec(answer) ?? [];
  const content = answer.slice(answer.indexOf('\r\n\r\n') + 4);
  return { status: Number(status), content };
};
const assertRefused = async (
  expected: [status: number, code: string],
  ...request: Parameters<typeof sendLines>
) => {
  const { status, content } = await sendLines(...request);
  const { error } = JSON.parse(content) as { error?: { code: string; message: string } };
  assert.deepEqual([status, error?.code], expected, request.flat().join(' | '));
  return error?.message ?? '';
};
const FOREIGN_HOST: [number, string] = [403, 'host_not_allowed'];
const FOREIGN_ORIGIN: [number, string] = [403, 'origin_not_allowed'];
const INVALID: [number, string] = [400, 'invalid_request'];

test('an address of the service is accepted as Host, with every port and without one', async () => {
  const names = ['127.0.0.1', 'localhost', 'LOCALHOST', '[::1]', 'host.docker.internal'];
  const others = ['scheduler', 'Scheduler', '172.18.0.3', '[fd00::1:2]', '[FE80::1]'];
  for (const name of [...names, ...others]) {
    for (const port of [`:${new URL(baseUrl).port}`, '', ':80', ':1']) {
      const { status } = await sendLines([`Host: ${name}${port}`]);
      assert.equal(status, 200, name + port);
    }
  }
});

test('every other name as Host answers 403, and the message does not repeat it', async () => {
  const similar = ['localhost', '127.0.0.1', 'scheduler', 'host.docker.internal'].flatMap(
    (name) => [`${name}.example.com`, `example.${name}`, `x${name}`, `${name}x`],
  );
  // The last label of a name is never a number, so these are no names but addresses that are wrong.
  const names = similar.filter((name) => !/\d$/.test(name));
  for (const host of [
    'example.com',
    'example.com:3000',
    'localhost.',
    'docker.internal',
    ...names,
  ]) {
    const message = await assertRefused(FOREIGN_HOST, [`Host: ${host}`]);
    assert.match(message, /localhost/);
    assert.doesNotMatch(message, /example/);
  }
});

test('a Host that is missing or cannot be read answers 400', async () => {
  const unreadable = [
    ...['', ':3000', 'user@localhost', 'user:secret@localhost', 'localhost/path', 'localhost?a'],
    ...['localhost#a', 'local host', 'localhost, example.com', 'http://localhost', '%6cocalhost'],
    ...['localhost:', 'localhost:x', 'localhost:-1', 'localhost:65536', 'localhost:80:80'],
    ...['127.0.0.256', '127.1', '2130706433', '0x7f.0.0.1', '127.0.0.1.', 'x127.0.0.1'],
    ...['::1', '[::1', '[::g]', '[127.0.0.1]', '[localhost]', '[::1]x', '[fe80::1%eth0]'],
  ];
  for (const host of unreadable) await assertRefused(INVALID, [`Host: ${host}`]);
  await assertRefused(INVALID, ['Host: localhost', 'Host: localhost']);
  await assertRefused(INVALID, ['Host: localhost', 'Host: example.com']);
  // Node.js refuses this one itself, and answers without a body.
  assert.equal((await sendLines([])).status, 400);
  // But not with the older version, where a Host is not required.
  const answer = await exchange(['GET /healthz HTTP/1.0', '', '']);
  assert.match(answer, /^HTTP\/1\.1 400 .*"code":"invalid_request"/s);
});

test('only Host counts, not what a proxy says about it', async () => {
  for (const name of ['X-Forwarded-Host: ', 'X-Host: ', 'Forwarded: host=']) {
    await assertRefused(FOREIGN_HOST, ['Host: example.com', `${name}localhost`]);
    const { status } = await sendLines(['Host: localhost', `${name}example.com`]);
    assert.equal(status, 200, name);
  }
});

test('an Origin has to be the origin of the request itself', async () => {
  const same = [
    ['localhost:3000', 'http://localhost:3000'],
    ['LOCALHOST:3000', 'http://localhost:3000'],
    ['localhost', 'http://localhost:80'],
    ['localhost:80', 'http://localhost'],
    ['127.0.0.1:3000', 'http://127.0.0.1:3000'],
    ['[::1]:3000', 'http://[::1]:3000'],
    ['[0:0:0:0:0:0:0:1]', 'http://[::1]'],
  ];
  for (const [host, origin] of same) {
    const { status } = await sendLines([`Host: ${host}`, `Origin: ${origin}`]);
    assert.equal(status, 200, `${host} ${origin}`);
  }
  const others = [
    ...[
      'null',
      'http://example.com',
      'http://example.com:3000',
      'http://localhost.example.com:3000',
    ],
    ...[
      'https://localhost:3000',
      'http://localhost',
      'http://localhost:3001',
      'http://localhost:30001',
    ],
    ...['http://127.0.0.1:3000', 'http://[::1]:3000', 'http://xlocalhost:3000'],
    ...['chrome-extension://abcdefghijklmnop'],
  ];
  for (const origin of others) {
    const lines = ['Host: localhost:3000', `Origin: ${origin}`];
    assert.doesNotMatch(await assertRefused(FOREIGN_ORIGIN, lines), /example/);
  }
  await assertRefused(FOREIGN_ORIGIN, ['Host: localhost:443', 'Origin: https://localhost']);
  await assertRefused(FOREIGN_HOST, ['Host: example.com', 'Origin: http://example.com']);
});

test('an Origin that cannot be read, or is more than one origin, answers 400', async () => {
  const unreadable = [
    ...['', 'localhost:3000', '//localhost:3000', 'http:localhost:3000', 'http://'],
    ...['http://localhost:3000/', 'http://localhost:3000/path', 'http://localhost:3000?a'],
    ...['http://user@localhost:3000', 'http://localhost:x', 'http://localhost:65536'],
    ...['http://localhost:3000 http://localhost:3000', 'http://localhost:3000, null'],
  ];
  for (const origin of unreadable) {
    await assertRefused(INVALID, ['Host: localhost:3000', `Origin: ${origin}`]);
  }
  const twice = Array(2).fill('Origin: http://localhost:3000');
  await assertRefused(INVALID, ['Host: localhost:3000', ...twice]);
});

test('a foreign request is refused before anything else, whatever it asks for', async () => {
  const targets = [
    ...['GET /healthz', 'HEAD /healthz', 'GET /metrics', 'GET /schedules', 'POST /schedules'],
    ...[
      'POST /import',
      'DELETE /schedules/1',
      'POST /schedules/1/pause',
      'POST /schedules/1/resume',
    ],
    ...['GET /nothing-here', 'PUT /nothing-here', 'PROPFIND /healthz', 'OPTIONS *', 'GET /%GG'],
  ];
  const foreign: [[number, string], string[]][] = [
    [FOREIGN_HOST, ['Host: example.com']],
    [FOREIGN_ORIGIN, ['Host: localhost', 'Origin: http://example.com']],
  ];
  const refuseAll = async () => {
    for (const target of targets) {
      for (const [expected, lines] of foreign) {
        if (target.startsWith('HEAD')) {
          assert.equal((await sendLines(lines, target)).status, 403);
        } else {
          await assertRefused(expected, lines, target);
        }
      }
    }
  };
  await refuseAll();
  for (const [expected, lines] of foreign) {
    const json = [...lines, 'Content-Type: application/json'];
    await assertRefused(expected, [...json, 'Content-Length: 10'], 'POST /schedules', '{ not json');
    // The rest of the body never comes, so this only ends if nobody waits for it.
    await assertRefused(expected, [...json, 'Content-Length: 99'], 'POST /schedules', '{');
  }
  isReady = false;
  try {
    await refuseAll();
  } finally {
    isReady = true;
  }
  isStopping = true;
  try {
    await refuseAll();
  } finally {
    isStopping = false;
  }
});

// Browsers reuse a connection, and after DNS rebinding the first request can have been a good one.
test('a foreign request is also refused on a connection that was used before', async () => {
  const foreign = [
    [['Host: example.com'], 'host_not_allowed'],
    [['Host: localhost', 'Origin: http://example.com'], 'origin_not_allowed'],
  ] as const;
  for (const [lines, code] of foreign) {
    const good = ['GET /healthz HTTP/1.1', 'Host: localhost', ''];
    const last = ['GET /healthz HTTP/1.1', 'Connection: close', ...lines, '', ''];
    const answers = await exchange([...good, ...last]);
    const statuses = [...answers.matchAll(/HTTP\/1\.1 (\d+) /g)].map(([, status]) => status);
    assert.deepEqual(statuses, ['200', '403'], lines.join(' | '));
    assert.match(answers, new RegExp(`"code":"${code}"`));
  }
});
