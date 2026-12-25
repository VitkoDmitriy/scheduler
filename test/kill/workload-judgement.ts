// Workload A of docs/evidence/q08-crash-loop/criterion-v7.1.md, with the limits decided there. They
// belong to one experiment and are no promise. This part only judges what a run has recorded, so
// that wrong histories can be given to it in a unit test. All times are in seconds, and everything
// is due at second 0.

/** From then on, nobody kills the service any more. */
export const WINDOW_S = 60;
const SPARE_S = 15;
/** Each result, however unlucky the order of the suspects is. */
export const HARD_LIMIT_S = 25;
/** The only one that may be missed, with a warning. A slow machine adds each restart to it. */
export const TARGET = { ledger: 'medium', seconds: 17 };
/** Fewer would not show the protection. Without it, 40 and 41 were measured. */
const CRASHES = { fewest: 5, most: 10 };
/** After the third, fourth and fifth interruption that counts against a schedule. */
const WAITS_S = [0, 0, 5, 10, 20];
/** From the start of what is owed after the last crash to its saved result. */
const COMPLETED_S = 5;
export const HEALTHY = [
  { ledger: 'fast', period: 2, seconds: 0.2, atLeast: { from: 26, until: 60, results: 14 } },
  { ledger: 'medium', period: 6, seconds: 2, atLeast: { from: 30, until: 56, results: 4 } },
  { ledger: 'long', period: 30, seconds: 10 },
];
export const CULPRIT = { ledger: 'culprit', period: 3, seconds: 2 };

/** What the answers have shown about one result. */
export interface Sight {
  /** When the first answer with the success was there. It was saved before. */
  seenAt: number;
  /** When the last question was asked that was answered without it. It was saved later. */
  missingAt: number;
  /** How many lines the ledger had when it was read after that first answer. */
  linesAtSuccess: number;
}

/** A line that a command has written at its start. */
export interface Start {
  readonly at: number;
  readonly due: number;
}

export interface Shown {
  readonly interruptions: number;
  readonly isSuspect: boolean;
  /** The shown end of its wait. */
  readonly until: number | null;
}

/** What `GET /schedules` said after a crash. */
export interface AfterCrash {
  readonly at: number;
  readonly answersAt: number;
  /** When the service decided about the interruption, by its log. The waits count from then on. */
  readonly decidedAt: number;
  readonly shown: ReadonlyMap<string, Shown>;
}

export type Entry =
  | {
      readonly type: 'occurrence';
      readonly due: number;
      readonly attempts: readonly {
        readonly state: string;
        /** By the service. For an interrupted one, the decision before the launch. */
        readonly startedAt: number;
      }[];
      readonly state: string;
    }
  | { readonly type: 'skipped'; readonly first: number; readonly last: number };

/** What was recorded about one schedule. */
export interface Recorded {
  readonly entries: readonly Entry[];
  /** By due time. Only what an answer has shown. */
  readonly sights: ReadonlyMap<number, Sight>;
  /** All lines of its ledger, which the service cannot see. */
  readonly starts: readonly Start[];
}

export interface Evidence {
  readonly crashes: readonly AfterCrash[];
  readonly schedules: ReadonlyMap<string, Recorded>;
  /** The due time that the crashing schedule owed after the last crash. */
  readonly owed: number;
}

export interface Judgement {
  readonly problems: readonly string[];
  /** Results of the target schedule that missed only the target. */
  readonly missedTarget: readonly string[];
  readonly slowest: ReadonlyMap<string, { results: number; seconds: number; limit: string }>;
  readonly waits: readonly string[];
}

/** From one moment on: in time only if an answer proves it. "Inconclusive" is a problem as well. */
function describeLate(sight: Sight, from: number, limit: number): string | undefined {
  const [seen, missing] = [sight.seenAt - from, sight.missingAt - from];
  if (seen <= limit) return undefined;
  const between = `saved between ${missing.toFixed(2)} and ${seen.toFixed(2)} s after it`;
  return missing > limit
    ? `${between}, the limit is ${limit} s`
    : `inconclusive: ${between}, the limit is ${limit} s`;
}

