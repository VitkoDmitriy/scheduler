import type { Database, Queries } from './db/database.ts';
import { countDueTimes, latestDueTime } from './due-times.ts';
import { planRetry, type PlannedRetry } from './retries.ts';
import type { LaunchFailureReason } from './launch-failures.ts';
import { findOutput, type AttemptOutput } from './outputs.ts';
import type { CommandEnd, Outcome, Result } from './runs.ts';
import { dueRule, readSchedule, type Schedule } from './schedules.ts';
import { findOpenOccurrence, type PreviousOccurrence, type SkipRule } from './skipped.ts';

/** Why an attempt exists: nothing before it, a failure, or an interruption. */
export type AttemptKind = 'first' | 'retry' | 'recovery';

export interface Attempt {
  readonly id: string;
  readonly number: number;
  readonly kind: AttemptKind;
  /** When the command was launched. After an interruption, only the decision before it is known. */
  readonly startedAt: Date;
  /** Null while the command runs or waits to be launched. */
  readonly result: Result | null;
  /** Only if the command ended while the service was alive. */
  readonly end: CommandEnd | null;
  /** Why the command was not started. */
  readonly reason: LaunchFailureReason | 'deleted' | null;
  readonly detail: string | null;
}

export interface ShownPreviousOccurrence extends PreviousOccurrence {
  /** What was planned after each of its failures. Whether a retry has started is not said here. */
  readonly plannedRetries: PlannedRetry[];
}

export interface OccurrenceEntry {
  readonly type: 'occurrence';
  readonly dueAt: Date;
  readonly acceptedAt: Date;
  readonly outcome: Outcome | null;
  /** Why nothing followed, although another attempt was still possible. */
  readonly reason: 'deleted' | null;
  /** Null: nothing is known about an occurrence before it, not that there was none. */
  readonly previous: ShownPreviousOccurrence | null;
  /** The retry that is next, if the last attempt that is over has failed. */
  readonly retry: PlannedRetry | null;
  readonly attempts: Attempt[];
}

export interface SkippedEntry {
  readonly type: 'skipped';
  readonly firstDueAt: Date;
  readonly lastDueAt: Date;
  /** Null while they are not counted yet, or if they cannot be counted. */
  readonly dueTimes: number | null;
  readonly decidedAt: Date;
  readonly rule: SkipRule;
  /** Null: nothing is known about an occurrence before them, not that there was none. */
  readonly previous: ShownPreviousOccurrence | null;
}

export type HistoryEntry = OccurrenceEntry | SkippedEntry;

/** Due times that have passed and are neither accepted nor skipped yet. */
export interface Awaiting {
  readonly firstDueAt: Date;
  readonly lastDueAt: Date;
  /** Null if counting them takes too long for an answer. They are counted when they are skipped. */
  readonly dueTimes: number | null;
  /** The unfinished occurrence that they wait for. */
  readonly blockedBy: Date | null;
}

export interface History {
  /** The moment that all of this describes. Whatever is known from later does not fit to it. */
  readonly moment: Date;
  readonly schedule: Schedule;
  readonly entries: HistoryEntry[];
  /** The occurrence that is not finished. New due times wait for it. */
  readonly unfinished: Date | null;
}

/** Reads what the decisions have saved. Changes nothing. */
export class HistoryStore {
  readonly #database: Database;

  constructor(database: Database) {
    this.#database = database;
  }

  /**
   * Newest first by due time, at most `limit` entries, all older than `before`. Accepted and skipped
   * due times never overlap, and new entries are always newer than all others.
   */
  read(
    scheduleId: string,
    page: { limit: number; before: Date | null },
  ): Promise<History | undefined> {
    return this.#database.snapshot(async (queries) => {
      // The first query decides which state is read. Its answer can take long to arrive.
      const askedAt = new Date();
      const schedule = await readSchedule(queries, scheduleId);
      if (!schedule) return undefined;
      const entries = await readEntries(queries, schedule, page.limit, page.before);
      return {
        moment: findMoment(askedAt, entries),
        schedule,
        entries,
        unfinished: (await findOpenOccurrence(queries, scheduleId)) ?? null,
      };
    });
  }

  /** Undefined if there is no such attempt. */
  readOutput(attempt: {
    scheduleId: string;
    dueAt: Date;
    number: number;
  }): Promise<AttemptOutput | undefined> {
    return findOutput(this.#database, attempt);
  }
}

/**
 * What was read is at least as new as the request for it, and as everything that it shows. With an
 * earlier moment, the end of a command could be shown without a due time that passed before it.
 */
function findMoment(askedAt: Date, entries: HistoryEntry[]): Date {
  const shown = entries.flatMap((entry) =>
    entry.type === 'skipped'
      ? [entry.decidedAt]
      : [
          entry.acceptedAt,
          ...entry.attempts.map(({ startedAt, end }) => end?.endedAt ?? startedAt),
        ],
  );
  const latest = Math.max(askedAt.getTime(), ...shown.map((time) => time.getTime()));
  // If the clock was set back, what was saved before can be in the future.
  return new Date(Math.min(latest, Date.now()));
}

