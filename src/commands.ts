import { spawn, type ChildProcess, type StdioOptions } from 'node:child_process';
import { once } from 'node:events';
import { openOutput, type Output } from './output.ts';
import type { ProcessEnd, Launch } from './runs.ts';

const DEFAULT_PATH = '/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin';
/** Where commands run that ask for no directory. All of them can write there. */
const DEFAULT_DIRECTORY = '/data';
/** The only group of every command, for folders that several schedules share. */
const GROUP = 20_000;

export interface ShellOptions {
  userNumber: number;
  /** The most processes and threads that this user may have, or null for the clean-up. */
  processLimit: number | null;
  workingDirectory?: string;
  env?: Readonly<Record<string, string>>;
  stdio?: StdioOptions;
}

/**
 * The only place that starts a shell, always as another user without any rights. Returns as soon as
 * the operating system has created the process, and fails if that is not possible.
 */
export async function startShell(command: string, options: ShellOptions): Promise<ChildProcess> {
  const { userNumber, processLimit, workingDirectory = '/', env = {}, stdio = 'ignore' } = options;
  // The shell sets the limit for itself and then becomes the command. A limit for the whole
  // container would also stop the clean-up. New files can be changed by the common group.
  // If memory runs out, Linux should rather end a command than the service. That only makes it more
  // likely: a command can lower its score again, and a healthy one can be ended for another.
  const args =
    processLimit === null
      ? ['-c', command]
      : [
          '-c',
          'umask 002; echo 1000 > /proc/self/oom_score_adj; ulimit -p "$1" && exec /bin/sh -c "$2"',
          'sh',
          `${processLimit}`,
          command,
        ];
  const child = spawn('/bin/sh', args, {
    cwd: workingDirectory,
    env: { PATH: DEFAULT_PATH, ...env },
    stdio,
    uid: userNumber,
    gid: GROUP,
    // A session of its own, so that it cannot reach the terminal or process group of the service.
    detached: true,
  });
  await once(child, 'spawn');
  // From now on, an error can only come from sending a signal. The end is reported either way.
  child.on('error', () => undefined);
  return child;
}

export interface RunningCommand {
  readonly processId: number | undefined;
  readonly startedAt: Date;
  readonly end: Promise<ProcessEnd>;
  /** Follows the end after a short wait. Never fails. */
  readonly output: Promise<Output>;
}

/** Undefined if `mayStart` says no directly before the process would be created. */
export async function startCommand(
  { schedule, dueAt }: Launch,
  processLimit: number,
  mayStart: () => boolean,
): Promise<RunningCommand | undefined> {
  const dueTime = dueAt.toISOString();
  const output = await openOutput();
  // From here to the launch, nothing may be waited for.
  if (!mayStart()) {
    output.closeWriteEnds();
    await output.finish();
    return undefined;
  }
  // Before the launch, so that a command never seems to have started later or taken less than it did.
  const startedAt = new Date();
  const start = performance.now();
  const child = await startShell(schedule.command, {
    userNumber: schedule.userNumber,
    processLimit,
    workingDirectory: schedule.workingDirectory ?? DEFAULT_DIRECTORY,
    env: {
      ...schedule.env,
      SCHEDULER_IDEMPOTENCY_KEY: `${schedule.id}/${dueTime}`,
      SCHEDULER_DUE_TIME: dueTime,
    },
    stdio: ['ignore', ...output.writeEnds],
  })
    .finally(() => output.closeWriteEnds())
    .catch(async (error: unknown) => {
      await output.finish();
      throw error;
    });
  // From here on nothing may fail: the command runs.
  const exit = waitForExit(child);
  return {
    processId: child.pid,
    startedAt,
    end: exit.then(({ exitCode, signal }) => {
      const durationMs = Math.round(performance.now() - start);
      return { endedAt: new Date(), durationMs, exitCode, signal };
    }),
    output: exit.then(() => output.finish()),
  };
}

/** Not 'close': that would wait for every process that still holds the output open. */
export async function waitForExit(
  child: ChildProcess,
): Promise<{ exitCode: number | null; signal: string | null }> {
  if (child.exitCode === null && child.signalCode === null) await once(child, 'exit');
  return { exitCode: child.exitCode, signal: child.signalCode };
}
