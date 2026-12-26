import { spawn } from 'node:child_process';
import { cpSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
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
  /** The one test that has to catch it. */
  readonly test: string;
  readonly suite?: string;
  readonly file: string;
  /** Correct code and what replaces it. */
  readonly changes: readonly (readonly [correct: string, defect: string])[];
  /** What the failed test has to say. Any other failure proves nothing. */
  readonly expected: RegExp;
}

/** Each one builds an image and needs the machine for its deadlines. A build server can be small. */
const MOST_AT_ONCE = 2;

const ONE_RUN = 'a run that was killed';
const RANDOM_KILLS = 'after 20 kills';

const DEFECTS: readonly Defect[] = [
  {
    name: 'an interrupted attempt is saved as a success and not run again',
    test: ONE_RUN,
    file: 'src/runs.ts',
    changes: [
      [
        `const interrupted = await recordInterrupted(queries);`,
        `await queries.query(
        \`update attempts set result = 'succeeded', ended_at = now(), duration_ms = 0, exit_code = 0,
           limit_reached = false, kill_worked = false
         where result is null\`,
      );
      const interrupted = await recordInterrupted(queries);`,
      ],
      [
        `// Every other one of them is still owed.`,
        `await queries.query(
        \`update occurrences set outcome = 'succeeded', unfinished_until = now()
         where outcome is null and exists (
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
    name: 'the recovery saves a successful attempt without starting the command',
    test: ONE_RUN,
    file: 'src/engine.ts',
    changes: [
      [
        `if (interrupted > 0) `,
        `this.isPretending = interrupted > 0;\n        if (interrupted > 0) `,
      ],
      [`export class Engine {`, `export class Engine {\n  isPretending = false;`],
      [
        `await startCommand(launch, this.#processLimit, mayStart);`,
        `this.isPretending
      ? {
          processId: undefined, startedAt: new Date(),
          end: sleep(3_000).then(() => {
            return { endedAt: new Date(), durationMs: 3_000, exitCode: 0, signal: null };
          }),
          output: Promise.resolve({
            stdout: { bytes: Buffer.alloc(0), truncated: false, incomplete: false },
            stderr: { bytes: Buffer.alloc(0), truncated: false, incomplete: false },
          }),
        }
      : await startCommand(launch, this.#processLimit, mayStart);
    this.isPretending = false;`,
      ],
    ],
    expected: /the history shows a recovery that the file does not/,
  },
  {
    // From the review of T006, like the next one.
    name: 'an occurrence is given up after two interruptions',
    test: ONE_RUN,
    file: 'src/runs.ts',
    changes: [
      [
        `// Every other one of them is still owed.`,
        `await queries.query(
        \`update occurrences o set outcome = 'failed', unfinished_until = now() where outcome is null and
         2 <= (select count(*) from attempts a where a.schedule_id = o.schedule_id
           and a.due_at = o.due_at and a.result = 'interrupted')\`,
      );`,
      ],
    ],
    expected: /given up: only the kills have ended its attempts/,
  },
  {
    // History and file then agree on the wrong due time and key.
    name: 'after a gap, the time of the decision is taken for the due time',
    test: RANDOM_KILLS,
    file: 'src/runs.ts',
    changes: [
      [
        `const dueAt = latestDueTime(dueRule(schedule), now);`,
        `const nominal = latestDueTime(dueRule(schedule), now);
  const dueAt = nominal && schedule.undecidedFrom < nominal ? now : nominal;`,
      ],
    ],
    expected: /is not a due time of a schedule created at/,
  },
  {
    // The history looks normal afterwards: interrupted, then succeeded.
    name: 'a restart opens the last successful run of an overdue schedule again',
    test: ONE_RUN,
    file: 'src/runs.ts',
    changes: [
      [
        `// Every other one of them is still owed.`,
        `await queries.query(
        \`with latest as (
           select distinct on (schedule_id) id, schedule_id, due_at from attempts
           order by schedule_id, due_at desc, number desc
         ), opened as (
           update attempts a
           set result = 'interrupted', exit_code = null, ended_at = null, duration_ms = null,
             limit_reached = null, kill_worked = null
           from latest join schedules s on s.id = latest.schedule_id
           where a.id = latest.id and s.next_due_at <= now() and a.result = 'succeeded'
           returning a.schedule_id, a.due_at
         )
         update occurrences o set outcome = null, unfinished_until = null from opened
         where o.schedule_id = opened.schedule_id and o.due_at = opened.due_at\`,
      );`,
      ],
    ],
    expected: /a run whose success was visible has started again/,
  },
  {
    // Its attempts are shown truthfully as interrupted, so only the occurrence is wrong.
    name: 'the recovery closes an interrupted occurrence of an overdue schedule as succeeded',
    test: RANDOM_KILLS,
    file: 'src/runs.ts',
    changes: [
      [
        `// Every other one of them is still owed.`,
        `await queries.query(
        \`update occurrences o set outcome = 'succeeded', unfinished_until = now()
         from schedules s
         where o.schedule_id = s.id and o.outcome is null and s.next_due_at <= now() and exists (
           select from attempts a where a.schedule_id = o.schedule_id and a.due_at = o.due_at)\`,
      );`,
      ],
    ],
    // A kill during the work gives the first message. One between the end of the command and the
    // saving of its result gives the second: the file is complete, but no attempt has succeeded.
    expected:
      /a success without a complete run in the file|: no success\s+\+ actual - expected\s+\+ 'interrupted'\s+- 'succeeded'/,
  },
  {
    name: 'nobody waits after interruptions, and suspects start together',
    test: 'they get their results in time',
    suite: 'test/kill/workload.test.ts',
    file: 'src/crash-loops.ts',
    changes: [
      [`if (strikes <= 2) return 0;`, `if (strikes <= 1_000) return 0;`],
      [
        `return isSuspect(trouble) && now < (trouble.deadline ?? Infinity) && !isRetry;`,
        `return isSuspect(trouble) && now < 0 && !isRetry;`,
      ],
    ],
    // Too many. Too few would say nothing about the protection.
    expected: /\b(1[1-9]|[2-9]\d|\d{3,}) crashes, not 5 to 10/,
  },
];

/** The test runs in the copy, which is removed. What it keeps as evidence must not go with it. */
function withLastingEvidence(): NodeJS.ProcessEnv {
  const folder = process.env['TEST_EVIDENCE'];
  // What a defect does to the figures does not belong into the summary of the build.
  const { GITHUB_STEP_SUMMARY: _, ...env } = process.env;
  return folder ? { ...env, TEST_EVIDENCE: resolve(folder) } : env;
}

/** Returns what the kill test said, and whether it failed for the right reason. */
async function runKillTest(defect: Defect) {
  const { test, suite = 'test/kill/kill.test.ts', file, changes, expected } = defect;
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

    const child = spawn(process.execPath, ['--test', `--test-name-pattern=${test}`, suite], {
      cwd: copy,
      stdio: ['ignore', 'pipe', 'inherit'],
      env: withLastingEvidence(),
    });
    // GitHub would show a warning for each line that starts like this.
    const output = (await text(child.stdout)).replaceAll('::warning', 'warning');
    const isCaught = output.includes(`code: 'ERR_ASSERTION'`) && expected.test(output);
    return { output, isCaught };
  } finally {
    rmSync(copy, { recursive: true, force: true });
  }
}

console.log('The kill test runs against services with a defect. It has to fail for each of them.');
const waiting = [...DEFECTS];
let areAllCaught = true;
const runOneByOne = async () => {
  for (let defect = waiting.shift(); defect; defect = waiting.shift()) {
    const { output, isCaught } = await runKillTest(defect);
    console.log(`\nDefect: ${defect.name}\n\n${output}`);
    console.log(isCaught ? 'The defect was caught.' : 'THE DEFECT WAS NOT CAUGHT.');
    areAllCaught &&= isCaught;
  }
};
await Promise.all(Array.from({ length: MOST_AT_ONCE }, runOneByOne));
process.exitCode = areAllCaught ? 0 : 1;
