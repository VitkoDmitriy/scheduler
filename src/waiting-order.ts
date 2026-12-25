/** An accepted occurrence that has not ended, as it is saved. */
export interface OpenOccurrence {
  readonly dueAt: Date;
  /** Shortly before the end of the occurrence before it was saved. */
  readonly previousEndedAt: Date | null;
  /** The start of its last attempt, if that was interrupted. */
  readonly interruptedAt: Date | null;
  /** The planned time of the retry that is next. */
  readonly retryAt: Date | null;
}

/**
 * Whoever has waited longest gets the next place. This follows from saved data and does not change
 * while a schedule waits, so it survives a restart and nobody waits forever.
 */
export function waitsSince(occurrence: OpenOccurrence): Date {
  const { dueAt, previousEndedAt, interruptedAt, retryAt } = occurrence;
  if (interruptedAt) return interruptedAt;
  if (retryAt) return retryAt;
  return previousEndedAt && previousEndedAt > dueAt ? previousEndedAt : dueAt;
}
