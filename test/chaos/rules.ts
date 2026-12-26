import { isDeepStrictEqual } from 'node:util';
import { hasEnded, type Json } from '../integration/compose-project.ts';
import type { LedgerLine } from './ledgers.ts';
import { rule } from './results.ts';

export const RETRY_WAIT_MS = 10_000;
/** Times are cut to whole milliseconds. */
const ROUNDING_MS = 5;

export interface Judged {
  readonly name: string;
  /** As the service shows it. */
  readonly schedule: Json;
  /** All entries, newest first, and the due times that are not decided yet. */
  readonly entries: readonly Json[];
  readonly awaiting: Json;
  readonly lines: readonly LedgerLine[];
  /** By the clock of the containers, read before `awaiting`. */
  readonly now: number;
  /** Gets what cannot be judged, with the reason. */
  readonly unclear: string[];
  /** Gets what has happened, not only been asked for. */
  readonly seen: Set<string>;
}

/** What must be true when nothing runs any more, as far as the history alone shows it. */
export function judgeHistory(judged: Judged): void {
  judgeDueTimes(judged);
  for (const [age, entry] of judged.entries.filter(isOccurrence).entries()) {
    judgeOccurrence(judged, entry, age === 0);
  }
}

/** To be called with the last confirmed state, for the answer that confirms it and at the end. */
export function judgeState(
  { id, name, state }: { id: string; name: string; state: string },
  shown: Json,
): void {
  const isRight = shown?.id === id && shown.state === state;
  rule('a confirmed change has happened', isRight, () => {
    return `${name}, ${id} is ${state}, but the answer shows ${shown?.id} as ${shown?.state}`;
  });
}

/**
 * Compares two answers about the same occurrence, `now` being the later one. Undefined means that it
 * is not in the history any more.
 */
export function judgeChange(name: string, earlier: Json, now: Json | undefined): void {
  const what = () => {
    const states = (entry: Json) => entry?.attempts?.map(({ state }: Json) => state).join(', ');
    const [before, after] = [earlier, now].map((entry) => `${entry?.state} (${states(entry)})`);
    return `${name}, due ${earlier.dueAt}: ${before}, then ${after}`;
  };
  const isKept = now?.type === 'occurrence' && now.acceptedAt === earlier.acceptedAt;
  rule('accepted once, and in the history for ever', isKept, what);
  const isSame = earlier.attempts.every((attempt: Json, index: number) => {
    return !isFinal(attempt) || isDeepStrictEqual(attempt, now?.attempts[index]);
  });
  const isEndKept = !hasEnded(earlier) || isDeepStrictEqual(earlier, now);
  rule('what has ended never changes', isSame && isEndKept, what);
}

const isFinal = ({ state }: Json): boolean => hasEnded({ state }) || state === 'interrupted';

const isOccurrence = ({ type }: Json): boolean => type === 'occurrence';

/** Every past due time is there exactly once: accepted, skipped or awaiting. */
function judgeDueTimes({ name, schedule, entries, awaiting, now }: Judged): void {
  const RULE = 'every past due time exactly once';
  const interval = schedule.intervalSeconds * 1_000;
  let next = Date.parse(schedule.createdAt) + interval;
  const parts = entries.map((entry) =>
    isOccurrence(entry) ? { firstDueAt: entry.dueAt, lastDueAt: entry.dueAt, dueTimes: 1 } : entry,
  );
  for (const { firstDueAt, lastDueAt, dueTimes } of [...parts.reverse(), awaiting ?? []].flat()) {
    const [first, last] = [Date.parse(firstDueAt), Date.parse(lastDueAt)];
    const what = () => `${name}, ${firstDueAt} to ${lastDueAt}, ${dueTimes} due times`;
    rule(RULE, first === next && last >= first && (last - first) % interval === 0, what);
    rule(RULE, dueTimes === (last - first) / interval + 1, what);
    next = last + interval;
  }
  const until = Math.min(now, Date.parse(schedule.deletedAt ?? '9999-01-01'));
  rule(RULE, next > until, () => `${name}, ${new Date(next).toISOString()} is missing`);
}

