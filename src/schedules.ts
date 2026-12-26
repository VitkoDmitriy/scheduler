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

/**
 * How many schedules get their next due time in one transaction at the start. With a quarter of a
 * processor, 29,999 took about 6 s to calculate (docs/evidence/q14-many-schedules), so 100 take
 * about 20 ms, and with a tenth 50 ms. The limit of a transaction is 5 s.
 */
const PAGE_SIZE = 100;

const SEQUENCE_EXHAUSTED = '2200H';
const NO_NUMBER_LEFT = 'No user number is left for so many schedules';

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

  find(id: string): Promise<Schedule | undefined> {
    return readSchedule(this.#database, id);
  }

  /** All schedules that are not deleted, in the order of their creation. */
  list(): Promise<Schedule[]> {
    return this.#database.query<Schedule>(
      `select ${COLUMNS} from schedules where state <> 'deleted' order by user_number`,
    );
  }
}

/**
 * Creates all of them or none, in this order. One statement, so that also the largest import fits
 * into the time of a transaction.
 */
export async function createSchedules(
  queries: Queries,
  settings: readonly ScheduleSettings[],
  state: 'active' | 'paused',
): Promise<Schedule[]> {
  if (settings.length === 0) return [];
  // A number is used up even if the transaction fails, so a request that cannot succeed takes none.
  const [numbers] = await queries.query<{ left: number }>(
    `select (seqmax - last_value + case when is_called then 0 else 1 end)::float8 as left
     from schedule_user_numbers, pg_sequence
     where seqrelid = 'schedule_user_numbers'::regclass`,
  );
  if (!numbers || numbers.left < settings.length) throw new NoUserNumberLeft(NO_NUMBER_LEFT);
  const createdAt = new Date();
  const rows = settings.map((one, position) => ({
    ...one,
    id: randomUUID(),
    position,
    firstDueAt: nextDueTime(dueRule({ ...one, createdAt }), createdAt),
  }));
  try {
    const created = await queries.query<Schedule>(
      `insert into schedules (id, name, command, cron, interval_seconds, timezone, env,
         working_directory, retries, time_limit_seconds, state, created_at, decided_until,
         paused_at, next_due_at)
       select id, name, command, cron, "intervalSeconds", timezone, env, "workingDirectory", retries,
         "timeLimitSeconds", $2, $3, $3, $4, "firstDueAt"
       from json_to_recordset($1) as given (position integer, id uuid, name text, command text,
         cron text, "intervalSeconds" integer, timezone text, env jsonb, "workingDirectory" text,
         retries integer, "timeLimitSeconds" integer, "firstDueAt" timestamptz)
       order by position
       returning ${COLUMNS}`,
      [JSON.stringify(rows), state, createdAt, state === 'paused' ? createdAt : null],
    );
    return created.sort((one, other) => one.userNumber - other.userNumber);
  } catch (error) {
    if (isAnswer(error) && error.code === SEQUENCE_EXHAUSTED) {
      throw new NoUserNumberLeft(NO_NUMBER_LEFT, { cause: error });
    }
    throw error;
  }
}

/**
 * The first query of every decision about a schedule and of every result. Only the row of the
 * ownership is locked before, for share. The answer has to arrive before anything else is sent: then
 * nothing that an earlier transaction does can still follow (ADR 0004).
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
 *
 * Only for the page that follows this ID, or the first one. Returns the last ID of the page, or null
 * if there was nothing left. Everything is calculated from rows that are locked already.
 */
export async function renewNextDueTimes(
  queries: Queries,
  after: string | null,
): Promise<string | null> {
  const schedules = await queries.query<{
    id: string;
    cron: string;
    timezone: string;
    undecidedFrom: Date;
    decidedUntil: Date;
  }>(
    `select id, cron, timezone, next_due_at as "undecidedFrom", decided_until as "decidedUntil"
     from schedules
     where cron is not null and timezone <> 'UTC' and state <> 'deleted'
       and ($1::uuid is null or id > $1)
     order by id limit $2 for update`,
    [after, PAGE_SIZE],
  );
  const changed = schedules
    .map(({ id, cron, timezone, undecidedFrom, decidedUntil }) => {
      return { id, undecidedFrom, dueAt: nextDueTime({ cron, timezone }, decidedUntil) };
    })
    .filter(({ undecidedFrom, dueAt }) => dueAt.getTime() !== undecidedFrom.getTime());
  if (changed.length > 0) {
    await queries.query(
      `update schedules set next_due_at = changed.due_at
       from unnest($1::uuid[], $2::timestamptz[]) as changed (id, due_at)
       where schedules.id = changed.id`,
      [changed.map(({ id }) => id), changed.map(({ dueAt }) => dueAt)],
    );
  }
  return schedules.at(-1)?.id ?? null;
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
