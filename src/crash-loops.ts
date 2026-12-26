/**
 * What happens after the service has died again and again while commands were running (Q08, R3d).
 * Schedules that keep being interrupted wait longer and longer, and start one at a time. None of
 * this says who caused a crash, and nothing that is owed is ever dropped because of it.
 *
 * Only rules: no database and no clock. All moments and durations are in milliseconds.
 */

/** What is remembered about the interruptions of a schedule. */
export interface Trouble {
  /** Interruptions that count. From two on, the schedule is a suspect. */
  readonly strikes: number;
  /** All interruptions since its last success at the first attempt. Only to be shown. */
  readonly interruptions: number;
  readonly since: number | null;
  readonly lastInterruptedAt: number | null;
  /** How long its last interrupted attempt had been running. */
  readonly lastRunMs: number | null;
  /** From then on, it does not wait for other suspects any more. */
  readonly deadline: number | null;
  /** Nothing of it starts before, except for a planned retry. */
  readonly heldUntil: number | null;
}

/** From its start to its last sign of life. */
export interface ServiceLife {
  readonly beganAt: number;
  readonly seenAt: number;
}

/** What the rules need to know besides the schedule itself. */
export interface Circumstances {
  /** All lives of the service since the trouble began, the present one included. Oldest first. */
  readonly lives: readonly ServiceLife[];
  /** The longest time limit of an active schedule. */
  readonly longestLimitMs: number;
  /** Until when other active schedules are held. */
  readonly othersHeldUntil: readonly number[];
}

/** A schedule that owes a start. */
export interface Candidate {
  readonly trouble: Trouble;
  /** Its last attempt has failed, so a planned retry is next. */
  readonly isRetry: boolean;
}

const FIRST_WAIT_MS = 5_000;
const LONGEST_WAIT_MS = 25_000;
/** Waits from this one on end together with those of others, if that is earlier. */
const LONG_WAIT_MS = 10_000;
/** Time for the start itself, taken off the deadline. */
const START_MS = 500;
/** A wait ends so much before the deadline. */
const BEFORE_DEADLINE_MS = 4_500;
/** So long after the longest time limit without an interruption, the trouble is over. */
const CALM_MS = 15_000;

export function isSuspect({ strikes }: Trouble): boolean {
  return strikes >= 2;
}

/**
 * At the start of the service: the new state of all schedules whose commands were running when it
 * died. They are judged together. `now` is the start of the present life.
 */
export function judgeInterruptions<T extends { trouble: Trouble; startedAt: number }>(
  interrupted: readonly T[],
  { diedAt, now, ...circumstances }: Circumstances & { diedAt: number; now: number },
): Map<T, Trouble> {
  const suspects = interrupted
    .filter(({ trouble }) => isSuspect(trouble))
    .sort((one, other) => one.startedAt - other.startedAt);
  const [first, second] = suspects;
  // Whoever ran longest without bringing the service down is the least likely cause.
  const spared = first && second && first.startedAt < second.startedAt ? first : undefined;
  const cap = longestWait(circumstances);

  return new Map(
    interrupted.map((one) => {
      const { trouble, startedAt } = one;
      const isCharged = suspects.length === 0 || (suspects.includes(one) && one !== spared);
      const strikes = trouble.strikes + (isCharged ? 1 : 0);
      const since = trouble.since ?? diedAt;
      const troubleMs = uptime(circumstances.lives, since, diedAt);
      const deadline = now + allowedDelay(troubleMs, circumstances) - START_MS;
      let heldUntil = now;
      if (isCharged) {
        const end = align(now, waitAfter(strikes, troubleMs, cap), circumstances.othersHeldUntil);
        heldUntil = Math.min(Math.max(trouble.heldUntil ?? 0, end), deadline - BEFORE_DEADLINE_MS);
      }
      const changed = {
        strikes,
        interruptions: trouble.interruptions + 1,
        since,
        lastInterruptedAt: diedAt,
        lastRunMs: Math.max(0, diedAt - startedAt),
        deadline,
        heldUntil: heldUntil > now ? heldUntil : null,
      };
      return [one, changed];
    }),
  );
}

/** After a due time was accepted: earlier trouble limits how long its first start may wait. */
export function afterAcceptance(
  trouble: Trouble,
  { now, couldStartAt, ...circumstances }: Circumstances & { now: number; couldStartAt: number },
): Trouble {
  if (trouble.since === null) return trouble;
  const delay = allowedDelay(pastTrouble(trouble, circumstances), circumstances);
  const deadline = couldStartAt + delay - START_MS;
  const { heldUntil } = trouble;
  const isHeld = heldUntil !== null && heldUntil > now;
  return {
    ...trouble,
    deadline,
    heldUntil: isHeld ? Math.min(heldUntil, deadline - BEFORE_DEADLINE_MS) : heldUntil,
  };
}

/**
 * After a success. Only one at the first attempt proves something. After a recovery, the next due
 * time runs the same command, and that can bring the service down again.
 */
