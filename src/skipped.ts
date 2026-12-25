import type { Queries } from './db/database.ts';
import { countDueTimes, nextDueTime } from './due-times.ts';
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
  const occurrence = await findLatestOccurrence(queries, scheduleId);
  return occurrence?.isOpen ? occurrence.dueAt : undefined;
}

/**
 * The occurrence to name for all due times that the next decision is about: the latest one, if it
 * was unfinished at the decision before. Otherwise nothing is known about these due times.
 */
export async function findPrevious(
  queries: Queries,
  schedule: Schedule,
): Promise<Date | undefined> {
  const latest = await findLatestOccurrence(queries, schedule.id);
  if (!latest) return undefined;
  const { dueAt, unfinishedUntil, isOpen } = latest;
  if (isOpen) return dueAt;
  // Directly after its acceptance, it was unfinished in any case.
  const isNext =
    nextDueTime(dueRule(schedule), dueAt).getTime() === schedule.undecidedFrom.getTime();
  if (!schedule.pausedAt && isNext) return dueAt;
  const decidedBefore = schedule.pausedAt ?? schedule.undecidedFrom;
  return unfinishedUntil && unfinishedUntil >= decidedBefore ? dueAt : undefined;
}

async function findLatestOccurrence(
  queries: Queries,
  scheduleId: string,
): Promise<(PreviousOccurrence & { isOpen: boolean }) | undefined> {
  const [occurrence] = await queries.query<PreviousOccurrence & { isOpen: boolean }>(
    `select due_at as "dueAt", unfinished_until as "unfinishedUntil", outcome is null as "isOpen"
     from occurrences where schedule_id = $1 order by due_at desc limit 1`,
    [scheduleId],
  );
  return occurrence;
}

/** Saves all undecided due times before a moment as skipped, one entry for each decision. */
export async function saveSkipped(
  queries: Queries,
  schedule: Schedule,
  skip: {
    before: Date;
    decidedAt: Date;
    rule: SkipRule;
    /** The due time of the occurrence to name. */
    previous: Date | undefined;
  },
): Promise<void> {
  const { before, decidedAt, rule, previous } = skip;
  const range = findSkippedRange(dueRule(schedule), { first: schedule.undecidedFrom, before });
  if (!range) return;
  const { first, last } = range;
  const after = new Date(first.getTime() - 1);
  await queries.query(
    `insert into skipped_ranges
         (schedule_id, first_due_at, last_due_at, due_times, previous_due_at, decided_at, reason,
          accepted_due_at, paused_at, resumed_at)
       values ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)`,
    [
      schedule.id,
      first,
      last,
      countDueTimes(dueRule(schedule), { after, upTo: last }),
      previous,
      decidedAt,
      rule.reason,
      rule.reason === 'newer_due_time_accepted' ? rule.acceptedDueAt : null,
      rule.reason === 'paused' ? rule.pausedAt : null,
      rule.reason === 'paused' ? rule.resumedAt : null,
    ],
  );
}
