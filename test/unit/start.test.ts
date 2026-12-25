import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { test } from 'node:test';

function startService(env: Record<string, string>) {
  const child = spawn(process.execPath, ['src/main.ts'], {
    env: { PATH: process.env['PATH'] ?? '', ...env },
    stdio: ['ignore', 'pipe', 'pipe'],
  });
  let output = '';
  child.stdout.on('data', (chunk: Buffer) => (output += chunk.toString()));
  child.stderr.on('data', (chunk: Buffer) => (output += chunk.toString()));
  return { child, output: () => output };
}

/** Waits until the service has ended by itself. A service that goes on running fails the test. */
async function waitForEnd({
  child,
  output,
}: ReturnType<typeof startService>): Promise<number | null> {
  const deadline = AbortSignal.timeout(5_000);
  try {
    const [exitCode] = (await once(child, 'close', { signal: deadline })) as [number | null];
    return exitCode;
  } catch (error) {
    throw new Error(`the service did not end: ${output()}`, { cause: error });
  } finally {
    child.kill('SIGKILL');
  }
}

const UNREACHABLE = 'postgres://nobody:secret-word@127.0.0.1:1/none';

test('outside of its container the service refuses to start and says why', async () => {
  const service = startService({ DATABASE_URL: UNREACHABLE });

  assert.equal(await waitForEnd(service), 1);
  assert.match(service.output(), /The service cannot start: .*container/);
  // On Linux it is not its system that is wrong, but its place: the parent here is this test.
  const reason =
    process.platform === 'linux'
      ? "it has to be started directly by Docker's init, inside its container"
      : 'it only runs in its Linux container';
  assert.ok(service.output().includes(`The service cannot start: ${reason}`), service.output());
});

for (const port of ['abc', '-1', '65536', '80.5', '']) {
  test(`PORT="${port}" stops the start with a clear message`, async () => {
    const service = startService({ PORT: port, DATABASE_URL: UNREACHABLE });

    assert.equal(await waitForEnd(service), 1);
    assert.match(service.output(), /PORT must be a whole number from 0 to 65535/);
  });
}

for (const host of ['', ' ']) {
  test(`HOST="${host}" stops the start instead of listening everywhere`, async () => {
    const service = startService({ HOST: host, PORT: '0', DATABASE_URL: UNREACHABLE });

    assert.equal(await waitForEnd(service), 1);
    assert.match(service.output(), /HOST must not be blank/);
  });
}

for (const url of [
  undefined,
  '',
  'secret-word',
  'http://user:secret-word@db/scheduler',
  'postgres://bad%FF:secret-word@db/scheduler',
]) {
  test(`DATABASE_URL=${url} stops the start without showing the value`, async () => {
    const service = startService(url === undefined ? {} : { DATABASE_URL: url });

    assert.equal(await waitForEnd(service), 1);
    assert.match(service.output(), /DATABASE_URL must be set to a valid postgres:\/\/ address/);
    assert.doesNotMatch(service.output(), /secret-word/);
  });
}
