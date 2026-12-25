import { randomUUID } from 'node:crypto';
import { isAnswer, type Database, type Queries } from './db/database.ts';
import { nextDueTime, type DueRule } from './due-times.ts';
import type { Trouble } from './crash-loops.ts';
import { TROUBLE } from './interruptions.ts';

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
  readonly trouble: Trouble;
  /** Whether a planned retry comes next. Null if no accepted due time is unfinished. */
  readonly isRetryNext: boolean | null;
}

/** Every schedule needs a user number of its own, and all of them have been given out. */
export class NoUserNumberLeft extends Error {}

const COLUMNS = `id, user_number as "userNumber", name, command, cron,
  interval_seconds as "intervalSeconds", timezone, env,
  working_directory as "workingDirectory", retries, time_limit_seconds as "timeLimitSeconds",
  state, created_at as "createdAt", next_due_at as "undecidedFrom",
  paused_at as "pausedAt", deleted_at as "deletedAt", ${TROUBLE} as trouble,
  (select coalesce(
     (select result = 'failed' from attempts
      where schedule_id = open.schedule_id and due_at = open.due_at and result is not null
      order by number desc limit 1), false)
   from occurrences open where open.schedule_id = schedules.id and open.outcome is null
  ) as "isRetryNext"`;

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
           decided_until, next_due_at)
         values ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $11, $12)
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
    `update schedules set next_due_at = $2, decided_until = greatest(decided_until, $3),
       unfinished_due_at = (
         select due_at from occurrences where schedule_id = $1 and outcome is null
       )
     where id = $1`,
    [schedule.id, upcomingDueTime(schedule, moment), moment],
  );
}

/**
 * For the start of the service: an update of the image can bring other time zone data. They apply to
 * everything that is not decided yet, and what is decided stays. The boundary is a moment, not a
 * day. If a due time that has already run is now a little earlier, it is before the boundary and
 * does not run again. If it is now later, it is after the boundary and is a new due time.
 */
export async function renewNextDueTimes(queries: Queries): Promise<void> {
  const schedules = await queries.query<Schedule & { decidedUntil: Date }>(
    `select ${COLUMNS}, decided_until as "decidedUntil" from schedules
     where cron is not null and timezone <> 'UTC' and state <> 'deleted'`,
  );
  const changed = schedules
    .map(({ decidedUntil, ...schedule }) => {
      const { id, undecidedFrom } = schedule;
      return { id, undecidedFrom, dueAt: nextDueTime(dueRule(schedule), decidedUntil) };
    })
    .filter(({ undecidedFrom, dueAt }) => dueAt.getTime() !== undecidedFrom.getTime());
  if (changed.length === 0) return;
  await queries.query(
    `update schedules set next_due_at = changed.due_at
     from unnest($1::uuid[], $2::timestamptz[]) as changed (id, due_at)
     where schedules.id = changed.id`,
    [changed.map(({ id }) => id), changed.map(({ dueAt }) => dueAt)],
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