/** Starts and attempts match one to one. */
export function judgeStarts({ name, entries, lines, unclear, seen }: Judged): void {
  const RULE = 'starts and attempts one to one';
  const unmatched = new Set(lines.filter(({ event }) => event === 'start'));
  for (const { dueAt, attempts } of entries.filter(isOccurrence)) {
    for (const [index, attempt] of attempts.entries()) {
      const { number, state, reason } = attempt;
      // An attempt that was not started has no time. Then nothing may be left for it.
      const from = Date.parse(attempt.startedAt ?? '1970-01-01');
      const until = Date.parse(attempts[index + 1]?.startedAt ?? '9999-01-01');
      const own = [...unmatched].filter(
        ({ dueTime, time }) => dueTime === dueAt && time >= from && time < until,
      );
      const what = () => `${name}, due ${dueAt}, attempt ${number}, ${state}, ${own.length} starts`;
      const isKilledAtLimit =
        attempt.timeLimit?.reached && ['time_limit', 'signal'].includes(reason);
      if (own.length === 0 && isKilledAtLimit) {
        unclear.push(`${what()}: its limit may have come before its first line`);
        continue;
      }
      // The service can have died between the saving of the attempt and the start.
      const isRight =
        state === 'interrupted'
          ? own.length <= 1
          : own.length === (state === 'not_started' || state === 'waiting_to_start' ? 0 : 1);
      rule(RULE, isRight, what);
      for (const start of own) unmatched.delete(start);

      const end = lines.find(({ event, id }) => event !== 'start' && id === own[0]?.id)?.event;
      const RESULT = 'the result is the one of the command';
      if (reason === 'signal' && !end) {
        unclear.push(`${what()}: nobody has noted who sent the signal`);
      } else if (state === 'succeeded' || (state === 'failed' && reason !== 'time_limit')) {
        const expected =
          state === 'succeeded' ? 'ok' : reason === 'exit_code' ? 'failed' : 'signal';
        rule(RESULT, end === expected, () => `${what()}, ${reason}, but ${end}`);
      }

      if (state === 'interrupted') seen.add('interruption');
      if (state === 'failed') seen.add('failed command');
      if (own[0] && attempts[index - 1]?.state === 'failed') seen.add('retry');
    }
  }
  const [left] = unmatched;
  rule(RULE, !left, () => `${name}, a start for ${left?.dueTime} without an attempt`);
}

function judgeOccurrence({ name, schedule }: Judged, entry: Json, isNewest: boolean): void {
  const { attempts } = entry;
  const states: string[] = attempts.map(({ state }: Json) => state);
  const what = () => `${name}, due ${entry.dueAt}, ${entry.state}: ${states.join(', ')}`;
  const allowed = schedule.retries + 1;
  let failures = 0;
  for (const [index, { kind, state, startedAt }] of attempts.entries()) {
    const previous = attempts[index - 1];
    rule('nothing after the last allowed failure', failures < allowed, what);
    // Whatever else came before, nothing may follow it.
    const FOLLOWS: Json = { failed: 'retry', interrupted: 'recovery' };
    const expected = previous ? FOLLOWS[previous.state] : 'first';
    const KIND = 'only a retry after a failure, and a recovery after an interruption';
    rule(KIND, kind === expected, () => `${what()}, attempt ${index + 1} is a ${kind}`);
    if (expected === 'retry' && startedAt) {
      // A line in the ledger before this time would belong to no attempt.
      const waited = Date.parse(startedAt) - Date.parse(previous.endedAt);
      const RETRY = 'a retry at least 10 s after the failure';
      rule(RETRY, waited >= RETRY_WAIT_MS - ROUNDING_MS, () => `${what()}, after ${waited} ms`);
    }
    if (state === 'failed') failures += 1;
  }
  // Interruptions don't count. So otherwise only the deletion ends an occurrence.
  const last = states.at(-1);
  const isDone = failures === allowed || last === 'succeeded' || last === 'not_started';
  if (!hasEnded(entry)) {
    rule('one occurrence after the other', isNewest, what);
    rule('an occurrence ends with its last attempt', !isDone, what);
    return;
  }
  const isSuccess = entry.state === 'succeeded';
  rule('a success needs a successful attempt', isSuccess === (last === 'succeeded'), what);
  rule('an owed retry or recovery comes', isDone || entry.reason === 'deleted', what);
}