async function readEntries(
  queries: Queries,
  schedule: Schedule,
  limit: number,
  before: Date | null,
): Promise<HistoryEntry[]> {
  const rows = await queries.query<HistoryRow>(
    `select entry.*, previous.unfinished_until as "previousUnfinishedUntil",
       coalesce(failures.ends, '[]') as "previousFailures", coalesce(attempts.list, '[]') as attempts
     from (
       (select due_at as position, 'occurrence' as type, accepted_at as "acceptedAt", outcome,
          previous_due_at as "previousDueAt", null::timestamptz as "firstDueAt",
          null::float8 as "dueTimes", null::timestamptz as "decidedAt", reason,
          null::timestamptz as "acceptedDueAt", null::timestamptz as "pausedAt",
          null::timestamptz as "resumedAt"
        from occurrences
        where schedule_id = $1 and ($3::timestamptz is null or due_at < $3)
        order by due_at desc limit $2)
       union all
       (select last_due_at, 'skipped', null, null, previous_due_at, first_due_at,
          due_times::float8, decided_at, reason, accepted_due_at, paused_at, resumed_at
        from skipped_ranges
        where schedule_id = $1 and ($3::timestamptz is null or last_due_at < $3)
        order by last_due_at desc limit $2)
     ) entry
     left join occurrences previous
       on previous.schedule_id = $1 and previous.due_at = entry."previousDueAt"
     left join lateral (
       select json_agg(ended_at order by number) as ends from attempts
       where schedule_id = $1 and due_at = entry."previousDueAt" and retry_planned
     ) failures on true
     left join lateral (
       select json_agg(json_build_object(
           'id', id, 'number', number, 'reason', reason, 'detail', detail, 'startedAt', started_at,
           'result', result, 'endedAt', ended_at, 'durationMs', duration_ms,
           'exitCode', exit_code, 'signal', signal, 'limitReached', limit_reached,
           'killWorked', kill_worked
         ) order by number) as list
       from attempts
       where entry.type = 'occurrence' and schedule_id = $1 and due_at = entry.position
     ) attempts on true
     order by position desc
     limit $2`,
    [schedule.id, limit, before],
  );
  return rows.map(toEntry);
}

/**
 * The due times that had passed and were neither accepted nor skipped. Nothing about them is saved.
 * While the schedule is paused, they wait for the resume, which skips them.
 */
export function findAwaiting({ moment, schedule, unfinished }: History): Awaiting | null {
  const rule = dueRule(schedule);
  const firstDueAt = schedule.undecidedFrom;
  const lastDueAt = latestDueTime(rule, moment);
  if (schedule.state === 'deleted' || !lastDueAt || lastDueAt < firstDueAt) return null;
  return {
    firstDueAt,
    lastDueAt,
    dueTimes: countDueTimes(rule, { after: new Date(firstDueAt.getTime() - 1), upTo: lastDueAt }),
    blockedBy: schedule.pausedAt ? null : unfinished,
  };
}

type HistoryRow = {
  position: Date;
  previousDueAt: Date | null;
  previousUnfinishedUntil: Date | null;
  /** Times inside JSON arrive as text. */
  previousFailures: string[];
  attempts: AttemptRow[];
} & (
  | { type: 'occurrence'; acceptedAt: Date; outcome: Outcome | null; reason: 'deleted' | null }
  // The columns that belong to the reason are never null.
  | ({ type: 'skipped'; firstDueAt: Date; dueTimes: number | null; decidedAt: Date } & SkipRule)
);

/** Times inside JSON arrive as text. */
interface AttemptRow {
  id: string;
  number: number;
  reason: LaunchFailureReason | 'deleted' | null;
  detail: string | null;
  startedAt: string;
  result: Result | null;
  endedAt: string | null;
  durationMs: number;
  exitCode: number | null;
  signal: string | null;
  limitReached: boolean;
  killWorked: boolean;
}

function toEntry(row: HistoryRow): HistoryEntry {
  const { position, previousDueAt, previousUnfinishedUntil, previousFailures } = row;
  const previous = previousDueAt && {
    dueAt: previousDueAt,
    unfinishedUntil: previousUnfinishedUntil,
    plannedRetries: planRetries(previousFailures),
  };
  if (row.type === 'skipped') {
    const { type, firstDueAt, dueTimes, decidedAt } = row;
    return { type, firstDueAt, lastDueAt: position, dueTimes, decidedAt, rule: row, previous };
  }
  const { type, acceptedAt, outcome, reason } = row;
  const attempts = row.attempts.map((attempt, index, all) => toAttempt(attempt, all[index - 1]));
  const isRetryNext =
    outcome === null && attempts.findLast(({ result }) => result !== null)?.result === 'failed';
  const failures = attempts.flatMap(({ result, end }) =>
    result === 'failed' && end ? [end.endedAt] : [],
  );
  const retry = (isRetryNext && planRetries(failures).at(-1)) || null;
  return { type, dueAt: position, acceptedAt, outcome, reason, previous, retry, attempts };
}

function planRetries(failedAt: readonly (string | Date)[]): PlannedRetry[] {
  return failedAt.map((time, index) => planRetry(new Date(time), index + 1));
}

/**
 * Another attempt follows only a failure or an interruption. A start that is saved again or given up
 * is still the same attempt, so its kind stays.
 */
function toAttempt(row: AttemptRow, previous: AttemptRow | undefined): Attempt {
  const { id, number, reason, detail, startedAt, result, endedAt, ...end } = row;
  return {
    id,
    number,
    kind: !previous ? 'first' : previous.result === 'failed' ? 'retry' : 'recovery',
    reason,
    detail,
    startedAt: new Date(startedAt),
    result,
    end: endedAt === null ? null : { ...end, endedAt: new Date(endedAt) },
  };
}
