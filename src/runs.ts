import type { Database, Queries } from './db/database.ts';
import { countDueTimes, latestDueTime, nextDueTime } from './due-times.ts';
import { dueRule, lockSchedule, type Schedule } from './schedules.ts';

/** How a command ended. */
export interface CommandEnd {
  readonly endedAt: Date;
  readonly durationMs: number;
  readonly exitCode: number | null;
  readonly signal: string | null;
}

/** A command that may be started now, because its attempt is saved. */
export interface Launch {
  readonly schedule: Schedule;
  readonly dueAt: Date;
}

export type Result = 'succeeded' | 'failed';

export interface Attempt {
  readonly number: number;
  readonly startedAt: Date;
  readonly result: Result | null;
  /** Null until the result is saved. */
  readonly end: CommandEnd | null;
}

export type HistoryEntry =
  | {
      readonly type: 'occurrence';
      readonly dueAt: Date;
      readonly acceptedAt: Date;
      readonly outcome: Result | null;
      readonly attempts: Attempt[];
    }
  | {
      readonly type: 'skipped';
      readonly firstDueAt: Date;
      readonly lastDueAt: Date;
      readonly dueTimes: number;
      readonly acceptedDueAt: Date;
    };

/** Accepted due times, their attempts and skipped due times, as they are saved. */
export class RunStore {
  readonly #database: Database;

  constructor(database: Database) {
    this.#database = database;
  }

  /** Active schedules with a due time to accept or an accepted one that has not ended. */
  async findWork(now: Date): Promise<string[]> {
    const rows = await this.#database.query<{ id: string }>(
      `select id from schedules
       where state = 'active' and (next_due_at <= $1 or exists (
         select from occurrences where schedule_id = id and outcome is null
       ))
       order by next_due_at`,
      [now],
    );
    return rows.map(({ id }) => id);
  }

  /**
   * Accepts the latest due time if the schedule is free, and saves an attempt for what it owes.
   * The command may be started if a launch is returned, and only then. The caller chooses the ID of
   * the attempt: if the answer to an earlier decision was lost, the same ID finds its attempt again.
   */
  decide(scheduleId: string, attemptId: string, now: Date): Promise<Launch | undefined> {
    return this.#database.transaction(async (queries) => {
      const schedule = await lockSchedule(queries, scheduleId);
      if (schedule?.state !== 'active') return undefined;

      const dueAt =
        (await findOpenOccurrence(queries, scheduleId)) ??
        (await acceptLatest(queries, schedule, now));
      if (!dueAt) return undefined;

      return (await saveStart(queries, { scheduleId, dueAt, attemptId, now }))
        ? { schedule, dueAt }
        : undefined;
    });
  }

  /** Changes nothing if the attempt already has a result, so it can be repeated until it works. */
  saveResult(scheduleId: string, attemptId: string, end: CommandEnd): Promise<void> {
    return this.#database.transaction(async (queries) => {
      await lockSchedule(queries, scheduleId);
      const result: Result = end.exitCode === 0 ? 'succeeded' : 'failed';
      const [saved] = await queries.query<{ dueAt: Date }>(
        `update attempts
         set result = $2, ended_at = $3, duration_ms = $4, exit_code = $5, signal = $6
         where id = $1 and result is null
         returning due_at as "dueAt"`,
        [attemptId, result, end.endedAt, end.durationMs, end.exitCode, end.signal],
      );
      if (!saved) return;
      await queries.query(
        'update occurrences set outcome = $3 where schedule_id = $1 and due_at = $2',
        [scheduleId, saved.dueAt, result],
      );
    });
  }

  /**
   * Newest first by due time, at most `limit` entries, all older than `before`. Accepted and skipped
   * due times never overlap, and new entries are always newer than all others.
   */
  async history(scheduleId: string, limit: number, before: Date | null): Promise<HistoryEntry[]> {
    const rows = await this.#database.query<HistoryRow>(
      `select entry.*, coalesce(attempts.list, '[]') as attempts
       from (
         (select due_at as position, 'occurrence' as type, accepted_at as "acceptedAt", outcome,
            null::timestamptz as "firstDueAt", null::float8 as "dueTimes",
            null::timestamptz as "acceptedDueAt"
          from occurrences
          where schedule_id = $1 and ($3::timestamptz is null or due_at < $3)
          order by due_at desc limit $2)
         union all
         (select last_due_at, 'skipped', null, null, first_due_at, due_times::float8, accepted_due_at
          from skipped_ranges
          where schedule_id = $1 and ($3::timestamptz is null or last_due_at < $3)
          order by last_due_at desc limit $2)
       ) entry
       left join lateral (
         select json_agg(json_build_object(
             'number', number, 'startedAt', started_at, 'result', result, 'endedAt', ended_at,
             'durationMs', duration_ms, 'exitCode', exit_code, 'signal', signal
           ) order by number) as list
         from attempts
         where entry.type = 'occurrence' and schedule_id = $1 and due_at = entry.position
       ) attempts on true
       order by position desc
       limit $2`,
      [scheduleId, limit, before],
    );
    return rows.map(toEntry);
  }
}

