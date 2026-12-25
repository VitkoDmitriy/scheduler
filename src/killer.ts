import { startShell, waitForExit } from './commands.ts';

/** Then another helper is started. It also ends the one that hangs, because both have one user. */
const HANGS_AFTER_MS = 5_000;
/** If the others hang as well, they must not use up the processes that all schedules share. */
const MOST_HANGING = 10;

/**
 * Ends all processes of one user, through a helper that runs as this user. So one call reaches
 * every process of this user and no other, also hidden ones. The helper can hang itself.
 */
export class Killer {
  readonly #userNumber: number;
  readonly #script: string;
  readonly #hanging = new Set<Promise<unknown>>();

  constructor(userNumber: number, script: string) {
    this.#userNumber = userNumber;
    this.#script = script;
  }

  /** Time alone never means that it has worked. Fails if the helper cannot be started. */
  async kill(): Promise<'worked' | 'failed' | 'hangs'> {
    // Without a limit on processes, so that it also works for a user who has reached the limit.
    const options = { userNumber: this.#userNumber, processLimit: null };
    const end = waitForExit(await startShell(this.#script, options));
    if (await endsWithin(end, HANGS_AFTER_MS)) {
      // A helper that was ended itself proves nothing.
      return (await end).exitCode === 0 ? 'worked' : 'failed';
    }
    const forget = () => void this.#hanging.delete(end);
    this.#hanging.add(end);
    end.then(forget, forget);
    if (this.#hanging.size >= MOST_HANGING) await Promise.race(this.#hanging);
    return 'hangs';
  }
}

async function endsWithin(end: Promise<unknown>, limitMs: number): Promise<boolean> {
  let timer: NodeJS.Timeout | undefined;
  const limit = new Promise<boolean>((resolve) => {
    timer = setTimeout(() => resolve(false), limitMs);
  });
  return Promise.race([end.then(() => true), limit]).finally(() => clearTimeout(timer));
}
