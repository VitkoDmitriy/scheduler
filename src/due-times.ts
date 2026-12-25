import { readCron, type CronRule } from './cron.ts';

/** Counts from the creation, so nothing ever moves the rhythm. */
export interface IntervalRule {
  readonly start: Date;
  readonly intervalSeconds: number;
}

/** Says when a schedule is due. */
export type DueRule = IntervalRule | CronRule;

/** Without the moment `after`, but with the moment `upTo`. */
export interface TimeRange {
  readonly after: Date;
  readonly upTo: Date;
}

/** A count that takes longer than this is not worth waiting for. */
const COUNT_AT_ONCE_MS = 5;

/** The first due time after the moment. A due time at the moment itself does not count. */
export function nextDueTime(rule: DueRule, after: Date): Date {
  if (!('cron' in rule)) return dueTime(rule, passed(rule, after) + 1);
  const next = readCron(rule).nextRun(after);
  if (!next) throw new Error(`"${rule.cron}" has no due time after ${after.toISOString()}`);
  return next;
}

/** The last due time up to and including the moment, or undefined if none has passed. */
export function latestDueTime(rule: DueRule, upTo: Date): Date | undefined {
  if ('cron' in rule) {
    // Searches before the moment, so 1 ms later includes it. match() would answer something else.
    return readCron(rule).previousRuns(1, new Date(upTo.getTime() + 1))[0];
  }
  const count = passed(rule, upTo);
  return count === 0 ? undefined : dueTime(rule, count);
}

/** How many due times lie in the range. Null if counting them takes too long to wait for it. */
export function countDueTimes(rule: DueRule, range: TimeRange): number | null {
  const counting = new DueTimeCount(rule, range);
  counting.continue(COUNT_AT_ONCE_MS);
  return counting.isComplete ? counting.count : null;
}

/** Counts in pieces, so that it holds up nothing else. A cron expression has to be walked through. */
export class DueTimeCount {
  readonly #rule: DueRule;
  readonly #upTo: Date;
  #countedUpTo: Date;
  #count = 0;
  #isComplete = false;

  constructor(rule: DueRule, { after, upTo }: TimeRange) {
    this.#rule = rule;
    this.#countedUpTo = after;
    this.#upTo = upTo;
  }

  /** Only right once it is complete. */
  get count(): number {
    return this.#count;
  }

  get isComplete(): boolean {
    return this.#isComplete;
  }

  continue(forMs: number): void {
    const rule = this.#rule;
    if (!('cron' in rule)) {
      this.#count = Math.max(0, passed(rule, this.#upTo) - passed(rule, this.#countedUpTo));
      this.#isComplete = true;
      return;
    }
    const cron = readCron(rule);
    const startedAt = performance.now();
    while (performance.now() - startedAt < forMs) {
      const next = cron.nextRun(this.#countedUpTo);
      if (!next || next > this.#upTo) {
        this.#isComplete = true;
        return;
      }
      this.#count += 1;
      this.#countedUpTo = next;
    }
  }
}

function dueTime(rule: IntervalRule, number: number): Date {
  return new Date(rule.start.getTime() + number * rule.intervalSeconds * 1000);
}

function passed(rule: IntervalRule, moment: Date): number {
  const elapsed = moment.getTime() - rule.start.getTime();
  return Math.max(0, Math.floor(elapsed / (rule.intervalSeconds * 1000)));
}
