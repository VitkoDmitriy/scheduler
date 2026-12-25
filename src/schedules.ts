import { randomUUID } from 'node:crypto';
import { isAnswer, type Database, type Queries } from './db/database.ts';
import { nextDueTime, type DueRule } from './due-times.ts';

/** What a caller decides about a schedule. */
export interface ScheduleSettings {
  readonly name: string | null;
  readonly command: string;
  /** Either this or the interval is null. */
  readonly cron: string | null;
  readonly intervalSeconds: number | null;
  /** Only has a meaning for cron. */
  readonly timezone: string;
  readonly env: Readonly<Record<string, string>>;
  readonly workingDirectory: string | null;
  readonly retries: number;
  readonly timeLimitSeconds: number;
}

export type ScheduleState = 'active' | 'paused' | 'deleted';

export interface Schedule extends ScheduleSettings {
  readonly id: string;
  /** The operating system user of all its commands. No other schedule ever has it. */
  readonly userNumber: number;
  readonly state: ScheduleState;
  readonly createdAt: Date;
  /** The first due time that is neither accepted nor skipped. In the past, it is still awaiting. */
  readonly undecidedFrom: Date;
  /** Null if it is not paused. */
  readonly pausedAt: Date | null;
  /** Null if it is not deleted. */
  readonly deletedAt: Date | null;
}

/** Every schedule needs a user number of its own, and all of them have been given out. */
export class NoUserNumberLeft extends Error {}

const COLUMNS = `id, user_number as "userNumber", name, command, cron,
  interval_seconds as "intervalSeconds", timezone, env,
  working_directory as "workingDirectory", retries, time_limit_seconds as "timeLimitSeconds",
  state, created_at as "createdAt", next_due_at as "undecidedFrom",
  paused_at as "pausedAt", deleted_at as "deletedAt"`;

const SEQUENCE_EXHAUSTED = '2200H';

type RuleSettings = Pick<Schedule, 'createdAt' | 'cron' | 'intervalSeconds' | 'timezone'>;

export function dueRule(schedule: RuleSettings): DueRule {
  const { createdAt, cron, intervalSeconds, timezone } = schedule;
  if (cron !== null) return { cron, timezone };
  if (intervalSeconds !== null) return { start: createdAt, intervalSeconds };
  throw new Error('a schedule needs an interval or a cron expression');
}

/** The next due time from now on. If the clock went back, it still never names a decided one. */
export function upcomingDueTime(
  schedule: RuleSettings & Pick<Schedule, 'undecidedFrom'>,
  now: Date,
): Date {
  const next = nextDueTime(dueRule(schedule), now);
  return next < schedule.undecidedFrom ? schedule.undecidedFrom : next;
}

export class ScheduleStore {
  readonly #database: Database;

  constructor(database: Database) {
    this.#database = database;
  }

  async create(settings: ScheduleSettings): Promise<Schedule> {
    const createdAt = new Date();
    const firstDueTime = nextDueTime(dueRule({ ...settings, createdAt }), createdAt);
    try {
      const [schedule] = await this.#database.query<Schedule>(
        `insert into schedules (id, name, command, cron, interval_seconds, timezone, env,
           working_directory, retries, time_limit_seconds, created_at,
           next_due_at)
         values ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12)
         returning ${COLUMNS}`,
        [
          randomUUID(),
          settings.name,
          settings.command,
          settings.cron,
          settings.intervalSeconds,
          settings.timezone,
          settings.env,
          settings.workingDirectory,
          settings.retries,
          settings.timeLimitSeconds,
          createdAt,
          firstDueTime,
        ],
      );
      if (!schedule) throw new Error('the database returned no schedule');
      return schedule;
    } catch (error) {
      if (isAnswer(error) && error.code === SEQUENCE_EXHAUSTED) {
        throw new NoUserNumberLeft('No user number is left for another schedule', { cause: error });
      }
      throw error;
    }
  }

  find(id: string): Promise<Schedule | undefined> {
    return readSchedule(this.#database, id);
  }

  /** All schedules that are not deleted, in the order of their creation. */
  list(): Promise<Schedule[]> {
    return this.#database.query<Schedule>(
      `select ${COLUMNS} from schedules where state <> 'deleted' order by created_at, id`,
    );
  }
}

/**
 * The first query of every decision about a schedule and of every result. Its answer has to arrive
 * before anything else is sent: then nothing that an earlier transaction does can still follow
 * (ADR 0004).
 */
export async function lockSchedule(queries: Queries, id: string): Promise<Schedule | undefined> {
  const [schedule] = await queries.query<Schedule>(
    `select ${COLUMNS} from schedules where id = $1 for update`,
    [id],
  );
  return schedule;
}

export async function readSchedule(queries: Queries, id: string): Promise<Schedule | undefined> {
  const [schedule] = await queries.query<Schedule>(
    `select ${COLUMNS} from schedules where id = $1`,
    [id],
  );
  return schedule;
}

/**
 * Every due time up to this one is accepted or skipped. Also saves which occurrence is unfinished
 * now, because the due times that follow have to name it, whenever its end is saved.
 */
export async function saveDecidedUpTo(
  queries: Queries,
  schedule: Schedule,
  moment: Date,
): Promise<void> {
  await queries.query(
    `update schedules set next_due_at = $2, unfinished_due_at = (
       select due_at from occurrences where schedule_id = $1 and outcome is null
     ) where id = $1`,
    [schedule.id, upcomingDueTime(schedule, moment)],
  );
}

export async function saveState(
  queries: Queries,
  id: string,
  { state, pausedAt, deletedAt }: Pick<Schedule, 'state' | 'pausedAt' | 'deletedAt'>,
): Promise<Schedule | undefined> {
  const [schedule] = await queries.query<Schedule>(
    `update schedules set state = $2, paused_at = $3, deleted_at = $4 where id = $1 returning ${COLUMNS}`,
    [id, state, pausedAt, deletedAt],
  );
  return schedule;
}
