import type { FastifyInstance } from 'fastify';
import { z } from 'zod';
import { isSuspect } from '../crash-loops.ts';
import type { CurrentAttempt, Engine } from '../engine.ts';
import type { StreamTail } from '../output.ts';
import type { AttemptOutput } from '../outputs.ts';
import type { RequestKeys } from '../request-keys.ts';
import {
  createSchedules,
  type Schedule,
  type ScheduleStore,
  upcomingDueTime,
} from '../schedules.ts';
import {
  findAwaiting,
  type Attempt,
  type Awaiting,
  type History,
  type HistoryEntry,
  type HistoryStore,
  type OccurrenceEntry,
  type ShownPreviousOccurrence,
} from '../history.ts';
import type { SkipRule } from '../skipped.ts';
import { RequestError } from './errors.ts';
import { answerOnce } from './repeatable.ts';
import {
  parse,
  parseImport,
  parseNewSchedule,
  presentSettings,
  wholeNumber,
} from './schedule-input.ts';
import {
  EXPIRED,
  explainAttempt,
  explainMissingOutput,
  explainOccurrence,
  explainSkip,
  explainWaiting,
} from './reasons.ts';

// The only translation between HTTP and the rest of the service.

const LARGEST_IMPORT_BYTES = 1_048_576;

/** Query settings arrive as text. The cursor is the due time of the last entry that was shown. */
const historyPage = z.strictObject({
  limit: z.coerce.number().pipe(wholeNumber(1, 100)).default(20),
  cursor: z.iso.datetime({ error: 'must be the nextCursor of an earlier page' }).optional(),
});

/** An attempt is named by the due time and its number, as the history shows them. */
const attemptPath = z.strictObject({
  dueAt: z.iso.datetime({ error: 'must be the due time of an occurrence' }),
  number: z.coerce.number().pipe(wholeNumber(1, 1_000_000)),
});

export interface ScheduleServices {
  schedules: ScheduleStore;
  requestKeys: RequestKeys;
  history: HistoryStore;
  engine: Engine;
}

export function registerScheduleRoutes(
  app: FastifyInstance,
  { schedules, requestKeys, history, engine }: ScheduleServices,
): void {
  const present = (schedule: Schedule) => presentSchedule(schedule, engine);
  const findSchedule = async (id: string): Promise<Schedule> => {
    const schedule = await schedules.find(id);
    if (!schedule) throw unknownSchedule(id);
    return schedule;
  };

  app.post('/schedules', (request, reply) => {
    const settings = parseNewSchedule(request.body);
    return answerOnce(requestKeys, 'create_schedule', { request, reply }, async (queries) => {
      const [schedule] = await createSchedules(queries, [settings], 'active');
      if (!schedule) throw new Error('the database returned no schedule');
      return { status: 201, body: JSON.stringify(present(schedule)) };
    });
  });

  // Definitions only: no ID, state or history.
  app.get('/export', async () => ({
    version: 1,
    schedules: (await schedules.list()).map(presentSettings),
  }));

  app.post('/import', { bodyLimit: LARGEST_IMPORT_BYTES }, (request, reply) => {
    const settings = parseImport(request.body);
    return answerOnce(requestKeys, 'import', { request, reply }, async (queries) => {
      const created = await createSchedules(queries, settings, 'paused');
      return { status: 201, body: JSON.stringify({ ids: created.map(({ id }) => id) }) };
    });
  });

  app.get('/schedules', async () => ({ schedules: (await schedules.list()).map(present) }));

  app.get<{ Params: { id: string } }>('/schedules/:id', async (request) =>
    present(await findSchedule(readScheduleId(request.params.id))),
  );

  // These are answered only after the change is saved. Repeating them changes nothing.
  for (const request of ['pause', 'resume'] as const) {
    app.post<{ Params: { id: string } }>(`/schedules/:id/${request}`, async ({ params }) => {
      const id = readScheduleId(params.id);
      const schedule = await engine[request](id);
      if (!schedule) throw unknownSchedule(id);
      if (schedule.state === 'deleted') {
        throw new RequestError(409, 'schedule_deleted', `The schedule ${id} was deleted`);
      }
      return present(schedule);
    });
  }

  app.delete<{ Params: { id: string } }>('/schedules/:id', async ({ params }) => {
    const id = readScheduleId(params.id);
    const schedule = await engine.delete(id);
    if (!schedule) throw unknownSchedule(id);
    return present(schedule);
  });

  app.get<{ Params: { id: string } }>('/schedules/:id/history', async (request) => {
    const { limit, cursor } = parse(historyPage, request.query);
    const id = readScheduleId(request.params.id);
    const before = cursor === undefined ? null : new Date(cursor);
    // One more than asked for shows whether there is another page.
    const page = { limit: limit + 1, before };
    const found = await history.read(id, page);
    if (!found) throw unknownSchedule(id);
    const { schedule, entries } = found;
    const awaiting = before === null ? findAwaiting(found) : null;
    const shown = entries.slice(0, limit);
    const last = entries.length > limit ? shown.at(-1) : undefined;
    return {
      // Newer than all entries, so it belongs to the first page only.
      awaiting: awaiting && presentAwaiting(awaiting, schedule, engine),
      entries: shown.map((entry) => presentEntry(entry, found, engine)),
      nextCursor: last
        ? (last.type === 'occurrence' ? last.dueAt : last.lastDueAt).toISOString()
        : null,
    };
  });

  app.get<{ Params: { id: string; dueAt: string; number: string } }>(
    '/schedules/:id/history/:dueAt/attempts/:number/output',
    async (request) => {
      const { id: givenId, ...params } = request.params;
      const id = readScheduleId(givenId);
      const { dueAt, number } = parse(attemptPath, params);
      const attempt = { scheduleId: id, dueAt: new Date(dueAt), number };
      const found = await history.readOutput(attempt);
      if (!found) {
        const message = `Schedule ${id} has no attempt ${number} for ${dueAt}`;
        throw new RequestError(404, 'not_found', message);
      }
      return presentOutput(found, engine.findAttempt(id, found.attemptId));
    },
  );
}

