/** Says when a schedule is due. The interval counts from the creation (provisional, until Q09). */
export interface DueRule {
  readonly start: Date;
  readonly intervalSeconds: number;
}

/** The first due time after the moment. A due time at the moment itself does not count. */
export function nextDueTime(rule: DueRule, after: Date): Date {
  return dueTime(rule, passed(rule, after) + 1);
}

/** The last due time up to and including the moment, or undefined if none has passed. */
export function latestDueTime(rule: DueRule, upTo: Date): Date | undefined {
  const count = passed(rule, upTo);
  return count === 0 ? undefined : dueTime(rule, count);
}

/** How many due times lie after the one moment and up to and including the other. */
export function countDueTimes(rule: DueRule, range: { after: Date; upTo: Date }): number {
  return Math.max(0, passed(rule, range.upTo) - passed(rule, range.after));
}

function dueTime(rule: DueRule, number: number): Date {
  return new Date(rule.start.getTime() + number * rule.intervalSeconds * 1000);
}

function passed(rule: DueRule, moment: Date): number {
  const elapsed = moment.getTime() - rule.start.getTime();
  return Math.max(0, Math.floor(elapsed / (rule.intervalSeconds * 1000)));
}
