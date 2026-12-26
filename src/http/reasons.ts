import type { WaitingReason } from '../engine.ts';
import type { Attempt, OccurrenceEntry } from '../history.ts';
import type { LaunchFailureReason } from '../launch-failures.ts';
import { findCause } from '../runs.ts';
import type { SkipRule } from '../skipped.ts';

// Every reason that the API gives for a status: a fixed code for programs and a sentence for
// people. The sentence never claims more than the code.

export interface Reason<Code extends string> {
  readonly reason: Code;
  readonly detail: string;
}

type Explained<Code extends string> = Reason<Code> | { reason: null; detail: null };

const NO_REASON = { reason: null, detail: null } as const;

export function explainAttempt({
  result,
  end,
  reason,
  detail,
}: Attempt): Explained<
  | LaunchFailureReason
  | 'deleted'
  | 'interrupted_cause_unknown'
  | 'exit_code'
  | 'signal'
  | 'time_limit'
> {
  if (result === 'not_started' && reason && detail) return { reason, detail };
  if (result === 'interrupted') {
    return {
      reason: 'interrupted_cause_unknown',
      detail:
        'no result was saved before the service ended. Why is unknown, and so is what the command did',
    };
  }
  if (result !== 'failed' || !end) return NO_REASON;
  const cause = findCause(end);
  if (cause === 'time_limit') {
    return { reason: cause, detail: 'the command was ended because it reached its time limit' };
  }
  return cause === 'signal'
    ? { reason: cause, detail: `the command was ended by ${end.signal}` }
    : { reason: 'exit_code', detail: `the command ended with exit code ${end.exitCode}` };
}

/** Why an occurrence has ended without a success. */
export function explainOccurrence({
  outcome,
  reason,
  attempts,
}: OccurrenceEntry): Explained<'deleted' | 'cannot_be_started' | 'no_retry_left'> {
  if (outcome === null || outcome === 'succeeded') return NO_REASON;
  if (reason === 'deleted') {
    return { reason, detail: 'the schedule was deleted, so no further attempt follows' };
  }
  return attempts.at(-1)?.result === 'not_started'
    ? { reason: 'cannot_be_started', detail: 'the last attempt could not be started' }
    : { reason: 'no_retry_left', detail: 'the last attempt failed and no retry is left' };
}

const WAITING = {
  last_run_not_cleaned_up: 'it is not confirmed that every process of the last run is gone',
  waits_after_interruptions: 'it waits after interruptions',
  decision_refused:
    'the database refuses to save the next decision. The log of the service says why',
  decision_timed_out:
    'the last decision was not saved in time. An earlier transaction still held the schedule, or its own took too long',
  no_place: 'all places are taken by other commands',
  cannot_be_started: 'the last try to start the command failed',
  start_not_confirmed: 'the launch is not confirmed',
  planned_time_not_reached: 'the planned time of the retry has not come yet',
  paused: 'the schedule is paused',
  unknown: 'the service knows no reason',
} as const;

export function explainWaiting({
  reason,
  detail,
}: {
  reason: WaitingReason['reason'] | 'planned_time_not_reached' | 'paused';
  detail?: string;
}): Reason<keyof typeof WAITING> {
  return {
    reason,
    detail: detail === undefined ? WAITING[reason] : `${WAITING[reason]}: ${detail}`,
  };
}

export function explainSkip(rule: SkipRule): Reason<SkipRule['reason']> {
  const { reason } = rule;
  if (reason === 'newer_due_time_accepted') {
    return { reason, detail: 'a newer due time had passed too and was accepted instead' };
  }
  if (reason === 'deleted') {
    return { reason, detail: 'the schedule was deleted before they were accepted' };
  }
  return rule.resumedAt === null
    ? { reason, detail: 'the schedule was paused before they were accepted' }
    : { reason, detail: 'the schedule was paused' };
}

const NO_OUTPUT = {
  waiting_to_start: 'the command has not been started yet',
  running: 'the command is still running',
  ended_not_saved: 'the command has ended, but its result is not saved yet',
  outdated: 'the attempt has ended while this answer was prepared',
  interrupted: 'the service ended before it could save the output',
  not_started: 'the command was never started',
} as const;

/** Why there is no output, by the state of the attempt. */
export function explainMissingOutput(
  state: keyof typeof NO_OUTPUT,
): Reason<keyof typeof NO_OUTPUT> {
  return { reason: state, detail: NO_OUTPUT[state] };
}

export const EXPIRED = {
  reason: 'newer_attempts_completed',
  detail: 'only the latest 100 completed attempts of a schedule keep their output',
} as const;
