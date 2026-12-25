import { latestDueTime, nextDueTime, type DueRule } from './due-times.ts';

export interface DueRange {
  readonly first: Date;
  readonly last: Date;
}

/**
 * The due times that are skipped when a newer one is accepted, as one range for each circumstance:
 * those that passed while the earlier occurrence was unfinished, and those that passed after it.
 * `busyUntil` is the end of that occurrence, or null if there was none.
 */
export function findSkippedRanges(
  rule: DueRule,
  gap: { from: Date; accepted: Date; busyUntil: Date | null },
): DueRange[] {
  const { from, accepted, busyUntil } = gap;
  if (busyUntil === null || busyUntil <= from || busyUntil >= accepted) {
    return rangeBefore(rule, from, accepted);
  }
  const whileBusy = rangeBefore(rule, from, busyUntil);
  const firstAfter = nextDueTime(rule, new Date(busyUntil.getTime() - 1));
  return [...whileBusy, ...rangeBefore(rule, firstAfter, accepted)];
}

/** The due times from the first one up to, but not including, the end. */
function rangeBefore(rule: DueRule, first: Date, end: Date): DueRange[] {
  const last = first < end ? latestDueTime(rule, new Date(end.getTime() - 1)) : undefined;
  return last ? [{ first, last }] : [];
}
