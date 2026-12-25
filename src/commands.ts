import { spawn } from 'node:child_process';
import { once } from 'node:events';
import type { CommandEnd, Launch } from './runs.ts';

const DEFAULT_PATH = '/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin';

export interface RunningCommand {
  readonly end: Promise<CommandEnd>;
}

/**
 * The only place that starts a command. Returns as soon as the operating system has created its
 * process, and fails if that is not possible.
 */
export async function startCommand({ schedule, dueAt }: Launch): Promise<RunningCommand> {
  const dueTime = dueAt.toISOString();
  const child = spawn('/bin/sh', ['-c', schedule.command], {
    cwd: schedule.workingDirectory ?? '/',
    env: {
      PATH: DEFAULT_PATH,
      ...schedule.env,
      SCHEDULER_IDEMPOTENCY_KEY: `${schedule.id}/${dueTime}`,
      SCHEDULER_DUE_TIME: dueTime,
    },
    // Provisional, until Q10: the output is thrown away.
    stdio: 'ignore',
  });
  const startedAt = performance.now();
  // Not 'close': that would wait for every process that still holds the output open.
  const end = new Promise<CommandEnd>((resolve) => {
    child.once('exit', (exitCode, signal) => {
      const durationMs = Math.round(performance.now() - startedAt);
      resolve({ endedAt: new Date(), durationMs, exitCode, signal });
    });
  });
  await once(child, 'spawn');
  // After the start, an error can only come from sending a signal. The end is reported either way.
  child.on('error', () => undefined);
  return { end };
}
