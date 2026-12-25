import type { Database, Queries } from './db/database.ts';
import { countDueTimes, latestDueTime, nextDueTime } from './due-times.ts';
import { findSkippedRange } from './gaps.ts';
import { planRetry, type PlannedRetry } from './retries.ts';
import { waitsSince, type OpenOccurrence } from './waiting-order.ts';
import type { LaunchFailureReason } from './launch-failures.ts';
import { dueRule, lockSchedule, readSchedule, type Schedule } from './schedules.ts';

/** How the process of a command ended. */
export interface ProcessEnd {
  readonly endedAt: Date;
  readonly durationMs: number;
  readonly exitCode: number | null;
  readonly signal: string | null;
}

/** How a command ended, and what its time limit had to do with it. */
export interface CommandEnd extends ProcessEnd {
  /** The command was still running at its limit. */
  readonly limitReached: boolean;
  /** The service could send its kill while the command was still running. */
  readonly killWorked: boolean;
}

/**
 * The signal alone proves nothing: a command can also be killed by itself, by another process, or
 * by the system when memory runs out.
 */
export function findCause(end: CommandEnd): 'time_limit' | 'signal' | 'exit' {
  if (end.limitReached && end.killWorked && end.signal === 'SIGKILL') return 'time_limit';
  return end.signal === null ? 'exit' : 'signal';
}

/** A command that may be started now, because its attempt is saved. */
export interface Launch {
  readonly schedule: Schedule;
  readonly dueAt: Date;
}

/** How an occurrence ends. Unknown: its command may have run, and there is no further attempt. */
export type Outcome = 'succeeded' | 'failed' | 'not_started' | 'unknown';
/**
 * How an attempt ends. Interrupted: the service died before it could save the end of the command.
 * Not started: the operating system never created its process.
 */
export type Result = 'succeeded' | 'failed' | 'interrupted' | 'not_started';

export interface Attempt {
  readonly id: string;
  readonly number: number;
  /** When the command was launched. After an interruption, only the decision before it is known. */
  readonly startedAt: Date;
  /** Null while the command runs or waits to be launched. */
  readonly result: Result | null;
  /** Only if the command ended while the service was alive. */
  readonly end: CommandEnd | null;
  /** Why the command was not started. */
  readonly reason: LaunchFailureReason | null;
  readonly detail: string | null;
}

/** The occurrence before a due time. */
export interface PreviousOccurrence {
  readonly dueAt: Date;
  /**
   * It was certainly unfinished until this time. When exactly its end was saved is not known. Null:
   * still unfinished, or nothing is known.
   */
  readonly unfinishedUntil: Date | null;
  /** What was planned after each of its failures. Whether a retry has started is not said here. */
  readonly plannedRetries: PlannedRetry[];
}

export type HistoryEntry =
  | {
      readonly type: 'occurrence';
      readonly dueAt: Date;
      readonly acceptedAt: Date;
      readonly outcome: Outcome | null;
      /** Null: nothing is known about an occurrence before it, not that there was none. */
      readonly previous: PreviousOccurrence | null;
      /** The retry that is next, if the last attempt that is over has failed. */
      readonly retry: PlannedRetry | null;
      readonly attempts: Attempt[];
    }
  | {
      readonly type: 'skipped';
      readonly firstDueAt: Date;
      readonly lastDueAt: Date;
      /** Null while they are still being counted. */
      readonly dueTimes: number | null;
      readonly acceptedDueAt: Date;
      readonly acceptedAt: Date;
      /** Null: nothing is known about an occurrence before them, not that there was none. */
      readonly previous: PreviousOccurrence | null;
    };

/** Due times that have passed and are neither accepted nor skipped yet. */
export interface Awaiting {
  readonly firstDueAt: Date;
  readonly lastDueAt: Date;
  readonly dueTimes: number;
  /** The unfinished occurrence that they wait for. */
  readonly blockedBy: Date | null;
}

export interface History {
  /** The one that applies to every attempt of the schedule. */
  readonly timeLimitSeconds: number;
  readonly entries: HistoryEntry[];
  readonly awaiting: Awaiting | null;
}

/** Accepted due times, their attempts and skipped due times, as they are saved. */
export class RunStore {
  readonly #database: Database;

  constructor(database: Database) {
    this.#database = database;
  }

