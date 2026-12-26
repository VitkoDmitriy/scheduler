export type Outcome = 'PASS' | 'FAIL' | 'ERROR' | 'INCONCLUSIVE';

/** A rule of the service was broken. */
export class Violation extends Error {
  readonly rule: string;

  constructor(rule: string, detail: string) {
    super(`${rule}: ${detail}`);
    this.rule = rule;
  }
}

/** Everything worked, but something cannot be judged. Any other error means that it did not work. */
export class Inconclusive extends Error {}

/** Unlike `assert`, so that a mistake of this program never looks like one of the service. */
export function rule(name: string, holds: boolean, detail: () => string): void {
  if (!holds) throw new Violation(name, detail());
}

/** A broken rule stays proven, whatever goes wrong afterwards. */
export async function cleanUpAfter<Result extends { outcome: Outcome; reason: string }>(
  result: Result,
  cleanUp: () => Promise<void>,
): Promise<Result> {
  try {
    await cleanUp();
    return result;
  } catch (error) {
    const reason = `${result.reason}, but the clean-up failed: ${error}`;
    return { ...result, outcome: result.outcome === 'FAIL' ? 'FAIL' : 'ERROR', reason };
  }
}