export function judge({ crashes, schedules, owed }: Evidence): Judgement {
  const problems: string[] = [];
  const check = (isMet: boolean, what: string) => {
    if (!isMet) problems.push(what);
  };
  const find = (ledger: string): Recorded => {
    const recorded = schedules.get(ledger);
    if (!recorded) throw new Error(`nothing was recorded about ${ledger}`);
    return recorded;
  };

  const { fewest, most } = CRASHES;
  check(
    crashes.length >= fewest && crashes.length <= most,
    `${crashes.length} crashes, not ${fewest} to ${most}`,
  );
  for (const [ledger, recorded] of schedules) judgeSuccesses(ledger, recorded, check);
  const missedTarget: string[] = [];
  const slowest = new Map<string, { results: number; seconds: number; limit: string }>();
  for (const healthy of HEALTHY) {
    const result = judgeHealthy(healthy, find(healthy.ledger), check);
    missedTarget.push(...result.missedTarget);
    slowest.set(healthy.ledger, result);
  }
  judgeNextStarts(crashes, find(CULPRIT.ledger), check);
  judgeShownWaits(crashes, schedules, check);
  const waits = judgeGrowth(crashes, schedules, check);
  judgeCompletion(find(CULPRIT.ledger), owed, check);
  return { problems, missedTarget, slowest, waits };
}

type Check = (isMet: boolean, what: string) => void;

/** A success needs a start in the file, and nothing of it starts after it was visible. */
function judgeSuccesses(ledger: string, { entries, sights, starts }: Recorded, check: Check): void {
  for (const entry of entries) {
    if (entry.type !== 'occurrence' || entry.state !== 'succeeded') continue;
    const { due } = entry;
    const { seenAt = Infinity, linesAtSuccess: lines = 0 } = sights.get(due) ?? {};
    // Never seen by the answers: in the window that is a problem of its own, and later it says nothing.
    if (seenAt === Infinity) continue;
    const isOwn = (start: Start) => start.due === due;
    const what = `${ledger}, due at ${due} s`;
    check(starts.slice(0, lines).some(isOwn), `${what}: a success without a start in the file`);
    const again = starts.slice(lines).filter(isOwn);
    check(again.length === 0, `${what}: started again at ${again[0]?.at} s, after its success`);
  }
}

