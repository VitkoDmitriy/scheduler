import { setTimeout as sleep } from 'node:timers/promises';
import { startShell, waitForExit, type RunningCommand } from './commands.ts';
import type { CommandEnd } from './runs.ts';

const KILL_AGAIN_AFTER_MS = 100;

/** Waits for the end of a command. At its limit, all processes of its user are killed at once. */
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
  const limitReached = await Promise.race([end.then(() => false), limit]);
  timer.abort();

  let killWorked = false;
  while (limitReached && isRunning && !killWorked) {
    killWorked = await killAll(userNumber);
    if (!killWorked && isRunning) await sleep(KILL_AGAIN_AFTER_MS);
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
