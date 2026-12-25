import { setTimeout as sleep } from 'node:timers/promises';
import { isCertainlyAlive } from './clean-up.ts';
import type { RunningCommand } from './commands.ts';
import { Killer } from './killer.ts';
import type { LimitResult } from './runs.ts';

const KILL_AGAIN_AFTER_MS = 100;
/** The kill that ends the command also has to report that it worked. Longer would hold up the result. */
const REPORT_WITHIN_MS = 1_000;

/**
 * Kills all processes of the user of a command at once when it reaches its limit. Returns after the
 * end of the command, and says what is certain about the limit. Nothing else has to wait for that.
 *
 * A busy service notices an end late. The command can then have ended before its limit, although
 * the kill still finds something that it left behind. So only a process that is certainly alive has
 * reached its limit, and only the helper that kills can say whether it was still alive just then.
 */
export async function enforceLimit(
  command: RunningCommand,
  { userNumber, seconds }: { userNumber: number; seconds: number },
): Promise<LimitResult> {
  let isRunning = true;
  const end = command.end.finally(() => {
    isRunning = false;
  });
  const timer = new AbortController();
  const limit = sleep(seconds * 1_000, true, { signal: timer.signal }).catch(() => false);
  const isOverdue = await Promise.race([end.then(() => false), limit]);
  timer.abort();
  if (!isOverdue) return { limitReached: false, killWorked: false };

  const killer = new Killer(userNumber, killAndTell(command.processId, userNumber));
  const noReport = end.then(() => sleep(REPORT_WITHIN_MS, false));
  let limitReached = false;
  let killWorked = false;
  while (isRunning && !killWorked) {
    limitReached ||= await isCertainlyAlive(command.processId);
    if (!isRunning) break;
    killWorked = await Promise.race([killAll(killer), noReport]);
    if (!killWorked && isRunning) await sleep(KILL_AGAIN_AFTER_MS);
  }
  await end;
  // The helper only starts at the limit, so a kill that worked proves it, whatever the look here said.
  return { limitReached: limitReached || killWorked, killWorked };
}

/**
 * Always kills. Only succeeds if that worked and the command was still alive directly before. Its
 * number can belong to another process by then, so user and parent have to be the right ones too.
 */
function killAndTell(processId: number | undefined, userNumber: number): string {
  return `while read -r name value _; do
      case "$name$value" in
        State:Z) dead=1 ;;
        Threads:1) single=1 ;;
        PPid:$PPID) child=1 ;;
        Uid:${userNumber}) own=1 ;;
      esac
    done < /proc/${processId}/status
    kill -9 -1 && [ "$child$own" = 11 ] && [ "$dead$single" != 11 ]`;
}

/** False also if the helper could not be started. */
async function killAll(killer: Killer): Promise<boolean> {
  try {
    return (await killer.kill()) === 'worked';
  } catch {
    return false;
  }
}