function judgeHealthy(
  { ledger, period, seconds, atLeast }: (typeof HEALTHY)[number],
  { entries, sights }: Recorded,
  check: Check,
) {
  const isTarget = ledger === TARGET.ledger;
  const limit = isTarget ? HARD_LIMIT_S : SPARE_S + seconds;
  const missedTarget: string[] = [];
  const results = new Map<number, Sight>();
  for (const entry of entries) {
    if (entry.type !== 'occurrence' || entry.due >= WINDOW_S) continue;
    const { due, state } = entry;
    check(state === 'succeeded', `${ledger}, due at ${due} s: ${state}`);
    const nothing = { seenAt: Infinity, missingAt: due, linesAtSuccess: 0 };
    const sight = sights.get(due) ?? nothing;
    results.set(due, sight);
    const late = describeLate(sight, due, limit);
    check(!late, `${ledger}, due at ${due} s: ${late}`);
    const missed = isTarget && describeLate(sight, due, TARGET.seconds);
    if (missed) missedTarget.push(`due at ${due} s: ${missed}`);
  }
  const dueUntil = (from: number, until: number) =>
    Array.from({ length: Math.ceil(until / period) }, (_, index) => index * period).filter(
      (due) => due >= from,
    );
  const isSkipped = (due: number) =>
    entries.some((entry) => entry.type === 'skipped' && entry.first <= due && due <= entry.last);
  for (const due of dueUntil(0, WINDOW_S)) {
    check(results.has(due) !== isSkipped(due), `${ledger}, due at ${due} s: lost or both`);
  }

  const isShownBy = (due: number, second: number) =>
    (results.get(due)?.seenAt ?? Infinity) <= second;
  if (atLeast) {
    const counted = dueUntil(atLeast.from, atLeast.until);
    // What was saved later does not count, although it is in the history by now.
    const missing = counted.filter((due) => !isShownBy(due, WINDOW_S));
    const isTwoInARow = missing.some((due) => missing.includes(due + period));
    const saved = counted.length - missing.length;
    check(saved >= atLeast.results, `${ledger}: missing ${missing.join(', ')}`);
    check(!isTwoInARow, `${ledger}: two in a row are missing: ${missing.join(', ')}`);
  }

  // The limits for the first 40 s. Only what was certainly saved by then counts.
  const saved = [...results.values()]
    .filter(({ seenAt }) => seenAt <= 40)
    .sort((one, other) => one.seenAt - other.seenAt);
  const first = saved[0]?.seenAt ?? Infinity;
  check(first <= 25, `${ledger}: the first result at ${first} s`);
  for (const [due, sight] of results) {
    const late = due <= 15 && describeLate(sight, due, 25);
    check(!late, `${ledger}, due at ${due} s: ${late}`);
  }
  if (atLeast) {
    // From the earliest moment at which one can have been saved to the latest one of the next.
    const gaps = [...saved.map(({ seenAt }) => seenAt), 40].map(
      (time, index) => time - (saved[index - 1]?.missingAt ?? 0),
    );
    check(Math.max(...gaps) <= 25, `${ledger}: ${Math.max(...gaps)} s without a result`);
    const early = dueUntil(0, 40);
    check(saved.length >= Math.floor((early.length + 1) / 2), `${ledger}: ${saved.length} by 40`);
    const tail = early.filter((due) => due >= atLeast.from);
    const done = tail.filter((due) => isShownBy(due, 40));
    check(done.length >= tail.length - 1, `${ledger}: only ${done.join(', ')} by 40 s`);
  }
  return {
    missedTarget,
    results: results.size,
    seconds: Math.max(...[...results].map(([due, { seenAt }]) => seenAt - due)),
    limit: isTarget ? `${TARGET.seconds}, at most ${HARD_LIMIT_S}` : `${limit}`,
  };
}

/** The crashing schedule goes on in time, and with the same due time until that is completed. */
function judgeNextStarts(
  crashes: readonly AfterCrash[],
  { starts, sights }: Recorded,
  check: Check,
): void {
  const restarts = crashes.map((crash) => crash.answersAt - crash.at);
  for (const [index, crash] of crashes.entries()) {
    const [killed, next] = [starts[index], starts[index + 1]];
    const trouble = crash.at - (crashes[0]?.at ?? 0);
    const down = restarts.slice(0, index).reduce((sum, length) => sum + length, 0);
    const wait = (next?.at ?? Infinity) - crash.answersAt;
    const limit = Math.max(25, trouble - down);
    const what = `after crash ${index + 1}`;
    check(wait <= limit, `${what}: next start after ${wait} s, not ${limit} s`);
    if (!killed || !next || next.due === killed.due) continue;
    // Only if its result was saved before the kill. It can have been seen only after the next start.
    const sight = sights.get(killed.due);
    const isCompleted = sight && sight.seenAt < Infinity && sight.missingAt <= next.at;
    check(
      Boolean(isCompleted),
      `${what}: it goes on with ${next.due} s, but ${killed.due} s is still owed`,
    );
  }
}