/**
 * Every ID in a path goes through here before it is used. PostgreSQL takes capital letters for the
 * same ID, but turns and attempts in memory are found by the exact text. So there is only one form.
 */
function readScheduleId(text: string): string {
  if (!z.guid().safeParse(text).success) throw unknownSchedule(text);
  return text.toLowerCase();
}

function unknownSchedule(id: string): RequestError {
  return new RequestError(404, 'not_found', `There is no schedule ${id}`);
}

/** The database refuses to save the next decision, so the schedule stands still. The log says why. */
function presentRefusal(schedule: Schedule, engine: Engine) {
  const since = schedule.state === 'active' ? engine.findRefusedSince(schedule) : null;
  return since && { ...explainWaiting({ reason: 'decision_refused' }), since: since.toISOString() };
}

function presentSchedule(schedule: Schedule, engine: Engine) {
  const {
    trouble,
    isRetryNext,
    userNumber: _user,
    undecidedFrom: _undecided,
    createdAt,
    pausedAt,
    deletedAt,
    ...shown
  } = schedule;
  const blocked = engine.findBlocked(schedule.id);
  const wait =
    schedule.state === 'active' && isRetryNext !== null
      ? engine.findInterruptionWait({ id: schedule.id, trouble, isRetry: isRetryNext })
      : undefined;
  return {
    ...shown,
    createdAt: createdAt.toISOString(),
    pausedAt: pausedAt?.toISOString() ?? null,
    deletedAt: deletedAt?.toISOString() ?? null,
    nextDueAt:
      schedule.state === 'active' ? upcomingDueTime(schedule, new Date()).toISOString() : null,
    blocked: blocked && { ...blocked, since: blocked.since.toISOString() },
    refusedDecision: presentRefusal(schedule, engine),
    // How many of its attempts were interrupted. This says nothing about the cause.
    interruptions: trouble.interruptions,
    // Interrupted repeatedly, so it waits and takes turns. Not every interruption counts for this.
    isSuspect: isSuspect(trouble),
    waitsAfterInterruptions: wait ? { until: wait.until?.toISOString() ?? null } : null,
  };
}

/**
 * What is known about the time when a due time passed. Null always means that nothing is known. A
 * due time after `unfinishedUntilAtLeast` may have passed while the previous occurrence was still
 * unfinished, or while the service was slow or down. That is unknown, so nothing is claimed.
 */
function presentCircumstances(previous: ShownPreviousOccurrence | null) {
  return {
    previousOccurrence: previous && {
      dueAt: previous.dueAt.toISOString(),
      // Null: it was still unfinished when they were skipped, and still is.
      unfinishedUntilAtLeast: previous.unfinishedUntil?.toISOString() ?? null,
      plannedRetries: previous.plannedRetries.map(({ number, failedAt, plannedAt }) => ({
        number,
        failedAt: failedAt.toISOString(),
        plannedAt: plannedAt.toISOString(),
      })),
    },
  };
}

function presentRule(rule: SkipRule) {
  const explained = explainSkip(rule);
  if (rule.reason === 'newer_due_time_accepted') {
    return { ...explained, acceptedDueAt: rule.acceptedDueAt.toISOString() };
  }
  if (rule.reason === 'deleted') return explained;
  return {
    ...explained,
    pausedAt: rule.pausedAt.toISOString(),
    // Null: they had passed before the pause and were not accepted yet.
    resumedAt: rule.resumedAt?.toISOString() ?? null,
  };
}

function presentAwaiting(
  { firstDueAt, lastDueAt, dueTimes, blockedBy }: Awaiting,
  schedule: Schedule,
  engine: Engine,
) {
  return {
    firstDueAt: firstDueAt.toISOString(),
    lastDueAt: lastDueAt.toISOString(),
    dueTimes,
    blockedBy: blockedBy?.toISOString() ?? null,
    // Then they are skipped by the resume.
    pausedAt: schedule.pausedAt?.toISOString() ?? null,
    refusedDecision: presentRefusal(schedule, engine),
  };
}

