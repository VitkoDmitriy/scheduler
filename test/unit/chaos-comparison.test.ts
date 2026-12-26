import assert from 'node:assert/strict';
import { describe, test } from 'node:test';
import { findDifferences } from '../chaos/comparison.ts';
import type { ComposeProject, Json } from '../integration/compose-project.ts';

// The chaos mode compares what the service shows with what is saved. Here the two do not fit.

const at = (seconds: number) => new Date(Date.UTC(2026, 0, 1, 0, 0, seconds)).toISOString();

const SCHEDULE = {
  ...{ id: 'a', name: 'one', command: 'false', cron: null, timezone: 'UTC', env: {} },
  ...{ retries: 1, state: 'paused', interruptions: 0 },
};

/** A paused schedule with a failure that is still owed its retry. */
function build() {
  const attempt = { number: 1, durationMs: 1_000, exitCode: 1, signal: null };
  const stream = { text: 'hello', empty: false, truncated: false, incomplete: false };
  const answers: Json = {
    entry: {
      type: 'occurrence',
      ...{ dueAt: at(10), acceptedAt: at(10), state: 'waiting', reason: null },
      circumstances: { previousOccurrence: null },
      waiting: { for: 'retry', reason: 'paused', retry: { number: 1, plannedAt: at(21) } },
      attempts: [
        {
          ...{ ...attempt, state: 'failed', startedAt: at(10), endedAt: at(11) },
          timeLimit: { reached: false, killed: false },
        },
      ],
    },
    output: { state: 'available', stdout: { ...stream }, stderr: { ...stream } },
  };
  const key = { schedule_id: 'a', due_at: at(10) };
  const saved: Json = {
    schedules: [
      {
        ...{ ...SCHEDULE, interval_seconds: 10, working_directory: null, time_limit_seconds: 5 },
        ...{ created_at: at(0), paused_at: at(12), deleted_at: null },
      },
    ],
    occurrences: [
      { ...key, accepted_at: at(10), outcome: null, reason: null, previous_due_at: null },
    ],
    attempts: [
      {
        ...{ ...key, id: 'x', number: 1, result: 'failed', started_at: at(10), ended_at: at(11) },
        ...{ duration_ms: 1_000, exit_code: 1, signal: null, retry_planned: true },
        ...{ limit_reached: false, kill_worked: false },
      },
    ],
    outputs: [
      {
        ...{ attempt_id: 'x', stdout: 'hello', stderr: 'hello' },
        ...{ stdout_truncated: false, stdout_incomplete: false },
        ...{ stderr_truncated: false, stderr_incomplete: false },
      },
    ],
  };
  return { answers, saved };
}

function compare(change: (all: ReturnType<typeof build>) => void): Promise<string[]> {
  const all = build();
  change(all);
  const project = {
    sql: async () => JSON.stringify(all.saved),
    get: async () => ({ status: 200, body: all.answers.output }),
  } as unknown as ComposeProject;
  const schedule = {
    ...{ ...SCHEDULE, intervalSeconds: 10, workingDirectory: null, timeLimitSeconds: 5 },
    ...{ createdAt: at(0), pausedAt: at(12), deletedAt: null },
  };
  return findDifferences(project, [{ schedule, entries: [all.answers.entry] }]);
}

describe('the comparison of the chaos mode', () => {
  test('finds nothing if everything fits', async () => {
    assert.deepEqual(await compare(() => undefined), []);
  });

  const WAITING = [`a, due ${at(10)} differs in waiting`];
  const OUTPUT = (stream: string) => [`output of a, due ${at(10)}, attempt 1 differs in ${stream}`];
  const cases: [string, string[], Parameters<typeof compare>[0]][] = [
    [
      'an owed retry is shown as a recovery',
      WAITING,
      ({ answers }) => (answers.entry.waiting = { for: 'recovery', retry: null }),
    ],
    [
      'an owed retry has another time',
      WAITING,
      ({ answers }) => (answers.entry.waiting.retry.plannedAt = at(20)),
    ],
    [
      'an owed retry has another number',
      WAITING,
      ({ answers }) => (answers.entry.waiting.retry.number = 2),
    ],
    [
      'an output is not shown as incomplete',
      OUTPUT('stdout'),
      ({ saved }) => (saved.outputs[0].stdout_incomplete = true),
    ],
    [
      'an output is shown as truncated',
      OUTPUT('stderr'),
      ({ answers }) => (answers.output.stderr.truncated = true),
    ],
  ];
  for (const [what, differences, change] of cases) {
    test(what, async () => assert.deepEqual(await compare(change), differences));
  }
});