/** Nothing starts before the end of a wait that was shown, unless another crash comes first. */
function judgeShownWaits(
  crashes: readonly AfterCrash[],
  schedules: Evidence['schedules'],
  check: Check,
): void {
  for (const [index, { decidedAt, shown }] of crashes.entries()) {
    const nextCrashAt = crashes[index + 1]?.at ?? Infinity;
    for (const [ledger, { until }] of shown) {
      if (until === null) continue;
      const { starts = [], entries = [] } = schedules.get(ledger) ?? {};
      // The first line of a command comes after its launch, so both have to be late enough.
      const attempts = entries.flatMap((entry) => {
        return entry.type === 'occurrence' ? entry.attempts : [];
      });
      const moments = [...starts.map(({ at }) => at), ...attempts.map((one) => one.startedAt)];
      const early = moments.find((at) => at > decidedAt && at < Math.min(until, nextCrashAt));
      const what = `${ledger}, after crash ${index + 1}`;
      check(early === undefined, `${what}: it waits until ${until} s, but started at ${early} s`);
    }
  }
}

/** The waits grow. Each counts from the moment at which the service decided about it. */
function judgeGrowth(
  crashes: readonly AfterCrash[],
  schedules: Evidence['schedules'],
  check: Check,
): string[] {
  const waits: string[] = [];
  let counted = 0;
  for (const [index, { at: killedAt, decidedAt, shown }] of crashes.entries()) {
    const before = crashes[index - 1]?.shown;
    const others = HEALTHY.map(({ ledger }) => ledger).filter((ledger) => {
      const earlier = before?.get(ledger);
      const { interruptions = 0 } = shown.get(ledger) ?? {};
      return earlier?.isSuspect && interruptions > earlier.interruptions;
    });
    const started = schedules.get(CULPRIT.ledger)?.starts[index]?.at ?? NaN;
    // The rule for several suspects: the one that has started first gets off.
    const later = others.filter((ledger) =>
      schedules.get(ledger)?.starts.some(({ at }) => at > started && at <= killedAt),
    );
    const until = shown.get(CULPRIT.ledger)?.until ?? null;
    const what = `the wait after crash ${index + 1}`;
    if (until === null && counted >= 2 && later.length > 0) {
      waits.push(`none, because ${later.join(' and ')} started later`);
      continue;
    }
    counted += 1;
    const wait = WAITS_S[counted - 1];
    if (wait === undefined) {
      waits.push(until === null ? 'none' : `until ${until.toFixed(1)} s`);
      continue;
    }
    if (wait === 0) {
      waits.push('0 s');
      check(until === null, `${what} is not 0 s`);
      continue;
    }
    if (until === null) {
      waits.push('none');
      check(false, `${what} is missing, it should be ${wait} s`);
      continue;
    }
    // Both are whole milliseconds.
    const isFull = Math.round((until - wait - decidedAt) * 1_000) === 0;
    // The rule for long waits: they end together with the one of somebody else, but not under 10 s.
    const together = HEALTHY.find(({ ledger }) => shown.get(ledger)?.until === until);
    const isShorter = wait > 10 && together && until >= killedAt + 10;
    waits.push(isFull ? `${wait} s` : `ends together with ${together?.ledger}`);
    check(isFull || Boolean(isShorter), `${what} ends at ${until} s, it should be ${wait} s`);
  }
  check(counted >= 3, `only ${counted} crashes counted against the culprit, so no wait was seen`);
  return waits;
}

/** What is owed after the last crash completes by itself. */
function judgeCompletion({ entries, sights, starts }: Recorded, owed: number, check: Check): void {
  const last = entries.find((entry) => entry.type === 'occurrence' && entry.due === owed);
  const sight = sights.get(owed);
  const start = starts.findLast(({ due }) => due === owed);
  if (last?.type !== 'occurrence' || !sight || !start) {
    check(false, `the last result, due at ${owed} s, was never seen`);
    return;
  }
  // The end of the command says nothing about when its result was saved.
  const late = describeLate(sight, start.at, COMPLETED_S);
  check(!late, `the last result, from its start: ${late}`);
  const states = last.attempts.map(({ state }) => state);
  const isRight = states.slice(0, -1).every((state) => state === 'interrupted');
  check(isRight && last.state === 'succeeded', `the last result: ${states.join(', ')}`);
}
