import { execFile } from 'node:child_process';
import { appendFileSync, mkdirSync, writeFileSync } from 'node:fs';
import { appendFile } from 'node:fs/promises';
import { join, resolve } from 'node:path';
import { setTimeout as sleep } from 'node:timers/promises';
import { isDeepStrictEqual, parseArgs, promisify } from 'node:util';
import { ComposeProject, hasEnded, waitUntil, type Json } from '../integration/compose-project.ts';
import { randomNumbers } from '../random-numbers.ts';
import { KINDS, settingsFor, type Kind } from './commands.ts';
import { findDifferences } from './comparison.ts';
import { isInProgress, Ledgers } from './ledgers.ts';
import { cleanUpAfter, Inconclusive, rule, Violation, type Outcome } from './results.ts';
import { judgeChange, judgeHistory, judgeStarts, judgeState } from './rules.ts';

// Disturbs the real service from outside, only through HTTP and Docker, and then checks that every
// promise was kept. The seed repeats the choices, not the exact moments. Run it with:
// npm run chaos -- --seconds 60 --seed 123

const EXIT_CODES: Record<Outcome, number> = { PASS: 0, FAIL: 1, ERROR: 2, INCONCLUSIVE: 3 };

/** Docker waits twice as long after each quick crash. A killed container resets that. */
const CRASHES_IN_A_ROW = 5;
/** Only for a service that never comes back. A slow machine needs a fraction of it. */
const ANSWER_LIMIT_MS = 120_000;
/** The longest wait after interruptions is 25 s, a retry waits 10 s. This leaves room for several. */
const CARRY_ON_LIMIT_MS = 240_000;
const QUIET_LIMIT_MS = 60_000;
const MOST_SCHEDULES = 9;
const FEWEST_ACTIVE = 4;

// Node.js itself would end with 1, and here that means a broken rule.
process.on('uncaughtException', (error) => {
  console.error(error);
  process.exit(process.exitCode || EXIT_CODES.ERROR);
});

const { values } = readOptions();
const [seconds, seed] = [Number(values.seconds), Number(values.seed)];
if (!(seconds > 0 && seconds < Infinity) || !values.seed || !Number.isInteger(seed)) {
  endWithUsage('seconds has to be a number above 0, and seed a whole number');
}

function readOptions() {
  const seed = String(Math.floor(Math.random() * 1e9));
  try {
    return parseArgs({
      options: {
        seconds: { type: 'string', default: '60' },
        seed: { type: 'string', default: seed },
      },
    });
  } catch (error) {
    return endWithUsage(error instanceof Error ? error.message : String(error));
  }
}

function endWithUsage(problem: string): never {
  console.error(`${problem}\nusage: npm run chaos -- --seconds 60 --seed 123`);
  process.exit(EXIT_CODES.ERROR);
}

const folder = resolve(process.env['TEST_EVIDENCE'] ?? 'test-evidence', `chaos-${seed}`);
mkdirSync(folder, { recursive: true });
// Then the project keeps the log of the service and the ledgers there.
process.env['TEST_EVIDENCE'] = folder;
writeFileSync(join(folder, 'timeline.jsonl'), '');

function record(event: string, details: Record<string, unknown> = {}): void {
  const line = JSON.stringify({ at: new Date().toISOString(), event, ...details });
  appendFileSync(join(folder, 'timeline.jsonl'), `${line}\n`);
}

/** Without the variables of schedules, and without their commands. */
function withoutSecrets(body: Json): Json {
  if (body?.schedules) return { schedules: body.schedules.map(withoutSecrets) };
  if (!body || typeof body !== 'object') return body;
  const { env: _env, command: _command, ...shown } = body;
  return shown;
}

interface Target {
  readonly id: string;
  readonly name: string;
  readonly kind: Kind;
  /** As last confirmed. */
  state: 'active' | 'paused' | 'deleted';
}

class Chaos {
  readonly #project: ComposeProject;
  readonly #ledgers: Ledgers;
  readonly #targets: Target[] = [];
  readonly #until: number;
  /** What must have happened, or the run shows too little. */
  readonly #seen = new Set<string>();
  /** No more faults and changes. */
  #isOver = false;
  #isWatching = true;
  #created = 0;
  readonly #lastAnswers = new Map<string, Json>();
  /** By schedule and due time, every occurrence as it was shown last. */
  readonly #shown = new Map<string, Map<string, Json>>();
  readonly unclear: string[] = [];

