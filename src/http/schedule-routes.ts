import type { FastifyInstance } from 'fastify';
import { z } from 'zod';
import { nextDueTime } from '../due-times.ts';
import {
  dueRule,
  NoUserNumberLeft,
  type Schedule,
  type ScheduleSettings,
  type ScheduleStore,
} from '../schedules.ts';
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

export function registerScheduleRoutes(app: FastifyInstance, schedules: ScheduleStore): void {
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

  app.get<{ Params: { id: string } }>('/schedules/:id', async (request) => {
    const { id } = request.params;
    const schedule = z.guid().safeParse(id).success ? await schedules.find(id) : undefined;
    if (!schedule) throw new RequestError(404, 'not_found', `There is no schedule ${id}`);
    return present(schedule);
  });
}

function parseNewSchedule(body: unknown): ScheduleSettings {
  const result = newSchedule.safeParse(body);
  if (!result.success) {
    const problems = result.error.issues.map(({ path, message }) =>
      [path.join('.') || 'body', message].join(': '),
    );
    throw new RequestError(400, 'invalid_request', problems.join('; '));
  }
  const { cron: _refused, name, workingDirectory, ...settings } = result.data;
  return { ...settings, name: name ?? null, workingDirectory: workingDirectory ?? null };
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

function present(schedule: Schedule) {
  const { createdAt, ...rest } = schedule;
  return {
    ...rest,
    createdAt: createdAt.toISOString(),
    nextDueAt:
      schedule.state === 'active' ? nextDueTime(dueRule(schedule), new Date()).toISOString() : null,
  };
}