async function findOpenOccurrence(queries: Queries, scheduleId: string): Promise<Date | undefined> {
  const [open] = await queries.query<{ dueAt: Date }>(
    'select due_at as "dueAt" from occurrences where schedule_id = $1 and outcome is null',
    [scheduleId],
  );
  return open?.dueAt;
}

/** The latest due time that has passed is accepted, and everything before it is skipped. */
async function acceptLatest(
  queries: Queries,
  schedule: Schedule,
  now: Date,
): Promise<Date | undefined> {
  const rule = dueRule(schedule);
  const first = schedule.undecidedFrom;
  const latest = latestDueTime(rule, now);
  if (!latest || latest < first) return undefined;

  await queries.query(
    'insert into occurrences (schedule_id, due_at, accepted_at) values ($1, $2, $3)',
    [schedule.id, latest, now],
  );
  if (first < latest) {
    const lastSkipped = latestDueTime(rule, new Date(latest.getTime() - 1));
    await queries.query(
      `insert into skipped_ranges
         (schedule_id, first_due_at, last_due_at, due_times, accepted_due_at)
       values ($1, $2, $3, $4, $5)`,
      [
        schedule.id,
        first,
        lastSkipped,
        countDueTimes(rule, { after: first, upTo: latest }),
        latest,
      ],
    );
  }
  await queries.query('update schedules set next_due_at = $2 where id = $1', [
    schedule.id,
    nextDueTime(rule, latest),
  ]);
  return latest;
}

/** Returns false if another attempt of this occurrence has no result, so nothing may be started. */
async function saveStart(
  queries: Queries,
  start: { scheduleId: string; dueAt: Date; attemptId: string; now: Date },
): Promise<boolean> {
  const { scheduleId, dueAt, attemptId, now } = start;
  const attempts = await queries.query<{ id: string; result: Result | null }>(
    'select id, result from attempts where schedule_id = $1 and due_at = $2',
    [scheduleId, dueAt],
  );
  const unfinished = attempts.find(({ result }) => result === null);
  if (unfinished && unfinished.id !== attemptId) return false;
  if (unfinished) {
    await queries.query('update attempts set started_at = $2 where id = $1', [attemptId, now]);
  } else {
    await queries.query(
      `insert into attempts (id, schedule_id, due_at, number, started_at)
       values ($1, $2, $3, $4, $5)`,
      [attemptId, scheduleId, dueAt, attempts.length + 1, now],
    );
  }
  return true;
}

type HistoryRow = { position: Date; attempts: AttemptRow[] } & (
  | { type: 'occurrence'; acceptedAt: Date; outcome: Result | null }
  | { type: 'skipped'; firstDueAt: Date; dueTimes: number; acceptedDueAt: Date }
);

/** Times inside JSON arrive as text. */
interface AttemptRow {
  number: number;
  startedAt: string;
  result: Result | null;
  endedAt: string | null;
  durationMs: number;
  exitCode: number | null;
  signal: string | null;
}

function toEntry(row: HistoryRow): HistoryEntry {
  if (row.type === 'skipped') {
    const { type, firstDueAt, dueTimes, acceptedDueAt } = row;
    return { type, firstDueAt, lastDueAt: row.position, dueTimes, acceptedDueAt };
  }
  const { type, acceptedAt, outcome } = row;
  return { type, dueAt: row.position, acceptedAt, outcome, attempts: row.attempts.map(toAttempt) };
}

function toAttempt({ number, startedAt, result, endedAt, ...end }: AttemptRow): Attempt {
  return {
    number,
    startedAt: new Date(startedAt),
    result,
    end: endedAt === null ? null : { ...end, endedAt: new Date(endedAt) },
  };
}
