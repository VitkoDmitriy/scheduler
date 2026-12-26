import { isDeepStrictEqual } from 'node:util';
import { hasEnded, type ComposeProject, type Json } from '../integration/compose-project.ts';
import { RETRY_WAIT_MS } from './rules.ts';

/** Everything that is saved about the schedules, their due times and their attempts, as JSON. */
const SAVED = `select json_build_object(
  'schedules', (select json_agg(s) from schedules s),
  'occurrences', (select json_agg(o) from occurrences o),
  'attempts', (select json_agg(a order by number) from attempts a),
  'skipped', (select json_agg(r) from skipped_ranges r),
  'outputs', (select json_agg(json_build_object('attempt_id', attempt_id,
    'stdout', convert_from(stdout, 'UTF8'), 'stderr', convert_from(stderr, 'UTF8'),
    'stdout_truncated', stdout_truncated, 'stdout_incomplete', stdout_incomplete,
    'stderr_truncated', stderr_truncated, 'stderr_incomplete', stderr_incomplete)) from outputs)
)`;

/**
 * Compares what the service shows with what is saved: by schedule, due time and attempt number,
 * never by due time alone. Returns the differences. It says nothing about whether commands ran.
 */
export async function findDifferences(
  project: ComposeProject,
  shown: readonly { schedule: Json; entries: readonly Json[] }[],
): Promise<string[]> {
  const saved = JSON.parse(await project.sql(SAVED));
  const differences: string[] = [];
  const compare = (what: string, one: unknown, other: unknown) => {
    // Without the values: they can contain variables or output.
    if (!isDeepStrictEqual(one, other)) differences.push(`${what} ${differingKeys(one, other)}`);
  };

  const ids = (list: Json[]) => list.map(({ id }) => id).sort();
  compare('list of schedules', ids(shown.map(({ schedule }) => schedule)), ids(saved.schedules));
  const outputs = new Map<string, Json>(
    (saved.outputs ?? []).map((output: Json) => [output.attempt_id, output]),
  );
  const checks: (() => Promise<void>)[] = [];

  for (const { schedule, entries } of shown) {
    const own = (rows: Json[] | null) =>
      (rows ?? []).filter(({ schedule_id }) => schedule_id === schedule.id);
    const row = saved.schedules.find(({ id }: Json) => id === schedule.id) ?? {};
    compare(`schedule ${schedule.id}`, shownSchedule(schedule), savedSchedule(row));

    const occurrences = own(saved.occurrences);
    const attempts = own(saved.attempts);
    const findPrevious = (dueAt: string | null) => {
      if (dueAt === null) return null;
      const previous = occurrences.find(({ due_at }) => due_at === dueAt) ?? {};
      const failed = attempts.filter(
        ({ due_at, retry_planned }) => due_at === dueAt && retry_planned,
      );
      const failedAt = failed.map(({ ended_at }) => iso(ended_at));
      return { dueAt: iso(dueAt), until: iso(previous.unfinished_until), failedAt };
    };
    const savedEntries = [
      ...occurrences.map((one) => ({
        type: 'occurrence',
        waiting: savedWaiting(
          one,
          attempts.filter(({ due_at }) => due_at === one.due_at),
        ),
        dueAt: iso(one.due_at),
        acceptedAt: iso(one.accepted_at),
        outcome: one.outcome,
        isDeleted: one.reason === 'deleted',
        previous: findPrevious(one.previous_due_at),
        attempts: attempts.filter(({ due_at }) => due_at === one.due_at).map(savedAttempt),
      })),
      ...own(saved.skipped).map((one) => ({
        type: 'skipped',
        firstDueAt: iso(one.first_due_at),
        dueAt: iso(one.last_due_at),
        dueTimes: one.due_times,
        decidedAt: iso(one.decided_at),
        reason: one.reason,
        acceptedDueAt: iso(one.accepted_due_at),
        pausedAt: iso(one.paused_at),
        resumedAt: iso(one.resumed_at),
        previous: findPrevious(one.previous_due_at),
      })),
    ];
    const shownEntries = entries.map(shownEntry);
    const keys = (list: { type: string; dueAt: string | null }[]) =>
      list.map(({ type, dueAt }) => `${dueAt} ${type}`);
    // Also the order: the newest is first.
    compare(`entries of ${schedule.id}`, keys(shownEntries), keys(savedEntries).sort().reverse());
    for (const entry of shownEntries) {
      if (entry.type === 'skipped' && entry.dueTimes === null) {
        differences.push(`${schedule.id}, due ${entry.dueAt} is not counted yet`);
      }
      const one = savedEntries.find(
        ({ type, dueAt }) => type === entry.type && dueAt === entry.dueAt,
      );
      compare(`${schedule.id}, due ${entry.dueAt}`, entry, one);
    }

    for (const { id, due_at, number, result } of attempts) {
      checks.push(async () => {
        const path = `/schedules/${schedule.id}/history/${iso(due_at)}/attempts/${number}/output`;
        const { status, body } = await project.get(path);
        const output = outputs.get(id);
        const hasEndedItself = result === 'succeeded' || result === 'failed';
        const state = output ? 'available' : hasEndedItself ? 'expired' : 'unavailable';
        compare(
          `output of ${schedule.id}, due ${iso(due_at)}, attempt ${number}`,
          { status, state: body?.state, stdout: body?.stdout, stderr: body?.stderr },
          {
            status: 200,
            state,
            stdout: savedStream(output, 'stdout'),
            stderr: savedStream(output, 'stderr'),
          },
        );
      });
    }
  }
  const checkOneByOne = async () => {
    for (let check = checks.shift(); check; check = checks.shift()) await check();
  };
  await Promise.all(Array.from({ length: 8 }, checkOneByOne));
  return differences;
}