  /** Active schedules with a due time to accept, because they have no accepted one that is open. */
  async findDue(now: Date): Promise<string[]> {
    const due = await this.#database.query<{ id: string }>(
      `select id from schedules
       where state = 'active' and next_due_at <= $1 and not exists (
         select from occurrences where schedule_id = schedules.id and outcome is null)`,
      [now],
    );
    return due.map(({ id }) => id);
  }

  /** Active schedules that owe a start now, whoever has waited longest first. */
  async findOwed(now: Date): Promise<string[]> {
    const owed = await readOwed(this.#database, null);
    return owed
      .filter(({ retryAt }) => !retryAt || retryAt <= now)
      .map((work) => ({ id: work.scheduleId, since: waitsSince(work).getTime() }))
      .sort((one, other) => one.since - other.since)
      .map(({ id }) => id);
  }

  /** Accepts the latest due time if the schedule is free. Nothing is started, so no place is needed. */
  accept(scheduleId: string): Promise<void> {
    return this.#database.transaction(async (queries) => {
      const schedule = await lockSchedule(queries, scheduleId);
      if (schedule?.state !== 'active' || (await findOpen(queries, scheduleId))) return;
      // Waiting for the lock can take long, and what counts is the moment of the decision.
      await acceptLatest(queries, schedule, new Date());
    });
  }

  /**
   * Saves an attempt for what the schedule owes. The command may be started if a launch is returned,
   * and only then. The caller chooses the ID of the attempt: if the answer to an earlier decision
   * was lost, the same ID finds its attempt again.
   */
  start(scheduleId: string, attemptId: string): Promise<Launch | undefined> {
    return this.#database.transaction(async (queries) => {
      const schedule = await lockSchedule(queries, scheduleId);
      if (schedule?.state !== 'active') return undefined;
      const [owed] = await readOwed(queries, scheduleId);
      const now = new Date();
      if (!owed || (owed.retryAt && owed.retryAt > now)) return undefined;
      const { dueAt } = owed;
      const isSaved = await saveStart(queries, { scheduleId, dueAt, attemptId, now });
      return isSaved ? { schedule, dueAt } : undefined;
    });
  }

  /**
   * Attempts without a result of an earlier process were interrupted. Only right after the start,
   * before anything is launched or answered. Their occurrences get new attempts like all owed work.
   */
  recordInterruptions(): Promise<number> {
    return this.#database.transaction(async (queries) => {
      // A transaction that the earlier process left behind holds the lock of its schedule. Once all
      // locks are ours, whatever it saved is visible, and nothing of it can follow any more.
      await queries.query('select from schedules order by id for update');
      const interrupted = await queries.query(
        `update attempts set result = 'interrupted' where result is null returning id`,
      );
      // Every one of them is still owed.
      return interrupted.length;
    });
  }

  /** Changes nothing if the attempt already has a result, so it can be repeated until it works. */
  saveResult(
    scheduleId: string,
    attemptId: string,
    startedAt: Date,
    end: CommandEnd,
  ): Promise<void> {
    return this.#database.transaction(async (queries) => {
      const schedule = await lockSchedule(queries, scheduleId);
      const now = new Date();
      const result = end.exitCode === 0 ? 'succeeded' : 'failed';
      const [saved] = await queries.query<{ dueAt: Date }>(
        `update attempts
         set result = $2, ended_at = $3, duration_ms = $4, exit_code = $5, signal = $6,
           started_at = $7, limit_reached = $8, kill_worked = $9
         where id = $1 and result is null
         returning due_at as "dueAt"`,
        [
          attemptId,
          result,
          end.endedAt,
          end.durationMs,
          end.exitCode,
          end.signal,
          startedAt,
          end.limitReached,
          end.killWorked,
        ],
      );
      if (!saved || !schedule) return;
      if (result === 'failed') {
        // Counted from what is saved, so an interruption in between changes nothing.
        const failures = await countFailures(queries, scheduleId, saved.dueAt);
        if (failures <= schedule.retries) return;
      }
      await queries.query(
        `update occurrences set outcome = $3, unfinished_until = $4
         where schedule_id = $1 and due_at = $2`,
        [scheduleId, saved.dueAt, result, now],
      );
    });
  }

  /**
   * The command can never be started. Ends the occurrence according to what is known about its
   * earlier attempts. Like a result, it can be saved again until it works.
   */
  saveNotStarted(
    scheduleId: string,
    attemptId: string,
    reason: LaunchFailureReason,
    detail: string,
  ): Promise<void> {
    return this.#database.transaction(async (queries) => {
      await lockSchedule(queries, scheduleId);
      const now = new Date();
      const [saved] = await queries.query<{ dueAt: Date }>(
        `update attempts set result = 'not_started', reason = $2, detail = $3
         where id = $1 and result is null
         returning due_at as "dueAt"`,
        [attemptId, reason, detail],
      );
      if (saved) await endWithoutFurtherAttempt(queries, scheduleId, saved.dueAt, now);
    });
  }

  /**
   * Newest first by due time, at most `limit` entries, all older than `before`. Accepted and skipped
   * due times never overlap, and new entries are always newer than all others.
   */
  history(
    scheduleId: string,
    page: { limit: number; before: Date | null },
  ): Promise<History | undefined> {
    return this.#database.snapshot(async (queries) => {
      const schedule = await readSchedule(queries, scheduleId);
      if (!schedule) return undefined;
      // The first query has fixed the moment that all of them see. An earlier time would leave out
      // due times that passed before it, because waiting for a connection can take long.
      const now = new Date();
      const entries = await readEntries(queries, schedule, page.limit, page.before);
      const awaiting = await findAwaiting(queries, schedule, now);
      return { timeLimitSeconds: schedule.timeLimitSeconds, entries, awaiting };
    });
  }
}

