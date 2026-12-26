import type { Counters } from '../counters.ts';
import type { WaitingWork } from '../engine.ts';

interface Metric {
  readonly name: string;
  readonly type: 'counter' | 'gauge';
  readonly help: string;
  /** Several values have different outcomes. Nothing here may ever name a schedule. */
  readonly values: number | Readonly<Record<string, number>>;
}

const SINCE_START = 'since the start of this service process';

/** Writes the text format of Prometheus. */
export function renderMetrics(state: {
  counters: Counters;
  places: { total: number; taken: number; blockedSchedules: number };
  /** Undefined if it is unknown. */
  waiting: WaitingWork | undefined;
  now: Date;
  isDatabaseUp: boolean;
}): string {
  const { counters, places, waiting, now, isDatabaseUp } = state;
  /** 0 if there is none. */
  const age = (since: Date | null | undefined) =>
    since ? Math.max(0, now.getTime() - since.getTime()) / 1_000 : 0;
  const metrics: Metric[] = [
    {
      name: 'scheduler_attempts_total',
      type: 'counter',
      help: `Ended attempts ${SINCE_START}. Those that reached their time limit are only in timed_out.`,
      values: counters.attempts,
    },
    {
      name: 'scheduler_recoveries_total',
      type: 'counter',
      help: `Commands started again after an interruption ${SINCE_START}.`,
      values: counters.recoveries,
    },
    {
      name: 'scheduler_retries_total',
      type: 'counter',
      help: `Commands started again after a failure ${SINCE_START}.`,
      values: counters.retries,
    },
    {
      name: 'scheduler_skipped_due_times_total',
      type: 'counter',
      help: `Skipped due times ${SINCE_START}. Only of gaps that are counted, so there can be more.`,
      values: counters.skippedDueTimes,
    },
    {
      name: 'scheduler_places',
      type: 'gauge',
      help: 'How many commands may run at the same time.',
      values: places.total,
    },
    {
      name: 'scheduler_places_taken',
      type: 'gauge',
      help: 'Places taken by a command, until its clean-up is confirmed.',
      values: places.taken,
    },
    ...(waiting
      ? [
          {
            name: 'scheduler_waiting_occurrences',
            type: 'gauge' as const,
            help: 'Accepted occurrences that could start now, but have no place.',
            values: waiting.forPlace.length,
          },
          {
            name: 'scheduler_oldest_waiting_seconds',
            type: 'gauge' as const,
            help: 'How long the first of them has been waiting. 0 if there is none.',
            values: age(waiting.forPlace[0]?.since),
          },
          {
            name: 'scheduler_suspects_waiting',
            type: 'gauge' as const,
            help: 'Schedules that wait because they were interrupted repeatedly.',
            values: waiting.suspects,
          },
          {
            name: 'scheduler_oldest_interrupted_seconds',
            type: 'gauge' as const,
            help: 'Since when the oldest unfinished interrupted occurrence is accepted. 0 if there is none.',
            values: age(waiting.oldestInterrupted),
          },
        ]
      : []),
    {
      name: 'scheduler_blocked_schedules',
      type: 'gauge',
      help: 'Schedules whose last command could not be cleaned up yet.',
      values: places.blockedSchedules,
    },
    {
      name: 'scheduler_database_up',
      type: 'gauge',
      help: 'Whether the database answers: 1 or 0.',
      values: isDatabaseUp ? 1 : 0,
    },
  ];
  return metrics.map(render).join('');
}

function render({ name, type, help, values }: Metric): string {
  const samples =
    typeof values === 'number'
      ? [`${name} ${values}`]
      : Object.entries(values).map(([outcome, value]) => `${name}{outcome="${outcome}"} ${value}`);
  return [`# HELP ${name} ${help}`, `# TYPE ${name} ${type}`, ...samples, ''].join('\n');
}
