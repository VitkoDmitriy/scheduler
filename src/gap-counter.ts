import { setTimeout as sleep } from 'node:timers/promises';
import type { FastifyBaseLogger } from 'fastify';
import type { Counters } from './counters.ts';
import { DatabaseUnavailable, type Database } from './db/database.ts';
import type { Ownership } from './db/ownership.ts';
import { DueTimeCount } from './due-times.ts';
import { dueRule, readSchedule } from './schedules.ts';

/** Then everything else gets as much time as the count had. */
const PIECE_MS = 10;
const LOOK_EVERY_MS = 500;

interface UncountedRange {
  readonly scheduleId: string;
  readonly first: Date;
  readonly last: Date;
}

/**
 * Counts the due times of long gaps after they were saved, so that no start waits for a count. Only
 * a complete number is saved. After a restart, a count that was not finished begins again.
 */
export class GapCounter {
  readonly #database: Database;
  readonly #ownership: Pick<Ownership, 'whenCertain'>;
  readonly #counters: Counters;
  readonly #log: FastifyBaseLogger;
  /** Not tried again before the next start, so that they hold up nobody. Their number is unknown. */
  readonly #uncountable: UncountedRange[] = [];

  constructor(
    database: Database,
    ownership: Pick<Ownership, 'whenCertain'>,
    counters: Counters,
    log: FastifyBaseLogger,
  ) {
    this.#database = database;
    this.#ownership = ownership;
    this.#counters = counters;
    this.#log = log;
  }

  /** Never ends. */
  async run(): Promise<never> {
    for (;;) {
      await this.#ownership.whenCertain();
      try {
        const range = await this.#findUncounted();
        if (range) {
          await this.#countOrLeaveOut(range);
          continue;
        }
      } catch (error) {
        this.#log.warn({ err: error }, 'cannot count skipped due times yet');
      }
      await sleep(LOOK_EVERY_MS);
    }
  }

  async #findUncounted(): Promise<UncountedRange | undefined> {
    const [range] = await this.#database.query<UncountedRange>(
      `select schedule_id as "scheduleId", first_due_at as first, last_due_at as last
       from skipped_ranges where due_times is null and (schedule_id, last_due_at) not in (
         select * from unnest($1::uuid[], $2::timestamptz[])
       )
       order by schedule_id, last_due_at limit 1`,
      [
        this.#uncountable.map(({ scheduleId }) => scheduleId),
        this.#uncountable.map(({ last }) => last),
      ],
    );
    return range;
  }

  async #countOrLeaveOut(range: UncountedRange): Promise<void> {
    try {
      await this.#count(range);
    } catch (error) {
      if (error instanceof DatabaseUnavailable) throw error;
      this.#uncountable.push(range);
      this.#log.warn({ err: error, ...range }, 'skipped due times cannot be counted');
    }
  }

  async #count({ scheduleId, first, last }: UncountedRange): Promise<void> {
    const schedule = await readSchedule(this.#database, scheduleId);
    if (!schedule) throw new Error(`there is no schedule ${scheduleId}`);
    const range = { after: new Date(first.getTime() - 1), upTo: last };
    const counting = new DueTimeCount(dueRule(schedule), range);
    while (!counting.isComplete) {
      await this.#ownership.whenCertain();
      counting.continue(PIECE_MS);
      await sleep(PIECE_MS);
    }
    // Possible if the time zone data have changed since the gap was saved.
    if (counting.count === 0) throw new Error('there is no due time in this gap any more');
    await this.#database.transaction((queries) =>
      queries.query(
        'update skipped_ranges set due_times = $3 where schedule_id = $1 and last_due_at = $2',
        [scheduleId, last, counting.count],
      ),
    );
    this.#counters.skippedDueTimes += counting.count;
  }
}
