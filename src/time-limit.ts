import { setTimeout as sleep } from 'node:timers/promises';
import { isCertainlyAlive } from './clean-up.ts';
import type { RunningCommand } from './commands.ts';
import { Killer } from './killer.ts';
import type { CommandEnd } from './runs.ts';

const KILL_AGAIN_AFTER_MS = 100;
/** The kill that ends the command also has to report that it worked. Longer would hold up the result. */
const REPORT_WITHIN_MS = 1_000;

/**
 * Waits for the end of a command. At its limit, all processes of its user are killed at once.
 *
 * A busy service notices an end late. The command can then have ended before its limit, although
 * the kill still finds something that it left behind. So its process is looked at before each kill.
 *
 * The end of the command always goes on, also while the helper that has to kill it hangs.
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

  const killer = new Killer(userNumber, 'kill -9 -1');
  const noReport = end.then(() => sleep(REPORT_WITHIN_MS, false));
  let limitReached = false;
  let killWorked = false;
  while (isRunning && !killWorked) {
    const isAlive = await isCertainlyAlive(command.processId);
    limitReached ||= isAlive;
    if (!isRunning) break;
    const worked = await Promise.race([killAll(killer), noReport]);
    killWorked = worked && isAlive;
    if (!worked && isRunning) await sleep(KILL_AGAIN_AFTER_MS);
  }
  return { ...(await end), limitReached, killWorked };
}

/** Fails if there is nobody to kill, or if it could not be started. */
async function killAll(killer: Killer): Promise<boolean> {
  try {
    return (await killer.kill()) === 'worked';
  } catch {
    return false;
  }
}
