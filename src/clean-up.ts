import { readdirSync, readFileSync } from 'node:fs';
import { readFile } from 'node:fs/promises';
import { setTimeout as sleep } from 'node:timers/promises';
import { Killer } from './killer.ts';

const BLOCKED_AFTER_MS = 1_000;
const TRY_AGAIN_AFTER_MS = 20;
const TRY_AGAIN_WHEN_BLOCKED_MS = 500;
const CHECK_HANGS_AFTER_MS = 250;

/**
 * `kill` fails if there is nobody to end. Then a process of its own shows whether signals work at all.
 */
const KILL_EVERYTHING = 'kill -9 -1 || { sleep 1 & kill -9 -1; }';

/** Why the clean-up of a schedule cannot be confirmed, and since when it has been trying. */
export interface Blocked {
  readonly reason: string;
  readonly since: Date;
}

/**
 * Ends every process that a command has left behind. Returns only when that is confirmed: a kill has
 * worked, and no process of this user is left. After a second, `onBlocked` is told what is missing,
 * even if the helper that has to end the others hangs itself. Time alone never confirms anything.
 */
export async function cleanUp(
  userNumber: number,
  onBlocked: (blocked: Blocked) => void,
): Promise<void> {
  const since = new Date();
  let reason = 'the clean-up has not ended yet';
  let isBlocked = false;
  const killer = new Killer(userNumber, KILL_EVERYTHING);
  const timer = setTimeout(() => {
    isBlocked = true;
    onBlocked({ reason, since });
  }, BLOCKED_AFTER_MS);
  try {
    for (;;) {
      const obstacle = await findObstacle(userNumber, killer);
      if (obstacle === undefined) return;
      reason = obstacle;
      if (isBlocked) onBlocked({ reason, since });
      await sleep(isBlocked ? TRY_AGAIN_WHEN_BLOCKED_MS : TRY_AGAIN_AFTER_MS);
    }
  } finally {
    clearTimeout(timer);
  }
}

async function findObstacle(userNumber: number, killer: Killer): Promise<string | undefined> {
  try {
    const result = await killer.kill();
    if (result === 'hangs') return 'the process that has to end the others hangs';
    if (result === 'failed') return 'the processes could not be ended';
  } catch (error) {
    return `the clean-up could not be started: ${String(error)}`;
  }
  try {
    const left = countProcesses(userNumber);
    return left === 0 ? undefined : `${left} processes are still there`;
  } catch (error) {
    return `it could not be checked whether processes are left: ${String(error)}`;
  }
}

function countProcesses(userNumber: number): number {
  const ofUser = new RegExp(`^Uid:\\s+${userNumber}\\b`, 'm');
  return listProcesses().filter((id) => {
    const status = readStatus(id);
    return status !== undefined && ofUser.test(status) && !isDead(status);
  }).length;
}

export function listProcesses(): number[] {
  return readdirSync('/proc')
    .filter((name) => /^\d+$/.test(name))
    .map(Number);
}

/** Undefined if the process has ended meanwhile. */
function readStatus(id: number): string | undefined {
  try {
    return readFileSync(`/proc/${id}/status`, 'utf8');
  } catch (error) {
    const { code } = error as NodeJS.ErrnoException;
    if (code === 'ENOENT' || code === 'ESRCH') return undefined;
    throw error;
  }
}

/**
 * Only for a child whose end the service has not noticed yet: until then, its number belongs to it.
 * False also if there is no answer in time, because a check that hangs must not hold up a kill.
 */
export async function isCertainlyAlive(processId: number | undefined): Promise<boolean> {
  const read = readFile(`/proc/${processId}/status`, 'utf8').catch(() => undefined);
  const status = await Promise.race([read, sleep(CHECK_HANGS_AFTER_MS)]);
  return typeof status === 'string' && !isDead(status);
}

/** Has ended, and only waits for its parent to notice. With further threads it is still running. */
function isDead(status: string): boolean {
  return /^State:\s+Z/m.test(status) && /^Threads:\s+1$/m.test(status);
}