interface OwedOccurrence extends OpenOccurrence {
  readonly scheduleId: string;
}

/** What one active schedule owes, or all of them. A failure that is not the last one has a retry. */
async function readOwed(queries: Queries, scheduleId: string | null): Promise<OwedOccurrence[]> {
  const rows = await queries.query<{
    scheduleId: string;
    dueAt: Date;
    previousEndedAt: Date | null;
    lastResult: Result | null;
    lastStartedAt: Date;
    lastEndedAt: Date;
    failures: number;
  }>(
    `select open.schedule_id as "scheduleId", open.due_at as "dueAt",
       previous.unfinished_until as "previousEndedAt", last.result as "lastResult",
       last.started_at as "lastStartedAt", last.ended_at as "lastEndedAt", last.failures
     from occurrences open
     join schedules on schedules.id = open.schedule_id and state = 'active'
     left join lateral (
       select unfinished_until from occurrences
       where schedule_id = open.schedule_id and due_at < open.due_at
       order by due_at desc limit 1
     ) previous on true
     left join lateral (
       select result, started_at, ended_at,
         (count(*) filter (where result = 'failed') over ())::integer as failures
       from attempts
       where schedule_id = open.schedule_id and due_at = open.due_at and result is not null
       order by number desc limit 1
     ) last on true
     where open.outcome is null and ($1::uuid is null or open.schedule_id = $1)`,
    [scheduleId],
  );
  return rows.map(({ lastResult, lastStartedAt, lastEndedAt, failures, ...occurrence }) => ({
    ...occurrence,
    interruptedAt: lastResult === 'interrupted' ? lastStartedAt : null,
    retryAt: lastResult === 'failed' ? planRetry(lastEndedAt, failures).plannedAt : null,
  }));
}

