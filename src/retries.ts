const FIRST_WAIT_MS = 10_000;

/** A further attempt that the caller asked for, after a failure that is saved. */
export interface PlannedRetry {
  readonly number: number;
  readonly failedAt: Date;
  readonly plannedAt: Date;
}

/**
 * The retry that follows a failure, if the schedule asks for that many. Only the end of the failed
 * attempt and the number of failures so far decide about it, so it is the same after a restart.
 */
export function planRetry(failedAt: Date, failures: number): PlannedRetry {
  const wait = FIRST_WAIT_MS * 2 ** (failures - 1);
  return { number: failures, failedAt, plannedAt: new Date(failedAt.getTime() + wait) };
}
