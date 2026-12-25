import { spawn } from 'node:child_process';
import { cpSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { text } from 'node:stream/consumers';

// Shows that the kill test catches a service that breaks its promise, each time for the reason that
// belongs to the defect. The defects exist only in temporary copies of the project, with images of
// their own that are removed afterwards. Run it with: npm run test:kill:defect

const NEEDED = [
  ...['src', 'migrations', 'test', 'compose.yaml', 'Dockerfile', '.dockerignore'],
  ...['package.json', 'package-lock.json', 'tsconfig.json', 'tsconfig.build.json'],
];

interface Defect {
  readonly name: string;
  readonly file: string;
  /** Correct code and what replaces it. */
  readonly changes: readonly (readonly [correct: string, defect: string])[];
  /** What the failed test has to say. Any other failure proves nothing. */
  readonly expected: RegExp;
}

const DEFECTS: readonly Defect[] = [
  {
    name: 'an interrupted attempt is saved as a success and not run again',
    file: 'src/runs.ts',
    changes: [
      [
        `set result = 'interrupted' where result is null`,
        `set result = 'succeeded', ended_at = now(), duration_ms = 0, exit_code = 0
         where result is null`,
      ],
      [
        `// Every one of them is still owed.`,
        `await queries.query(
        \`update occurrences set outcome = 'succeeded' where outcome is null and exists (
           select from attempts
           where attempts.schedule_id = occurrences.schedule_id
             and attempts.due_at = occurrences.due_at)\`,
      );`,
      ],
    ],
    expected: /\+ 'succeeded'\s+- 'interrupted'/,
  },
  {
    // The history is then exactly the one of a correct service. Only the file of the command is not.
    name: 'the recovery saves a successful second attempt without starting the command',
    file: 'src/engine.ts',
    changes: [
      [
        `if (interrupted > 0) `,
        `this.isPretending = interrupted > 0;\n        if (interrupted > 0) `,
      ],
      [`export class Engine {`, `export class Engine {\n  isPretending = false;`],
      [
        `await startCommand(launch, this.#processLimit);`,
        `this.isPretending
      ? {
          startedAt: new Date(),
          end: sleep(3_000).then(() => {
            return { endedAt: new Date(), durationMs: 3_000, exitCode: 0, signal: null };
          }),
        }
      : await startCommand(launch, this.#processLimit);
    this.isPretending = false;`,
      ],
    ],
    expected: /3 starts, not 2/,
  },
];

/** Returns what the kill test said, and whether it failed for the right reason. */
async function runKillTest({ file, changes, expected }: Defect) {
  const copy = mkdtempSync(join(tmpdir(), 'scheduler-defect-'));
  try {
    for (const name of NEEDED) cpSync(name, join(copy, name), { recursive: true });
    const path = join(copy, file);
    let source = readFileSync(path, 'utf8');
    for (const [correct, defect] of changes) {
      if (!source.includes(correct))
        throw new Error(`${file} has changed, the defect does not fit`);
      source = source.replace(correct, () => defect);
    }
    writeFileSync(path, source);

    const child = spawn(
      process.execPath,
      ['--test', '--test-name-pattern=a run that was killed', 'test/kill/kill.test.ts'],
      { cwd: copy, stdio: ['ignore', 'pipe', 'inherit'] },
    );
    const output = await text(child.stdout);
    const isCaught = output.includes(`code: 'ERR_ASSERTION'`) && expected.test(output);
    return { output, isCaught };
  } finally {
    rmSync(copy, { recursive: true, force: true });
  }
}

console.log('The kill test runs against services with a defect. It has to fail for each of them.');
const results = await Promise.all(
  DEFECTS.map(async (defect) => ({ defect, ...(await runKillTest(defect)) })),
);
for (const { defect, output, isCaught } of results) {
  console.log(`\nDefect: ${defect.name}\n\n${output}`);
  console.log(isCaught ? 'The defect was caught.' : 'THE DEFECT WAS NOT CAUGHT.');
}
process.exitCode = results.every(({ isCaught }) => isCaught) ? 0 : 1;
