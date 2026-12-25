import { once } from 'node:events';
import { readFileSync } from 'node:fs';
import { cleanUp, listProcesses } from './clean-up.ts';
import { startShell } from './commands.ts';

/** Never given to a schedule. If this number works, all lower ones do. */
const TRIAL_USER = 59_999;
/** Out of reach for commands: the service, Docker's init and the clean-up. */
const RESERVED_PROCESSES = 100;
/** SETUID and SETGID, as the bits 7 and 6 of a set in /proc. */
const OWN_RIGHTS = 0xc0;

export interface Limits {
  readonly places: number;
  readonly processesPerCommand: number;
}

/** The container does not allow the service to keep its promises. */
export class UnsupportedEnvironment extends Error {}

/**
 * Refuses an environment in which commands could outlive the service, overlap or disturb each other.
 * It has to run before anything else starts a process.
 */
export async function checkEnvironment(limits: Limits): Promise<void> {
  const problem =
    checkPosition() ??
    checkRoom(limits) ??
    (await checkRights(limits)) ??
    checkOwnRights() ??
    (await checkCleanUp());
  if (problem !== undefined) throw new UnsupportedEnvironment(problem);
}

function checkPosition(): string | undefined {
  if (process.platform !== 'linux') return 'it only runs in its Linux container';
  if (process.pid === 1) {
    // Nobody would collect ended processes, and they count towards the limit of the container.
    return "it must not be process 1 itself, it needs Docker's init (init: true or --init)";
  }
  const isUnderInit =
    process.ppid === 1 &&
    ['docker-init', 'tini'].includes(readFileSync('/proc/1/comm', 'utf8').trim());
  if (!isUnderInit) {
    return "it has to be started directly by Docker's init, inside its container";
  }
  const others = listProcesses().filter((id) => id !== process.pid && id !== 1);
  if (others.length > 0) return `other processes run in its container: ${others.join(', ')}`;
  return undefined;
}

function checkRoom({ places, processesPerCommand }: Limits): string | undefined {
  const needed = places * processesPerCommand + RESERVED_PROCESSES;
  let room: string;
  try {
    room = readFileSync('/sys/fs/cgroup/pids.max', 'utf8').trim();
  } catch (error) {
    return `it cannot find out how many processes the container allows: ${String(error)}`;
  }
  if (room === 'max' || Number(room) >= needed) return undefined;
  return (
    `the container has room for ${room} processes, ${needed} are needed ` +
    `(${places} places x ${processesPerCommand} processes + ${RESERVED_PROCESSES})`
  );
}

/** A trial command shows with which rights commands really run. */
async function checkRights({ processesPerCommand }: Limits): Promise<string | undefined> {
  let output = '';
  try {
    const child = await startShell('cat /proc/self/status /proc/self/limits; id -G', {
      userNumber: TRIAL_USER,
      processLimit: processesPerCommand,
      stdio: ['ignore', 'pipe', 'ignore'],
    });
    child.stdout?.on('data', (chunk: Buffer) => (output += chunk.toString()));
    await once(child, 'close');
  } catch (error) {
    return `commands cannot be started as another user: ${String(error)}`;
  }
  const hasOwnUser = new RegExp(`^Uid:(\\t${TRIAL_USER}){4}$`, 'm').test(output);
  if (!hasOwnUser || !/^20000$/m.test(output)) return 'commands do not get their own user';
  const hasNoRights = ['CapInh', 'CapPrm', 'CapEff', 'CapAmb'].every((set) =>
    new RegExp(`^${set}:\\t0+$`, 'm').test(output),
  );
  if (!hasNoRights || !/^NoNewPrivs:\t1$/m.test(output)) return 'commands could get more rights';
  if (!new RegExp(`^Max processes +${processesPerCommand} `, 'm').test(output)) {
    return 'the number of processes of a command is not limited';
  }
  return undefined;
}

function checkOwnRights(): string | undefined {
  const status = readFileSync('/proc/self/status', 'utf8');
  const hasOnlyThese = ['CapPrm', 'CapEff', 'CapBnd'].every((set) => {
    const rights = new RegExp(`^${set}:\\t([0-9a-f]+)$`, 'm').exec(status)?.[1];
    return rights !== undefined && Number.parseInt(rights, 16) === OWN_RIGHTS;
  });
  return hasOnlyThese ? undefined : 'it has to have exactly the rights SETUID and SETGID';
}

/** Something can forbid signals. Then no clean-up would ever be confirmed, so one is tried here. */
async function checkCleanUp(): Promise<string | undefined> {
  await startShell('sleep 60', { userNumber: TRIAL_USER, processLimit: null });
  return new Promise((resolve, reject) => {
    // A clean-up that is blocked goes on trying. It ends with the process, which stops now.
    cleanUp(TRIAL_USER, ({ reason }) => resolve(`commands cannot be cleaned up: ${reason}`)).then(
      () => resolve(undefined),
      reject,
    );
  });
}