function presentEntry(entry: HistoryEntry, history: History, engine: Engine) {
  if (entry.type === 'skipped') {
    return {
      type: entry.type,
      firstDueAt: entry.firstDueAt.toISOString(),
      lastDueAt: entry.lastDueAt.toISOString(),
      // Null: not counted yet, or unknown.
      dueTimes: entry.dueTimes,
      decidedAt: entry.decidedAt.toISOString(),
      rule: presentRule(entry.rule),
      circumstances: presentCircumstances(entry.previous),
    };
  }
  const attempts = entry.attempts.map((attempt) => presentAttempt(attempt, history, engine));
  const last = attempts.at(-1)?.state;
  const isInProgress = last === 'running' || last === 'ended_not_saved' || last === 'outdated';
  const isWaiting = entry.outcome === null && !isInProgress;
  return {
    type: entry.type,
    dueAt: entry.dueAt.toISOString(),
    acceptedAt: entry.acceptedAt.toISOString(),
    circumstances: presentCircumstances(entry.previous),
    state: entry.outcome ?? (isWaiting ? 'waiting' : last),
    ...explainOccurrence(entry),
    // What comes next and why it has not started.
    waiting: isWaiting ? presentWaiting(entry, history, engine) : null,
    attempts,
  };
}

function presentWaiting(
  { retry, attempts }: OccurrenceEntry,
  { moment, schedule }: History,
  engine: Engine,
) {
  // An attempt that could not be launched yet does not change why it is there.
  const before = attempts.findLast(({ result }) => result !== null)?.result;
  const isStartSaved = attempts.at(-1)?.result === null;
  const owed = { id: schedule.id, trouble: schedule.trouble, isRetry: retry !== null };
  const { until, ...reason }: Parameters<typeof explainWaiting>[0] & { until?: Date | null } =
    schedule.state === 'paused'
      ? ({ reason: 'paused' } as const)
      : retry && retry.plannedAt > moment
        ? ({ reason: 'planned_time_not_reached' } as const)
        : engine.explainWaiting(owed, isStartSaved);
  return {
    for: retry ? 'retry' : before === 'interrupted' ? 'recovery' : 'first_attempt',
    retry: retry && { number: retry.number, plannedAt: retry.plannedAt.toISOString() },
    ...explainWaiting(reason),
    // Only for a wait after interruptions, and only if its end is known.
    until: until?.toISOString() ?? null,
  };
}

function presentAttempt(attempt: Attempt, { moment, schedule }: History, engine: Engine) {
  const { id, number, kind, result } = attempt;
  // A saved attempt without a result says nothing about a process. Only the engine knows that.
  const current =
    result === null
      ? engine.findAttemptAt(moment, { scheduleId: schedule.id, attemptId: id })
      : undefined;
  const startedAt = current ? current.launchedAt : attempt.startedAt;
  const end = current?.end ?? attempt.end;
  return {
    number,
    kind,
    state: result ?? describeUnsaved(current),
    startedAt: result === 'not_started' ? null : (startedAt?.toISOString() ?? null),
    endedAt: end?.endedAt.toISOString() ?? null,
    durationMs: end?.durationMs ?? null,
    exitCode: end?.exitCode ?? null,
    signal: end?.signal ?? null,
    timeLimit: {
      seconds: schedule.timeLimitSeconds,
      reached: end?.limitReached ?? null,
      killed: end?.killWorked ?? null,
    },
    ...explainAttempt(attempt),
  };
}

function presentOutput(
  { result, output }: AttemptOutput,
  current: CurrentAttempt | undefined,
): Record<string, unknown> {
  const nothing = { stdout: null, stderr: null };
  if (output) {
    const { stdout, stderr } = output;
    const streams = { stdout: presentStream(stdout), stderr: presentStream(stderr) };
    return { state: 'available', reason: null, detail: null, ...streams };
  }
  if (result === 'succeeded' || result === 'failed') {
    return { state: 'expired', ...EXPIRED, ...nothing };
  }
  const missing = explainMissingOutput(result ?? describeUnsaved(current));
  return { state: 'unavailable', ...missing, ...nothing };
}

function presentStream({ bytes, truncated, incomplete }: StreamTail) {
  return {
    // Whatever is not valid UTF-8 is replaced, for example a character that was cut in two.
    text: new TextDecoder('utf-8', { ignoreBOM: true }).decode(bytes),
    empty: bytes.length === 0 && !incomplete,
    truncated,
    incomplete,
  };
}

function describeUnsaved(attempt: CurrentAttempt | undefined) {
  // Its end was saved after the history was read, so this answer is older than what is known.
  if (!attempt) return 'outdated';
  if (!attempt.launchedAt) return 'waiting_to_start';
  return attempt.end ? 'ended_not_saved' : 'running';
}
