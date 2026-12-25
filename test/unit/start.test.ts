import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { createServer, type AddressInfo } from 'node:net';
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

async function findFreePort(): Promise<number> {
  const server = createServer().listen(0, '127.0.0.1');
  await once(server, 'listening');
  const { port } = server.address() as AddressInfo;
  server.close();
  await once(server, 'close');
  return port;
}

test('the service listens on the configured port', { timeout: 20_000 }, async () => {
  const port = await findFreePort();
  const { child, output } = startService({ PORT: String(port) });
  try {
    while (!output().includes('listening')) {
      assert.equal(child.exitCode, null, `the service ended: ${output()}`);
      await Promise.race([once(child.stdout, 'data'), once(child, 'exit')]);
    }
    const response = await fetch(`http://127.0.0.1:${port}/healthz`);
    assert.equal(response.status, 200);
  } finally {
    child.kill('SIGKILL');
  }
});

for (const port of ['abc', '-1', '65536', '80.5', '']) {
  test(`PORT="${port}" stops the start with a clear message`, { timeout: 20_000 }, async () => {
    const { child, output } = startService({ PORT: port });
    const [exitCode] = (await once(child, 'close')) as [number | null];

    assert.equal(exitCode, 1);
    assert.match(output(), /PORT must be a whole number from 0 to 65535/);
  });
}