export function afterSuccess(
  trouble: Trouble,
  {
    endedAt,
    isFirstAttempt,
    ...circumstances
  }: Circumstances & { endedAt: number; isFirstAttempt: boolean },
): Trouble {
  const { since, strikes, lastInterruptedAt } = trouble;
  if (since === null || lastInterruptedAt === null) return trouble;
  if (isFirstAttempt) {
    const calmMs = uptime(circumstances.lives, lastInterruptedAt, endedAt);
    const isOver = calmMs >= circumstances.longestLimitMs + CALM_MS;
    const cleared = { ...trouble, strikes: 0, interruptions: 0, heldUntil: null };
    return isOver ? { ...cleared, since: null, lastRunMs: null } : cleared;
  }
  const wait = waitAfter(strikes, pastTrouble(trouble, circumstances), longestWait(circumstances));
  if (wait < LONG_WAIT_MS) return trouble;
  const end = align(endedAt, wait, circumstances.othersHeldUntil);
  return { ...trouble, heldUntil: Math.max(trouble.heldUntil ?? 0, end) };
}

/** A resume is the decision of a person. It ends every wait, also the one for other suspects. */
export function afterResume(trouble: Trouble, now: number): Trouble {
  return { ...trouble, heldUntil: null, deadline: now };
}

/** Whether its wait goes on. A retry has a planned time of its own. */
export function isHeld({ trouble, isRetry }: Candidate, now: number): boolean {
  return trouble.heldUntil !== null && now < trouble.heldUntil && !isRetry;
}

/** Whether it has to wait as long as another suspect is running. */
export function waitsForOthers({ trouble, isRetry }: Candidate, now: number): boolean {
  return isSuspect(trouble) && now < (trouble.deadline ?? Infinity) && !isRetry;
}

/**
 * Who of those that owe a start may start now, in the same order. Suspects start one at a time,
 * the one with the shortest last run first.
 */
export function chooseStarts<T extends Candidate>(
  owed: readonly T[],
  { now, isSuspectRunning }: { now: number; isSuspectRunning: boolean },
): T[] {
  const ready = owed.filter((one) => !isHeld(one, now));
  const suspects = ready.filter(({ trouble }) => isSuspect(trouble));
  const [next] = suspects.toSorted(({ trouble: one }, { trouble: other }) => {
    return (
      roundRun(one) - roundRun(other) ||
      (one.deadline ?? Number.MAX_SAFE_INTEGER) - (other.deadline ?? Number.MAX_SAFE_INTEGER) ||
      other.strikes - one.strikes
    );
  });
  // One that does not wait for others starts now, so nobody else may.
  const isTurnFree = !isSuspectRunning && suspects.every((one) => waitsForOthers(one, now));
  return ready.filter((one) => !waitsForOthers(one, now) || (isTurnFree && one === next));
}

function roundRun({ lastRunMs }: Trouble): number {
  return Math.round((lastRunMs ?? Number.MAX_SAFE_INTEGER) / 10);
}

/** 0, 0, 5, 10, 20 s and so on. At most 25 s, or as long as the trouble lasts. */
function waitAfter(strikes: number, troubleMs: number, cap: number): number {
  if (strikes <= 2) return 0;
  return Math.min(FIRST_WAIT_MS * 2 ** (strikes - 3), cap, Math.max(LONGEST_WAIT_MS, troubleMs));
}

function longestWait({ longestLimitMs }: Pick<Circumstances, 'longestLimitMs'>): number {
  return Math.max(LONGEST_WAIT_MS, longestLimitMs + 10_000);
}

/** From the moment at which it could start, waits for others included. */
function allowedDelay(
  troubleMs: number,
  { longestLimitMs }: Pick<Circumstances, 'longestLimitMs'>,
): number {
  const longest = Math.max(LONGEST_WAIT_MS, longestLimitMs + 15_000);
  return Math.min(longest, Math.max(LONGEST_WAIT_MS, troubleMs));
}

function pastTrouble(
  { since, lastInterruptedAt }: Trouble,
  { lives }: Pick<Circumstances, 'lives'>,
): number {
  return since === null || lastInterruptedAt === null ? 0 : uptime(lives, since, lastInterruptedAt);
}

/** The end of a wait. A long one ends together with the latest of the others that ends before it. */
function align(from: number, wait: number, othersHeldUntil: readonly number[]): number {
  const end = from + wait;
  if (wait < LONG_WAIT_MS) return end;
  const earlier = othersHeldUntil.filter((other) => other > from + LONG_WAIT_MS && other < end);
  return earlier.length > 0 ? Math.max(...earlier) : end;
}

/** How much of this time the service was there. */
function uptime(lives: readonly ServiceLife[], from: number, until: number): number {
  if (until <= from) return 0;
  let time = until - from;
  for (const [index, { beganAt }] of lives.entries()) {
    const previous = lives[index - 1];
    if (!previous) continue;
    time -= Math.max(0, Math.min(until, beganAt) - Math.max(from, previous.seenAt));
  }
  return time;
}
