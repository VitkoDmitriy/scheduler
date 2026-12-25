import type { FastifyInstance } from 'fastify';
import { z } from 'zod';
import { findCronProblem, isTimeZone } from '../cron.ts';
import type { CurrentAttempt, Engine, WaitingReason } from '../engine.ts';
import {
  NoUserNumberLeft,
  type Schedule,
  type ScheduleSettings,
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
import { findCause } from '../runs.ts';
import type { SkipRule } from '../skipped.ts';
import { RequestError } from './errors.ts';

// The only translation between HTTP and the rest of the service. The names are provisional (Q11).

/** About 30 years. Keeps every due time within what dates and the database can represent. */
const LONGEST_INTERVAL_SECONDS = 1_000_000_000;

/** Neither the database nor an operating system can pass on other text unchanged. */
const text = z
  .string()
  .refine(
    (value) => !value.includes('\0') && value.isWellFormed(),
    'must be valid text without NUL',
  );

const wholeNumber = (min: number, max: number) => {
  const error = `must be a whole number from ${min} to ${max}`;
  return z.number({ error }).int({ error }).min(min, { error }).max(max, { error });
};

const newSchedule = z
  .strictObject(
    {
      name: text.optional(),
      command: text.refine((value) => value.trim() !== '', 'must not be empty'),
      cron: text
        .superRefine((value, context) => {
          const message = findCronProblem(value);
          if (message !== undefined) context.addIssue({ code: 'custom', message });
        })
        .optional(),
      intervalSeconds: wholeNumber(1, LONGEST_INTERVAL_SECONDS).optional(),
      timezone: text
        .refine(
          isTimeZone,
          'must be UTC or the name of an IANA time zone with its area, for example Europe/Berlin',
        )
        .default('UTC'),
      env: z
        .record(
          z
            .string()
            .regex(/^[A-Za-z_][A-Za-z0-9_]*$/, 'must consist of letters, digits and _')
            .refine((name) => !name.startsWith('SCHEDULER_'), 'SCHEDULER_ belongs to the service'),
          text,
        )
        .default({}),
      workingDirectory: text
        .refine((value) => value.startsWith('/'), 'must be an absolute path')
        .optional(),
      retries: wholeNumber(0, 5).default(0),
      timeLimitSeconds: wholeNumber(1, 86_400).default(3_600),
    },
    { error: (issue) => (issue.code === 'invalid_type' ? 'must be a JSON object' : undefined) },
  )
  .refine(({ cron, intervalSeconds }) => (cron === undefined) !== (intervalSeconds === undefined), {
    error: 'exactly one of cron and intervalSeconds is needed',
  });

/** Query settings arrive as text. The cursor is the due time of the last entry that was shown. */
const historyPage = z.strictObject({
  limit: z.coerce.number().pipe(wholeNumber(1, 100)).default(20),
  cursor: z.iso.datetime({ error: 'must be the nextCursor of an earlier page' }).optional(),
});

export interface ScheduleServices {
  schedules: ScheduleStore;
  history: HistoryStore;
  engine: Engine;
}

export function registerScheduleRoutes(
  app: FastifyInstance,
  { schedules, history, engine }: ScheduleServices,
): void {
  const present = (schedule: Schedule) => presentSchedule(schedule, engine);
  const findSchedule = async (id: string): Promise<Schedule> => {
    const schedule = await schedules.find(id);
    if (!schedule) throw unknownSchedule(id);
    return schedule;
  };

  app.post('/schedules', async (request, reply) => {
    try {
      const schedule = await schedules.create(parseNewSchedule(request.body));
      return await reply.code(201).send(present(schedule));
    } catch (error) {
      if (error instanceof NoUserNumberLeft) {
        throw new RequestError(409, 'no_user_number_left', error.message);
      }
      throw error;
    }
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

function parseNewSchedule(body: unknown): ScheduleSettings {
  const settings = parse(newSchedule, body);
  return {
    ...settings,
    name: settings.name ?? null,
    cron: settings.cron ?? null,
    intervalSeconds: settings.intervalSeconds ?? null,
    workingDirectory: settings.workingDirectory ?? null,
  };
}

/** Returns the checked value or refuses the request and names every field that is wrong. */
function parse<T>(schema: z.ZodType<T>, value: unknown): T {
  const result = schema.safeParse(value);
  if (result.success) return result.data;
  const problems = result.error.issues.map(({ path, message }) =>
    [path.join('.') || 'request', message].join(': '),
  );
  throw new RequestError(400, 'invalid_request', problems.join('; '));
}

/** The database refuses to save the next decision, so the schedule stands still. The log says why. */
function presentRefusal(schedule: Schedule, engine: Engine) {
  const since = schedule.state === 'active' ? engine.findRefusedSince(schedule) : null;
  return since && { reason: 'decision_refused', since: since.toISOString() };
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
    blocked: blocked && { reason: blocked.reason, since: blocked.since.toISOString() },
    refusedDecision: presentRefusal(schedule, engine),
    // How often the service has ended while it was running. This says nothing about the cause.
    interruptions: trouble.interruptions,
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
  if (rule.reason === 'newer_due_time_accepted') {
    return { reason: rule.reason, acceptedDueAt: rule.acceptedDueAt.toISOString() };
  }
  if (rule.reason === 'deleted') return { reason: rule.reason };
  return {
    reason: rule.reason,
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
    // Why nothing followed, although another attempt was still possible.
    reason: entry.reason,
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
  const { until, ...reason }: Omit<WaitingReason, 'reason'> & { reason: string } =
    schedule.state === 'paused'
      ? { reason: 'paused' }
      : retry && retry.plannedAt > moment
        ? { reason: 'planned_time_not_reached' }
        : engine.explainWaiting(owed, isStartSaved);
  return {
    for: retry ? 'retry' : before === 'interrupted' ? 'recovery' : 'first_attempt',
    retry: retry && { number: retry.number, plannedAt: retry.plannedAt.toISOString() },
    detail: null,
    ...reason,
    // Only for a wait after interruptions, and only if its end is known.
    until: until?.toISOString() ?? null,
  };
}

function presentAttempt(attempt: Attempt, { moment, schedule }: History, engine: Engine) {
  const { id, number, result, reason, detail } = attempt;
  // A saved attempt without a result says nothing about a process. Only the engine knows that.
  const current =
    result === null
      ? engine.findAttemptAt(moment, { scheduleId: schedule.id, attemptId: id })
      : undefined;
  const startedAt = current ? current.launchedAt : attempt.startedAt;
  const end = current?.end ?? attempt.end;
  return {
    number,
    state: result ?? describeUnsaved(current),
    startedAt: result === 'not_started' ? null : (startedAt?.toISOString() ?? null),
    endedAt: end?.endedAt.toISOString() ?? null,
    durationMs: end?.durationMs ?? null,
    // Null also in the moment before it is known whether it was the time limit.
    endedBy: end && end.limitReached !== undefined ? findCause(end) : null,
    exitCode: end?.exitCode ?? null,
    signal: end?.signal ?? null,
    timeLimit: {
      seconds: schedule.timeLimitSeconds,
      reached: end?.limitReached ?? null,
      killed: end?.killWorked ?? null,
    },
    reason,
    detail,
  };
}

function describeUnsaved(attempt: CurrentAttempt | undefined) {
  // Its end was saved after the history was read, so this answer is older than what is known.
  if (!attempt) return 'outdated';
  if (!attempt.launchedAt) return 'waiting_to_start';
  return attempt.end ? 'ended_not_saved' : 'running';
}