const iso = (time: string | null | undefined): string | null =>
  time ? new Date(time).toISOString() : null;

function shownSchedule(schedule: Json) {
  const { id, name, command, cron, intervalSeconds, timezone, env, workingDirectory } = schedule;
  const { retries, timeLimitSeconds, state, createdAt, pausedAt, deletedAt } = schedule;
  const { interruptions } = schedule;
  const settings = { name, command, cron, intervalSeconds, timezone, env, workingDirectory };
  const times = { createdAt, pausedAt, deletedAt };
  return { id, ...settings, retries, timeLimitSeconds, state, ...times, interruptions };
}

function savedSchedule(row: Json) {
  return {
    id: row.id,
    name: row.name,
    command: row.command,
    cron: row.cron,
    intervalSeconds: row.interval_seconds,
    timezone: row.timezone,
    env: row.env,
    workingDirectory: row.working_directory,
    retries: row.retries,
    timeLimitSeconds: row.time_limit_seconds,
    state: row.state,
    createdAt: iso(row.created_at),
    pausedAt: iso(row.paused_at),
    deletedAt: iso(row.deleted_at),
    interruptions: row.interruptions,
  };
}

function shownEntry(entry: Json) {
  const before = entry.circumstances.previousOccurrence;
  const previous = before && {
    dueAt: before.dueAt,
    until: before.unfinishedUntilAtLeast,
    failedAt: before.plannedRetries.map(({ failedAt }: Json) => failedAt),
  };
  if (entry.type === 'skipped') {
    const { firstDueAt, lastDueAt, dueTimes, decidedAt, rule } = entry;
    return {
      type: 'skipped',
      firstDueAt,
      dueAt: lastDueAt,
      dueTimes,
      decidedAt,
      reason: rule.reason,
      acceptedDueAt: rule.acceptedDueAt ?? null,
      pausedAt: rule.pausedAt ?? null,
      resumedAt: rule.resumedAt ?? null,
      previous,
    };
  }
  return {
    type: 'occurrence',
    dueAt: entry.dueAt,
    acceptedAt: entry.acceptedAt,
    waiting: entry.waiting && { for: entry.waiting.for, retry: entry.waiting.retry },
    outcome: hasEnded(entry) ? entry.state : null,
    isDeleted: entry.reason === 'deleted',
    previous,
    attempts: entry.attempts.map((attempt: Json) => {
      const { number, state, startedAt, endedAt, durationMs, exitCode, signal } = attempt;
      const { timeLimit, reason, detail } = attempt;
      const isStarted = state !== 'not_started' && state !== 'waiting_to_start';
      return {
        number,
        result: state === 'waiting_to_start' ? null : state,
        startedAt: isStarted ? startedAt : null,
        ...{ endedAt, durationMs, exitCode, signal },
        limitReached: timeLimit.reached,
        killWorked: timeLimit.killed,
        // The other reasons are not saved, but derived.
        notStarted: state === 'not_started' ? { reason, detail } : null,
      };
    }),
  };
}

/** What comes next is not saved. It follows from the attempts that have ended. */
function savedWaiting({ outcome }: Json, attempts: readonly Json[]) {
  if (outcome !== null) return null;
  const last = attempts.findLast(({ result }) => result !== null);
  if (last?.result !== 'failed') return { for: last ? 'recovery' : 'first_attempt', retry: null };
  const number = attempts.filter(({ result }) => result === 'failed').length;
  // Each wait is twice as long as the one before.
  const plannedAt = Date.parse(last.ended_at) + RETRY_WAIT_MS * 2 ** (number - 1);
  return { for: 'retry', retry: { number, plannedAt: new Date(plannedAt).toISOString() } };
}

function savedStream(output: Json | undefined, name: 'stdout' | 'stderr') {
  if (!output) return null;
  const text = output[name];
  const [truncated, incomplete] = [output[`${name}_truncated`], output[`${name}_incomplete`]];
  return { text, empty: text === '' && !incomplete, truncated, incomplete };
}

function savedAttempt(row: Json) {
  const isStarted = row.result !== 'not_started' && row.result !== null;
  return {
    number: row.number,
    result: row.result,
    startedAt: isStarted ? iso(row.started_at) : null,
    endedAt: iso(row.ended_at),
    durationMs: row.duration_ms,
    exitCode: row.exit_code,
    signal: row.signal,
    limitReached: row.limit_reached,
    killWorked: row.kill_worked,
    notStarted: row.result === 'not_started' ? { reason: row.reason, detail: row.detail } : null,
  };
}

function differingKeys(one: unknown, other: unknown): string {
  if (!one || !other || typeof one !== 'object' || typeof other !== 'object') return 'differs';
  const keys = new Set([...Object.keys(one), ...Object.keys(other)]);
  const value = (from: object, key: string) => (from as Record<string, unknown>)[key];
  const differing = [...keys].filter(
    (key) => !isDeepStrictEqual(value(one, key), value(other, key)),
  );
  return `differs in ${differing.slice(0, 5).join(', ')}`;
}
