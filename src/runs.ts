import { Counters } from './counters.ts';
import type { Database, Queries } from './db/database.ts';
import { latestDueTime } from './due-times.ts';
import { planRetry } from './retries.ts';
import type { Output } from './output.ts';
import { saveOutput } from './outputs.ts';
import type { LaunchFailure, LaunchFailureReason } from './launch-failures.ts';
import {
  dueRule,
  lockSchedule,
  renewNextDueTimes,
  saveDecidedUpTo,
  saveState,
  type Schedule,
} from './schedules.ts';
import { isHeld, type Candidate, type Trouble } from './crash-loops.ts';
import {
  noteAcceptance,
  noteResume,
  noteSuccess,
  recordInterrupted,
  type Interrupted,
  saveSignOfLife,
  saveStop,
  TROUBLE,
} from './interruptions.ts';
import { findOpenOccurrence, findPrevious, saveSkipped, type SkipRule } from './skipped.ts';
import { waitsSince, type OpenOccurrence } from './waiting-order.ts';

/** How the process of a command ended. */
export interface ProcessEnd {
  readonly endedAt: Date;
  readonly durationMs: number;
  readonly exitCode: number | null;
  readonly signal: string | null;
}

/** Known a moment later than the end, because the helper that killed the command has to report. */
export interface LimitResult {
  /** The command was certainly still running at its limit. */
  readonly limitReached: boolean;
  /** The service has killed everything, and the command was certainly still running just before. */
  readonly killWorked: boolean;
}

/** How a command ended, and what its time limit had to do with it. */
export interface CommandEnd extends ProcessEnd, LimitResult {}

/** What the engine knows about an attempt before its result is saved. */
export interface LatestAttempt {
  readonly id: string;
  readonly isLaunched: boolean;
  /** Why its command could not be launched. */
  readonly failure: LaunchFailure | undefined;
}

/**
 * The signal alone proves nothing: a command can also be killed by itself, by another process, or
 * by the system when memory runs out.
 */
export function findCause(
  end: ProcessEnd & Partial<LimitResult>,
): 'time_limit' | 'signal' | 'exit' {
  if (end.limitReached && end.killWorked && end.signal === 'SIGKILL') return 'time_limit';
  return end.signal === null ? 'exit' : 'signal';
}

/** A command that may be started now, because its attempt is saved. */
export interface Launch {
  readonly schedule: Schedule;
  readonly dueAt: Date;
  readonly kind: 'first' | 'retry' | 'recovery';
}

/** How an occurrence ends. Unknown: its command may have run, and there is no further attempt. */
export type Outcome = 'succeeded' | 'failed' | 'not_started' | 'unknown';
/**
 * How an attempt ends. Interrupted: the service died before it could save the end of the command.
 * Not started: the operating system never created its process.
 */
export type Result = 'succeeded' | 'failed' | 'interrupted' | 'not_started';

/** A schedule whose due times from this one on are neither accepted nor skipped. */
export type UndecidedWork = Pick<Schedule, 'id' | 'undecidedFrom'>;

/** Every decision about due times and attempts, each in one short transaction (ADR 0004). */
export class RunStore {
  readonly #database: Database;
  readonly #counters: Counters;

  constructor(database: Database, counters: Counters) {
    this.#database = database;
    this.#counters = counters;
  }

