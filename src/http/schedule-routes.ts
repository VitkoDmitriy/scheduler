import type { FastifyInstance } from 'fastify';
import { z } from 'zod';
import type { Blocked } from '../clean-up.ts';
import type { CurrentAttempt, Engine } from '../engine.ts';
import {
  NoUserNumberLeft,
  type Schedule,
  type ScheduleSettings,
  type ScheduleStore,
  upcomingDueTime,
} from '../schedules.ts';
import {
  findCause,
  type Attempt,
  type Awaiting,
  type HistoryEntry,
  type RunStore,
  type PreviousOccurrence,
} from '../runs.ts';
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

const newSchedule = z.strictObject(
  {
    name: text.optional(),
    command: text.refine((value) => value.trim() !== '', 'must not be empty'),
    cron: z.undefined({ error: 'cron is not supported yet, use intervalSeconds' }).optional(),
    intervalSeconds: wholeNumber(1, LONGEST_INTERVAL_SECONDS),
    timezone: text
      .refine(isTimeZone, 'must be the name of an IANA time zone, for example Europe/Berlin')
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
);

/** Query settings arrive as text. The cursor is the due time of the last entry that was shown. */
const historyPage = z.strictObject({
  limit: z.coerce.number().pipe(wholeNumber(1, 100)).default(20),
  cursor: z.iso.datetime({ error: 'must be the nextCursor of an earlier page' }).optional(),
});

export interface ScheduleServices {
  schedules: ScheduleStore;
  runs: RunStore;
  engine: Engine;
}

export function registerScheduleRoutes(
  app: FastifyInstance,
  { schedules, runs, engine }: ScheduleServices,
): void {
  const present = (schedule: Schedule) =>
    presentSchedule(schedule, engine.findBlocked(schedule.id));
  const findSchedule = async (id: string): Promise<Schedule> => {
    const schedule = isScheduleId(id) ? await schedules.find(id) : undefined;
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
    present(await findSchedule(request.params.id)),
  );

  app.get<{ Params: { id: string } }>('/schedules/:id/history', async (request) => {
    const { limit, cursor } = parse(historyPage, request.query);
    const { id } = request.params;
    const before = cursor === undefined ? null : new Date(cursor);
    // One more than asked for shows whether there is another page.
    const page = { limit: limit + 1, before };
    const history = isScheduleId(id) ? await runs.history(id, page) : undefined;
    if (!history) throw unknownSchedule(id);
    const { timeLimitSeconds, entries, awaiting } = history;
    const shown = entries.slice(0, limit);
    const last = entries.length > limit ? shown.at(-1) : undefined;
    return {
      // Newer than all entries, so it belongs to the first page only.
      awaiting: awaiting && before === null ? presentAwaiting(awaiting) : null,
      entries: shown.map((entry) => presentEntry(entry, { id, timeLimitSeconds }, engine)),
      nextCursor: last
        ? (last.type === 'occurrence' ? last.dueAt : last.lastDueAt).toISOString()
        : null,
    };
  });
}

function isScheduleId(id: string): boolean {
  return z.guid().safeParse(id).success;
}

function unknownSchedule(id: string): RequestError {
  return new RequestError(404, 'not_found', `There is no schedule ${id}`);
}

function parseNewSchedule(body: unknown): ScheduleSettings {
  const { cron: _refused, name, workingDirectory, ...settings } = parse(newSchedule, body);
  return { ...settings, name: name ?? null, workingDirectory: workingDirectory ?? null };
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

function isTimeZone(name: string): boolean {
  // Offsets such as +02:00 are accepted by Intl, but they are not names.
  if (!/^[A-Za-z]/.test(name)) return false;
  try {
    new Intl.DateTimeFormat('en', { timeZone: name });
    return true;
  } catch {
    return false;
  }
}

function presentSchedule(schedule: Schedule, blocked: Blocked | null) {
  const { userNumber: _user, undecidedFrom: _undecided, createdAt, ...shown } = schedule;
  return {
    ...shown,
    createdAt: createdAt.toISOString(),
    nextDueAt:
      schedule.state === 'active' ? upcomingDueTime(schedule, new Date()).toISOString() : null,
    blocked: blocked && { reason: blocked.reason, since: blocked.since.toISOString() },
  };
}

/**
 * What is known about the time when a due time passed. Null always means that nothing is known. A
 * due time after `unfinishedUntilAtLeast` may have passed while the previous occurrence was still
 * unfinished, or while the service was slow or down. That is unknown, so nothing is claimed.
 */
function presentCircumstances(previous: PreviousOccurrence | null) {
  return {
    previousOccurrence: previous && {
      dueAt: previous.dueAt.toISOString(),
      unfinishedUntilAtLeast: previous.unfinishedUntil?.toISOString() ?? null,
      plannedRetries: previous.plannedRetries.map(({ number, failedAt, plannedAt }) => ({
        number,
        failedAt: failedAt.toISOString(),
        plannedAt: plannedAt.toISOString(),
      })),
    },
  };
}

function presentAwaiting({ firstDueAt, lastDueAt, dueTimes, blockedBy }: Awaiting) {
  return {
    firstDueAt: firstDueAt.toISOString(),
    lastDueAt: lastDueAt.toISOString(),
    dueTimes,
    blockedBy: blockedBy?.toISOString() ?? null,
  };
}

type AttemptedSchedule = Pick<Schedule, 'id' | 'timeLimitSeconds'>;

function presentEntry(entry: HistoryEntry, schedule: AttemptedSchedule, engine: Engine) {
  if (entry.type === 'skipped') {
    return {
      type: entry.type,
      firstDueAt: entry.firstDueAt.toISOString(),
      lastDueAt: entry.lastDueAt.toISOString(),
      // Null: still being counted.
      dueTimes: entry.dueTimes,
      decidedAt: entry.acceptedAt.toISOString(),
      rule: {
        reason: 'newer_due_time_accepted',
        acceptedDueAt: entry.acceptedDueAt.toISOString(),
      },
      circumstances: presentCircumstances(entry.previous),
    };
  }
  const attempts = entry.attempts.map((attempt) => presentAttempt(attempt, schedule, engine));
  const last = attempts.at(-1)?.state;
  const isInProgress = last === 'running' || last === 'ended_not_saved' || last === 'outdated';
  const isWaiting = entry.outcome === null && !isInProgress;
  return {
    type: entry.type,
    dueAt: entry.dueAt.toISOString(),
    acceptedAt: entry.acceptedAt.toISOString(),
    circumstances: presentCircumstances(entry.previous),
    state: entry.outcome ?? (isWaiting ? 'waiting' : last),
    // What comes next and why it has not started.
    waiting: isWaiting ? presentWaiting(entry, schedule.id, engine) : null,
    attempts,
  };
}

function presentWaiting(
  { retry, attempts }: Extract<HistoryEntry, { type: 'occurrence' }>,
  scheduleId: string,
  engine: Engine,
) {
  // An attempt that could not be launched yet does not change why it is there.
  const before = attempts.findLast(({ result }) => result !== null)?.result;
  const isPlanned = retry !== null && retry.plannedAt > new Date();
  const isStartSaved = attempts.at(-1)?.result === null;
  return {
    for: retry ? 'retry' : before === 'interrupted' ? 'recovery' : 'first_attempt',
    retry: retry && { number: retry.number, plannedAt: retry.plannedAt.toISOString() },
    detail: null,
    ...(isPlanned
      ? { reason: 'planned_time_not_reached' }
      : engine.explainWaiting(scheduleId, isStartSaved)),
  };
}

function presentAttempt(attempt: Attempt, schedule: AttemptedSchedule, engine: Engine) {
  const { id, number, result, reason, detail } = attempt;
  // A saved attempt without a result says nothing about a process. Only the engine knows that.
  const current = result === null ? engine.findAttempt(schedule.id, id) : undefined;
  const startedAt = current ? current.launchedAt : attempt.startedAt;
  const end = current?.end ?? attempt.end;
  return {
    number,
    state: result ?? describeUnsaved(current),
    startedAt: result === 'not_started' ? null : (startedAt?.toISOString() ?? null),
    endedAt: end?.endedAt.toISOString() ?? null,
    durationMs: end?.durationMs ?? null,
    endedBy: end && findCause(end),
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
