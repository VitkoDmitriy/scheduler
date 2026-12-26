export type AttemptOutcome = 'succeeded' | 'failed' | 'timed_out' | 'interrupted' | 'not_started';

/** What has happened since the start of this process. Only for the metrics, no decision uses it. */
export class Counters {
  readonly attempts: Record<AttemptOutcome, number> = {
    succeeded: 0,
    failed: 0,
    timed_out: 0,
    interrupted: 0,
    not_started: 0,
  };
  recoveries = 0;
  retries = 0;
  skippedDueTimes = 0;

  add(other: Counters): void {
    for (const outcome of Object.keys(this.attempts) as AttemptOutcome[]) {
      this.attempts[outcome] += other.attempts[outcome];
    }
    this.recoveries += other.recoveries;
    this.retries += other.retries;
    this.skippedDueTimes += other.skippedDueTimes;
  }
}
