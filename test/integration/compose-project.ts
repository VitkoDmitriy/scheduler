import assert from 'node:assert/strict';
import { execFile, execFileSync, spawn } from 'node:child_process';
import { randomBytes } from 'node:crypto';
import { once } from 'node:events';
import { mkdir, writeFile } from 'node:fs/promises';
import http from 'node:http';
import { createServer, type AddressInfo } from 'node:net';
import { join } from 'node:path';
import { createInterface } from 'node:readline';
import { text } from 'node:stream/consumers';
import { setTimeout as sleep } from 'node:timers/promises';
import { promisify } from 'node:util';

const run = promisify(execFile);
const SIGNALS = ['SIGINT', 'SIGTERM'] as const;
/** As Docker writes it in its events. */
const SIGTERM = '15';
/** The service logs every request, and some tests send thousands. Node.js would stop at 1 MB. */
const MAX_OUTPUT_BYTES = 100 * 1024 * 1024;
const PSQL = ['psql', '--username=scheduler', '--no-align', '--tuples-only', '--quiet'];
const REMOVE = ['down', '--volumes', '--remove-orphans', '--rmi', 'local', '--timeout', '1'];

// The tests assert the content of an answer, so the compiler does not have to know its shape.
export type Json = any;

export interface Answer {
  status: number;
  body: Json;
}

/** The real service in containers of its own, with its own name, port and volumes. */
export class ComposeProject {
  readonly name = `scheduler-test-${randomBytes(4).toString('hex')}`;
  readonly port: number;
  readonly #files: string[];

