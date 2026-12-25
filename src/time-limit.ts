import { setTimeout as sleep } from 'node:timers/promises';
import { isCertainlyAlive } from './clean-up.ts';
import { startShell, waitForExit, type RunningCommand } from './commands.ts';
import type { CommandEnd } from './runs.ts';

const KILL_AGAIN_AFTER_MS = 100;

/**
 * Waits for the end of a command. At its limit, all processes of its user are killed at once.
 *
 * A busy service notices an end late. The command can then have ended before its limit, although
 * the kill still finds something that it left behind. So its process is looked at before each kill.
 */
export async function waitWithinLimit(
  command: RunningCommand,
  { userNumber, seconds }: { userNumber: number; seconds: number },
): Promise<CommandEnd> {
  let isRunning = true;
  const end = command.end.finally(() => {
    isRunning = false;
  });
  const timer = new AbortController();
  const limit = sleep(seconds * 1_000, true, { signal: timer.signal }).catch(() => false);
  const isOverdue = await Promise.race([end.then(() => false), limit]);
  timer.abort();
  if (!isOverdue) return { ...(await end), limitReached: false, killWorked: false };

  let limitReached = false;
  let killWorked = false;
  while (isRunning && !killWorked) {
    const isAlive = await isCertainlyAlive(command.processId);
    limitReached ||= isAlive;
    if (!isRunning) break;
    const worked = await killAll(userNumber);
    killWorked = worked && isAlive;
    if (!worked && isRunning) await sleep(KILL_AGAIN_AFTER_MS);
  }
  return { ...(await end), limitReached, killWorked };
}

/** Fails if there is nobody to kill, or if it could not be started. */
async function killAll(userNumber: number): Promise<boolean> {
  try {
    const child = await startShell('kill -9 -1', { userNumber, processLimit: null });
    return (await waitForExit(child)).exitCode === 0;
  } catch {
    return false;
  }
}