async function countFailures(queries: Queries, scheduleId: string, dueAt: Date): Promise<number> {
  const [row] = await queries.query<{ failures: number }>(
    `select count(*)::integer as failures from attempts
     where schedule_id = $1 and due_at = $2 and result = 'failed'`,
    [scheduleId, dueAt],
  );
  return row?.failures ?? 0;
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
          null::float8 as "dueTimes", null::timestamptz as "acceptedDueAt"
        from occurrences
        where schedule_id = $1 and ($3::timestamptz is null or due_at < $3)
        order by due_at desc limit $2)
       union all
       (select last_due_at, 'skipped', accepted.accepted_at, null, skipped.previous_due_at,
          first_due_at, due_times::float8, accepted_due_at
        from skipped_ranges skipped
        join occurrences accepted
          on accepted.schedule_id = skipped.schedule_id and accepted.due_at = accepted_due_at
        where skipped.schedule_id = $1 and ($3::timestamptz is null or last_due_at < $3)
        order by last_due_at desc limit $2)
     ) entry
     left join occurrences previous
       on previous.schedule_id = $1 and previous.due_at = entry."previousDueAt"
     left join lateral (
       select json_agg(ended_at order by number) as ends from attempts
       where schedule_id = $1 and due_at = entry."previousDueAt" and result = 'failed'
     ) failures on true
     left join lateral (
       select json_agg(json_build_object(
           'id', id, 'number', number, 'reason', reason, 'detail', detail,
           'startedAt', started_at,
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
  return rows.map((row) => toEntry(row, schedule.retries));
}

/** Worked out when someone asks. Nothing about it is saved. */
async function findAwaiting(
  queries: Queries,
  schedule: Schedule,
  now: Date,
): Promise<Awaiting | null> {
  const rule = dueRule(schedule);
  const firstDueAt = schedule.undecidedFrom;
  const lastDueAt = latestDueTime(rule, now);
  if (schedule.state !== 'active' || !lastDueAt || lastDueAt < firstDueAt) return null;
  return {
    firstDueAt,
    lastDueAt,
    dueTimes: countDueTimes(rule, { after: beforeMoment(firstDueAt), upTo: lastDueAt }),
    blockedBy: (await findOpen(queries, schedule.id)) ?? null,
  };
}

/** The accepted due time that has not ended. */
async function findOpen(queries: Queries, scheduleId: string): Promise<Date | undefined> {
  const [open] = await queries.query<{ dueAt: Date }>(
    'select due_at as "dueAt" from occurrences where schedule_id = $1 and outcome is null',
    [scheduleId],
  );
  return open?.dueAt;
}

function beforeMoment(moment: Date): Date {
  return new Date(moment.getTime() - 1);
}

/** The latest due time that has passed is accepted, and everything before it is skipped. */
async function acceptLatest(
  queries: Queries,
  schedule: Schedule,
  now: Date,
): Promise<Date | undefined> {
  const rule = dueRule(schedule);
  const from = schedule.undecidedFrom;
  const accepted = latestDueTime(rule, now);
  if (!accepted || accepted < from) return undefined;

  // It was unfinished at the decision before this one, which accepted it. So it is named for all due
  // times since then.
  const [previous] = await queries.query<{ dueAt: Date }>(
    `select due_at as "dueAt" from occurrences
     where schedule_id = $1 order by due_at desc limit 1`,
    [schedule.id],
  );

  await queries.query(
    `insert into occurrences (schedule_id, due_at, accepted_at, previous_due_at)
     values ($1, $2, $3, $4)`,
    [schedule.id, accepted, now, previous?.dueAt],
  );
  const skipped = findSkippedRange(rule, { first: from, before: accepted });
  if (skipped) {
    const { first, last } = skipped;
    const dueTimes = countDueTimes(rule, { after: beforeMoment(first), upTo: last });
    await queries.query(
      `insert into skipped_ranges
         (schedule_id, first_due_at, last_due_at, due_times, accepted_due_at, previous_due_at)
       values ($1, $2, $3, $4, $5, $6)`,
      [schedule.id, first, last, dueTimes, accepted, previous?.dueAt],
    );
  }
  await queries.query('update schedules set next_due_at = $2 where id = $1', [
    schedule.id,
    nextDueTime(rule, accepted),
  ]);
  return accepted;
}

/** How an occurrence ends that cannot get a further attempt, although none was successful. */
async function endWithoutFurtherAttempt(
  queries: Queries,
  scheduleId: string,
  dueAt: Date,
  now: Date,
): Promise<void> {
  await queries.query(
    `update occurrences
     set unfinished_until = $3, outcome = case
       when exists (select from attempts where schedule_id = $1 and due_at = $2
                    and result = 'failed') then 'failed'
       when exists (select from attempts where schedule_id = $1 and due_at = $2
                    and result = 'interrupted') then 'unknown'
       else 'not_started'
     end
     where schedule_id = $1 and due_at = $2`,
    [scheduleId, dueAt, now],
  );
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

type HistoryRow = {
  position: Date;
  acceptedAt: Date;
  previousDueAt: Date | null;
  previousUnfinishedUntil: Date | null;
  /** Times inside JSON arrive as text. */
  previousFailures: string[];
  attempts: AttemptRow[];
} & (
  | { type: 'occurrence'; outcome: Outcome | null }
  | { type: 'skipped'; firstDueAt: Date; dueTimes: number | null; acceptedDueAt: Date }
);

/** Times inside JSON arrive as text. */
interface AttemptRow {
  id: string;
  number: number;
  reason: LaunchFailureReason | null;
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

function toEntry(row: HistoryRow, retries: number): HistoryEntry {
  const { position, acceptedAt, previousDueAt, previousUnfinishedUntil, previousFailures } = row;
  const previous = previousDueAt && {
    dueAt: previousDueAt,
    unfinishedUntil: previousUnfinishedUntil,
    plannedRetries: planRetries(previousFailures).slice(0, retries),
  };
  if (row.type === 'skipped') {
    const { type, firstDueAt, dueTimes, acceptedDueAt } = row;
    const range = { firstDueAt, lastDueAt: position, dueTimes };
    return { type, ...range, acceptedDueAt, acceptedAt, previous };
  }
  const { type, outcome } = row;
  const attempts = row.attempts.map(toAttempt);
  const isRetryNext =
    outcome === null && attempts.findLast(({ result }) => result !== null)?.result === 'failed';
  const failures = attempts.flatMap(({ result, end }) =>
    result === 'failed' && end ? [end.endedAt] : [],
  );
  const retry = (isRetryNext && planRetries(failures).at(-1)) || null;
  return { type, dueAt: position, acceptedAt, outcome, previous, retry, attempts };
}

function planRetries(failedAt: readonly (string | Date)[]): PlannedRetry[] {
  return failedAt.map((time, index) => planRetry(new Date(time), index + 1));
}

function toAttempt(row: AttemptRow): Attempt {
  const { id, number, reason, detail, startedAt, result, endedAt, ...end } = row;
  return {
    id,
    number,
    reason,
    detail,
    startedAt: new Date(startedAt),
    result,
    end: endedAt === null ? null : { ...end, endedAt: new Date(endedAt) },
  };
}