  private constructor(port: number, extraFiles: string[]) {
    this.port = port;
    this.#files = ['compose.yaml', ...extraFiles].flatMap((file) => ['--file', file]);
    for (const signal of SIGNALS) process.on(signal, this.#removeAndExit);
  }

  /** An interrupted test run cleans up too. */
  readonly #removeAndExit = (): void => {
    execFileSync('docker', this.#arguments(REMOVE), { env: this.#env(), stdio: 'ignore' });
    process.exit(1);
  };

  static async create(...extraFiles: string[]): Promise<ComposeProject> {
    const server = createServer().listen(0, '127.0.0.1');
    await once(server, 'listening');
    const { port } = server.address() as AddressInfo;
    server.close();
    await once(server, 'close');
    return new ComposeProject(port, extraFiles);
  }

  async compose(...args: string[]): Promise<string> {
    const options = { env: this.#env(), maxBuffer: MAX_OUTPUT_BYTES };
    const { stdout } = await run('docker', this.#arguments(args), options);
    return stdout;
  }

  /**
   * Starts a second container of the service on the same database and volume. Returns when it
   * listens: before, it refuses to start if it finds another process, such as a `docker exec`.
   */
  async startSecondService(): Promise<string> {
    const name = `${this.name}-second`;
    await this.compose('run', '--detach', '--no-deps', '--name', name, 'scheduler');
    await waitUntil('the second service listens', async () => {
      return (await this.docker('logs', name)).stdout.includes('Server listening');
    });
    return name;
  }

  async docker(...args: string[]): Promise<{ stdout: string; stderr: string }> {
    return run('docker', args);
  }

  /** `ledgers`: those to keep if evidence is wanted. What commands print is never kept. */
  async remove(ledgers: string[] = []): Promise<void> {
    await this.#keepEvidence(ledgers);
    await this.compose(...REMOVE);
    for (const signal of SIGNALS) process.off(signal, this.#removeAndExit);
  }

  /** The build keeps the log of the service and ledgers in the folder TEST_EVIDENCE. */
  async #keepEvidence(ledgers: string[]): Promise<void> {
    const folder = process.env['TEST_EVIDENCE'];
    if (!folder) return;
    const keep = async (name: string, args: string[]) => {
      try {
        await writeFile(join(folder, `${this.name}.${name}.log`), await this.compose(...args));
      } catch (error) {
        console.error(`no evidence "${name}" of ${this.name}: ${error}`);
      }
    };
    await mkdir(folder, { recursive: true });
    await keep('service', ['logs', '--no-color', '--timestamps', 'scheduler']);
    for (const ledger of ledgers) {
      await keep(ledger, ['exec', '-T', 'observer', 'cat', `/data/${ledger}`]);
    }
  }

  get(path: string): Promise<Answer> {
    return this.request('GET', path);
  }

  post(path: string, body: unknown): Promise<Answer> {
    return this.request('POST', path, body);
  }

  /** Status 0 stands for no usable answer, for example because the service was killed meanwhile. */
  async request(method: string, path: string, body?: unknown): Promise<Answer> {
    const content = body === undefined ? undefined : JSON.stringify(body);
    const { status, text } = await this.send(method, path, content);
    return { status, body: status === 0 ? undefined : JSON.parse(text) };
  }

  /** With exactly these bytes and headers. A header with several values is sent several times. */
  async send(
    method: string,
    path: string,
    content?: string,
    headers: http.OutgoingHttpHeaders = {},
    port = this.port,
  ): Promise<{ status: number; headers: http.IncomingHttpHeaders; text: string }> {
    try {
      // Not fetch: on macOS it ends the whole test if a new connection is reset at once.
      const request = http.request({
        host: '127.0.0.1',
        port,
        method,
        path,
        agent: false,
        signal: AbortSignal.timeout(15_000),
        headers: {
          ...(content !== undefined && { 'content-type': 'application/json' }),
          ...headers,
        },
      });
      // Without a listener, an error after the answer would end the test.
      request.on('error', () => undefined);
      request.end(content);
      const [response] = (await once(request, 'response')) as [http.IncomingMessage];
      const answer = { headers: response.headers, text: await text(response) };
      return { status: response.statusCode ?? 0, ...answer };
    } catch {
      return { status: 0, headers: {}, text: '' };
    }
  }

  /** All entries of the history, newest first, read in pages. */
  async history(scheduleId: string, pageSize = 100): Promise<Json[]> {
    const entries = [];
    let cursor: string | null = null;
    do {
      const query: string = cursor === null ? '' : `&cursor=${encodeURIComponent(cursor)}`;
      const path = `/schedules/${scheduleId}/history?limit=${pageSize}${query}`;
      const { status, body } = await this.get(path);
      if (status !== 200) throw new Error(`${path} answered ${status} ${JSON.stringify(body)}`);
      entries.push(...body.entries);
      cursor = body.nextCursor;
    } while (cursor !== null);
    return entries;
  }

  /** Creates a schedule and fails if that is refused. */
  async createSchedule(
    settings: Record<string, unknown>,
  ): Promise<{ id: string; createdAt: string }> {
    const { status, body } = await this.post('/schedules', settings);
    if (status !== 201) throw new Error(`creating answered ${status} ${JSON.stringify(body)}`);
    return body;
  }

  /**
   * The lines that a command has written, read from a container of its own. A file that is missing
   * or cannot be read is an error, never proof that nothing has happened.
   */
  async readLedger(file: string): Promise<string[][]> {
    const content = await this.compose('exec', '-T', 'observer', 'cat', `/data/${file}`);
    return content
      .split('\n')
      .filter((line) => line !== '')
      .map((line) => line.split(' '));
  }

  /** How many whole ms were between the first two notes of the uptime. */
  async readUptimeBetween(file: string): Promise<number> {
    const [[from] = [], [to] = []] = await this.readLedger(file);
    return Math.round((Number(to) - Number(from)) * 1_000);
  }

  /**
   * Creates an empty file in /data. A command that waits for it is certainly still running until
   * then, however slow the machine is. The service has to be healthy: it refuses to start next to
   * another process.
   */
  async giveSign(file: string): Promise<void> {
    await this.compose('exec', '-T', 'scheduler', 'touch', `/data/${file}`);
  }

  /** The same, prepared: the returned function needs no further command of Docker. */
  prepareSign(file: string): Promise<() => void> {
    return this.#prepare('scheduler', ['touch', `/data/${file}`]);
  }

  /** A statement of `sql`, prepared in the same way. Its result is not returned. */
  prepareSql(statement: string): Promise<() => void> {
    return this.#prepare('db', [...PSQL, `--command=${statement}`]);
  }

  async #prepare(service: string, command: string[]): Promise<() => void> {
    const wait = 'echo ready; read -r go && exec "$@" > /dev/null';
    const helper = spawn(
      'docker',
      this.#arguments(['exec', '-T', service, '/bin/sh', '-c', wait, 'sh', ...command]),
      { env: this.#env(), stdio: ['pipe', 'pipe', 'inherit'] },
    );
    await once(helper.stdout, 'data');
    return () => helper.stdin.end('go\n');
  }

  async waitForHealth(expected: number): Promise<void> {
    await waitUntil(`GET /healthz answers ${expected}`, async () => {
      return (await this.get('/healthz')).status === expected;
    });
  }

  async sql(statement: string): Promise<string> {
    return (await this.compose('exec', '-T', 'db', ...PSQL, `--command=${statement}`)).trim();
  }

  /** Runs the statements in a transaction that stays open until the returned function ends it. */
  async holdTransaction(statements: string): Promise<() => Promise<void>> {
    const ended = assert.rejects(this.sql(`begin; ${statements}; select pg_sleep(60)`));
    const isHeld = `from pg_stat_activity where state = 'active' and wait_event = 'PgSleep'
      and query like '%pg_sleep(60)'`;
    await waitUntil('the transaction is held', async () => {
      return (await this.sql(`select count(*) ${isHeld}`)) === '1';
    });
    return async () => {
      await this.sql(`select pg_terminate_backend(pid) ${isHeld}`);
      await ended;
    };
  }

  /** Kills the process of the service from the inside, so that Docker takes it for a crash. */
  async crashService(): Promise<void> {
    const before = await this.serviceStart();
    const kill = 'kill -9 $(cat /proc/1/task/1/children)';
    // The container ends under this command, so its own result says nothing.
    await this.compose('exec', '-T', 'scheduler', 'sh', '-c', kill).catch(() => undefined);
    await this.#waitForNewStart(before);
  }

  /** Kills the whole container of the service and starts it again. */
  async killService(whileItIsDown?: () => Promise<void>): Promise<void> {
    const before = await this.serviceStart();
    try {
      await this.kill();
      await whileItIsDown?.();
    } catch (error) {
      // The next test needs the service, but this failure is the one that counts. Compose does not
      // start what is still about to die, so it is told again until the service is ready.
      await waitUntil('the service is there again', async () => {
        await this.compose('start', 'scheduler');
        const isNew = (await this.serviceStart()) !== before;
        return isNew && (await this.get('/healthz')).status === 200;
      }).catch(() => undefined);
      throw error;
    }
    await this.compose('start', 'scheduler');
    await this.#waitForNewStart(before);
  }

  /** Returns a function that kills the container at once and starts it as quickly as possible. */
  async prepareQuickKill(): Promise<() => Promise<void>> {
    const [before, containers] = await Promise.all([
      this.serviceStart(),
      this.compose('ps', '--quiet', 'scheduler'),
    ]);
    const id = containers.trim();
    return async () => {
      await run('docker', ['restart', '--signal', 'SIGKILL', id]);
      assert.notEqual(await this.serviceStart(), before, 'the service was not killed');
    };
  }

  /** A kill that did not happen must never look like a service that has survived one. */
  async #waitForNewStart(before: string): Promise<void> {
    await waitUntil(
      'the service was killed and started again',
      async () => (await this.serviceStart()) !== before,
      20_000,
    );
  }

  /** Starts the service as compose.yaml alone describes it, and waits until it ends. */
  async startWithoutExtras(): Promise<{ exitCode: number; output: string }> {
    const args = ['compose', '--project-name', this.name, '--file', 'compose.yaml'];
    const options = { env: this.#env(), timeout: 30_000 };
    try {
      const command = [...args, 'run', '--rm', '--no-deps', 'scheduler'];
      const { stdout, stderr } = await run('docker', command, options);
      return { exitCode: 0, output: stdout + stderr };
    } catch (error) {
      const { code, stdout, stderr } = error as { code: number; stdout: string; stderr: string };
      return { exitCode: code, output: stdout + stderr };
    }
  }

  /** Starts the image of the service alone, with other Docker options, and waits until it ends. */
  async runImage(
    options: string[],
    command: string[],
  ): Promise<{ exitCode: number; output: string }> {
    const image = `${this.name}-scheduler`;
    const database = '--env=DATABASE_URL=postgres://nobody@127.0.0.1:1/none';
    const args = ['run', '--rm', '--network=none', database, ...options, image, ...command];
    try {
      const { stdout, stderr } = await run('docker', args, { timeout: 30_000 });
      return { exitCode: 0, output: stdout + stderr };
    } catch (error) {
      const { code, stdout, stderr } = error as { code: number; stdout: string; stderr: string };
      return { exitCode: code, output: stdout + stderr };
    }
  }

  /** Changes whenever the process of the service is started again. */
  serviceStart(): Promise<string> {
    return this.#inspectService('{{.State.StartedAt}}');
  }

  async waitForServiceEnd(): Promise<number> {
    await this.#waitForStop();
    return Number(await this.#inspectService('{{.State.ExitCode}}'));
  }

  /** Kills the container and leaves it down. Compose would not start what still seems to run. */
  async kill(): Promise<void> {
    await this.compose('kill', '--signal', 'SIGKILL', 'scheduler');
    await this.#waitForStop();
  }

  #waitForStop(): Promise<void> {
    return waitUntil('the service ends', async () => {
      return (await this.#inspectService('{{.State.Status}}')) === 'exited';
    });
  }

  /** Changes how many processes the running container of the service may have. */
  async limitProcesses(limit: number): Promise<void> {
    const id = (await this.compose('ps', '--quiet', 'scheduler')).trim();
    await run('docker', ['update', '--pids-limit', String(limit), id]);
  }

  /**
   * Starts a helper that sees the processes of the service, but is outside of its container. Returns
   * as soon as the helper has written its first line. It is removed when it ends.
   */
  async startBeside(options: string[], command: string[]): Promise<{ stop: () => void }> {
    const service = (await this.compose('ps', '--quiet', 'scheduler')).trim();
    const beside = [`--pid=container:${service}`, '--network=none', ...options];
    const image = `${this.name}-scheduler`;
    const helper = spawn('docker', ['run', '--rm', '--init', ...beside, image, ...command], {
      stdio: ['ignore', 'pipe', 'inherit'],
    });
    const ended = once(helper, 'exit').then(() => {
      throw new Error('the helper has ended before it was ready');
    });
    await Promise.race([once(helper.stdout, 'data'), ended]);
    ended.catch(() => undefined);
    helper.stdout.resume();
    return { stop: () => helper.kill() };
  }

  /** What a container has printed until now. Reading it again needs no further command of Docker. */
  followLog(service: string): { read: () => string; stop: () => void } {
    const args = this.#arguments(['logs', '--follow', '--no-color', '--no-log-prefix', service]);
    const logs = spawn('docker', args, { env: this.#env(), stdio: ['ignore', 'pipe', 'inherit'] });
    let text = '';
    logs.stdout.setEncoding('utf8').on('data', (part: string) => {
      text += part;
    });
    return { read: () => text, stop: () => logs.kill() };
  }

  /**
   * To be called before the service is stopped. The returned function says how many milliseconds
   * have passed from the signal to the end of the container, and its exit code, as Docker has noted
   * them. What Compose does before and afterwards is not in it, and can take any time on a busy
   * machine.
   */
  async watchStop(): Promise<() => Promise<{ tookMs: number; exitCode: number }>> {
    const container = await this.#inspectService('{{.Id}}');
    const events = spawn(
      'docker',
      [
        'events',
        // What happens before Docker listens is told afterwards.
        `--since=${await this.serviceStart()}`,
        `--filter=container=${container}`,
        '--filter=event=kill',
        '--filter=event=die',
        '--format={{.Actor.ID}} {{.TimeNano}} {{.Action}} {{index .Actor.Attributes "signal"}}{{index .Actor.Attributes "exitCode"}}',
      ],
      { stdio: ['ignore', 'pipe', 'inherit'] },
    );
    const watch = async () => {
      let signalledAt: number | undefined;
      for await (const line of createInterface(events.stdout)) {
        const [id, time, action, detail] = line.split(' ');
        assert.equal(id, container, 'inconclusive: Docker has told something of another container');
        if (action === 'kill') {
          // A later one is the SIGKILL of Compose, and the exit code tells that too.
          if (signalledAt !== undefined) continue;
          assert.equal(detail, SIGTERM, 'the first signal');
          signalledAt = Number(time);
        } else {
          assert.ok(signalledAt !== undefined, 'inconclusive: Docker has told no signal');
          assert.ok(detail, 'inconclusive: Docker has told no exit code');
          const tookMs = (Number(time) - signalledAt) / 1_000_000;
          return { tookMs, exitCode: Number(detail) };
        }
      }
      return undefined;
    };
    const watched = watch().finally(() => events.kill());
    watched.catch(() => undefined);
    return async () => {
      // Docker tells it at once, and Compose has waited for the end already.
      const end = await Promise.race([watched, sleep(10_000, undefined, { ref: false })]);
      events.kill();
      assert.ok(end, 'inconclusive: Docker has told no end of the service');
      return end;
    };
  }

  async #inspectService(format: string): Promise<string> {
    // By its name, because a second service belongs to the same Compose service.
    const { stdout } = await this.docker('inspect', '--format', format, `${this.name}-scheduler-1`);
    return stdout.trim();
  }

  #arguments(args: string[]): string[] {
    return ['compose', '--project-name', this.name, ...this.#files, ...args];
  }

  #env(): NodeJS.ProcessEnv {
    return { ...process.env, SCHEDULER_PORT: String(this.port) };
  }
}

/** Between two notes of the uptime, which has steps of 10 ms, and rounded by the service. */
export const UPTIME_ERROR_MS = 11;

/** For a command: notes a time that no correction of the clock changes. */
export function noteUptime(file: string): string {
  return `cut -d ' ' -f 1 /proc/uptime >> /data/${file}`;
}

/** Whether nothing follows for this occurrence any more. */
export function hasEnded(entry: Json): boolean {
  return ['succeeded', 'failed', 'not_started', 'unknown'].includes(entry?.state);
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