  /** What the work adds to the tally counts only once it is saved. */
  async #transaction<T>(work: (queries: Queries, tally: Counters) => Promise<T>): Promise<T> {
    const tally = new Counters();
    const result = await this.#database.transaction((queries) => work(queries, tally));
    this.#counters.add(tally);
    return result;
  }

  /** Active schedules with a due time to accept, because they have no accepted one that is open. */
  async findDue(now: Date): Promise<UndecidedWork[]> {
    return this.#database.query<UndecidedWork>(
      `select id, next_due_at as "undecidedFrom" from schedules
       where state = 'active' and next_due_at <= $1 and not exists (
         select from occurrences where schedule_id = schedules.id and outcome is null)`,
      [now],
    );
  }

  /** Active schedules that owe a start now, whoever has waited longest first. */
  async findOwed(now: Date, queries: Queries = this.#database): Promise<WaitingStart[]> {
    const owed = await readOwed(queries, null);
    return owed
      .filter(({ retryAt }) => !retryAt || retryAt <= now)
      .map((work) => ({
        id: work.scheduleId,
        trouble: work.trouble,
        isRetry: work.retryAt !== null,
        since: waitsSince(work),
      }))
      .sort((one, other) => one.since.getTime() - other.since.getTime());
  }

  /** What the metrics say about open work. Fails if the database does not answer within a second. */
  async summarizeOpen(
    now: Date,
  ): Promise<{ owed: WaitingStart[]; oldestInterrupted: Date | null }> {
    const soon: Queries = { query: (text, values) => this.#database.querySoon(text, values) };
    const [owed, oldestInterrupted] = await Promise.all([
      this.findOwed(now, soon),
      findOldestInterrupted(soon),
    ]);
    return { owed, oldestInterrupted };
  }

  /**
   * Accepts the latest due time if the schedule is free. Nothing is started, so no place is needed.
   * `mayAccept` is asked at the moment of the decision.
   */
  accept(scheduleId: string, mayAccept: () => boolean): Promise<boolean> {
    return this.#transaction(async (queries, tally) => {
      const schedule = await lockSchedule(queries, scheduleId);
      if (schedule?.state !== 'active') return false;
      if (await findOpenOccurrence(queries, scheduleId)) return false;
      // Waiting for the lock can take long, and what counts is the moment of the decision.
      if (!mayAccept()) return false;
      const skipped = await acceptLatest(queries, schedule, new Date());
      tally.skippedDueTimes += skipped ?? 0;
      return skipped !== null;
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
      const { trouble, retryAt } = owed;
      if (isHeld({ trouble, isRetry: retryAt !== null }, now.getTime())) return undefined;
      const { dueAt } = owed;
      const isSaved = await saveStart(queries, { scheduleId, dueAt, attemptId, now });
      const kind = owed.interruptedAt ? 'recovery' : owed.retryAt ? 'retry' : 'first';
      return isSaved ? { schedule, dueAt, kind } : undefined;
    });
  }

  /**
   * Once this is saved, nothing of the schedule is started until the resume. What it owes is kept.
   * Repeating it changes nothing. Undefined if there is no such schedule.
   */
  pause(scheduleId: string): Promise<Schedule | undefined> {
    return this.#transaction(async (queries, tally) => {
      const schedule = await lockSchedule(queries, scheduleId);
      if (schedule?.state !== 'active') return schedule;
      const now = new Date();
      tally.skippedDueTimes += await skipPassed(queries, schedule, now, {
        reason: 'paused',
        pausedAt: now,
        resumedAt: null,
      });
      return saveState(queries, scheduleId, { state: 'paused', pausedAt: now, deletedAt: null });
    });
  }

  /**
   * Once this is saved, nothing of the schedule is ever started again. A command that was launched
   * may end, and only then its occurrence does. Everything else ends here. Repeating it changes
   * nothing. Undefined if there is no such schedule.
   */
  delete(scheduleId: string, latest: LatestAttempt | undefined): Promise<Schedule | undefined> {
    return this.#transaction(async (queries, tally) => {
      const schedule = await lockSchedule(queries, scheduleId);
      if (!schedule || schedule.state === 'deleted') return schedule;
      const now = new Date();
      tally.skippedDueTimes += await skipPassed(queries, schedule, now, { reason: 'deleted' });
      const hasDropped = await endUnlessLaunched(queries, scheduleId, { latest, now });
      if (hasDropped) tally.attempts.not_started += 1;
      return saveState(queries, scheduleId, { state: 'deleted', pausedAt: null, deletedAt: now });
    });
  }

  /** What the schedule owes continues, then its next due time follows. Nothing is caught up. */
  resume(scheduleId: string): Promise<Schedule | undefined> {
    return this.#transaction(async (queries, tally) => {
      const schedule = await lockSchedule(queries, scheduleId);
      if (!schedule?.pausedAt) return schedule;
      const now = new Date();
      const { pausedAt } = schedule;
      tally.skippedDueTimes += await skipPassed(queries, schedule, now, {
        reason: 'paused',
        pausedAt,
        resumedAt: now,
      });
      await noteResume(queries, schedule, now);
      return saveState(queries, scheduleId, { state: 'active', pausedAt: null, deletedAt: null });
    });
  }

  /** One page of them. Only at the start, page after page, before the interruptions are recorded. */
  renewNextDueTimes(after: string | null): Promise<string | null> {
    return this.#database.transaction((queries) => renewNextDueTimes(queries, after));
  }

  /**
   * Attempts without a result of an earlier process were interrupted. Only right after the start,
   * before anything is launched or answered. Their occurrences get new attempts like all owed work.
   */
  recordInterruptions(): Promise<Interrupted> {
    return this.#transaction(async (queries, tally) => {
      // A transaction that the earlier process left behind holds the lock of its schedule. Once all
      // locks are ours, whatever it saved is visible, and nothing of it can follow any more.
      await queries.query('select from schedules order by id for update');
      const interrupted = await recordInterrupted(queries);
      const now = new Date();
      const dropped = await queries.query<{ scheduleId: string; dueAt: Date }>(
        `select schedule_id as "scheduleId", due_at as "dueAt" from occurrences
         join schedules on schedules.id = schedule_id
         where outcome is null and state = 'deleted'`,
      );
      for (const { scheduleId, dueAt } of dropped) {
        await endWithoutFurtherAttempt(queries, { scheduleId, dueAt, reason: 'deleted', now });
      }
      // Every other one of them is still owed.
      tally.attempts.interrupted += interrupted.count;
      return interrupted;
    });
  }

  /** To be repeated as long as the service is there. */
  noteAlive(): Promise<void> {
    return this.#database.transaction(saveSignOfLife);
  }

  /** From now on, the end of the service is no crash. */
  noteStop(): Promise<void> {
    return this.#database.transaction(saveStop);
  }

  /** Changes nothing if the attempt already has a result, so it can be repeated until it works. */
  saveResult(
    scheduleId: string,
    attemptId: string,
    { startedAt, end, output }: { startedAt: Date; end: CommandEnd; output: Output },
  ): Promise<void> {
    return this.#transaction(async (queries, tally) => {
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
      // Also if an earlier try was saved without its answer. It was not counted then.
      tally.attempts[findCause(end) === 'time_limit' ? 'timed_out' : result] += 1;
      if (!saved || !schedule) return;
      await saveOutput(queries, { scheduleId, attemptId, output });
      let reason: 'deleted' | null = null;
      if (result === 'failed') {
        // Counted from what is saved, so an interruption in between changes nothing.
        const failures = await countFailures(queries, scheduleId, saved.dueAt);
        if (failures <= schedule.retries) {
          if (schedule.state !== 'deleted') {
            // For the history only. Whoever starts the retry counts the failures again.
            await queries.query('update attempts set retry_planned = true where id = $1', [
              attemptId,
            ]);
            return;
          }
          reason = 'deleted';
        }
      }
      await queries.query(
        `update occurrences set outcome = $3, unfinished_until = $4, reason = $5
         where schedule_id = $1 and due_at = $2`,
        [scheduleId, saved.dueAt, result, now, reason],
      );
      if (result === 'succeeded') {
        await noteSuccess(queries, schedule, { dueAt: saved.dueAt, endedAt: end.endedAt });
      }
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
    return this.#transaction(async (queries, tally) => {
      await lockSchedule(queries, scheduleId);
      const now = new Date();
      const [saved] = await queries.query<{ dueAt: Date }>(
        `update attempts set result = 'not_started', reason = $2, detail = $3
         where id = $1 and result is null
         returning due_at as "dueAt"`,
        [attemptId, reason, detail],
      );
      if (!saved) return;
      tally.attempts.not_started += 1;
      const { dueAt } = saved;
      await endWithoutFurtherAttempt(queries, { scheduleId, dueAt, reason: null, now });
    });
  }
}

