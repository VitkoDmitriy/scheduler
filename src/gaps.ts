import { latestDueTime, type DueRule } from './due-times.ts';

export interface DueRange {
  readonly first: Date;
  readonly last: Date;
}

/** The due times that one decision skips: from the first one up to, but not including, the end. */
export function findSkippedRange(
  rule: DueRule,
  { first, before }: { first: Date; before: Date },
): DueRange | undefined {
  const last = first < before ? latestDueTime(rule, new Date(before.getTime() - 1)) : undefined;
  return last && { first, last };
}
