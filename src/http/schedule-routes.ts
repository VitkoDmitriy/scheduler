import type { FastifyInstance } from 'fastify';
import { z } from 'zod';
import type { Blocked } from '../clean-up.ts';
import { nextDueTime } from '../due-times.ts';
import type { Engine, Obstacle } from '../engine.ts';
import {
  dueRule,
  NoUserNumberLeft,
  type Schedule,
  type ScheduleSettings,
  type ScheduleStore,
} from '../schedules.ts';
import type { Attempt, HistoryEntry, RunStore } from '../runs.ts';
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
    const schedule = z.guid().safeParse(id).success ? await schedules.find(id) : undefined;
    if (!schedule) throw new RequestError(404, 'not_found', `There is no schedule ${id}`);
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
    const { id } = await findSchedule(request.params.id);
    // One more than asked for shows whether there is another page.
    const entries = await runs.history(
      id,
      limit + 1,
      cursor === undefined ? null : new Date(cursor),
    );
    const page = entries.slice(0, limit);
    const last = entries.length > limit ? page.at(-1) : undefined;
    return {
      entries: page.map((entry) => presentEntry(entry, engine.findObstacle(id))),
      nextCursor: last
        ? (last.type === 'occurrence' ? last.dueAt : last.lastDueAt).toISOString()
        : null,
    };
  });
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
      schedule.state === 'active' ? nextDueTime(dueRule(schedule), new Date()).toISOString() : null,
    blocked: blocked && { reason: blocked.reason, since: blocked.since.toISOString() },
  };
}

function presentEntry(entry: HistoryEntry, obstacle: Obstacle | undefined) {
  if (entry.type === 'skipped') {
    return {
      type: entry.type,
      firstDueAt: entry.firstDueAt.toISOString(),
      lastDueAt: entry.lastDueAt.toISOString(),
      dueTimes: entry.dueTimes,
      acceptedDueAt: entry.acceptedDueAt.toISOString(),
    };
  }
  const last = entry.attempts.at(-1);
  const isWaiting = entry.outcome === null && last?.result !== null;
  return {
    type: entry.type,
    dueAt: entry.dueAt.toISOString(),
    acceptedAt: entry.acceptedAt.toISOString(),
    state: entry.outcome ?? (isWaiting ? 'waiting' : 'running'),
    // What comes next and why it has not started. An unknown reason is never replaced by a guess.
    waiting: isWaiting
      ? { for: last ? 'recovery' : 'first_attempt', reason: obstacle ?? 'unknown' }
      : null,
    attempts: entry.attempts.map(presentAttempt),
  };
}

function presentAttempt({ number, startedAt, result, end }: Attempt) {
  return {
    number,
    state: result ?? 'running',
    startedAt: startedAt.toISOString(),
    endedAt: end?.endedAt.toISOString() ?? null,
    durationMs: end?.durationMs ?? null,
    exitCode: end?.exitCode ?? null,
    signal: end?.signal ?? null,
  };
}
