import { z } from 'zod';
import { findCronProblem, isTimeZone } from '../cron.ts';
import type { ScheduleSettings } from '../schedules.ts';
import { RequestError } from './errors.ts';

// What a client may send about schedules. A creation and an import are checked by the same code.

/** About 30 years. Keeps every due time within what dates and the database can represent. */
const LONGEST_INTERVAL_SECONDS = 1_000_000_000;

/** Neither the database nor an operating system can pass on other text unchanged. */
const text = z
  .string()
  .refine(
    (value) => !value.includes('\0') && value.isWellFormed(),
    'must be valid text without NUL',
  );

export const wholeNumber = (min: number, max: number) => {
  const error = `must be a whole number from ${min} to ${max}`;
  return z.number({ error }).int({ error }).min(min, { error }).max(max, { error });
};

export const newSchedule = z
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

const importedDocument = z.strictObject(
  { version: z.literal(1, { error: 'must be 1' }), schedules: z.array(newSchedule) },
  { error: (issue) => (issue.code === 'invalid_type' ? 'must be a JSON object' : undefined) },
);

export function parseNewSchedule(body: unknown): ScheduleSettings {
  return toSettings(parse(newSchedule, body));
}

/** The document of an export, in the same order. */
export function parseImport(body: unknown): ScheduleSettings[] {
  return parse(importedDocument, body).schedules.map(toSettings);
}

/** The opposite of `parseNewSchedule`: what has to be sent to create an equal schedule. */
export function presentSettings(settings: ScheduleSettings): z.input<typeof newSchedule> {
  const { name, command, cron, intervalSeconds, timezone, env } = settings;
  const { workingDirectory, retries, timeLimitSeconds } = settings;
  return {
    ...(name !== null && { name }),
    command,
    ...(cron !== null && { cron }),
    ...(intervalSeconds !== null && { intervalSeconds }),
    timezone,
    env,
    ...(workingDirectory !== null && { workingDirectory }),
    retries,
    timeLimitSeconds,
  };
}

function toSettings(input: z.output<typeof newSchedule>): ScheduleSettings {
  return {
    ...input,
    name: input.name ?? null,
    cron: input.cron ?? null,
    intervalSeconds: input.intervalSeconds ?? null,
    workingDirectory: input.workingDirectory ?? null,
  };
}

/** The first ones are enough to correct a request, and there can be thousands. */
const MOST_PROBLEMS = 20;

/** Returns the checked value or refuses the request and names what is wrong, at least the first ones. */
export function parse<T>(schema: z.ZodType<T>, value: unknown): T {
  const result = schema.safeParse(value);
  if (result.success) return result.data;
  const problems = result.error.issues.flatMap(({ path, message, ...issue }) =>
    issue.code === 'unrecognized_keys'
      ? issue.keys.map((key) => ({ path: [...path, key], message: 'is not known' }))
      : [{ path, message }],
  );
  const shown = problems
    .slice(0, MOST_PROBLEMS)
    .map(({ path, message }) => `${describePath(path) || 'request'}: ${message}`);
  const others = problems.length - shown.length;
  if (others > 0) shown.push(`and ${others} more`);
  const [field, ...otherFields] = new Set(problems.map(({ path }) => findField(path)));
  const single = otherFields.length === 0 ? field : undefined;
  throw new RequestError(400, 'invalid_request', shown.join('; '), single);
}

/** Undefined if the whole request is wrong. In an import, the entry belongs to the name. */
function findField(path: readonly PropertyKey[]): string | undefined {
  const depth = path[0] === 'schedules' && path.length > 1 ? 3 : 1;
  return describePath(path.slice(0, depth)) || undefined;
}

/** For example schedules[3].cron. */
function describePath(path: readonly PropertyKey[]): string {
  return path
    .map((part) => (typeof part === 'number' ? `[${part}]` : `.${String(part)}`))
    .join('')
    .replace(/^\./, '');
}