  constructor(project: ComposeProject) {
    this.#project = project;
    this.#ledgers = new Ledgers(project);
    this.#until = Date.now() + seconds * 1_000;
  }

  get ledgerNames(): string[] {
    return this.#ledgers.names;
  }

  async run(): Promise<void> {
    for (const kind of KINDS) await this.#create(kind);
    const parts = [this.#disturb(), this.#change(), this.#watch()];
    const [disturbing, changing] = parts;
    try {
      // Whichever fails first ends the others.
      await Promise.race([Promise.all([disturbing, changing]), ...parts.map(failure)]);
      this.#isOver = true;
      record('the faults have ended');
      await Promise.race([this.#carryOn(), failure(parts[2])]);
    } finally {
      this.#isOver = true;
      this.#isWatching = false;
      const ends = await Promise.allSettled(parts);
      // A broken rule wins over the error that may have come first, also one that only the ledgers show.
      ends.push(...(await Promise.allSettled([this.#ledgers.read()])));
      for (const end of ends) {
        if (end.status === 'rejected' && end.reason instanceof Violation) throw end.reason;
      }
    }
    await this.#judge();
  }

  get missing(): string[] {
    const needed = ['interruption', 'failed command', 'retry', 'outage', 'pause', 'deletion'];
    return needed.filter((event) => !this.#seen.has(event));
  }

  get counts(): Record<string, number> {
    const lines = this.#targets.flatMap(({ id }) => this.#ledgers.lines(id));
    const starts = lines.filter(({ event }) => event === 'start').length;
    return { schedules: this.#targets.length, starts, notJudged: this.unclear.length };
  }

  // Faults, one after the other. Each kind comes once early on, then they come at random.

  async #disturb(): Promise<void> {
    const random = randomNumbers(seed);
    const pause = async (from: number, to: number) => {
      const length = (from + random() * (to - from)) * 1_000;
      await sleep(Math.max(0, Math.min(length, this.#until - Date.now())));
      return Date.now() < this.#until && !this.#isOver;
    };
    const early = shuffle(['process', 'container', 'outage'] as const, random);
    let crashes = 0;
    while (await pause(early.length > 0 ? 2 : 1, early.length > 0 ? 4 : 7)) {
      let fault = early.shift() ?? pickFault(random());
      if (fault === 'process' && crashes === CRASHES_IN_A_ROW) fault = 'container';
      if (fault === 'process') crashes += 1;
      if (fault === 'container') crashes = 0;
      record('fault', { fault });
      if (fault === 'process') await this.#project.crashService();
      else if (fault === 'container') await this.#project.killService();
      else await this.#stopDatabase(random);
      await this.#waitForService();
      record('the service is ready again');
    }
  }

  async #stopDatabase(random: () => number): Promise<void> {
    const how = random() < 0.5 ? 'kill' : 'stop';
    const length = 1_000 + random() * 5_000;
    const isServiceKilled = random() < 0.5;
    const kill = await this.#project.prepareQuickKill();
    // Both return only when the database has ended. Otherwise the start below could come too early.
    await this.#project.compose(how, 'db');
    await waitUntil('the outage is noticed', async () => {
      return (await this.#project.get('/healthz')).status !== 200;
    });
    this.#seen.add('outage');
    record('the database is away', { how, length: Math.round(length), isServiceKilled });
    await sleep(length / 2);
    if (isServiceKilled) await kill();
    await sleep(length / 2);
    await this.#project.compose('start', 'db');
  }

  async #waitForService(): Promise<void> {
    await this.#until200('GET /healthz', () => this.#project.get('/healthz'));
  }

  /** Repeats a request until it is confirmed. A lost answer and a 503 say nothing about the change. */
  async #until200(what: string, send: () => Promise<{ status: number; body: Json }>) {
    const deadline = Date.now() + ANSWER_LIMIT_MS;
    for (;;) {
      const { status, body } = await send();
      if (status === 200 || status === 201) return body;
      const RULE = 'the service comes back and confirms requests';
      const isUnknown = status === 0 || status === 503;
      rule(RULE, isUnknown && Date.now() < deadline, () => {
        return `${what} answers ${status} ${JSON.stringify(body?.error)}`;
      });
      await sleep(200);
    }
  }

  // Changes, one after the other.

  async #change(): Promise<void> {
    const random = randomNumbers(seed + 1);
    const pick = <T>(list: readonly T[]) => list[Math.floor(random() * list.length)];
    const early = ['pause', 'delete', 'resume'];
    // These two stay as they are, so that failures and retries happen.
    const isFree = ({ kind }: Target, index: number) =>
      index >= KINDS.length || (kind !== 'fails' && kind !== 'signal_once');
    for (;;) {
      await sleep(Math.max(0, Math.min(300 + random() * 2_200, this.#until - Date.now())));
      if (Date.now() >= this.#until || this.#isOver) return;
      const change = early.shift() ?? pick(['create', 'pause', 'resume', 'delete', 'resume']);
      const free = this.#targets.filter(isFree);
      const active = this.#targets.filter(({ state }) => state === 'active');
      const existing = this.#targets.filter(({ state }) => state !== 'deleted');
      if (change === 'create') {
        const kind = pick(KINDS);
        if (kind && existing.length < MOST_SCHEDULES) await this.#create(kind, random() < 0.3);
        continue;
      }
      const target = pick(
        free.filter(({ state }) =>
          change === 'resume'
            ? state === 'paused'
            : change === 'pause'
              ? state === 'active'
              : state !== 'deleted',
        ),
      );
      if (!target) continue;
      if (change === 'resume') await this.#resume(target);
      else if (target.state === 'paused' || active.length > FEWEST_ACTIVE) {
        await this.#end(target, change === 'pause' ? 'paused' : 'deleted');
      }
    }
  }

  async #create(kind: Kind, isRepeated = true): Promise<void> {
    this.#created += 1;
    const name = `chaos-${this.#created}`;
    const content = JSON.stringify(settingsFor(kind, name));
    const headers = { 'Idempotency-Key': `${seed}-${name}` };
    const send = () =>
      this.#until200('POST /schedules', async () => {
        const { status, text } = await this.#project.send('POST', '/schedules', content, headers);
        const body = status === 0 ? undefined : JSON.parse(text);
        record('answer', { request: `POST /schedules ${name}`, status, ...answered(body) });
        return { status, body };
      });
    const { id } = await send();
    this.#targets.push({ id, name, kind, state: 'active' });
    this.#ledgers.add(id, name);
    if (!isRepeated) return;
    const { id: again } = await send();
    rule('the same request key gives one schedule', again === id, () => `${name}: ${id}, ${again}`);
  }

  async #request(method: string, path: string): Promise<Json> {
    return this.#until200(`${method} ${path}`, async () => {
      const { status, body } = await this.#project.request(method, path);
      record('answer', { request: `${method} ${path}`, status, ...answered(body) });
      return { status, body };
    });
  }

  async #resume(target: Target): Promise<void> {
    await this.#ledgers.endQuiet(target.id);
    const answer = await this.#request('POST', `/schedules/${target.id}/resume`);
    target.state = 'active';
    judgeState(target, answer);
  }

  /** A pause or a deletion. What was already running may still write to its ledger. */
  async #end(target: Target, state: 'paused' | 'deleted'): Promise<void> {
    const path = `/schedules/${target.id}`;
    const answer = await (state === 'paused'
      ? this.#request('POST', `${path}/pause`)
      : this.#request('DELETE', path));
    target.state = state;
    judgeState(target, answer);
    // Not the pauses at the end, when nothing disturbs them.
    if (!this.#isOver) this.#seen.add(state === 'paused' ? 'pause' : 'deletion');
    const deadline = Date.now() + QUIET_LIMIT_MS;
    while (Date.now() < deadline) {
      const { status, body } = await this.#project.get(`${path}/history?limit=5`);
      if (status === 200 && !body.entries.some(isInProgress)) {
        await this.#ledgers.noteQuiet(target.id);
        record('nothing of it runs any more', { schedule: target.name, state });
        return;
      }
      await sleep(100);
    }
    this.unclear.push(
      `${target.name} still runs ${QUIET_LIMIT_MS / 1_000} s after it was ${state}`,
    );
  }

  // What the answers show meanwhile.

  async #watch(): Promise<void> {
    while (this.#isWatching) {
      const successes = [];
      for (const { id, name } of [...this.#targets]) {
        const { status, body } = await this.#project.get(`/schedules/${id}/history?limit=5`);
        if (status !== 200) continue;
        if (!isDeepStrictEqual(this.#lastAnswers.get(id), body)) {
          this.#lastAnswers.set(id, body);
          record('history', { schedule: name, body });
        }
        this.#noteShown(id, name, body.entries);
        const running = body.entries
          .flatMap(({ attempts }: Json) => attempts ?? [])
          .filter(({ state }: Json) => state === 'running');
        rule('one attempt at a time', running.length <= 1, () => `${name}: two are running`);
        for (const { dueAt, state } of body.entries) {
          if (state === 'succeeded' && !this.#ledgers.hasSuccess(id, dueAt)) {
            successes.push({ scheduleId: id, dueAt });
          }
        }
      }
      await this.#ledgers.noteSuccesses(successes);
      await sleep(50);
    }
  }

  /** Whatever was shown before and is among these entries must still fit. */
  #noteShown(scheduleId: string, name: string, entries: readonly Json[]): void {
    const shown = this.#shown.get(scheduleId) ?? new Map<string, Json>();
    this.#shown.set(scheduleId, shown);
    for (const entry of entries.filter(isOccurrence)) {
      const earlier = shown.get(entry.dueAt);
      shown.set(entry.dueAt, entry);
      if (earlier) judgeChange(name, earlier, entry);
    }
  }

  // The end.

  /** Without faults, every active schedule completes two more due times. */
  async #carryOn(): Promise<void> {
    const deadline = Date.now() + CARRY_ON_LIMIT_MS;
    const active = this.#targets.filter(({ state }) => state === 'active');
    if (active.length === 0) this.unclear.push('no schedule was active at the end');
    await Promise.all(
      active.map(async ({ id, name }) => {
        const read = async () => (await this.#project.history(id)).filter(isOccurrence);
        const from: string = (await read())[0]?.dueAt ?? '';
        for (;;) {
          const entries = await read();
          if (entries.filter((entry) => entry.dueAt > from && hasEnded(entry)).length >= 2) return;
          rule('an active schedule carries on', Date.now() < deadline, () => {
            const { state, waiting } = entries[0] ?? {};
            return `${name} after ${CARRY_ON_LIMIT_MS / 1_000} s: ${state}, ${JSON.stringify(waiting)}`;
          });
          await sleep(300);
        }
      }),
    );
    record('every active schedule has completed two more due times');
    for (const target of active) await this.#end(target, 'paused');
  }

  async #judge(): Promise<void> {
    const problems: unknown[] = [];
    const keep = keepUnlessViolation(problems);
    await this.#compare().catch(keep);
    // Judges the ledgers once more, after everything that has happened.
    await this.#ledgers.read().catch(keep);
    for (const target of this.#targets) await this.#judgeTarget(target).catch(keep);
    // Only now, because a rule that is broken elsewhere wins over evidence that is missing.
    if (problems.length > 0) throw problems[0];
  }

  async #judgeTarget(target: Target): Promise<void> {
    const { id, name } = target;
    const entries = await this.#project.history(id, 7);
    const now = Date.parse(await this.#project.sql('select now()'));
    for (const [dueAt, earlier] of this.#shown.get(id) ?? []) {
      const entry = entries.find((one) => isOccurrence(one) && one.dueAt === dueAt);
      judgeChange(name, earlier, entry);
    }
    const path = `/schedules/${id}`;
    const schedule = await this.#request('GET', path);
    judgeState(target, schedule);
    const { awaiting } = await this.#request('GET', `${path}/history?limit=1`);
    const lines = this.#ledgers.lines(id);
    const notes = { unclear: this.unclear, seen: this.#seen };
    const judged = { name, schedule, entries, awaiting, lines, now, ...notes };
    judgeHistory(judged);
    if (entries.some((entry) => entry.attempts?.some(hasEnded))) this.#ledgers.assertReadable(id);
    judgeStarts(judged);
  }

  /** Nothing changes any more, but the last count or result can still be on its way. */
  async #compare(): Promise<void> {
    for (let attempt = 1; ; attempt += 1) {
      const shown = await Promise.all(
        this.#targets.map(async ({ id }) => ({
          schedule: (await this.#project.get(`/schedules/${id}`)).body,
          entries: await this.#project.history(id, 7),
        })),
      );
      const differences = await findDifferences(this.#project, shown);
      if (differences.length === 0) return;
      record('the service and the database differ', { attempt, differences });
      const RULE = 'the service shows what is saved';
      rule(RULE, attempt < 10, () => differences.slice(0, 5).join('; '));
      await sleep(1_000);
    }
  }
}

const isOccurrence = ({ type }: Json): boolean => type === 'occurrence';
const answered = (body: Json) => ({ body: withoutSecrets(body) });

const keepUnlessViolation = (problems: unknown[]) => (error: unknown) => {
  if (error instanceof Violation) throw error;
  problems.push(error);
};

/** One in ten is an outage of the database, the others are kills of the service. */
function pickFault(chance: number): 'process' | 'container' | 'outage' {
  if (chance < 0.1) return 'outage';
  return chance < 0.55 ? 'process' : 'container';
}

/** Never resolved, only rejected. */
async function failure(work: Promise<void> | undefined): Promise<never> {
  await work;
  return new Promise(() => undefined);
}

function shuffle<T>(list: readonly T[], random: () => number): T[] {
  return list
    .map((item) => ({ item, position: random() }))
    .sort((one, other) => one.position - other.position)
    .map(({ item }) => item);
}

async function readVersions(): Promise<Record<string, string>> {
  const run = async (command: string, ...args: string[]) =>
    (await promisify(execFile)(command, args).catch(() => ({ stdout: 'unknown' }))).stdout.trim();
  const [commit, docker, compose] = await Promise.all([
    run('git', 'rev-parse', 'HEAD'),
    run('docker', 'version', '--format', '{{.Server.Version}}'),
    run('docker', 'compose', 'version', '--short'),
  ]);
  return { node: process.version, platform: process.platform, commit, docker, compose };
}

type Result = { outcome: Outcome; reason: string; counts: object };

async function main(): Promise<Result> {
  const project = await ComposeProject.create('test/integration/compose.observer.yaml');
  let chaos: Chaos | undefined;
  let result: Result;
  try {
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
    chaos = new Chaos(project);
    await chaos.run();
    const reasons = [...chaos.missing.map((event) => `no ${event} occurred`), ...chaos.unclear];
    if (reasons.length > 0) throw new Inconclusive(reasons.join(', '));
    result = { outcome: 'PASS', reason: 'every rule held', counts: chaos.counts };
  } catch (error) {
    const reason = error instanceof Error ? error.message : String(error);
    record('ended early', { reason });
    const outcome =
      error instanceof Violation
        ? 'FAIL'
        : error instanceof Inconclusive
          ? 'INCONCLUSIVE'
          : 'ERROR';
    result = { outcome, reason, counts: chaos?.counts ?? {} };
  }
  return cleanUpAfter(result, () => project.remove(chaos?.ledgerNames));
}

console.log(`chaos mode: ${seconds} s, seed ${seed}`);
const versions = await readVersions();
const { outcome, reason, counts } = await main().catch((error: unknown) => {
  // For example, Docker does not answer at all.
  return { outcome: 'ERROR' as const, reason: String(error), counts: {} };
});
// Before anything is written, because that can fail.
process.exitCode = EXIT_CODES[outcome];
const result = { outcome, reason, seed, seconds, ...counts, versions };
writeFileSync(join(folder, 'result.json'), `${JSON.stringify(result, null, 2)}\n`);
console.log(`${outcome}: ${reason}`);
console.log(`seed ${seed}, ${JSON.stringify(counts)}, evidence in ${folder}`);
if (outcome === 'INCONCLUSIVE') {
  console.log(`::warning title=Chaos mode::inconclusive with seed ${seed}: ${reason}`);
}
const summary = process.env['GITHUB_STEP_SUMMARY'];
if (summary) {
  await appendFile(
    summary,
    `### Chaos mode\n\n${outcome}, seed ${seed}, ${seconds} s: ${reason}\n`,
  );
}
