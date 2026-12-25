import { spawnSync } from 'node:child_process';
import { cpSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

// Shows that the kill test catches a recovery that reports an interrupted attempt as a success
// without running it again. The defect exists only in a temporary copy of the project, with an
// image of its own that is removed afterwards. Run it with: npm run test:kill:defect

const NEEDED = [
  ...['src', 'migrations', 'test', 'compose.yaml', 'Dockerfile', '.dockerignore'],
  ...['package.json', 'package-lock.json', 'tsconfig.json', 'tsconfig.build.json'],
];
const FILE = 'src/runs.ts';
const CORRECT = `set result = 'interrupted' where result is null`;
const DEFECT = `set result = 'succeeded', ended_at = now(), duration_ms = 0, exit_code = 0
         where result is null`;
const CORRECT_END = `// Every one of them is still owed.`;
const DEFECT_END = `await queries.query(
        \`update occurrences set outcome = 'succeeded' where outcome is null and exists (
           select from attempts
           where attempts.schedule_id = occurrences.schedule_id
             and attempts.due_at = occurrences.due_at)\`,
      );`;

const copy = mkdtempSync(join(tmpdir(), 'scheduler-defect-'));
try {
  for (const name of NEEDED) cpSync(name, join(copy, name), { recursive: true });
  const path = join(copy, FILE);
  let source = readFileSync(path, 'utf8');
  for (const [correct, defect] of [
    [CORRECT, DEFECT],
    [CORRECT_END, DEFECT_END],
  ] as const) {
    if (!source.includes(correct)) throw new Error(`${FILE} has changed, the defect does not fit`);
    source = source.replace(correct, defect);
  }
  writeFileSync(path, source);

  console.log('The kill test runs against a service with the defect. It has to fail.\n');
  const { status, stdout } = spawnSync(
    process.execPath,
    ['--test', '--test-name-pattern=a run that was killed', 'test/kill/kill.test.ts'],
    { cwd: copy, encoding: 'utf8' },
  );
  console.log(stdout);
  // A test that fails because the service did not even start would prove nothing.
  const isCaught = status !== 0 && stdout.includes("code: 'ERR_ASSERTION'");
  console.log(isCaught ? 'The defect was caught.' : 'THE DEFECT WAS NOT CAUGHT.');
  process.exitCode = isCaught ? 0 : 1;
} finally {
  rmSync(copy, { recursive: true, force: true });
}
