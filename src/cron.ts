import { Cron } from 'croner';

/** The text is kept and passed on exactly as given: another way to write it can be due otherwise. */
export interface CronRule {
  readonly cron: string;
  readonly timezone: string;
}

const ALLOWED =
  'must have five fields (minute, hour, day of month, month, day of week) ' +
  'with numbers, *, lists, ranges and steps only';

/** Only calculates. Without a function, the library starts nothing. */
export function readCron({ cron, timezone }: CronRule): Cron {
  // Fixed times run once when the clocks change, steps follow the clock.
  return new Cron(cron, { timezone, mode: '5-part', fixedTimeRule: 'no-wildcard' });
}

/** Why the expression is refused. The library reads it, we only refuse what we don't support. */
export function findCronProblem(cron: string): string | undefined {
  if (!/^[\d*,/ -]*$/.test(cron)) return ALLOWED;
  const fields = cron.trim().split(/ +/);
  // The library also knows six and seven fields and would say so.
  if (fields.length !== 5) return ALLOWED;
  const [, , dayOfMonth, , dayOfWeek] = fields;
  let next: Date | null;
  try {
    next = readCron({ cron, timezone: 'UTC' }).nextRun();
  } catch (error) {
    return `${ALLOWED}: ${(error as Error).message.replace(/^CronPattern: /, '')}`;
  }
  if (dayOfMonth !== '*' && dayOfWeek !== '*') {
    return 'must not restrict both the day of month and the day of week, one of them has to be *';
  }
  return next ? undefined : 'never happens';
}

/** `UTC` or a name like Europe/Berlin. Offsets and abbreviations would ignore changing clocks. */
export function isTimeZone(name: string): boolean {
  if (name === 'UTC') return true;
  if (!/^[A-Za-z_]+(\/[A-Za-z0-9_+-]+)+$/.test(name) || /^Etc\//i.test(name)) return false;
  try {
    new Intl.DateTimeFormat('en', { timeZone: name });
    return true;
  } catch {
    return false;
  }
}
