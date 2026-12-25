import { execFile, execFileSync } from 'node:child_process';
import { randomBytes } from 'node:crypto';
import { once } from 'node:events';
import { createServer, type AddressInfo } from 'node:net';
import { setTimeout as sleep } from 'node:timers/promises';
import { promisify } from 'node:util';

const run = promisify(execFile);
const REMOVE = ['down', '--volumes', '--remove-orphans', '--rmi', 'local', '--timeout', '1'];

export interface Answer {
  status: number;
  // The tests assert the content, so the compiler does not have to know it.
  body: any;
}

/** The real service in containers of its own, with its own name, port and volumes. */
export class ComposeProject {
  readonly name = `scheduler-test-${randomBytes(4).toString('hex')}`;
  readonly #port: number;
  readonly #files: string[];

  private constructor(port: number, extraFiles: string[]) {
    this.#port = port;
    this.#files = ['compose.yaml', ...extraFiles].flatMap((file) => ['--file', file]);
    // An interrupted test run cleans up too.
    for (const signal of ['SIGINT', 'SIGTERM'] as const) {
      process.once(signal, () => {
        execFileSync('docker', this.#arguments(REMOVE), { env: this.#env(), stdio: 'ignore' });
        process.exit(1);
      });
    }
  }

  static async create(...extraFiles: string[]): Promise<ComposeProject> {
    const server = createServer().listen(0, '127.0.0.1');
    await once(server, 'listening');
    const { port } = server.address() as AddressInfo;
    server.close();
    await once(server, 'close');
    return new ComposeProject(port, extraFiles);
  }

  async compose(...args: string[]): Promise<string> {
    const { stdout } = await run('docker', this.#arguments(args), { env: this.#env() });
    return stdout;
  }

  async remove(): Promise<void> {
    await this.compose(...REMOVE);
  }

  get(path: string): Promise<Answer> {
    return this.request('GET', path);
  }

  post(path: string, body: unknown): Promise<Answer> {
    return this.request('POST', path, body);
  }

  /** Status and body of an answer. Status 0 means that nobody answered. */
  async request(method: string, path: string, body?: unknown): Promise<Answer> {
    try {
      const response = await fetch(`http://127.0.0.1:${this.#port}${path}`, {
        method,
        signal: AbortSignal.timeout(15_000),
        ...(body !== undefined && {
          headers: { 'content-type': 'application/json' },
          body: JSON.stringify(body),
        }),
      });
      return { status: response.status, body: (await response.json()) as Answer['body'] };
    } catch {
      return { status: 0, body: undefined };
    }
  }

  async waitForHealth(expected: number): Promise<void> {
    await waitUntil(`GET /healthz answers ${expected}`, async () => {
      return (await this.get('/healthz')).status === expected;
    });
  }

  async sql(statement: string): Promise<string> {
    const psql = ['psql', '--username=scheduler', '--no-align', '--tuples-only', '--quiet'];
    return (await this.compose('exec', '-T', 'db', ...psql, `--command=${statement}`)).trim();
  }

  /** Kills the process of the service from the inside, so that Docker takes it for a crash. */
  async crashService(): Promise<void> {
    const kill = 'kill -9 $(cat /proc/1/task/1/children)';
    // The container ends under this command, so its own result says nothing.
    await this.compose('exec', '-T', 'scheduler', 'sh', '-c', kill).catch(() => undefined);
  }

  /** Changes whenever the process of the service is started again. */
  serviceStart(): Promise<string> {
    return this.#inspectService('{{.State.StartedAt}}');
  }

  async waitForServiceEnd(): Promise<number> {
    await waitUntil('the service ends', async () => {
      return (await this.#inspectService('{{.State.Status}}')) === 'exited';
    });
    return Number(await this.#inspectService('{{.State.ExitCode}}'));
  }

  async #inspectService(format: string): Promise<string> {
    const id = (await this.compose('ps', '--all', '--quiet', 'scheduler')).trim();
    return (await run('docker', ['inspect', '--format', format, id])).stdout.trim();
  }

  #arguments(args: string[]): string[] {
    return ['compose', '--project-name', this.name, ...this.#files, ...args];
  }

  #env(): NodeJS.ProcessEnv {
    return { ...process.env, SCHEDULER_PORT: String(this.#port) };
  }
}

export async function waitUntil(
  what: string,
  isTrue: () => Promise<boolean>,
  limitMs = 60_000,
): Promise<void> {
  const deadline = Date.now() + limitMs;
  while (!(await isTrue())) {
    if (Date.now() > deadline) throw new Error(`gave up after ${limitMs} ms: ${what}`);
    await sleep(100);
  }
}
