import type { Queries } from './db/database.ts';
import { countDueTimes } from './due-times.ts';
import { findSkippedRange } from './gaps.ts';
import { dueRule, type Schedule } from './schedules.ts';

/** Why due times are skipped. */
export type SkipRule =
  | { readonly reason: 'newer_due_time_accepted'; readonly acceptedDueAt: Date }
  | {
      readonly reason: 'paused';
      readonly pausedAt: Date;
      /** Null for due times that had already passed, but were not accepted before the pause. */
      readonly resumedAt: Date | null;
    }
  | { readonly reason: 'deleted' };

/** The occurrence before a due time. */
export interface PreviousOccurrence {
  readonly dueAt: Date;
  /**
   * It was certainly unfinished until this time. When exactly its end was saved is not known. Null:
   * still unfinished, or nothing is known.
   */
  readonly unfinishedUntil: Date | null;
}

/** The accepted due time that has not ended. */
export async function findOpenOccurrence(
  queries: Queries,
  scheduleId: string,
): Promise<Date | undefined> {
  const [occurrence] = await queries.query<{ dueAt: Date }>(
    'select due_at as "dueAt" from occurrences where schedule_id = $1 and outcome is null',
    [scheduleId],
  );
  return occurrence?.dueAt;
}

/**
 * The occurrence to name for all due times that the next decision is about: the one that was
 * unfinished at the decision before. Otherwise nothing is known about these due times.
 */
export async function findPrevious(queries: Queries, scheduleId: string): Promise<Date | null> {
  const [schedule] = await queries.query<{ dueAt: Date | null }>(
    'select unfinished_due_at as "dueAt" from schedules where id = $1',
    [scheduleId],
  );
  return schedule?.dueAt ?? null;
}

/**
 * Saves all undecided due times before a moment as skipped, one entry for each decision. Returns
 * their number, or 0 if they still have to be counted.
 */
export async function saveSkipped(
  queries: Queries,
  schedule: Schedule,
  skip: {
    before: Date;
    decidedAt: Date;
    rule: SkipRule;
    /** The due time of the occurrence to name. */
    previous: Date | null;
  },
): Promise<number> {
  const { before, decidedAt, rule, previous } = skip;
  const range = findSkippedRange(dueRule(schedule), { first: schedule.undecidedFrom, before });
  if (!range) return 0;
  const { first, last } = range;
  const after = new Date(first.getTime() - 1);
  const dueTimes = countDueTimes(dueRule(schedule), { after, upTo: last });
  await queries.query(
    `insert into skipped_ranges
         (schedule_id, first_due_at, last_due_at, due_times, previous_due_at, decided_at, reason,
          accepted_due_at, paused_at, resumed_at)
       values ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)`,
    [
      schedule.id,
      first,
      last,
      dueTimes,
      previous,
      decidedAt,
      rule.reason,
      rule.reason === 'newer_due_time_accepted' ? rule.acceptedDueAt : null,
      rule.reason === 'paused' ? rule.pausedAt : null,
      rule.reason === 'paused' ? rule.resumedAt : null,
    ],
  );
  // Not zero, but unknown: the counter adds it, if it can ever be counted.
  return dueTimes ?? 0;
}