/** A schedule that owes a start now. */
export interface Owed extends Candidate {
  readonly id: string;
}

/** The same with the time since when it waits. */
export interface WaitingStart extends Owed {
  readonly since: Date;
}

interface OwedOccurrence extends OpenOccurrence {
  readonly scheduleId: string;
  readonly trouble: Trouble;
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
    trouble: Trouble;
  }>(
    `select open.schedule_id as "scheduleId", open.due_at as "dueAt", ${TROUBLE} as trouble,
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

/** When the oldest unfinished occurrence with an interrupted attempt was accepted. */
async function findOldestInterrupted(queries: Queries): Promise<Date | null> {
  const [row] = await queries.query<{ acceptedAt: Date | null }>(
    `select min(accepted_at) as "acceptedAt" from occurrences
     where outcome is null and exists (
       select from attempts
       where schedule_id = occurrences.schedule_id and due_at = occurrences.due_at
         and result = 'interrupted')`,
  );
  return row?.acceptedAt ?? null;
}

async function countFailures(queries: Queries, scheduleId: string, dueAt: Date): Promise<number> {
  const [row] = await queries.query<{ failures: number }>(
    `select count(*)::integer as failures from attempts
     where schedule_id = $1 and due_at = $2 and result = 'failed'`,
    [scheduleId, dueAt],
  );
  return row?.failures ?? 0;
}

/**
 * The latest due time that has passed is accepted, and everything before it is skipped. Returns how
 * many due times were skipped, as far as they are counted already. Null if there was nothing to
 * accept.
 */
async function acceptLatest(
  queries: Queries,
  schedule: Schedule,
  now: Date,
): Promise<number | null> {
  const dueAt = latestDueTime(dueRule(schedule), now);
  if (!dueAt || dueAt < schedule.undecidedFrom) return null;
  const previous = await findPrevious(queries, schedule.id);
  const rule = { reason: 'newer_due_time_accepted', acceptedDueAt: dueAt } as const;
  const skip = { before: dueAt, decidedAt: now, rule, previous };
  const skipped = await saveSkipped(queries, schedule, skip);
  await queries.query(
    `insert into occurrences (schedule_id, due_at, accepted_at, previous_due_at)
     values ($1, $2, $3, $4)`,
    [schedule.id, dueAt, now, previous],
  );
  await saveDecidedUpTo(queries, schedule, dueAt);
  await noteAcceptance(queries, schedule, { dueAt, now });
  return skipped;
}

/** For a pause or a resume: everything that has passed is skipped, also at this very moment. */
async function skipPassed(
  queries: Queries,
  schedule: Schedule,
  now: Date,
  rule: SkipRule,
): Promise<number> {
  const previous = await findPrevious(queries, schedule.id);
  const before = new Date(now.getTime() + 1);
  const skipped = await saveSkipped(queries, schedule, { before, decidedAt: now, rule, previous });
  await saveDecidedUpTo(queries, schedule, now);
  return skipped;
}

/** How an occurrence ends that cannot get a further attempt, although none was successful. */
async function endWithoutFurtherAttempt(
  queries: Queries,
  end: { scheduleId: string; dueAt: Date; reason: 'deleted' | null; now: Date },
): Promise<void> {
  const { scheduleId, dueAt, reason, now } = end;
  await queries.query(
    `update occurrences
     set unfinished_until = $3, reason = $4, outcome = case
       when exists (select from attempts where schedule_id = $1 and due_at = $2
                    and result = 'failed') then 'failed'
       when exists (select from attempts where schedule_id = $1 and due_at = $2
                    and result = 'interrupted') then 'unknown'
       else 'not_started'
     end
     where schedule_id = $1 and due_at = $2`,
    [scheduleId, dueAt, now, reason],
  );
}

/** For a deletion: a start that was saved but never launched is no run, so it does not go on. */
async function endUnlessLaunched(
  queries: Queries,
  scheduleId: string,
  { latest, now }: { latest: LatestAttempt | undefined; now: Date },
): Promise<boolean> {
  const dueAt = await findOpenOccurrence(queries, scheduleId);
  if (!dueAt) return false;
  const [open] = await queries.query<{ id: string }>(
    'select id from attempts where schedule_id = $1 and due_at = $2 and result is null',
    [scheduleId, dueAt],
  );
  const known = open && open.id === latest?.id ? latest : undefined;
  if (known?.isLaunched) return false;
  if (open) {
    const { permanentReason, detail } = known?.failure ?? {};
    await queries.query(
      `update attempts set result = 'not_started', reason = $2, detail = $3 where id = $1`,
      permanentReason
        ? [open.id, permanentReason, detail]
        : [open.id, 'deleted', 'the schedule was deleted before the command was started'],
    );
  }
  await endWithoutFurtherAttempt(queries, { scheduleId, dueAt, reason: 'deleted', now });
  return open !== undefined;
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
