import type { ComposeProject, Json } from '../integration/compose-project.ts';
import { rule } from './results.ts';

export interface LedgerLine {
  readonly event: string;
  /** Random, made by the command. All lines of one start have the same. */
  readonly id: string;
  readonly time: number;
  readonly key: string;
  readonly dueTime: string;
  readonly lock: string;
}

interface Ledger {
  readonly name: string;
  readonly scheduleId: string;
  text: string;
  lines: LedgerLine[];
  /** Why the last reading failed. */
  problem: string | undefined;
  /** The number of lines when nothing ran any more after a confirmed pause or deletion. */
  quietFrom: number | undefined;
  /** The number of lines after a success of a key was visible. */
  readonly successes: Map<string, number>;
}

/**
 * The files that only the commands write, read from a container of its own. Each time, everything is
 * judged that can be said without the service. A ledger never loses a line, so one that is gone or
 * shorter than before is an error, never proof that nothing has happened.
 */
export class Ledgers {
  readonly #project: ComposeProject;
  readonly #ledgers = new Map<string, Ledger>();
  /** One read after the other, so that an older one never comes last. */
  #reading: Promise<void> = Promise.resolve();

  constructor(project: ComposeProject) {
    this.#project = project;
  }

  add(scheduleId: string, name: string): void {
    const nothing = { text: '', lines: [], problem: undefined, quietFrom: undefined };
    this.#ledgers.set(scheduleId, { name, scheduleId, ...nothing, successes: new Map() });
  }

  lines(scheduleId: string): readonly LedgerLine[] {
    return this.#find(scheduleId).lines;
  }

  get names(): string[] {
    return [...this.#ledgers.values()].filter(({ text }) => text !== '').map(({ name }) => name);
  }

  /** Call it only after the answer that shows these successes. Then every later start is wrong. */
  async noteSuccesses(entries: readonly { scheduleId: string; dueAt: string }[]): Promise<void> {
    if (entries.length === 0) return;
    await this.read();
    for (const { scheduleId, dueAt } of entries) {
      const { successes, lines } = this.#find(scheduleId);
      successes.set(`${scheduleId}/${dueAt}`, lines.length);
    }
  }

  hasSuccess(scheduleId: string, dueAt: string): boolean {
    return this.#find(scheduleId).successes.has(`${scheduleId}/${dueAt}`);
  }

  /** Call it only after a confirmed pause or deletion, and when nothing of the schedule runs. */
  async noteQuiet(scheduleId: string): Promise<void> {
    await this.read();
    const ledger = this.#find(scheduleId);
    // A deletion after a pause changes nothing: it was quiet since the pause.
    ledger.quietFrom ??= ledger.lines.length;
  }

  /** Call it before the first request to resume. */
  async endQuiet(scheduleId: string): Promise<void> {
    await this.read();
    this.#find(scheduleId).quietFrom = undefined;
  }

  read(): Promise<void> {
    const reading = this.#reading.then(() => this.#readAll());
    this.#reading = reading.catch(() => undefined);
    return reading;
  }

  /** Without a readable file, nothing can be said about commands that have ended. */
  assertReadable(scheduleId: string): void {
    const { text, name, problem } = this.#find(scheduleId);
    if (problem) throw new Error(problem);
    if (text === '') throw new Error(`there is no ledger ${name}, although its command has ended`);
  }

  async #readAll(): Promise<void> {
    const ledgers = [...this.#ledgers.values()];
    const script =
      'for name; do if [ -e "/data/$name" ]; then echo "= $name"; cat "/data/$name" || exit 1; fi; done';
    const names = ledgers.map(({ name }) => name);
    const output = await this.#project.compose(
      ...['exec', '-T', 'observer', 'sh', '-c', script, 'sh', ...names],
    );
    const texts = new Map(
      output
        .split(/^= /m)
        .slice(1)
        .map((part) => {
          const end = part.indexOf('\n');
          return [part.slice(0, end), part.slice(end + 1)];
        }),
    );
    for (const ledger of ledgers) {
      const text = texts.get(ledger.name) ?? '';
      if (!text.startsWith(ledger.text)) {
        ledger.problem = `the ledger ${ledger.name} has lost lines, or cannot be read`;
        continue;
      }
      ledger.problem = undefined;
      ledger.text = text;
      ledger.lines = parseLines(text, ledger.name);
      judge(ledger);
    }
    // Last, because a broken rule that the others show wins.
    const problem = ledgers.find((ledger) => ledger.problem)?.problem;
    if (problem) throw new Error(problem);
  }

  #find(scheduleId: string): Ledger {
    const ledger = this.#ledgers.get(scheduleId);
    if (!ledger) throw new Error(`no ledger for ${scheduleId}`);
    return ledger;
  }
}

function parseLines(text: string, name: string): LedgerLine[] {
  // The last line can still be on its way.
  const complete = text.slice(0, text.lastIndexOf('\n') + 1);
  return complete
    .split('\n')
    .slice(0, -1)
    .map((line) => {
      const [event, id, time, key, dueTime, lock] = line.split(' ');
      if (!event || !id || !time || !key || !dueTime || !lock)
        throw new Error(`a line of the ledger ${name} is incomplete`);
      return { event, id, time: Number(time), key, dueTime, lock };
    });
}

/** Everything that holds at any moment. */
function judge({ name, scheduleId, lines, quietFrom, successes }: Ledger): void {
  for (const [index, line] of lines.entries()) {
    if (line.event !== 'start') continue;
    const { key, dueTime, lock } = line;
    const what = () => `${name}, line ${index + 1}, due ${dueTime}`;
    rule('own key and due time', key === `${scheduleId}/${dueTime}`, what);
    rule('no overlap, also not with a process left behind', lock === 'free', what);
    rule('no start after a visible success', index < (successes.get(key) ?? Infinity), what);
    rule('no start after a confirmed pause or deletion', index < (quietFrom ?? Infinity), what);
  }
}

export function isInProgress(entry: Json): boolean {
  const states = (entry.attempts ?? []).map(({ state }: Json) => state);
  return ['running', 'ended_not_saved', 'outdated'].some((state) => states.includes(state));
}
